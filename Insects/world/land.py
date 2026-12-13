"""Variable-resolution alluvium, eroded uplands and time-dependent track casts."""
from project import *
from geometry import *
from shading import *
from world.hydrology import *
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
import numpy as np
from functools import lru_cache
def f01(x):
    a=np.clip(x,0,1)
    return a*a*(3-2*a)
@lru_cache(maxsize=2)
def erosion(seed=2831,n=801):
    file=ROOT/'caches'/f'catchment_{seed}.npz'
    if file.exists():return np.load(file)['z']
    rng=np.random.default_rng(seed)
    x,y=np.meshgrid(np.linspace(-2000,2000,n),np.linspace(-2000,2000,n),indexing='ij')
    h=np.zeros_like(x)
    for m in (7,14,29,58,125,301,567):
        h+=zoom(rng.normal(size=(m,m)),n/m,order=3)*(7/m)**.92
    level=46+41*h+.043*abs(x)+.016*abs(y)
    # Resistant benches in distant, inclined sediments.
    z=np.maximum(level+6.7*np.tanh(4*np.sin(.137*level+.006*x)),1)
    water=np.zeros_like(z);load=np.zeros_like(z)
    for it in range(38):
        water+=.037
        total=z+water
        dirs=((0,-1),(1,-1),(0,1),(1,1))
        slopes=[np.maximum(0,total-np.roll(total,k,axis=i)) for i,k in dirs]
        slope=sum(slopes)
        outflow=np.minimum(slope*.28,water*.63)
        capacity=outflow*np.minimum(1.,.165*slope)
        exchange=(capacity-load)*.215
        z-=exchange;load+=exchange
        for m in [water,load]:
            export=m*outflow/(slope*water+1e-7)
            m+=sum(np.roll(export*d,-k,axis=i)-export*d for d,(i,k) in zip(slopes,dirs))
        water*=.67
        if it%3==0:
            delta=np.maximum(0,slope-3.4)*.036
            z+=sum(np.roll(delta*d/(slope+1e-6),-k,axis=i) for d,(i,k) in zip(slopes,dirs))-delta
    z+=load
    z=gaussian_filter(z,.61).astype('f')
    np.savez_compressed(file,z=z)
    return z
def riverxy(x,y):
    cx=11.8+2.41*np.sin(y*.044)+82*np.sin(y*.012)*(1-np.exp(-(y/95)**2))+225*np.sin(y*.0052)*(1-np.exp(-(y/335)**2))
    w=11.8+1.23*np.sin(.039*y)+3.9*np.sin(.019*y)**2+11*(1-np.exp(-(y/190)**2))
    return cx,w
def margin_distance(x,y):
    cx,w=riverxy(x,y)
    d=abs(x-cx)-w
    # Inner bends hold bars on the flood side. Cut banks are irregular.
    # Keep the surveyed ford and the banks under the tracked animals fixed.
    freedom=f01((np.abs(y)-21.)/15.)*f01((17.-np.abs(d))/11.)
    sheet=1.56*np.sin(y*.242-x*.198)+.69*np.sin(x*.72+.481*y)
    fingers=.287*np.cos(1.28*y+.816*x)+.173*np.sin(3.12*y-.41*x)
    indents=.66*np.cos(y*.337+x*.816)+.37*np.sin(y*.77+x*.32)
    lee=np.maximum(0,np.cos(.087*y+.33*np.sign(x-cx)))**2
    return d+freedom*(sheet+fingers+indents+2.91*lee)
