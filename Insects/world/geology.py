"""Time-lapse of a channel lag. A conceptual section, not an excavation plan.
Several serial caudals share a meshed implicit surface. Sizes in metres.
"""
from geometry import *
from project import *
from shading import *
from cinematography.lenses import lamp
from animals.surface import smin,fade,ga
from skimage.measure import marching_cubes
from scipy.ndimage import gaussian_filter,zoom
from random import Random
C=V((-56.,-110.,1.58))
COL='Geological time'
def vertebra():
    file=ROOT/'caches/caudal_fossil.npz'
    if not file.exists():
        dx=.0024
        x,y,z=np.ogrid[-.327:.317:dx,-.197:.536:dx,-.243:.243:dx]
        x=x.astype('f');y=y.astype('f');z=z.astype('f')
        def sph(cx,cy,cz,a,b,c,tilt=0):
            i=x-cx;j=y-cy;k=z-cz
            u=i*cos(tilt)+j*sin(tilt)
            v=j*cos(tilt)-i*sin(tilt)
            return (np.sqrt((u/a)**2+(v/b)**2+(k/c)**2)-1)*min(a,b,c)
        # Slightly cupped end plates and a waisted centrum.
        r=np.sqrt((y+.007)**2+(.97*z)**2)
        d=r-.092-.039*fade(.046,.138,abs(x))+.013*ga((x+.03)/.068)*ga((y-.017)/.032)
        d=np.maximum(d,np.maximum(-(x+.161)+.034*ga(r/.089),x-.14-.026*ga(r/.083)))
        d=smin(d,sph(-.035,.095,0,.092,.096,.111,-.46),.028)
        # Neural spine and paired zygapophyses.
        d=smin(d,sph(-.068,.283,0,.061,.232,.045,.337),.032)
        d=smin(d,sph(-.124,.459,0,.048,.064,.057,.32),.019)
        for s in [-1,1]:
            k=z*s
            d=smin(d,sph(.067,.18,s*.057,.139,.027,.029,.438),.011)
            d=smin(d,sph(-.124,.223,s*.062,.065,.034,.031,.01),.019)
            d=smin(d,sph(-.044,.062,s*.137,.065,.041,.086,-.086),.026)
            d=smin(d,sph(-.033,.246,s*.037,.027,.141,.021,.12),.018)
            d=smin(d,sph(.004,.031,s*.058,.095,.111,.024,.671),.009)
        d=np.maximum(d,.028-np.sqrt(((y-.119-.038*x)*1.07)**2+z**2))
        # Local ridges and partial compression by the sediment.
        d+=.0013*np.sin(x*179+y*77+z*124)*np.sin(x*32-y*166+z*120)
        d+=.00287*np.sin(x*65-y*43+z*31)*np.sin(y*87+z*78+x*21)
        v,f,_,_=marching_cubes(d,0,spacing=(dx,)*3,gradient_direction='ascent')
        v=v+[-.327,-.197,-.243]
        v[:,2]*=.79
        a,b,c=v[f].transpose(1,0,2)
        if np.einsum('ij,ij->',a,np.cross(b,c))<0:f=f[:,::-1]
        np.savez(file,v=v.astype('f'),f=f)
    d=np.load(file)
    return d['v'],d['f']
