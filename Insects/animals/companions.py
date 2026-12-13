"""Two small-scale observations in company with Cinder."""
from project import *
from geometry import *
from shading import *
from random import Random
from math import exp
from scipy.ndimage import map_coordinates
from scipy.interpolate import PchipInterpolator
from world.flora import foliage,blade,frond
from world.hydrology import ground
from cinematography.lenses import lamp
from cinematography import track
def onplate():
    # Map beetle paths to the limit surface of one moving plate.
    arm=bpy.data.objects['Cinder']
    plate=bpy.data.objects['Plate • 13']
    bone=plate.vertex_groups[0].name
    cage=np.array([v.co[:] for v in plate.data.vertices]).reshape(9,34,3)
    src=bpy.data.objects['Traveller • beetle']
    col=group('On the plate',group('Animals'))
    def at(a,b):
        return V([map_coordinates(cage[:,:,j],[[a],[b]],order=3,mode='nearest',prefilter=False)[0] for j in range(3)])
    span={}
    for i in [0,1,2]:
        node=obj('Plate beetle • '+str(i+1),None,col)
        node['Animal']='Beetle analogue';node.empty_display_size=.01
        node.parent=arm;node.parent_type='BONE';node.parent_bone=bone
        bn=arm.data.bones[bone]
        node.matrix_parent_inverse=(bn.matrix_local@Matrix.Translation((0,bn.length,0))).inverted()
        node.rotation_mode='QUATERNION'
        node.scale=([1.491,1.136,.872][i],)*3
        legs=[];feelers=[]
        for part in src.children:
            ob=copy(part,part.location,col,'Plate • '+part.name)
            ob.parent=node
            if 'tarsus' in part.name:
                legs.append(ob)
                for seg in part.children:
                    ankle=copy(seg,seg.location,col,'Plate • distal claw')
                    ankle.parent=ob
            if 'antenna' in part.name:feelers.append(ob)
        for f in range(frame(54),frame(61),1):
            t=seconds(f)
            v=t-55
            a=[6.582,6.705,5.861][i]+[.097,-.072,.133][i]*v
            b=[25.946,23.566,27.54][i]+[.282,.338,-.174][i]*v
            p=at(a,b)
            up=(at(a+.014,b)-p).normalized()
            across=(at(a,b+.013)-p).normalized()
            normal=up.cross(across).normalized()
            if normal.y>0:normal=-normal
            forward=(up*[.88,-.67,.875][i]+across*[.67,.78,-.483][i]).normalized()
            side=normal.cross(forward).normalized()
            rot=Matrix([forward,side,normal]).transposed().to_quaternion()
            if rot.dot(node.rotation_quaternion)<0:rot.negate()
            key(node,'location',p+normal*.00057,t);key(node,'rotation_quaternion',rot,t)
            for j,organ in enumerate(feelers):
                a=t*5.429+2.2*j+1.761*i
                key(organ,'rotation_euler',(.041*sin(1.8*a),.091*cos(a),.156*sin(a+.3*sin(3.2*a))),t)
            for j,leg in enumerate(legs):
                s=1 if leg.location.y>0 else -1
                phase=t*18.7+j*pi
                key(leg,'rotation_euler',(s*.357*max(0.,sin(phase)),0,.416*cos(phase)*s),t)
            if i==0 and 54.99<t<56.96:
                span[f]=p+normal*.006
    tomap={}
    scene=bpy.context.scene
    for f in span:
        scene.frame_set(f)
        tomap[f]=arm.matrix_world@arm.pose.bones[bone].matrix@arm.data.bones[bone].matrix_local.inverted()@span[f]
    def insect(t):
        pt=tomap[frame(t)]
        h=(t-55)/1.8333
        return pt+V((.124+.092*h,-.273-.141*h,.044+.038*h)),pt+X*(.007+.013*h),78.-18*h,17.,-.12+.036*h
    return {55:insect,56+20/24:track.grazer}
