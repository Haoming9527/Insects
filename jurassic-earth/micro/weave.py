"""Original procedural material maps, in span / chord coordinates. No photographs."""
from pathlib import Path
import numpy as np, cv2 as cv, math, sys
root=Path(__file__).resolve().parent
out=root/'web/dist/world'
out.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(1024761)
W,H=1536,768
y,x=np.mgrid[:H,:W].astype('f')
x/=W-1;y/=H-1
def noise(w,h):return cv.resize(rng.normal(0,1,(h,w)).astype('f'),(W,H),interpolation=cv.INTER_CUBIC)
def emit(name,data):
    cv.imwrite(str(out/(name+'.png')),cv.cvtColor(data.astype('u1'),cv.COLOR_RGBA2BGRA),[cv.IMWRITE_PNG_COMPRESSION,7])
def veins(n,lace):
    layer=np.zeros((H,W),'u1')
    def side(t,v):
        return v + (.044 if lace else .091)*np.sin(3*np.pi*t+1.87*v)*np.sin(v*np.pi)+.006*np.sin(v*56+t*11)*np.sin(v*np.pi)
    def xy(u,v):
        return (round(u*(W-1)),round(side(u,v)*(H-1)))
    for i in range(n+1):
        v=i/n
        points=np.array([xy(t,v) for t in np.linspace(0,1,260)])
        cv.polylines(layer,[points],False,245,(5 if i in [0,n] else 2 if i%4==0 else 1),cv.LINE_AA)
        if i==n:continue
        step=1/(67 if lace else 41)
        u=rng.random()*step
        while u<1:
            b=u+step*(rng.uniform(-.34,.27)+.89*i/n)
            a,c=xy(u,v),xy(b,v+1/n)
            cv.line(layer,a,c,int(rng.integers(114,239)),1,cv.LINE_AA)
            if rng.random()<.164:
                cv.line(layer,((a[0]+c[0])//2,(a[1]+c[1])//2),xy(b+.64*step,v+1/n),135,1,cv.LINE_AA)
            u+=step*rng.uniform(.57,1.36)
    return layer/255.
grain=noise(770,600);dust=noise(431,178)
f=noise(28,17);haze=noise(7,10)
def ramp(v,levels,colors):
    colors=np.array([list(bytes.fromhex(c)) for c in colors])
    return np.stack([np.interp(v,levels,z) for z in colors.T],axis=2)
def ring(dx,dy,rad):
    a=np.arctan2(dy,dx);d=np.hypot(dx,dy)*(1+.021*np.sin(6*a)+.017*f)+.002*grain
    return d/rad
for j in [0,1]:
    vein=veins(33,True)
    a=x+.118*(y-.44)**2+.006*f+.004*haze+.003*dust
    b=np.sin(50*a+4*y+2.3*np.sin(y*11))
    trim=np.minimum(1-y,y)
    value=.52+.32*np.cos(a*9+1.1)+.16*haze+.086*f+.061*dust+.083*grain
    borders=np.minimum(np.minimum(1-a+.06*(y-.44)**2,trim*.57+.034*f*.2),x+.01)
    value+=np.where(borders<.18,.2*b-.29,0.)+.38*np.exp(-((borders-.083)/.019)**2)
    value-=.61*np.exp(-((borders-.042)/.013)**2)+.17*j
    c=ramp(value,[-.43,.07,.43,.65,.88,1.3],['110c0b','3b1c16','8e441b','cb7727','eeb85a','ffebaa'])
    dx=(x-(.616 if not j else .594))*(1.59 if not j else 1.29);dy=y-.478
    d=ring(dx,dy,.207 if not j else .214)
    eye=ramp(d,[.0,.21,.42,.501,.561,.63,.72,.77,.846,.89,.94,1.04,1.10,1.2,1.3],
      ['0c0b0c','151218','201419','141721','325159','639293','152b30','101822','24120c','43251a','ffd884','ffecae','8c4620','2f1e16','a46239'])
    p=np.clip(1-(d-1.15)*6,0,1)
    eye+=np.exp(-((dx-.045)**2+(dy-.042)**2)/.000308)[:,:,None]*179
    c+=(eye-c)*p[:,:,None]
    spot=np.exp(-((a-.868+.018*np.cos(36*y))/.018)**2)*np.maximum(0,np.sin(44*y))**2
    c+=(np.array([252,214,142])-c)*spot[:,:,None]
    a=np.clip(c*(1+.051*grain+.034*dust-.42*vein)[:,:,None],2,255)
    emit('ocellus'+str(j),np.dstack((a,vein*255)))
vein=veins(15,False)
stigma=(y<.13)&(x>.769)&(x<.90)&(y>.019)
amber=np.exp(-((x-.001)**2/.027+y**2*.27))*1.02+.073*f+.024*dust
emit('lattice',np.stack((np.maximum(vein,stigma)*255,np.clip(amber+.09,0,1)*255,(.5+.032*f+.09*haze)*255,stigma*255),axis=2))
# Periodic material samples shared across the site and the offline renderer.
def tile(n,k):
    s=rng.normal(0,1,(k,n)).astype('f')
    q=np.linspace(0,1,512,endpoint=False,dtype='f')
    return cv.remap(s,*np.meshgrid(q*n,q*k),cv.INTER_CUBIC,borderMode=cv.BORDER_WRAP)
def fbm(nx,ny,octaves=5):
    v=sum(tile(nx*2**i,ny*2**i)*(.59**i) for i in range(octaves))
    return v/v.std()
d=fbm(6,7);fine=tile(512,512);h=fbm(17,32)
grain=fbm(3,39,5)
emit('spores',np.clip(128+48*np.stack((d,fine,h,grain),axis=2),0,255))
