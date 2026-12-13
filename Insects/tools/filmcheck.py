#!/usr/bin/env python3
"""Decode every review frame. Store shot sheets, per-frame statistics and outliers.

Review the flags visually. Camera cuts, a rain front and geological reveals
all produce legitimate changes. Never use flags to discard or synthesize frames.
"""
import argparse,json,sys,os,math,csv
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parent.parent
os.chdir(root)
cv.setNumThreads(1)
def sheet(items,name,width,cols):
    h=round(width*.5625)
    n=len(items)
    pad=22
    im=Image.new('RGB',(width*cols,math.ceil(n/cols)*(h+pad)),(15,18,19))
    draw=ImageDraw.Draw(im)
    for i,(label,src) in enumerate(items):
        x=(i%cols)*width
        y=(i//cols)*(h+pad)
        im.paste(Image.fromarray(cv.cvtColor(cv.resize(src,(width,h),interpolation=cv.INTER_AREA),cv.COLOR_BGR2RGB)),(x,y))
        draw.text((x+7,y+h+3),f'F {label:04d}     {(label-1)/24:6.2f} s',fill='#c9d3d5')
    im.save(name,quality=93,subsampling=0)
def scan(folder,out,shots,prefix='Earth_',extension='.png',partial=False,every=0):
    out.mkdir(exist_ok=True,parents=True)
    stats=[];gaps=[];errors=[];dupes=[];summary=[]
    prev=None
    def decode(f):
        p=folder/(prefix+('%04d'%f)+extension)
        if not p.exists():return f,None
        src=cv.imread(str(p),cv.IMREAD_COLOR)
        if src is None:raise ValueError(f'Bad image {p}')
        h,w,c=src.shape
        if w*9!=h*16:raise ValueError(f'Bad aspect {p}')
        if w>480:src=cv.resize(src,(480,270),interpolation=cv.INTER_AREA)
        return f,src
    with ThreadPoolExecutor(max_workers=4) as pool:
        for n,s in enumerate(shots,1):
            start,stop=s['frame'],s['last']
            save=out/('%02d'%n+'.jpg')
            # At least 16 thumbnails, normally two per second.
            indices=sorted(set(np.rint(np.linspace(start,stop,min(stop-start+1,max(16,4*math.ceil((stop-start+1)/48))))).astype(int)))
            rows=[];views=[];pages=[]
            for f,bgr in pool.map(decode,range(start,stop+1)):
                if bgr is None:
                    gaps.append(f)
                    prev=None
                    continue
                if f in indices:views.append((f,bgr))
                if every:
                    if (f-start)%every==0:pages.append((f,bgr))
                    if len(pages)==30 or f==stop:
                        if pages:sheet(pages,out/f'{n:02d}_strip_{pages[0][0]:04d}.jpg',285,5)
                        pages=[]
                gray=cv.cvtColor(bgr,cv.COLOR_BGR2GRAY)
                small=cv.resize(gray,(120,68),interpolation=cv.INTER_AREA)
                key=cv.GaussianBlur(small,(5,5),1.2)
                if prev is not None:
                    d=cv.absdiff(small,prev[0])
                    mad=d.mean()
                    big=cv.absdiff(key,prev[1]).mean()
                    if mad==0. and np.array_equal(prev[2],bgr):dupes.append(f)
                else:mad=big=0.
                prev=(small,key,bgr)
                rows.append([f,n,gray.mean(),gray.std(),(gray<3).mean(),(gray>=253).mean(),
                    cv.Laplacian(gray,cv.CV_32F).var(),mad,big,small.max(),small.min()])
            if views:sheet(views,save,366,4)
            if not rows:continue
            stats+=rows
            dat=np.array(rows)
            med=float(np.median(dat[:,8]))
            hot=[int(r[0]) for r in rows[1:] if r[8]>max(6.,2.5*med) or r[4]>.88 or r[5]>.84]
            jumps=np.abs(np.diff(dat[:,2]))
            worst=0 if not len(jumps) else int(rows[np.argmax(jumps)+1][0])
            errors+=hot
            summary.append(dict(shot=s['shot'],first=start,last=stop,decoded=len(rows),mean_luma=round(float(dat[:,2].mean()),3),
                         mean_change=round(float(dat[1:,8].mean()),3) if len(rows)>1 else None,
                         worst_luma_jump_frame=worst,change_flags=hot))
            print(f"{n:02d} {s['shot']:<28} {len(rows):3d}     luma {dat[:,2].mean():6.1f}   change {med:5.2f}   worst f{worst}    flags {hot[:10]}",flush=True)
    with (out/'metrics.csv').open('w') as file:
        table=csv.writer(file)
        table.writerow(['frame','shot','luma','std','black','white','laplacian_variance','mad','globlur_mad','maxlen','minlen'])
        table.writerows(stats)
    (out/'summary.json').write_text(json.dumps(dict(shots=summary,total=len(stats),missing=gaps,exact_repeats=dupes,review=errors),indent=2))
    print(f'{len(stats)} decoded | {len(gaps)} pending | {len(dupes)} repeats | {len(errors)} flags.')
    if gaps and not partial:raise RuntimeError(f'Incomplete sequence, example {gaps[:8]}')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',nargs='?',type=Path,default=Path('renders/animatic'))
    p.add_argument('--output',type=Path)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--shots',type=Path,default=Path('caches/edit_map.json'))
    p.add_argument('--prefix',default='Earth_')
    p.add_argument('--suffix',default='.png')
    p.add_argument('--strips',type=int,default=0,help='additional contact sheets with stride N')
    a=p.parse_args()
    scan(a.folder,a.output or (Path('previews')/a.folder.name),json.loads(a.shots.read_text()),a.prefix,a.suffix,a.partial,a.strips)
