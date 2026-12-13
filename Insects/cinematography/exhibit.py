"""Native materials, light, terrain and charts for the production short."""
from geometry import *
from shading import *
from cinematography.lenses import lamp,lens,look
from world.land import land,erosion,riverxy,f01
from simulation.behaviour import cast
from animals.profiles import species
from scipy.ndimage import gaussian_filter

def expose(ob,spans):
    steps={1:True}
    for a,b in spans:steps[a]=False;steps[b+1]=True
    for f,hidden in sorted(steps.items()):
        for attr in ('hide_viewport','hide_render'):
            setattr(ob,attr,hidden)
            ob.keyframe_insert(data_path=attr,frame=f)
    return ob

def studio(s):
    s.timeline_markers.clear();s.frame_end=720
    s.view_settings.exposure=.17
    s.render.resolution_x=1920;s.render.resolution_y=1080
    s.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('Field laboratory • backdrop')
    s.world=w
    g=Graph('',world=w)
    u=g.coord('Normal')
    n=g.split(u)[2]
    dark=g.ramp(g.map(n,-.29,.486),[(0,'0a1116'),(.41,'15252e'),(1.,'061218')])
    color=g.mix(g.node('LightPath').outputs['Is Camera Ray'],(.19,.243,.287),dark)
    g.set(g.out,'Surface',g.node('Background',{'Color':color,'Strength':.583}).outputs[0]);g.done()
    floor=Graph('Exhibit • slate','152026',.544)
    p=floor.geo()
    x,y,z=floor.split(p)
    texture=floor.noise(p,17,4,.663)
    def lines(x):
        return floor.map(floor.op('ABSOLUTE',floor.op('SINE',floor.mul(x,pi))),.021,.008)
    tint=floor.mix(floor.op('MAXIMUM',lines(x),lines(y)),'0b151a','324953')
    tint=floor.mix(.53,tint,floor.map(texture,.2,.75,.55,1.37),'MULTIPLY')
    floor.bs(Base_Color=tint,Normal=floor.bump(texture,.29,.0037),Roughness=.83,Specular_IOR_Level=.15)
    dist=floor.node('CameraData').outputs['View Distance']
    fade=floor.map(dist,21.,45.)
    far=floor.node('Emission',{'Color':'09141a','Strength':.514})
    floor.set(floor.out,0,floor.node('MixShader',{0:fade,1:floor.b.outputs[0],2:far.outputs[0]}).outputs[0])
    ob=make('Reference grid • metre',[(-95,-95,0),(95,-95,0),(95,95,0),(-95,95,0)],[(0,1,2,3)],floor.done(),'Field laboratory')
    # Bring the model to the actual surface used during contact.
    from world.hydrology import ground
    xs=np.linspace(-57.,-1.,248);ys=np.linspace(-22.,22.,176)
    pts=[(x,y,ground(x,y)-.009) for x in xs for y in ys]
    bench=make('Local grade • original substrate',pts,quads(len(xs),len(ys)),ob.data.materials[0],'Field laboratory')
    expose(bench,[(61,300)])
    for f in (1,60,61,360,361,480,481,720):
        ob.location.z=-.007 if 61<=f<=360 or f>480 else -.163 if 361<=f<=480 else 0
        ob.keyframe_insert(data_path='location',frame=f)
    fixtures=[
       ('Warm window',(-22,-7,11),(-24,0,2),2351,(1,.79,.619),9),
       ('Rim',(-21,5.8,7.67),(-21,0,2.6),2131,(.61,.81,1.),7),
       ('Low side',(-30,-1,4.7),(-20,0,2.2),581,(1,.63,.339),4),
       ('Folio key',(-1,-1.53,2.47),(0,0,0),68,(1.,.839,.626),2.1),
       ('Folio rim',(.61,1.74,1.42),(0,0,.117),40,(.61,.807,1.),1.26),
       ('Portrait key',(-12.,-3.52,6.758),(-14.,0,4.63),263,(1,.843,.625),2.366),
       ('Profile',(-11.,2.14,7.561),(-12.,-.5,5.1),614,(.816,.883,1.),2.11),
       ('Topology',(-5.,-4.6,8.49),(-4.,.5,4.61),756,(1,.891,.743),4.1)]
    for name,at,target,en,col,size in fixtures:
        lamp(name,at,target,en,col,size)
    return ob

