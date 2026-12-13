# Detailed shell variant for the millimetre set. Shared leg proportions live in animals/beetle.py.
from scene import *
from animals.beetle import xyz,hispid
mm=1.
def body(skin,col,root):
    m=Mesh()
    rng=Random(452)
    m.bulb(xyz(-1.,0,2.84),xyz(7.2,3.94,1.89),1,43,21)
    for s in [-1,1]:
        def case(u,a,ridge=0):
            x=-2.1+6.31*sin(u)
            re=.97+.097*cos(2.1*u+.55)
            flute=.052*sin(37.75*a+.55*sin(u+.5))+.016*sin(76*a+.8*sin(u))
            bulge=(ridge+flute)*(.39+.61*cos(u))
            return xyz(x,s*(.041+(4.38*re+bulge)*cos(u)*sin(a)),
                3.31+(3.83+bulge)*cos(u)*cos(a)-.21*sin(u)*cos(u))
        rows=[[case(u,a) for a in np.linspace(0,1.736,124)] for u in np.linspace(-.499*pi,.499*pi,67)]
        m.patch(rows,0,flip=s<0)
        for q in [.011,1.683]:
            m.tube([case(u,q,.011) for u in np.linspace(-1.54,1.41,56)],[mm*.059]*56,3 if q>1 else 1,7)
        # The rows of pits follow the easing and transverse fluting of the shell.
        for j in range(9):
            a=.121+2*pi*j/37.75
            for k in range(27):
                u=-1.208+2.293*(k+rng.random()*.35)/27
                pt=case(u,a-.014*sin(u+.5),-.012)
                r=rng.uniform(.026,.064)
                m.bulb(pt,xyz(r*1.56,r*.71,r*.71),5,6,4)
                if j>5 and rng.random()<.127:
                    d=xyz(-.082,s*rng.uniform(.052,.14),.128)
                    hispid(m,pt,pt+d-xyz(.069,0,.032),d,h=.011)
        # Plates and small spiracles on the exposed edge of the abdomen.
        for j in range(5):
            x=-5.88+j*1.33
            w=(1-((x+1.)/7.85)**2)**.5
            m.bulb(xyz(x,s*3.89*w,2.654),xyz(.697,.303,.585),1,16,8,e=.873)
            m.bulb(xyz(x-.058,s*(3.90*w+.277),2.646),xyz(.162,.04,.069),5,11,7)
        # Rim around the compound eye, palps and inward hooked mandibles.
        m.bulb(xyz(6.427,s*2.162,3.587),xyz(1.64,1.024,1.48),1,38,21,e=.838)
        m.bulb(xyz(6.525,s*2.285,3.681),xyz(1.42,1.04,1.33),2,48,26,e=.93)
        mand=[xyz(7.41,s*1.29,2.5),xyz(8.14,s*1.51,2.31),xyz(8.94,s*1.36,2.16),xyz(9.31,s*1.03,2.22),xyz(9.61,s*.423,2.42)]
        m.tube(mand,[mm*r for r in [.41,.451,.266,.166,.027]],1,11)
        m.tube([mand[2],mand[2]+xyz(.17,-s*.47,.085)],[.00019,.000013],3,8)
        for k in range(2):
            pt=xyz(7.47+k*.38,s*(1.36-.418*k),2.43-.311*k)
            m.tube([pt,pt+xyz(.366,s*.6,-.174),pt+xyz(.989,s*.841,-.03),pt+xyz(1.657,s*.7,.214)],
              [mm*r for r in [.161,.129,.079,.024]],1,8)
        for i in range(14):
            pt=xyz(7.71+.6*rng.random(),s*rng.uniform(.4,1.47),rng.uniform(2.6,3.58))
            d=xyz(.47,s*.23,rng.uniform(-.14,.22))
            hispid(m,pt,pt+d,d)
    # Flattened pronotal disc. Outer margins overhang the cervical membrane.
    rows=[]
    for i,t in enumerate(np.linspace(-1.568,1.568,47)):
        x=4.01+2.48*sg(sin(t),.78)
        w=(3.964-.588*sin(t))*sg(cos(t),.71)
        row=[]
        for ang in np.linspace(0,2*pi,85)[:-1]:
            y=w*sg(cos(ang),.82)
            z=3.836+2.293*sg(cos(t),.69)*sg(sin(ang),.77)
            z+=.138*exp(-((abs(y)-w*.885)/.236)**2)-.084*exp(-(y/.265)**2)
            row.append(xyz(x,y,z))
        rows.append(row)
    m.patch(rows,0,True,True)
    m.bulb(xyz(6.88,0,3.62),xyz(1.895,2.48,1.642),1,39,26,e=.871)
    m.bulb(xyz(8.24,0,3.06),xyz(.731,1.548,.441),1,36,17,e=.85)
    for s in [-1,1]:
        # Arcuate frontal ridges, circumocular grooves and the dark joint
        # at the base of each antenna.
        for j in range(6):
            pts=[xyz(6.49+1.78*t,s*(.55+.192*j+.27*sin(t*3)),5.16-.74*t*t-.047*j-.022*j*j) for t in np.linspace(0,1,20)]
            m.tube(pts,np.linspace(.072,.021,20),3 if j in [0,4] else 1,6)
        for k in range(61):
            u=rng.uniform(0,1);a=rng.uniform(-.84,2.76)
            p=xyz(6.515+1.51*cos(a),s*(2.32+.129*u),3.62+1.386*sin(a))
            t=xyz(.073,s*.12,.041+u*.122)
            hispid(m,p,p+t,t,h=.014)
        m.bulb(xyz(7.76,s*1.65,3.61),xyz(.503,.466,.538),5,20,10)
        for j in range(13):
            t=(j+.5)/13
            a=xyz(8.87-.59*t*t,s*t*1.43,2.94+.23*t)
            d=xyz(rng.uniform(.132,.424),s*rng.uniform(.02,.072),rng.uniform(-.196,.02))
            hispid(m,a,a+d,d,4,h=.015)
        for j in range(5):
            x=j*.8-2.
            m.tube([xyz(x-1.5*(1-t)**2,s*(2.39+1.71*t),1.418+1.12*t) for t in np.linspace(0,1,14)],.069,1,6)
        # Longitudinal margins of the two elytra.
        def seam(u):
            return xyz(-2.1+6.31*sin(u),s*(.037+4.39*(.97+.097*cos(2.1*u+.55))*cos(u)),3.28-.215*sin(u))
        m.tube([seam(u) for u in np.linspace(-1.53,1.44,51)],.053,3,6)
    ob=m.build('Verdigris • elytra, palps and eyes',skin,col)
    ob.parent=root
