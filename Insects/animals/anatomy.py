"""Anatomical details, integrated oral structures, lid and breathing controls."""
from project import *
from geometry import *
from shading import *
from animals.surface import spline,trunk_sdf
import numpy as np,random
from scipy.interpolate import RectBivariateSpline
def facial_surface(p):
    # A local map of the implicit envelope used for brow scales and creases.
    sx=p['skull']; z0=p['head']; k=p['eye'][-1]/.036
    x=np.linspace(-.19*k,p['axis'][-1][0]-sx,185)
    z=np.linspace(-.29*k,.28*k,128)
    a=x[:,None]+sx;b=z[None,:]+z0
    lo=np.zeros((len(x),len(z)));hi=lo+.33*k
    for i in range(15):
        m=(hi+lo)*.5
        inside=trunk_sdf(p,a,m,b)<0
        lo=np.where(inside,m,lo);hi=np.where(inside,hi,m)
    return RectBivariateSpline(x,z,lo).ev

def eye_shader(name,c1,c2):
    g=Graph(name+' • stroma',c1,.184)
    local=g.vm('SUBTRACT',g.coord('Generated'),(.5,.5,.5))
    st=g.noise(g.vm('MULTIPLY',local,(11,2,9)),3.8,4,.57,0)
    g.bs(Base_Color=g.ramp(st,[(.23,'160e08'),(.48,c1),(.69,c2)]),Coat_Weight=.31,Coat_Roughness=.081)
    return g.done()
def palpebral_skin(name,hunter):
    """Moist stretched skin over the eye, narrowing into the conjunctiva."""
    g=Graph(name+' • palpebral folds','3c2e1d',.41)
    generated=g.coord('Generated')
    pos=g.vm('MULTIPLY',generated,(1.,.35,.69))
    fine=g.noise(pos,32.,4,.63,.22)
    grain=g.noise(pos,7.4,6,.64,.11)
    scales=g.cells(g.vm('ADD',pos,g.scale(g.noise(pos,8.,2,.55,0,True),.042)),25.)
    pattern=g.ramp(grain,[(.21,'15120f'),(.46,'30271d'),(.64,'473c2f'),(.82,'746043')])
    if not hunter:pattern=g.ramp(grain,[(.21,'211a14'),(.43,'34291f'),(.64,'4b3a2a'),(.80,'67523d')])
    p=g.mix(.27,pattern,g.map(fine,.19,.8,.3,1.62),'MULTIPLY')
    wet=g.wet()
    normal=g.bump(g.add(fine,g.mul(g.map(scales,.012,.158),.515)),.49,.00046,g.bump(grain,.41,.00088))
    g.bs(Base_Color=p,Normal=normal,Roughness=g.mad(wet,-.127,g.mad(fine,.184,.493)),Specular_IOR_Level=.289,
         Coat_Weight=g.mad(wet,.045,.016),Coat_Roughness=.32)
    return g.done()

