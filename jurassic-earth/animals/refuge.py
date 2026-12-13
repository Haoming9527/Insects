"""A reconstruction of a small multituberculate and its sheltered forest-floor run."""
from project import *
from geometry import *
from shading import *
from world.flora import blade,bark,foliage
from world.hydrology import ground
from cinematography.lenses import lamp
from math import exp
from random import Random
from scipy.interpolate import PchipInterpolator
C=V((-12.50,-5.20,ground(-12.5,-5.2)+.034))
def camera(t):
    p=ramp(61.5,63.75,t)
    return C+V((.711-.041*p,-1.791,.241)),C+V((-.008+.038*p,.029-.067*p,.067)),207.-12.*p,10.,0.,1.975-.139*p
def coat():
    g=Graph('Mammal • guard hairs','5b4834',.78)
    p=g.coord()
    x,y,z=g.split(p)
    mott=g.noise(p,43,4,.58,.74)
    hair=g.noise(g.vm('MULTIPLY',p,(.42,2.,2.7)),384.,3,.721,.06)
    tone=g.mad(hair,.36,g.mul(mott,.58))
    band=g.map(g.add(z,g.mul(mott,.014)),.030,.012)
    shade=g.ramp(tone,[(.17,'150e0a'),(.33,'33251b'),(.45,'614631'),(.59,'946441'),(.683,'bb9568'),(.79,'d3ba86')])
    shade=g.mix(band,shade,'986d49')
    g.bs(Base_Color=shade,Normal=g.bump(hair,.66,.00054),Sheen_Weight=.273,Sheen_Roughness=.614)
    return [g.done(),grain('Paw pads',['36231f','684031','a4725f'],7.,.621,9.,.00036),
        plain('Sable eye','0d0706',.113,Coat_Weight=.82,Coat_Roughness=.053),
        plain('Rhinarium','211510',.28,Coat_Weight=.327),
        plain('Vibrissae','ac926e',.39),plain('Fine hairs • light','9b7950',.696,Sheen_Weight=.367),
        grain('Pinna • capillaries',['3b221a','754532','90604d'],6.,.661,13.,.00071),
        plain('Coarse guard hairs','301e15',.69,Sheen_Weight=.205)]