def land(x,y,landform,*,bars=True):
    cx,w=riverxy(x,y)
    d=margin_distance(x,y) if bars else abs(x-cx)-w
    s=np.maximum(0,d);u=np.minimum(0,d)
    rough=f01(s/111)
    z=-.0004*y
    fines=.023*np.sin(x*.641+y*.72)+.035*np.cos(x*.413-y*.181)+.062*np.sin(x*.214+y*.421)
    undulation=.34*np.sin(.109*x)*np.cos(y*.065)+.56*np.sin(.074*y+.066*x)
    h=z+.214*(1-np.exp(-s*.45))+.015*s+f01(s/3)*fines+rough*undulation
    bed=z+(-1.275-.246*np.sin(.042*y))*f01(-u/7)-.092*(1-np.exp(.88*u))
    bed+=f01(-u/4)*(.063*np.sin(x*1.32+y*.46)+.051*np.cos(x*.86-y*.92))
    height=np.where(d<=0,bed,h)
    # Reworked lenticular bars, a shallow chute at their backs.
    for y0,hand,span0,x0,width,lift in [(55,1,15.4,4.31,4.63,.27),(-62,-1,14.,3.615,4.38,.31),(109,-1,19,6.2,6.49,.40),(-152,1,26.,7.4,7.13,.53)] if bars else []:
        live=np.abs(y-y0)<span0*1.16
        if not np.any(live):continue
        z0=z[live];x1=x[live];y1=y[live]
        v=(y1-y0)/span0
        u=(hand*(x1-cx[live])-w[live]+x0+.71*np.sin(4.1*v)+v*.62)/width
        radius=u*u*(1.24+.43*v)+v*v
        top=z0+lift-.517*radius+.049*np.sin(.8*y1+1.6*x1)-.041*np.cos(2.2*x1+y1*.4)
        height[live]=np.maximum(height[live],height[live]+f01((1.36-radius)/.61)*(top-height[live]))
    # An off-channel pool, a sinuous abandoned reach and small seasonal tributaries.
    valley=np.maximum(0,(s-80.)/296)
    terrace=map_coordinates(landform,[(x+2000)*.2,(y+2000)*.2],order=1,mode='reflect')
    height+=terrace*f01((s-202-120*np.sin(y*.0052)-49*np.cos(x*.016+y*.004))/700)
    height+=rough*(.71*np.sin(x*.018+y*.059)+.46*np.sin(y*.067-x*.08))
    pool=(((x+56+4*np.sin(y*.16))/16.)**2+((y-82)/25.)**2)
    height-=2.1*np.exp(-pool)
    side=np.abs(y+162+36*np.sin(x*.037)+.11*x)
    channel=f01((60-side)/38)*f01((54-x)/51)*f01((x+496)/185)
    height=height+channel*(np.minimum(height,z-.427+.092*side)-height)
    side2=np.abs(x-cx-52.-32*np.sin(.034*y))
    channel=f01((46-side2)/28)*f01((abs(y)-65)/65)
    height=height+channel*(np.minimum(height,z+.084*side2+.19+.237*np.sin(.117*y))-height)
    height+=.019*np.sin(1.1*x+1.5*y)*np.sin(y*.91-x*2.61)+.009*np.sin(x*5.42+y*2.06)*np.sin(y*3.07-2.6*x)
    # Damp the microrelief on the travelled corridor to keep sole contact firm.
    onpath=np.exp(-np.minimum(12,((y-.4)/1.11)**2))
    height-=onpath*.016*np.sin(1.1*x+1.5*y)*np.sin(y*.91-x*2.61)
    pond=np.sqrt(((x+19.98)/.744)**2+((y+.613)/.571)**2)
    height-=.014*f01((1.-pond)/.54)
    return height,d
def bankmaterial():
    g=Graph('Basin • braided silt, sand, fern litter','907251')
    soil=g.attr('Above high water')
    moist=g.attr('Moisture')
    pathmask=g.attr('Trampled')
    pos=g.geo()
    f=g.noise(pos,.079,7,.63,.24)
    m=g.noise(pos,2.1,6,.63,.19)
    grain=g.noise(pos,47,4,.6)
    spot=g.noise(pos,.013,4,.68)
    grit=g.noise(pos,519,2,.63)
    mottled=g.mad(f,.54,g.mad(m,.61,-.086))
    loam=g.ramp(mottled,[(.24,'251b12'),(.39,'60472e'),(.504,'87643e'),(.63,'af8a57'),(.85,'ddbb90')])
    fern=g.ramp(g.mad(spot,.43,g.mul(mottled,.57)),[(.31,'2d341b'),(.43,'485124'),(.55,'727138'),(.64,'9b894b'),(.75,'b59c69')])
    sand=g.ramp(g.mad(grain,.46,g.mul(.54,f)),[(.21,'765537'),(.53,'b89160'),(.79,'ddc397')])
    green=g.map(g.mad(f,.58,soil),.52,.97)
    color=g.mix(g.mul(green,g.sub(1,pathmask)),loam,fern)
    color=g.mix(g.map(g.mad(m,.18,soil),.115,.36,1,0),color,sand)
    color=g.mix(.48,color,g.map(grain,.22,.74,.26,1.55),'MULTIPLY')
    moisture=g.op('MAXIMUM',g.wet(),g.mul(moist,g.map(m,.22,.60,.23,1)))
    color=g.mix(moisture,color,.37,'MULTIPLY')
    # A lighter banded exposure on eroding high ground.
    xx,yy,zz=g.split(pos)
    bed=g.op('SINE',g.mad(zz,1.12,g.mad(f,5.,g.mul(xx,.031))))
    cliff=g.ramp(g.mad(bed,.116,mottled),[(.22,'4c3527'),(.41,'775442'),(.59,'98664b'),(.77,'c59468')])
    rock=g.map(g.add(g.mul(f,11),zz),24,50)
    color=g.mix(rock,color,cliff)
    n=g.bump(grit,.62,.0017,g.bump(grain,.74,.019,g.bump(m,.68,.064)))
    rough=g.mad(moisture,-.49,g.mad(grain,.23,.637))
    g.bs(Base_Color=color,Normal=n,Roughness=rough,Specular_IOR_Level=.32)
    return g.done()
