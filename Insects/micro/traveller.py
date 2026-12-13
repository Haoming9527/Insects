"""Alternate-tripod stance targets in the coordinate system of the log."""
from scene import *
from animals import beetle
def crest(x):return 42+.038*x+2.8*sin(.021*x)+.62*sin(.041*x+.5)
def lane(x):return 2.7*sin(.032*x+.6)
def top(x,y):
    r=max(-.995,min(.995,y/31))
    a=math.asin(r)
    return crest(x)+31*(cos(a)-1)+.19*sin(.26*x+28*a)+.108*sin(53*a-.29*x)
clock=PchipInterpolator([0,3.5,4.6,6.5,10,13,17,18,21,24,26,28,29.5,31,33],[0,5.4,5.63,6.52,13,18,21.8,22.1,26.8,31.6,35.9,36.2,36.2,36.2,36.2])
def phase(t):
    return float(clock(min(33.,t)))
def axis(t):
    v=min(36.2,phase(t))
    x=-87+v*3.68
    y=lane(x)
    face=atan((lane(x+3)-lane(x-3))/6)+.053*sin(t*3.32)+.047*sin(t*1.35)
    inc=atan((crest(x+4)-crest(x-4))/8)
    return V((x,y,top(x,y)+1.87+.107*sin(4*pi*v))),Euler((-.65*y/31+.036*sin(2*pi*v),-inc+.015*cos(4*pi*v),face))
def world(t):
    p,r=axis(t)
    return p,r.to_matrix()
def build():
    # One model unit is one millimetre in this macro set.
    beetle.mm=1.
    col=group('Verdigris  /  Coleoptera')
    root=new(name='Verdigris • bark explorer',col=col)
    skin=[mat('Chitin • structural blue','117863',1,.25,.62,Coat_Weight=.45),mat('Sternites • pits','3f2013',2,.31,.14),
          mat('Ommatidia • beetle','16120d',3,.15,.14,Coat_Weight=.57),mat('Amber ridge','d09031',4,.31,.55),
          mat('Sensory bristles','875e32',4),mat('Spiracle','090809',2)]
    import carapace
    carapace.body(skin,col,root)
    feel=beetle.feelers(skin,col,root)
    limbs=beetle.legs(skin,col,root)
    start=0;step=1;n=24*33
    times=np.arange(n)/24.
    poses=[axis(t) for t in times]
    motion(root,[p for p,q in poses],[tuple(q) for p,q in poses])
    for side,ob in feel:
        def twist(t):
            a=4.09*t+side*1.6
            return (side*.143*sin(1.33*a),.24*cos(1.3*a)+.084*sin(3*a)+.07,side*(.23*sin(a+.85*cos(5*t))+.113*sin(11.23*t+side*1.3)))
        motion(ob,None,[twist(t) for t in T[::2]],2)
    contacts=[]
    for i,s,ob,dist,el,toe in limbs:
        shifts=.5*((i+(s==1))%2)
        a,b=el.length,(toe-el).length
        def stop(k):
            x=-87+min(36.2,k+.31-shifts)*3.68
            p=V((x,lane(x),0))
            z=Euler((0,0,atan(.086*cos(.032*x+.6)))).to_matrix()
            touch=p+z@(ob.location+toe)
            touch.z=top(touch.x,touch.y)+.055
            return touch
        rotations=[[],[]]
        for t,(p,r) in zip(times,poses):
            tick=min(36.2,phase(t))+shifts
            k=math.floor(tick)
            swing=max(0.,(tick-k-.613)/.387)
            touch=stop(k).lerp(stop(k+1),smooth(swing))
            touch.z+=1.63*sin(pi*swing)
            local=r.to_matrix().transposed()@(touch-p)-ob.location
            d=min(a+b-.001,max(abs(a-b)+.001,local.length))
            if swing==0:contacts.append(abs(d-local.length))
            e=local.normalized();base=(a*a-b*b+d*d)/(2*d)
            mid=e*base+(el-e*e.dot(el)).normalized()*sqrt(max(0,a*a-base*base))
            up=el.rotation_difference(mid)
            low=up.inverted()@(toe-el).rotation_difference(e*d-mid)
            rotations[0].append(tuple(up));rotations[1].append(tuple(low))
        motion(ob,None,rotations[0]);motion(dist,None,rotations[1])
    print('Foot reach, stance only (mm)',len(contacts),np.percentile(contacts,[50,95,99,100]))
    return root
