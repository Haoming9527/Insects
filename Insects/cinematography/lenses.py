from project import *
from geometry import *
def lens(name='Survey'):
    c=bpy.data.cameras.new(name)
    c.clip_start=.004;c.clip_end=12500;c.sensor_width=36
    c.dof.aperture_blades=9
    o=obj(name,c,'Cameras')
    o.rotation_mode='QUATERNION'
    bpy.context.scene.camera=o
    return o
def look(o,at,target,fl=50,stop=None,roll=0,focus=None):
    o.location=at
    v=V(target)-V(at)
    q=v.to_track_quat('-Z','Y')
    if roll: q=q@Quaternion(Z,roll)
    if o.rotation_quaternion.dot(q)<0:q.negate()
    o.rotation_quaternion=q
    c=o.data;c.lens=fl
    c.dof.use_dof=bool(stop)
    if stop:
        c.dof.focus_distance=v.length if focus is None else focus
        c.dof.aperture_fstop=stop
    return o
def lamp(name,loc,target,energy,color=(1,.825,.6),size=5,typ='AREA'):
    l=bpy.data.lights.new(name,typ)
    l.energy=energy
    l.color=color
    if typ=='AREA':
        l.shape='DISK'
        l.size=size
    if typ=='SUN':l.angle=size
    ob=obj(name,l,'Atmosphere',loc)
    ob.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return ob
def studio():
    from shading import plain,Graph
    sc=bpy.context.scene
    w=sc.world
    g=Graph('',world=w)
    g.set(g.out,'Surface',g.node('Background',{'Color':(.31,.373,.45,1),'Strength':.62}).outputs[0])
    g.done()
    lamp('Window',(-2,-7,10),(2,0,2),2750,(1,.904,.75),7)
    lamp('Rim light',(5,6,8),(3,0,2),4100,(1,.84,.61),4)
    lamp('Catch light',(10,-4,6),(9,0,4),301,(1,.86,.71),2)
    make('Examination platform',[(-100,-100,0),(100,-100,0),(100,100,0),(-100,100,0)],[(0,1,2,3)],plain('Plaster','727277'))
    return lens()
