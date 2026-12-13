"""Millimetre set. Motion tracks are baked to native Blender object F-curves.
WebGL and offline rasterization sample the same local transforms and triangles."""
import sys,os,json,math,bpy
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
os.environ['INSECTS_WORLD_DIR']=str(here/'web/dist/world')
from project import ROOT, group
from geometry import *
from shading import plain,rgb
from explorer.pack import pack
from random import Random
from math import exp,acos,atan,log
from scipy.interpolate import CubicSpline,PchipInterpolator
T=np.arange(2880)/24.
tracks={}
pal={}
def mat(n,c,style=0,r=.46,metal=0,**kw):
    m=plain(n,c,r,Metallic=metal,**kw)
    m['film']=style;pal[n]=m
    return m
def new(parent=None,name='Root',at=(0,0,0),col='Fauna'):
    o=obj(name,None,col,at)
    o.parent=parent;o.empty_display_size=1
    return o
def child(m,name,mats,parent=None,at=(0,0,0),col='Fauna'):
    o=m.build(name,mats,col,at=at)
    o.parent=parent
    return o
def motion(o,positions=None,rotations=None,step=1,start=0):
    a=bpy.data.actions.new(o.name+' • movement')
    o.animation_data_create().action=a
    n=len(positions if positions is not None else rotations)
    frames=np.arange(n)*step+start+1
    def keys(path,x):
        for j,arr in enumerate(np.asarray(x).T):
            c=a.fcurves.new(path,index=j)
            p=c.keyframe_points;p.add(n)
            p.foreach_set('co',np.column_stack((frames,arr)).astype('f').ravel())
            p.foreach_set('interpolation',np.full(n,1,dtype='i'))
            c.update()
    if positions is not None:keys('location',positions)
    if rotations is not None:
        if len(rotations[0])==3:
            rotations=np.array([tuple(Euler(v).to_quaternion()) for v in rotations])
        else:rotations=np.array(rotations)
        signs=np.where((rotations[:-1]*rotations[1:]).sum(1)<0,-1,1)
        rotations[1:]*=np.cumprod(signs)[:,None]
        o.rotation_mode='QUATERNION'
        keys('rotation_quaternion',rotations)
    tracks[o]=(start,step,n,positions,rotations)
def look(o):
    q=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion()
    return [*o.location,*q,*o.scale]
def deco(name,mats,shape,seed=1):
    m=Mesh()
    shape(m,Random(seed))
    return child(m,name,mats,col='Thicket')
def place(o,p,a=0,s=1):
    o.location=p;o.rotation_euler=(0,0,a) if isinstance(a,(int,float)) else a
    o.scale=(s,)*3 if np.isscalar(s) else s
    return o
def scatter(o,spots):
    for i,(p,a,s) in enumerate(spots):
        x=o if not i else obj(o.name,o.data,o.users_collection[0])
        place(x,p,a,s)
def initialize():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name='Insects'
    s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001
    s.render.engine='CYCLES';s.render.resolution_x=1920;s.render.resolution_y=1080
    s.render.resolution_percentage=100
    s.render.fps=24;s.frame_start=1;s.frame_end=2880
    s.cycles.samples=32;s.cycles.use_denoising=True
    s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
    s.render.filepath='//film/Insects_'
    s.world=bpy.data.worlds.new('Filtered sky')
    s.world.use_nodes=True
    bg=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND')
    bg.inputs[0].default_value=(.54,.68,.87,1);bg.inputs[1].default_value=.57
    sun=bpy.data.lights.new('Early sun','SUN');sun.energy=5.4;sun.color=(1.,.74,.44);sun.angle=.11
    lamp=obj('Early sun',sun,'Dawn',(-170,300,320))
    lamp.rotation_euler=(-lamp.location).to_track_quat('-Z','Y').to_euler()
    return s

