"""Bake short-range visibility for the recesses of the three exoskeletons."""
from scene import *
from mathutils.bvhtree import BVHTree
def bake(s):
    s.frame_set(1)
    for root in (o for o in s.objects if (not o.parent and o.type=='EMPTY' and 'Across' not in o.name)):
        parts=[o for o in root.children_recursive if o.type=='MESH' and 'wing ' not in o.name]
        verts=[];faces=[]
        for ob in parts:
            k=len(verts)
            verts.extend(ob.matrix_world@p.co for p in ob.data.vertices)
            faces.extend(tuple(k+i for i in p.vertices) for p in ob.data.polygons)
        tree=BVHTree.FromPolygons(verts,faces)
        dirs=[V((sqrt(1-z*z)*cos(i*2.39996),sqrt(1-z*z)*sin(i*2.39996),z)) for i,z in enumerate(np.linspace(-.956,.956,20))]
        at=0
        for ob in parts:
            rot=ob.matrix_world.to_3x3()
            shade=[]
            reach=1.66 if 'Verdigris' in root.name else 3.08
            for v in ob.data.vertices:
                n=rot@v.normal
                p=verts[at]+n*.009
                at+=1
                hit=0
                for d in dirs:
                    c=n.dot(d)
                    if c<=.025:continue
                    r=tree.ray_cast(p,d,reach)[3]
                    if r is not None:hit+=c*(1.-r/reach)
                shade.append(min(1.,max(.28,1.-hit*.135)))
            attrib(ob.data,'occlusion',shade)
        print('Baked',root.name,at,flush=True)