def head(p,col,seed=0,detail=True):
    result={}
    def keep(ob,bone='skull'):
        result.setdefault(bone,[]).append(ob)
        return ob
    rng=random.Random(315+seed)
    sx=p['skull'];sz=p['head']
    ex,ey,ez,er=p['eye']; nx,ny,nz,nr=p['nar']; k=er/.036
    def at(u,y,z):return V((sx+u,y,sz+z))
    sy=facial_surface(p)
    def surf(u,z,s=1,off=0):return at(u,s*(float(sy(u,z))+off),z)
    palette=p['palette']
    hunter=p['kind']=='Allosaurus'
    portrait=hunter or p['kind']=='Diplodocus' and seed in (0,1)
    lid_skin=palpebral_skin(p['kind'],hunter) if portrait else None
    scale=grain('Orbital scales • '+p['kind'],[palette[0],palette[1],palette[2]],18,.58,8,.002,True)
    horn=grain('Spotted scutes • '+p['kind'],[palette[1],palette[2],palette[3]],13,.52,11,.00082,True)
    rift=grain('Wrinkle',[palette[0],'34281c','6a5240'],15,.52,10,.00086)
    mucosa=grain('Commissure • deep' if hunter else 'Mucosa',(['110706','331513','562f27'] if hunter else ['240c0b','58201d','7d4538']),8,.239,13,.0012)
    dark=plain('Inner eyelid • depth','160e0b',.36,Coat_Weight=.4)
    glint=plain('Cornea • melanin','211809',.235,Coat_Weight=.35,Coat_Roughness=.15)
    pmat=plain('Pupil','020303',.129,Coat_Weight=1,Coat_Roughness=.044)
    iris=eye_shader(p['kind'],'563612','9c7b38')
    iris2=eye_shader('Peripheral','482512','633b12')
    iris3=eye_shader('Light fibres','825627','c7944d')
    tooth=grain('Enamel',['9c805a','d4c093','f6e6be'],7,.25,6,.00025)
    bone=grain('Beak and claw',['1a1712','504336','8a795d'],6,.38,5,.0014)
    # Scales on orbital rim and along the jaw line. The socket is tapered posteriorly.
    for s in [-1,1]:
        label='L' if s>0 else 'R'
        pad=Mesh();sol=Mesh(); lid=Mesh();closed=[]
        # Eye lies in its orbit, sclera mostly hidden. Model a convex, moist outer cap.
        center=at(ex,s*(float(sy(ex,ez))-.0077*k),ez)
        rr=er*.858
        sol.bulb(center,(rr,rr,rr),0,40,24)
        # Curved radial iris annuli with fine fibres and limbal ring.
        m=104 if detail else 36
        rradii=[.001,.202,.291,.369,.46,.541,.592]
        annuli=[]
        for r in rradii:
            annuli.append([tuple(center+rr*(X*(r*cos(a))+Z*(r*sin(a))+Y*s*(sqrt(1-r*r)+.007))) for a in np.arange(m)*2*pi/m])
        sol.patch(annuli,1,wrap=True,flip=s<0)
        sol.ix[-m*6:]=[[1,1,rng.choice([2,2,3,4]),rng.choice([2,2,3,2,4]),3,0][i] for i in range(6) for j in range(m)]
        keep(sol.build('Eye • '+label,[glint,pmat,iris,iris2,iris3],col),'gaze.'+label)
        # Upper and lower lid lofts. Each inner edge follows the sphere even in closure.
        for polarity in [1,-1]:
            n=80 if portrait else 42
            def at_lid(j,r,shut):
                u=2*j/n-1
                rim=sqrt(max(0,1-u*u))
                xx=.87*u*(1+.30*r)
                h=(-.06 if shut else (.415 if polarity==1 else -.34))
                zz=-.11*u+rim*(h*(1-r)+polarity*1.29*r)
                if portrait:
                    # Bell-shaped upper lid and looser folds on the ventral edge.
                    # Leave the meeting line unchanged in the full blink.
                    xx+=r*u*.095
                    zz+=rim*polarity*(r*(.159+.061*sin(6*u+polarity)+.03*cos(u*11))+
                        (.037*u+.008*sin(6*u+.5))*ramp(0.,.25,r+int(not shut))*(1-r))
                dx=xx*rr; dz=zz*rr
                disk=1-xx*xx-zz*zz
                sy0=float(sy(ex+dx,ez+dz))
                skin=sy0+(.0061*k*(1-r)**.5 if r<1 else -.002*k)
                off=abs(center.y)+rr*(sqrt(max(0,disk))+.06+.043*sin(pi*r))
                yy=max(skin,off) if disk>0 else skin
                if 0<disk<.1:yy=skin+(yy-skin)*smooth(disk/.1)
                if portrait:
                    arc=r+.031*sin(4*u+polarity)+.018*sin(10*u+1.7*r)
                    ridges=.00082*sin(16.3*arc+.84*u)+.00024*sin(36*arc+1.3*sin(5*u))
                    yy+=k*rim*ramp(0,.09,r)*ramp(1.,.7,r)*(ridges+.00035*cos(21*u+arc*4))
                    yy+=k*(.0005*sin(u*23+r*9)+.00033*sin(u*57-3*r))*ramp(.13,.46,r)
                    yy-=k*(.0094+.0013*sin(11*u)+.00083*sin(18*u+polarity))*ramp(.40,.89,r)
                return tuple(at(ex+dx,s*yy,ez+dz))
            if portrait:
                # A single welded strip, so normals flow across radial creases.
                ts=np.r_[0.,.034,.061,np.linspace(.089,1.,34)]
                lid.patch([[at_lid(j,r,False) for j in range(n+1)] for r in ts],1,flip=s*polarity>0)
                begin=len(lid.ix)-(len(ts)-1)*n
                lid.ix[begin:begin+n]=[0]*n
                closed.extend(at_lid(j,r,True) for r in ts for j in range(n+1))
            else:
                ts=(0,.045,.117,.32,.56,.72,.89,1.)
                for i,t in enumerate(ts[:-1]):
                    strips=[]
                    for r in (t,ts[i+1]):
                        strips.append([at_lid(j,r,False) for j in range(n+1)])
                        closed.extend(at_lid(j,r,True) for j in range(n+1))
                    lid.patch(strips,0 if i==0 else (1 if i<4 else 2),flip=s*polarity>0)
            for row in range(2 if detail else 1):
                count=15+6*row
                pts=[]
                for j in range(count):
                    a=pi*(j+.54)/count
                    dx=cos(a)*(.042+.010*row+rng.uniform(-.004,.004))*k
                    dz=(sin(a)*polarity*(.031+.012*row+rng.uniform(-.004,.004))-cos(a)*.003)*k
                    rad=k*rng.uniform(.00251,.00559)
                    if not detail and j%2:continue
                    u=ex+dx; v=ez+dz
                    if portrait:
                        u+=k*(.0017*sin(j*9.2+.4*row))
                        v+=k*(.0031*cos(j*5.4+1.32*row))
                        rad*=.78+.17*sin(5.7*j+.65*row)
                    loc=surf(u,v,s,-rad*(.91+.142*cos(13*a+row) if portrait else .756)-((.0035 if hunter else .00086)*k if portrait else 0.))
                    rot=Euler((0,-a*polarity+(.42*sin(7*j+row) if portrait else 0),0)).to_matrix()
                    chosen=rng.choice([0,0,1])
                    if portrait:
                        pad.bulb(loc,(rad*1.38,rad*.539,rad*.75),3 if hunter or j%3 else chosen,13,7,rot,.858)
                    else:pad.bulb(loc,(rad*1.427,rad*.795,rad*.931),chosen,10,6,rot,.774)
        eyelid=keep(lid.build('Palpebra • '+label,([dark,lid_skin] if portrait else [dark,rift,scale]),col))
        eyelid.shape_key_add(name='Rest')
        blink=eyelid.shape_key_add(name='Blink')
        blink.data.foreach_set('co',np.array(closed,dtype='f').ravel())
        for j in range(1,26):
            t=4.76*j+seed*.66+rng.uniform(-.52,.53) if s<0 else blinks[j-1]
            if s<0:
                if j==1:blinks=[]
                blinks.append(t)
            if (44<t<49) and seed==0:t=45.89
            if t>101 and seed==4:continue
            for o,r in [(-.11,0),(0,1),(.06,1),(.206,0)]:
                key(blink,'value',r,t+o)
        if seed==4:
            for t,factor in [(101,0),(102,.34),(103,1),(112,1)]:key(blink,'value',factor,t)
        # Nostril vestibule. Low dark opening and fleshy raised rim.
        nose=Mesh()
        def naris_ring(rad,dep):
            n=64 if hunter else 36
            rrw=[]
            for j in range(n):
                a=2*pi*j/n
                u=nx+nr*(1.20*rad*cos(a)+.21*rad*sin(a)+.074*sin(2*a)*rad+.018*sin(7*a)*rad)
                v=nz+nr*(.604*rad*sin(a)-.225*rad*cos(a)-.126*rad*cos(2*a)+.019*rad*sin(8*a))
                off=dep*k
                if hunter:
                    off+=k*(.00045*cos(7*a+.82*rad)+.00027*sin(16*a-2*rad))*rad
                    off+=.0011*k*sin(a+.8)*ramp(.65,1.,rad)
                rrw.append(surf(u,v,s,off))
            return rrw
        if hunter:
            sect=[(.008,.00218),(.49,.0023),(.74,.00283),(.79,.0033),(.858,.0047),
                  (.935,.00431),(1.02,.00315),(1.16,.0025),(1.32,.00027),(1.48,-.0053)]
            nose.patch([naris_ring(*l) for l in sect],2,True,flip=s<0)
            nose.ix[:3*64]=[0]*(3*64)
            nose.ix[3*64:5*64]=[1]*(2*64)
        else:
            for i in range(4):
                row=[naris_ring(rad,dep) for rad,dep in [(.009,.0028),(.795,.00226),(.885,.0033),(1.013,.00262),(1.47,-.0052)][i:i+2]]
                nose.patch(row,0 if i==0 else (1 if i==1 else 2),True,flip=s<0)
        keep(nose.build('Naris • '+label,[plain('Vestibule','100b08',.83),rift,grain('Nasal tissue • '+p['kind'],['10110b','332b20','4a3c28'],7,.609,10,.00076)],col),'naris.'+label)
        # Short ear opening, orbital creases and labial scutes.
        eu=ex-.112*k;ev=ez-.052*k
        pad.bulb(surf(eu,ev,s,-(.0041 if hunter else .001)*k),(.006*k,.005*k,.012*k),4 if hunter else 2,12,8,Euler((0,.42,0)).to_matrix())
        if detail:
            for j in range(3):
                a=j*.016
                points=[surf(ex+k*(-.034-.069*t),ez+k*(.014-a+(.041-a*1.79)*t-.007*sin(pi*t)),s,-(.0071 if hunter else .00299)*k) for t in np.linspace(0,1,12)]
                ix=rng.choice([0,0,1])
                pad.tube(points,[k*(.0019 if hunter else .0026)*(.31+sin(pi*j/11)) for j in range(12)],3 if hunter else ix,7)
            for j in range(73):
                u=rng.uniform(ex+.044*k,nx-.012*k)
                z=ez-k*rng.uniform(.07,.148)
                loc=surf(u,z,s)
                if abs(loc.y)<.075*k:continue
                rad=k*rng.uniform(.0014,.0057)
                pad.bulb(loc-Y*(s*(rad*.512+(.00265*k if hunter else 0.))),(rad*1.3,rad*.58,rad*.81),3 if hunter else 1,9,5,e=.83)
        if seed==0 and s==-1:
            # A small healed nick over one brow.
            for j in [0,1]:
                pts=[surf(ex+k*(-.055+.051*t+.002*j+.0017*sin(10*t)),ez+k*(.089-.053*t),s,-.00081*k) for t in np.linspace(0,1,15)]
                pad.tube(pts,[k*.00079*(.13+sin(pi*i/14)) for i in range(15)],2-j,7)
        keep(pad.build('Facial shields • '+label,[scale,horn,rift]+([lid_skin,dark] if portrait else []),col))
    # Articulated mandible with lip roll, tongue, gingiva and front tooth arcade.
    mandible(p,col,keep,at,k,sy,rng,[horn,scale,rift,dark,mucosa,tooth,bone])
    return result

