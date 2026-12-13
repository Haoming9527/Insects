"""Build the skeletal controller, rest transforms and smooth vertex-group weights."""
import math,bpy
from project import *
from geometry import *
from animals.surface import spline,fade
from animals import integument,anatomy
from mathutils import Matrix,Vector as V,Quaternion
def side(s):return 'L' if s>0 else 'R'
def move(x):return Matrix.Translation(V(x))
def rot(axis,x):return Matrix.Rotation(x,4,axis)
def pivot(p,r):return move(p)@r@move(-V(p))
def axispt(p,x,f=.61):
    a=p['axis']
    l,h,w=spline(a)(min(a[-1][0],max(a[0][0],x)))
    return V((x,0,(1-f)*l+f*h))
class Skeleton:
    def __init__(self,p,name,col):
        self.p=p;self.col=col;self.name=name
        dat=bpy.data.armatures.new(name+' • Osteology')
        self.ob=obj(name,dat,col)
        self.ob.show_in_front=False
        dat.display_type='OCTAHEDRAL'
        self.bones={};self.chains={}
        bpy.context.view_layer.objects.active=self.ob
        self.ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        self.plan()
        bpy.ops.object.mode_set(mode='OBJECT')
        self.ob.select_set(False)
        self.rest={b.name:b.matrix_local.copy() for b in dat.bones}
        self.inv={s:m.inverted() for s,m in self.rest.items()}
        self.parent={b.name:(b.parent.name if b.parent else None) for b in dat.bones}
        self.pa={n:(self.inv[n]@self.rest[a] if a else self.inv[n]) for n,a in self.parent.items()}
        self.ob['Species']=p['kind']
        self.ob['Stride m']=p['stride']
        self.ob['Stance fraction']=p['duty']
        self.ob['Reference']='See research/animals.md. Ribs and caudals are grouped animation controls.'
    def bone(self,n,a,b,parent=None):
        dat=self.ob.data
        o=dat.edit_bones.new(n)
        o.head=a; o.tail=b
        if parent: o.parent=dat.edit_bones[parent]
        self.bones[n]=(V(a),V(b))
        return n
    def chain(self,prefix,points,parent=None,register=True):
        chain=[]
        for i,(a,b) in enumerate(zip(points,points[1:])):
            parent=self.bone(prefix+f'.{i+1:02}',a,b,parent)
            chain.append(parent)
        if register:self.chains[prefix]=chain
        return parent
    def plan(self):
        p=self.p;mid=axispt(p,0);H=p['head'];U=p['skull']
        self.bone('sacrum',mid-X*.26,mid+X*.26)
        self.chain('tail',[axispt(p,x,.59) for x in np.linspace(0,p['axis'][0][0],p['ntail']+1)],'sacrum')
        chest=self.chain('dorsal',[axispt(p,x,.67) for x in np.linspace(0,p['neck'],8)],'sacrum')
        self.chain('cervical',[axispt(p,x,.61) if x<U else V((U,0,H)) for x in np.linspace(p['neck'],U,p['nneck']+1)],chest)
        self.bone('skull',(U,0,H),(p['axis'][-1][0],0,H+p['lip'][1]),self.chains['cervical'][-1])
        u,z=p['hinge'];v,h=p['chin']
        self.bone('jaw',(U+u,0,H+z),(U+v,0,H+h),'skull')
        for s in [-1,1]:
            label=side(s)
            for kind,part in [('gaze','eye'),('naris','nar')]:
                u,y,z,r=p[part];a=V((U+u,s*y,H+z))
                self.bone(kind+'.'+label,a,a+Y*s*r,'skull')
            for i in range(6):
                a,b=self.bones[self.chains['dorsal'][i]]
                self.bone('rib.'+label+'.'+str(i+1),a,a+V((-.054,s*.71,-.88))*p['hip']/2.91,self.chains['dorsal'][i])
            for part,profile in p['joints'].items():
                pts=[V((j[0],s*j[1],j[2])) for j in profile]
                girdle='pelvis' if part=='hind' else 'scapula'
                attach='sacrum' if part=='hind' else self.chains['dorsal'][4]
                a=self.bones[attach][0]
                self.bone(girdle+'.'+label,a,pts[0],attach)
                prefix=part+'.'+label
                end=self.chain(prefix,pts,girdle+'.'+label)
                count=3 if p['kind'] in ('Allosaurus','Stegosaurus') else 5
                for j in range(count):
                    a=pts[-2]+Y*(j-1.5)*s*.052
                    b=pts[-1]+Y*(j-1.7)*s*.091
                    self.bone(prefix+'.digit'+str(j+1),a,b,end)
        from animals.armour import extra_bones
        extra_bones(self)
        self.axial=list(reversed(self.chains['tail']))+['sacrum']+self.chains['dorsal']+self.chains['cervical']+['skull']
    def bind(self,o):
        o.parent=self.ob
        m=o.modifiers.new('Musculoskeletal deformation','ARMATURE')
        m.object=self.ob;m.use_deform_preserve_volume=True
        return o
    def rigid(self,o,bone):
        if len(o.vertex_groups)==0:
            o.vertex_groups.new(name=bone).add(list(range(len(o.data.vertices))),1.,'REPLACE')
        self.bind(o)
    def weight(self,o,v,limbs,axial):
        # At most two weights along a chain, smoothly blended into shoulder and hip.
        x,y,z=v.T
        def pairs(names,q,w,op):
            t=np.array([op(a,b) for a,b in [self.bones[n] for n in names]])
            idx=np.searchsorted(t,q)
            a=np.clip(idx-1,0,len(t)-1);b=np.clip(idx,0,len(t)-1)
            h=np.clip((q-t[a])/np.maximum(1e-5,t[b]-t[a]),0,1)
            h=h*.53+.47*h*h*(3-2*h)
            ids=np.where(w>.001)[0]
            order=np.argsort(idx[ids]);ids=ids[order]
            lo=np.searchsorted(idx[ids],np.arange(len(t)+2))
            for j,n in enumerate(names):
                sub=ids[lo[j]:lo[j+2]]
                f=np.where(a[sub]==j,1-h[sub],0)+np.where(b[sub]==j,h[sub],0)
                val=np.rint(w[sub]*f*128).astype('i')
                g=o.vertex_groups.new(name=n)
                order=np.argsort(val)
                bs=np.searchsorted(val[order],np.arange(1,130))
                for k,(l,r) in enumerate(zip(bs,bs[1:])):
                    if r>l:g.add(sub[order[l:r]].tolist(),(k+1)/128,'REPLACE')
        pairs(self.axial,x,axial,lambda a,b:(a.x+b.x)*.5 if b.x!=pmax(self.p) else a.x+.03)
        for part,f in limbs.items():
            for s in [-1,1]:
                pairs(self.chains[part+'.'+side(s)],-z,f*(s*y>0),lambda a,b:-(a.z+b.z)*.5)
        self.bind(o)
