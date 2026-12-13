"""Moisture-weighted stands and multiscale ground cover in Geometry Nodes."""
from world.flora import *
from world.land import land,bank,ground,fall,f01
from scipy.spatial import cKDTree
def library(name):
    return bpy.data.collections.new(name+' • growth forms')
def arrange(name,lib,pts,scales,angles,indices,kind='plants',wind=0.):
    if not len(pts):return
    o=make(name,np.asarray(pts),[],None,'Biosphere' if kind=='plants' else 'Basin')
    o['population']=len(pts)
    o['category']=kind
    attrib(o.data,'Growth',scales)
    attrib(o.data,'Phyllotaxis',angles)
    attrib(o.data,'Form',indices)
    m=o.modifiers.new('Natural selection','NODES')
    tree=bpy.data.node_groups.new(name+' • distribution','GeometryNodeTree')
    m.node_group=tree
    for way in ['INPUT','OUTPUT']:tree.interface.new_socket(name='Geometry',in_out=way,socket_type='NodeSocketGeometry')
    def node(t,x,y):
        n=tree.nodes.new(t);n.location=(x,y);return n
    link=tree.links.new
    def attr(label,x,y):
        a=node('GeometryNodeInputNamedAttribute',x,y)
        a.data_type='FLOAT';a.inputs['Name'].default_value=label
        return next(i for i in a.outputs if i.type=='VALUE')
    a=node('NodeGroupInput',-89,340);b=node('NodeGroupOutput',480,270)
    libnode=node('GeometryNodeCollectionInfo',-236,207)
    libnode.inputs['Collection'].default_value=lib
    libnode.inputs['Separate Children'].default_value=True
    libnode.inputs['Reset Children'].default_value=True
    inst=node('GeometryNodeInstanceOnPoints',179,300)
    link(a.outputs[0],inst.inputs['Points'])
    link(libnode.outputs[0],inst.inputs['Instance'])
    inst.inputs['Pick Instance'].default_value=True
    link(attr('Form',-236,-3),inst.inputs['Instance Index'])
    rot=node('ShaderNodeCombineXYZ',-154,-178)
    link(attr('Phyllotaxis',-411,-229),rot.inputs[2])
    if wind:
        # A travelling gust. Vary its phase spatially across the entire stand.
        position=node('GeometryNodeInputPosition',-1477,0)
        dot=node('ShaderNodeVectorMath',-1255,0);dot.operation='DOT_PRODUCT'
        link(position.outputs[0],dot.inputs[0])
        dot.inputs[1].default_value=(.205,.098,.42)
        time=node('GeometryNodeInputSceneTime',-1421,-284)
        phase=node('ShaderNodeMath',-1029,-101);phase.operation='MULTIPLY_ADD'
        link(time.outputs['Seconds'],phase.inputs[0]);phase.inputs[1].default_value=-1.46
        link(dot.outputs['Value'],phase.inputs[2])
        wave=node('ShaderNodeMath',-832,-182);wave.operation='SINE'
        link(phase.outputs[0],wave.inputs[0])
        wobble=node('ShaderNodeMath',-636,-89);wobble.operation='MULTIPLY_ADD'
        link(wave.outputs[0],wobble.inputs[0])
        for t,q in [(0,.11),(68,.15),(73,.32),(77,1),(80,.81),(86,.86),(90,.36),(100,.09),(120,.06)]:
            key(wobble.inputs[1],'default_value',wind*q,t)
            key(wobble.inputs[2],'default_value',wind*q*.89,t)
        link(wobble.outputs[0],rot.inputs[1])
    link(rot.outputs[0],inst.inputs['Rotation'])
    link(attr('Growth',-198,-396),inst.inputs['Scale'])
    link(inst.outputs[0],b.inputs[0])
    return o
def put(name,lib,xy,z,rng,sizes,kind='plants',wind=0):
    n=len(xy)
    # Preserve the original recruitment sample. Move roots onto local bars
    # after selection so that an edit at a bend cannot perturb the ford.
    if not name.startswith(('Riffles','Bar margins')):
        from world.land import erosion
        x,y=xy.T
        h0,d0=land(x,y,erosion(),bars=False)
        near=(abs(y)>21.)&(abs(d0)<18.)
        if np.any(near):
            z=z.copy()
            z[near]+=land(x[near],y[near],erosion())[0]-h0[near]
    pts=np.column_stack((xy,z))
    return arrange(name,lib,pts,sizes,rng.uniform(0,2*pi,n),rng.integers(0,len(lib.objects),n),kind,wind)
