"""Production exhibit. Stylised bones and muscle groups fit the actual action rig.

This is a visual explanation of a mathematical model and a few measured
lengths. It is neither a specimen scan nor a new skeletal reconstruction.
"""
from geometry import *
from project import *
from shading import grain,plain,Graph
from animals.surface import spline
from mathutils import Matrix
from random import Random

def pigments():
    shell=grain('Bone cortex',['61442d','a98d60','ddcdb2'],8,.51,19,.00187)
    ends=grain('Articular ends',['624235','98734e','c4b495'],27,.62,4,.0034)
    bone=[shell,ends]
    fibre=[]
    for j,col in enumerate(['661e18','993728','994328','711e16','511e16']):
        g=Graph('Muscle • '+str(j),col,.497)
        v=g.coord('Generated')
        n=g.noise(g.vm('MULTIPLY',v,(2.2,3.,.81)),43.,4,.57,.157)
        c=g.mix(.76,col,g.map(n,.35,.63,.41,1.36),'MULTIPLY')
        g.bs(Base_Color=c,Normal=g.bump(n,.37,.0039),Sheen_Weight=.119)
        fibre.append(g.done())
    fibre.append(plain('Fascia','c39370',.52))
    kernel=plain('Rig • axis','de9a32',.29,Metallic=.27,Emission_Color='d98216',Emission_Strength=.85)
    brass=plain('Rig • joints','ecce75',.33,Metallic=.42,Emission_Color='ffe088',Emission_Strength=1.31)
    return bone,fibre,[kernel,brass]

def extremity(m,P,Q,r0,r1,s,kind='femur'):
    P,Q=V(P),V(Q)
    line=Q-P;n=line.normalized()
    cross=V((0,1,0))
    if abs(n.y)>.95:cross=X
    a=n.cross(cross).normalized();b=a.cross(n).normalized()
    # The shaft is waisted, slightly bowed and terminated in paired condyles.
    rings=[]
    t0=[0,.015,.047,.087,.146,.257,.413,.62,.807,.9,.944,.98,.9999]
    dims=[(.15,.18),(.91,.86),(1.29,1.1),(1.279,1.),(1.,.92),(.713,.71),
          (.616,.606),(.68,.661),(.804,.801),(1.,.944),(1.239,1.12),(1.066,1.061),(.28,.25)]
    for f,(rw,rh) in zip(t0,dims):
        w=(r0*(1-f)+r1*f)
        bend=.24 if kind=='femur' else .61
        mid=P.lerp(Q,f)+w*(bend*sin(1.17*pi*f)*a+s*(.44*f-.217)*b)
        ring=[]
        for u in np.linspace(0,2*pi,27,endpoint=False):
            fold=1.+.047*sin(u*3-.5+1.85*f)+.076*cos(u*2+.87*f)+.024*sin(7*u-f)
            ridge=max(0.,cos(u+1.-f*1.4))**11*.47*math.exp(-((f-.318)/.119)**2)
            notch=.38*max(0.,-sin(u))**7*ramp(.80,.989,f)
            ring.append(mid+w*(a*rh*sin(u)+b*rw*cos(u))*(fold+ridge-notch))
        rings.append(ring)
    m.patch(rings,0,True,True,True)
    # Infer the paired distal surfaces without exceeding nominal length.
    rot=Matrix((b,a,n)).transposed()
    for d in (-1,1):
        centre=Q-n*((Q-P).length*.061)+b*r1*(.211*s+.593*d)+a*r1*.273
        m.bulb(centre,(r1*.66,r1*.843,(Q-P).length*.061),1,17,13,rot)
    m.bulb(P+n*(line.length*.065)+b*(s*r0*.581),(r0*.664,r0*.898,line.length*.063),1,16,9,rot)
