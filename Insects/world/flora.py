"""Growth rules for riparian conifers, tree ferns, rosettes and sphenophytes."""
from project import *
from geometry import *
from shading import *
from random import Random
import numpy as np
def bark():
    m=bpy.data.materials.get('Bole • furrows')
    if m:return m
    g=Graph('Bole • furrows','534436',.78)
    p=g.coord('Object')
    along=g.vm('MULTIPLY',p,(1.,1.,.162))
    cells=g.noise(along,5.33,6,.61,.322)
    grit=g.noise(along,42,4,.56,.12)
    hue=g.mad(grit,.45,g.mul(cells,.592))
    c=g.ramp(hue,[(.27,'170f09'),(.43,'3c2d21'),(.52,'604531'),(.62,'946f53'),(.73,'b0937a')])
    lich=g.noise(p,2.64,6,.67)
    c=g.mix(g.map(lich,.57,.691,0,.68),c,'626236')
    w=g.wet()
    g.bs(Base_Color=g.mix(w,c,.57,'MULTIPLY'),Normal=g.bump(grit,.66,.014,g.bump(cells,.89,.095)),Roughness=g.mad(w,-.37,.79))
    return g.done()
def leaf(name,colors,trans=.19,dt=.00027):
    m=bpy.data.materials.get(name)
    if m:return m
    g=Graph(name,colors[1],.52)
    p=g.coord()
    f=g.noise(p,2.72,4,.634,.47)
    freckles=g.noise(p,77.14,4,.66)
    d=g.split(g.coord('Generated'))[2]
    v=g.mad(f,.54,g.mad(freckles,.287,g.mad(d,.22,-.05)))
    c=g.ramp(v,list(zip((.21,.41,.61,.84),colors)))
    rnd=g.node('ObjectInfo').outputs['Random']
    c=g.mix(g.mul(rnd,.34),c,(.84,1.25,.55),'MULTIPLY')
    w=g.wet()
    c=g.mix(w,c,.69,'MULTIPLY')
    g.bs(Base_Color=c,Normal=g.bump(freckles,.41,dt),Roughness=g.mad(w,-.27,.54),Specular_IOR_Level=.222)
    back=g.node('BsdfTranslucent',{'Color':g.mix(.42,c,(1.77,1.35,.86),'MULTIPLY')})
    g.set(g.out,0,g.node('MixShader',{0:trans,1:g.b.outputs[0],2:back.outputs[0]}).outputs[0])
    return g.done()
def foliage():
    return [bark(),
            leaf('Scale leaves • spruce green',['111b10','1d341c','4b6030','7c8841'],.135),
            leaf('Scale leaves • new growth',['152613','34451b','66772c','a19546'],.18),
            leaf('Dry needles',['382515','5e391b','86542e','a88046'],.16),
            leaf('Fern • sori',['1b260b','304415','617119','9ca535'],.31),
            leaf('Fern • crozier',['263112','4e611b','889932','c3b652'],.28),
            leaf('Horsetail • waxy nodes',['232918','3e4920','666a24','92974a'],.22)]
def blade(m,p,dir,across,w,material,segments=3,bow=0.,fold=.18):
    # Chevron section with a raised midrib and hooked tip.
    if segments==1:
        a=len(m.v)
        m.v.extend([tuple(p-across*w*.55),tuple(p+dir*.31+across*w+Z*bow),tuple(p+dir),tuple(p+dir*.38-across*w+Z*bow)])
        m.face((a,a+1,a+2),material);m.face((a,a+2,a+3),material)
        return
    rows=[]
    for i in range(segments+1):
        t=i/segments
        c=p+dir*t+Z*(sin(pi*t)*bow)
        rad=w*max(.008,(1-t)**.62*(.52+1.54*sin(pi*t)**.84))
        rows.append([tuple(c-across*rad),tuple(c+Z*fold*rad),tuple(c+across*rad)])
    m.patch(rows,material)
