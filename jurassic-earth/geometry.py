"""Indexed mesh tools. Loft rings, swept profiles and procedural instance fields."""
import bpy
from project import group
from mathutils import Vector as V, Matrix, Quaternion, Euler
import math, numpy as np
from math import sin,cos,pi,sqrt,atan2
Z=V((0,0,1)); Y=V((0,1,0)); X=V((1,0,0))
def clamp(t): return max(0.,min(1.,t))
def smooth(t):
    t=clamp(t)
    return t*t*(3-2*t)
def ramp(a,b,t): return smooth((t-a)/(b-a))
def key(obj,prop,value,t,idx=-1):
    from project import frame
    if idx==-1: setattr(obj,prop,value)
    else: getattr(obj,prop)[idx]=value
    obj.keyframe_insert(data_path=prop,index=idx,frame=frame(t))
def obj(name,data=None,col='Basin',at=(0,0,0)):
    o=bpy.data.objects.new(name,data)
    if col:
        (group(col) if isinstance(col,str) else col).objects.link(o)
    o.location=at
    return o
def copy(o,at,col,name=None,scale=1.,angle=0.):
    x=obj(name or o.name,o.data,col,at)
    x.scale=(scale,)*3 if isinstance(scale,(int,float)) else scale
    x.rotation_euler[2]=angle
    return x
def fastmesh(name,verts,faces):
    m=bpy.data.meshes.new(name)
    v=np.array(verts,dtype='f',order='C')
    m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel())
    if isinstance(faces,np.ndarray):
        flat=np.ascontiguousarray(faces,dtype=np.int32).ravel()
        starts=np.arange(0,len(flat),faces.shape[-1],dtype=np.int32)
    else:
        from itertools import chain
        sizes=np.fromiter(map(len,faces),dtype=np.int32,count=len(faces))
        starts=np.cumsum(sizes,dtype=np.int32)-sizes
        flat=np.fromiter(chain.from_iterable(faces),dtype=np.int32,count=int(sizes.sum()))
    if len(starts):
        m.loops.add(len(flat))
        m.loops.foreach_set('vertex_index',flat)
        m.polygons.add(len(starts))
        m.polygons.foreach_set('loop_start',starts)
    m.update(calc_edges=True)
    return m
def make(name,verts,faces,materials=None,col='Basin',indices=None,sm=True,at=(0,0,0)):
    m=fastmesh(name,verts,faces)
    if materials:
        if isinstance(materials,bpy.types.Material): materials=[materials]
        for mat in materials: m.materials.append(mat)
    if indices is not None:
        m.polygons.foreach_set('material_index',np.asarray(indices,dtype=np.int32))
    if sm and len(faces):
        m.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    m.update()
    return obj(name,m,col,at)
def attrib(m,name,values,domain='POINT'):
    a=m.attributes.new(name,'FLOAT',domain)
    a.data.foreach_set('value',np.ascontiguousarray(values,dtype=np.float32).ravel())
    return a
def quads(n,m):
    q=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None,:]).ravel()
    return np.column_stack((q,q+m,q+m+1,q+1)).astype('i')
def sg(x,e):
    return math.copysign(abs(x)**e,x)
def sub(ob,levels=1):
    m=ob.modifiers.new('Finish • curvature','SUBSURF')
    m.levels=min(levels,1);m.render_levels=levels
    return ob
class Mesh:
    def __init__(self):
        self.v=[]; self.f=[]; self.ix=[]; self.tags={}
    def face(self,idx,mat=0):
        self.f.append(idx);self.ix.append(mat)
    def tag(self,name,start):
        self.tags.setdefault(name,[]).extend(range(start,len(self.v)))
    def patch(self,rows,mat=0,wrap=False,caps=False,flip=False):
        # Cross-section winds counterclockwise looking back down the path.
        start=len(self.v)
        rows=list(rows)
        n=len(rows[0])
        for i,row in enumerate(rows):
            a=len(self.v)
            self.v.extend(row)
            if i:
                for j in range(n if wrap else n-1):
                    k=(j+1)%n
                    q=(a+j-n,a+k-n,a+k,a+j)
                    self.face(q[::-1] if flip else q,mat)
        if caps:
            lo=tuple(range(start,start+n))[::-1]; hi=tuple(range(a,a+n))
            for f in (lo,hi): self.face(f[::-1] if flip else f,mat)
        return start
    def tube(self,pts,r,mat=0,n=8,up=None,tall=1,twist=0,cap=True):
        p=list(map(V,pts))
        r=[r]*len(p) if isinstance(r,(int,float)) else r
        rows=[]; u=V(up) if up is not None else None
        for i,(pt,rad) in enumerate(zip(p,r)):
            d=(p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
            if u is None or abs(u.dot(d))>.997:
                u=Y if abs(d.y)<.9 else X
            v=d.cross(u).normalized()
            u=v.cross(d).normalized()
            ry,rz=rad if isinstance(rad,(list,tuple)) else (rad,rad*tall)
            rows.append([tuple(pt+u*(ry*cos(twist+2*pi*j/n))+v*(rz*sin(twist+2*pi*j/n))) for j in range(n)])
        return self.patch(rows,mat,True,cap)
    def bulb(self,c,r,mat=0,n=12,m=8,rot=None,e=1):
        u,v,w=V(c),V(r),[]
        if rot is None: rot=Matrix.Identity(3)
        for j in range(m+1):
            b=pi*((j+.002)/(m+.004)-.5)
            row=[]
            for i in range(n):
                a=2*pi*i/n
                d=V((v.x*sg(cos(b)*cos(a),e),v.y*sg(cos(b)*sin(a),e),v.z*sg(sin(b),e)))
                row.append(tuple(u+rot@d))
            w.append(row)
        return self.patch(w,mat,True,True)
    def build(self,name,mats,col='Basin',sm=True,at=(0,0,0)):
        o=make(name,self.v,self.f,mats,col,self.ix if mats else None,sm,at)
        for g,ids in self.tags.items(): o.vertex_groups.new(name=g).add(ids,1,'REPLACE')
        return o
def objectloc(o,p):
    return o.matrix_world @ V(p)
def animate_hide(o,a,b):
    for t,on in ((a-1/24,True),(a,False),(b-1/24,False),(b,True)):
        key(o,'hide_render',on,t)
        key(o,'hide_viewport',on,t)
