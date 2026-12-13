"""Osteoderms, keratin, claws and the flexed arms of the river observer."""
from project import *
from geometry import *
from shading import *
from animals.surface import spline
import random, numpy as np
def special(sk):
    p=sk.p
    if p['kind']=='Stegosaurus':
        plates(sk)
    elif p['kind']=='Allosaurus':
        horns(sk)
        arms(sk)
        feet(sk)
    elif p['kind']=='Diplodocus':nuchal(sk)
def vertebra(sk,x):
    return min(sk.axial,key=lambda k:abs((sk.bones[k][0].x+sk.bones[k][1].x)*.5-x))
def raised(p,x,y):
    lo,hi,r=spline(p['axis'])(x)
    return (lo+hi)*.5+(hi-lo)*.5*sqrt(max(0.,1-(y/r)**2))
def nuchal(sk):
    p=sk.p
    m=Mesh()
    rng=random.Random(901)
    ker=grain('Dorsal scales • umber',['302416','574b38','8d7852'],18,.51,3.5,.001)
    for x in np.arange(-4.91,7.361,.148):
        h=(.017+.071*expn((x+.64)/2.73)+.021*expn((x-5)/2.21))*rng.uniform(.68,1.39)
        z=raised(p,x,0)
        c=V((x,0,z-.33*h))
        start=len(m.v)
        m.tube([c,c+Z*.58*h-X*.09*h,c+Z*.81*h-X*.19*h,c+Z*h-X*.38*h],[h*.354,h*.283,h*.147,h*.042],0,7,up=X,tall=.34)
        m.tag(vertebra(sk,x),start)
    sk.bind(m.build('Paravertebral scales',[ker],sk.col))
def expn(q):return math.exp(-q*q)
def plates(sk):
    p=sk.p
    # Heights follow the proportions of R36730, including the reconstructed gaps.
    pos=[2.945,2.708,2.474,2.28,2.08,1.846,1.598,1.319,.968,.599,.21,-.22,-.707,-1.159,-1.64,-2.11,-2.565,-2.949,-3.284]
    scales=[.104,.12,.112,.126,.107,.127,.258,.352,.463,.490,.445,.535,.785,.66,.536,.382,.282,.175,.121]
    g=Graph('Dorsal plates • iron red','773419',.52)
    pt=g.coord('Generated')
    x,y,z=g.split(pt)
    channel=g.noise(g.vm('MULTIPLY',pt,(2.28,1.2,.64)),11.86,4,.55,.316)
    pit=g.noise(pt,67,3,.57)
    col=g.ramp(g.mad(channel,.34,g.mul(z,.69)),[(.05,'312718'),(.32,'493a28'),(.54,'68462c'),(.72,'83452b'),(.83,'69371e'),(.96,'312217')])
    g.bs(Base_Color=g.mix(.34,col,g.map(pit,.36,.71,.29,1.28),'MULTIPLY'),Normal=g.bump(pit,.5,.004,g.bump(channel,.66,.039)))
    mat=g.done()
    profiles=[(0,.44,.58,1),(.14,.67,.73,1.06),(.29,.91,.91,.85),(.45,1.13,1.,.73),(.56,1.08,.94,.55),(.68,.91,.706,.39),(.83,.58,.422,.28),(.964,.211,.134,.19),(1.,.054,.035,.083)]
    rng=random.Random(704)
    for i,(x,h) in enumerate(zip(pos,scales)):
        h*=1.36
        s=1 if i%2 else -1
        y=s*(.024+.09*h)
        z=raised(p,x,y)
        slope=math.atan2(raised(p,x+.02,y)-raised(p,x-.02,y),.04)
        u=V((cos(slope),0,sin(slope)))
        v=V((-sin(slope),.093*s,cos(slope)))
        w=(.071+.314*h)*rng.uniform(.91,1.13)
        thick=min(.057,.017+h*.065)
        m=Mesh();rows=[]
        for f,rneg,rpos,th in profiles:
            center=V((x,y,z-.069-h*.09))+v*f*h*1.132-u*w*f*(.16 if i<9 else .51)+Y*s*.037*f*h
            row=[]
            for j in range(34):
                a=j*2*pi/34
                q=(rpos if cos(a)>0 else rneg)*sg(cos(a),.82)
                r=sg(sin(a),.81)
                dx=q*w*(1.+.007*sin(i*4+j)+.027*sin(f*11+i))
                dy=r*thick*th*(1.+.094*sin(q*18+f*.2)+.058*cos(q*33+f))
                row.append(center+u*dx+Y*dy+Z*(.008*cos(17*q+i)*f))
            rows.append(row)
        m.patch(rows,0,True,True)
        o=m.build('Plate • %02d'%(i+1),[mat],sk.col)
        sk.rigid(o,vertebra(sk,x));sub(o,1)
    ker=grain('Caudal spines',['241d19','77624a','bc956c'],7,.37,9,.005)
    for x,L in [(-3.669,.599),(-3.996,.511)]:
        low,high,r=spline(p['axis'])(x)
        for s in [-1,1]:
            a=V((x,s*r*.71,(low+high)*.5))
            d=V((-.44,s,.46)).normalized()
            m=Mesh()
            m.tube([a,a+d*L*.19,a+d*L*.58+Z*.016,a+d*L*.89+Z*.009,a+d*L],
                   [.092,.078,.046,.019,.0036],0,12)
            o=m.build('Caudal spike',[ker],sk.col)
            sk.rigid(o,vertebra(sk,x))
    from animals.anatomy import facial_surface
    m=Mesh();at=V((p['skull'],0,p['head']))
    m.tube([at+V((x,0,z)) for x,z in [(.335,-.024),(.37,-.03),(.406,-.054),(.426,-.077),(.43,-.094)]],
           [(.061,.051),(.057,.048),(.044,.039),(.027,.023),(.018,.004)],0,16,up=Y)
    sk.rigid(m.build('Keratin • beak',[ker],sk.col),'skull')
