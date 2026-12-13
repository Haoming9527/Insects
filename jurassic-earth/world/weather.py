"""Frontal cloud mass, moving showers, canopy interception and river close photography."""
from project import *
from shading import *
from geometry import *
from world.hydrology import ground
from world.water import glass
from world.flora import foliage,blade,frond
from cinematography.lenses import lamp
from random import Random
from math import exp
from animals.profiles import A
from animals.anatomy import facial_surface
def drink(t):
    from cinematography.track import marker
    nose=marker('Flint',t,1);eye=marker('Flint',t)
    tgt=nose.lerp(eye,.397)
    tgt.z+=.067-.03*ramp(78.,79.,t)
    pos=V((16.584,3.716,.281))
    return pos,tgt,174.-35.*ramp(78.3,79.63,t),7.1,0
def drinking():
    from cinematography.track import marker
    col=group('Lift water',group('River'))
    rng=Random(911)
    m=Mesh()
    m.bulb((0,0,0),(1.,1.,1.),0,12,7)
    for i in range(56):
        t=78.223+rng.random()**1.37*1.283
        tip=marker('Flint',t,1)
        pos=tip+V((rng.uniform(-.115,.024),rng.uniform(-.071,.064),-.054))
        v=V((.052,-.109,.31))+V((rng.uniform(-.016,.095),rng.uniform(-.12,.13),rng.uniform(-.15,.15)))
        r=rng.uniform(.00151,.00513)
        o=m.build('Drainage • jaw',[glass()],col) if i==0 else copy(first,pos,col)
        if i==0:first=o
        dt=(v.z+math.sqrt(max(0,v.z**2+19.62*max(.02,pos.z))))/9.81
        for u in np.linspace(0,dt,9):
            key(o,'location',pos+v*u-Z*4.905*u*u,t+u)
            key(o,'scale',(r*.86,r,r*(1.12+11*u)),t+u)
        animate_hide(o,t,t+dt)
    # Surface rebound at the muzzle.
    water=bpy.data.objects['The ford • water table']
    for t in [76.964,77.179,77.762,78.317,78.491,78.928]:
        p=marker('Flint',t,1)
        w=water.modifiers.new('Sip • %.2f'%t,'WAVE')
        w.start_position_x=p.x;w.start_position_y=p.y
        w.height=.026;w.width=.181;w.narrowness=14.301;w.use_cyclic=False
        w.speed=.024;w.time_offset=frame(t)-4;w.falloff_radius=1.39;w.lifetime=34;w.damping_time=13
        for ti,h in [(0,False),(76.83,True),(80.8,False)]:key(w,'show_render',h,ti);key(w,'show_viewport',h,ti)
    # A rim just behind the muzzle gives the sheet a narrow reflection.
    ob=lamp('The ford • overcast reflection',(10.85,11.25,3.37),(12.8,9,.3),0,(.812,.866,1.),3.6)
    ob.visible_glossy=False
    for t,f in [(0,0),(75,0),(76.9,195),(79.9,184),(81,0)]:key(ob.data,'energy',f,t)
    t0=77+5/24
    return {t0:drink}
def clouds():
    # Two independently advected layers with soft vertical bounds.
    for i in [0,1]:
        g=Graph('Squall • '+str(i+1),surface=False)
        p=g.coord('Object')
        q=g.vm('MULTIPLY',p,(.0055,.0064,.0163))
        cell=g.noise(q,1.15,5,.632,.465)
        rr=g.noise(q,2.67,3,.547,.663)
        z=g.split(g.coord('Generated'))[2]
        border=g.mul(g.map(z,.011,.432),g.map(z,.97,.49))
        mix=g.mad(cell,.721,g.mad(rr,.26,g.mul(border,.148)))
        density=g.mul(g.map(mix,.573+.021*i,.737,.0,.02263),border)
        scatter=g.node('VolumeScatter',{'Density':density,'Color':(.812,.881,.942),'Anisotropy':.074})
        g.set(g.out,'Volume',scatter.outputs[0])
        vs=[(x,y,z) for z in [0.,181-i*54] for x,y in [(-1200,-431),(1200,-431),(1200,431),(-1200,431)]]
        ob=make('Cumulus • '+str(i+1),vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],g.done(),'Atmosphere',sm=False)
        ob.display_type='WIRE'
        for t in [73,78]:
            key(ob,'location',(-119+i*91+(t-74)*15.115,416+i*263-(t-74)*(43.6-16*i),116+38*i-(t-74)*3.2),t)
        animate_hide(ob,73.91,77.24999)
    pulse=lamp('In-cloud lightning',(-22.,325.,197.),(85,218,56),0,(.562,.711,1.),158.)
    for t,h in [(0,0),(75.92,0),(75.96,1),(76.05,0),(76.121,.55),(76.25,0),(78,0)]:key(pulse.data,'energy',h*1023700,t)
