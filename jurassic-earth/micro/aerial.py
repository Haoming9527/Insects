"""Odonate and kalligrammatid. Local X is the head, local Y is the span."""
from scene import *
def pt(x,y,z):return V((x,y,z))
D=V((-112,154,83))
B=V((102,6,102))
other=V((-212,292,124))
def profile(dragon):
    if dragon:
        keys=[(0,*D),(60.45,*D),(61.3,-97,151,90),(62.6,-29,148,101),(63.8,43,140,94),
          (64.8,102,145,87),(65.9,145,161,65),(67,173,202,43),(68.2,165,271,36),(69.6,114,316,25),
          (70.8,19,337,21),(72,-46,314,21),(73,-90,268,29),(74.5,-143,191,87),(75.4,-149,163,105),
          (76.4,-132,151,89),(77.54,*D),(120,*D)]
    else:
        keys=[(0,*B),(38.6,*B),(39.7,118,8,111),(40.9,163,26,154),(42.4,200,89,197),(44.4,168,182,174),
              (46.2,97,245,142),(47.6,15,260,135),(49.45,-87,263,102),(52,-221,252,158),
              (54,-260,284,166),(55.9,-228,295,130),(57,*other),(89.2,*other),
              (90.4,-199,292,133),(92,-148,287,152),(94,-27,239,173),(95.9,55,173,197),
              (97,117,149,191),(98,164,167,203),(99,174,210,195),(100,150,256,163),(102,74,287,152),
              (105,-167,327,140),(106.2,-237,327,161),(107.4,-259,295,156),(108.4,-249,277,146),(110,*other),(120,*other)]
    arr=np.array(keys)
    return PchipInterpolator(arr[:,0],arr[:,1:])
paths=[profile(i) for i in (False,True)]
def flight(t,dragon):
    if dragon:return ramp(60.43,61.55,t)*ramp(77.52,76.7,t)
    return max(ramp(38.62,39.91,t)*ramp(57,55.55,t),ramp(89.2,90.4,t)*ramp(110,108.5,t))
def pose(t,dragon):
    f=flight(t,dragon)
    curve=paths[int(dragon)]
    p=V(curve(t))
    rest=0 if dragon else (.0 if t<44 else -.03)
    d=V(curve(min(120,t+.24))-curve(max(t-.24,0)))
    heading=atan2(d.y,d.x)
    if not dragon and (47<t<52 or 101<t<107) and heading<0:heading+=2*pi
    phase=2*pi*t*(3.97 if dragon else 1.83)
    p.z+=f*((1.25 if dragon else 3.7)*sin(phase+.2)+1.76*sin(4.33*t))
    bank=f*((.153 if dragon else .22)*sin(2.52*t)+.045*sin(phase))
    pitch=-f*(.18*max(-1,min(1,d.z/9))+.056*sin(phase+1))
    return p,(bank,pitch,rest+math.remainder(heading-rest,2*pi)*f)
def wing(d,w,s,col,root,material):
    m=Mesh();uv=[]
    span=([61,59] if d else [86,74])[w];origin=pt(2.23-5.3*w,s*(3.1 if d else 4.),2.77-.76*w)
    def shape(u,v):
        if d:
            lead=2.5+(.3 if not w else -5.4)*u+2.1*sin(pi*u)-1.04*exp(-((u-.49)/.047)**2)
            width=(11+4.3*w)*(1-.34*u)*(.21+.81*ramp(.0,.164,u))*(1-u**4.5)**.54+.031
            if w:lead-=8.26*sin(pi*u)**.88
            z=.27*sin(7*pi*v+u*3)+1.91*u*(1-u)+.7*u*(.5-v)
        else:
            lead=(8.+14.8*u if not w else 1.-9.2*u)+sin(pi*u)*(10.8 if not w else -7.42)
            width=(49 if not w else 56)*(.065+.959*sin(pi*u**(.88 if w else 1.19))**.571)
            if w:lead-=2.9*sin(pi*u**.6)+.128
            z=1.19*sin(pi*v)+.161*sin(52*pi*v+u*7)+2.58*sin(6.1*u+1.33*v)+2.2*u**2
        width*=.991+.009*cos(122*u+3*w)+.008*sin(u*72+v*5.4)
        x=lead-width*v
        x*=.175+.825*ramp(-.013,.21,u)
        if w and not d:x-=9.3*ramp(0,.33,u)
        return pt(x,s*(u*span+.32*sin(v*pi)*u),z*(.1+.9*u**.5)-w*1.7*u)
    rows=[]
    for u in np.linspace(0,1,89):
        row=[]
        for v in np.linspace(0,1,37):
            row.append(shape(u,v));uv.append((u,v))
        rows.append(row)
    m.patch(rows,0,flip=s==1)
    o=child(m,('Hindwing' if w else 'Forewing')+(' L' if s>0 else ' R'),[material],root,origin,col)
    for name,x in zip(['span','chord'],zip(*uv)):attrib(o.data,name,x)
    lyr=o.data.uv_layers.new(name='Span and chord')
    a=np.empty(len(o.data.loops),'i');o.data.loops.foreach_get('vertex_index',a)
    lyr.data.foreach_set('uv',np.array(uv,'f')[a].ravel())
    ts=T[(60*24 if d else 0):(79*24 if d else len(T))]
    def angles(t):
        fly=flight(t,d);flap=2*pi*t*(3.97 if d else 1.83)+(.84 if d else .31)*w+.17*sin(5.2*t)
        if d:
            flex=.046*sin(2.16*t)+.022*cos(11*t+s)+.103*exp(-((t-58.6)*6)**2)
            x=flex+.064 if not w else flex-.011
        else:
            openup=ramp(28.8,34.2,t)*ramp(38.8,37.1,t)+ramp(87.3,89.25,t)*ramp(91,89.4,t)
            x=.64-.524*openup+.131*sin(t*1.75)+.05*sin(t*4.3+s*.21)-w*.088+.14*ramp(105,112,t)
        x=x*(1-fly)+fly*((.184 if d else .215)+(.564 if d else .935)*sin(flap))
        return (x*s,fly*.26*cos(flap)-.038*w,s*((-.012 if w else -.01)+fly*.136*cos(flap+.35)))
    motion(o,None,[angles(t) for t in T])