def specimen(mats):
    col=group('01   Measured lengths',group('Field laboratory'))
    specimen=read('research/species.json')['species'][0]['fossils'][0]
    bones=specimen['bone_lengths_mm']
    rock=grain('Fossil • ochre carbonate',['351f18','885032','c18c5e','f5d4a1'],6.,.51,19,.004)
    ends=grain('Fossil • articular facets',['72482d','b88660','dcbb87'],37.,.671,6,.003)
    plated=plain('Callipers • satin','837b69',.46,Metallic=.57)
    ink=plain('Callipers • index','bf9c65',.43,Emission_Color='edbb7d',Emission_Strength=.67)
    obs=[]
    for i,(name,rx,ry) in enumerate([('femur',.158,.152),('humerus',.145,.137)]):
        length=bones[name]/1000.
        a=V((-.8,.291-i*.567,.224))
        b=a+X*length
        m=Mesh()
        extremity(m,a,b,rx,ry,1,name)
        o=m.build(name.title()+' • proportional model',[rock,ends],col)
        o['Specimen reference']=specimen['specimen']
        o['Reference length mm']=bones[name]
        o['Form']='Interpretive. Nominal length follows the published long-axis measurement.'
        obs.append(o)
        m=Mesh()
        z=V((0,-.239,-.186))
        m.tube([a+z-X*.06,b+z+X*.058],.005,0,9)
        for k in range(round(length*100)+1):
            r=.038 if k%10==0 else .023 if k%5==0 else .0111
            start=a+z+X*(.01*k)
            m.tube([start,start-Y*r],.00187 if k%5==0 else .00091,1 if k%10==0 else 0,7)
        for end in [a,b]:
            m.tube([end+z-Y*.066,end+z+Y*.171,end+z+Y*.272+Z*.239],.0068,1,9)
        obs.append(m.build('Measuring rail • '+name,[plated,ink],col))
    return obs