def horns(sk):
    p=sk.p
    # Laterally compressed lacrimal ornaments. The rounded boss blends with the orbital rim.
    g=Graph('Lacrimal horn • russet','8f4a2c',.43)
    pt=g.coord('Generated')
    z=g.split(pt)[2]
    n=g.noise(g.vm('MULTIPLY',pt,(2.,1.43,.72)),9.,5,.62)
    flute=g.noise(g.vm('MULTIPLY',pt,(4.81,2.5,.59)),5.89,4,.62,.279)
    pitting=g.noise(pt,91,3,.61)
    amount=g.mad(z,.51,g.mad(n,.63,g.mad(flute,.37,-.196)))
    value=g.ramp(amount,[(.16,'201e17'),(.398,'373123'),(.61,'4c3320'),(.77,'73391e'),(.903,'975c34')])
    rough=g.mad(g.wet(),-.203,g.mad(pitting,.25,.461))
    g.bs(Base_Color=g.mix(.34,value,g.map(pitting,.35,.67,.18,1.3),'MULTIPLY'),Roughness=rough,
        Normal=g.bump(pitting,.66,.0013,g.bump(flute,.71,.00671,g.bump(n,.651,.008))))
    mat=g.done()
    for s in [-1,1]:
        m=Mesh();rows=[]
        for i,(x,y,z,r,w) in enumerate([(.214,.108,.068,.192,.065),(.222,.121,.132,.181,.066),(.231,.138,.152,.159,.062),(.24,.139,.171,.137,.059),(.266,.139,.202,.111,.051),(.282,.139,.223,.081,.043),(.288,.141,.251,.053,.029),(.285,.144,.275,.032,.015),(.271,.144,.284,.019,.009),(.26,.144,.288,.004,.002)]):
            a=V((p['skull']+x,y*s,p['head']+z))
            rows.append([a+X*r*sg(cos(t),.85)+Y*w*sin(t)*(1+.071*sin(t*11+i*.16)+.039*sin(i*1.312+t*5))+Z*r*.037*sin(t*3+s*.7) for t in np.arange(44)*2*pi/44])
        m.patch(rows,0,True,True)
        o=m.build('Supraorbital boss',[mat],sk.col)
        sk.rigid(o,'skull');sub(o)
        # Raised horn scales along the dorsolateral ridge. Small, discontinuous, no nasal crests.
        m=Mesh()
        for j in range(17):
            u=.117+j*.014;h=.121+.041*sin(.227*j-.39)
            m.bulb((p['skull']+u,(.175+.008*sin(.25*j)-.00126*j)*s,p['head']+h),(.011,.017,.009),0,12,8,e=.78)
        sk.rigid(m.build('Lacrimal shields',[mat],sk.col),'skull')