def tracks(ob,X,Y,Z,events):
    # Sparse stamp masks per point. The first contact leaves a persistent impression.
    clock=np.full(X.shape,9999,dtype='f')
    height=np.zeros_like(clock)
    for event in events:
        x,y,z=event['point']
        if z<-.6 or abs(x)>67 or abs(y)>48:continue
        r=event['size']*(.245 if event['limb']=='fore' else .338)
        if event['actor']=='Ember': r*=.61
        a,b=np.searchsorted(X[:,0],[x-1.66*r,x+1.66*r]);c,d=np.searchsorted(Y[0,:],[y-1.61*r,y+1.61*r])
        if b<=a or d<=c:continue
        dx=(X[a:b,c:d]-x)/r;dy=(Y[a:b,c:d]-y)/r
        dist=np.sqrt((dx*.918)**2+(dy*1.051)**2)
        delta=-.019*f01((1.03-dist)/.23)+.014*np.exp(-((dist-1.063)/.126)**2)
        ix=dist<1.5
        first=clock[a:b,c:d]; amp=height[a:b,c:d]
        mask=ix & (first>frame(event['t']))
        first[mask]=frame(event['t']);amp[mask]=delta[mask]
    attrib(ob.data,'Stamp time',clock)
    attrib(ob.data,'Plastic set',height)
    # Editable time-dependent ground deformation, separate from the hydrology.
    mod=ob.modifiers.new('Footfalls • plastic deformation','NODES')
    tree=bpy.data.node_groups.new('Sediment • compress after contact','GeometryNodeTree')
    mod.node_group=tree
    for way in ['INPUT','OUTPUT']:tree.interface.new_socket(name='Geometry',in_out=way,socket_type='NodeSocketGeometry')
    def create(t,x,y):
        n=tree.nodes.new(t);n.location=(x,y);return n
    link=tree.links.new
    a=create('NodeGroupInput',-180,310);b=create('NodeGroupOutput',320,300)
    clk=create('GeometryNodeInputSceneTime',-1140,30)
    n=create('GeometryNodeInputNamedAttribute',-1160,-175);n.data_type='FLOAT';n.inputs['Name'].default_value='Stamp time'
    h=create('GeometryNodeInputNamedAttribute',-670,-310);h.data_type='FLOAT';h.inputs['Name'].default_value='Plastic set'
    t=create('ShaderNodeMath',-912,10);t.operation='SUBTRACT';link(clk.outputs['Frame'],t.inputs[0]);link(next(o for o in n.outputs if o.type=='VALUE'),t.inputs[1])
    f=create('ShaderNodeMapRange',-660,12);f.clamp=True;f.inputs[1].default_value=-1;f.inputs[2].default_value=3
    link(t.outputs[0],f.inputs[0])
    mult=create('ShaderNodeMath',-415,-40);mult.operation='MULTIPLY'
    link(f.outputs[0],mult.inputs[0]);link(next(o for o in h.outputs if o.type=='VALUE'),mult.inputs[1])
    offset=create('ShaderNodeCombineXYZ',-204,-3);link(mult.outputs[0],offset.inputs[2])
    deform=create('GeometryNodeSetPosition',53,237);link(a.outputs[0],deform.inputs[0])
    link(offset.outputs[0],deform.inputs['Offset']);link(deform.outputs[0],b.inputs[0])
def span(ranges):
    a=np.concatenate([np.arange(lo,hi,step) for (lo,step),(hi,_) in zip(ranges,ranges[1:])]+[[ranges[-1][0]]])
    return a[np.r_[True,np.diff(a)>.0001]]
def ground_mesh(bench=False):
    cache=erosion()
    x=span([(-2000,13),(-405,3.55),(-90,.44),(-40,.135),(-21.22,.016),(-18.86,.117),(-6,.193),(17,.34),(71,2.8),(414,13),(2000,0)])
    y=span([(-2000,11),(-490,3.5),(-86,.49),(-32,.142),(-2.,.016),(.68,.153),(23,.38),(84,2.6),(511,12),(2000,0)])
    if bench: x=x[(-90<x)&(x<85)];y=y[(-98<y)&(y<100)]
    X,Y=np.meshgrid(x,y,indexing='ij')
    Z,dist=land(X,Y,cache)
    # Preserve channel definition through the sparsely sampled far field.
    road=np.zeros_like(Z)
    for lane in [0.,5.76,10.58,-8.92]:
        road+=np.exp(-((Y-lane-.28*np.sin(.2*X))/1.69)**2)
    road*=f01((80-abs(X))/32.)
    above=f01(dist/13)
    wet=np.maximum(f01((3.24-dist)/3.44),road*.61)
    wet=np.maximum(wet,np.exp(-((X+20)/1.81)**2-((Y+.46)/1.21)**2))
    verts=np.column_stack((X.ravel(),Y.ravel(),Z.ravel())).astype('f')
    ob=make('Morrison • channel belt',verts,quads(len(x),len(y)),bankmaterial(),'Basin')
    ob['kilometres']=4. if not bench else .17
    attrib(ob.data,'Moisture',np.clip(wet,0,1))
    attrib(ob.data,'Above high water',above)
    attrib(ob.data,'Trampled',np.clip(road,0,1))
    tracks(ob,X,Y,Z,read('caches/contacts.json'))
    return ob,cache
