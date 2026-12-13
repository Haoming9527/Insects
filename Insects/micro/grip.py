"""Articulated flight legs. Lengths and perch coordinates are in millimetres.
Each pair has a release and a contact time on the slowed film clock.
Only the planted tips are fixed to the set. Free legs follow the thorax."""
from scene import *

# (launch, settle) in seconds. The lacewing changes perches on its first flight.
TRIPS=(((38.6,57.),(89.2,110.)),((60.45,77.54),))
rise=[PchipInterpolator([-.36,0,.11,.29,.45,.74,1.46],[0,-.86,-.55,1.83,3.96,6.5,11.]),
      PchipInterpolator([-.32,0,.15,.32,.6,.95,1.46],[0,-.28,.12,1.55,4.15,8.,13.])]
arrival=PchipInterpolator([-.48,-.12,0,.25,.63,1.,1.9],[0,-.58,0,1.76,4.42,6.8,12.])
def near_perch(t,d,p,angles,pads):
    """Preload the supporting legs, lift clear of the twig and absorb impact."""
    for j,(leave,land) in enumerate(TRIPS[d]):
        u,v=t-leave,land-t
        if -.36<u<1.46:
            z=float(rise[d](max(u,rise[d].x[0])))
            blend=ramp(.39,1.40,u)
            local=pads[j]+V((.36*z,0,z))
            pitch=(-.011 if d else -.023)*z
        elif -.48<v<1.90:
            z=float(arrival(v))
            blend=ramp(.31,1.86,v)
            local=pads[j+1]+V((-.32*z,0,z))
            pitch=-.021*z
        else:continue
        p=local.lerp(p,blend)
        angles=(angles[0]*blend,pitch*(1-blend)+angles[1]*blend,angles[2]*blend)
    # Very small weight transfers at rest, compensated by the knees.
    still=1.-max(ramp(a-.4,a,t)*ramp(b+.5,b,t) for a,b in TRIPS[d])
    p.z+=still*(.145*sin(t*3.19)+.073*cos(t*4.34))
    return p,(angles[0]+still*.024*sin(2.65*t),angles[1]+still*.013*cos(3.16*t),angles[2])

def grip_point(i,s):
    # Same centres, taper and shallow upward bend as the perch in shore.py.
    x=(10.65,.64,-10.43)[i]+s*(.24,-.26,.37)[i]
    y=s*(2.12,2.37,2.47)[i]
    radius=np.interp(x,[-21,4,17],[3.97,3.77,3.55])
    z=-13.23+min(0,(x-4)*.016)+sqrt(radius**2-y*y)
    return V((x,y,z+.075))

def timing(d,i,s):
    release=((.132,.255,.35),(.125,.205,.293))[d][i]+s*.013
    contact=((.242,.172,.104),(.105,.181,.261))[d][i]+s*.016
    return release,contact

