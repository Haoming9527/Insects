"""A wet log beside a pool on one of the forested islands. Dimensions in mm."""
from scene import *
from traveller import crest,top,lane
from aerial import D,B,other,pt
r=Random(197002)
def bed(x,y):
    q=max(52-y,y-493,abs(x)-446+24*sin(y*.021))
    return min(15+q*.19,29-49*exp(-max(q,0)*.021))+5.67*sin(x*.056+y*.011)+3*sin(.19*y+x*.018)
def bank():
    bark=mat('Saturated wood','78462a',10,.58);rotten=mat('Recesses','472711',10)
    gravel=mat('Arenite','594438',11);green=mat('Algal fringe','5e5927',11)
    m=Mesh()
    m.patch([[pt(x,y,bed(x,y)-3) for y in np.arange(-1080,1320,12)] for x in np.arange(-1344,1344,12)],0,flip=True)
    child(m,'Basin • exposed bed',[gravel],col='Bank')
    def log(x,a):
        b=31+.19*sin(.26*x+28*a)+.108*sin(53*a-.29*x)
        b+=ramp(.26,.91,abs(a))*((1.17*sin(21*a+sin(.03*x))+.68*sin(49*a+.057*x)+.39*sin(93*a+.078*x)))
        return pt(x,b*sin(a),crest(x)-31+b*cos(a))
    m=Mesh()
    m.patch([[log(x,a) for a in np.linspace(-2.66,2.66,146)] for x in np.linspace(-403,401,327)],0)
    for j in range(415):
        x=r.uniform(-351,304);a=r.choice([-1,1])*r.uniform(.39,2.63);l=r.uniform(2,63)
        m.tube([log(x+l*t,a+.02*sin(5.3*t)) for t in np.linspace(0,1,8)],np.sin(np.linspace(.03,3.06,8))*r.uniform(.14,1.95),r.choice([0,0,1]),5)
    child(m,'Fallen trunk • foot contact surface',[bark,rotten],col='Bank')
    # Bark islands and many small sporangia rise from the moss.
    lit=mat('Sporophyte','cf7327',13);reeds=mat('Bryophyte','669327',12);russet=mat('Moss base','788337',12)
    dew=mat('Water bead','bcc9bb',14,.052,Transmission_Weight=.94,IOR=1.333)
    m=Mesh()
    for i in range(132):
        x=r.gauss(0,4.1);y=r.gauss(0,2.77);scale=r.uniform(1.41,4.67)
        a=r.uniform(-pi,pi);dx=cos(a);dy=sin(a)
        mid=pt(x,y,-1.5)
        m.patch([[mid+pt(dx*scale*t*.47-dy*h,dy*scale*t*.47+dx*h,t*scale+.086*abs(h)) for h in (-w,0,w)] for t,w in [(0,.12),(.67,.47),(1,.014)]],int(r.random()<.33))
    for j in range(6):
        x=r.uniform(-4,4);y=r.uniform(-2,2);z=r.uniform(4,11);dx=r.uniform(-2.5,2.5)
        p=pt(x+dx,y,z)
        m.tube([(x,y,-2),(x+dx*.22,y,z*.59),p],[.133,.11,.081],1,5)
        m.bulb(p,pt(.375,.361,.647),2,7,5,Euler((0,dx*.56,0)).to_matrix())
    moss=child(m,'Sporangia • moss carpet',[reeds,russet,lit],col='Bryophytes')
    spots=[]
    for i in range(117):
        x=r.uniform(-271,278);y=r.choice([1,-1])*r.uniform(14,30)
        if -124<x<59 and -31<y<0 and i%3:continue
        spots.append(((x,y,top(x,y)),(-y/38,.1,r.uniform(-pi,pi)),r.uniform(.65,1.83)))
    scatter(moss,spots)
    m=Mesh();m.bulb((0,0,0),(1,1,.89),0,14,9)
    drop=child(m,'Water • condensed dew',[dew],col='Lenses')
    spots=[]
    for i in range(257):
        x=r.uniform(-184,195);y=r.uniform(-27,26)
        if abs(y-lane(x))<10:continue
        v=r.uniform(.17,1.42)**1.41
        spots.append(((x,y,top(x,y)+.434*v),(-y/32,0,0),v))
    spots.extend([((-63.5,-8.46,top(-63.5,-8.46)+1.19),(0,0,0),2.46),((-25,-8.86,top(-25,-8.86)+.71),0,1.63)])
    scatter(drop,spots)
    for origin in [D,B,other]:
        # A bare twig supports all six contact points.
        base=origin+pt(-123,121,-origin.z-24)
        m=Mesh();u=origin-Z*13.23
        m.tube([base,u-pt(66,-58,38),u-pt(37,-9,8),u-pt(21,0,.4),u+X*4,u+X*17,u+pt(39,1,-1.73),u+pt(61,0,1.43)],
            [8.42,6.3,4.87,3.97,3.77,3.55,2.43,.86],0,17)
        m.tube([u-pt(48,-27,19),u-pt(38,-16,9),u-pt(12,-32,13),u+pt(19,41,-17)],[3.54,2.79,1.16,.51],0,10)
        child(m,'Pitch-rich twig',[bark],col='Perches')
        m=Mesh()
        for j in range(11):
            u0=r.uniform(-41,56)
            if -17<u0<18:continue
            m.bulb(u+pt(u0,-2.94,r.uniform(-.42,1.34)),pt(.94,.93,.91)*r.uniform(.21,1.31),0,11,8)
        child(m,'Beads • branches',[dew],col='Lenses')
    # Invisible to film shader, which resolves the animated surface in screen space.
    water=mat('Pool • still surface','39776e',15,.073,IOR=1.334,Transmission_Weight=.76)
    m=Mesh();m.patch([[(x,y,0) for y in (-5,670)] for x in (-652,651)],0)
    child(m,'Pool • waterline',[water],col='Pool')
    m=Mesh()
    for j in range(21):
        p=pt(r.uniform(-45,45),r.uniform(-31,31),0)
        m.bulb(p,pt(1,.76,.58)*r.uniform(2,12),r.randrange(3),8,5,Euler((0,r.uniform(-.4,.4),r.random()*pi)).to_matrix(),.771)
    stone=child(m,'Rounded clasts',[gravel,green,rotten],col='Bank')
    scatter(stone,[((x,y,bed(x,y)-3),r.uniform(-pi,pi),r.uniform(.46,2.05)) for x,y in [(r.uniform(-647,631),r.choice([r.uniform(-151,41),r.uniform(437,674)])) for _ in range(48)]])