def mandible(p,col,keep,at,k,sy,rng,mats):
    jaw=Mesh();upper=Mesh()
    g=Graph('Dentary • '+p['kind'],p['palette'][2],.47)
    pos=g.coord('Generated')
    u,v,z=g.split(pos)
    rnd=g.noise(pos,6.941,5,.61,.084)
    n=g.noise(g.vm('MULTIPLY',pos,(3.89,1.47,1.36)),37.,3,.62)
    cells=g.cells(g.vm('MULTIPLY',pos,(3.89,1.47,1.36)),24.,False)
    tone=g.mad(rnd,.52,g.mad(z,-.37,g.mad(n,.31,.409)))
    base=g.ramp(tone,[(.15,p['palette'][0]),(.445,p['palette'][1]),(.57,p['palette'][2]),(.76,p['palette'][3]),(.93,p['palette'][4])])
    rough=g.mad(g.wet(),-.184,g.mad(n,.22,.392))
    g.bs(Base_Color=g.mix(.15,base,g.map(cells,.312,.84,1.29,.19),'MULTIPLY'),
         Normal=g.bump(g.sub(n,cells),.61,.0021,g.bump(rnd,.7,.0071)),Roughness=rough)
    mats.append(g.done())
    hunter=p['kind']=='Allosaurus'
    robust=p['kind']=='Camarasaurus'
    length=p['axis'][-1][0]-p['skull']
    # Duller upper labial scales transition from darker cheek skin to a wet edge.
    # Distinct colours under the maxilla keep the soft covering from reading
    # as parallel bright contours when viewed against the light.
    edgepal=['1d1916','4f4533','776443'] if not hunter else ['0e130f','343426','62573f']
    mats.append(grain('Labial margin • '+p['kind'],edgepal,9,.494,21,.0017,True))
    hx,hz=p['hinge']
    axis_profile=spline(p['axis'])
    us=np.linspace(hx-.119*k,length-.025*k,153)
    def profile(u):
        low,high,r=axis_profile(u+p['skull'])
        t=(u-us[0])/(us[-1]-us[0])
        # Lower edge of upper jaw. The mouth corner recedes into the cheek.
        lip=low-p['head']+k*(.049*(1-smooth(t*2.045))+.0038*sin(t*8)+.0007*sin(t*46)+.00045*cos(t*71))
        rad=r*(.899+.038*sin(t*pi)+.009*sin(t*24))*(.48+.52*ramp(0,.31,t))
        rad*=1-.99*smooth(max(0,(t-.928)/.072)**2.42)
        h=k*(.075+.017*sin(t*5.8)-.009*t+.026*smooth(t*4)*smooth((.51-t)/.35))*(.26+.74*ramp(0,.231,t))*(1-.87*smooth(max(0,(t-.90)/.10)**2.18))
        if hunter:
            h*=1.216+.384*(1-t)
            rad*=.985+.082*(1-t)
        # Fleshy cheek, rounded chin and tucked labial commissure.
        lip+=k*.008*ramp(.68,.96,t)
        h*=.25+.75*ramp(.016,.196,t)
        rad*=.85+.15*ramp(.082,.26,t)
        if robust:h*=1.42
        return t,lip,rad,h
    rows=[]
    for u in us:
        t,lip,r,h=profile(u)
        top=lip+.0086*k-.006*k*ramp(.938,1,t)
        rows.append([at(u,r*sg(cos(b),.80),top-h*.51+h*.5*sg(sin(b),.75)) for b in np.arange(40)*pi/20])
    jaw.patch(rows,7,True,True)
    # The upper quadrant of the actual dentary cross section is gingiva.
    # This keeps the gum line connected through the taper of the muzzle.
    for j in range(len(rows)-1):
        t=(j+.5)/(len(rows)-1)
        if not .095<t<.96:continue
        for rj in (range(5,15) if hunter else range(4,16)):jaw.ix[40*j+rj]=4
    seams=[]
    for s in [-1,1]:
        pts=[[],[],[],[]]
        for u in us:
            t,lip,r,h=profile(u)
            pts[0].append(at(u,s*r*.638,lip+.0057*k))
            pts[1].append(at(u,s*r*.689,lip-.004*k))
            pts[2].append(at(u,s*r*.817,lip-.009*k))
            pts[3].append(at(u,s*r*.84,lip+.002*k))
        # The fleshy labial margin blends into the upper jaw.
        strips=[]
        for u in us:
            t,l,r,h=profile(u)
            fl=ramp(.162,.361,t)*ramp(1.,.942,t)
            softness=k*fl
            edge=r*.834
            row=[]
            for h0,offset in [(-.0048,-.006),(-.002,.0014),(.002,.0021),(.006,.0009),(.011,.0002),(.016,-.001),(.021,-.0017),(.028,-.005)]:
                z=l+softness*(h0+.00045*sin(311*u)+.00072*sin(127*u))
                surface=float(sy(u,z))
                extent=max(edge*(1.-ramp(.003,.031,h0)),surface)
                radius=.42*r*(1-fl)+fl*(extent+softness*(offset+.00029*sin(631*u)+.0006*sin(103*u)*sin(228*u)))
                row.append(at(u,s*radius,z))
            strips.append(row)
        ind=upper.patch(strips,9,flip=s<0)
        seams.append((ind,len(strips)*len(strips[0])))
        for j,(mesh,ix,rr) in enumerate([(upper,8,.0024),(upper,3,.00149),(jaw,7,.0032),(jaw,3 if hunter else 4,.0016)]):
            mesh.tube(pts[j],[k*rr*(.08+.92*sin(pi*j/(len(us)-1))**.35) for j in range(len(us))],ix,10)
        # Small, scattered labial pits and inset scales follow the living
        # surface. Use a different stream to leave the eruption pattern intact.
        if hunter or p['kind']=='Diplodocus':
            rr=random.Random(813+s)
            for j in range(44):
                u=k*(.192+j*.00856)+rr.random()*.0021
                if u>length-.063*k:continue
                t,l,r,h=profile(u)
                if not (.32<t<.91):continue
                a=rr.uniform(.00085,.00208)*k
                z=l+k*(.0254+.0046*sin(57*u)+.0031*cos(136*u)+rr.uniform(-.0026,.0026))
                y=float(sy(u,z))
                if y<.039:continue
                upper.bulb(at(u,s*(y-.28*a),z),(a*1.17,.55*a,a*.873),3 if j%3 else 8,9,5,e=.81)
        # Dark liner reaches from cheek to gums.
        jaw.patch([pts[1],pts[2],pts[3]],3,flip=s<0)
        palate=[]
        for u in us[9:-6]:
            t,l,r,h=profile(u)
            palate.append([at(u,s*r*d,l+k*(.0044-.003*math.cos(d*pi))) for d in [.791,.61,.28,0.]])
        upper.patch(palate,3,flip=s>0)
    q=profile(us[-8])
    tongue=[]
    for u in us[12:-5]:
        t,l,r,h=profile(u)
        wt=ramp(.116,.269,t)*ramp(.948,.80,t)
        tongue.append([at(u,r*.497*wt*cos(a),l+k*(.0011+wt*(.0069+.012*sin(a)))) for a in np.arange(32)*pi/16])
    jaw.patch(tongue,4,True,True)
    upper.bulb(at(us[len(us)//2],0,q[1]+.012*k),(length*.412,q[2]*.79,.012*k),3,30,10)
    for s in [-1,1]:
        for i in range(0 if p['kind']=='Stegosaurus' else 9):
            if hunter:
                u=length-k*(.069+.037*i)
                t,l,r,h=profile(u)
                top=at(u,s*r*.507,l+.026*k)
                tip=top+V((-.012,0,-rng.uniform(.052,.068)))
                upper.tube([top,top.lerp(tip,.58)+X*.005,tip],[(.008,.015),(.007,.01),(.001,.002)],5,9,up=Y)
                bottom=top-V((.014,s*r*.135,.033))
                jaw.tube([bottom,bottom+V((-.006,0,.024))],[.009,.001],5,8)
                continue
            phi=(i+.46)*pi/18
            u=length-k*(.074+.091*(1-cos(phi)))
            y=s*k*.081*sin(phi)
            t,l,r,h=profile(u)
            top=at(u,y,l+.012*k)
            tip=top+V((.009*k,s*.002*k,-k*rng.uniform(.026,.033)))
            upper.tube([top,top.lerp(tip,.74),tip],[k*(.012 if robust else .006),k*(.01 if robust else .005),k*.003],5,9)
            bottom=top-V((.013*k,0,.01*k))
            jaw.tube([bottom,bottom+V((.004*k,0,.021*k))],[.005*k,.003*k],5,8)
    keep(jaw.build('Mandible • tongue and dental arcade',mats,col),'jaw')
    # Share pigmentation in rest coordinates across the maxillary seam.
    torso=next(q for q in col.objects if q.name.endswith(' • hide'))
    mx=keep(upper.build('Maxilla • labial seal and palate',mats+[torso.data.materials[0]],col))
    rest_space(mx,torso,p)
    shade=np.zeros(len(mx.data.vertices),dtype='f')
    for idx,total in seams:
        shade[idx:idx+total]=np.tile([.73,.66,.57,.49,.33,.16,.038,0],total//8)
    attrib(mx.data,'Labial shade',shade)

def rest_space(detail,torso,p):
    me=detail.data
    v=np.empty(len(me.vertices)*3,dtype='f')
    me.vertices.foreach_get('co',v)
    rest=me.attributes.new('Rest metres','FLOAT_VECTOR','POINT')
    rest.data.foreach_set('vector',v)
    x,y,z=v.reshape(-1,3).T
    a=p['axis']
    low,high,width=spline(a)(np.clip(x.astype(float),a[0][0],a[-1][0])).T
    attrib(me,'Dorsoventral',np.clip((z-low)/(high-low),0,1))
    attrib(me,'Axial',np.ones(len(x)))

def feet(p,col):
    result={}
    nail=grain('Ungual sheath',['201911','57452e','9a7e5b'],3.4,.44,9,.002)
    scute=grain('Manual and pedal scales',['3d2d1d','644d36','93714b'],5,.49,8,.0016)
    for part,q in p['joints'].items():
        for s in [-1,1]:
            sign='L' if s==1 else 'R'
            k=p['hip']/2.91
            fore=(part=='fore')
            x,y,z=q[-2]
            for j in range(1 if fore else 3):
                m=Mesh()
                if fore:
                    root=V((x+.046*k,s*(y-.155*k),.137*k))
                    d=V((.45,-s*.93,0))
                    length=.194*k
                else:
                    root=V((x+.273*k,s*(y+(.131-.126*j)*k),(.126-.008*j)*k))
                    d=V((.874,s*(.252-.067*j),0))
                    length=(.31-.040*j)*k
                r=.32*length
                tip=root+d*length-Z*root.z*.723
                m.tube([root,root.lerp(tip,.39)+Z*r*.46,root.lerp(tip,.7)+Z*r*.35,root.lerp(tip,.91)+Z*r*.1,tip],
                       [r,r*.87,r*.63,r*.294,r*.06],0,14,tall=1.19)
                m.bulb(root+d*r*.1,(r*1.17,r*1.03,r*1.16),1,14,10)
                ob=m.build('Ungual • '+str(j+1),[nail,scute],col)
                result[part+'.'+sign+'.digit'+str(j+1)]=[ob]
    return result