def evergreen(seed,grade,col):
    rng=Random(seed)
    m=Mesh()
    H=rng.uniform(10.4,22.3)
    # D = inverse of modern araucarian H-D relationship, at breast height.
    R=.5*(H/58.03)**(1/.72)*rng.uniform(1.03,1.69)
    lean=V((rng.uniform(-.031,.031),rng.uniform(-.04,.04),1))
    sprout=rng.uniform(.24,.52) if seed%3 else rng.uniform(.58,.72)
    spread=rng.uniform(.143,.233)*(1.21 if seed%3==0 else 1.)
    def pos(t):
        return H*(lean*t+V((.005*sin(9*t+.7*seed),.006*sin(6.2*t+.46*seed),0))*sin(pi*t))
    def width(t):return R*(max(.01,1-t)**.77+.53*math.exp(-t*31))
    N=[17,12,8][grade]
    path=[pos(t) for t in np.linspace(0,1,N)]
    path[0].z=-.33
    m.tube(path,[width(t) for t in np.linspace(0,1,N)],0,[12,8,6][grade])
    if grade==0:
        for i in range(7):
            d=V((cos(i*2.42),sin(i*2.42),0))
            r=rng.uniform(4,8)*R
            m.tube([Z*R*2.,d*R+Z*.54*R,d*.58*r+Z*.18*R,d*r-Z*.19],[R*.82,R*.73,R*.415,.012],0,7)
    # Separate branch whorls on a tapering monopodial trunk. Crowns tend to light.
    main=int(H*rng.uniform(.64,.97)) if grade!=2 else 11
    a=rng.random()*2*pi
    for level in range(main+1):
        t=level/main;z=sprout+(1-sprout)*(.956*t)
        whorl=rng.randint(5,8) if grade<2 else 5
        a+=2.39996
        for j in range(whorl):
            angle=a+j*2*pi/whorl+rng.uniform(-.18,.18)
            u=V((cos(angle),sin(angle),0));q=Z.cross(u)
            origin=pos(z+rng.uniform(-.009,.009))
            L=H*spread*(1-t**(2.1 if sprout>.55 else 1.2))**.55*rng.uniform(.58,1.19)
            L+=.15
            if rng.random()<.058:L*=.25
            bend=rng.uniform(-.276,.185)
            slope=rng.uniform(-.51,-.172)+t*.594
            lift=rng.uniform(.14,.47)
            drift=rng.uniform(-.142,.142)
            def pt(w):return origin+L*(u*w+q*(w*w*bend+sin(pi*w)*drift)+Z*(w*slope+w*w*lift))
            if grade<2:
                r=max(.009,min(R*.53,L*.015))
                m.tube([pt(j*.25) for j in range(5)],[r,r*.89,r*.65,r*.42,r*.13],0,5,cap=False)
            mat=3 if rng.random()<.061*(1-t) else (1 if rng.random()<.81 else 2)
            if grade==2:
                for k in range(3):
                    g=pt(.09+k*.23)
                    end=pt(.48+k*.255)
                    blade(m,g,end-g,q,L*(.243-.015*k),mat,2,-.054*L)
                continue
            count=max(5,round((8 if grade==0 else 4)*L))
            for k in range(count+1):
                frac=.12+.86*k/count
                start=pt(frac)
                hand=(-1)**k
                size=(L*(.31-.165*frac)+.145)*rng.uniform(.59,1.37)
                vec=(q*hand*.84+u*(.44+frac*.28)+Z*rng.uniform(-.47,.33))*size
                tint=mat if rng.random()>.22 else (2 if mat!=3 else 3)
                cross=Z.cross(vec).normalized()
                if grade==1:
                    blade(m,start,vec,cross,.175*size,tint,2,bow=.116*size,fold=.41)
                    blade(m,start+vec*.25,vec*.74+cross*.19*size,Z,.124*size,tint,1)
                else:
                    m.tube([start,start+vec*.55+Z*.065*size,start+vec],[.013,.008,.0017],mat,4,cap=False)
                    blade(m,start,vec,cross,.078*size,mat,2,.046*size)
                    for ii in range(8):
                        f=.14+ii*.11
                        cen=start+vec*f+Z*(.056*size*sin(pi*f))
                        side=(-1)**ii
                        shoot=vec*.26+(cross*.262*side+Z*rng.uniform(-.21,.27))*size*(1.2-.54*f)
                        blade(m,cen,shoot,Z.cross(shoot).normalized(),size*.061,tint,1,.047*size)
            blade(m,pt(.857),pt(1)-pt(.857)+Z*.051*L,q,L*.046,mat,2)
    for i in range(0 if grade==2 else 13):
        at=rng.uniform(.13,sprout)
        angle=i*2.3999
        u=V((cos(angle),sin(angle),rng.uniform(-.63,.3)))
        end=pos(at)+u*rng.uniform(.21,.97)
        elbow=pos(at).lerp(end,.71)+Z*rng.uniform(-.084,.084)
        m.tube([pos(at),elbow,end],[width(at)*.26,.017,.005],0,6)
        if i%3:
            m.tube([elbow,elbow+(end-elbow)*.75+Z*.129],[.011,.002],0,5)
    ob=m.build(f'Conifer {grade} • {seed}',foliage(),col)
    ob['Prototype height']=H
    return ob