def plants():
    olive=mat('Pinnule','648630',12);lime=mat('New growth','94b536',12);dark=mat('Mature frond','325b22',12)
    stem=mat('Rachis','657326',13);rust=mat('Abscission','99552a',13)
    dew=pal['Water bead']
    for kind in range(3):
        m=Mesh()
        def path(t):return pt(22*sin(t*2),187*t**1.33,192*t-113*t**3)
        m.tube([path(t) for t in np.linspace(0,1,23)],np.linspace(2.85,.29,23),3,7)
        for j in range(14):
            for sign in (-1,1):
                v=.131+j*.0591+.022*sign
                q=path(v);l=(27+44*sin(v*pi))*(1-v**4)*r.uniform(.81,1.19)
                def leaf(t,h):
                    w=(7.4 if kind else 5.91)*(.62+.38*sin(v*pi))*(sin(pi*t)**.61+.049)*(1+.056*sin(78*t))
                    return q+pt(sign*l*t,l*t*(.38+.21*v)+w*h,9*sin(pi*t)+t*(11.-j*.86)-.12*t*t*l+1.25*abs(h)+h*t*3.15)
                m.patch([[leaf(t,h) for h in [-1,0,1]] for t in np.linspace(0,1,9)],r.choice([kind,kind,0]) if kind<2 else r.choice([2,2,0,4]),flip=sign>0)
                if r.random()<.176:
                    v0=leaf(r.uniform(.2,.85),r.choice([-.7,.7]))
                    m.bulb(v0+Z*.68,pt(1,1,.92)*r.uniform(.53,2.28),5,7,4)
        fern=child(m,'Fern • water-catching frond',[olive,lime,dark,stem,rust,dew],col='Thicket')
        spots=[]
        for j in range(81):
            a=r.uniform(-pi,pi);x=r.uniform(-953,940);y=r.uniform(-654,962)
            if -496<x<492 and -297<y<568:continue
            spots.append(((x,y,bed(x,y)-11),(r.uniform(-.28,.86),r.uniform(-.43,.39),a),r.uniform(.49,1.73)))
        for j in range(9):
            x=r.uniform(-327,310);y=r.choice([-101,36,411])
            if y!=411 and -272<x<236:continue
            spots.append(((x,y,bed(x,y)-8),(.34,0,.006 if y>0 else 3.06),r.uniform(.46,1.03)))
        scatter(fern,spots)
    # Tall jointed stems with radial branch whorls.
    m=Mesh()
    for i in range(7):
        h=i*34
        m.tube([(0,0,h),(0,0,h+30),(0,0,h+34)],[3.5-i*.344,3.1-i*.341,3.52-i*.344],0,9)
        m.tube([(0,0,h+31),(0,0,h+33)],[3.8-i*.343,3.7-i*.343],2,9)
        for j in range(8):
            a=j*pi/4+i*.77
            k=pt(41*cos(a),41*sin(a),0)*(1-i*.113)
            m.tube([pt(0,0,h),pt(0,0,h+11)+k*.65,pt(0,0,h+41)+k],[1.03,.71,.047],1,4)
    reed=child(m,'Jointed spore plant',[stem,olive,dark],col='Thicket')
    spots=[]
    for j in range(110):
        x=r.uniform(-811,809);y=r.choice([-402,617])+r.uniform(-112,136)
        spots.append(((x,y,bed(x,y)-9),(r.uniform(-.57,.51),r.uniform(-.47,.57),r.uniform(-3,3)),r.uniform(.32,1.66)))
    scatter(reed,spots)
    # Distant canopy with three-dimensional sprays around the pool.
    m=Mesh();m.tube([(0,0,-455),(25,21,387),(11,38,1111),(2,146,2423)],[117,89,63,33],0,13)
    for j in range(19):
        h=r.uniform(152,1810);a=r.uniform(-pi,pi);l=r.uniform(252,642)
        v=pt(cos(a),sin(a),0)
        p=pt(16,h*.05,h)
        m.tube([p,p+v*(l*.49)+Z*116,p+v*l+Z*74],[23,11,1.4],0,5)
        for k in range(15):
            u=r.uniform(.18,1)
            p1=p+u*v*l+pt(r.uniform(-94,95),r.uniform(-86,86),r.uniform(15,158))
            for q in range(5):
                axis=v*(74+90*r.random())+pt(r.uniform(-65,65),r.uniform(-65,65),r.uniform(-68,69))
                cross=axis.cross(Z).normalized()*r.uniform(19,48)
                m.patch([[p1+axis*t+cross*h*sin(.034+3.1*t)+Z*(h*h*11-26*t*t) for h in [-1,0,1]] for t in (0,.5,1)],r.choice([1,1,2,3]))
    tree=child(m,'Conifer • canopy',[pal['Saturated wood'],dark,olive,stem],col='Canopy')
    spots=[]
    for j in range(104):
        a=2*pi*r.random();rad=r.uniform(1126,3740)
        if abs(a-1.55)<.91:continue
        spots.append(((cos(a)*rad,sin(a)*rad,12),(.063*sin(a),.057*cos(a),r.uniform(-3,3)),r.uniform(.46,1.66)))
    scatter(tree,spots)
def pollen():
    seeds=mat('Spores • wind dispersed','f2c679',18)
    m=Mesh()
    for i in range(1650):
        x=r.uniform(-519,492);y=r.uniform(-122,547);z=r.uniform(8,374)
        m.bulb((x,y,z),pt(.92,.76,1.13)*r.uniform(.042,.351),0,5,3)
    child(m,'A cloud of spores',[seeds],col='Air')
def build():bank();plants();pollen()