def pmax(p):return float(np.float32(p['axis'][-1][0]))
def build_animal(p,name,ind=0,res=.95,detail=True):
    col=group(name+' • '+p['kind'],group('Animals'))
    sk=Skeleton(p,name,col)
    body,v,limbs,axial=integument.create(p,name+' • hide',col,res,ind)
    sk.body=body
    sk.weight(body,v,limbs,axial)
    # A shallow thoracic breath on the ribcage and delayed bolus along the gullet.
    body.shape_key_add(name='Rest')
    b=body.shape_key_add(name='Respiration')
    x,y,z=v.T
    d=p['chest']
    inhale=np.exp(-((x-d*.53)/(d*.355))**2)*axial*fade(p['hip']*1.21,p['hip']*.79,z)
    v1=v.copy();v1[:,1]+=inhale*y*.032;v1[:,2]-=inhale*.038
    b.data.foreach_set('co',v1.astype('f').ravel())
    for t in np.arange(0,121,.5):
        key(b,'value',.5+.45*sin(t*(1.285+ind*.061)+.6*sin(t*.43)+ind*3.336),t)
    if ind in [0,1,4]:
        t0={0:46.66,1:78.82,4:57.08}[ind]
        for j in range(3):
            segment=body.shape_key_add(name='Gullet '+str(j+1))
            cx=p['skull']-(.14+.225*j)*p['eye'][3]/.036
            r=axispt(p,cx,.53)
            delta=np.exp(-((x-cx)/.156)**2)*fade(r.z+.02,r.z-.135,z)*axial
            w=v.copy();w[:,2]-=delta*.027
            segment.data.foreach_set('co',w.astype('f').ravel())
            for t,factor in [(-.245,0),(0,1),(.252,0)]:key(segment,'value',factor,t0+t+.184*j)
    sk.parts=anatomy.head(p,col,ind,detail)
    if p['kind']!='Allosaurus':sk.parts.update(anatomy.feet(p,col))
    from animals.armour import special
    special(sk)
    for n,items in sk.parts.items():
        for ob in items:sk.rigid(ob,n)
    return sk
