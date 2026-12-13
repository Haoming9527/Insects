"""Audit the stored master in a separate headless Blender process.

Count real datablocks separately from places where an instanced prototype is
used. Evaluated faces include instances at full viewport visibility with the
render subdivision levels copied to the evaluation copy. No file is saved.
"""
from pathlib import Path
from collections import Counter
import json,bpy,hashlib,sys,os,time,resource,math
root=Path(__file__).resolve().parents[1]
resources=root/'documentation'
resources.mkdir(exist_ok=True)
s=bpy.context.scene
b=bpy.data
assert len(b.scenes)==1 and s.camera and s.frame_end==2880
arm={o.name:dict(genus=o.get('Species'),bones=len(o.data.bones),groups=[(c.name,len(c.bones)) for c in o.data.collections]) for o in s.objects if o.type=='ARMATURE'}
for n,q in arm.items():
    assert sum(x[1] for x in q['groups'])==q['bones'],n
fauna=Counter([o['Animal'] for o in s.objects if o.get('Animal')])
for a in arm.values():fauna[a['genus']]+=1
stands={o.name:int(o.get('population',0)) for o in s.objects if o.get('category')=='plants'}
hero=Counter()
for o in s.objects:
    if o.get('habit'):hero[str(o['habit'])]+=o.get('population',1)
    if o.get('plant_count'):hero['Foreground at the forest edge']+=int(o['plant_count'])
    if o.name.startswith('Tree fern • woody base'):hero['Forest edge tree ferns']+=1
    if o.name=='Bank conifer • browsed shoot':hero['Browsed conifer']+=1
    if o.name=='Fern • stem bend':hero['Macro fern']+=1
terrain=s.objects['Morrison • channel belt']
data=dict(filename=Path(b.filepath).name,sha256=hashlib.sha256(Path(b.filepath).read_bytes()).hexdigest(),
    blender_inspection=bpy.app.version_string,
    saved_frame=s.frame_current,saved_camera=s.camera.name,
    channels=[d.name for d in b.texts],scene=s.name,metres_per_unit=s.unit_settings.scale_length,
    landscape_bounds_xy=[[min(v[i] for v in terrain.bound_box),max(v[i] for v in terrain.bound_box)] for i in [0,1]],
    terrain_quads=len(terrain.data.polygons),fauna=dict(fauna),individuals=sum(fauna.values()),
    dinosaur_rigs=arm,articulated_bones=sum(a['bones'] for a in arm.values()),
    planted_instances=sum(stands.values()),stands=stands,explicit_plant_counts=dict(hero),
    procedural_plants=sum(stands.values())+sum(hero.values()),
    unexpanded_vertices=sum(len(m.vertices) for m in b.meshes),unexpanded_polygons=sum(len(m.polygons) for m in b.meshes),
    scene_objects=len(s.objects),object_types=dict(Counter(o.type for o in s.objects)),
    mesh_datablocks=len(b.meshes),used_mesh_datablocks=sum(m.users>0 for m in b.meshes),
    material_datablocks=len(b.materials),used_materials=sum(m.users>0 for m in b.materials),actions=len(b.actions),
    animation_keys=sum(len(c.keyframe_points) for a in b.actions for c in a.fcurves) if bpy.app.version[0]<5 else None,
    cameras=len(b.cameras),cover_cameras={o.name:o['Cover frame'] for o in s.objects if o.get('Cover frame')},
    node_groups=len(b.node_groups),shape_keys=sum(len(k.key_blocks)-1 for k in b.shape_keys),
    images=[i.name for i in b.images if i.type!='RENDER_RESULT'],linked_files=[p.filepath for p in b.libraries],
    markers=[dict(camera=m.camera.name,frame=m.frame) for m in sorted(s.timeline_markers,key=lambda q:q.frame) if m.camera],
    evaluated=[])
assert not data['linked_files']
cuts=json.loads((root/'caches/edit_map.json').read_text())
assert all(x=={'camera':d['camera'],'frame':d['frame']} for x,d in zip(data['markers'],cuts,strict=True))
assert len(set((d['camera'] for d in cuts)))==len(cuts)
# This is an evaluation copy. Unmute distant cells for the density census.
for o in s.objects:
    for m in o.modifiers:
        m.show_viewport=m.show_render
        if m.type=='SUBSURF':m.levels=m.render_levels
def report(f):
    s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    instances=Counter()
    prototype=Counter()
    ninst=0; total=0;shown=0;meshes=0;expanded=0;count=0
    for a in dg.object_instances:
        o=a.object
        if o.type!='MESH':continue
        faces=len(o.data.polygons)
        total+=faces
        count+=1
        if a.is_instance:
            instances[a.parent.name if a.parent else 'Unparented']+=1
            prototype[o.name]+=1
            ninst+=1
            expanded+=faces
        else:meshes+=1
        if not o.hide_render and (not a.is_instance or not a.parent or not a.parent.hide_render):
            shown+=faces
    return dict(frame=f,camera=s.camera.name,evaluated_mesh_items=count,base_items=meshes,
        evaluated_polygons=total,polygons_excluding_render_hidden_objects=shown,polygons_from_instances=expanded,
        instances=ninst,instancers=dict(instances),distinct_instanced_objects=len(prototype))
for f in (829,1247,2034,2374,2473):
    stats=report(f)
    print('CENSUS',f,stats['instances'],stats['evaluated_polygons'],flush=True)
    data['evaluated'].append(stats)
for cut in cuts:
    for f in [cut['frame'],cut['last']]:
        s.frame_set(f)
        assert s.camera.name==cut['camera'],f
        assert all(math.isfinite(x) for row in s.camera.matrix_world for x in row)
        assert s.camera.data.dof.focus_distance>0
out=resources/'scene.json'
out.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
print('INVENTORY',out,flush=True)
