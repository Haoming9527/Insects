"""Implicit muscle envelopes, nonuniform marching cubes, per-vertex anatomical masks."""
from project import *
import numpy as np
from scipy.interpolate import PchipInterpolator as Cubic
from scipy.sparse import coo_matrix
from skimage.measure import marching_cubes
from geometry import make,attrib
from hashlib import sha1
def spline(data):
    c=np.array(data)
    return Cubic(c[:,0],c[:,1:],extrapolate=False)
def interp(x,pts):
    a,b=zip(*pts)
    return np.interp(x,a,b)
def sat(a):return np.clip(a,0,1)
def fade(a,b,x):
    v=sat((x-a)/(b-a))
    return v*v*(3-2*v)
def smin(a,b,w):
    h=sat(.5+.5*(b-a)/w)
    return h*a+(1-h)*b-w*h*(1-h)
def ga(x):return np.exp(-np.minimum(30,x*x))
def ga2(x,y): return ga(x)*ga(y)
def limb_sdf(p,part,x,y,z):
    leg=p['fore' if part=='fore' else 'rear']
    vals=spline(leg)(np.clip(z.astype(float),leg[0][0],leg[-1][0]))
    cx,cy,rx,ry=(v.astype('f') for v in np.moveaxis(vals,-1,0))
    u=(x-cx)/rx; v=(abs(y)-cy)/ry
    height=leg[-1][0]
    a=z/height
    # A dense metatarsal pad, less round where the end phalanges indent it
    exponent=2+.53*ga((a-.06)/.10)
    theta=np.arctan2(v,u)
    radius=(abs(u)**exponent+abs(v)**exponent)**(1/exponent)
    # Three fields describe the quadriceps, flexors and extensor tendon.
    quad=.048*np.cos(theta*3+.95+1.1*a)*ga((a-.62)/.201)
    tendon=.043*np.cos(theta*4-.32)*ga((a-.243)/.103)
    pad=.038*np.sin(theta*(5 if part=='fore' else 6))*ga((a-.039)/.032)
    folds=.021*(.7*np.sin(z*71+u*1.1+v*1.1)+.35*np.sin(z*113+u*3-v))*(ga((a-.137)/.091)+ga((a-.401)/.08))
    dist=(radius-1-quad-tendon-pad+folds)*np.minimum(rx,ry)
    return np.maximum(np.maximum(dist,leg[0][0]-z),z-height)
def trunk_sdf(p,x,y,z,bounds=None):
    if bounds is None:
        a=p['axis']
        bounds=np.moveaxis(spline(a)(np.clip(x.astype(float),a[0][0],a[-1][0])),-1,0)
    low,high,r=bounds
    dz=(high-low)*.5
    rx=p['skull']
    h=z-p['head']; u=x-rx
    v=(z-low)/dz-1
    fy=y/r
    chin=fade(-.06,.22,u)*fade(.642,.54,u)
    # Boxier lower face toward the dental arcade, gently compressed flanks.
    pg=2.+.10*ga((x-1.06)/1.7)+chin*(.72+1.3*fade(.22,-.95,v))
    radial=(abs(fy)**pg+abs(v)**pg)**(1/pg)
    rr=np.minimum(r,dz)
    d=(radial-1)*rr
    # Adjacent ribbons of muscle under the throat, aponeurosis over the spine,
    # gluteal and pectoral folds, flank tension at the ends of the rib cage.
    band=fade(2.42,3.94,x)*fade(rx+.02,rx-.25,x)
    d=d+rr*band*(.037*ga((v+.30)/.151)-.038*ga((v-.06)/.19)-.06*ga(fy/.28)*fade(-.55,-1.,v))
    d=d-rr*.052*ga(fy/.185)*fade(.58,1,v)*fade(-6.,-.68,x)*fade(3.51,1.,x)
    d=d+rr*(.014*np.sin(x*20-1.77*v+2.3*v*v)+.004*np.sin(x*38+v*2))*ga((x-1.76)/.883)*ga((v-.14)/.47)
    d=d+.018*ga((x-.66+.25*v)/.063)*ga((v+.32)/.34)-.017*ga((x-2.42-.6*v)/.215)*ga((v-.33)/.42)
    # Orbit, temporal depression, zygomatic arch and subnarial groove.
    ex,ey,ez,er=p['eye']; nx,ny,nz,nr=p['nar']
    k=er/.036
    d=d+.018*k*ga2((u-ex)/(.052*k),(h-ez)/(.042*k))
    d=d-.012*k*ga2((u-ex-.012*k)/(.068*k),(h-ez-.042*k)/(.024*k))
    d=d-.009*k*ga2((u-ex-.013*k)/(.107*k),(h-ez+.051*k)/(.028*k))
    d=d+.009*k*ga2((u-ex-.138*k)/(.063*k),(h-ez+.03*k)/(.053*k))
    d=d+.016*k*ga2((u-nx)/(.023*k),(h-nz)/(.013*k))
    # A shallow antorbital fossa under the maxillary ridge, living soft
    # tissue spans the fenestrae. Shifting muscle volume behind the orbit.
    # Keep the upper airway and temporal profile rounded.
    cheek=fade(.31,.8,abs(fy))
    if p['kind']=='Allosaurus':
        d=d+cheek*(.0175*ga2((u-.452)/.121,(h-.031-.16*(u-.411))/.077)
                 +.012*ga2((u-.050)/.071,(h-.039)/.078)
                 -.012*ga2((u-.31)/.188,(h+.032+.148*(u-.411))/.021)
                 -.014*ga2((u-.109)/.059,(h+.053)/.061)
                 -.012*ga2((u-.315)/.142,(h-.128+.145*(u-.29))/.037))
        d=d-.005*ga2((u-.577)/.172,(h-.137+.274*(u-.595))/.064)
        # Deltoid sweeps over the humeral head, tapering caudodorsally.
        d-=cheek*(.119*ga2((x-1.408+.23*(z-1.90))/.218,(z-1.90)/.256)
                +.027*ga2((x-1.26+.63*(z-2.00))/.19,(z-2.019)/.30))
    elif p['kind']=='Diplodocus':
        d=d+cheek*(.008*ga2((u-.009)/.041,(h-.036)/.064)
                  +.007*ga2((u-.33)/.057,(h+.027)/.039)
                  -.005*ga2((u-.106)/.051,(h+.045)/.051))
    return d
