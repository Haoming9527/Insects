"""Light in a silty river, an advecting sediment cloud and the pressure wave at the ford."""
from geometry import *
from project import *
from shading import *
from cinematography.lenses import lamp
from world.hydrology import ground
from animals import shoal
from random import Random
from world.water import glass
from math import exp
def camera(t):
    f=(t-49)/6
    press=ramp(50.67,52.63,t)
    follow=ramp(52.12,54.73,t)
    return (4.935-.418*press+.906*follow,8.166+.501*press-.498*follow,-.581+.078*press-.149*follow),(3.711-.627*press+1.683*follow,9.357+.211*press+.107*follow,-.274+.019*press-.187*follow),26.1+7.1*press-8.1*follow,5.6,-.026+.019*f,1.282+.421*press-.158*follow
def medium():
    g=Graph('Current • suspended fines',surface=False)
    a=g.node('VolumeScatter',{'Density':.128,'Color':(.536,.714,.578),'Anisotropy':.25})
    b=g.node('VolumeAbsorption',{'Density':.345,'Color':(.263,.66,.515)})
    g.set(g.out,'Volume',g.node('AddShader',{0:a.outputs[0],1:b.outputs[0]}).outputs[0])
    vs=[(x,y,z) for z in [-2.9,-.019] for x,y in [(-2,-8),(20,-8),(20,29),(-2,29)]]
    ob=make('Underwater • medium',vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g.done(),'River',sm=False)
    ob.display_type='WIRE'
    animate_hide(ob,48.8,55.14)
    g=Graph('Alluvium • turbulence',surface=False)
    q=g.vm('SUBTRACT',g.coord('Generated'),(.5,.5,.5))
    radius=g.vm('DOT_PRODUCT',q,q)
    n=g.noise(q,4.35,5,.691,.31)
    d=g.map(g.mad(radius,2.51,n),.97,.49,.009,3.86)
    a=g.node('VolumeScatter',{'Density':d,'Color':(.591,.434,.254),'Anisotropy':.136})
    g.set(g.out,'Volume',a.outputs[0])
    mud=g.done()
    rng=Random(7165)
    for cx,cy,start in [(3.08,9.55,51.71),(4.16,10.42,52.925),(5.051,9.33,54.15)]:
        for j in range(2):
            t0=start+rng.uniform(-.04,.12)
            x=cx+rng.uniform(-.22,.24);y=cy+rng.uniform(-.18,.182)
            z=ground(x,y)
            m=Mesh();m.bulb((0,0,0),(1,1,.69),0,19,13)
            o=m.build('Cloud • bed load',[mud],'River')
            o.display_type='WIRE'
            size=rng.uniform(.362,.538)
            for dt,w in [(-.051,.0002),(0,.06),(.218,.56),(.517,.796),(1.36,1.31),(3.4,1.69)]:
                scale=size*w
                key(o,'location',(x+.248*dt,y+.261*dt,z+.065*dt-.017),t0+dt)
                key(o,'scale',(1.09*scale,.79*scale,min(scale,.66*abs(z))),t0+dt)
            animate_hide(o,t0-.041,55.07)
    return mud
