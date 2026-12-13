"""Film back 36 mm. Optical centres and tracking marks are in set millimetres."""
from scene import *
import aerial as a,traveller as b
from aerial import B,D,other
cuts=[
 (0,'Dew in the half light'),(4.8,'Feelers'),(8.6,'Through the moss'),(12,'The clearing'),
 (18,'Purchase'),(21.6,'Verdigris'),(26,'The ascent'),(30.5,'Four wings'),
 (35.6,'False eyes'),(38.125,'First flight'),(43.1,'Across the sun'),(49,'The pool'),(52.2,'On watch'),
 (56.3,'A mosaic of eyes'),(59.875,'Pursuit'),(66.8,'Skimming the water'),(72,'Banking'),
 (77.6,'Cloudburst'),(82.2,'Shelter'),(87.7,'A break in the weather'),(92.5,'Light through silk'),
 (97,'Over the pool'),(103,'Afterglow'),(108.2,'Under the canopy'),(113.5,'Nightfall')]
def interval(t):
    k=max(i for i,(t0,_) in enumerate(cuts) if t>=round(t0*24)/24.)
    t0,name=cuts[k];t1=cuts[k+1][0] if k+1<len(cuts) else 120.
    return k,clamp((t-t0)/(t1-t0))
def take(t):
    k,f=interval(t);u=smooth(f);h=.65*f+.35*u
    p,rot=b.world(min(t,32.95))
    x=p+rot@X*6.67+Z*3.8-Y*2.25
    l=a.pose(t,False)[0];d=a.pose(t,True)[0]
    # radius, azimuth, elevation, field width, max CoC as fraction of image width
    def lens(target,r,az,el,w,blur,focus=0,roll=0):
        az*=pi/180;el*=pi/180
        dir=V((cos(az)*cos(el),sin(az)*cos(el),sin(el)))
        pos=target+dir*r
        # Slow mechanical breathing with independent position and view axes.
        pos+=V((sin(1.9*t),sin(2.23*t+.6),sin(1.31*t-.5)))*w*.00214
        target=target+V((sin(2.7*t+.7),sin(1.41*t+3)*.3,sin(2.93*t)))*w*.00133
        return [*pos,*target,w/r,r+focus,blur,roll]
    if k==0:
        pt=V((-63.5,-8.46,b.top(-63.5,-8.46)+1.19))
        shift=ramp(.74,4.47,t)
        return lens(pt.lerp(x,shift)+V((.3,.06,.35)),32+5*h,-21-36*h,10+6*f,19.6+5.9*h,.043,.84-1.9*shift)
    if k==1:return lens(x+V((.8,.74,.0)),23,-24-22*h,16-7*h,16.4+4*h,.024,-.9+h*.41)
    if k==2:return lens(p+V((4,0,3.21)),48,-111+h*39,8+13*h,46-h*6,.021)
    if k==3:return lens(V((-148,1150,531+6*h)),1270,-90+6*f,-13.-.33*f,1850-133*f,.004,740)
    if k==4:return lens(p+V((3,-4.48,1.19)),22,-87+29*h,6.6,16.2-2.6*f,.024,-1)
    if k==5:return lens(p+V((1.4,0,3.9)),35,-135+69*h,46+15*h,34.+4*h,.022,0,.074*sin(h*3))
    if k==6:
        e=V((8,0,3))
        return lens((p+e).lerp(B+Z*4,u),66+146*h,-63+42*h,14+22*h,51+180*h,.022)
    if k==7:return lens(B-X*7,234,-27-29*h,52+29*h,241-12*h,.015)
    if k==8:return lens(B+V((-2,-55,6)),107,-45+h*38,69-11*h,72-9*h,.022)
    if k==9:
        pull=ramp(39.56,42.66,t)
        return lens(l+Z*(-5+9*pull)+Y*(11*pull),95+146*pull,-76-33*h,4+8*pull+7*h,61+190*pull+37*h,.012,-3.5*(1-pull),.024)
    if k==10:return lens(l+X*(7-27*h),247,-103+52*h,20-32*h,256-34*h,.014,-3,-.078*sin(f*pi))
    if k==11:return lens(D+V((3,-27,-37+32*h)),234,-61,3.4+15*h,259-78*h,.012,42-38*h)
    if k==12:return lens(D-X*19,195,-119+41*h,32-14*h,151-23*h,.022)
    if k==13:return lens(D+V((9.5,-2,1.37)),66,-62+29*h,17+10*h,47-13*h,.032,-3.7)
    if k==14:
        pull=ramp(61.18,63.95,t)
        return lens(d-X*(1+12*pull)-Z*(5-5*pull),91+122*pull,-73-47*h,4+pull*(31+8*sin(pi*h)),57+104*pull+38*h,.013,-3+5*pull,.068*sin(3*h))
    if k==15:return lens(d-X*6,250,-119+83*h,4.6+6*h,238-h*16,.012,0,.06*cos(pi*h))
    if k==16:
        close=ramp(74.4,76.7,t)
        return lens(d-Z*(5*close),202-113*close,16+62*h,61-26*h-31*close,224-45*h-119*close,.012,-3*close)
    if k==17:return lens(D-X*5,162,-37-19*h,15+31*h,113+22*h,.019)
    if k==18:return lens(x+X*2,38,-39+31*h,21-14*h,28-9*h,.033,-1.27)
    if k==19:
        skim=ramp(87.75,89.21,t)*ramp(91.32,90.14,t)
        return lens(l+X*9-Z*4*skim,168,-78+21*h,19-14*h-18*skim,133+95*h-65*skim,.016,-4*skim)
    if k==20:return lens(l,224,-104+45*h,37-34*h,211+13*h,.022)
    if k==21:return lens(l+Y*14,338,-81+37*h,18+19*h,312+132*h,.014)
    if k==22:return lens(D-X*8,205,-148+62*h,7+22*h,164+32*h,.014)
    if k==23:return lens(p+X*4+Z*3.4,51,-109+79*h,31-15*h,47-13*h,.025)
    return lens(V((-71,126,94+29*h)),364+29*h,-81+12*h,16-17*h,562+144*h,.009)
def shoot(s):
    pictures=[take(t) for t in T]
    for j,(time,title) in enumerate(cuts):
        first=round(time*24)
        last=round(cuts[j+1][0]*24) if j+1<len(cuts) else 2880
        name=f'{j+1:02}  {title}'
        data=bpy.data.cameras.new(name)
        data.clip_start=.11;data.clip_end=12400
        data.sensor_width=36.;data.dof.use_dof=True
        cam=obj(name,data,'Expedition lenses')
        track=[];rot=[]
        for i in range(first,last):
            row=pictures[i];track.append(row[:3])
            q=(V(row[3:6])-V(row[:3])).to_track_quat('-Z','Y')
            rot.append(tuple(q@Quaternion(Z,row[9])))
            data.lens=36./row[6];data.keyframe_insert('lens',frame=i+1)
            data.dof.focus_distance=row[7];data.dof.keyframe_insert('focus_distance',frame=i+1)
            data.dof.aperture_fstop=max(.1,data.lens*.001/(row[8]*row[6]))
        motion(cam,track,rot,1,first)
        marker=s.timeline_markers.new(name,frame=first+1);marker.camera=cam
        if not j:s.camera=cam
    return pictures,cuts
