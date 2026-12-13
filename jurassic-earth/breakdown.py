"""Build original 3D lab photography to intercut with film material.

Author with Blender 4.0.2 from a factory file. The model, pose sequence,
survey and route caches come from the main study. Camera frames 481–540
and 601–720 are replaced by real movie plates by tools/cut_lab.py.
"""
import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from project import *
from animals.profiles import D
from animals.skeleton import build_animal
from animals.locomotion import bake
from simulation.behaviour import Agent,cast
from world.hydrology import ground
from cinematography.exhibit import *
from cinematography import osteology as bone

offset=366
def actor():
    a=Agent(cast[0],D)
    a.trace=np.load(path('caches/Ochre_behaviour.npz'))['states']
    a.travel=a.trace[:,0]
    rig=build_animal(D,'Ochre',0,.96,True)
    bake(rig,a,2,16.,42.)
    for act in bpy.data.actions:
        for fc in act.fcurves:
            for k in fc.keyframe_points:
                k.co[0]-=offset
                k.handle_left[0]-=offset;k.handle_right[0]-=offset
            fc.update()
    return rig

def watch(s,rig):
    e=group('Field laboratory')
    motion=read('caches/motion.json')['Ochre']
    def point(f,index):
        h=(f-1+offset)/3.
        a=math.floor(h);b=math.ceil(h)
        return V(motion[str(a*3)][index]).lerp(V(motion[str(b*3)][index]),h-a)
    names=['Measurements','Skeletal model','Muscle groups','Articulation','Foot locking','Integument','Topography','Behaviour','Impact • film plate','Wireframe','Render • film plate','Grade • film plate']
    for i,tag in enumerate(names):
        first=i*60+1;last=first+59
        cam=lens('%02d  '%(i+1)+tag)
        mark=s.timeline_markers.new(cam.name,frame=first);mark.camera=cam
        for f in range(first,last+1):
            u=(f-first)/59.
            hip=point(f,2);head=point(f,0)
            if i==0:
                at=V((.861-.47*u,-1.512+.173*u,2.781-.216*u))
                target=V((-.117-.044*u,-.107,.159))
                fl=37.;stop=10
            elif i==1:
                target=hip+V((1.34-3.05*u,0,1.72+.18*u))
                at=target+V((6.12-3.51*u,-12.942-7.35*u,1.93-.52*u))
                fl=43.-16.47*u;stop=7.1
            elif i==2:
                target=hip+V((1.36+.19*u,0,2.145))
                at=target+V((-2.81+3.48*u,-7.981,.976+.539*u))
                fl=43.1;stop=11.
            elif i==3:
                target=hip+V((1.423+.219*u,0,2.071))
                at=target+V((1.46-2.734*u,-10.72,1.49-.724*u))
                fl=42.;stop=8.
            elif i==4:
                target=hip+V((1.477,.0,.892))
                at=target+V((.035-.266*u,-7.81,-.497+.247*u))
                fl=54.;stop=8.
            elif i==5:
                target=head+V((.247,.0,-.073))
                at=target+V((.67-.581*u,-1.532,.244-.197*u))
                fl=57.2;stop=8.
            elif i==9:
                s.frame_set(f)
                focus=rig.ob.matrix_world@rig.ob.pose.bones['gaze.R'].head
                target=focus+V((.09-.041*u,0.,-.018))
                at=target+V((.231-.178*u,-.964+.191*u,.093-.122*u))
                fl=76.+41.*u;stop=15.1
            elif i==6:
                target=V((-.48+.542*u,.095,.151))
                at=target+V((3.17-2.11*u,-6.16,4.3+1.533*u))
                fl=38.1;stop=7.1
            elif i==7:
                target=V((.057-.587*u,-.11,.07))
                at=target+V((-1.064+.78*u,-4.51+2.567*u,7.671-.389*u))
                fl=33.5+3.14*u;stop=7.1
            else:
                target=head+V((.321-.063*u,.0,-.082))
                at=target+V((1.06-.64*u,-1.367-.211*u,.108+.244*u))
                fl=59.5;stop=9.
            look(cam,at,target,fl,stop)
            for field,ref in [('location',cam),('rotation_quaternion',cam),('focus_distance',cam.data.dof),('lens',cam.data)]:
                ref.keyframe_insert(data_path=field,frame=f)
    s.frame_set(93)
    print('STUDIO',s.camera.name,s.frame_current,flush=True)

def marks():
    col=group('05   Locked planting',group('Field laboratory'))
    events=read('caches/contacts.json')
    ink=plain('Ground contact','e09a34',.421,Emission_Color='ff9731',Emission_Strength=.91)
    tint=plain('Reference plane','438890',.531,Emission_Color='65949a',Emission_Strength=.59)
    for e in events:
        if e['actor']!='Ochre' or not 23.<e['t']<29.7:continue
        m=Mesh()
        rad=.287 if e['limb']=='fore' else .429
        for a in [rad,rad+.033]:
            m.tube([V((a*cos(t),a*sin(t)*.87,0)) for t in np.linspace(0,2*pi,81)],.0087,0,5)
        m.tube([V((0,-1.164,0)),V((0,1.164,0))],.0038,1,6)
        ob=m.build('Contact • '+str(round(e['t'],2)),[ink,tint],col,at=(e['point'][0],e['point'][1],e['point'][2]+.012))
        f0=frame(e['t'])-offset
        if f0>300:ob.hide_render=True;ob.hide_viewport=True;continue
        expose(ob,[(max(241,f0),300)])
        for f,r in [(f0-1,.23),(f0+3,1.12),(f0+6,1.)]:
            ob.scale=(r,r,r);ob.keyframe_insert(data_path='scale',frame=f)


def build():
    s=start()
    rig=actor()
    studio(s)
    c=group('Field laboratory')
    materials=bone.pigments()
    for o in bone.specimen(materials[0]):expose(o,[(1,60)])
    for o in bone.bones(rig,materials[0]):expose(o,[(61,180)])
    for o in bone.muscles(rig,materials[1]):expose(o,[(121,180)])
    for o in bone.controls(rig,materials[2]):expose(o,[(181,240)])
    for o in rig.col.objects:
        if o.type=='MESH':expose(o,[(241,360)])
    model=rig.body
    study=copy_body(model,ghost('Contour • soft tissue','73b7bf'),c,'Translucent contour • Ochre')
    expose(study,[(181,240)])
    fascia=copy_body(model,ghost('Anatomy • outer contour','a14c39'),c,'Interpreted fascia')
    expose(fascia,[(121,180)])
    wire=copy_body(model,topology(),c,'Topology • Ochre')
    expose(wire,[(541,600)])
    # Other components remain visible with the rendered mesh.
    for o in rig.col.objects:
        if o.type!='MESH' or o==model:continue
        expose(o,[(241,360),(541,600)])
    reveal(model.data.materials[0])
    marks()
    boards()
    watch(s,rig)
    s['Technical short']='48-fold time compression on the route chart. Bone and muscle meshes are illustrative.'
    checkpoint('blender/Anatomy_of_the_Film.blend')
if __name__=='__main__':build()