def biting_fronds():
    # Two coiled crowns bend in sequence. Rachis tips meet the arc of
    # the moving beak. The scene stays intact when the camera leaves.
    col=group('Grazing patch',group('Biosphere'))
    rng=Random(7162)
    for j,(x,y,z,attack) in enumerate([(-8.226,-21.432,1.117,58.31),(-8.441,-22.068,.973,60.08)]):
        soil=ground(x,y)
        base=V((x,y,soil-.032))
        tip=track.marker('Cinder',attack,1)
        tip.z=z
        shoot=Mesh()
        for a in range(13):
            u=V((cos(2.4*a),sin(2.4*a),0))
            q=rng.uniform(.83,1.554)
            frond(shoot,V((0,0,.018)),rng.uniform(.31,.721),u,q,q*rng.uniform(.47,.896),
                  rng.choice([3,4,4,5]),rng,21,'fern',2)
        full=tip-base
        axis=full.normalized()
        for i in range(3):
            point=full+V((-.037+.09*i,.139*(i-1),-.168*abs(i-1)))
            side=Z.cross(axis).normalized()
            def stem(t):return side*(.027*sin(t*3.41)) + Z*(.128*sin(t*pi)) + point*t
            shoot.tube([stem(t) for t in np.linspace(0,1,27)],[(.0057-.0048*t) for t in np.linspace(0,1,27)],4,6)
            for f in range(63):
                x0=(f+.26)/63
                u=.123+.862*x0
                v=stem(u)
                extent=(.053+.092*sin(x0*pi)**.67)*(1-.43*x0)*rng.uniform(.88,1.12)
                direction=side*extent*(-1)**f + axis*(.21+.34*x0)*extent+Z*rng.uniform(-.041,.022)
                blade(shoot,v,direction,axis,.0178*(1.-.694*x0),4 if f%6 else 5,6,.014,.31)
        plant=shoot.build('Browsing • '+str(j+1),foliage(),col,at=base)
        plant['habit']='Low fern';plant['population']=1
        plant.shape_key_add(name='Rest')
        pressed=plant.shape_key_add(name='Flexion')
        v=np.asarray(shoot.v)
        w=np.clip(v[:,2]/full.z,.0,1.0)**2.1
        v[:,0]-=.099*w
        v[:,1]+=.061*w
        v[:,2]-=.125*w
        pressed.data.foreach_set('co',v.astype('f').ravel())
        for dt,q in [(-2.8,0),(-.56,.046),(-.12,.204),(.056,.63),(.147,.917),(.336,.113),(.401,.279),(.512,.082),(.704,.176),(2.75,.109),(3.41,1.0)]:
            key(pressed,'value',q,attack+dt)
    # Windfall from the nearby grove and small, low out-of-focus rosettes.
    groundcover=Mesh()
    for i in range(1176):
        x=rng.uniform(-17.,-6.31);y=rng.uniform(-29.47,-22.74)
        k=rng.uniform(-pi,pi)
        u=V((cos(k),sin(k),0))
        start=V((x,y,ground(x,y)+rng.uniform(.004,.013)))
        if i%7:
            blade(groundcover,start,u*rng.uniform(.042,.182),Z.cross(u),rng.uniform(.004,.021),3,4,rng.uniform(.006,.041))
        else:
            groundcover.tube([start+u*t+Z*.012*sin(t*23) for t in [0,.074,.151,.227]], [.009,.007,.005,.002],0,6)
    groundcover.build('Cinder • litter',foliage(),col)
    m=Mesh()
    for i in range(35):
        x=rng.uniform(-16,-7.3)
        y=rng.uniform(-28.85,-24.7)
        root=V((x,y,ground(x,y)-.023))
        size=rng.uniform(.396,.79)
        for j in range(10):
            u=V((cos(2.4*j+i),sin(2.4*j+i),0))
            q=rng.uniform(.77,1.65)
            frond(m,root,size*rng.uniform(.57,1.),u,q,q*rng.uniform(.58,.858),rng.choice([3,4,4,4,5]),rng,17,'fern',1)
    rosettes=m.build('Gully • young ferns',foliage(),col)
    rosettes['population']=35;rosettes['habit']='Low fern'
def bracken():
    biting_fronds()
    rng=Random(127)
    m=Mesh();x,y=-8.659,-21.526
    h=ground(x,y)-.03
    for i in range(19):
        a=i*2.4;u=V((cos(a),sin(a),0))
        L=rng.uniform(.496,.948)
        q=rng.uniform(.661,1.64)
        frond(m,Z*.028,L,u,q,q*rng.uniform(.344,.971),rng.choice([4,4,5]),rng,23,'fern',2)
    o=m.build('Bracken • cropped',foliage(),'Biosphere',at=(x,y,h))
    o.shape_key_add(name='Rest')
    k=o.shape_key_add(name='Bite')
    v=np.array(m.v);w=np.clip(v[:,2]/.5,0,1)**1.61
    v[:,0]-=.113*w;v[:,2]-=.108*w
    k.data.foreach_set('co',v.astype('f').ravel())
    for t,a in [(54.0,0),(55.69,.079),(56.364,.89),(56.686,.67),(57.09,.03),(57.29,.17),(57.65,.03),(58.24,.79),(58.673,.16),(59.066,0),(60.114,.8),(60.85,.16),(61.0,.02)]:key(k,'value',a,t)
