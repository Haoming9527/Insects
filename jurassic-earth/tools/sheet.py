"""Make filmstrip proofs from rendered frames, with absolute frame numbers."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import sys,math,re,glob
def sheet(files,to,w=400,cols=4):
    h=round(w*9/16)
    out=Image.new('RGB',(cols*w,math.ceil(len(files)/cols)*(h+18)),(12,14,15))
    draw=ImageDraw.Draw(out)
    for i,file in enumerate(files):
        x=(i%cols)*w;y=(i//cols)*(h+18)
        with Image.open(file) as im:
            im=im.convert('RGB').resize((w,h),Image.Resampling.LANCZOS)
            out.paste(im,(x,y))
            draw.text((x+5,y+h+2),file.stem,fill='#cdced1')
    out.save(to,quality=93)
if __name__=='__main__':
    a=sys.argv[1:]
    files=[Path(f) for f in glob.glob(a[0])]
    files.sort(key=lambda f: int(re.findall(r'[0-9]+',f.stem)[-1]) if re.search(r'[0-9]+',f.stem) else 0)
    sheet(files,a[1],int(a[2]),int(a[3]))