def export(s,camera,cuts,subjects,name='island'):
    s.frame_set(1)
    objects=[]
    bymesh={}
    data={};table=[];idx={};anim=[]
    def register(o):
        if not o:return -1
        if o in idx:return idx[o]
        parent=register(o.parent)
        i=idx[o]=len(objects)
        objects.append([parent]+look(o))
        if o in tracks:
            start,k,n,loc,rot=tracks[o]
            ns='t'+str(i);a=[]
            if loc is not None:a.append(np.asarray(loc))
            if rot is not None:a.append(np.asarray(rot))
            x=np.column_stack(a)
            lo=x.min(axis=0);d=(x.max(axis=0)-lo)/65534
            f=np.rint((x-lo)/np.maximum(d,1.e-11)).astype('<u2').T
            data[ns]=np.diff(f,axis=1,prepend=np.zeros((len(d),1),dtype='<u2')).astype('<u2')
            anim.append([i,start,k,n,list(lo),list(d),0 if loc is not None else 3])
        return i
    for o in s.objects:
        if o.type=='MESH' and not o.hide_render:
            bymesh.setdefault(o.data,[]).append(register(o))
    faces=0;verts=0;inst=0
    for j,(m,ids) in enumerate(bymesh.items()):
        k='g'+str(j)
        nv=len(m.vertices);m.calc_loop_triangles()
        tri=np.empty(len(m.loop_triangles)*3,'i')
        m.loop_triangles.foreach_get('vertices',tri)
        faces+=len(tri)//3*len(ids);inst+=len(ids);verts+=nv
        xyz=np.empty((nv,3),'f');no=np.empty_like(xyz)
        m.vertices.foreach_get('co',xyz.ravel());m.vertices.foreach_get('normal',no.ravel())
        lo=xyz.min(0);size=xyz.max(0)-lo
        data[k+'p']=np.rint((xyz-lo)/np.maximum(size,1.e-10)*65535).astype('<u2')
        data[k+'n']=np.rint(no*127).astype('i1')
        data[k+'t']=tri.astype('<u2' if nv<=65535 else '<u4')
        colors=np.array([[*(round(255*max(0,min(1,t))**(1/2.2)) for t in mat.diffuse_color[:3]),mat.get('film',0)] for mat in m.materials],dtype='u1')
        tags=np.zeros(nv,'i')
        if len(colors)>1:
            ix=np.empty(len(tri)//3,'i');m.loop_triangles.foreach_get('material_index',ix)
            tags[tri]=np.repeat(ix,3)
        data[k+'c']=colors[tags]
        if m.attributes.get('occlusion'):
            vis=np.empty(nv,'f');m.attributes['occlusion'].data.foreach_get('value',vis)
            data[k+'c'][:,:3]=np.rint(data[k+'c'][:,:3]*vis[:,None]**.7)
        xy=np.zeros((nv,2),'f')
        for ii,attr in enumerate(['span','chord']):
            if m.attributes.get(attr):
                x=np.empty(nv,'f');m.attributes[attr].data.foreach_get('value',x);xy[:,ii]=x
        data[k+'u']=np.rint(np.clip(xy,0,1)*65535.).astype('<u2')
        table.append([k,ids,lo.tolist(),size.tolist(),m.name])
    data['rest']=np.asarray(objects,'<f4')
    data['cam']=np.asarray(camera,'<f4')
    report=dict(artist=bpy.app.version_string,meshes=len(table),vertices=verts,faces=faces,drawn=inst,transforms=len(objects),
      animated=len(anim),materials=len(s.blend_data.materials) if hasattr(s,'blend_data') else len(bpy.data.materials),
      keys=sum(len(c.keyframe_points) for a in bpy.data.actions for c in a.fcurves),shots=len(cuts))
    print(report,flush=True)
    (ROOT/'output/Insects/notes/scene.json').write_text(json.dumps(report,indent=2))
    pack(name,dict(cuts=cuts,table=table,anim=anim,targets=[idx[o] for o in subjects],stats=report),**data)

def save(s):
    s.frame_set(591)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.clip_start=.05;sp.clip_end=10000
            sp.region_3d.view_perspective='CAMERA'
            sp.overlay.show_overlays=False
            sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
    bpy.context.preferences.filepaths.save_version=0
    dst=ROOT/'blender/Insects/Insects.blend'
    for image in bpy.data.images:
        for packed in image.packed_files:
            packed.filepath='//'+os.path.relpath(image.filepath,dst.parent)
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