def material(fossil):
    g=Graph('Permineralisation • fractures' if fossil else 'Cross beds • sandstone','755138')
    p=g.coord()
    x,y,z=g.split(p)
    s=g.noise(p,7.8 if fossil else 4.061,6,.693,.48)
    fines=g.noise(p,156,4,.671,.14)
    grit=g.noise(p,1336,3,.623)
    v=g.vm('ADD',p,g.scale(g.noise(p,22.,6,.644,.134,True),.013))
    w=g.vm('MULTIPLY',v,(1.83,1.,.75) if fossil else (.413,.6,1.29))
    crack=g.cells(w,8.7 if fossil else 2.34)
    cells=g.cells(g.vm('MULTIPLY',v,(.91,1.43,1)),38.74)
    b=g.map(g.mul(cells,g.mad(s,1.,-.1)),.001,.009,.34,1.)
    w0=g.mul(crack,g.mad(fines,1.53,.593))
    edge=g.map(w0,.002,.022,.105,1)
    pits=g.cells(p,422.,False)
    speckle=g.map(pits,.211,.071,1.,.333)
    groove=g.mul(edge,g.mul(b,speckle))
    layer=g.op('SINE',g.mad(z,63.4,g.mad(y,1.13,g.mad(s,3.17,g.mad(g.noise(p,.47,4,.67),27.,g.mul(x,.59))))))
    value=g.mad(s,.61,g.mad(fines,.482,g.mad(grit,.274,-.18)))
    if fossil:
        ring=g.noise(g.vm('MULTIPLY',p,(.151,1.,1.)),73.,4,.58)
        value=g.mad(ring,.33,g.mad(value,.837,-.092))
        color=g.ramp(value,[(.18,'130f0b'),(.35,'302119'),(.47,'53382a'),(.61,'825c3d'),(.71,'9c795a'),(.82,'dbb790')])
        mineral=g.map(g.add(g.mul(crack,3.5),s),.39,.315)
        color=g.mix(mineral,color,'d4b68d')
        weather=g.val(1,'Mineral replacement')
        for t,q in [(0,1),(7,1),(7.78,0),(112,0),(114.08,1),(120,1)]:
            key(weather,'default_value',q,t)
        color=g.mix(weather,g.mix(.63,'d0ba89',color),color)
        h=g.mad(ring,.19,g.mad(fines,.23,g.mul(s,.52)))
    else:
        value=g.mad(layer,.014,value)
        color=g.ramp(value,[(.21,'623d29'),(.38,'9a6747'),(.508,'bd8862'),(.65,'d5a77b'),(.79,'eed5aa')])
        h=g.mad(s,.58,g.mad(layer,.013,g.mul(fines,.58)))
    color=g.mix(.811 if fossil else .147,color,groove,'MULTIPLY')
    n0=g.bump(h,.76,.004 if fossil else .026)
    n1=g.bump(groove,.77 if fossil else .25,.0025,n0)
    n=g.bump(grit,.81,.00089,n1)
    g.bs(Normal=n,Base_Color=color,Roughness=g.mad(grit,.416,.297 if fossil else .522),Specular_IOR_Level=.32)
    return g.done()
def timeline():
    from cinematography.track import path,prelude
    # Globe coordinates throughout. Coarser bedding descends into the eroded reach.
    def a(x,y,z):return C+V((x,y,z))
    guide=[
      (0,a(-.277,-.231,.166),a(-.12,-.031,.082),78.,19.,-.126),
      (2.6,a(-.129,-.317,.206),a(-.044,.028,.068),74.,17.,-.072),
      (4.58,a(.106,-.475,.418),a(.009,.061,.049),61.,14.,.009),
      (6.,a(.221,-.686,.859),a(.039,.11,.03),53.,9.,.063),
      (6.87,a(.28,-1.197,1.39),a(.051,.18,.022),43.,8.,.062),
      (7.68,a(.15,-2.478,2.336),a(-.06,.661,.419),33.,8.,.049),
      (8.53,a(-1.52,-6.763,5.636),a(.24,3.12,.986),28.,9.,.026),
      (9.69,a(-5.11,-12.11,18.63),a(2.95,19.57,.2),24.,9.,.003),
      (10.74,a(-4.36,-10.291,34.98),a(16.47,54.1,4.44),27.,9.,-.012),
      (11.54,a(-1.97,-8.19,41.15),a(79.42,221.4,44.57),29.3,8.,-.009),
      (12,*prelude(12))]
    cam=path(guide)
    def out(t):
        # Passage back through the same coordinates comes to rest on the same bone.
        f=min(1.,max(0.,(t-110)/7))
        u=12.-5.986*(.14*f+.86*smooth(f))
        eye,target,fl,stop,roll=cam(u)
        if t>117:
            eye=eye.lerp(cam(6.014)[0],.91)
        return eye,target,fl,stop,roll
    return {0:cam,6:cam,110:out,117:out}
