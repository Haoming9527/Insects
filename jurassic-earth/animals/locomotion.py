"""Bake world-locked feet, analytical inverse kinematics and forward axial chains.
Transforms are skinning deltas in armature space, converted to local bone channels
so all constraints are editable in ordinary Blender without a Python driver.
"""
from animals.skeleton import *
from world.hydrology import ground
from math import exp, radians as rad
def window(t,a,b,c,d):
    return ramp(a,b,t)*ramp(d,c,t)
def ik(a,b,l1,l2,bend,minangle=.11):
    delta=b-a;r=delta.length;d=delta.normalized()
    r0=min(l1+l2-.002,max(abs(l1-l2)+.002,r))
    u=(l1*l1-l2*l2+r0*r0)/(2*r0)
    h=sqrt(max(0.,l1*l1-u*u))
    n=(bend-d*bend.dot(d)).normalized()
    return a+d*(u*r/r0)+n*max(minangle*l1,h)
def place(a,b,c,d):
    return move(c)@(b-a).rotation_difference(d-c).to_matrix().to_4x4()@move(-a)
def root_transform(agent,t):
    d,pt,yaw=agent.pos(t)
    return move(pt)@rot('Z',yaw)@Matrix.Scale(agent.size,4)
def actions(a,t):
    p=a.p;ind=a.ind
    sp=a.seed; w=t*.85+sp
    feed=0.;take=0.;focus=0.;mouth=.016+.008*sin(t*2+sp)
    yaw=.11*sin(.61*w)+.045*sin(1.14*w)
    pitch=-.043+.034*sin(w)
    tilt=.025*sin(t*1.4+sp)
    if ind==0:
        feed=window(t,39.7,43.8,48.21,51.43)
        take=window(t,44.52,45.38,46.0,47.2)
        focus=window(t,29,33,37.1,39.6)
        mouth+=.202*window(t,43.18,44.25,44.51,44.92)+.087*window(t,45.52,45.88,46.01,46.31)+.061*window(t,46.48,46.86,47.1,47.38)
        pitch+=-.178*feed+.034*take+.034*focus
        yaw=yaw*(1-feed)-.074*feed-.17*focus+.045*take
        tilt+=.147*feed+.017*sin(t*5)*feed
    elif ind==1:
        pitch+=-.242*window(t,37,43,48,51)-.476*window(t,59,68,76,80)
        sip=window(t,74.36,75.49,78.16,79.81)
        pitch=pitch*(1-sip)-(.524+.004*sin(8*t))*sip
        yaw*=1-.81*sip
        yaw+=-.219*window(t,43,45,50,56)
    elif ind==2:
        pitch-=.37*window(t,54,58,68,71)
        yaw-=.23*window(t,55,61,71,75)
    elif ind==3:
        pitch-=.6*window(t,61,68,73,78)
    pitch-=.12*window(t,78.93 if ind==1 else 76,82,86,90)
    if p['kind']=='Stegosaurus':
        feed=window(t,54,56,60,62)
        pitch=-.18+.139*sin(1.8*w)+.15*window(t,58,59.1,59.9,60.8)
        yaw+=.13*sin(1.46*w)
        mouth=.038+(.056+.053*sin(t*6.7-.64))*feed
        rest=window(t,98.,102.,110.,113.)
        pitch=pitch*(1-rest)-.126*rest
        yaw=yaw*(1-rest)+.32*rest
        mouth*=1-rest
    if p['kind']=='Camarasaurus':
        pitch+=.104*window(t,29.,36.,51.,54.)
        mouth+=.094*window(t,35.,37.,48.,51.)*(1+sin(t*2.91))
    if p['kind']=='Allosaurus':
        scan=window(t,66.,68.73,71.,73.44)
        pitch=.046*sin(1.08*w)-.135*scan-.11*window(t,80,83.6,86,88)
        yaw=.124*sin(w*.74)+.194*scan-.146*window(t,71,71.9,73,75)
        tilt+=.046*scan
        mouth=.004+.093*window(t,67.86,69.43,70.3,71.74)+.009*(1+sin(t*2+sp))+.008*window(t,84.4,85.5,86,87)
    return pitch,yaw,tilt,mouth,feed,take