def lattice(p,res):
    a=p['axis']; sk=p['skull']
    # More samples at the snout, fewer per metre along the whip tail.
    def segment(lo,hi,step):
        return np.linspace(lo,hi,max(2,round((hi-lo)/step*res)),endpoint=False)
    lo=a[0][0];hi=a[-1][0]
    x=np.r_[lo-.005,segment(lo,-1.74,.061),segment(-1.74,min(sk-.32,3.44),.026),
            segment(min(sk-.32,3.44),sk-.32,.033) if sk-.32>3.44 else [],segment(sk-.32,hi,.006),hi,hi+.005]
    x=np.unique(x)
    low,high,r=spline(a)(np.clip(x,lo,hi)).T
    # Collapse the grid around the axial column beyond the girdles.
    fw=p.get('fore')
    xm=max(q[1]+q[3] for q in fw) if fw else 1.
    ext=fade(-1.82,-1.18,x)*fade(xm+.59,xm+.09,x)
    margin=r*.12+.009
    floor=np.minimum(low-margin,-.071*ext+(1-ext)*(low-margin))
    ceil=high+margin
    breadth=np.maximum(r+margin,ext*p.get('half',1.28))
    yy=np.linspace(-1,1,int(112*res)+1)
    zz=np.linspace(0,1,int(181*res)+1)
    return x,yy,zz,breadth,floor,ceil,(low,high,r)
def field(p,res):
    x,y,z,w,lo,hi,bounds=lattice(p,res)
    out=np.full((len(x),len(y),len(z)),.21,dtype='f')
    for i in range(1,len(x)-1,28):
        j=min(i+28,len(x)-1)
        def sl(v):return v[i:j,None,None].astype('f')
        a=sl(x);b=sl(w)*y[None,:,None].astype('f');c=sl(lo)+sl(hi-lo)*z[None,None,:].astype('f')
        d=trunk_sdf(p,a,b,c,[sl(k) for k in bounds])
        for k in p['joints']:
            q=p['rear' if k=='hind' else 'fore']
            xl=min(v[1]-v[3] for v in q)-.28
            xr=max(v[1]+v[3] for v in q)+.28
            if x[j-1]<xl or x[i]>xr: continue
            df=limb_sdf(p,k,a,b,c)
            t=fade(.3,.67,c/q[-1][0])
            join=.012+t*(.21 if k=='hind' else .161)
            d=smin(d,df,join)
        out[i:j]=d
    out[:,0,:]=out[:,-1,:]=out[:,:,0]=out[:,:,-1]=.081
    assert np.isfinite(out).all(),np.argwhere(~np.isfinite(out))[:5]
    vs,fs,_,_=marching_cubes(out,0,allow_degenerate=False,gradient_direction='ascent')
    ix=np.arange(len(x));a,b,c=vs.T
    verts=np.column_stack((np.interp(a,ix,x),np.interp(a,ix,w)*(b*2/(len(y)-1)-1),
        np.interp(a,ix,lo)+np.interp(a,ix,hi-lo)*c/(len(z)-1)))
    # Ensure the signed volume is positive.
    v0,v1,v2=verts[fs].transpose(1,0,2)
    if np.einsum('ij,ij->',v0,np.cross(v1,v2))<0:fs=fs[:,::-1]
    # Taubin filter. The alternating steps limit shrinkage at joints and snout.
    edges=np.concatenate([fs[:,[0,1]],fs[:,[1,2]],fs[:,[2,0]]])
    n=len(verts)
    m=coo_matrix((np.ones(len(edges)),edges.T),shape=(n,n)).tocsr()
    total=np.maximum(1,m.sum(axis=1).A)
    for fac in [.46,.45,.42,-.39,.47,-.39]:
        verts+=fac*(m@verts/total-verts)
    return verts,fs.copy()
def skin(p,res=1.):
    h=sha1(pathlib.Path(__file__).read_bytes()+str(p).encode()+str(res).encode()).hexdigest()[:10]
    cache=ROOT/('caches/form_'+p['kind']+'_'+h+'.npz')
    if not cache.exists():
        v,f=field(p,res)
        np.savez(cache,v=v.astype('f'),f=f)
    c=np.load(cache)
    return c['v'],c['f']
def masks(p,v):
    x,y,z=v.T
    a=p['axis'];lo,hi,r=spline(a)(np.clip(x.astype(float),a[0][0],a[-1][0])).T
    axial=trunk_sdf(p,x,y,z,(lo,hi,r))
    d={}
    for part in p['joints']:
        l=limb_sdf(p,part,x,y,z)
        top=(p['rear'] if part=='hind' else p['fore'])[-1][0]
        w=.062+.27*fade(.27,.67,z/top)
        d[part]=fade(-w,w,axial-l)*fade(1.,.80,z/top)
    wt=np.maximum(0,1-sum(d.values()))
    dors=sat((z-lo)/(hi-lo))*wt+(1-wt)*sat(z/(p['hip']*1.6))
    return d,dors,wt
