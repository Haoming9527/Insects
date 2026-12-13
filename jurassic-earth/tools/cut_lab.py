#!/usr/bin/env python3
"""The technical companion. Each image comes from a rendered Blender frame.

Frame blocks 09, 11 and 12 draw on the main 4K sequence. Scene linear data are
clipped and encoded to sRGB for the raw reference. The moving divide at 27 s
compares two views of the exact same time sample. No frames are interpolated.
"""
from pathlib import Path
from functools import lru_cache
import argparse,json,sys,os,subprocess,math
import numpy as np
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
os.chdir(root);sys.path.insert(0,str(root))
from cinematography.lettering import URW,mark
from cinematography.finish import ramp
cv.setNumThreads(2)
W,H=1920,1080
chapters=json.loads(Path('config/lab.json').read_text())
def write(d,word,x,y,face,size,color,track=0,anchor='ls'):
    font=ImageFont.truetype(str(URW/(face+'.otf')),size)
    if not track:
        d.text((x,y),word,font=font,fill=color,anchor=anchor)
    else:
        if anchor=='rs':x-=sum(font.getlength(c) for c in word)+(len(word)-1)*track
        for c in word:
            d.text((x,y),c,font=font,fill=color,anchor='ls')
            x+=font.getlength(c)+track

@lru_cache(12)
def label(index):
    title,detail=chapters[index]
    layer=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(layer)
    ivory='#fff6e2';brass='#efc58d'
    write(d,title,91,943,'P052-Roman',70,ivory)
    write(d,detail,95,1000,'NimbusSans-Regular',28,brass,2.61)
    text=f'{index+1:02d}   /   12'
    write(d,text,1824,96,'NimbusMonoPS-Regular',30,ivory,1.27,'rs')
    # A small identifying lettermark from the film's own lettering.
    alpha=mark(W,H,189,87,189)
    ink=Image.new('RGBA',(W,H),ivory)
    layer.paste(ink,(0,0),alpha)
    p=np.asarray(layer,dtype='f')
    return p[:,:,:3],p[:,:,3:4]/255.
yaxis=np.linspace(0.,1.,H,dtype='f')[:,None,None]
xaxis=np.linspace(0.,1.,W,dtype='f')[None,:,None]
fade=(.729*np.clip((yaxis-.703)/.277,0.,1.)**.877*(1-.57*np.clip((xaxis-.35)/.61,0,1))+
      .548*np.clip(1-yaxis/.181,0,1)**.997)
def decorate(img,f):
    index=(f-1)//60
    p=img.astype('f')
    rgb,mask=label(index)
    p*=1-fade
    p=p*(1.-mask)+rgb*mask
    bar=round((W-192)*f/720)
    p[1033:1035,96:W-96]=p[1033:1035,96:W-96]*.58+np.array((58.,54.,50.))
    p[1033:1035,96:96+bar]=[211,174,125]
    if f<10:p*=.22+.78*ramp(f,0,10)
    if f>703:p*=ramp(f,718,703)
    return np.uint8(np.clip(np.rint(p),0,255))

def get(p):
    x=cv.imread(str(p),cv.IMREAD_COLOR)
    if x is None:raise FileNotFoundError(p)
    if x.shape[:2]!=(H,W):x=cv.resize(x,(W,H),interpolation=cv.INTER_AREA if x.shape[0]>H else cv.INTER_CUBIC)
    return cv.cvtColor(x,cv.COLOR_BGR2RGB)
def plate(f):
    return get(Path('renders/graded')/f'Earth_{f:04d}.png')
def raw(f):
    # OpenEXR decode enabled in the local opencv build.
    p=Path('renders/final')/f'Earth_{f:04d}.exr'
    if not p.is_file():raise FileNotFoundError(p)
    os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
    lin=cv.imread(str(p),cv.IMREAD_UNCHANGED)
    assert lin is not None and lin.dtype==np.float32 and lin.shape[2]==3
    a=cv.resize(lin,(W,H),interpolation=cv.INTER_AREA)
    a=np.clip(a[:,:,::-1],0.,1.)
    srgb=np.where(a<.0031308,12.92*a,1.055*a**(1./2.4)-.055)
    return (srgb*255+.5).astype('uint8')
def content(f):
    if 481<=f<=540:return plate(591+f-481)
    if f>=601:
        frame=2305+f-601
        if f<=644:return raw(frame)
        if f>=681:return plate(frame)
        q=ramp(f,644,681)
        x=round(q*W)
        img=raw(frame)
        img[:,:x]=plate(frame)[:,:x]
        img[:,x:x+2]=[249,228,181]
        return img
    return get(Path('renders/breakdown')/f'Earth_{f:04d}.png')
def proofs(files):
    for src in files:
        f=int(Path(src).stem.split('_')[-1])
        im=decorate(get(src),f)
        Image.fromarray(im).resize((960,540),Image.Resampling.LANCZOS).save(f'previews/folio_{f}.jpg',quality=95)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--proofs',nargs='+')
    ap.add_argument('--first',type=int,default=1)
    ap.add_argument('--last',type=int,default=720)
    ap.add_argument('--replace',action='store_true')
    a=ap.parse_args()
    if a.proofs:proofs(a.proofs);sys.exit()
    dst=Path('renders/labprint');dst.mkdir(exist_ok=True)
    for f in range(a.first,a.last+1):
        out=dst/f'Earth_{f:04d}.png'
        if not a.replace and out.is_file():continue
        temp=dst/('partial_'+out.name)
        pic=decorate(content(f),f)
        assert cv.imwrite(str(temp),cv.cvtColor(pic,cv.COLOR_RGB2BGR),[cv.IMWRITE_PNG_COMPRESSION,2])
        temp.replace(out)
        if f%60==0:print(f,'images',flush=True)