def pose(sk,a,t):
    p=a.p;ind=a.ind
    d,pt,yaw=a.pos(t)
    base=move(pt)@rot('Z',yaw)@Matrix.Scale(a.size,4)
    inv=base.inverted()
    zscale=p['hip']/2.91
    biped=p['kind']=='Allosaurus'
    sp=float(np.interp(t,a.time,a.trace[:,1]))
    intensity=ramp(0,.41,sp)
    cyc=(d/a.stride+.16)*2*pi
    inclination=0.
    # The axial skeleton follows the bank and shares support among planted limbs.
    forward=V((cos(yaw),sin(yaw),0))
    def terrain(x):
        pos=pt+forward*(x*a.size)
        return (ground(pos.x,pos.y)-pt.z)/a.size
    dzf=terrain(p['chest'])
    inclination=-math.atan2(dzf,p['chest'])
    sway=.071*sin(cyc)*intensity+.014*sin(t*1.36+a.seed)
    heave=intensity*(.029*sin(2*cyc-.56)-.099)+.011*sin(1.43*t+a.seed)
    if ind==4:heave-=.842*window(t,99.37,102.73,110.54,111.49)
    if biped:
        heave*=.56;sway*=1.45;inclination*=.25
    translation=V((-.016*cos(2*cyc)*intensity,sway,heave))*zscale
    root=move(translation)@pivot(V((0,0,p['hip'])),
        rot('Y',inclination+.009*intensity*sin(2*cyc+.36))@rot('Z',.021*intensity*cos(cyc-.82))@rot('X',.014*sin(cyc+.38)*intensity))
    pose={'sacrum':root}
    pitch,pan,tilt,mouth,feed,take=actions(a,t)
    for n in sk.chains['dorsal']:pose[n]=root
    for part in p['joints']:
        for s in [-1,1]:
            proxy,q,u=a.foot(part,s,d)
            # Settle a free limb when decelerating to standstill.
            proxy.z=ground(proxy.x,proxy.y)+(proxy.z-ground(proxy.x,proxy.y))*intensity
            n=part+'.'+side(s)
            chain=sk.chains[n]
            points=[sk.bones[c][0] for c in chain]+[sk.bones[chain[-1]][1]]
            if ind==4:
                # The limbs fold outward as the breast descends to the sand.
                # Shift the supporting feet in opposing directions to make
                # space under the abdomen before the animal settles.
                fold=window(t,98.71,102.14,110.63,111.49)
                proxy+=forward*(fold*(.163 if part=='fore' else -.07))+Y*s*.112*fold
                proxy.z=ground(proxy.x,proxy.y) if fold>.001 else proxy.z
            angle=(.215*sin(pi*u*1.33)+.085*sin(pi*u*2))*sin(pi*u)*intensity
            # A digitigrade metatarsus folds further when it clears the ground.
            toe=inv@proxy+Z*points[-2].z
            foot=move(toe)@rot('Y',angle)@move(-points[-2])
            ankle=foot@points[2]
            attach=root@points[0]
            if biped and part=='hind':
                angle=.21*cos(2*pi*q)*intensity+.31*sin(pi*u)
                anklerot=move(toe)@rot('Y',angle)@move(-points[-2])
                ankle=anklerot@points[2]
            bend=V((1 if part=='hind' else -1,s*(.115 if part=='hind' else .22),0))
            l1=(points[1]-points[0]).length;l2=(points[2]-points[1]).length
            if ind==4:bend+=Y*s*fold*(.486 if part=='hind' else .619)
            knee=ik(attach,ankle,l1,l2,bend,.10)
            pose[chain[0]]=place(points[0],points[1],attach,knee)
            pose[chain[1]]=place(points[1],points[2],knee,ankle)
            pose[chain[2]]=anklerot if biped and part=='hind' else foot
            pose[chain[3]]=foot
    # Articulate from the neck root. A changing bend over 15 joints preserves neck length.
    last=root
    neck=sk.chains['cervical']; L=len(neck)
    for i,n in enumerate(neck):
        a0,b=sk.bones[n]
        f=(i+.5)/L
        h=(.6+1.6*sin(pi*f))
        straight=pitch*min(1,1.8*f)-inclination*f*.65
        steer=pan*(.72+.42*f)+.012*sin(cyc-.8*f)*intensity
        secondary=.013*sin(2*cyc-1.5*f)*intensity+.009*cos(t*1.32+a.seed-1.35*f)
        m=move(last@a0)@rot('Z',steer*min(1.,f*4))@rot('Y',-straight+secondary)@rot('X',.035*sin(t+a.seed+2*f))@move(-a0)
        pose[n]=last=m
    a0=sk.bones['skull'][0]
    last=move(last@a0)@rot('Z',pan*1.37+.051*cos(t*1.67+a.seed))@rot('Y',tilt-.49*pitch)@rot('X',.045*sin(t*1.13+a.seed))@move(-a0)
    pose['skull']=last
    pose['jaw']=last@pivot(sk.bones['jaw'][0],rot('Y',mouth))
    gaze=.052*sin(t*1.861+a.seed)+.14*window(t,67,67.22,69.1,69.27)-.09*window(t,70.73,70.91,71.4,71.73)
    for s in [-1,1]:
        n='gaze.'+side(s)
        pose[n]=last@pivot(sk.bones[n][0],rot('Z',gaze)@rot('X',s*.055*sin(t*.72+a.seed)))
        n='naris.'+side(s)
        pose[n]=last@pivot(sk.bones[n][0],rot('Y',.092*sin(t*1.31+a.seed))@Matrix.Scale(1+.067*sin(t*1.31+a.seed),4,Z))
    tail=sk.chains['tail'];last=root
    for i,n in enumerate(tail):
        a0,b=sk.bones[n];f=(i+.5)/len(tail)
        sweep=.086*sin(.50*t+a.seed-4.88*f)+.048*sin(cyc-6.81*f)*intensity+.044*sin(t*.26+ind-6*f)
        if p['kind']=='Stegosaurus':sweep+=.153*sin(t*.93-2.2*f)
        rise=.032*cos(.816*t-6*f+a.seed)*f+.012*intensity*sin(2*cyc-6*f)
        if a0.z<1.85:rise+=.038
        last=move(last@a0)@rot('Z',sweep*(.36+1.4*f))@rot('Y',rise+inclination*(1-f)**5)@move(-a0)
        pose[n]=last
    if biped:
        for s in [-1,1]:
            n="Humerus."+side(s)
            pose[n]=root@pivot(sk.bones[n][0],rot("Y",s*.104*sin(cyc)*intensity+.031*sin(t*1.49+a.seed)))
            m="Carpus."+side(s)
            pose[m]=pose[n]@pivot(sk.bones[m][0],rot("Y",.061*cos(1.255*t+s*.31)))
    return base,pose

