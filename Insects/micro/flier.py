"""One brief crossing by the feathered island bird, well behind the insects."""
from scene import *
def location(t):
    d=t-15.15
    return V((d*1217-88,1730+252*d,858+42*sin(1.7*d)+24*d+9*cos(19*t)))
def build():
    col=group('Archaeopteryx • distant crossing')
    root=new(name='Across the clearing',col=col)
    black=mat('Remiges','30271e',16);rufous=mat('Flight coverts','754222',16);brown=mat('Breast','8b6348',16)
    m=Mesh()
    m.tube([(x,0,z) for x,z in [(-276,-23),(-165,-17),(-51,0),(-12,0),(25,2),(52,8),(65,21),(85,17),(111,13)]],
        [1.1,5.5,12,21,19,12,10.1,8,.41],0,15,tall=1.24)
    m.bulb((77,0,21),(17,10.5,12),1,19,10)
    m.bulb((7,0,-11),(46,20,15),2,21,12)
    def quill(m,origin,end,width,tilt,c):
        axis=(end-origin).normalized()
        side=axis.cross(Z).normalized()
        def edge(t,q):
            r=width*(sin(pi*t**1.23)**.585+.014)
            return origin.lerp(end,t)+side*r*(q-.22)+Z*(sin(pi*t)*tilt+r*abs(q)*.11)
        m.patch([[edge(t,h) for h in [-1,0,1]] for t in np.linspace(0,1,12)],c)
    wings=[]
    for s in (-1,1):
        m.bulb((85,8.42*s,23.4),(2.9,2.,2.71),0,9,6)
        for j in range(22):
            p=V((-42-10.3*j,0,-j*1.02))
            quill(m,p,p+V((-60+.52*j,s*(32-.055*j*j),-5)),8.1,5,0 if j%4 else 1)
        m.tube([(-16,9*s,0),(-41,13*s,-18),(-72,15*s,-17),(-91,16*s,-19)],[9,6,3,.77],0,9)
        arm=Mesh();arm.tube([(0,0,0),(-11,58*s,11),(29,111*s,4),(4,161*s,1)],[13,12,7,2.2],0,13)
        for j in range(24):
            p=V((15*sin(.17*j),s*(j*5.85),5*sin(.144*j)))
            a=ramp(11,25,j)
            quill(arm,p,p+V((-93+41*a, s*(19+98*a),-7+12*a)),13.6,6,j%5==0)
            quill(arm,p+Z*3,p+V((-61+29*a,s*(16+48*a),2)),12.1,6,1 if j<15 else 0)
        o=child(arm,'Wing • primaries and secondaries',[black,rufous],root,(19,10*s,2),col)
        def fold(t):
            u=2*pi*3.4*t
            return (s*(.07+(.84*sin(u)-.135)*ramp(15.92,15.37,t)),.16*cos(u)*ramp(15.92,15.37,t),s*(-.19-.2*sin(t*1.36)))
        motion(o,None,[fold(t) for t in T[240:481]],1,240)
    child(m,'Long feather train',[black,rufous,brown],root,col=col)
    motion(root,[location(t) for t in T[240:481]],[(.16*sin(4.6*t),-.071+.051*cos(6*t),.135) for t in T[240:481]],1,240)