def frond(m,base,L,u,rise,droop,mat,rng,count=14,style='fern',detail=1):
    q=Z.cross(u).normalized()
    bow=rng.uniform(-.2,.2)
    def pos(t):
        return base+L*(u*(.29*t+.71*t**1.42)+Z*(rise*t-droop*t*t)+q*bow*t*t)
    stem=.008 if style=='fern' else .012
    if detail:
        m.tube([pos(i/10) for i in range(11)],[L*stem*(1.04-i/10) for i in range(11)],mat,5,cap=False)
    else:
        blade(m,base,pos(1)-base,q,.049*L,mat,3,.21*L)
    for i in range(count):
        for s in [-1,1]:
            f=.135+.83*(i+.17*s)/count
            a=pos(f)
            size=L*(.051+.113*sin(pi*f)**.71)*rng.uniform(.84,1.12)
            if style=='cycad':size*=1.29
            vec=(q*s*(1.-f*.35)+u*(.28+.46*f)+Z*(rng.uniform(-.2,.28)+.49*rise-droop*f))*size
            w=.027*L*(1-f*.51)*rng.uniform(.7,1.13)
            if style=='cycad':w*=.49
            if detail==0:w*=1.54
            if rng.random()<.039 and detail:vec*=.43
            blade(m,a,vec,(u+Z*(rise-droop*2*f)).normalized(),w,mat,[1,2,5][detail],size*.105)
    blade(m,pos(.891),pos(1)-pos(.891),q,L*.028,mat,2,.021*L)
    return pos
def rosette(seed,mode,col,detail=1):
    rng=Random(seed)
    m=Mesh(); base=V((0,0,-.026))
    if mode=='fern':
        N=rng.randint(6,12);height=0
    elif mode=='cycad':
        height=rng.uniform(.31,.97);N=rng.randint(16,25)
        m.tube([base+Z*i*height/8 for i in range(9)],[.12+.046*sin(i*.41) for i in range(9)],0,11)
        if detail:
            for i in range(98):
                a=i*2.4
                m.bulb(V((cos(a)*.151,sin(a)*.151,height*(i/98))),(.051,.051,.061),0,6,4)
    elif mode=='tree fern':
        height=rng.uniform(1.47,3.24);N=27
        m.tube([base+V((.06*sin(i*pi/8),.049*sin(i*pi/4),height*i/8)) for i in range(9)],[.081+.063*sin(i*.48+1)**2 for i in range(9)],0,9)
    elif mode=='rush':
        for i in range(11):
            angle=i*2.4;root=base+V((rng.random()*.28,rng.random()*.234,0))
            L=rng.uniform(.21,.84);u=V((cos(angle),sin(angle),0))
            top=root+Z*L+u*.19*L
            m.tube([root,root.lerp(top,.51),top],[.013,.011,.0046],6,6)
            for j in range(2,10):
                t=j/10;r=.125*L*(1.23-t)
                start=root.lerp(top,t)
                for k in range(7):
                    phi=j+k*2*pi/7.
                    v=V((cos(phi),sin(phi),rng.uniform(.34,1.1)))
                    blade(m,start,v*r,Z.cross(v),.0047,6,1)
        return m.build('Horsetails • '+str(seed),foliage(),col)
    for i in range(N):
        phi=i*2.4+rng.uniform(-.3,.3)
        t=i/(N-1)
        u=V((cos(phi),sin(phi),0))
        old=rng.random()<.15 and i<6
        mat=3 if old else rng.choice([4,4,4,5])
        if mode=='cycad':mat=1 if not old else 3
        L=rng.uniform(.49,.78) if mode=='fern' else rng.uniform(1.01,1.62)
        if mode=='tree fern':L*=1.38
        rise=.73+1.39*t+rng.uniform(-.24,.24)
        drop=rise*(.99-.31*t)
        if old:drop=rise*1.18
        if mode=='tree fern':drop=rise*(1.65-1.19*t)
        if mode=='cycad':rise*=.73;drop*=.58
        frond(m,base+Z*height,L*u.length*(1-.41*t),u,rise,drop,mat,rng,rng.randint(11,18) if detail else 7,mode,detail)
    return m.build(mode+' • '+str(seed),foliage(),col)
