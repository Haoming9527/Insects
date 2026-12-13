"""Ray-finned freshwater fish. Articulation is a travelling transverse body wave."""
from project import *
from geometry import *
from shading import *
from random import Random
from scipy.interpolate import PchipInterpolator
from math import exp
def material():
    g=Graph('Shoal • guanine and pigment','485b47',.237)
    pos=g.coord('Generated');x,y,z=g.split(pos)
    m=g.noise(pos,7.,4,.576)
    ripple=g.cells(g.vm('MULTIPLY',pos,(3.78,1.,1.41)),11.75)
    wt=g.mad(z,.864,g.mad(m,.51,-.21))
    tone=g.ramp(wt,[(.12,'f6d691'),(.32,'d2c98a'),(.48,'84814f'),(.523,'293326'),(.62,'567064'),(.82,'253732'),(.94,'131b15')])
    a=g.op('SINE',g.mad(x,69,g.mad(m,4,g.mul(z,1.92))))
    ink=g.mul(g.map(a,.12,.88),g.map(z,.492,.82))
    color=g.mix(ink,tone,.317,'MULTIPLY')
    g.bs(Base_Color=g.mix(.31,color,g.map(ripple,.01,.21,.34,1.),'MULTIPLY'),Metallic=.27,Coat_Weight=.59,
         Coat_Roughness=.145,Normal=g.bump(g.map(ripple,.0,.164),.66,.00062))
    return [g.done(),plain('Ganoid fin','745733',.38,Transmission_Weight=.27),
            plain('Fin rays','aaa882',.46),plain('Ocular ring','c5a961',.236,Metallic=.413),
            plain('Pupil • fish','090a07',.091,Coat_Weight=.856),plain('Gill flap','778159',.281,Metallic=.37),
            plain('Lateral line','172119',.371)]
def fishmesh():
    m=Mesh()
    A=np.array([[-.104,.002,.004,.004],[-.083,.0046,.0091,.002],[-.067,.0077,.0146,.0005],[-.033,.013,.0246,.0018],[.014,.0174,.0286,.001],[.041,.0159,.024,.0],[.06,.0132,.0176,-.002],[.077,.0079,.0083,-.005],[.083,.0016,.0014,-.007]])
    body=PchipInterpolator(A[:,0],A[:,1:])
    rows=[]
    for x in np.linspace(A[0,0],A[-1,0],58):
        w,h,cz=body(x)
        rows.append([V((x,w*cos(a),cz+h*sin(a))) for a in np.arange(32)*2*pi/32])
    m.patch(rows,0,True,True)
    def fin(start,end,curve,N):
        rows=[]
        for j in range(N+1):
            u=j/N
            p=V(start).lerp(V(end),u);q=V(curve(u))
            mid=p.lerp(q,.43)+Y*(.002*sin(pi*u))
            m.tube([p,mid,q],[.00051,.00026,.000056],2,4)
            rows.append([p,mid,q])
        m.patch(rows,1)
    fin((-.082,0,-.007),(-.081,0,.012),lambda t:(-.109-.023*abs(2*t-1)**1.39-.007*t,0,-.025+.061*t),31)
    fin((-.057,0,.014),(.012,0,.024),lambda u:(-.072+.05*u,0,.022+.031*u**.78),20)
    fin((-.068,0,-.01),(-.042,0,-.014),lambda u:(-.08+.015*u,0,-.024-.008*u),10)
    for s in [-1,1]:
        k=V((.057,s*.0131,.0042))
        m.bulb(k,(.0063,.0031,.0063),3,19,12)
        m.bulb(k+V((.00073,s*.00242,0)),(.00386,.00182,.0039),4,19,11)
        fin((.025,s*.015,-.006),(.031,s*.015,.001),lambda u:(-.01+.008*u,s*(.026+.013*u),-.025+.011*u),9)
        fin((-.021,s*.007,-.017),(-.013,s*.008,-.019),lambda u:(-.044+.008*u,s*(.014+.006*u),-.03-.002*u),7)
        m.tube([(.081,s*.0031,-.007),(.074,s*.01,-.009),(.061,s*.0125,-.007)],[.00059,.00053,.0001],6,5)
        for f in [0,1]:
            arc=[(.041-.011*sin(pi*u)+.002*f,s*(.013+.0035*sin(pi*u)),.013-u*.026) for u in np.arange(12)/11]
            m.tube(arc,.00064,5 if f else 6,6)
    return m
def build():
    col=group('School • disturbance',group('Animals'))
    rng=Random(7272)
    mats=material()
    mesh=fishmesh()
    # At 50.4 s the school passes between the camera and the shore.
    configs=[(4.366,8.988,-.345,1.31),(4.67,9.29,-.228,.937),(4.13,9.266,-.341,1.18),(4.81,9.52,-.39,1.08),(3.976,8.922,-.187,.893),(4.187,9.778,-.475,1.09),(4.72,9.889,-.506,.89),(4.34,9.975,-.239,.75),(4.011,9.803,-.29,.86),(5.21,9.785,-.27,1.022),(3.69,9.799,-.379,.73),(4.008,10.121,-.182,.855)]
    for i,(x,y,z,size) in enumerate(configs):
        ob=mesh.build('Shoal • %02d'%(i+1),mats,col)
        ob.scale=(size,)*3
        ob['Animal']='Ray-finned fish'
        ob.shape_key_add(name='Rest')
        v=np.array(mesh.v)
        u=np.clip((.038-v[:,0])/.179,.0,1.)
        phase=rng.random()*6
        keys=[]
        for j in range(2):
            q=ob.shape_key_add(name=['Tail • transverse','Tail • delayed'][j]);q.slider_min=-1.
            w=v.copy()
            w[:,1]+=u**1.56*.033*np.cos(u*4.16+j*pi*.5)
            w[:,0]+=.0054*u*u*np.cos(u*4.16+j*pi*.5)
            q.data.foreach_set('co',w.astype('f').ravel())
            keys.append(q)
        delay=51.241+rng.uniform(-.17,.29)
        prev=V((x,y,z));theta=-2.681+rng.uniform(-.273,.24)
        cruise=rng.uniform(.166,.298)
        lift=rng.uniform(-.23,.031)
        turn=rng.uniform(1.3,2.47)
        if i%4==1:turn*=-1.11
        prev+=V((cos(theta),sin(theta),0))*(cruise*(-2.4))
        for f in range(48*24,56*24):
            t=f/24.;u=t-delay
            burst=ramp(0,.16,u)*ramp(1.626,.378,u)
            ang=theta+turn*ramp(0,.424,u)+.163*sin(t*1.7+phase)+.09*sin(phase+12.5*t)
            vel=cruise+1.42*burst
            dz=.022*sin(1.86*t+phase)+lift*burst
            prev+=V((cos(ang)*vel,sin(ang)*vel,dz))/24.
            from world.hydrology import ground
            prev.z=min(-.082,max(ground(prev.x,prev.y)+.081,prev.z))
            phase+=(12.29+cruise*18+23.81*burst)/24
            key(ob,'location',prev,t)
            key(ob,'rotation_euler',(.147*sin(phase)+.73*burst,-dz/(vel+.06),ang),t)
            for j,k in enumerate(keys):key(k,'value',(.44+.42*burst)*sin(phase+j*pi*.5),t)
        animate_hide(ob,48.12,55.76)
