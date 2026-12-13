"""Package an editable, script-independent Blender scene with a bound edit."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from project import *
from cinematography.lenses import lens,look

def chapter(armature):
    # A pose artist can isolate individual kinetic chains in Edit or Pose mode.
    default=list(armature.collections)
    families={
       '01   Spine':('sacrum','dorsal','rib'),
       '02   Neck and head':('cervical','skull','jaw','gaze','naris'),
       '03   Caudals':('tail',),
       '04   Forelimbs':('fore','scapula','humerus','carpus','hand','finger'),
       '05   Hindlimbs':('hind','pelvis'),
       '06   Dermal armour':()
    }
    made={}
    for bone in armature.bones:
        prefix=bone.name.split('.')[0].lower()
        name=next((family for family,bases in families.items() if prefix in bases),'06   Dermal armour')
        if name not in made:made[name]=armature.collections.new(name)
        made[name].assign(bone)
        for g in default:g.unassign(bone)
    for g in default:
        if not len(g.bones):armature.collections.remove(g)

def guide(scene,cuts,plates):
    def add(title,text):
        d=bpy.data.texts.new(title)
        d.write(text.strip()+'\n');d.use_fake_user=True;d.cursor_set(0,character=0)
        return d
    intro=add('01   READ ME',"""
E A R T H     /     150 MILLION YEARS AGO

The Morrison floodplain     •     a one-day reconstruction

Time            24 fps, frames 1–2880 inclusive
Units           1 unit = 1 metre
Frame 829       Ochre above the ford
Frames 553–1032 The continuous ascent
Frame 2095      Rain on Ember's brow
Frame 2374      Sunset at the crossing

Scrub the timeline to change cameras. Use Numpad 0 to leave or
return to the active camera. The timeline markers carry the edit.
Switch on overlays to inspect armatures and scene guides. Use
local view on an animal collection for faster pose editing. Far
canopy instances are disabled in the viewport for interactivity.
Enable the modifier monitor in Biosphere to see that outer stand.

All seven dinosaurs have local armatures, vertex groups, actions
and geometry. Rib chains, necks, caudals, jaws, eyes and limbs can
be isolated in Bone Collections. The armature bone count is an
animation control count, not a fossil vertebra count.

The world and lights carry the day. Rain, mist, sediment, prints,
water, swaying stems, feeding branches and the motion of small
animals use keys, shape keys, materials and Geometry Nodes.
See 03   FIELD CONTROLS for the main entry points.

Nothing in this file needs a startup script, linked library, cloud
asset or external texture. The separate audio mix, display grade
and titles are applied in post. Use render.py and compose.py from
the source project to reproduce the print, or F12 for a plate.
See the supplied guide for dependencies and the hardware profile.

This is a scientific illustration. Some organisms are broad
analogues. Exact soft tissue, colour, movements, weather and
social encounters are conjectural. Read the evidence register
for references and distinctions.
""")
    rows=['E A R T H     /     CAMERA NEGATIVE','',
          'Frames        Time in      Camera']
    for d in cuts:
        f=d['frame']-1
        rows.append(f"{f+1:04d} – {d['last']:04d}   {f//1440:02d} {f//24%60:02d} {f%24:02d}     {d['camera']}")
    rows+=['','Additional unbound cover cameras','']
    for a in plates:rows.append(f"{a['frame']:04d}          {a['lens']:7.3f} mm   {a['name']}")
    add('02   EDIT AND COVERS','\n'.join(rows))
    rows=['E A R T H     /     FIELD CONTROLS','',
          'DINOSAURS      Position and action live on the armature','']
    for o in scene.objects:
        if o.type=='ARMATURE':
            rows.append(f"{o.name:<14} {o.get('Species',''):<16} {len(o.data.bones):3d} controls")
    rows+=['','BIOSPHERE      Growth, Form and Phyllotaxis are point attributes',
           '               Natural selection instances the prototype library',
           '               Scene Time drives the travelling wind field','']
    rows+=[f"{o.name:<38}  {o['population']:6d}" for o in scene.objects if o.get('population') and o.get('category')]
    rows+=['','LIGHT          World nodes and Sun • shaft light',
           'FOG            River mist • boundary, Early light • suspended moisture',
           'LEVEL          The ford • water table',
           'RAIN           Showers and the Forest edge collections',
           'GEOLOGY        Geological time, strata and fossil',
           'MOVEMENT       Baked from the agents in simulation/behaviour.py',
           'TERRAIN        Regenerate from world/land.py and hydrology.py',
           'CAST           See the source edit map, motion and contact caches',
           'AUDIO          audio/mix/Earth_Stereo.wav starts at frame 1']
    add('03   FIELD CONTROLS','\n'.join(rows))
    for area in [a for x in bpy.data.screens for a in x.areas]:
        if area.type=='TEXT_EDITOR':area.spaces.active.text=intro

def finalize(s):
    assert not bpy.data.libraries
    cuts=read('caches/edit_map.json')
    assert len(cuts)==len([m for m in s.timeline_markers if m.camera])
    assert all(s.objects.get(d['camera']) for d in cuts)
    plates=read('config/covers.json')
    for plate in plates:
        cam=lens(plate['name'])
        look(cam,plate['eye'],plate['aim'],plate['lens'],plate['stop'])
        cam['Cover frame']=plate['frame']
        cam['Purpose']='Additional photographic composition • outside the edit'
    guide(s,cuts,plates)
    s['Field notes']='Text Editor  /  01   READ ME'
    s['Camera markers']=len(cuts)
    s['Project']='EARTH   /   150 MILLION YEARS AGO'
    s['Simulation']='Native actions, geometry keys and point attributes'
    s.render.filepath='//../renders/viewport/Earth_'
    s.render.image_settings.file_format='OPEN_EXR'
    s.render.image_settings.exr_codec='PIZ'
    s.render.image_settings.color_depth='16'
    s.render.image_settings.color_mode='RGB'
    s.render.motion_blur_shutter=.387
    import _cycles
    cy=s.cycles
    cy.use_denoising=bool(_cycles.with_openimagedenoise)
    cy.samples=64
    cy.adaptive_min_samples=8;cy.adaptive_threshold=.023
    cy.max_bounces=4;cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.transmission_bounces=3
    s.sync_mode='FRAME_DROP'
    for o in s.objects:
        if o.type=='ARMATURE':chapter(o.data)
        if o.name=='Canopy • distance':o.modifiers[0].show_viewport=False
        if o.type=='CAMERA':
            o.data.display_size=.23
            o.data.show_passepartout=True
            o.data.passepartout_alpha=1.
        if o.select_get():o.select_set(False)
    s.frame_set(829)
    assert s.camera.name=='At the feet of giants',s.camera.name
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.camera=s.camera
                space.clip_start=.006;space.clip_end=6500.
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=14.
                space.region_3d.view_location=(-7.,0.,4.8)
                space.region_3d.view_distance=9.
                space.overlay.show_overlays=False
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'
                space.shading.show_cavity=True;space.shading.cavity_type='WORLD'
                space.shading.show_specular_highlight=True
    bpy.context.view_layer.objects.active=s.objects['Ochre']
    s.objects['Ochre'].select_set(True)
    (ROOT/'blender').mkdir(exist_ok=True)
    checkpoint('blender/Jurassic_Earth_Master.blend')
    print('MASTER',s.camera.name,len(s.objects),len(cuts),len(plates),flush=True)
if __name__=='__main__':finalize(bpy.context.scene)