def ghost(name,ink='467984'):
    g=Graph(name,ink,.541,surface=False)
    facing=g.node('LayerWeight',{'Blend':.627}).outputs['Facing']
    strength=g.mad(g.op('POWER',facing,3.),.72,.037)
    g.set(g.out,0,g.node('MixShader',{0:strength,1:g.node('BsdfTransparent',{'Color':(1,1,1,1)}).outputs[0],
        2:g.node('Emission',{'Color':ink,'Strength':.826}).outputs[0]}).outputs[0])
    return g.done()
def topology():
    g=Graph('Surface • mesh edges','1c454b',.553)
    edge=g.node('Wireframe',{'Size':.604},use_pixel_size=True)
    c=g.mix(edge.outputs[0],'081a22','9ec7bc')
    g.bs(Base_Color=c,Emission_Color=c,Emission_Strength=.367)
    return g.done()
def copy_body(ob,m,col,label):
    c=ob.copy();c.animation_data_clear();c.data=ob.data
    col.objects.link(c)
    c.name=label;c.material_slots[0].link='OBJECT';c.material_slots[0].material=m
    return c
def reveal(mat):
    tree=mat.node_tree
    target=next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
    n=tree.nodes.new
    link=tree.links.new
    a=target.inputs[0].links[0].from_socket
    clay=n('ShaderNodeBsdfPrincipled')
    clay.inputs['Base Color'].default_value=rgb('cbba99')
    clay.inputs['Roughness'].default_value=.611
    clay.location=(330,-794)
    coord=n('ShaderNodeAttribute');coord.attribute_name='Rest metres';coord.location=(-495,-937)
    x=n('ShaderNodeSeparateXYZ');x.location=(-298,-916)
    link(coord.outputs['Vector'],x.inputs[0])
    rng=n('ShaderNodeMapRange');rng.clamp=True;rng.location=(-55,-971)
    link(x.outputs[0],rng.inputs[0])
    for j in (1,2):
        for f,q in [(300,8.637),(311,8.844),(348,9.82),(358,10.113)]:
            rng.inputs[j].default_value=q+.057*j
            rng.inputs[j].keyframe_insert(data_path='default_value',frame=f)
    mix=n('ShaderNodeMixShader');mix.location=(716,193);target.location=(932,173)
    link(rng.outputs[0],mix.inputs[0]);link(a,mix.inputs[1]);link(clay.outputs[0],mix.inputs[2])
    link(mix.outputs[0],target.inputs[0])

def contours():
    g=Graph('Topography • elevation bands','79684c')
    a=g.attr('Elevation')
    c=g.ramp(a,[(0.,'35515b'),(.034,'406665'),(.06,'496844'),(.11,'717443'),(.25,'978356'),(.48,'b18f60'),(.688,'ceb080'),(.92,'e3d4ad')])
    q=g.op('ABSOLUTE',g.op('SINE',g.mul(a,pi*15)))
    c=g.mix(g.map(q,.11,.013),c,(.46,.296,.118),'MULTIPLY')
    g.bs(Base_Color=c,Roughness=.652)
    return g.done()
