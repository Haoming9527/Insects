"""Frontal sclerites and kidney-shaped eyes, based on living anisopterans."""
from scene import *
def shell(m,coat,rng):
    from aerial import pt
    coat+=[mat('Frons • pearl','bbbc74',17,.3),mat('Clypeus','8f953e',17,.34),mat('Subocular plate','645629',17,.38)]
    for j in range(3):
        def band(u,v):
            frac=math.cos(u*1.566)
            w=[2.72,3.93,3.39][j]
            h=[1.23,.625,.924][j]
            z=[.47,-1.316,-2.84][j]-.31*u*u
            return pt([5.22,5.48,5.31][j]-1.181*u*u+1.055*frac**.66*sg(cos(v),.62),
                      u*w,z+h*sg(sin(v),.66)*frac**.55)
        m.patch([[band(u,v) for v in np.arange(32)*pi/16] for u in np.linspace(-1,1,48)],7+j,True,True)
        m.tube([band(u,-.88)+X*.041 for u in np.linspace(-.99,.99,35)],.069,0,7)
    m.tube([(5.42,0,2.37),(5.82,0,1.79),(6.23,0,1.27),(6.32,0,.62)],[.564,.41,.17,.12],0,11)
    m.tube([(5.37-.19*y*y,y,1.72-.037*y*y) for y in np.linspace(-2.63,2.63,24)],.216,0,11)
    for s in [-1,1]:
        def globe(la,u):
            x,y,z=cos(u)*cos(la),sin(u)*cos(la),sin(la)
            cut=1.37*exp(-((z+.11)/.52)**2)*ramp(.2,.71,x)*ramp(.3,-.57,y)
            return pt(1.31+4.29*x-cut+.37*z,s*(3.68+4.33*y-.91*z+.41*x-.63*z*z+.24*cut),1.61+4.69*z-.87*y)
        m.patch([[globe(u,v) for v in np.arange(88)*pi/44] for u in np.linspace(-1.568,1.568,55)],5,True,True,flip=s<0)
        m.tube([(2.18,s*4.14,-2.26),(3.66,s*3.21,-3.18),(4.87,s*1.98,-3.73),(5.29,s*.64,-3.86)],
              [1.31,1.01,.73,.17],3,17)
        for j in range(239):
            y=s*rng.uniform(.0,3.22)
            p=pt(6.17-.19*y*y,y,rng.uniform(-3.21,-2.93))
            d0=pt(rng.uniform(.042,.43),s*rng.uniform(.0,.31),-rng.uniform(.27,1.07))
            m.tube([p,p+d0*.76,p+d0+X*.05],[.022,.01,.001],rng.choice([0,3,4,6]),3)
        for j in range(144):
            y=s*rng.uniform(.0,2.24)
            p=pt(6.08-.23*y*y,y,rng.uniform(.42,1.27))
            m.tube([p,p+pt(rng.uniform(.136,.674),.18*s,rng.uniform(.0,.42))],[.015,.001],rng.choice([0,3,6]),3)
