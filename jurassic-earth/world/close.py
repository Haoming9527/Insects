"""Macro plants and insect-scale animation in the same world coordinates as the ford."""
from world.flora import *
from world.hydrology import ground
from world.water import glass
import numpy as np, random
from math import atan,exp
MACRO=V((-20.051,-1.029,.621))
def track(t):return -.038+.00701*min(5.86,max(0,t-17.1))+.00028*sin(12*t)
def rachis(u):return V((u,.008*sin(u*6.),-.089*u-.96*u*u))
def macro_mat():
    g=Graph('Pinna • chlorophyll','506e1b')
    p=g.coord()
    n=g.noise(p,18.375,6,.72)
    fine=g.noise(p,1416,3,.55)
    pore=g.cells(p,372.,False)
    fac=g.mad(n,.76,g.mad(fine,.33,-.056))
    c=g.ramp(fac,[(.24,'1c320d'),(.39,'364d12'),(.57,'789428'),(.71,'adc744'),(.9,'b69845')])
    c=g.mix(g.map(pore,.68,.83),c,'836330')
    g.bs(Base_Color=c,Roughness=g.mad(fine,.49,.11),Normal=g.bump(fine,.43,.00016,g.bump(n,.67,.00095)),Coat_Weight=.346)
    t=g.node('BsdfTranslucent',{'Color':c})
    g.set(g.out,'Surface',g.node('MixShader',{0:.35,1:g.b.outputs[0],2:t.outputs[0]}).outputs[0])
    return g.done()
def fern():
    rng=Random(317)
    m=Mesh();base=-.407;tip=.153
    ppts=[rachis(t) for t in np.linspace(base,tip,87)]
    m.tube(ppts,[.00209*(1.19-i/105) for i in range(87)],1,14,up=Y)
    # A continuous stem arcs from the bank. Each pinnule has its own rib,
    # serrations and raised secondary veins on both sides.
    dew=Mesh();blobs=[]
    for s in (-1,1):
        for j in range(27):
            u=-.351+.0183*j+(.005 if s==1 else 0)
            f=j/27.
            L=(.052+.043*sin(pi*f))*rng.uniform(.73,1.08)*(1-.73*f**6)
            width=.0114*(1-f**3*.52)*rng.uniform(.91,1.04)
            bend=rng.uniform(-.17,.31)
            climb=rng.uniform(-.032,.19)
            ahead=.23+.22*f+rng.uniform(-.08,.08)
            start=rachis(u)
            def at(t,h):
                w=width*max(.018,(1.-t)**.68*(.39+1.01*sin(t*pi)**.59))
                w*=1+.139*(sin(t*17*pi)**2)
                h0=.11*sin(t*pi)+climb*t-.192*t*t
                pos=start+V((L*(t*ahead+bend*t*t)-w*h,s*(L*t+w*h*.358),L*h0-.10*h*h*w+.0003*cos(t*49+h*2)))
                return pos
            rows=[]
            for t in np.linspace(0,1,44):
                rows.append([at(t,h) for h in [-1,-.73,-.404,0,.403,.73,1]])
            m.patch(rows,0,flip=s>0)
            m.tube([at(t,0)+Z*.00021 for t in np.arange(20)/20],[.00082-.000034*k for k in range(20)],1,6)
            for k in range(12):
                t=k*.069+.032
                for e in [-1,1]:
                    a=at(t,0)+Z*.00026
                    b=at(t+.073,e*.54)+Z*.00008
                    c=at(t+.102,e*.912)
                    m.tube([a,b,c],[.000139,.000087,.000026],1,4)
            for k in range(rng.randint(3,11)):
                t,h=rng.uniform(.09,.962),rng.uniform(-.79,.79)
                r=rng.uniform(.00025,.00144)*(1.-.45*abs(h))
                pos=at(t,h)+Z*r*.53
                dew.bulb(pos,(r,r*.92,r*.836),0,11,6)
    leaf=macro_mat()
    veins=grain('Frond • vascular tissue',['3e560f','71892c','9bb840'],8,.47,32,.00021)
    ctrl=obj('Fern • stem bend',None,'Biosphere',MACRO)
    ctrl.empty_display_size=.015
    for ob in [m.build('Fern • frond and venation',[leaf,veins],'Biosphere'),dew.build('Condensation',[glass()],'Biosphere')]:
        ob.parent=ctrl
    # Independent large drop with locally animated surface oscillation.
    for i,u in enumerate([.020,.024,-.055,.016,-.061]):
        rad=[.0041,.00127,.00216,.00124,.0011][i]
        d=Mesh()
        d.bulb((0,0,0),(rad*1.07,rad*.97,rad),0,36,21)
        ob=d.build('Dew • '+str(i+1),[glass()],'Biosphere',at=rachis(u)+V((0,.0006,.00248+.44*rad)))
        ob.parent=ctrl
        for f in range(18*24,27*24,1):
            t=f/24
            pressure=sum(exp(-abs(t-b)*5.7) for b in [21.36,22.52,23.64,24.73,25.92])
            a=pressure*.171*sin(37*t+i*.81)
            key(ob,'scale',(1+a,1-.424*a,1-.53*a),t)
    for f in range(frame(17),frame(29)):
        t=seconds(f)
        a=.012*sin(3.7*t)+.007*cos(1.23*t)
        impulse=ramp(25.78,25.98,t)*ramp(27.2,26.34,t)
        d=max(0,t-26.)
        key(ctrl,'rotation_euler',(a-.36*impulse+.085*sin(23*d)*exp(-3*d),.45*a-.072*impulse,0),t)
        key(ctrl,'location',MACRO+V((.011*impulse,-.041*impulse,-.022*impulse)),t)
    from animals.beetle import caraboid
    caraboid(ctrl,m,track,rachis)
    return ctrl

