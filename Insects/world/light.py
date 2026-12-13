"""A continuous time-of-day grade, procedural cloud banks, sun disc and dry haze."""
from shading import *
from cinematography.lenses import *
from math import radians as rad
# t, solar altitude, azimuth, direct irradiance proxy, sunlight, sky gain,
# horizon colour, zenith colour, cloud coverage, extinction length, exposure
DAY=[
(0,24,139,3.43,'ffdeab',.44,'f4ddbc','7492ac',.16,480,.13),
(6,22,142,3.46,'ffdeab',.44,'f4ddbc','7492ac',.16,480,.13),
(8.51,10,110,3.16,'ffdca8',.56,'fad9ab','728796',.21,344,.27),
(10,-2,68,.049,'e29c62',.45,'eeb487','435777',.46,119,.42),
(12,5.7,68,1.39,'ffb366',.51,'ffb877','526379',.29,146,.31),
(17.8,7.8,70,2.94,'ffb366',.60,'ffc68b','576f94',.28,167,.15),
(20,10.4,74,3.51,'ffce83',.58,'ffdaa2','6584a9',.21,127,.24),
(26,13.7,78,4.81,'ffcc82',.72,'ffdaa3','829fbf',.17,135,.26),
(34,16.8,81,4.93,'ffd28b',.75,'ffdda4','809dc2',.16,148,.16),
(43,23,84,5.25,'ffdb9b',.72,'ffeac5','7294bb',.17,214,.13),
(54,47,123,5.41,'ffe3b9',.89,'eee8d6','5c86ab',.21,358,-.09),
(65,64,186,5.73,'fff3df',.91,'ebe9dd','5486b5',.12,406,-.06),
(71,54,239,4.63,'ffecc9',.81,'eee3cf','5981a5',.46,344,.10),
(74,43,246,3.43,'ffe2af',.689,'d2cbb9','495975',.524,295,.1),
(78,36,255,1.48,'eee3cd',.537,'979fab','2a3741',.71,216,.15),
(80,30,263,.62,'e2d9bd',.58,'a8b1b6','344557',.73,175,.31),
(83,26,267,.105,'dfd0bf',.58,'abb2ae','394559',.95,98,.43),
(87,22,268,.25,'ddcdbc',.68,'b3bdbd','485865',.88,128,.36),
(89,17,274,3.83,'ffd290',.64,'efd7b9','5b7b92',.62,305,.2),
(94,8.4,278,4.42,'ffbd78',.69,'ffc487','567084',.39,313,.12),
(95,4.6,279,3.68,'ffae62',.59,'ffae64','665a64',.26,225,.12),
(102.97,2.9,282,2.63,'ff9b53',.54,'f39964','51465d',.34,198,.15),
(103.,31,71,.39,'879dcc',.117,'2f4163','172542',.14,134,1.18),
(110,28,75,.29,'8099c6',.11,'2b3e61','14233c',.13,155,1.13),
(113,12,76,2.67,'ffbf87',.67,'ffd19b','6588ad',.29,310,.19),
(117,24,139,3.43,'ffdeab',.44,'f4ddbc','7492ac',.16,480,.13),
(120,24,139,3.43,'ffdeab',.44,'f4ddbc','7492ac',.16,480,.13)]
def light():
    s=bpy.context.scene
    sky=bpy.data.worlds.new('Water vapour • daylight')
    s.world=sky
    g=Graph('',world=sky)
    v=g.vm('MULTIPLY',g.coord('Normal'),(-1.,-1.,-1.))
    vx,vy,vz=g.split(v)
    low=g.node('RGB',label='Horizon').outputs[0]
    high=g.node('RGB',label='Zenith').outputs[0]
    gain=g.val(1.,'Sky strength')
    coverage=g.val(.3,'Frontal cloud')
    sunvec=g.node('CombineXYZ',label='Solar vector')
    sunrgb=g.node('RGB',label='Sunlight').outputs[0]
    seconds=g.val(0.,'Cloud drift')
    mask=g.map(vz,-.015,.74)
    gradient=g.mix(g.op('POWER',mask,.59),low,high)
    # Project atmospheric ray on a virtual stratiform layer. Keep horizon distant.
    u=g.op('DIVIDE',.84,g.op('MAXIMUM',g.add(vz,.084),.041))
    p=g.vm('ADD',g.scale(v,u),g.vec(g.mul(seconds,-.016),g.mul(seconds,.0034),.23))
    shape=g.noise(p,1.24,6,.622,.254)
    haze=g.noise(p,4.26,5,.604,.156)
    density=g.mad(shape,.75,g.mad(haze,.39,g.mad(coverage,.48,-.25)))
    over=g.map(density,.47,.643)
    # Shine on cloud edges; optically thicker centres are cooler and dimmer.
    unit=g.node('VectorMath',{0:sunvec.outputs[0]},operation='NORMALIZE').outputs[0]
    facing=g.vm('DOT_PRODUCT',v,unit)
    cloud=g.mix(g.map(density,.59,.873),(.886,.881,.839),(.089,.108,.124))
    cloud=g.mix(g.map(facing,.41,1.,0.,.83),cloud,low,'MULTIPLY')
    overcast=g.map(coverage,.401,.859)
    p2=g.vm('ADD',g.scale(v,u),g.vec(g.mul(seconds,-.032),g.mul(seconds,.027),.4))
    cell=g.noise(p2,.621,6,.647,.592)
    frontal=g.ramp(g.mad(cell,.61,g.mad(shape,.259,g.mul(haze,.174))),[(.33,'bcc4bf'),(.441,'91a0ad'),(.51,'647687'),(.59,'424e5a'),(.68,'252e38')])
    ds=g.mix(g.map(vz,.038,.281),low,frontal)
    skycolor=g.mix(overcast,g.mix(over,gradient,cloud),ds)
    halo=g.op('POWER',g.op('MAXIMUM',facing,0),21.)
    aureole=g.op('POWER',g.op('MAXIMUM',facing,0),713.)
    disc=g.map(facing,.999863,.999911)
    direct=g.op('MAXIMUM',0,g.add(g.mul(halo,.62),g.mad(aureole,3.41,g.mul(disc,33.))))
    sunshow=g.mul(g.mul(g.map(vz,-.016,.008),g.map(coverage,.48,.94,1,.013)),g.mad(over,-.66,1))
    full=g.mix(g.mul(sunshow,g.mul(direct,.01)),skycolor,g.scale(sunrgb,100),'ADD')
    strength=g.mad(g.node('LightPath').outputs['Is Camera Ray'],.19,1.)
    b=g.node('Background',{'Color':full,'Strength':g.mul(strength,gain)})
    g.set(g.out,'Surface',b.outputs[0]);g.done()
    sun=lamp('Sun • shaft light',(0,0,40),(0,0,0),3.,typ='SUN',size=.028)
    sun.rotation_mode='QUATERNION'
    mist=sky.mist_settings;mist.start=0;mist.falloff='LINEAR'
    for t,alt,az,power,tint,light,horizon,zenith,cov,mistdist,exposure in DAY:
        el=rad(alt);a=rad(az)
        vec=V((cos(a)*cos(el),sin(a)*cos(el),sin(el)))
        q=(-vec).to_track_quat('-Z','Y')
        if sun.rotation_quaternion.dot(q)<0:q.negate()
        key(sun,'rotation_quaternion',q,t)
        key(sun.data,'energy',power,t);key(sun.data,'color',rgb(tint)[:3],t)
        key(sun.data,'angle',.023+.098*max(cov-.36,0),t)
        for i,c in enumerate(vec):key(sunvec.inputs[i],'default_value',c,t)
        for n,value in [(low,rgb(horizon)),(high,rgb(zenith)),(sunrgb,rgb(tint)),(gain,light*1.72),(coverage,cov),(seconds,t)]:key(n,'default_value',value,t)
        key(mist,'depth',mistdist,t)
        key(s.view_settings,'exposure',exposure,t)
    sky.cycles.sampling_method='MANUAL'
    sky.cycles.sample_map_resolution=512
    # Diffuse return from the sky gap, modelled as broad, soft area lights.
    lights=[('West clearing',(-13,-10.3,9.4),(-20,0,2.5),1635,(.94,.965,1.),11),
            ('Water bounce',(1.87,-2.77,5.54),(-2,0,3.71),396,(1,.902,.73),3.7),
            ('Cloud gap',(-24,-2.1,4.72),(-20,0,.43),138,(1,.877,.632),3.5)]
    for name,at,tar,energy,tint,size in lights:
        ob=lamp(name,at,tar,energy,tint,size)
        for t,factor in [(0,0),(11,0),(18,1),(38,1),(49,.72),(56,0),(120,0)]:
            key(ob.data,'energy',factor*energy,t)
    for name,at,target,size,tint,cues in [
        ('Winter light',(-7.,-26.9,5.8),(-11,-21.,1.56),7,(1.,.89,.69),[(53,0),(54,411),(61,411),(63,0)]),
        ('Moon return',(-5.,-26.,3.9),(-7.8,-21.,1.2),6,(.422,.603,1.),[(102,0),(103,92),(110,98),(112,0)]),
        ('Wet canopy gap',(30.1,7.6,5.74),(31.46,11.64,2.83),5,(.838,.895,1.),[(64,0),(66,372),(74,441),(80,256),(87,298),(91,0)]),
        ('Canopy opening',(29.8,14.5,5.37),(32.,11.6,2.84),3.3,(1.,.89,.74),[(65,0),(67,385),(72,378),(79,44),(85,162),(90,0)])]:
        ob=lamp(name,at,target,0.,tint,size)
        key(ob.data,'energy',0,0)
        for t,q in cues:key(ob.data,'energy',q,t)
    return sun
def atmosphere():
    # Shallow volume follows the entire ford. Keeping a finite, homogeneous
    # medium here lets Cycles importance sample light shafts at low sample counts.
    g=Graph('Early light • suspended moisture',surface=False)
    val=g.val(.003,'Water vapour')
    z=g.split(g.geo())[2]
    lay=g.add(g.map(z,1.5,19.,.74,.0),g.map(z,1.,106.,.26,.0))
    v=g.node('VolumeScatter',{'Density':g.mul(val,lay),'Color':(.81,.873,.929),'Anisotropy':.39})
    g.set(g.out,'Volume',v.outputs[0])
    for t,alt,az,power,tint,light,horizon,zenith,cov,mistdist,exposure in DAY:
        key(val,'default_value',(.000015 if t<=6 or t>=117 else .49/mistdist),t)
    m=g.done()
    x,y=1570,1590
    vs=[(a*x,b*y,z) for z in [-6.,108.] for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    o=make('River mist • boundary',vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,'Atmosphere',sm=False)
    o.display_type='WIRE'
    return o
