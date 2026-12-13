"""Headless EGL film camera. Uses only geometry, transforms and camera data
exported from the Blender set, plus its original procedural material maps."""
import sys,json,gzip,os,math,time,struct,resource,argparse
from pathlib import Path
import numpy as np,cv2 as cv, moderngl as gl
from scipy.spatial.transform import Rotation
from concurrent.futures import ThreadPoolExecutor
here=Path(__file__).resolve().parent
root=here.parent;assets=here/'web/dist/world';sys.path.insert(0,str(root))
from cinematography.finish import finish
os.chdir(root)
cv.setNumThreads(1)
def unpack(filename):
    blob=gzip.open(filename,'rb').read()
    n=struct.unpack_from('<I',blob)[0]
    d=json.loads(blob[4:4+n])
    return d['meta'],{k:np.frombuffer(blob,dtype=t,count=c,offset=o+4+n) for k,(t,c,o) in d['buffers'].items()}
def norm(v):return v/max(1.e-12,np.linalg.norm(v))
def view(p,to,up=np.array([0.,0.,1.]),roll=0.):
    z=norm(p-to);x=norm(np.cross(up,z));y=np.cross(z,x)
    c=math.cos(roll);s=math.sin(roll)
    m=np.eye(4);m[:3,:3]=[x*c+y*s,y*c-x*s,z]
    m[:3,3]=-m[:3,:3]@p
    return m
def projection(w,aspect):
    f=6800.;n=.5
    return np.array([[2/w,0,0,0],[0,2/w*aspect,0,0],[0,0,(f+n)/(n-f),2*f*n/(n-f)],[0,0,-1.,0.]])
def setval(p,**vals):
    for k,v in vals.items():
        if k not in p:continue
        if np.ndim(v)==2:p[k].write(np.ascontiguousarray(v.T,'f').tobytes())
        elif np.ndim(v)==1:p[k].value=tuple(v)
        else:p[k].value=v
def ease(a,b,t):
    f=max(0,min(1,(t-a)/(b-a)))
    return f*f*(3-2*f)
class Model:
    def __init__(self,f):
        self.meta,self.data=unpack(f)
        self.camera=self.data['cam'].reshape((-1,10)).astype('d')
        self.rest=self.data['rest'].reshape((-1,11)).astype('d')
        self.anim=[]
        for i,start,step,n,lo,d,j in self.meta['anim']:
            v=np.cumsum(self.data['t'+str(i)].reshape(-1,n),axis=1,dtype='u2').T
            self.anim.append((i,start,step,v*d+lo,1+j))
        self.parents=np.flatnonzero(self.rest[:,0]>=0)
    def pose(self,frame):
        rows=self.rest.copy()
        for i,start,step,a,j in self.anim:
            k=max(0.,min(len(a)-1.,(frame-start)/step))
            l=int(k)
            rows[i,j:j+a.shape[1]]=a[l]+(k-l)*(a[min(l+1,len(a)-1)]-a[l])
        local=np.zeros((len(rows),4,4),'f')
        local[:,3,3]=1.
        local[:,:3,:3]=Rotation.from_quat(rows[:,(5,6,7,4)]).as_matrix()*rows[:,None,8:11]
        local[:,:3,3]=rows[:,1:4]
        for i in self.parents:local[i]=local[int(rows[i,0])]@local[i]
        return local[:,:3]
