"""A pterodactyloid analogue with paired skin sails and a digit-supported leading edge.
The metacarpus, forearm, humerus and wing finger are bent at separate stations.
"""
from geometry import *
from project import *
from shading import *
from cinematography.lenses import lamp
from world.hydrology import center
from math import sin,cos,pi,atan,atan2
from scipy.interpolate import PchipInterpolator
from random import Random
def membranes():
    g=Graph('Wing • actinofibrils','9c6643',.618)
    pos=g.coord('Generated')
    x,y,z=g.split(pos)
    # Both markings and sub-millimetre fibres sit in undeformed material space.
    # The pigmentation is an artistic choice. The band widths are not periodic.
    r=g.mul(2,g.op('ABSOLUTE',g.sub(y,.5)))
    chord=g.attr('Trailing margin')
    f=g.noise(g.vm('MULTIPLY',pos,(1.61,2.73,.52)),3.14,5,.661,.21)
    vein=g.noise(g.vec(g.add(x,g.mul(r,.19)),g.add(g.mul(r,3.79),g.mul(x,.368)),g.mul(z,.14)),33.3,3,.6,.2)
    fine=g.noise(g.vm('MULTIPLY',pos,(1.,2.5,.33)),210,2,.47)
    mottling=g.mad(f,.836,g.mul(vein,.164))
    c=g.ramp(mottling,[(.18,'341e1c'),(.33,'563025'),(.476,'935431'),(.602,'bf8354'),(.78,'dcae7f')])
    edge=g.map(g.mad(f,.187,g.add(chord,g.mul(vein,.119))),.943,1.065)
    rim=g.map(g.mad(mottling,.105,g.mad(chord,.079,r)),.837,.987)
    band=g.op('ABSOLUTE',g.mad(mottling,.18,g.mad(chord,.096,g.sub(r,.698))))
    band=g.mul(g.map(band,.088,.039),.61)
    pigment=g.op('MAXIMUM',rim,g.op('MAXIMUM',g.mul(edge,.872),band))
    c=g.mix(pigment,c,(.093,.131,.176),'MULTIPLY')
    fleck=g.cells(g.vec(x,g.mul(r,1.617),g.mul(f,.052)),19.,False)
    dotted=g.mul(g.map(fleck,.269,.063),g.mul(rim,g.map(mottling,.464,.592)))
    c=g.mix(dotted,c,'bfa577')
    c=g.mix(g.map(chord,.164,.023),c,.549,'MULTIPLY')
    g.bs(Base_Color=c,Normal=g.bump(fine,.42,.00038,g.bump(vein,.42,.00083)),Sheen_Weight=.163)
    trans=g.node('BsdfTranslucent',{'Color':g.mix(.621,c,(1.65,1.23,1.046),'MULTIPLY')})
    g.set(g.out,0,g.node('MixShader',{0:g.mad(chord,.24,.273),1:g.b.outputs[0],2:trans.outputs[0]}).outputs[0])
    return [g.done(),grain('Pycnofibres',['160f0c','372821','714928','836142'],12.4,.681,29,.0009),
        grain('Rostrum • russet',['31180c','814326','ba7846'],11,.39,9,.00045),plain('Flight • claws','26180f',.361),
        plain('Pterosaur • eye','0f0906',.091,Coat_Weight=.83),
        plain('Fine hairs • bronze','9e6237',.61),plain('Pterosaur • orbital ring','cba068',.39),
        plain('Facial mask • umber','241914',.577),plain('Neck • straw','bb925d',.694),
        plain('Capillaries • lower wing','6c4032',.57)]
def margin(o):
    # Distance along the chord in each station, held fixed through the wingbeat.
    v=np.empty(len(o.data.vertices)*3,dtype='f')
    o.data.vertices.foreach_get('co',v)
    v=v.reshape(-1,3)
    L=np.abs(v[:,1])
    near=np.interp(L,[.041,.217,.404,.566,.771,.97,1.143,1.247],[.066,.008,.146,.19,.178,.12,.021,-.056])
    far=np.interp(L,[.041,.127,.18,.31,.556,.8,1.,1.154,1.247],[-.277,-.369,-.291,-.21,-.137,-.111,-.099,-.082,-.056])
    attrib(o.data,'Trailing margin',np.clip((near-v[:,0])/np.maximum(.0002,near-far),0,1))
