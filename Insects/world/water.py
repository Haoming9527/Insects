"""Moving water, analytic surface waves, submerged colour, ripples."""
from world.land import *
def current():
    g=Graph('Greenreach • stream and wake','334937',.056)
    p=g.geo()
    sec=g.val(0,'Seconds')
    for t in range(0,122,5):key(sec,'default_value',t,t)
    # Seed animation travels downstream, with a second, oblique wind field.
    q=g.vm('ADD',p,g.vec(g.mul(sec,-.056),g.mul(sec,-.426),0))
    f=g.noise(g.vm('MULTIPLY',q,(2.21,1.,1)),.86,4,.56,.76)
    q=g.vm('ADD',p,g.vec(g.mul(sec,-.084),g.mul(sec,-.19),0))
    m=g.noise(g.vm('MULTIPLY',q,(1.,2.35,1)),4.19,3,.49,.61)
    cap=g.noise(q,32,2,.48)
    rain=g.val(0,'Storm strength')
    for t,x in [(0,0),(78,0),(80,.12),(83,1),(86.5,.88),(89,.04),(92,0),(120,0)]:
        key(rain,'default_value',x,t)
    # Travelling phase, randomized cell centres and a moving fine interference field.
    droplet=g.cells(g.vm('ADD',p,g.vec(0,0,g.mul(sec,1.75))),7.,False)
    rings=g.op('SINE',g.mad(droplet,26.,g.mul(sec,-25.)))
    h=g.add(g.mul(m,.73),g.mad(cap,.125,g.mul(g.mul(rain,rings),.51)))
    n=g.bump(h,.62,.0065,g.bump(f,.8,.083))
    deep=g.attr('Thalweg')
    # A mixed load of fines. The submerged camera has its own local medium.
    flood=g.val(0,'Open water')
    for t,a in [(0,1),(48.81,1),(48.94,0),(55.04,0),(55.21,1),(120,1)]:key(flood,'default_value',a,t)
    q=g.vm('ADD',p,g.vec(g.mul(sec,-.009),g.mul(sec,-.572),0))
    broad=g.noise(g.vm('MULTIPLY',q,(.173,.044,1)),1.,5,.673,.39)
    pigment=g.mul(g.mul(flood,deep),g.map(broad,.236,.714,.461,1.))
    bed=g.mix(pigment,(.832,.942,.87),(.261,.547,.507))
    # Small patches of aeration along the edge of the current.
    edge=g.mul(g.map(deep,.037,.233),g.map(deep,.644,.257))
    foam=g.mul(g.map(g.add(g.mad(broad,.32,f),g.mul(cap,.185)),.955,1.07),g.mul(edge,g.mul(flood,.946)))
    bed=g.mix(foam,bed,(.874,.881,.819))
    transmission=g.mul(g.mad(pigment,-.078,.96),g.sub(1,foam))
    g.bs(Base_Color=bed,IOR=1.333,Transmission_Weight=transmission,
         Roughness=g.mad(rain,.101,g.mad(broad,.059,.023)),Normal=n,Specular_IOR_Level=.53)
    return g.done()
def glass():
    return plain('Dew • fresh water',(.94,.987,.95),.034,IOR=1.333,Transmission_Weight=1,Coat_Weight=.23,Coat_Roughness=.039)
def surface(bench=False):
    # Fine triangulation at the ford. Through-going plane shares the hydraulic grade.
    xs=span([(-2180,142),(-180,6),(-22,.32),(-2,.046),(23,.32),(85,7),(300,147),(2180,0)])
    ys=span([(-2180,146),(-215,6),(-36,.34),(-13,.053),(16,.36),(85,7),(301,136),(2180,0)])
    x,y=np.meshgrid(xs,ys,indexing='ij')
    z=-.0004*y+.0027*np.sin(x*2.1-.858*y)*np.sin(y*3.68+.62*x)
    depth=f01(-margin_distance(x,y)/7.8)
    z+=.0082*depth*np.sin(.557*x+.341*y+.57*np.cos(.37*y))*np.cos(.173*y+.591*x)
    mat=current()
    o=make('The ford • water table',np.column_stack((x.ravel(),y.ravel(),z.ravel())),quads(len(xs),len(ys)),mat,'River')
    attrib(o.data,'Thalweg',depth)
    # A series of radius-limited dispersive wakes on real geometry, native Blender wave modifier.
    for e in read('caches/contacts.json'):
        xx,yy,zz=e['point'];t=e['t']
        if zz>-.002 or yy>15 or yy<-13:continue
        if not ((49<=t<56) or (93<=t<104) or (81<t<88)):continue
        if e['limb']=='hind' and zz<-.64:continue
        w=o.modifiers.new(f"Wake • {e['actor']} {t:.2f}",'WAVE')
        w.use_cyclic=False
        w.start_position_x=xx; w.start_position_y=yy
        w.width=.46; w.narrowness=5.36;w.height=.058*e['size'];w.falloff_radius=2.79
        w.speed=.044; w.time_offset=frame(t)-5
        w.lifetime=54;w.damping_time=12
        for at,active in [(t-.4,False),(t-.36,True),(t+2.8,True),(t+2.85,False)]:
            key(w,'show_render',active,at)
            key(w,'show_viewport',active,at)
    return o