def stone(seed,col):
    rng=Random(seed)
    m=Mesh()
    n=7+seed%5
    radius=rng.uniform(.58,1.42)
    height=rng.uniform(.37,.78)
    m.bulb((0,0,-.087),(1.,radius,height),0,n,6,e=rng.uniform(.67,.94))
    m.v=[tuple(V(pt)*rng.uniform(.82,1.142)) for pt in m.v]
    colors=[['352824','705745','a6977e'],['594234','987956','c69f78'],['181515','3a3331','685d53'],['4a4437','6a604e','9d8a68']]
    return m.build('Gravel • '+str(seed),[grain('Gravel '+str(seed%4),colors[seed%4],4.,.58,6,.007,True)],col)
def litter(seed,col):
    rng=Random(seed)
    m=Mesh()
    for j in range(16):
        pos=V((rng.uniform(-.26,.26),rng.uniform(-.28,.28),rng.uniform(-.008,.012)))
        t=rng.uniform(-pi,pi); u=V((cos(t),sin(t),.07))
        if j%5==0:
            m.tube([pos,pos+u*.124+Z*.007,pos+u*.24],[.006,.005,.003],0,5)
        else:blade(m,pos,u*rng.uniform(.091,.189),Z.cross(u),rng.uniform(.005,.028),3,3,.016)
    return m.build('Windfall • '+str(seed),foliage(),col)
def clearance(a,r=0.):
    x,y=a.T
    ok=~((x>28-r)&(x<55+r)&(abs(y-12)<1.2+r))
    ok&=~((x>-25-r)&(x<-2+r)&(abs(y+21.5)<1.3+r))
    ok&=~((x>-41-r)&(x<-7+r)&(abs(y-17.5)<1.31+r))
    # Narrow gap left by the fallen bole.
    ok&=~((x>-16-r)&(x<-9+r)&(abs(y+5.2)<1.+r))
    return ok
def heights(xy,cache,bars=False):
    x,y=xy.T
    return land(x,y,cache,bars=bars)
def spiral(rng,n,bounds):
    return rng.uniform(bounds[0],bounds[1],(n,2))