def animal(fine=True,seed=9012):
    rng=Random(seed)
    m=Mesh()
    # Vertebral line, neck, cheek and the ramus. The airflow axis is +X.
    m.tube([(-.248,0,.016),(-.217,0,.023),(-.134,0,.019),(-.021,0,.02),(.045,0,.03),(.119,0,.047),(.153,0,.071),(.192,0,.098),(.25,0,.134),(.287,0,.136),(.339,0,.131),(.374,0,.115),(.413,0,.103),(.511,0,.077),(.562,0,.066)],
     [(.011,.01),(.038,.034),(.051,.052),(.068,.069),(.072,.081),(.055,.064),(.037,.04),(.027,.032),(.031,.043),(.038,.051),(.042,.049),(.033,.032),(.021,.026),(.01,.014),(.002,.003)],1,32 if fine else 12,up=Y)
    m.tube([(.277,0,.101),(.336,0,.079),(.435,0,.067),(.512,0,.058),(.571,0,.062)],
        [(.021,.012),(.022,.013),(.018,.009),(.008,.006),(.001,.00076)],2,18,up=Y)
    m.tube([(.29,0,.149),(.355,0,.134),(.42,0,.11),(.51,0,.084),(.575,0,.066)],
        [(.026,.028),(.037,.033),(.022,.024),(.0099,.016),(.001,.00071)],2,24,up=Y)
    if fine:
        # A swept mantle from pelvis to nape with a darker, short central stripe.
        axis=PchipInterpolator([-.224,-.134,-.021,.045,.119,.153,.192,.25,.287,.339,.367],
                [[.021,.031,.028],[.019,.051,.052],[.02,.068,.069],[.03,.072,.081],
                [.047,.055,.064],[.071,.037,.04],[.098,.027,.032],[.134,.031,.043],
                [.136,.038,.051],[.131,.042,.049],[.115,.033,.032]])
        xx=np.array([rng.uniform(-.222,.341) for j in range(15376)])
        for x,(z,w,h) in zip(xx,axis(xx)):
            a=rng.uniform(-.57,3.76)
            n=V((0,cos(a),sin(a)))
            p=V((x,n.y*w*.976,z+n.z*h*.967))
            length=rng.uniform(.008,.021)*(.917+.43*ramp(.117,.22,x))
            v=V((-length,0,0))+n*rng.uniform(.005,.012)
            d=n.cross(X)*rng.uniform(.00035,.00113)
            at=len(m.v);m.v.extend([p-d,p+d,p+v+Y*(.0018*sin(91*x+a*4))])
            flax=(x>.125 and (a<1.35 or a>1.86 or x>.22)) or (x>.017 and abs(n.y)>.58)
            mat=rng.choice([8,8,5,8,1] if flax else [1,5,1,1,7] if abs(n.y)>.29 else [1,7,7,1])
            m.face((at,at+1,at+2),mat)
        # Pair of short shoulder fans, continuous with the root of the spar.
        for s in [-1,1]:
            core=[(.123,.017*s,.053),(.086,.047*s,.058),(.054,.087*s,.056),(.017,.146*s,.061),(.007,.221*s,.062)]
            m.tube(core,[(.035,.035),(.058,.047),(.061,.03),(.037,.026),(.019,.018)],1,21,up=X)
            for j in range(1869):
                t=rng.uniform(0.,3.96)
                u=int(t)
                p=V(core[u]).lerp(V(core[u+1]),t-u)
                a=rng.uniform(-.22,3.45)
                z=float(np.interp(t,[0,1,2,3,4],[.035,.047,.03,.026,.018]))
                width=float(np.interp(t,[0,1,2,3,4],[.035,.058,.061,.037,.019]))
                p+=V((cos(a)*width,0,z*sin(a)))
                d=V((0,.0013*s,0))
                at=len(m.v)
                m.v.extend([p-d,p+d,p+V((-.016,s*.002,.006))])
                m.face((at,at+1,at+2),rng.choice([1,1,1,5,8]))
    for s in [-1,1]:
        # Pycnofibre-covered cheek, eye, nostril and mouth.
        m.bulb((.317,s*.0366,.14),(.037,.0069,.0184),7,21,11)
        m.bulb((.325,.041*s,.14),(.013,.0053,.013),6,16,11)
        m.bulb((.325,.044*s,.14),(.0103,.0046,.0103),4,19,13)
        m.bulb((.429,.0199*s,.115),(.011,.0024,.005),3,11,6)
        m.tube([(.36,.031*s,.084),(.492,.013*s,.069),(.571,.002*s,.064)],[.001,.0013,.00035],3,6)
        # The arm skeleton along the spar, ending in the elongated fourth finger.
        bones=[(.066,.041,.047),(.008,.217,.064),(.146,.404,.045),(.19,.566,.048),(.178,.771,.049),(.12,.97,.026),(.021,1.143,-.009),(-.056,1.247,-.046)]
        m.tube([(x,s*y,z) for x,y,z in bones],[.038,.026,.019,.016,.011,.0086,.0053,.0015],1,13 if fine else 7)
        a=np.array(bones)
        lead=PchipInterpolator(a[:,1],a[:,[0,2]])
        trailing=PchipInterpolator([.041,.127,.18,.31,.556,.8,1.,1.154,1.247],[-.277,-.369,-.291,-.21,-.137,-.111,-.099,-.082,-.056])
        ptero=PchipInterpolator([.041,.127,.217,.404,.566,.771,.97,1.143,1.247],[.119,.153,.16,.147,.19,.178,.12,.021,-.056])
        def pt(y,t):
            x,z=lead(y)
            rear=trailing(y)
            f=(y-.041)/1.206
            billow=.087*sin(pi*t)**.782-.091*t*t
            chord=x-rear
            return V((x*(1-t)+rear*t,s*y,z+billow*(.91-.48*f)*chord-.062*t*(1-f)**2+.00151*sin(137*y+2.3*t+5.1*cos(y*19.6))*t*(1.-f)))
        rows=[];pro=[]
        for y in np.linspace(.041,1.247,127 if fine else 34):
            rows.append([pt(y,t) for t in np.linspace(0,1,24 if fine else 7)])
            if y<=.405:
                p=pt(y,0);pro.append([p,p+X*(ptero(y)-p.x)*.52+Z*.011,p+X*(ptero(y)-p.x)])
        m.patch(rows,0,flip=s>0)
        m.patch(pro,0,flip=s<0)
        if fine:
            # Small curved branching traces follow the flexing, not the wing's
            # projected image. No uniform spokes across the membrane.
            for j in range(53):
                y=rng.uniform(.178,1.088)
                slope=rng.uniform(.047,.152)
                stop=rng.uniform(.33,.943)
                def capillary(t):
                    return pt(y+slope*t**1.25+.0018*sin(t*27+j),t)+Z*.000073
                m.tube([capillary(t) for t in np.linspace(.014,stop,19)],np.linspace(.00063,.00021,19).tolist(),9,4)
        # Three free digits at the end of the metacarpus.
        for j in range(3):
            p=V((.194,s*(.544-.021*j),.047))
            m.tube([p,p+V((.0285,.012*s,-.009)),p+V((.039,s*.021,-.019)),p+V((.036,.016*s,-.027))],[.0047,.003,.002,.00041],3,7)
        # Hind legs and narrow uropatagium, the tail short.
        m.tube([(-.137,0,.009),(-.227,s*.091,-.004),(-.362,s*.126,-.032),(-.411,s*.113,-.034)],[.027,.018,.011,.006],1,11)
        for j in range(4):
            p=V((-.397,s*(.121-.004*j),-.033))
            m.tube([p,p+V((-.041,s*(j-1.5)*.012,-.003))],[.0037,.00057],3,6)
        rows=[]
        for i in range(22):
            f=i/21.
            far=V((-.272-.102*f**1.79,s*f*.124,-.025-.021*f))
            start=V((-.152-.139*f,s*f*.093,.007-.031*f))
            rows.append([start.lerp(far,t)+Z*(.022*sin(pi*t)*(1.-f)) for t in np.linspace(0,1,15)])
        m.patch(rows,0,flip=s>0)
    return m