def drops():
    # Small cold highlights are ellipsoids integrated over the shutter interval.
    rng=np.random.default_rng(1947)
    col=group('Showers',group('Atmosphere'))
    g=Graph('Rain • reflected sky',surface=False)
    e=g.node('Emission',{'Color':(.886,.944,1.),'Strength':1.293})
    trans=g.node('BsdfTransparent')
    # Phase out the drops closest to the entrance pupil. At this focus,
    # those would diffuse across the whole frame rather than form streaks.
    camera=g.node('CameraData').outputs['View Distance']
    strength=g.map(camera,.163,.784,0.,.194)
    mix=g.node('MixShader',{0:strength,1:trans.outputs[0],2:e.outputs[0]})
    g.set(g.out,'Surface',mix.outputs[0]);mat=g.done()
    for j,(start,end,base,span,ct,width) in enumerate([
        (79.06,83.5,(.38,-18.3,.0),(20,41,9),44246,.00251),
        (79.62,83.5,(3.16,-18.3,.0),(9.62,20,7),25141,.00177),
        (82.75,88.222,(26.56,8.795,-.13),(12.74,12.264,7),18871,.00224),
        (82.861,88.122,(28.562,9.681,.5),(5.62,5.31,5.75),8814,.00103)]):
        dx,dy,dz=span
        drift=V((.541+.19*j,.271,-5.83+.36*j))
        travel=(end-start)*drift
        upper=abs(travel.z)+dz
        p=rng.uniform(base,np.array(base)+[dx,dy,upper],(ct,3))
        p[:,0]-=travel.x*(p[:,2]/upper)
        p[:,1]-=travel.y*(p[:,2]/upper)
        r=width*rng.uniform(.287,1.103,(ct,1))
        D=np.array(drift.normalized())
        h=rng.uniform(.014,.063,(ct,1))
        u=np.array((.991,0,.117))*r
        v=np.array((0,1,.061))*r
        verts=np.stack([p+D*h,p+u,p+v,p-u,p-v,p-D*h*.371],axis=1).reshape(-1,3)
        fs=np.array([(0,1,2),(0,2,3),(0,3,4),(0,4,1),(5,2,1),(5,3,2),(5,4,3),(5,1,4)])
        faces=(np.arange(ct)[:,None,None]*6+fs[None,:,:]).reshape(-1,3)
        o=make('Rain band • '+str(j+1),verts,faces,mat,col)
        o.visible_shadow=False;o.visible_diffuse=False;o.visible_glossy=False
        o.visible_transmission=False;o.visible_volume_scatter=False
        for t in np.arange(start-.21,end+.43,.13):key(o,'location',(t-start)*drift,t)
        animate_hide(o,start,end)
    # Small, short-lived impact crowns trace the water. Offset time groups.
    rng=Random(614)
    for j in range(12):
        m=Mesh()
        for k in range(91):
            x=rng.uniform(4.,14.36);y=rng.uniform(-15.61,6.2)
            r=rng.uniform(.0021,.0093)
            for i in range(rng.randint(2,4)):
                a=rng.random()*pi*2
                p=V((x+cos(a)*r,y+sin(a)*r,.003))
                h=rng.uniform(.011,.037)
                m.tube([p,p+Z*.43*h,p+V((cos(a)*r,sin(a)*r,h))],[r*.67,r*.316,r*.091],0,4)
        o=m.build('Impacts • '+str(j+1),[mat],col)
        for f in range(79*24,84*24):
            h=max(0.,sin(.683*f+j*3.361))**3
            key(o,'scale',(1,1,.023+.977*h),f/24.)
        animate_hide(o,79.97,83.45)