class Projector:
    def __init__(self,w,steps=32,shadow=2048,aa=0):
        self.scene=M=Model(assets/'island.bin')
        self.width=w;self.height=h=w*9//16
        self.ctx=c=gl.create_standalone_context(backend='egl',require=410)
        print('Projection on',c.info['GL_RENDERER'],w,h,flush=True)
        def src(name):
            return (here/'web/shaders'/name).read_text()
        common='#version 410 core\n#define STEPS '+str(steps)+'\n'+src('shared.glsl').replace('highp ','')+'\n'
        def program(v,f):
            return c.program(vertex_shader=common+src(v+'.vert'),fragment_shader=common+src(f+'.frag'))
        self.mesh=program('mesh','matter')
        self.cast=program('mesh','dark')
        self.sky=program('plane','sky');self.skyMesh=c.vertex_array(self.sky,[])
        self.grade=program('plane','grade');self.screen=c.vertex_array(self.grade,[])
        self.meshes=[]
        self.textures=[]
        d=M.data
        for k,ids,lo,size,name in M.meta['table']:
            xyz=d[k+'p'].reshape(-1,3)/65535*np.array(size)+lo
            norm=d[k+'n'].reshape(-1,3)/127
            ink=d[k+'c'].reshape(-1,4)
            tag=int(ink[0,3])
            uv=d[k+'u'].reshape(-1,2)/65535
            attrib=np.hstack((xyz,norm,ink/255,uv)).astype('f')
            verts,indices=c.buffer(attrib),c.buffer(d[k+'t'])
            instance=c.buffer(reserve=len(ids)*48,dynamic=True)
            layout=[(verts,'3f 3f 4f 2f','aPos','aNormal','aInk','tex'),(instance,'4f 4f 4f /i','rowA','rowB','rowC')]
            def va(pr):return c.vertex_array(pr,layout,indices,index_element_size=d[k+'t'].dtype.itemsize,skip_errors=True)
            self.meshes.append((tag,name,np.asarray(ids),instance,va(self.mesh),va(self.cast),np.linalg.norm(size)*.5,np.array(lo)+np.array(size)*.5))
        self.meshes.sort(key=lambda k:(k[0]==7,k[0]==15))
        for i,(name,key) in enumerate(zip(['spores','ocellus0','ocellus1','lattice'],['spores','oc0','oc1','cells'])):
            tex=cv.cvtColor(cv.imread(str(assets/(name+'.png')),-1),cv.COLOR_BGRA2RGBA)
            t=c.texture((tex.shape[1],tex.shape[0]),4,tex.tobytes());t.build_mipmaps()
            t.repeat_x=t.repeat_y=i==0
            t.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR);self.textures.append(t);t.use(i)
            for p in [self.mesh,self.sky,self.grade]:setval(p,**{key:i})
        def color(w,h,dtype='f2'):
            a=c.texture((w,h),4,dtype=dtype);a.repeat_x=a.repeat_y=False
            return a
        def zbuffer(w,h,compare=False):
            a=c.depth_texture((w,h));a.repeat_x=a.repeat_y=False
            a.compare_func='<=' if compare else ''
            a.filter=(gl.LINEAR,gl.LINEAR) if compare else (gl.NEAREST,gl.NEAREST)
            return a
        self.shadow=zbuffer(shadow,shadow,True)
        self.zmap=c.framebuffer(depth_attachment=self.shadow)
        self.mirror=color(w//3,h//3)
        self.ref=c.framebuffer([self.mirror],c.depth_renderbuffer((w//3,h//3)))
        self.main=color(w,h);self.main.build_mipmaps(0,5)
        self.z=zbuffer(w,h)
        self.base=c.framebuffer([self.main],self.z)
        self.aa=aa
        self.hdr=c.framebuffer([c.renderbuffer((w,h),4,samples=aa,dtype='f2')],c.depth_renderbuffer((w,h),samples=aa)) if aa else self.base
        self.output=c.framebuffer([color(w,h,'f1')])
        setval(self.grade,plate=6,depths=7,lightmap=4,res=(w,h));setval(self.mesh,lightmap=4,back=5,res=(w,h))
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.ctx.depth_func='<='
    def frame(self,f,mode=0,custom=None):
        c=self.ctx;M=self.scene
        t=f/24.
        j=int(f)
        row=(M.camera[j]+(f-j)*(M.camera[min(j+1,len(M.camera)-1)]-M.camera[j])) if custom is None else np.array(custom,'d')
        p,to=row[:3],row[3:6]
        width,focus,iris,roll=row[6:]
        elevation=.29+.68*math.sin(math.pi*min(t,100)/100)+.24*ease(100,109,t)
        sun=norm(np.array([-.55+.69*ease(56,94,t),1.,elevation]))
        size=max(96.,min(790.,width*focus*2.46))
        center=to.copy()
        shadow=np.diag([2/size,2/size,-1/790,1])@view(center+sun*790,center)
        shadow[2,3]-=1.
        shadow[0:2,3]=np.round(shadow[:2,3]*self.shadow.size[0]/2)*2/self.shadow.size[0]
        matrices=M.pose(f)
        calls=[]
        for tag,name,ids,instance,va,vs,r,mid in self.meshes:
            mats=matrices[ids];cnt=len(mats);instance.write(mats)
            calls.append((tag,name,cnt,va,vs))
        self.zmap.use();self.zmap.clear(depth=1.)
        c.enable_only(gl.DEPTH_TEST)
        setval(self.cast,t=t,clip=shadow)
        for tag,name,n,va,vs in calls:
            if tag not in (7,14,15) and not ('canopy' in name or 'Basin' in name):vs.render(instances=n)
        proj=projection(width,self.width/self.height)
        reflect=np.diag([1.,1.,-1.,1.])
        direct=proj@view(p,to,roll=roll);mirror=direct@reflect
        self.shadow.use(4)
        # Texture 5 may not alias the active framebuffer while reflecting.
        self.textures[0].use(5)
        for flip,cam,eye,fb in [(1,mirror,p*[1,1,-1],self.ref),(0,direct,p,self.hdr)]:
            fb.use();fb.clear()
            c.disable(gl.DEPTH_TEST|gl.BLEND)
            params=dict(t=t,sun=sun,observer=eye,invClip=np.linalg.inv(cam),sunClip=shadow,mode=mode)
            setval(self.sky,**params);self.skyMesh.render(vertices=3)
            setval(self.mesh,**params,clip=cam,passKind=flip,refClip=mirror)
            c.enable(gl.DEPTH_TEST)
            if not flip:self.mirror.use(5)
            if mode==4:c.wireframe=True
            for tag,name,n,va,vs in calls:
                if flip and tag==15:continue
                if tag==7:c.enable(gl.BLEND)
                va.render(instances=n)
            c.wireframe=False
        if self.aa:c.copy_framebuffer(self.base,self.hdr)
        self.output.use()
        self.main.build_mipmaps(0,5);self.main.use(6);self.z.use(7)
        c.disable(gl.DEPTH_TEST|gl.BLEND)
        setval(self.grade,**params,iris=iris,focus=focus,yScale=width,exposure=1.17)
        self.screen.render(vertices=3)
        pixels=self.output.read(components=3,alignment=1)
        return np.frombuffer(pixels,'u1').reshape(self.height,self.width,3)[::-1]
def main():
    ap=argparse.ArgumentParser();ap.add_argument('folder')
    ap.add_argument('--width',type=int,default=640);ap.add_argument('--steps',type=int,default=26)
    ap.add_argument('--aa',type=int,default=0);ap.add_argument('--shadow',type=int,default=2048)
    ap.add_argument('--frames',type=str);ap.add_argument('--stride',type=int,default=1)
    ap.add_argument('--start',type=int,default=1);ap.add_argument('--end',type=int,default=2880)
    ap.add_argument('--replace',action='store_true')
    ap.add_argument('--finish',action='store_true')
    ap.add_argument('--mode',type=int,default=0)
    args=ap.parse_args();folder=Path(args.folder);folder.mkdir(parents=True,exist_ok=True)
    film=Projector(args.width,args.steps,args.shadow,args.aa)
    indices=map(int,args.frames.split(',')) if args.frames else range(args.start,args.end+1,args.stride)
    def store(f,path,rgb,secs):
        if args.finish:
            work=rgb.astype('f')/255
            finish(work,f)
            rgb=np.clip(work*255+.5,0,255).astype('u1')
        out=path.with_name('.writing_'+path.name)
        assert cv.imwrite(str(out),rgb[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,1])
        out.replace(path)
        info=dict(frame=f,elapsed=secs,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,size=path.stat().st_size)
        with (folder/'frames.jsonl').open('a') as fp:fp.write(json.dumps(info)+'\n')
    start=time.monotonic();pending=[]
    with ThreadPoolExecutor(4) as pool:
        n=0
        for i in indices:
            path=folder/('Earth_%04d.png'%i)
            if not args.replace and path.exists():continue
            if (folder/'STOP').exists():break
            t=time.monotonic()
            pic=film.frame(i-1,args.mode)
            secs=time.monotonic()-t;n+=1
            pending.append(pool.submit(store,i,path,pic,secs))
            if len(pending)>=8:pending.pop(0).result()
            if n<=3 or n%24==0:print(i,round(secs,3),round((time.monotonic()-start)/n,4),'s/frame',flush=True)
        for p in pending:p.result()
    print('Complete',n,round(time.monotonic()-start,2),'s')
if __name__=='__main__':main()