def chain(d,i,s,poses,pads):
    h=V(((4.36,.12,-4.42)[i],s*(2.78,3.04,2.96)[i],(-3.44,-3.78,-3.41)[i]))
    foot=grip_point(i,s)
    sole=V(((1.56,.42,-1.59)[i],-s*1.91,-1.06))
    a,b=[(6.24,5.72),(6.42,6.56),(7.46,7.81)][i]
    pole=V(((.84,-.11,-.96)[i],s,.08))
    def bend_knee(tip,last,direction):
        axis=tip-last
        n=axis.length
        assert abs(a-b)<n<a+b,(d,i,s,n)
        unit=axis/n
        along=(n*n+a*a-b*b)/(2*n)
        bend=(direction-unit*direction.dot(unit)).normalized()
        upper=unit*along+bend*sqrt(max(0,a*a-along*along))
        return upper,axis-upper,last

    # Two-link inverse kinematics. The tarsus is oriented in twig space.
    def hold(pose,pad,shift=0.):
        p,r=pose
        back=Euler(r).to_quaternion().inverted()
        point=foot+V((.48*shift,1.12*s*shift,1.54*shift))
        tip=back@(point+pad-p)-h
        last=back@(sole+V((0,s*.52*shift,-.3*shift))).normalized()*sole.length
        return bend_knee(tip,last,pole)
    rest=hold((pads[0],(0,0,0)),pads[0])
    release,contact=timing(d,i,s)
    arcs=[]
    for j,(a0,b0) in enumerate(TRIPS[d]):
        first=round((a0+release)*24)
        last=round((b0-contact)*24)
        arcs.append((first,last,hold(poses[first],pads[j]),hold(poses[last],pads[j+1])))
    def v(x,y,z):return V((x,y*s,z))
    # Free poses use independent joint directions, with no change in link length.
    # Dragonfly forelegs fold behind the head. Lacewing hindlegs trail aft.
    if d:
        folded=[(v(5.4,2.2,-2.8),v(-4.9,-.7,2.15),v(-.64,-.36,1.9)),
                (v(4.9,1.85,-3.91),v(-6.1,-1.9,.88),v(-1.87,-.27,.8)),
                (v(5.31,1.23,-5.39),v(-7.1,-1.84,2.7),v(-2.1,.15,1.19))][i]
    else:
        folded=[(v(4.15,3.62,-2.73),v(-4.25,-1.08,-3.11),v(-2.46,-.36,.69)),
                (v(1.5,3.43,-4.76),v(-6.22,-1.71,-.51),v(-2.32,-.45,.97)),
                (v(-4.84,4.04,-3.34),v(-6.96,-3.2,.73),v(-2.14,-.47,1.1))][i]
    extend=(v(3.3-3.53*i,3.82,-4.9),v(-1.16-1.8*i,-1.7,-6.21),v(-1.65,-.42,-2.1))
    reach=(v(4.6-3.88*i,4.17,-3.57+.46*i),v(2.24-2.41*i,-2.35,-5.23),v(1.66-1.59*i,-.7,-2.12))
    def local(frame,t):
        pad=pads[0]
        for j,(begin,end,off,on) in enumerate(arcs):
            if frame<begin:break
            if frame>end:
                pad=pads[j+1];continue
            u,v=(frame-begin)/24,(end-frame)/24
            phase=(3.15 if d else 2.29)*t-.73*i+.33*s
            # Tarsal hooks lag behind the knee, particularly on release.
            result=[]
            for q,f in enumerate(folded):
                lag=.039*q
                r=ramp(.14+lag,.54+.058*i+lag,u) if d else ramp(.25+lag,.83+.074*i+lag,u)
                r*=ramp(.15+.033*(2-q),(.61 if d else .87)+.039*(2-q),v)
                sweep=Euler((s*(.048*sin(phase)+.31*poses[frame][1][0]),
                             (.049 if d else .095)*cos(phase-.48*q)+.21*poses[frame][1][1],
                             s*.047*sin(.78*phase+.3*q))).to_quaternion()
                if u<v:
                    free=off[q].normalized().slerp(extend[q].normalized(),ramp(0,.238+lag,u))
                else:
                    free=on[q].normalized().slerp(reach[q].normalized(),ramp(0,.28+lag,v))
                result.append(free.slerp(sweep@f.normalized(),r))
            # Curve the toes over the bark rather than rotating them through it.
            # Re-solve both links in the instantaneous bend plane to preserve reach.
            age=min(u,v)
            if age<.42:
                p,e=poses[frame]
                R=Euler(e).to_quaternion()
                pad=pads[j+int(v<u)]
                last=result[2]*sole.length
                free=p-pad+R@(h+result[0]*a+result[1]*b+last)
                k=ramp(0,.42,age)
                world=foot.lerp(free,k)
                world.z+=1.76*sin(pi*k)
                return bend_knee(R.inverted()@(world+pad-p)-h,last,result[0])
            return result
        adjust=0.
        # One foot at a time loosens its grip and re-seats. No motion while loaded.
        for k,at in enumerate((54.27,58.7,81.16,103.9) if d else (32.9,36.12,86.72,88.3)):
            if (i,s)==((0,-1),(1,1),(2,-1),(0,1))[k]:
                adjust+=ramp(at,at+.19,t)*ramp(at+.48,at+.19,t)
        return hold(poses[frame],pad,adjust)
    rotations=[[],[],[]]
    for frame,t in enumerate(T):
        vecs=local(frame,t)
        turns=[x.rotation_difference(y) for x,y in zip(rest,vecs)]
        rotations[0].append(tuple(turns[0]))
        for k in (1,2):rotations[k].append(tuple(turns[k-1].inverted()@turns[k]))
    return h,rest,rotations

def build(d,poses,pads,coat,root,col):
    for s in (-1,1):
        for i in range(3):
            label=('D' if d else 'K')+(' L' if s>0 else ' R')+str(i+1)
            hip,parts,angles=chain(d,i,s,poses,pads)
            parent=root
            for j,axis in enumerate(parts):
                m=Mesh()
                thick=(.864,.472,.247)[j]
                m.bulb((0,0,0),(.99*thick,)*3,3,14,9)
                if j<2:
                    m.tube([axis*v for v in (0,.078,.21,.47,.77,.91,1)],
                           np.array([.68,.95,1,.91,.78,.69,.61])*thick,0,12)
                    m.bulb(axis,(thick*.681,)*3,3,14,9)
                    if j==1:
                        for k in range(9):
                            p=axis*(k+.57)/9.7
                            sp=V((.38,s*(.73 if k%2 else -.85),-.72))
                            m.tube([p,p+sp*.74,p+sp],[.088,.041,.004],0,5)
                else:
                    def ankle(t):return axis*t+Z*(.19*sin(pi*t))
                    for k in range(4):
                        m.tube([ankle((k+l)/4) for l in (0,.37,.84,1)],
                               [.168,.228,.197,.148],0,9)
                    for k in [-1,1]:
                        off=V((k*.21,s*.07,.025))
                        m.tube([ankle(.89),axis+off+Z*.12,axis+off,axis+off*.56-Z*.13],
                               [.13,.101,.066,.008],3,7)
                ob=child(m,label+' • '+('femur','tibia','tarsus')[j],coat,parent,hip,col)
                motion(ob,None,angles[j])
                parent=ob;hip=axis
