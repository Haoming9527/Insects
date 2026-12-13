"""Hand-drawn Roman capitals for the title. Vector lettering and type masks only.
Rasterised text is layered over the rendered moving plate during the final grade.
"""
from pathlib import Path
import re,sys,os,io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import cairo
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'caches'/'titles'
OUT.mkdir(parents=True,exist_ok=True)
URW=Path(os.getenv('TYPE_DIRECTORY','/usr/share/fonts/opentype/urw-base35'))
# Cap height is 100 units. A projects beyond the cap line by 1.4 units.
# Each pair of curves describes a different serif.
E="""M0 0 L64 0 L66 16 L64.6 16 C63 7 59 3.5 51 3.5 L23 3.5 L23 46.5 L46 46.5 C54 46.5 56 44 57.4 36 L59 36 L59 60 L57.4 60 C56 52 54 50 46 50 L23 50 L23 92 C23 96 25 96.5 30 96.5 L48 96.5 C58 96.5 64 92 69 81 L70.6 81 L65 100 L0 100 L0 98.5 C10 98 12.2 96.6 12.2 87 L12.2 13 C12.2 3.6 10 2 0 1.5 Z"""
A="""M0 100 L0 98.5 C7.5 98 11 95 15 84.5 L49 -1.4 L51.1 -1.4 L86.3 87 C90 96 92.8 98 100.7 98.5 L100.7 100 L64.8 100 L64.8 98.5 C76.7 98 77.3 96 74.1 87 L65.9 66 L27.4 66 L20.2 85.4 C16.9 95.9 19.8 98.2 30.8 98.5 L30.8 100 Z M28.9 62.3 L64.4 62.3 L46.5 16.6 Z"""
R="""M0 0 L39.2 0 C62.2 0 74.6 9.1 74.6 24.5 C74.6 37 65 47.8 51.2 51.3 C66.8 72.5 75.4 84.5 82.8 91.2 C88.9 97 92 98 98.3 98.5 L98.3 100.2 C82.2 101.4 77.1 99 69.8 91.9 C63.1 85.3 54 71.7 40.1 53 L23 53 L23 86.3 C23 96 25 98 36.7 98.5 L36.7 100 L0 100 L0 98.5 C10 98 12.2 96.6 12.2 87 L12.2 13 C12.2 3.5 10 2 0 1.5 Z M23 4 L23 49 C26.8 49.7 32 49.9 37.1 49.9 C52 49.9 62.6 42.3 62.6 26.5 C62.6 10 52.9 3.2 36.2 3.2 C31.3 3.2 27.3 3.5 23 4 Z"""
T="""M0 17.4 L2.3 -2.7 L3.6 -2.7 C5.2 -.7 9.3 0 15 0 L74.7 0 C80 0 84 0 86.4 -2.7 L87.7 -2.7 L89.5 17.4 L87.8 17.4 C85 6.5 82.6 3.7 72 3.7 L50.1 3.7 L50.1 85.5 C50.1 96.4 52.4 98 64.6 98.5 L64.6 100 L24.6 100 L24.6 98.5 C36.7 98 39.2 96.4 39.2 85.5 L39.2 3.7 L17.8 3.7 C7.6 3.7 4.4 6 1.6 17.4 Z"""
H="""M0 0 L35.2 0 L35.2 1.5 C25 2 23 4 23 13 L23 46.3 L81.5 46.3 L81.5 13 C81.5 4 79.4 2 69.2 1.5 L69.2 0 L104.6 0 L104.6 1.5 C94.2 2 92.4 4 92.4 13 L92.4 87 C92.4 96.6 94.6 98 104.6 98.5 L104.6 100 L69.2 100 L69.2 98.5 C79.4 98 81.5 96.6 81.5 87 L81.5 50 L23 50 L23 87 C23 96.6 25 98 35.2 98.5 L35.2 100 L0 100 L0 98.5 C10 98 12.2 96.6 12.2 87 L12.2 13 C12.2 3.6 10 2 0 1.5 Z"""
LETTERS=[(0,E),(110,A),(250,R),(378,T),(515,H)]
def logo(out):
    lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -4 622 107" fill="#fff7e6" fill-rule="evenodd" role="img" aria-label="Earth">']
    for x,d in LETTERS:
        lines.append(f'<path transform="translate({x} 0)" d="{d}"/>')
    out.write_text('\n'.join(lines+['</svg>'])+'\n')
def mark(w,h,cx,cy,wide):
    # Oversample the shoulders of the thinnest serif.
    k=2 if w>=2560 else (3 if w>=1280 else 6)
    sc=wide/620
    raw=cairo.ImageSurface(cairo.FORMAT_A8,w*k,h*k)
    ctx=cairo.Context(raw)
    ctx.set_source_rgba(1,1,1,1)
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.translate((cx-wide*.5)*k,(cy-sc*50)*k)
    ctx.scale(k*sc,k*sc)
    for x,shape in LETTERS:
        for op,args in re.findall(r'([MLCZ])([^MLCZ]*)',shape):
            v=list(map(float,args.split()))
            for i in range(0,len(v),2):v[i]+=x
            {'M':ctx.move_to,'L':ctx.line_to,'C':ctx.curve_to,'Z':ctx.close_path}[op](*v)
        ctx.fill()
    raw.flush()
    mask=np.ndarray((h*k,w*k),buffer=raw.get_data(),dtype=np.uint8,strides=(raw.get_stride(),1))
    return Image.fromarray(mask).resize((w,h),Image.Resampling.LANCZOS)
def line(w,h,text,face,size,cx,cy,tracking=0):
    k=3 if w>=2560 else (5 if w>=1280 else 8)
    font=ImageFont.truetype(str(URW/(face+'.otf')),round(k*size))
    parts=list(text) if tracking else [text]
    adv=[font.getlength(a) for a in parts]
    dx=size*k*tracking
    total=sum(adv)+(len(parts)-1)*dx
    fh=font.getbbox('H',anchor='ls')
    toph=max(round(size*k*1.9),60)
    im=Image.new('L',(k*w,2*toph))
    draw=ImageDraw.Draw(im)
    pen=cx*k-total/2.
    baseline=toph-.5*fh[1]
    for part,step in zip(parts,adv):
        draw.text((pen,baseline),part,anchor='ls',font=font,fill=255)
        pen+=step+dx
    out=Image.new('L',(w,h))
    hh=round(toph/k)
    out.paste(im.resize((w,2*hh),Image.Resampling.LANCZOS),(0,round(cy)-hh))
    return out
def render(w=3840):
    h=w*9//16
    title=mark(w,h,w*.50,h*.516,w*.482)
    age=line(w,h,'150 MILLION YEARS AGO','NimbusSans-Regular',h*.0312,w*.50,h*.643,.306)
    closing=line(w,h,'Once, this was their world.','P052-Roman',h*.046,w*.50,h*.705,.008)
    np.savez_compressed(OUT/f'lettering_{w}.npz',title=np.asarray(title),age=np.asarray(age),closing=np.asarray(closing))
if __name__=='__main__':
    logo(OUT/'earth.svg')
    for width in (480,960,1280,1920,3840):render(width)
