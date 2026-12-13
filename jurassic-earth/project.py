"""Shared scene, editorial and coordinate conventions. One metre per unit."""
import bpy, sys, json, pathlib, os, math
ROOT=pathlib.Path(__file__).resolve().parent
if sys.version_info[:2]==(3,12):
    sys.path.insert(0,str(ROOT/'.deps'))
def path(name): return str(ROOT/name)
def read(name): return json.loads((ROOT/name).read_text())
FPS=24
edit=read('config/edit.json')
def frame(t): return round(t*FPS)+1
def seconds(f): return (f-1)/FPS
def shot(t): return max(0,sum(t>=a for a,b,c in edit)-1)
def group(name,parent=None):
    g=bpy.data.collections.get(name)
    if not g:
        g=bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(g)
    return g
def start():
    sc=bpy.context.scene
    # Operate only on an explicitly created starter or fresh file.
    assert not bpy.data.filepath or pathlib.Path(bpy.data.filepath).parent==ROOT/'checkpoints'
    for ob in list(sc.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    for g in list(bpy.data.collections):
        if not g.objects: bpy.data.collections.remove(g)
    sc.name='EARTH  |  Morrison basin'
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=1
    sc.render.engine='CYCLES'
    sc.render.fps=FPS
    sc.render.fps_base=1
    sc.render.resolution_x=3840
    sc.render.resolution_y=2160
    sc.render.resolution_percentage=100
    sc.frame_start=1
    sc.frame_end=2880
    sc.timeline_markers.clear()
    for t,name,act in edit: sc.timeline_markers.new(name,frame=frame(t))
    sc.render.use_persistent_data=True
    sc.render.film_transparent=False
    sc.cycles.samples=64
    sc.cycles.max_bounces=6
    sc.cycles.diffuse_bounces=2
    sc.cycles.glossy_bounces=3
    sc.cycles.transmission_bounces=4
    sc.cycles.volume_bounces=0
    sc.cycles.sample_clamp_indirect=4
    sc.cycles.use_adaptive_sampling=True
    sc.cycles.use_denoising=True
    sc.render.use_motion_blur=True
    sc.render.motion_blur_shutter=.41
    sc.view_settings.view_transform='AgX'
    sc.view_settings.look='AgX - Medium High Contrast'
    sc.render.filepath='//../renders/Earth_'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.color_depth='16'
    sc['age_Ma']=150.0
    sc['frame_origin']='1 = 0s  |  24 fps'
    sc['drainage']='World +Y runs downstream to the southeast'
    for nm in ['Cameras','Basin','River','Biosphere','Geological time','Atmosphere','Animals','Field laboratory']:
        group(nm)
    return sc
def checkpoint(file):
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=path(file),compress=True)