def extra_bones(sk):
    if sk.p['kind']!='Allosaurus':return
    for s,k in [(-1,'R'),(1,'L')]:
        a=V((1.468,.385*s,1.927))
        b=V((1.236,.49*s,1.542))
        c=V((1.586,.393*s,1.569))
        d=V((1.744,.36*s,1.443))
        sk.bone('Humerus.'+k,a,b,'dorsal.06')
        sk.bone('Carpus.'+k,b,c,'Humerus.'+k)
        sk.bone('Hand.'+k,c,d,'Carpus.'+k)
        for i in range(3):
            end=d+V((.14,s*.012,.073-.067*i))
            sk.bone('Finger.'+k+str(i),d,end,'Hand.'+k)
def arms(sk):
    ker=grain('Manual unguals',['120c08','342b23','63513a'],8,.39,4,.003)
    skin=grain('Antebrachial scales',['2e352b','565738','938160'],4,.61,31,.006)
    for s,k in [(-1,'R'),(1,'L')]:
        a,b=sk.bones['Humerus.'+k];c,d=sk.bones['Hand.'+k]
        m=Mesh()
        pts=[a+V((-.115,-s*.121,.224)),a-Y*s*.028+Z*.012,a.lerp(b,.32)-Y*s*.003,a.lerp(b,.71),b,b.lerp(c,.14)-Z*.048,b.lerp(c,.42)-Z*.031,b.lerp(c,.78),c,c.lerp(d,.51),d]
        r=[.097,.161,.142,.104,.091,.085,.083,.056,.051,.059,.05]
        m.tube(pts,r,0,16,up=Y,tall=1.12)
        ob=m.build('Flexed arm',[sk.body.data.materials[0]],sk.col)
        from animals.anatomy import rest_space
        rest_space(ob,sk.body,sk.p)
        # The outer face of the pronated arm lies beyond the pale ventral field.
        attrib(ob.data,'Labial shade',np.repeat([0,.03,.10,.29,.42,.47,.47,.48,.46,.48,.48],16))
        for j,n in enumerate(['Humerus.','Carpus.','Hand.']):
            g=ob.vertex_groups.new(name=n+k)
            for i in range(11):
                weights=[max(0,min(1,(5.7-i)/2.2)),max(0,min(1,(i-3.5)/2.2,(9-i)/1.6)),max(0,min(1,(i-7.4)/1.6))]
                if weights[j]>0:g.add(list(range(i*16,(i+1)*16)),weights[j],'REPLACE')
        sk.bind(ob);sub(ob)
        for i in range(3):
            m=Mesh()
            v=V((.113+.031*(i==1),s*.012,-.054-.06*i))
            a0=d+V((-.061,-s*.008,.05-.04*i))
            b0=a0+v*.67+Z*.01
            c0=a0+v
            m.tube([a0,b0,c0,c0+V((.016,0,-.034))],[.041,.033,.029,.022],0,11)
            m.tube([c0,c0+V((.043,-s*.021,-.052)),c0+V((.027,-s*.057,-.121)),c0+V((-.022,-s*.073,-.141))],[.028,.025,.012,.0017],1,11)
            ob=m.build('Finger '+str(i+1),[skin,ker],sk.col)
            sk.rigid(ob,'Finger.'+k+str(i));sub(ob)
def feet(sk):
    ker=grain('Pedal unguals',['191914','393128','74644d'],4,.39,5,.0026)
    skin=grain('Scutes • digitigrade',['20201a','4b4738','69654e'],7,.55,19,.003)
    ring=grain('Transverse scutella',['202219','464637','696044'],7,.53,8,.0025)
    for s,k in [(-1,'R'),(1,'L')]:
        for j in range(3):
            m=Mesh()
            p=V((.067,.304*s,.096))
            d=V(([.277,.379,.298][j],s*(j-1)*.177,0))
            vec=d.normalized();cross=Z.cross(vec)
            r=[.054,.061,.048][j]
            pts=[]
            for i in range(16):
                t=i/15
                pts.append(p+d*t+Z*(.01*cos(6*pi*t)-.047*t))
            m.tube(pts,[r*(1.42-.72*i/15+.08*cos(i*1.2)) for i in range(16)],0,14,up=cross,tall=.84)
            for i,a in enumerate(pts[4::2]):
                m.bulb(a+Z*(.038-i*.003),(.027,.046-i*.002,.014),2,9,5,Euler((0,.08,atan2(d.y,d.x))).to_matrix(),e=.66)
            end=pts[-1]
            m.tube([end,end+.064*vec+Z*.014,end+.119*vec-Z*.014,end+.142*vec-Z*.049],[.038,.034,.021,.002],1,13,up=cross)
            sk.rigid(m.build('Pes • toe '+str(j+2),[skin,ker,ring],sk.col),'hind.'+k+'.digit'+str(j+1))
