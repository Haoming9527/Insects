"""Cycles batch worker. Run through tools/queue_render.py, or inside Blender.
Images are installed atomically. One journal row per completed frame.
"""
import os,sys,time,json,bpy,argparse,resource,math,shutil,datetime,hashlib
from pathlib import Path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from project import ROOT,read
import _cycles
def parser():
    ap=argparse.ArgumentParser()
    ap.add_argument('--profile',default='animatic')
    ap.add_argument('--start',type=int,default=1);ap.add_argument('--end',type=int,default=2880)
    ap.add_argument('--only',type=str)
    ap.add_argument('--folder',type=str)
    ap.add_argument('--samples',type=int)
    ap.add_argument('--width',type=int)
    ap.add_argument('--replace',action='store_true')
    ap.add_argument('--camera')
    ap.add_argument('--backend',default=os.getenv('GPU','OPTIX'))
    ap.add_argument('--file-stem',default='Earth_')
    ap.add_argument('--no-denoise',action='store_true')
    ap.add_argument('--motion',type=int)
    return ap
def events(path,row):
    with open(path,'a') as f:
        f.write(json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n')
        f.flush()
def setup(scene,opts,backend,denoise=True):
    p=bpy.context.preferences.addons['cycles'].preferences
    if backend!='CPU':
        p.compute_device_type=backend
        p.refresh_devices()
        for d in p.devices:d.use=d.type==backend
        assert any(d.use for d in p.devices),f'No {backend} device'
        scene.cycles.device='GPU'
    else:scene.cycles.device='CPU'
    active=[d.name for d in p.devices if d.use] if backend!='CPU' else ['CPU']
    cy=scene.cycles;r=scene.render
    r.engine='CYCLES';r.use_persistent_data=True
    cy.use_denoising=denoise and _cycles.with_openimagedenoise
    if cy.use_denoising:
        cy.denoiser='OPENIMAGEDENOISE'
        if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=backend!='CPU'
        cy.denoising_input_passes='RGB_ALBEDO_NORMAL'
    cy.max_bounces=4
    cy.diffuse_bounces=1
    cy.glossy_bounces=2
    cy.transmission_bounces=3
    cy.volume_bounces=0
    cy.sample_clamp_indirect=4.
    cy.use_animated_seed=False
    cy.use_adaptive_sampling=bool(opts['threshold'])
    if cy.use_adaptive_sampling:
        cy.adaptive_threshold=opts['threshold']
        cy.adaptive_min_samples=opts['min']
    cy.samples=opts['samples']
    r.resolution_percentage=100
    r.resolution_x=opts['width'];r.resolution_y=opts['width']*9//16
    r.use_motion_blur=bool(opts['motion_blur'])
    r.motion_blur_shutter=.387
    settings=r.image_settings
    fmt=opts['type']
    settings.file_format=fmt
    settings.color_depth=str(opts['depth'])
    settings.color_mode='RGB' if fmt!='OPEN_EXR_MULTILAYER' else 'RGBA'
    if 'EXR' in fmt:settings.exr_codec='PIZ'
    else:settings.compression=15
    if fmt=='OPEN_EXR_MULTILAYER':
        layer=scene.view_layers[0]
        for name in ['z','normal','vector','diffuse_direct','diffuse_indirect','diffuse_color','glossy_direct','glossy_indirect','glossy_color','transmission_direct','transmission_indirect','transmission_color','ambient_occlusion','cryptomatte_object','cryptomatte_material','cryptomatte_asset']:
            if hasattr(layer,'use_pass_'+name):setattr(layer,'use_pass_'+name,True)
        layer.pass_cryptomatte_depth=4
        for n in ['use_pass_volume_direct','use_pass_volume_indirect','denoising_store_passes','pass_debug_sample_count']:
            if hasattr(layer.cycles,n):setattr(layer.cycles,n,True)
    return active
def main():
    args=parser().parse_args(sys.argv[sys.argv.index('--')+1:])
    profile=args.profile
    settings=read('config/renders.json')[profile]
    directory=ROOT/(args.folder or 'renders/'+profile)
    directory.mkdir(parents=True,exist_ok=True)
    if args.width:settings['width']=args.width
    if args.samples:settings['samples']=args.samples
    if args.motion is not None:settings['motion_blur']=bool(args.motion)
    frames=[int(f) for f in args.only.split(',')] if args.only else range(args.start,args.end+1)
    sc=bpy.context.scene
    devices=setup(sc,settings,args.backend,not args.no_denoise)
    if args.camera:
        for mark in sc.timeline_markers: mark.camera=None
        sc.camera=bpy.data.objects[args.camera]
    extra=dict(settings=settings,backend=args.backend,device=devices,blender=bpy.app.version_string,
         build=bpy.app.build_hash.decode(),scene=Path(bpy.data.filepath).name,profile=profile,denoise=sc.cycles.use_denoising,
         sha256=hashlib.file_digest(open(bpy.data.filepath,'rb'),'sha256').hexdigest())
    print('DEVICE',extra,flush=True)
    stamp=directory/'frames.jsonl'
    extension='.exr' if 'EXR' in settings['type'] else '.png'
    if profile in ['final','animatic','benchmark','passes']:
        table=read('caches/edit_map.json')
        cut={i:j for j in table for i in range(j['frame'],j['last']+1)}
    else:cut=None
    count=0;total=0
    for f in frames:
        if (directory/'STOP').exists():
            print('Stopped cleanly by STOP flag',flush=True);break
        out=directory/(args.file_stem+'%04d'%f+extension)
        if not args.replace and out.is_file() and out.stat().st_size>128:continue
        if shutil.disk_usage(directory).free<40*10**9:raise RuntimeError('Under 40 GB of free space')
        temp=directory/('.writing_'+out.name)
        begin=time.time()
        t0=time.monotonic()
        sc.frame_set(f)
        if cut and not args.camera:
            assert sc.camera.name==cut[f]['camera'],(f,sc.camera.name,cut[f])
        tune=settings.get('shots',{}).get(sc.camera.name,{})
        sc.cycles.samples=args.samples or tune.get('samples',settings['samples'])
        if sc.cycles.use_adaptive_sampling:
            sc.cycles.adaptive_threshold=tune.get('threshold',settings['threshold'])
            sc.cycles.adaptive_min_samples=tune.get('min',settings['min'])
        sc.render.filepath=str(temp)
        result=bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result and temp.is_file(),(result,str(temp))
        assert temp.stat().st_size>128
        temp.replace(out)
        elapsed=time.monotonic()-t0
        count+=1;total+=elapsed
        row=dict(frame=f,start=begin,finish=time.time(),elapsed=elapsed,
             size=out.stat().st_size,name=out.name,exposure=sc.view_settings.exposure,camera=sc.camera.name,lens=sc.camera.data.lens,
             focus=sc.camera.data.dof.focus_distance,peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
             samples=sc.cycles.samples,threshold=sc.cycles.adaptive_threshold,**extra)
        events(stamp,row)
        print(f'OK {f:04d}  {elapsed:.3f} s   mean {total/count:.3f} s   {row["peak_kib"]/1048576:.2f} GiB   {sc.camera.name}',flush=True)
    print('WORKER COMPLETE',profile,count,round(total,2),flush=True)
if __name__=='__main__':main()