def boards():
    from simulation.behaviour import Agent
    col=group('07   Basin model',group('Field laboratory'))
    u=np.linspace(-428.,428.,501)
    x,y=np.meshgrid(u,u,indexing='ij')
    raw,dist=land(x,y,erosion())
    # Vertical exaggeration of an actual heightfield, built up in stages.
    h=(raw+.0004*y)
    z=np.arcsinh((h+1.69)*.276)*.227
    vertices=np.column_stack([x.ravel()/134.,y.ravel()/134.,z.ravel()])
    model=make('Survey • central 856 metres',vertices,quads(len(u),len(u)),contours(),col)
    attrib(model.data,'Elevation',z/z.max())
    expose(model,[(361,420)])
    for f,height in [(361,.05),(370,.097),(401,.994),(420,1.)]:
        model.scale.z=height
        model.keyframe_insert(data_path='scale',index=2,frame=f)
    water=plain('Survey • water','377e80',.327,Metallic=.361)
    a=428./134.
    sheet=make('Survey • water surface',[(-a,-a,0),(a,-a,0),(a,a,0),(-a,a,0)],[(0,1,2,3)],water,col)
    expose(sheet,[(361,420)])
    for f,v in [(381,-.034),(398,.107),(420,.107)]:
        sheet.location.z=v;sheet.keyframe_insert(data_path='location',index=2,frame=f)
    # Closer chart with seven paths. Coordinates here are taken from the
    # actual motion cache at 8 Hz; the animation advances at 48 times real time.
    origin=V((-6.,0,0))
    scale=.071
    grid=np.linspace(-54.,54.,471)
    X0,Y0=np.meshgrid(grid-6.,grid,indexing='ij')
    Z0,D0=land(X0,Y0,erosion())
    hA=(Z0+.0004*Y0+1.6)
    m=make('Survey • agent neighbourhood',np.column_stack(((X0.ravel()+6.)*scale,Y0.ravel()*scale,hA.ravel()*.082)),
       quads(len(grid),len(grid)),contours(),col)
    attrib(m.data,'Elevation',np.clip((hA-1.04)/2.82,0,.86))
    expose(m,[(421,480)])
    a=54*scale
    pool=make('Plan • water',[(-a,-a,.131),(a,-a,.131),(a,a,.131),(-a,a,.131)],[(0,1,2,3)],water,col)
    expose(pool,[(421,480)])
    mats=[plain('Route • '+c,c,.338,Emission_Color=c,Emission_Strength=1.137) for c in ['ffab54','fff1c2','b83a17','6bbdd8']]
    shade=plain('Route • stipple','182127',.72)
    beacon=plain('Route • animal','fff1ce',.27,Emission_Color='ffda8c',Emission_Strength=3.)
    motion=read('caches/motion.json')
    for j,row in enumerate(cast):
        name=row[1]
        route=motion[name]
        a={'D':0,'S':1,'A':2,'C':3}[row[0]]
        def p(t):
            f=round(8*t)*3
            x,y,z=route[str(f)][2]
            return V(((x+6)*scale,y*scale,(max(z,0)+1.6)*.082+.039))
        # Measured route with raised nodes. Each species has its own colour.
        line=Mesh()
        pts=[p(t) for t in range(0,121)]
        clean=[pts[0]]
        for pt in pts[1:]:
            if (pt-clean[-1]).length>.005:clean.append(pt)
        line.tube(clean,.009 if a==0 else .014,a,7)
        for t in range(0,120,4):
            line.bulb(p(t),(.014,.014,.014),a,9,5)
        expose(line.build('Route • '+name,mats,col),[(421,480)])
        pin=Mesh()
        pin.tube([(0,0,0),(0,0,.171)],.008,0,7)
        pin.bulb((0,0,.171),(.063,.063,.063),1,15,11)
        for r in [.123,.134]:
            pin.tube([V((r*cos(k*.02*pi),r*sin(k*.02*pi),.007)) for k in range(101)],.0031,0,5)
        ob=expose(pin.build('Signal • '+name,[mats[a],beacon],col),[(421,480)])
        for f in range(421,481):
            ob.location=p((f-421)*2.)
            ob.keyframe_insert(data_path='location',frame=f)
    return col
