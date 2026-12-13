"""SDR finish. The input is a complete RGB plate in the AgX display space.
Lens shading, text and the final dip to black do not change geometry or time.
"""
from functools import lru_cache
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
def ease(t):return min(1.,max(0.,t))**2*(3-2*min(1.,max(0.,t)))
def ramp(t,a,b):return ease((t-a)/(b-a))
@lru_cache(maxsize=3)
def masks(w):
    with np.load(ROOT/'caches/titles'/f'lettering_{w}.npz') as files:
        return {k:np.asarray(files[k],dtype='f')*(1./255) for k in files.files}
@lru_cache(maxsize=3)
def frame_mask(w):
    h=w*9//16
    x=np.linspace(-1,1,w,dtype='f')[None,:]
    y=np.linspace(-1,1,h,dtype='f')[:,None]
    return 1.-.123*((x*x+.58*y*y)/1.58)**1.96
def text_overlay(im,f,*,title=None):
    h,w=im.shape[:2]
    t=(f-1)/24
    if 12<=t<18 or t>=117.:
        text=masks(w)
        y=np.linspace(0,1,h,dtype='f')[:,None,None]
        if t<18.:
            a=ramp(t,12.125,13.37)*ramp(t,17.88,16.9)
            b=ramp(t,12.942,14.1)*ramp(t,17.65,16.67)
            ink=(a*(text['title'] if title is None else title)+b*text['age'])[:,:,None]
            im*=1.-a*(.271*np.exp(-((y-.593)/.232)**2)+.079*y)
            col=np.array([1.,.976,.914],dtype='f')
        else:
            a=ramp(t,117.,117.46)*ramp(t,119.62,119.13)
            ink=(a*text['closing'])[:,:,None]
            im*=1.-a*(.34*np.exp(-((y-.715)/.21)**2)+.035)
            col=np.array([1.,.962,.873],dtype='f')
        im*=1.-ink
        im+=ink*col
    if t>118.79:im*=ramp(t,119.7,118.79)
    return im
def finish(im,f,supers=True):
    # Fixed across cuts, preserving the photometric changes in the scene.
    im*=frame_mask(im.shape[1])[:,:,None]
    if supers:text_overlay(im,f)
    return im
