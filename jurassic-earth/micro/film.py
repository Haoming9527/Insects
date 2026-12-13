"""Render original 4K photography in recoverable closed-GOP segments.
The optical shutter samples the native moving 3D set, never rendered stills."""
from projector import *
import subprocess,hashlib
from cinematography.finish import text_overlay
folder=root/'renders/Insects4K'
folder.mkdir(exist_ok=True,parents=True)
out=root/'output/Insects'
def run(*args):
    subprocess.run(list(map(str,args)),check=True)
def verify(p,n):
    res=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-select_streams','v','-of','json',p]))['streams'][0]
    assert res['width']==3840 and res['height']==2160 and int(res['nb_frames'])==n
    assert res['r_frame_rate']=='24/1' and abs(float(res['duration'])-n/24)<.002
def deliver():
    playlist=folder/'print.txt'
    playlist.write_text(''.join("file 'part-%02d.mp4'\n"%i for i in range(12)))
    chapter=folder/'chapters.txt'
    labels=[(0,'The first light'),(18,'Six feet on bark'),(30.5,'Four wings'),(49,'Above the pool'),(77.6,'Rain'),(87.7,'The evening flight'),(103,'Nightfall'),(120,'')]
    chapter.write_text(';FFMETADATA1\n'+''.join('[CHAPTER]\nTIMEBASE=1/24\nSTART=%d\nEND=%d\ntitle=%s\n'%(round(a*24),round(b*24),name) for (a,name),(b,_) in zip(labels,labels[1:])))
    path=out/'Earth_150_Million_Years_Ago.mp4'
    tmp=out/'print.mp4'
    run('ffmpeg','-v','error','-y','-f','concat','-safe',0,'-i',playlist,'-i',out/'audio/Earth_Stereo.wav','-i',chapter,
            '-map','0:v','-map','1:a','-map_chapters',2,'-c:v','copy','-c:a','aac','-b:a','320k','-ar',48000,
            '-metadata','title=EARTH | 150 Million Years Ago • Beneath the Fronds',
            '-metadata','comment=Original Blender geometry and performance. Native 4K macro photography with the companion OpenGL renderer.',
            '-movflags','+faststart',tmp)
    verify(tmp,2880)
    tmp.replace(path)
    print('4K',path,path.stat().st_size,flush=True)
def printframe(pic,f,second):
    if second is not None:pic=cv.addWeighted(pic,.5,second,.5,0.)
    if 289<=f<=432 or f>=2809:
        data=pic.astype('f')/255
        text_overlay(data,f)
        pic=np.clip(data*255+.5,0,255).astype('u1')
    return np.ascontiguousarray(pic)
def generate():
    film=Projector(3840,64,4096,4)
    starts={round(x*24) for x,name in film.scene.meta['cuts']}
    covers={574:'A_Verdigris',786:'B_Four_Wings',1392:'C_The_Watcher'}
    for i in range(12):
        p=folder/f'part-{i:02}.mp4'
        if p.exists():
            verify(p,240)
            continue
        tmp=folder/f'part-{i:02}.partial.mp4'
        codec=['-c:v','h264_nvenc','-preset','p6','-tune','hq','-rc','vbr','-cq','16','-b:v','0','-spatial-aq','1','-aq-strength','8','-bf','3','-g','48','-forced-idr','1']
        if os.getenv('SOFTWARE_ENCODER'):codec=['-c:v','libx264','-crf','16','-preset','fast','-g','48','-sc_threshold','0']
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-threads','3','-filter_threads','5','-f','rawvideo',
            '-pix_fmt','rgb24','-s','3840x2160','-framerate','24','-i','pipe:0','-an',
            '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-pix_fmt','yuv420p',
            '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-profile:v','high']+codec+[str(tmp)],stdin=subprocess.PIPE)
        start=time.monotonic()
        pending=[];records=[]
        with ThreadPoolExecutor(4) as work:
            def flush():
                f,promise=pending.pop(0)
                rgb=promise.result()
                if f in covers:
                    cv.imwrite(str(out/'covers'/('Cover_'+covers[f]+'.png')),rgb[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,4])
                enc.stdin.write(memoryview(rgb))
            for k in range(i*240,(i+1)*240):
                t=time.monotonic()
                fast=338<=k<=392 or 915<=k<=1176 or 1437<=k<=1860 or 2130<=k<=2470
                fast=fast and k not in starts and k+1 not in starts
                pic=film.frame(k-.103 if fast else k)
                second=film.frame(k+.103) if fast else None
                pending.append((k+1,work.submit(printframe,pic,k+1,second)))
                records.append(dict(frame=k+1,samples=2 if fast else 1,elapsed=time.monotonic()-t))
                if len(pending)>6:flush()
                if k%48==47:print(k+1,round(time.monotonic()-start,2),flush=True)
            while pending:flush()
        enc.stdin.close()
        assert enc.wait()==0
        verify(tmp,240)
        info=dict(segment=i,elapsed=time.monotonic()-start,frames=records,
          peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,sha256=hashlib.file_digest(tmp.open('rb'),'sha256').hexdigest())
        p.with_suffix('.json').write_text(json.dumps(info))
        tmp.replace(p)
        if (folder/'STOP').exists():break
if __name__=='__main__':
    if '--edit' not in sys.argv:generate()
    if '--shoot' not in sys.argv:deliver()
