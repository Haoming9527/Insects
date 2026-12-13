"""Check the beetle's nearest grasp on the leaf in the leaf's own space."""
from pathlib import Path
import bpy,sys,os
sys.path.insert(0,os.getcwd())
from project import *
from world.close import fern,rachis
from geometry import V,Z,clamp
import numpy as np
from mathutils.bvhtree import BVHTree
s=start();ctrl=fern();src=bpy.data.objects['Traveller • beetle']
leaf=bpy.data.objects['Fern • frond and venation'].data
surface=BVHTree.FromPolygons([v.co for v in leaf.vertices],[p.vertices[:] for p in leaf.polygons],all_triangles=False)
feet=sorted([o for o in src.children if 'tarsus' in o.name],key=lambda x:x.name)
data=[]
for f in range(433,553):
    s.frame_set(f)
    t=seconds(f)
    d={}
    for j,ob in enumerate(feet):
        side=-1 if ob.location.y<0 else 1
        i=j%3;u=i-1
        phase=(min(t*2.462,56.57)+i*.5+(.5 if side==1 else 0.))%1.
        swing=clamp((phase-.626)/.374)
        tib=ob.children[0]
        tip=V(tib['toe_m'])
        trans=src.matrix_local@ob.matrix_local@tib.matrix_local
        pt=trans@tip
        contact=surface.ray_cast(V((pt.x,pt.y,.04)),-Z,.08)[0]
        err=(pt.z-contact.z)*1000 if contact is not None else 100.
        d[j]=err
        data.append([f,j,err,swing,pt.x*1000,pt.y*1000,pt.z*1000])
    if f in (433,451,489,512,544,552):print(f, np.round(list(d.values()),2))
a=np.array(data);result=[]
for row in [a,a[a[:,3]==0.],a[a[:,3]>0]]:
    v=row[:,2];z=v[v!=100.]
    print(len(v),'trial',len(z),'hit',float(np.mean(z<-.36)),np.round(np.percentile(z,[0,5,25,50,75,95,100]),3))
np.savetxt('logs/tarsi.csv',a,delimiter=',',header='frame,leg,tip_above_mm,swing,x,y,z',fmt='%.6f')