def glisten():
    # In rest space, droplets follow the skull with the same bone deformation.
    sy=facial_surface(A)
    rng=Random(3478)
    m=Mesh();targets=[]
    for j in range(1113):
        u=rng.uniform(-.127,.793);z=rng.uniform(-.121,.241)
        if math.hypot(u-.19,z-.067)<.051 or math.hypot(u-.692,z-.009)<.043:continue
        y=float(sy(u,z))
        if y<.064:continue
        r=.00094+rng.random()**3*.00402
        p=V((A['skull']+u,y+r*.026,A['head']+z))
        k=len(m.v)
        m.bulb(p,(r,r*.727,r*rng.uniform(1,1.36)),0,8,5)
        if j%9==0 and r>.0023:
            endz=z-rng.uniform(.037,.116)
            for i in np.linspace(0,1,5):
                v=z+(endz-z)*i
                targets.append((k,len(m.v),i,V((.002*sin(i*6+u),float(sy(u,v))-y,v-z))))
    ob=m.build('Ember • rain on orbital shields',[glass()],group('Ember • Allosaurus'))
    ob.parent=bpy.data.objects['Ember']
    ob.vertex_groups.new(name='skull').add(list(range(len(m.v))),1.,'REPLACE')
    mod=ob.modifiers.new('Follow skull','ARMATURE');mod.object=ob.parent
    ob.shape_key_add(name='Attached')
    for index in range(1,5):
        keyshape=ob.shape_key_add(name='Runoff • '+str(index));vs=np.array(m.v)
        for k,n,i,v in targets:
            if round(i*4)==index:vs[k:n]+=np.array(v)
        keyshape.data.foreach_set('co',vs.astype('f').ravel())
        for t0 in [83.25,85.64]:
            for f,r in [(-1,0),(0,1),(1,0)]:key(keyshape,'value',r,t0+.263*(index+f))
    animate_hide(ob,81.7,94.8)
def shield():
    # Left and right fronds grow from the bank to the edge of the long lenses.
    rng=Random(2731)
    col=group('Forest edge',group('Biosphere'))
    for j,(a,b,s) in enumerate([
        ((29.81,8.542,2.248),(30.413,7.778,2.471),1),
        ((31.84,7.292,2.091),(30.952,7.053,2.5),-1),
        ((29.346,12.147,2.86),(30.201,11.375,2.997),1),
        ((31.573,10.378,2.217),(30.784,10.962,2.712),-1),
        ((29.691,12.476,2.24),(30.116,11.568,2.637),1)]):
        a=V(a);b=V(b);m=Mesh();dew=Mesh()
        start=V((a.x+.181*s,a.y,ground(a.x,a.y)-.096))
        m.tube([start-a,(start-a)*.61+Y*.124,(start-a)*.21-X*.106,V((0,0,0))],[.091,.063,.082,.107],0,14)
        for k in range(15):
            angle=2.4*k+.23*j
            direction=V((cos(angle),sin(angle),0))
            if direction.dot((b-a).normalized())>.16:continue
            size=rng.uniform(.63,1.276)
            frond(m,V((0,0,0)),size,direction,rng.uniform(.36,1.11),rng.uniform(.75,1.732),rng.choice([4,4,5,3]),rng,16,'fern',2)
        m.build('Tree fern • woody base',foliage(),col,at=a)
        m=Mesh();axis=(b-a);u=axis.normalized()
        side=Z.cross(u).normalized()
        def crown(t):return axis*t+Z*.114*sin(t*pi)
        m.tube([crown(t) for t in np.linspace(0,1,26)],[.009-.000312*i for i in range(26)],4,8)
        for i in range(46):
            f=(i+.6)/46;d=(-1)**i
            p=crown(f)
            L=(.058+.182*sin(pi*f)**.63)*rng.uniform(.89,1.21)
            w=rng.uniform(.011,.022)*(1.22-f*.71)
            vec=(u*(.309+.47*f)+side*d+Z*rng.uniform(-.73,.27))*L
            long=(u-side*d*.471).normalized()
            def point(t):return p+vec*t+Z*(.148*L*sin(t*pi))
            blade(m,p,vec,long,w,4 if i%7 else 5,9,.148*L,.24)
            m.tube([point(t)+Z*.00194 for t in np.arange(10)/10],[.00194-.000199*k for k in range(10)],5,5)
            if j>1:
                for k in range(7):
                    t=rng.uniform(.101,.9);r=rng.uniform(.0017,.00393)
                    dew.bulb(point(t)+long*w*rng.uniform(-.68,.68)+Z*r*.64,(r,r,r*.86),0,8,6)
                if i%4==0:
                    p0=point(.998)
                    dew.bulb(p0-Z*.0026,(.00317,.00339,.00626),0,10,7)
        stem=m.build('Tree fern • window '+str(j+1),foliage(),col,at=a)
        if dew.v:
            drops=dew.build('Canopy • raindrops',[glass()],col);drops.parent=stem;animate_hide(drops,79.91,97.)
        for f in range(frame(65),frame(93),2):
            t=seconds(f);w=.37+.69*ramp(74,80,t)
            key(stem,'rotation_euler',(.033*sin(2.9*t+j)*w,.054*cos(3.11*t+j)*w,.036*sin(2.234*t+j)*w),t)
def build():
    clouds();drops();glisten();shield()
    return drinking()