def plant(cache,bench=False):
    rng=np.random.default_rng(123717)
    def mask(a):
        x,y=a.T
        dist=np.sqrt(x*x+y*y)
        cover=(np.cos(.161*y-.097*x)+np.sin(.131*x+.088*y)+.42*np.sin(.265*y+.327*x))/2.42
        return x,y,dist,cover
    # Gallery trees and upland stands. Tiered prototypes, irregular gap dynamics.
    tiers=[(0,331,[-65,-62],[69,62],5,1),(1,2250,[-234,-204],[225,235],6,1),(2,61154,[-1402,-1475],[1401,1503],7,1)]
    clusters=[]
    for level,n,low,high,count,_ in tiers:
        if bench and level==2:continue
        lib=library('Araucarian canopy '+str(level))
        for i in range(count):evergreen(173+level*10+i,level,lib)
        a=spiral(rng,n,[low,high]);x,y,dist,cover=mask(a)
        h,d=heights(a,cache)
        if level==0:
            ok=(dist<57)&(d>5.1)&(rng.random(n)<(.50+.71*cover))
            ok&=(np.abs(y)>13.)|(x<-42)|(x>49)
            ok&=~((x<42)&(x>27)&(abs(y-13)<5))
            a=a[ok & clearance(a,1.67)]
            # A windfall opens the west bank on the approach to the ford.
            cut=(a[:,0]>-18.5)&(a[:,0]<-1.5)&(a[:,1]<-10)&(a[:,1]>-32)
            a[cut,0]-=23.
            a=np.vstack((a,[[-21.3,3.62],[-17.1,3.91],[-13.15,3.88],[-3.48,7.45],[-24.,-7.6],[-32.5,8.6],[27.,-10.3],[31.,3.2],[31.,14.9],[-46,3.6]]))
            clusters.append(a)
            sizes=rng.uniform(.57,1.42,len(a))
            sizes[-10:]=[.57,.71,.79,.59,.83,.94,.89,1.13,1.08,1.1]
            h,d=heights(a,cache)
        else:
            occ=rng.random(n)
            patch=.47*np.cos(.023*y-.014*x)+.33*np.sin(.022*x+.014*y)+.37*cover
            ok=(d>5)&(dist>(57 if level==1 else 219))&(h>-.19)&(h<98)
            ok&=(occ<(.49+.86*patch+.17*np.exp(-((d-21)/33)**2)))
            if bench:ok&=(abs(x)<79)&(abs(y)<85)
            a=a[ok];h=h[ok]
            sizes=rng.uniform(.51,1.73,len(a))
            if level==2: sizes*=1.32
        if level==2:
            # Smaller trees and shrubs filling out the catchment and breaking the skyline.
            sizes*=np.where(h>18,.61,.885)
        put(['Canopy • near bank','Canopy • gallery forest','Canopy • distance'][level],lib,a,h-.115,rng,sizes,wind=[.011,.016,0][level])
    can=cKDTree(clusters[0])
    specs=[
        ('tree fern',138,64,3,1,.71,1.36),
        ('cycad',1220,65,5,1,.36,1.16),
        ('fern',14772,53,7,1,.34,1.76),
        ('fern',22350 if not bench else 14651,114,6,0,.76,2.23),
        ('rush',1802,67,3,1,.37,1.48)]
    for i,(mode,n,span,cnt,lod,mn,mx) in enumerate(specs):
        lib=library('Patch '+str(i))
        for j in range(cnt):rosette(241+j+11*i,mode,lib,lod)
        a=spiral(rng,n,[[-span,-span],[span,span]])
        x,y,dist,cover=mask(a); h,d=heights(a,cache)
        shade=np.exp(-can.query(a)[0]**2/56)
        moisture=np.exp(-np.maximum(0,d)/26)
        ok=(d>.64)&(h>.02)&(h<3.4)
        lanes=np.min(np.abs(y[:,None]-np.array([-.1,5.51,10.6,-8.9])[None,:]),axis=1)
        openway=(lanes<1.43)&(x<11)
        if mode=='tree fern':
            ok&=(d>2.56)&(abs(y)>11.7)&(rng.random(n)<.27+.33*cover+.24*shade)
        elif mode=='cycad':
            # Low growth in the bed of an abandoned runnel below Cinder.
            ok&=(d>2.01)&(abs(y)>2.84)&(rng.random(n)<.4+.49*cover)
            ok&=~((x>-24)&(x<-12)&(y<0)&(y>-12.))
        elif mode=='rush':
            ok&=(d<2.42)&(rng.random(n)<.62+.46*cover)
        else:
            if lod==0:ok&=(dist>44)
            ok&=rng.random(n)<.27+.28*moisture+.55*shade+.42*cover
        ok&=~openway
        ok&=~((abs(x+12.5)<1.2)&(abs(y+5.2)<1.2))
        if mode in ['cycad','tree fern']:ok&=clearance(a,.59)
        ok&=~((abs(x+20)<1.52)&(y<0)&(y>-3.3))
        if bench:ok&=(abs(x)<78)&(abs(y)<84)
        a=a[ok];h=h[ok]
        sizes=rng.uniform(mn,mx,len(a))
        if mode=='cycad':sizes*=np.where((a[:,0]>-14)&(a[:,0]<-6)&(a[:,1]<-24)&(a[:,1]>-32),.194,1.)
        put('Understorey • '+mode+str(i),lib,a,h-.016,rng,sizes,wind=.084 if lod else .038)
    # Local bankside density. Rosettes and horsetail clumps local to the camera path.
    lib=library('Bracken • bank')
    for i in range(5):rosette(681+i,'fern',lib,1)
    a=spiral(rng,3002,[[-35,-15],[2,15]])
    h,d=heights(a,cache)
    x,y=a.T
    edge=abs(y-.28*np.sin(x*.18))
    ok=(d>.19)&(edge>.91)&((abs(y+9)>1.1)&(abs(y-5.75)>1.1)&(abs(y-10.62)>1.1))
    ok&=~((abs(x+20)<1.12)&(y<0)&(y>-2.4))
    ok&=~((abs(x+20)<1.52)&(y<0)&(y>-3.3))
    ok&=~((abs(x+12.5)<1.2)&(abs(y+5.2)<1.2))
    size=rng.uniform(.24,1.28,len(a))*np.minimum(1.,edge*.37)
    put('Shoreline • pinnae',lib,a[ok],h[ok]-.015,rng,size[ok],wind=.12)
    lib=library('Alluvial fragments')
    for i in range(9):stone(120+i,lib)
    a=spiral(rng,8004,[[-46,-39],[48,32]])
    h,d=heights(a,cache)
    size=.012+rng.random(len(h))**6*.19
    size*=np.where(np.abs(a[:,1])<1.,.29,1.)
    size*=np.where((abs(a[:,0]+12.5)<.84)&(abs(a[:,1]+5.2)<.73),.072,1.)
    put('Alluvium • gravel and cobbles',lib,a,h,rng,size,'fragments')
    a=spiral(rng,2797,[[-22.11,-2.23],[-18.8,1.36]])
    h,d=heights(a,cache)
    put('Alluvium • grit',lib,a,h-.001,rng,rng.uniform(.0016,.017,len(h)),'fragments')
    lib=library('Duff')
    for i in range(6):litter(913+i,lib)
    a=spiral(rng,3725,[[-35,-23],[2,18]])
    h,d=heights(a,cache);ok=(d>1.)&~((abs(a[:,0]+12.5)<.54)&(abs(a[:,1]+5.2)<.35))
    put('Channel litter',lib,a[ok],h[ok]+.004,rng,rng.uniform(.35,1.21,len(h))[ok],'litter')
    if not bench:bars(cache)
    print('Stand counts',[(o.name,o.get('population')) for o in bpy.context.scene.objects if o.get('population')],flush=True)