def bake(sk,a,step=4,t0=0,t1=120):
    frames=list(range(frame(t0),frame(t1),step))
    if frames[-1]<frame(t1)-1:frames.append(frame(t1)-1)
    # The batch F-curve writer avoids inserting hundreds of thousands of keys one by one.
    ob=sk.ob
    ob.rotation_mode='QUATERNION'
    ob.scale=(a.size,)*3
    ob.animation_data_create()
    action=ob.animation_data.action=bpy.data.actions.new(a.name+' | gait and attention')
    rows={}
    for f in frames:
        base,mats=pose(sk,a,seconds(f))
        rows.setdefault('',[]).append(tuple(base.translation)+tuple(base.to_quaternion())+(1,1,1))
        for n,m in mats.items():
            parent=sk.parent[n]
            while parent and parent not in mats:parent=sk.parent[parent]
            diff=mats[parent].inverted()@m if parent else m
            loc,q,scale=(sk.inv[n]@diff@sk.rest[n]).decompose()
            rows.setdefault(n,[]).append(tuple(loc)+tuple(q)+tuple(scale))
    for n,data in rows.items():
        v=np.array(data)
        for j in range(1,len(v)):
            if v[j-1,3:7]@v[j,3:7]<0:v[j,3:7]*=-1
        prefix='pose.bones["'+n+'"].' if n else ''
        for j in range(10):
            prop='location' if j<3 else 'rotation_quaternion' if j<7 else 'scale'
            if j>=7 and not n:continue
            default=1 if j>=7 or j==3 else 0
            if np.max(abs(v[:,j]-default))<.00001:continue
            idx=j if j<3 else j-3 if j<7 else j-7
            fc=action.fcurves.new(prefix+prop,index=idx,action_group=n or 'Route')
            fc.keyframe_points.add(len(frames))
            fc.keyframe_points.foreach_set('co',np.column_stack((frames,v[:,j])).astype('f').ravel())
            for pt in fc.keyframe_points:pt.interpolation='LINEAR'
            fc.update()
    ob['Bake interval']=step
    ob['Agent index']=a.ind
    return sk