def wing_mat(d,w):
    from shading import Graph
    fn='lattice' if d else 'ocellus'+str(w)
    g=Graph('Venation • '+fn,'cfb483',.4)
    tex=g.node('TexImage');tex.image=bpy.data.images.load(str(here/'web/dist/world'/(fn+'.png')),check_existing=True)
    tex.image.alpha_mode='CHANNEL_PACKED';tex.image.pack()
    if d:
        vein=g.split(tex.outputs[0])[0]
        g.bs(Base_Color='5a3520',Metallic=.21,Coat_Weight=.5)
        transparent=g.node('BsdfTransparent')
        g.set(g.out,'Surface',g.node('MixShader',{0:g.mad(vein,.81,.14),1:transparent.outputs[0],2:g.b.outputs[0]}).outputs[0])
    else:g.bs(Base_Color=tex.outputs[0],Sheen_Weight=.45)
    m=g.done();m['film']=7 if d else 5+w
    return m
def build(dragon):
    d=dragon;rng=Random(927+int(d))
    label='Cymatophlebia' if d else 'Kalligramma'
    col=group(label+' • analogue')
    root=new(name=label+' • centre of lift',col=col)
    poses=[pose(t,d) for t in T]
    motion(root,[p for p,q in poses],[q for p,q in poses])
    coat=[mat('Obsidian','291D18',2,.31,.18),mat('Jade bars' if d else 'Honey bars','30ada1' if d else 'd48b31',8 if d else 4,.34,.24),
         mat('Amber ochre','c58d36',4,.38),mat('Haemolymph','74522a',2,.3),mat('Velvet','201814',2,.54),
         mat('Dorsal lenses' if d else 'Amber lenses','234846' if d else '281908',9 if d else 3,.21,Coat_Weight=.58),
         mat('Moustache','e6bc7a',4,.58)]
    m=Mesh()
    m.bulb(pt(0,0,0),pt(8.13,5.37,6.21) if d else pt(8.53,5.32,5.34),0,48,26,e=.842)
    # Swept interlocking plates on the flight muscles.
    for s in (-1,1):
        for j in range(4):
            mid=4.38-3.13*j
            a=Euler((0,-.51,0)).to_matrix()
            m.bulb(pt(mid,s*(4.28-.51*(j==3)),.01),pt(1.79,1.32,4.475),1 if j in (0,2) else 0,24,14,a,.78)
            m.tube([pt(mid+4.4*(u-.5),s*(5.63-.83*(2*u-1)**2),3.-6*u) for u in np.linspace(0,1,11)],.194,2,7)
            m.bulb(pt(mid+1.38,2.33*s,3.851),pt(2.47,2.77,1.46),0 if j%2 else 1,23,12,a)
        for i in range(3):
            # Coxa to trochanter, femur, tibia and flexed tarsus with two hooks.
            h=pt(4.-4.31*i,2.11*s,-3.02)
            k=h+pt(4.3-4.8*i,s*(4.51+i*1.33),-2.53+.77*i)
            g=pt(8.7-8.3*i,s*(3.19+.61*i),-10.15)
            end=pt(10.5-9.8*i,s*(1.58+i*.45),-10.4)
            def seg(p,q,width):
                m.tube([p.lerp(q,v) for v in np.linspace(0,1,7)],np.array([.7,.93,1,.9,.82,.7,.54])*width,0,10)
            seg(h,k,1.02);seg(k,g,.497);seg(g,end,.264)
            m.bulb(k,pt(.619,.632,.602),3,13,7)
            for j in range(8):
                u=(j+.1)/8;a=k.lerp(g,u)
                m.tube([a,a+pt(.5,s*(.74 if j%2 else -.83),-.74)],[.078,.004],0,4)
            for j in [-1,1]:
                m.tube([end,end+pt(.37,.21*j,-.11),end+pt(.12,.19*j,-.58)],[.14,.11,.006],3,6)
    for i in range(1100 if d else 3150):
        t=rng.uniform(0,2*pi);v=rng.uniform(-1,1);a=(1-v*v)**.5
        b=pt(v*8.41,5.5*cos(t)*a,5.45*sin(t)*a)
        vec=b.normalized()*rng.uniform(.83,1.85)-X*rng.random()*.92
        if d:vec*=.83
        m.tube([b,b+vec*.72,b+vec-X*.21],[.031,.018,.004],rng.choice([0,2,3,4,6]),3)
    child(m,'Pterothorax • legs and tarsal hooks',coat,root,col=col)
    tail=new(root,label+' • abdominal pitch',(-6.73,0,.45),col)
    m=Mesh();length=6.95 if d else 3.35
    for j in range(10):
        r=(2.315-.76*sin(j/9*pi)+.82*exp(-((j-.6)/1.33)**2)) if d else (3.731*(1-.92*(j/10)**3))
        x=-j*length
        a=[pt(x-u*length,0,-.14*j) for u in [0,.065,.12,.24,.645,.95,1.061]]
        m.tube(a,np.array([.76,1.01,1.,.967,.86,.78,.71])*r,0,23)
        m.tube([a[1],a[2]],[1.021*r,r*1.023],2 if j<3 or not d else 1,23)
        for s in [-1,1]:
            m.bulb(pt(x-.466*length,s*.693*r,.442*r-.14*j),pt(.343*length,.228*r,.31*r),1 if j not in [2,7] else 2,17,10,e=.762)
        if j==9:
            for s in [-1,1]:m.tube([a[-1],a[-1]+pt(-1.42,s*.85,-.23),a[-1]+pt(-3.04,s*.44,.01)],[.71,.46,.07],0,7)
    child(m,'Ten segments and paired cerci',coat,tail,col=col)
    motion(tail,None,[(.019*sin(3*t),.023*sin(5.2*t)+.14*flight(t,d)+.074,.042*sin(2.4*t)) for t in T[::3]],3)
    head=new(root,label+' • mobile head',(8.77,0,-.47),col)
    m=Mesh();m.bulb(pt(1.43,0,0),pt(3.88,5.84 if d else 4.26,4.63 if d else 3.58),0,40,22)
    if d:
        import facets
        facets.shell(m,coat,rng)
    for s in (-1,1):
        c=pt(1.05,3.564*s,1.95) if d else pt(1.4,3.182*s,.65)
        radius=pt(4.48,4.297,4.73) if d else pt(2.33,2.258,2.44)
        if not d:m.bulb(c,radius,5,68,42,Euler((-.23*s,.08,0)).to_matrix(),.927)
        if not d:m.bulb(pt(4,1.59*s,-1.33),pt(2.,1.83,1.26),3,27,16)
        m.bulb(pt(3.33,1.21*s,-2.39),pt(1.58,1.632,1.21),0,18,12)
        for i in range(0 if d else 52):
            a=pt(rng.uniform(4.32,5.47),s*rng.uniform(.47,2.57),rng.uniform(-2.96,-1.76))
            m.tube([a,a+pt(1.02,rng.random()-.5,-.76)],[.038,.002],6,3)
        segs=8 if d else 39
        ant=Mesh()
        def antpt(t):
            return pt(1.81*t,.96*s*t,2.79*t-.37*t*t) if d else pt(25*t,13.8*s*t,11.54*sin(2.18*t)+3.22*t)
        for j in range(segs):
            u=j/segs;v=(j+1)/segs;r=(.19-.164*u) if d else .32-.17*u
            ant.tube([antpt(u),antpt((v+u)*.5),antpt(v)],[r*.74,r,r*.84],0 if j%4 else 3,8)
        ob=child(ant,'Flagellomeres',coat,head,(5.13 if d else 4.09,s*1.25,1.64),col)
        motion(ob,None,[(.064*cos(t*1.54),.135*cos(2.25*t+s),s*.095*sin(3*t+.36*s)) for t in T[::3]],3)
    for i in [-1,0,1]:m.bulb(pt(4.16,1.14*i,1.35+.81*abs(i)),pt(.52,.59,.55),5,13,9)
    if not d:m.tube([pt(4.37+9*u,0,-1.76-6.34*u**1.35) for u in np.linspace(0,1,37)],np.linspace(.47,.139,37),3,11)
    child(m,'Facets, labrum and ocelli',coat,head,col=col)
    motion(head,None,[(.054*sin(t*2.31),.084*sin(1.57*t),.18*sin(t*2.43)+.115*math.tanh(4*sin(1.71*t))) for t in T[::2]],2)
    for w in [0,1]:
        material=wing_mat(d,w)
        for s in (-1,1):wing(d,w,s,col,root,material)
    return root
