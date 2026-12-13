"""Evaluate baked control motion in Blender, independently of the simulation.

Run in Blender 4.0.2 with a factory startup. Append only armatures from the
saved master. The full production scene is left untouched.
"""
import sys,json,math,bpy,os
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from project import *
from animals.profiles import species
from simulation.behaviour import Agent,cast
from world.hydrology import ground
import numpy as np
s=bpy.context.scene
master=ROOT/'blender/Jurassic_Earth_Master.blend'
measure={}
with bpy.data.libraries.load(str(master),link=False) as (src,dst):
    dst.objects=[a[1] for a in cast]
for ob in dst.objects:s.collection.objects.link(ob)
contacts=read('caches/contacts.json')
agents=[]
steps=[]
for row in cast:
    a=Agent(row,species[row[0]])
    a.trace=np.load(path('caches/'+a.name+'_behaviour.npz'))['states']
    a.travel=a.trace[:,0]
    ob=bpy.data.objects[a.name]
    speed=a.trace[0:2880,1]
    events=[k for k in contacts if k['actor']==a.name]
    design_length=a.p['axis'][-1][0]-a.p['axis'][0][0]
    data={
        'genus':a.p['kind'],'body_axis_x_m':float(design_length*a.size),'size_factor':a.size,
        'hip_m':a.size*a.p['hip'],'stride_m':a.stride,'duty':a.duty,'max_speed_m_s':float(speed.max()),
        'max_froude':float(speed.max()**2/(9.81*a.size*a.p['hip'])),
        'peak_abs_tangential_acceleration_m_s2':float(np.abs(np.diff(speed)*24).max()),
        'advance_m':float(a.travel[2879]-a.travel[0]),'footfalls':len(events),
        'key_step':int(ob['Bake interval'])}
    measure[a.name]=data
    agents.append((ob,a))
    for limb in a.p['joints']:
        for side,letter in [(-1,'R'),(1,'L')]:
            steps.append((ob,a,limb,side,ob.pose.bones[f'{limb}.{letter}.04']))
rows={name:[] for name in measure}
for f in range(1,2881):
    s.frame_set(f)
    t=seconds(f)
    for ob,a,limb,side,foot in steps:
        d=float(a.travel[f-1])
        # Test interior stance. Blended touchdown/release, stopping and
        # Cinder's separately choreographed lowering phase are not locks.
        if a.trace[f-1,1]<.10 or a.name=='Cinder' and 98.6<t<111.6:continue
        k=d/a.stride-a.phase(limb,side)
        phase=k%1.
        if not .047<phase<a.duty-.047:continue
        q=a.locked(limb,side,(math.floor(k)+a.phase(limb,side))*a.stride)
        q.z+=a.p['joints'][limb][-2][2]*a.size
        r=ob.matrix_world@foot.head
        error=q-r
        rows[a.name].append([f,math.hypot(error.x,error.y),abs(error.z)])
def mmstats(errors):
    return {k:round(float(np.percentile(errors,q))*1000.,6) for q,k in [(50,'median_mm'),(95,'p95_mm'),(100,'max_mm')]}
for k,data in rows.items():
    data=np.asarray(data)
    a=measure[k]
    a.update(samples=len(data),horizontal=mmstats(data[:,1]),vertical=mmstats(data[:,2]),worst_horizontal_frame=int(data[np.argmax(data[:,1]),0]))
    print(k,a['horizontal'],a['vertical'],a['worst_horizontal_frame'],flush=True)
c={int(k):v for k,v in read('caches/camera.json').items()}
def lens_data(frames):
    centres=np.array([c[f][0] for f in frames]);aim=np.array([c[f][1] for f in frames])
    focus=np.linalg.norm(centres-aim,axis=1)
    shift=np.linalg.norm(np.diff(centres,axis=0),axis=1)
    return dict(frames=len(frames),start_m=centres[0].tolist(),end_m=centres[-1].tolist(),path_length_m=float(sum(shift)),
        peak_centre_speed_m_s=float(24*max(shift)),near_target_distance_m=float(min(focus)),
        far_target_distance_m=float(max(focus)),focal_length_range_mm=[float(min(c[f][2] for f in frames)),float(max(c[f][2] for f in frames))])
report=dict(
    method='24 Hz master-armature action evaluation vs the locked ground datum at each foot control. Exclude speeds below 0.10 m/s, the outer 4.7% of a stride at each end of stance and the independent rest pose. Errors describe controls, not skin.',
    agents=measure,events=len(contacts),ascent=lens_data(range(553,1033)),full_cameras=lens_data(range(1,2881)),
    join_delta_m=math.dist(c[552][0],c[553][0]),join_lens_delta_mm=c[553][2]-c[552][2])
# Omitting aggregate path lengths across edits prevents a meaningless speed.
for q in ['path_length_m','peak_centre_speed_m_s','near_target_distance_m','far_target_distance_m']:del report['full_cameras'][q]
(ROOT/'documentation/mechanics.json').write_text(json.dumps(report,indent=2)+'\n')
print(report['ascent'],flush=True)