def scan(o,mesh):
    # Notice the herd below during the glide. Head turn distributed along the neck.
    o.shape_key_add(name='Soar')
    v=np.array(mesh.v)
    g=o.shape_key_add(name='Watch the far bank')
    w=np.clip((v[:,0]-.123)/.166,0,1)
    w*=w*(3-2*w)*(1.-np.clip((np.abs(v[:,1])-.063)/.043,0,1))
    x,y,z=(v-np.array([.168,0,.081])).T
    a=.593*w;b=.252*w
    p=x*np.cos(b)+z*np.sin(b)
    q=z*np.cos(b)-x*np.sin(b)
    pose=np.column_stack((p*np.cos(a)-y*np.sin(a),y*np.cos(a)+p*np.sin(a),q))+np.array([.168,0,.081])
    g.data.foreach_set('co',pose.astype('f').ravel())
    for t,a in [(87,.17),(88.31,.073),(89.61,.388),(90.89,.057),(91.63,.86),(92.196,.98),(93.41,.247),(94.41,.236),(95.13,.107)]:
        key(g,'value',a,t)
def animate(o,mesh,a,b,idx=0):
    # Solve the span from local joint rotations on either side. Preserve length by
    # integrating cos/sin of the deflection along the entire flexible finger.
    v=np.array(mesh.v)
    if not o.data.shape_keys:o.shape_key_add(name='Soar')
    q=np.abs(v[:,1])
    x=v[:,0];z=v[:,2]
    keys=[]
    for phase in np.arange(10)*2*pi/10:
        s=np.linspace(0,1.251,512)
        r=np.maximum(0.,(s-.066)/1.184)
        attack=np.sin(phase-.914*r)*(.385+.213*np.minimum(r*3,1))
        fold=np.clip(-np.cos(phase-.37),0,1)
        angle=(attack-.364*fold*np.clip((s-.41)/.29,0,1))*np.clip((s-.075)*12,0,1)
        sy=np.cumsum(np.cos(angle)-1)*(s[1]-s[0])
        sz=np.cumsum(np.sin(angle))*(s[1]-s[0])
        w=v.copy()
        w[:,1]+=np.interp(q,s,sy)*np.sign(v[:,1])
        w[:,2]+=np.interp(q,s,sz)+(.055-x)*math.cos(phase)*.224*np.clip((q-.056)/.31,0,1)
        w[:,0]+=.041*np.clip((q-.22)/.941,0,1)**1.2*fold
        k=o.shape_key_add(name='Wing stroke %03d'%round(math.degrees(phase)))
        k.data.foreach_set('co',w.astype('f').ravel());keys.append(k)
    for f in range(frame(a),frame(b)+1):
        t=seconds(f)
        cyc=(.17+idx*.19271+(t-a)*(1.394+idx*.054))%1.
        flap=.0
        if idx==0:flap=max(.096,ramp(88.47,88.86,t)*ramp(90.87,90.45,t),.43*ramp(93.67,94.06,t)*ramp(94.95,94.51,t))
        else:flap=.176+.61*ramp(-.24,.84,cos(t*.99+idx))
        for j,k in enumerate(keys):
            delta=abs(cyc*10-j)
            d=min(delta,10-delta)
            key(k,'value',flap*max(0.,1-d),t)
    return o