def browse():
    # A bankside bough with tips that yield as the head draws back.
    col=group('Reach • browsed conifer',group('Biosphere'))
    rng=Random(9013)
    m=Mesh()
    origin=V((-.621,1.44,ground(-.621,1.44)-.12))
    m.tube([origin,origin+Z*1.72,origin+V((.06,.02,3.58)),origin+V((.226,.053,4.76)),origin+V((.467,.138,6.57))],[.086,.071,.061,.033,.006],0,11)
    def branch(a,b,count,w):
        q=(b-a).normalized()
        u=Z.cross(q).normalized()
        L=(b-a).length
        m.tube([a,a.lerp(b,.53)-Z*.107,b],[w,w*.65,w*.133],0,8)
        for j in range(count):
            t=.12+.875*j/count
            start=a.lerp(b,t)-Z*(.107*sin(t*pi))
            side=(-1)**j
            size=(.44-.26*t)*rng.uniform(.57,1.04)
            vec=(u*side+q*.49+Z*rng.uniform(-.68,.59))*size
            m.tube([start,start+vec*.59-Z*.021,start+vec],[w*.34,w*.218,.001],1,5)
            for k in range(24):
                f=(k+.19)/24.
                axis=vec.normalized()
                d=axis.cross(Z).normalized()
                pt=start+vec*f-Z*(.021*sin(f*pi))
                arrow=(d*(-1)**k+axis*rng.uniform(.5,1.31)+Z*rng.uniform(-.45,.48))*rng.uniform(.024,.071)*(1.17-f*.425)
                blade(m,pt,arrow,axis,.0062,rng.choice([1,1,2]),3,.0067,.29)
    for j in range(28):
        t=j/28;b=j*2.4
        start=origin+V((.06+t*t*.34,.108*t,3.82+2.56*t))
        end=start+V((cos(b),sin(b),.41*t-.24))*(1.61-.94*t)
        branch(start,end,11,.016)
    branch(origin+V((.06,.02,3.58)),V((-1.326,-.188,3.511)),25,.031)
    branch(origin+V((.051,.022,3.12)),V((-.72,-.151,3.002)),19,.021)
    ob=m.build('Bank conifer • browsed shoot',foliage(),col)
    ob.shape_key_add(name='Rest')
    b=ob.shape_key_add(name='Bough tension')
    v=np.array(m.v)
    w=np.clip((1.13-v[:,1])/1.28,0,1)**1.7*np.exp(-((v[:,2]-3.52)/.42)**4)
    v+=np.column_stack((-.136*w,.058*w,.293*w))
    b.data.foreach_set('co',v.astype('f').ravel())
    for t,k in [(43.,0),(44.43,.028),(44.95,.27),(45.673,1),(45.894,.69),(46.164,.086),(46.32,.31),(46.61,0),(46.88,.081),(47.,.013),(48.,0)]:
        key(b,'value',k,t)
    return ob


def hide():
    col=group('Forest edge • watching',group('Biosphere'))
    for i,(x,y,kind,size) in enumerate([(29.543,3.012,'tree fern',.871),(27.276,5.426,'cycad',.91),(28.632,2.606,'fern',1.81),(27.34,4.08,'fern',1.39)]):
        ob=rosette(11452+i,kind,col,2)
        ob.location=(x,y,ground(x,y)-.036)
        ob.scale=(size,)*3
        ob['plant_count']=1
        for f in range(64*24,90*24+1,4):
            t=f/24
            gust=.012+.064*ramp(72,79,t)*ramp(90,87,t)
            key(ob,'rotation_euler',(.19*gust*cos(1.202*t-i*.44),gust*(.9+sin(2.17*t+i*.73)),.352*i),t)