def bars(cache):
    from world.land import riverxy
    rng=np.random.default_rng(519135)
    # Uneven pioneer colonies run parallel to the waterline. Exclude the
    # impact pool, walk lanes and both paths of the observing cameras.
    count=1471
    y=rng.uniform(-186.,213.,count)
    side=rng.choice([-1.,1.],count)
    cx,w=riverxy(None,y[:,None])
    x=cx[:,0]+side*(w[:,0]+rng.normal(1.,2.7,count))
    a=np.stack([x,y],axis=1)
    points=[];stonepoints=[]
    for i in range(len(a)):
        x,y=a[i]
        if abs(y)<25.7 or (x<36 and x>23 and y<45):continue
        live=np.sin(x*.31+.191*y)+.843*np.cos(y*.322-.31*x)
        if live>.117 and rng.random()<.51:
            b=np.array([x,y])+rng.normal(0,[.84,1.04],(rng.integers(7,23),2))
            points.append(b)
        if live<.014:
            b=np.array([x,y])+rng.normal(0,[1.431,1.819],(rng.integers(9,31),2))
            stonepoints.append(b)
    lib=library('Early succession')
    for j in range(6):rosette(1012+j,'rush' if j<3 else 'fern',lib,0)
    a=np.concatenate(points)
    h,d=heights(a,cache,True)
    z=h+.0004*a[:,1]
    ok=(z>-.093)&(z<.44)&(d<3.51)&(np.abs(a[:,1])>23)
    a=a[ok];h=h[ok]
    put('Riffles • horsetail and fern clumps',lib,a,h-.041,rng,rng.uniform(.51,1.69,len(a)),wind=.081)
    lib=library('Point bars')
    for j in range(7):stone(160+j,lib)
    a=np.concatenate(stonepoints)
    h,d=heights(a,cache,True);z=h+.0004*a[:,1]
    ok=(z>-.341)&(z<.362)&(d<3.51)&(np.abs(a[:,1])>23)
    a=a[ok];h=h[ok]
    put('Bar margins • lag gravel',lib,a,h-.012,rng,rng.uniform(.38,.962,len(a))**5*.243+.014,'fragments')