def frog():
    c=V((-2.56,-22.91,.073))
    rng=Random(58)
    col=group('Frog • shallows',group('Animals'))
    g=Graph('Anuran • mottling','565838',.415)
    p=g.coord()
    n=g.noise(p,83.41,6,.591,.272)
    f=g.noise(p,646.,3,.57)
    spots=g.cells(p,154.,False)
    tone=g.mad(n,.693,g.mad(f,.452,-.071))
    x,y,z=g.split(p)
    top=g.ramp(tone,[(.239,'131712'),(.348,'323324'),(.51,'69622e'),(.682,'857940'),(.791,'ab864f')])
    color=g.mix(g.map(g.add(z,g.mul(n,.009)),.012,.004),top,'796340')
    band=g.map(g.mad(n,.733,g.mul(spots,.323)),.267,.412,.73,.0)
    color=g.mix(band,color,'251d16')
    color=g.mix(g.map(f,.287,.645,.76,.026),color,'29201d','MULTIPLY')
    g.bs(Base_Color=color,Normal=g.bump(f,.58,.00053,g.bump(spots,.641,.000286)),Coat_Weight=.252,Coat_Roughness=.243)
    mats=[g.done(),grain('Lateral fold',['373622','73643c','947e40'],24.,.366,22,.00071),plain('Anuran • eyes','100d07',.077,Coat_Weight=.84),
          grain('Anuran • flecked iris',['302315','a86824','e6c975'],8,.172,12,.00014),plain('Finger pads','867440',.34)]
    ctrl=obj('Night • anuran',None,col,at=c)
    ctrl['Animal']='Frog analogue';ctrl.empty_display_size=.018
    m=Mesh()
    profile=np.array([(-.037,.0005,.0007,.008),(-.031,.007,.006,.01),(-.018,.017,.011,.014),(0,.021,.016,.018),(.014,.019,.014,.022),(.025,.021,.012,.025),(.033,.018,.011,.025),(.045,.012,.008,.024),(.051,.004,.004,.023),(.052,.001,.001,.022)])
    curve=PchipInterpolator(profile[:,0],profile[:,1:])
    m.patch([[V((x,r*cos(a),z+h*sg(sin(a),.815))) for a in np.arange(44)*2*pi/44] for x in np.linspace(-.037,.052,67) for r,h,z in [curve(x)]],0,True,True)
    for s in [-1,1]:
        def v(x,y,z):return V((x,s*y,z))
        m.bulb(v(.028,.0139,.033),(.0094,.0094,.0087),0,19,16)
        eye=v(.031,.019,.034)
        m.bulb(eye,(.00592,.00587,.0061),3,22,15)
        m.bulb(eye+v(.00222,.00421,0),(.00449,.00192,.00245),2,19,12,Euler((0,0,-s*.491)).to_matrix())
        m.tube([eye+v(.0058*cos(a),.00141-.0031*cos(a),.005469*sin(a)) for a in np.linspace(-.052,3.2,29)],.00098,1,8)
        m.tube([v(x,y,z) for x,y,z in [(.051,.0021,.024),(.046,.011,.024),(.034,.01799,.023),(.025,.0212,.022),(.012,.018,.021)]],[.00008,.00032,.00038,.00046,.00012],2,5)
        m.tube([v(x,y,z) for x,y,z in [(.025,.016,.036),(.013,.016,.032),(.0,.015,.03),(-.019,.012,.021),(-.031,.004,.013)]],[.00077,.00098,.00091,.00048,.00013],1,8)
        m.bulb(v(.043,.00736,.0302),(.0012,.0009,.00084),2,9,6)
        m.tube([v(-.024,.011,.012),v(-.013,.019,.015),v(.002,.026,.012),v(.005,.028,.008),v(-.009,.026,.006),v(-.034,.019,.006)],[(.006,.006),(.012,.01),(.011,.009),(.006,.006),(.006,.006),(.004,.003)],0,16,up=Y)
        m.tube([v(-.033,.019,.006),v(-.036,.018,.005),v(-.016,.032,.0029)],[.0041,.0039,.0024],0,12)
        m.tube([v(.008,.014,.02),v(.008,.021,.017),v(.001,.028,.012),v(.014,.03,.008),v(.023,.031,.004)],[.0057,.0051,.0038,.00386,.00234],0,13)
        for i in range(4):
            k=i-1.5
            for x in [-.017,.022]:
                a=v(x,.031,.003);b=v(x+.007,.031+.0021*k,.0023);d=v(x+.013-.00168*abs(k),.031+.00465*k,.00146)
                m.tube([a,b,d],[.00122,.00083,.00052],4,7)
                m.bulb(d,(.00091,.00087,.00043),4,9,6)
        for i in range(173):
            x=rng.uniform(-.03,.0177);r,h,z=curve(x);phi=rng.uniform(.187,1.533)
            d=rng.uniform(.00021,.00089)
            m.bulb(v(x,r*cos(phi),z+h*sin(phi)),(d,d,d*.76),0,7,5)
    # Fuse the folds, cheeks, elbows and knees, preserving the separately
    # shaded corneas, digital pads and external markings in the original lofts.
    faceids=[i for i,idm in enumerate(m.ix) if idm==0]
    from scipy.ndimage import binary_fill_holes,gaussian_filter,binary_dilation
    from skimage.measure import marching_cubes
    vs=np.array(m.v)
    triangles=vs[np.array([(f[0],f[i],f[i+1]) for f in [m.f[k] for k in faceids] for i in range(1,len(f)-1)])]
    origin=vs.min(axis=0)-.004;cell=.00038
    occupied=np.zeros(np.ceil((vs.max(0)-origin+.004)/cell).astype('i'),bool)
    v0,v1,v2=np.moveaxis(triangles,1,0)
    for a in np.linspace(0,1,17):
        for b in np.linspace(0.,1.-a,17):
            pts=(v0*a+v1*b+v2*(1.-a-b)-origin)/cell
            occupied[tuple(pts.astype('i').T)]=True
    filled=binary_fill_holes(binary_dilation(occupied,iterations=2))
    density=gaussian_filter(filled.astype('f'),1.814)
    verts,faces,_,_=marching_cubes(density,.781,spacing=(cell,)*3)
    verts=verts+origin+cell*.5
    x,y,z=verts[faces].transpose(1,0,2)
    if np.einsum('ij,ij->',x,np.cross(y,z))<0:faces=faces[:,::-1]
    skin=make('Anuran • fused skin',verts,faces,mats[0],col)
    skin.parent=ctrl
    faceids=[i for i,idm in enumerate(m.ix) if idm!=0]
    ob=make('Anuran • eyes and folds',m.v,[m.f[i] for i in faceids],mats,col,[m.ix[i] for i in faceids]);ob.parent=skin
    # Male-like resonating sac and a subtle rise over the forelimbs, speculative.
    m=Mesh();m.bulb((0,0,0),(.015,.016,.0111),0,24,16)
    o=m.build('Vocal sac',[grain('Vocal sac • pale',['3f3422','856c3c','b7a36b'],5,.244,14,.00029)],col,at=(.029,0,.0183))
    o.parent=ctrl
    for f in range(frame(102.6),frame(106.6)):
        t=seconds(f);pulse=sum(exp(-((t-x)/.09)**2) for x in [103.317,103.576,104.44,104.703,104.958])
        key(o,'scale',(.74+.45*pulse,.73+.37*pulse,.491+.79*pulse),t)
        key(skin,'rotation_euler',(0.,-.023*pulse-.021*sin(8*t),.02),t)
    # The frog stands on an inundated log just above the water line.
    m=Mesh()
    m.tube([(-1.84,.11,-.34),(-.68,.07,-.128),(-.22,.02,-.095),(-.061,.0,-.091),(.093,0,-.09),(.34,.07,-.13),(.72,.23,-.26)],[.10,.123,.097,.092,.091,.082,.04],0,24,up=Y)
    for i in range(117):
        x=rng.uniform(-.29,.22);y=rng.choice([-1,1])*rng.uniform(.026,.081)
        z=math.sqrt(.09**2-y**2)-.09
        p=V((x,y,z-.0017))
        for j in range(5):
            d=V((rng.uniform(-.005,.005),rng.uniform(-.006,.004),rng.uniform(.002,.013)))
            blade(m,p,d,d.cross(Y).normalized(),.00034,4 if j else 5,7,.00088)
    m.build('Inundated log',foliage(),'Biosphere',at=c)
    for delta,E,color,l in [((-.214,.17,.31),.941,(.231,.437,1),.211),((.181,-.179,.164),.174,(.568,.763,1),.152)]:
        light=lamp('Starlight • wet bark',c+V(delta),c,0,color,l)
        for t,h in [(0,0),(102.7,0),(103,E),(105.64,E),(105.86,0)]:key(light.data,'energy',h,t)
    rim=lamp('Nocturne • silver edge',(-9.631,-19.04,4.446),(-7.62,-21.677,1.571),0,(.322,.521,1.),3.82)
    for t,e in [(101.,0),(103.,137),(110.,143),(111.,0)]:key(rim.data,'energy',e,t)
    def macro(t):
        aim=c+V((.009,.0,.023));camera=c+V((.271,-.487+.016*(t-103),.111))
        return camera,aim,109.,10.,-.014,(camera-(c+V((.031,-.019,.034)))).length
    def sleep(t):
        p=ramp(105.4,110.2,t)
        return (-3.29-.37*p,-27.72+.49*p,.709),(-7.19+.32*p,-21.63,1.255-.024*p),36.+.361*p,3.6,.006
    return {103:macro,105+15/24:sleep}
def build():
    bracken()
    return {**onplate(),**frog()}
