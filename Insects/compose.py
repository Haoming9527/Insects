#!/usr/bin/env python3
"""Finish each native Cycles plate from its half-float, linear Rec.709 EXR.
Run with Blender's bundled Python or an environment with OIIO and OCIO.
No frame can draw samples from a different time in the film.
"""
from pathlib import Path
import argparse,sys,os,json,time,hashlib,shutil
import numpy as np
import OpenImageIO as io
import PyOpenColorIO as ocio
from cinematography.finish import finish
root=Path(__file__).resolve().parent
os.chdir(root)
io.attribute('threads',int(os.getenv('POST_THREADS','3')))
io.attribute('exr_threads',int(os.getenv('POST_THREADS','3')))
grade=json.loads(Path('config/colour.json').read_text())
def processor(config=None):
    default='.build/app/5.2/datafiles/colormanagement/config.ocio'
    if not config:config=os.getenv('BLENDER_OCIO',default)
    cfg=ocio.Config.CreateFromFile(str(config))
    display=ocio.DisplayViewTransform(src='scene_linear',display=grade['display'],view=grade['view'])
    pipe=ocio.LegacyViewingPipeline()
    pipe.setDisplayViewTransform(display)
    pipe.setLooksOverride(grade['look'])
    pipe.setLooksOverrideEnabled(True)
    return pipe.getProcessor(cfg,cfg.getCurrentContext()).getDefaultCPUProcessor()
def resize(pic,w,filter='triangle'):
    # The float image stays in the source colour encoding during resizing.
    h=round(w*pic.shape[0]/pic.shape[1])
    shrunk=io.ImageBufAlgo.resize(io.ImageBuf(np.ascontiguousarray(pic)),filter,
                    roi=io.ROI(0,w,0,h,0,1,0,pic.shape[2]))
    if shrunk.has_error:raise RuntimeError(shrunk.geterror())
    return shrunk.get_pixels(io.FLOAT)
def scatter(pic):
    # Very low amplitude optical spread on bright reflections, in scene light.
    # The shoulder limits the influence of a single firefly. The convolution
    # has support only in this image. There is no temporal averaging.
    width=pic.shape[1]
    guide=resize(pic,480,'box') if width>480 else pic.copy()
    np.clip(guide-.73,0.,16.,out=guide)
    near=io.ImageBufAlgo.convolve(io.ImageBuf(guide),io.ImageBufAlgo.make_kernel('gaussian',11.,11.)).get_pixels(io.FLOAT)
    mid=resize(guide,128,'triangle')
    mid=io.ImageBufAlgo.convolve(io.ImageBuf(mid),io.ImageBufAlgo.make_kernel('gaussian',16.,16.)).get_pixels(io.FLOAT)
    near*=.023
    near+=resize(mid,480,'triangle')*.0142
    near*=np.array([1.037,1.,.895],dtype='f')
    pic+=resize(near,width,'triangle') if width!=480 else near
def linear(path):
    src=io.ImageInput.open(str(path))
    if not src:raise ValueError(f'Unreadable {path}'+io.geterror())
    try:
        info=src.spec()
        assert info.nchannels==3 and info.channelnames==('R','G','B'),(path,info.channelnames)
        assert info.width*9==info.height*16 and str(info.format) in ('half','float'),(path,info.width,info.height)
        data=src.read_image(format=io.FLOAT)
    finally:src.close()
    if data is None or not np.all(np.isfinite(data)):raise ValueError(f'Invalid samples in {path}')
    return data
def save(path,pic,depth=16):
    assert len(pic.shape)==3 and pic.shape[2]==3
    dst=path.with_name('.tmp_'+path.name)
    spec=io.ImageSpec(pic.shape[1],pic.shape[0],3,io.UINT16 if depth==16 else io.UINT8)
    spec.attribute('oiio:ColorSpace','sRGB')
    spec.attribute('Software','EARTH / OpenImageIO + OpenColorIO')
    if path.suffix=='.png':
        spec.attribute('png:compressionLevel',2)
        spec.attribute('png:filter',128)
    else:
        spec.attribute('CompressionQuality',94)
    writer=io.ImageOutput.create(str(dst))
    if not writer.open(str(dst),spec):raise IOError(writer.geterror())
    if not writer.write_image(np.ascontiguousarray(pic)):raise IOError(writer.geterror())
    if not writer.close():raise IOError(writer.geterror())
    dst.replace(path)