def animal():
    rng=Random(8341)
    m=Mesh();mats=coat()
    col=group('Refuge • multituberculate',group('Animals'))
    root=obj('Nutmeg • emerging',None,col)
    root.empty_display_size=.054;root['Animal']='Multituberculate analogue'
    # Positions, centre heights and radial widths in millimetres.
    body=np.array([[-36,35,1,2],[-32,37,16,21],[-19,41,28,29],[-3,42,31,31],[21,45,29,30],[56,43,27,29],[73,43,24,27],[88,46,21,23],[101,50,22,24],[114,53,23.2,24.5],[125,52,21,22],[134,48,18.5,17.3],[148,45,12.9,12.5],[157,44,8.8,8.1],[163,45,4.6,4],[165,45,1,1]])
    interp=PchipInterpolator(body[:,0],body[:,1:])
    def point(x,a):
        z,r,h=interp(x)
        crease=1+.027*math.cos(4*a+.53*x/26)
        orbit=math.exp(-((x-127)/5.7)**2-((sin(a)-.34)/.34)**2)
        return V((x,r*cos(a)*crease*(1-.102*orbit),z+h*sin(a)))*.001
    m.patch([[point(x,a) for a in np.arange(44)*pi/22] for x in np.linspace(-36,165,97)],0,True,True)
    # Each taper follows a root, a shoulder and a tapered tip. Shorter on the muzzle.
    N=37681
    nr=np.random.default_rng(1987)
    x=nr.uniform(-34.,159.,N)
    a=nr.uniform(-pi,pi,N)
    z,r,h=interp(x).T
    roots=np.column_stack((x,r*np.cos(a)*(1+.027*np.cos(4*a+.53*x/26)),z+h*np.sin(a)))*.001
    lengths=nr.uniform(.0033,.0087,N)*np.clip(1.1-(x-87)*.011,.197,1.)
    tufts=nr.normal(size=(N,3))
    normal=np.column_stack((-.6*np.exp(-((x+36.)/13.)**2),np.cos(a),np.sin(a)))
    vec=(normal*.52+np.array([-.884,0,-.159])+tufts*.133)*lengths[:,None]
    across=np.cross(vec,normal);across/=np.maximum(1.e-6,np.linalg.norm(across,axis=1))[:,None]
    across*=nr.uniform(.000063,.000243,N)[:,None]
    for j in range(N):
        if abs(x[j]-127)<6.66 and abs(sin(a[j])-.37)<.35:continue
        k=len(m.v);at=roots[j];ax=across[j]
        p=at-.00059*normal[j]
        q=at+vec[j]*.574+.00035*normal[j]
        m.v.extend([p-ax,p+ax,q+ax*.631,q-ax*.631,at+vec[j]])
        mat=rng.choices([0,5,7],[.853,.064,.083])[0]
        m.face((k,k+1,k+2,k+3),mat)
        m.face((k+3,k+2,k+4),mat)
    for s in [-1,1]:
        eyeball=V((.126,.0174*s,.059))
        m.bulb(eyeball,(.00561,.00497,.00553),2,28,21)
        m.tube([eyeball+V((.00599*cos(a),s*(.00021-.00312*cos(a)),.00531*sin(a))) for a in np.linspace(0,2*pi,37)],.00088,3,7)
        # Cupped, nearly hairless concha with a folded rim.
        rows=[]
        for u in np.linspace(.008,1.,11):
            ring=[]
            for ang in np.arange(30)*2*pi/30:
                z=u*math.sin(ang)
                x=u*math.cos(ang)
                ring.append(V((.108+.0099*x+.0047*u*u-.0048*z,s*(.018-.0066*x+.0022*z+.0039*u*u),.072+.0141*z)))
            rows.append(ring)
        m.patch(rows,6,True,False,flip=s==1)
        m.tube(rows[-1]+[rows[-1][0]],.00158,0,8)
        m.tube([(.117,s*.016,.061),(.111,s*.025,.071),(.108,s*.023,.076),(.101,s*.023,.078)],[.0024,.0016,.00092,.0001],1,9)
        for i in range(19):
            p=V((.149+rng.uniform(-.005,.005),s*.0112,.044+rng.uniform(-.004,.004)))
            vec=V((rng.uniform(-.019,.032),s*rng.uniform(.023,.054),rng.uniform(-.019,.015)))
            m.tube([p+vec*t+Z*(.0031*sin(pi*t)) for t in [0,.31,.61,.82,1]],[.000121,.000116,.000079,.000051,.000017],4 if i%3 else 7,4)
        m.bulb((.1645,.00191*s,.0458),(.00131,.00137,.00091),2,12,7)
        m.tube([(.159,s*.0033,.04),(.153,s*.008,.0387),(.14,s*.01,.0382)],[.00043,.00053,.000024],3,6)
    m.bulb((.162,0,.045),(.0041,.0056,.0036),3,23,14)
    m.tube([(-.019,0,.035),(-.046,.007,.021),(-.074,.006,.009),(-.112,-.011,.008),(-.139,-.024,.006),(-.159,-.043,.005)],[.0094,.0065,.00452,.0036,.0022,.00046],0,15)
    o=m.build('Nutmeg • fur, pinnae and muzzle',mats,col)
    o.parent=root
    v=np.array(m.v)
    o.shape_key_add(name='Rest')
    x,y,z=v.T
    w=np.clip((x-.059)/.051,0,1)
    w=w*w*(3-2*w)
    T=[]
    for j,(name,rot) in enumerate([('Lift',Euler((0,-.273,0))),('Listen',Euler((0,0,-.49))),('Sniff',Euler((.031,-.062,0)))]):
        k=o.shape_key_add(name=name)
        pivot=np.array([.073,0,.045])
        delta=(v-pivot)@(np.array(rot.to_matrix())-np.eye(3)).T*w[:,None]
        k.data.foreach_set('co',(v+delta).astype('f').ravel())
        T.append(k)
    legs=[]
    for s in [-1,1]:
        for j in range(2):
            x=.073 if j else -.002
            a=V((x,s*(.018 if j else .023),.041))
            knee=a+V((-.012 if j else .017,s*.007,-.014))
            foot=V((x+.012,s*.023,.0045))
            limb=Mesh()
            from scipy.interpolate import CubicSpline
            upper=.0111 if j else .0163
            lower=.0086 if j else .0131
            spline=CubicSpline([0,.386,.687,.894,1],np.array([a,knee,knee.lerp(foot,.53),foot,foot+X*.011]))
            curve=PchipInterpolator([0,.171,.386,.695,.832,.934,1],[upper*.96,upper,lower,.0063,.0044,.0031,.00153])
            ts=np.linspace(0,1,21)
            limb.tube(spline(ts),curve(ts),0,24)
            for i in range(1383):
                k=rng.randint(0,15)*24+rng.randrange(24)
                t=(k//24)*.05
                p=V(limb.v[k]).lerp(V(limb.v[k+24]),rng.random())
                n=(p-V(spline(t+.025))).normalized()
                u=(V(limb.v[k+24])-V(limb.v[k])).normalized()
                d=u.cross(n)*rng.uniform(.00011,.00028)
                q=p+u*rng.uniform(.00138,.00436)+n*rng.uniform(.00054,.0019)
                p-=n*.00035
                l=len(limb.v)
                limb.v.extend([p-d,p+d,q]);limb.face((l,l+1,l+2),rng.choice([0,0,0,7]))
            for k in range(5):
                start=foot+V((.006,.00172*(k-2),0))
                bend=start+V((.0053,.00113*(k-2),.00023))
                end=bend+V((.0071-.00137*abs(k-2),.00052*(k-2),-.0012))
                limb.tube([start,bend,end,end+V((.00186,0,-.001))],[.00121,.00142,.00082,.00029],1,6)
            ob=limb.build('Nutmeg • forepaw' if j else 'Nutmeg • hindpaw',mats,col);ob.parent=root
            v1=np.array(limb.v)
            ob.shape_key_add(name='Rest')
            b=ob.shape_key_add(name='Step');b.slider_min=-1
            h=ob.shape_key_add(name='Lift')
            weight=np.clip(1-v1[:,2]/.04,0,1)**.74
            for keyblock,delta in [(b,[.022,0,0]),(h,[0,0,.012])]:
                keyblock.data.foreach_set('co',(v1+weight[:,None]*np.array(delta)).astype('f').ravel())
            legs.append((b,h,s,j))
    direction=-.78
    for f in range(60*24,68*24):
        t=f/24
        peek=ramp(61.13,62.52,t)
        pause=ramp(62.74,63.681,t)
        surprise=ramp(65.43,65.63,t)
        bolt=ramp(65.86,66.38,t)
        distance=-.404+.316*peek+.068*pause-.451*bolt
        head=V((cos(direction),sin(direction),0))
        at=C+V((-.045,.012,0))+distance*head
        tension=(.38+.52*sin(t*3.7))*pause
        step=distance*2*pi/.089
        intensity=ramp(61.02,61.34,t)*ramp(63.71,63.32,t)+ramp(65.8,66.02,t)*ramp(66.45,66.23,t)
        key(root,'location',at+Z*(.00081*sin(t*5)+.0023*intensity*sin(step*2)),t)
        key(root,'rotation_euler',(.027*sin(t*5),.018*sin(t*7),direction+.024*sin(t*2.31)),t)
        lift=(.147*peek+.41*pause+.35*surprise+.047*sin(t*6))*(1-ramp(65.77,65.998,t))
        key(T[0],'value',clamp(lift),t)
        key(T[1],'value',clamp(.386*peek+.29*ramp(63.03,63.26,t)+.16*sin(t*4.4)+.26*surprise),t)
        key(T[2],'value',clamp(.45+.39*sin(t*22.43)+.146*sin(t*13.8)),t)
        for b,h,s,j in legs:
            phase=step+(pi if s>0 else 0)+(pi*.816 if j else 0)
            key(b,'value',cos(phase)*intensity,t);key(h,'value',max(0,-sin(phase))*intensity,t)
    return root
def shelter():
    rng=Random(11126)
    col=group('Fallen conifer',group('Biosphere'))
    m=Mesh();start=len(m.v)
    # A hollow, broken trunk. Bark strips peel from the shelter edge.
    def shell(t,a,r=1.):
        radius=(.262-.051*t+.029*sin(17*a+1.1*t)**6+.012*sin(42*a+3*t)+.008*sin(t*37+3*a))*r
        return V((t*4.36-1.6,.315+radius*cos(a)+.051*sin(t*7),.267+radius*sin(a)+.134*exp(-((t-.395)*14)**2)))
    for k in [1.,.783]:
        m.patch([[shell(t,a,k) for a in np.arange(106)*2*pi/106] for t in np.linspace(0,1,106)],0,True,False,k<1.)
    for j in range(420):
        t=rng.uniform(.201,.613);a=rng.uniform(2.13,4.83)
        pos=shell(t,a)
        length=rng.uniform(.041,.316)
        q=pos+V((length,rng.uniform(-.054,.04),rng.uniform(-.047,.037)))
        middle=pos.lerp(q,.46)-Y*rng.uniform(.004,.026)
        vec=(Z*cos(a)-Y*sin(a)).normalized()
        w=rng.uniform(.007,.024)
        m.patch([[pos-vec*w,pos+vec*w],[middle-vec*w,middle+vec*w],[q,q+vec*w*.59]],0 if j%8 else 3)
    # A fork and dark chamfer of the opening.
    m.tube([(.441,.311,.256),(.547,.176,.316),(.715,-.026,.238),(.833,-.113,.305)],[.067,.063,.036,.018],0,12)
    m.build('Fallen bole • exposed heartwood',foliage(),col,at=C)
    # Springy mound of compost closes gaps between the path and the trunk.
    m=Mesh();row=[]
    for x in np.linspace(-.863,.84,139):
        line=[]
        for y in np.linspace(-.854,.84,157):
            r=math.hypot(x,y)
            z=.0007*sin(x*266+y*109)+.00141*cos(125*x-93*y)-.176*ramp(.39,.798,r)
            line.append((x,y,z))
        row.append(line)
    m.patch(row,0,flip=True)
    loam=grain('Forest floor • humus',['170e0b','342213','604628','93704a'],7,.7,27,.007)
    m.build('Burrow • run',[loam],col,at=C)
    m=Mesh()
    for i in range(3620):
        x=rng.uniform(-.52,.51);y=rng.uniform(-.48,.42)
        if math.hypot(x,y)>.427:continue
        openway=abs(x+y*.846)<.114 and y>-.142
        p=V((x,y,rng.uniform(-.001,.0012)))
        vec=V((cos(i*2.4),sin(i*2.4),.096))
        r=rng.uniform(.0011,.011)*(.31 if openway else 1)
        if i%4:
            blade(m,p,vec*r*5,Z.cross(vec),r*.51,3,3,r*.51,.354)
        else:m.bulb(p,(r,r*.671,r*.49),0,7,4,e=.79)
        if i%4==3 and not openway:
            h=rng.uniform(.004,.023)
            for j in range(5):
                vec=V((rng.uniform(-.68,.68),rng.uniform(-.58,.58),rng.uniform(.4,1.22)))
                blade(m,p,vec*h,vec.cross(Y).normalized(),rng.uniform(.00058,.00122),5 if i%7 else 4,6,.0034,.44)
    m.build('Burrow • litter and moss',foliage(),col,at=C)
    # A screen of roots hangs in shadow behind the run.
    m=Mesh()
    for j in range(29):
        start=V((.139+j*.019,.412+rng.uniform(-.06,.051),.281))
        branch=start+V((rng.uniform(-.188,.084),-.061,-.215))
        delta=V((rng.uniform(-.094,.079),-.121,-.109))
        m.tube([start,start.lerp(branch,.65)+X*.048,branch,branch+delta*.54,branch+delta],[.012,.009,.007,.003,.00047],0,8)
    m.build('Refuge • root screen',[bark()],col,at=C)
    for p,energy,col,size in [((.282,-.426,.51),3.4,(.907,.95,1.),.57),((-.537,.014,.45),7.4,(1.,.693,.391),.264)]:
        ob=lamp('Refuge • canopy gap',C+V(p),C,0,col,size)
        for t,k in [(0,0),(60,0),(61,1),(65.45,1),(65.691,.41),(66.63,.746),(67,1),(68,0)]:key(ob.data,'energy',k*energy,t)
def build():
    shelter()
    animal()
    return {61:camera}