def bones(sk,mats):
    col=group('02   Anatomical landmarks',group('Field laboratory'))
    os=[]
    def finish(m,name,tail=''):
        if not m.v:return
        o=m.build('Osteology • '+name+tail,mats,col)
        sk.rigid(o,name);os.append(o)
    p=sk.p
    axis=spline(p['axis'])
    # The same serial controls place the neural arches and centra.
    for chain in ['dorsal','cervical','tail']:
        for j,name in enumerate(sk.chains[chain]):
            a,b=sk.bones[name]
            m=Mesh()
            u=(b-a).normalized()
            up=u.cross(Y).normalized()*(1 if chain!='tail' else -1)
            n=2 if chain=='tail' or chain=='dorsal' and j<3 else 1
            for k in range(n):
                q=a.lerp(b,k/n);r=a.lerp(b,(k+1)/n)
                c=q.lerp(r,.55)
                w=float(axis(c.x)[2])
                thick=min(.147,w*.414)
                ht=min(.631,w*.855)
                m.tube([q.lerp(r,l) for l in (0,.1,.224,.67,.91,.987)],
                       [thick*t for t in (1.07,1.,.75,.83,1.07,1.03)],0,12,up=Y)
                m.tube([c-up*.1*thick,c+up*thick,c+up*ht*.46,c+up*ht-u*(.138*ht)],
                    [(thick*.78,thick*.73),(thick*.71,thick*.83),(thick*.22,thick*.812),(thick*.141,thick*.42)],0,11,up=Y)
                for side in (-1,1):
                    m.tube([c+up*thick*.46,c+up*thick*.76+Y*side*thick,c+up*thick+Y*side*thick*1.81-u*.074*w],
                            [thick*.61,thick*.34,thick*.26],0,9)
                    if chain=='cervical':
                        m.tube([c+Y*thick*side,c+Y*thick*side-up*thick,-u*(r-q).length*1.39+c+Y*side*.58*thick-up*thick*1.28],
                               [thick*.31,thick*.23,thick*.028],0,7)
                if chain=='tail' and w>.061:
                    for side in (-1,1):
                        m.tube([q+side*.72*thick*Y,q-up*thick+side*.719*thick*Y,q-up*ht*.743,q-up*ht*.862-u*w*.18],
                          [thick*.21,thick*.184,thick*.191,thick*.061],0,7)
            finish(m,name)
    for side,label in [(-1,'R'),(1,'L')]:
        v=side*Y
        for j in range(12):
            m=Mesh()
            x=.117+.213*j
            lo,hi,w=map(float,axis(x));rad=hi-lo
            pos=V((x,0,lo+.68*rad))
            start=pos+v*.167
            end=pos+v*w*.31-Z*(rad*.565)-X*.227
            pts=[]
            for t in np.linspace(0,1,19):
                q=start.lerp(end,t)+v*(w*.681*sin(t*pi)**.69)+Z*(.239*sin(t*pi*1.78))
                q+=X*(.126-.197*t)*sin(t*pi)
                pts.append(q)
            r=.044*(1.-.29*j/12.)
            m.tube(pts,np.linspace(r*1.41,r*.413,19).tolist(),0,9,up=X,tall=.74)
            finish(m,'rib.'+label+'.'+str(1+j//2),' / '+str(j+1))
        for part in ['fore','hind']:
            L=part+'.'+label
            for j,n in enumerate(sk.chains[L]):
                a,b=sk.bones[n]
                m=Mesh()
                if j<2:
                    r=.156 if part=='hind' else .118
                    if j==0:extremity(m,a,b,r,r*.961,side,'femur' if part=='hind' else 'humerus')
                    else:
                        extremity(m,a+v*r*.371,b+v*r*.346,r*.58,r*.59,side,'tibia')
                        extremity(m,a-v*r*.473,b-v*r*.359,r*.489,r*.421,side,'fibula')
                elif j==2:
                    for i in range(5):
                        theta=-1.671+i*.854
                        prox=a+v*sin(theta)*.091
                        dest=b+v*sin(theta)*.166+X*cos(theta)*.077
                        m.tube([prox,prox.lerp(dest,.613),dest],[.046,.033,.051],0,9)
                else:
                    for i in range(5):
                        x=a+v*(i-2)*.065
                        l=(b-a)*(.71 if part=='hind' else .39)
                        m.tube([x,x+l*.43,x+l*.86,x+l*1.07-Z*.031],[.049,.055,.036,.017],0,9)
                finish(m,n)
        for n,is_pelvis in [('pelvis.'+label,True),('scapula.'+label,False)]:
            m=Mesh()
            if is_pelvis:
                a=V((0,side*.581,2.91))
                rows=[(-.628,.51,.026,.015),(-.422,.42,.112,.141),(-.158,.341,.127,.301),(.18,.336,.151,.314),(.512,.256,.11,.199),(.881,.178,.014,.032)]
                m.tube([a+X*x+Z*z for x,z,w,h in rows],[(w,h) for x,z,w,h in rows],0,17,up=Y)
                for orient in (-1,1):
                    m.tube([a+X*orient*.139+Z*.062,a+X*orient*.198-Z*.354,a+X*orient*.471-Z*.947-v*.291],
                      [(.082,.171),(.079,.132),(.097,.101)],0,12,up=v)
            else:
                a=V((2.51,side*.616,2.31))
                m.tube([a+V((-.96,.064*side,.971)),a+V((-.731,.123*side,.761)),a+V((-.18,0,.377)),a,a+X*.182-Z*.27],
                   [(.045,.109),(.033,.104),(.058,.134),(.143,.181),(.11,.128)],0,17,up=Y)
            finish(m,n)
    a,b=sk.bones['skull']
    m=Mesh()
    for s in [-1,1]:
        v=s*Y
        m.tube([a,a+.078*v+Z*.051,a+.123*v+.201*X+Z*.106,b+.095*v+.051*Z,b+.098*v],[.071,.059,.038,.028,.035],0,15)
        m.tube([a+.069*v+Z*.035,a+.101*v+.082*X-Z*.051,b+.088*v],[.053,.042,.029],0,11)
        for j in range(7):
            q=b+.081*v-X*(j*.011)
            m.tube([q,q-Z*.062+X*.013],[.009,.003],1,8)
    m.tube([b-Y*.091,b+X*.039,b+Y*.091],.029,0,13)
    finish(m,'skull')
    m=Mesh()
    a,b=sk.bones['jaw']
    for s in [-1,1]:
        m.tube([a+s*Y*.083,a+s*Y*.101-Z*.053+X*.17,b+s*Y*.071,b+X*.019],[.045,.036,.029,.021],0,11)
    finish(m,'jaw')
    return os


def muscles(sk,mats):
    # This is an exploded view of the profile envelopes in animals/surface.py.
    # Bundles are grouped by their nearest control, as in the rig.
    col=group('03   Envelope study',group('Field laboratory'))
    obs=[]
    def build(m,n):
        o=m.build('Muscle groups • '+n,mats,col)
        sk.rigid(o,n);obs.append(o)
    def fascicle(m,p,q,r,hue,up=Y,bulge=Z*.0,tall=1.):
        rows=np.linspace(0,1,19)
        pts=[p.lerp(q,t)+bulge*sin(pi*t) for t in rows]
        rad=[r*(.066+.934*sin(pi*t)**.685) for t in rows]
        m.tube(pts,rad,hue,31,up=up,tall=tall)
        # Thin fascial striations follow actual material coordinates.
        last=len(m.v)-31*len(pts)
        if r>.113:
            for j in range(0,31,3):
                bands=[V(m.v[last+31*k+j]) for k in range(1,len(pts)-2)]
                m.tube(bands,.00189,5 if j%4==0 else (hue+1)%5,4)
        # A short fascia at one end of selected groups.
        if r>.094:m.tube(pts[:3],[x*1.036 for x in rad[:3]],5,31,up=up,tall=tall)
    axis=spline(sk.p['axis'])
    for chain in ['tail','dorsal','cervical']:
        for j,n in enumerate(sk.chains[chain]):
            if j>15 and chain=='tail':continue
            a,b=sk.bones[n]
            m=Mesh()
            v=(b-a).normalized()
            start=a-v*.068
            finish=b+v*min(.78,.21+(b-a).length*1.7)
            w=float(axis(a.x)[2])
            if chain=='dorsal':
                for s in [-1,1]:
                    height=float(axis(a.x)[1]-axis(a.x)[0])
                    p=start+Y*s*w*.236
                    q=p+X*.215+Y*s*w*.159-Z*height*.544
                    fascicle(m,p,q,.16,1+j%4,up=X,bulge=Y*w*s*.686,tall=.79)
            elif chain=='cervical':
                for s in [-1,1]:
                    for k in range(2):
                        p=start+Y*s*w*(.647-.18*k)+Z*w*(.74-k*.87)
                        q=finish+Y*s*w*(.39-.125*k)+Z*w*(.61-k*.866)
                        fascicle(m,p,q,w*.327,(k+j)%4,tall=.893)
            else:
                for s in [-1,1]:
                    p=start+Y*s*w*.443
                    q=finish+Y*s*w*.251
                    fascicle(m,p,q,w*.414,j%4,tall=1.268)
                    fascicle(m,p+Z*w*.44,q+Z*w*.41,w*.257,(j+1)%4)
            build(m,n)
    for s,label in [(-1,'R'),(1,'L')]:
        v=Y*s
        for part in ['fore','hind']:
            name=part+'.'+label
            n=sk.chains[name][0]
            a,b=sk.bones[n];aa,bb=sk.bones[sk.chains[name][1]]
            m=Mesh()
            r=.356 if part=='hind' else .227
            for i in range(7):
                theta=-.81+pi*i/5
                u=v*sin(theta)*.79+X*cos(theta)*1.34
                p=a+u*r*.821+Z*(r*(1.98+sin(3.*theta))*.481)
                q=b+u*r*.532-Z*.063
                fascicle(m,p,q,r*(.603+.094*sin(2.*theta)),i%5,bulge=u*r*.551,tall=1.12)
            build(m,n)
            m=Mesh()
            for i in range(5):
                theta=-.27+pi*i/3.4
                u=v*sin(theta)+X*cos(theta)
                p=aa+u*r*.413+Z*.054
                q=bb+u*.081-Z*.129
                fascicle(m,p,q,r*.406,i%5,bulge=u*.051)
            build(m,sk.chains[name][1])
        m=Mesh()
        for j in range(6):
            p=V((1.41+.235*j,.426*s,3.422-.057*j))
            q=V((2.393+.114*j,.656*s,1.975+.096*j))
            fascicle(m,p,q,.154,(1+j)%4,bulge=v*(.341-.035*j))
        for j in range(4):
            p=V((-1.864+.341*j,.311*s,2.854+.147*j))
            q=V((.061,.773*s,2.18+.132*j))
            fascicle(m,p,q,.211,(1+j)%4,bulge=v*.177)
        build(m,'sacrum')
    return obs

def controls(sk,mats):
    col=group('04   Pose rig',group('Field laboratory'))
    obs=[]
    for n,(a,b) in sk.bones.items():
        d=(a-b).length
        r=min(.047,.075*d)
        m=Mesh()
        m.bulb(a,(r*.833,)*3,1,11,7)
        m.tube([a,a.lerp(b,.22),b],[.003,r,.0023],0,5)
        o=m.build('Control • '+n,mats,col,False)
        sk.rigid(o,n)
        obs.append(o)
    return obs