def view(pic,row,cpu,clean=False,plain=False):
    offset,r,g,b=grade['trims'].get(row['camera'],[0.,1.,1.,1.]) if not plain else [0.,1.,1.,1.]
    gain=2.**(row['exposure']+offset)
    if plain:pic*=gain
    else:
        pic*=np.asarray([r*gain,g*gain,b*gain],dtype='f')
        scatter(pic)
    cpu.applyRGB(pic)
    if not plain:finish(pic,row['frame'],not clean)
    np.clip(pic,0.,1.,out=pic)
    return pic
def rows(path):
    with (path/'frames.jsonl').open() as log:
        for line in log:
            if line.endswith('\n') and line.strip():yield json.loads(line)
def work(a):
    dest,source,tiny=a.out,a.source,a.proxy
    for d in [dest,tiny]:d.mkdir(parents=True,exist_ok=True)
    cpu=processor(a.ocio)
    todo=set(map(int,a.only.split(','))) if a.only else set(range(a.start,a.end+1))
    updated=0;total=0.
    while todo:
        if (dest/'STOP').exists():break
        entries={r['frame']:r for r in rows(source)}
        available=sorted(set(entries)&todo)
        for f in available:
            if (dest/'STOP').exists():break
            t0=time.perf_counter()
            todo.remove(f)
            r=entries[f];p=source/r['name']
            assert p.suffix=='.exr' and p.stat().st_size==r['size'],p
            name=Path(p.stem+'.png')
            out=dest/name;thumb=tiny/name
            if not a.replace and out.exists() and thumb.exists() and min(out.stat().st_mtime,thumb.stat().st_mtime)>=p.stat().st_mtime:continue
            if shutil.disk_usage(dest).free<35*10**9:raise RuntimeError('Less than 35 GB free')
            img=view(linear(p),r,cpu,a.clean,a.plain)
            save(out,img)
            tinyframe=resize(img,480,'lanczos3') if img.shape[1]!=480 else img
            save(thumb,tinyframe,8)
            elapsed=time.perf_counter()-t0
            rec=dict(frame=f,camera=r['camera'],plate=p.name,plate_size=r['size'],image=str(out),size=out.stat().st_size,
                     seconds=elapsed,mean=float(tinyframe.mean()),peak=float(tinyframe.max()),width=img.shape[1],
                     plain=a.plain,clean=a.clean)
            with (dest/'finish.jsonl').open('a') as log:log.write(json.dumps(rec)+'\n')
            total+=elapsed;updated+=1
            print(f'Graded {f:04d}     {elapsed:.2f}s   {out.stat().st_size/1.e6:.1f} MB   {len(todo)} left',flush=True)
        if not a.follow or not todo:break
        if (dest/'STOP').exists():break
        time.sleep(a.pause)
    print(f'{updated} plates finished in {total:.2f} worker seconds, {len(todo)} pending',flush=True)
    if not a.follow and todo and not a.partial:raise RuntimeError(f'Missing plates {sorted(todo)[:12]}')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--source',type=Path,default=Path('renders/final'))
    ap.add_argument('--out',type=Path,default=Path('renders/graded'))
    ap.add_argument('--proxy',type=Path,default=Path('renders/review'))
    ap.add_argument('--ocio',type=Path)
    ap.add_argument('--start',type=int,default=1)
    ap.add_argument('--end',type=int,default=2880)
    ap.add_argument('--only')
    ap.add_argument('--follow',action='store_true',help='wait for the requested EXR sequence through the last frame')
    ap.add_argument('--pause',type=int,default=23)
    ap.add_argument('--partial',action='store_true')
    ap.add_argument('--clean',action='store_true',help='omit typography and dip to black')
    ap.add_argument('--plain',action='store_true',help='use only the scene view transform and exposure')
    ap.add_argument('--replace',action='store_true')
    work(ap.parse_args())