def sediment():
    rng=Random(31415)
    nr=np.random.default_rng(51724)
    root=obj('Datum • channel lag',None,COL,C)
    for t,z in [(0,0),(7.87,0),(9.12,-.26),(9.87,-3.739),(111.04,-3.739),(112.49,-.16),(113.,0),(120,0)]:
        key(root,'location',C+Z*z,t)
    v,f=vertebra()
    foss=material(True);stone=material(False)
    focus=make('Caudal • exposed centrum',v,f,foss,COL)
    focus.parent=root
    focus.rotation_euler=(.009,-.058,.074)
    for i in [-2,-1,1,2]:
        ob=copy(focus,(i*.328,.058*i-.022*i*i,-.038+(.009*i)),COL,'Caudal • serial',1.-.063*i,.162-.147*i)
        ob.rotation_euler[0]=rng.uniform(-.387,.131)
        ob.rotation_euler[1]=rng.uniform(-.186,.119)
        ob.parent=root
    m=Mesh()
    for j in range(4):
        x0=(j-1.5)*.49
        a=[V((x0+.57*cos(t+.7),-.367-.58*sin(t+.7)-.17*j,.034*cos(t*3.71)-.034)) for t in np.linspace(-.7,.718+(.23 if j==0 else 0),34)]
        m.tube(a,[.03+.017*(1-k/33)**6 for k in range(34)],0,18,tall=.62)
    m.build('Rib fragments',[foss],COL).parent=root
    n=519
    x,y=np.meshgrid(np.linspace(-2.54,2.54,n),np.linspace(-2.54,2.54,n),indexing='ij')
    z=.018+.038*np.sin(x*4.2-y*3.32)+.063*np.sin(y*2.68+.091*x)
    for M in [16,32,64,128,256,512]:
        z+=zoom(nr.normal(size=(M,M)),n/M,order=2)*(.057*(16/M)**.86)
    z=z*(.32+.68*fade(.17,.81,np.sqrt(x*x+y*y)))-.016
    z-=.37*fade(1.88,2.47,np.maximum(abs(x),abs(y)))
    z-=.119*ga((x+.24)/.46)*ga((y-.093)/.369)
    z+=.078*ga((x+.13)/.844)*ga((y-.073)/.331)
    verts=np.column_stack((x.ravel(),y.ravel(),z.ravel()))
    surf=make('Exhumation • granular bed',verts,quads(n,n),stone,COL);surf.parent=root
    # The 5 m high-resolution patch fades into a broad, irregular alluvial lens.
    # Its base stays below the channel floor around the entire perimeter.
    from world.land import riverxy,span
    xg,yg=np.meshgrid(span([(-77,.64),(-29,.129),(24,.329),(86,.647),(167,0)]),
                      span([(-91,.641),(-28,.171),(42,.341),(126,0)]),indexing='ij')
    # A bar occupying the actual palaeochannel, keyed to its centre line.
    # The incised trough is exposed longitudinally as the reach reopens.
    cx,w=riverxy(xg+C.x,yg+C.y)
    dx=(xg+C.x-cx)
    r=np.abs(dx)/w
    dist=np.sqrt((xg*.716)**2+yg**2)
    surface=np.zeros_like(xg)
    shape=xg.shape
    for N in [19,33,72,141,281,564]:
        a=nr.normal(size=(N,N))
        surface+=zoom(a,(shape[0]/N,shape[1]/N),order=2)*(.213*(19/N)**.87)
    beds=.058*np.tanh(2.43*np.sin(.811*dx+.568*yg+surface*8.86+.939*np.sin(.411*xg-.263*yg)))
    silt=.801*surface+.053*np.sin(.317*xg-1.364*yg+surface*7.)
    cut=(.69+.21*np.cos(.271*yg+surface))*ga((dx-.893*np.sin(yg*.201)+1.85)/6.448)
    # Keep the close shot and embedded grains in the same survey coordinates.
    lens=-.213+.041*np.sin(1.416*xg+yg*2.16)-.032*np.cos(.57*yg-xg)
    fill=-.183-.064*r+silt+beds-cut-.674*fade(1.,43.,yg)+.061*np.sign(dx)
    zg=lens+fade(2.,9.,dist)*(fill-lens)
    zg-=4.371*fade(1.085,2.79,r)+5.67*fade(72.,90.,abs(yg))
    xyz=np.column_stack((xg.ravel(),yg.ravel(),zg.ravel()))
    talus=make('Channel fill • slope',xyz,quads(*xg.shape),stone,COL);talus.parent=root
    chips=Mesh()
    for j in range(5108):
        a=rng.uniform(-1.43,1.43);b=rng.uniform(-1.26,1.26)
        if j>2480:a*=.39;b*=.389
        r=.00063+rng.random()**5*.021
        if j>2480:r*=.22
        h=z[round((a/5.08+.5)*(n-1)),round((b/5.08+.5)*(n-1))]
        start=len(chips.v)
        chips.bulb((a,b,h),(r*1.21,r*.89,r*.61),rng.choice([0,1,1,2]),6,4,e=.61)
        for i in range(start,len(chips.v)):
            chips.v[i]=V(chips.v[i])+V((rng.uniform(-.26,.26),rng.uniform(-.25,.26),rng.uniform(-.29,.27)))*r
    chips.build('Scree • quartz and chert',[stone,plain('Silica grains','dfc79a',.42),plain('Chert grains','673b23')],COL,False).parent=root
    # Successive fluvial beds are exposed along a moving erosion front. Use
    # nonuniform transverse spacing to spend the detail at the study section.
    for i in range(7):
        mag=1.29**i
        X0=np.concatenate([np.linspace(-96,-8,54,endpoint=False),np.linspace(-8,8,431,endpoint=False),np.linspace(8,96,54)])
        T=np.concatenate([np.linspace(-1,0,12,endpoint=False),np.linspace(0,1,24,endpoint=False),
            np.linspace(1,5,24,endpoint=False),np.linspace(5,27,24,endpoint=False),np.linspace(27,94,16)])
        x,u=np.meshgrid(X0,T,indexing='ij')
        shift=(.099*np.sin(2.18*x/mag+i)+.036*np.sin(5.22*x/mag+4.16*i)
               +.113*np.sin(.516*x/mag+.9*i)+.012*np.cos(18.6*x))*mag
        y=shift+mag*(.299*u+.382*np.maximum(.0,u)**1.386)+.835*np.sin(.35*x+.17*i)*fade(1.4,9.5,np.abs(x))
        irregular=.021*np.sin(8.4*x-5.62*y+i)+.017*np.sin(17.08*x+14.*y)+.004*np.sin(54.*x-38*y)
        z=-.409*mag*fade(.771,-.317,u)-5.41*mag*fade(.133,-.97,u)
        z+=irregular*mag**.67+mag*(.082*np.sin(x*.663+y*1.79+i)+.044*np.sin(2.06*x-2.71*y))
        z-=9.*fade(29.,87.,u)
        bed=make('Sandstone stratum • '+str(i+1),np.column_stack((x.ravel(),y.ravel(),z.ravel())),quads(len(X0),len(T)),stone,COL)
        bed.parent=root
        for f in list(range(6*24,10*24+1,2))+list(range(110*24,117*24+1,2)):
            t=f/24
            u=t if t<11 else 12.-5.986*(.14*(t-110)/7+.86*smooth((t-110)/7))
            settle=ramp(6.48+.172*i,7.19+.261*i,u)
            retreat=ramp(9.71-.013*i,8.891+.023*i,u)
            h=(-1.68*mag)+(1.68*mag+.216+.431*i)*settle*retreat
            landward=-.61+.139*i+.081*i*i+max(.0,u-7.16)**3*(.827+.372*i)
            key(bed,'location',(0.,landward,h),t)
    # Real geometry subsides below the channel. Disable the buried shells after they settle.
    for ob in root.children:
        for t,h in [(0,False),(10.22,False),(10.32,True),(110.42,True),(110.58,False)]:key(ob,'hide_render',h,t)
    # River occupants are masked as the channel fills at a distance.
    for o in group('Animals').all_objects:
        if o.type!='MESH' or (o.animation_data and o.animation_data.action):continue
        for t,h in [(0,True),(10.14,False),(111.68,False),(111.734,True)]:key(o,'hide_render',h,t)
    # Animate the measured plant growth attribute at the individual GN instancers.
    for o in group('Biosphere').objects:
        if o.get('category')!='plants':continue
        tr=o.modifiers[0].node_group
        nod=next(n for n in tr.nodes if n.bl_idname=='GeometryNodeInstanceOnPoints')
        inp=nod.inputs['Scale']
        src=inp.links[0].from_socket
        gain=tr.nodes.new('ShaderNodeMath');gain.operation='MULTIPLY';gain.label='Vegetation succession'
        gain.location=(-3,-457)
        tr.links.new(src,gain.inputs[0]);tr.links.new(gain.outputs[0],inp)
        delay=0 if 'Canopy' in o.name else -.417
        for t,a in [(0,.0001),(9.443+delay,.0001),(11.91+delay,1.),(110.08+delay,1.),(112.441+delay,.0001),(120,.0001)]:
            key(gain.inputs[1],'default_value',a,t)
    river=bpy.data.objects['The ford • water table']
    for t,h in [(0,-4.3),(9.098,-4.3),(10.978,0.),(110.546,0.),(112.4,-4.3),(120,-4.3)]:
        key(river,'location',Z*h,t)
    sun=lamp('Utah • raking light',C+V((-1.74,-1.16,1.04)),C,0,(1.,.762,.49),.536)
    for t,h in [(0,84),(6,84),(7.033,0),(115.33,0),(116.45,84),(120,84)]:
        key(sun.data,'energy',h,t)
    return timeline()