def timber():
    rng=Random(1867)
    g=Graph('Driftwood • periphyton','373420',.688)
    v=g.coord();z=g.split(g.geo())[2]
    n=g.noise(g.vm('MULTIPLY',v,(.61,2.74,1.43)),4.83,6,.68,.381)
    grain=g.noise(v,113.,3,.63)
    color=g.ramp(n,[(.21,'13160f'),(.441,'312619'),(.57,'4e4b24'),(.71,'76733b')])
    g.bs(Base_Color=color,Normal=g.bump(grain,.73,.0041,g.bump(n,.71,.051)))
    bark=g.done()
    alga=plain('Algal filaments','4c632a',.41)
    main=Mesh()
    def branch(start,vec,r,gen):
        u=vec.normalized()
        side=u.cross(Z).normalized()
        up=u.cross(side).normalized()
        points=[start]
        for j in range(1,7):
            points.append(start+vec*(j/6)+side*(r*.371*cos(j*1.826+gen))+up*(rng.uniform(-.53,.53)*r))
        main.tube(points,[r*(1.04-.113*j) for j in range(7)],0,10)
        if gen:
            for j in [2,4,6]:
                d=(.154*u+side*rng.uniform(-.58,.719)+up*rng.uniform(-.524,.52))
                branch(points[j],d*vec.length*.66,r*.329,gen-1)
        for k in range(int(138*r*vec.length)+1):
            i=rng.randint(0,5)
            p=points[i].lerp(points[i+1],rng.random())+Z*.63*r
            for j in range(4):
                size=rng.uniform(.033,.172)
                main.tube([p,p+V((.17,.28,.41))*size,p+V((.14,.83,.83))*size],[.0026,.0012,.00011],1,4)
    for start,d,r in [((3.72,7.26,-.64),(.11,1.71,.55),.066),((4.86,10.62,-1.056),(-.282,-.439,.88),.098),((4.63,7.92,-1.1),(-.976,1.31,.28),.054),((3.875,11.,-.9),(-.594,-1.5,.87),.042)]:
        branch(V(start),V(d),r,2)
    main.build('Snag • dead wood and algal threads',[bark,alga],'River')
    # Entrained particles and bubbles responding to pressure at foot entry.
    for i in range(6):
        m=Mesh()
        for j in range(880):
            x=rng.uniform(2.74,6.2);y=rng.uniform(6.77,11.23);z=rng.uniform(-1.56,-.034)
            r=rng.uniform(.00029,.00198)
            if i>=4:
                x=rng.uniform(3.11,4.36);y=rng.uniform(9.27,9.91);z=rng.uniform(-.761,-.041)
                r*=1.86
            m.bulb((x,y,z),(r,r*.86,r*.73),0 if i<4 else 1,5,3)
        o=m.build('Suspended • group '+str(i+1),[plain('Suspension','b7ab75',.971),glass()],'River')
        for t in np.arange(48,56,.25):
            d=t-51;u=max(0,t-51.517)
            key(o,'location',(.03*sin(t*2+i)+.13*d,d*(.117+i*.022),.014*sin(t*3.09+i)+(u*.377 if i>=4 else 0.)),t)
        animate_hide(o,48.75 if i<4 else 51.507,55.25 if i<4 else 52.36)
def lighting():
    # Filtered under-surface light is projected onto the actual channel bed.
    floor=bpy.data.materials['Basin • braided silt, sand, fern litter']
    g=Graph.__new__(Graph)
    g.m=floor;g.tree=floor.node_tree
    g.b=next(n for n in g.tree.nodes if n.type=='BSDF_PRINCIPLED')
    g.out=next(n for n in g.tree.nodes if n.type=='OUTPUT_MATERIAL')
    pos=g.geo();d=g.split(pos)[2]
    t=g.val(0,'Wave time')
    for f in range(47,58):key(t,'default_value',f-49,f)
    warp=g.noise(g.vm('ADD',pos,g.vec(g.mul(t,.133),g.mul(t,-.172),g.mul(t,.093))),2.59,4,.49,0,True)
    w=g.vm('ADD',pos,g.scale(warp,.293))
    cell=g.cells(w,4.26)
    intensity=g.map(cell,.011,.071,1.,.0)
    gain=g.val(0,'Light through water')
    for f,w in [(0,0),(48,0),(49,1),(51.24,.97),(51.76,.38),(53.1,.12),(55,.33),(56,0)]:key(gain,'default_value',w,f)
    g.bs(Emission_Color=(.284,.364,.148),Emission_Strength=g.mul(g.mul(gain,g.map(d,-.012,-.27)),g.mad(intensity,.298,.061)))
    g.done()
    for pos,target,energy,size in [((3.58,9.166,-.096),(3.14,9.527,-.203),11.,.693),((4.9,8.39,-.29),(4.23,9.76,-.36),12.6,1.51),((3.74,9.75,-.028),(4.72,9.35,-.56),2.67,.89)]:
        ob=lamp('Submerged • refracted window',pos,target,0.,(.738,1.,.79),size)
        ob.visible_camera=False;ob.visible_glossy=False;ob.visible_transmission=False;ob.data.volume_factor=.21
        for t,q in [(0,0),(48.83,0),(49,1),(50.96,.91),(51.57,.812),(51.87,.59),(53.1,.611),(55,.578),(55.15,0)]:key(ob.data,'energy',energy*q,t)
def build():
    medium();timber();lighting();shoal.build()
    return {49:camera}