def flight(t):
    u=t-88.
    y=112.-u*11.75
    x=center(y)+28.71-4.78*u+1.89*sin(u*.96)
    z=39.82-1.711*u+3.51*ramp(90.2,94.,t)+.124*sin(8.71*u)*ramp(88.3,88.78,t)*ramp(91.,90.27,t)
    dx=(center(y-.059)-center(y+.059))*100.-4.78+1.81*cos(.96*u)
    yaw=atan2(-11.75,dx)
    roll=.113-.369*ramp(88.,90.51,t)+.544*ramp(90.23,92.77,t)-.232*ramp(93.06,95.,t)
    return V((x,y,z)),Euler((roll,.063+.026*sin(3.1*u),yaw))
def follow(t):
    pt,angles=flight(t);u=(t-88)/7.
    forward=V((cos(angles.z),sin(angles.z),0))
    lateral=Z.cross(forward)
    gap=2.273+.24*u+2.35*u**3.5+.216*ramp(88.12,88.9,t)*ramp(91.4,90.4,t)
    pos=pt-gap*forward+lateral*(1.89-2.49*ramp(88.13,93.23,t))+Z*(1.08+.515*u+.43*u**3)
    pos.z-=.095*sin(8.71*(t-88))*ramp(88.3,88.78,t)*ramp(91.,90.27,t)
    target=pt+forward*(.119+.83*u*u)-lateral*.132+Z*(.054-.395*sin(pi*u)+.351*u**3)
    return pos,target,34.-14.*u,7.1,angles.x*.436+.035*sin(4.*u)
def build():
    col=group('Gliders',group('Animals'))
    materials=membranes()
    m=animal()
    o=m.build('Kite • pterodactyloid',materials,col)
    o['Animal']='Pterodactyloid analogue'
    margin(o)
    scan(o,m)
    animate(o,m,87.81,95.19)
    for f in range(frame(87.6),frame(95.36)):
        t=seconds(f)
        pt,rot=flight(t)
        key(o,'location',pt,t);key(o,'rotation_euler',rot,t)
    animate_hide(o,87.5,95.25)
    rng=Random(605)
    low=animal(False)
    for idx in range(6):
        h=low.build('Overflight • '+str(idx+1),materials,col)
        h['Animal']='Pterodactyloid analogue'
        margin(h)
        animate(h,low,11.21,18.67,idx+1)
        size=rng.uniform(.71,1.16);h.scale=(size,)*3
        x=-88+idx*10.8;y=-46.41+idx*6.3
        z=63.4+rng.uniform(-4,6)
        for i in range(40):
            t=11.08+.197*i
            u=t-12.
            key(h,'location',(x+11.4*u,y-2.*u+2.1*sin(t*.67+idx),z+.68*u+.53*sin(t+idx)),t)
            key(h,'rotation_euler',(.21*sin(t*1.09+idx),.083*cos(t*1.7),-.21+.12*cos(t*.28+idx)),t)
        animate_hide(h,11.52,18.72)
    return {88:follow}
