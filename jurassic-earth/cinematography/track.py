"""Camera choreography. Coordinates are in the same metre datum as the animals."""
from cinematography.lenses import *
from world.close import MACRO,rachis,track
import numpy as np
from scipy.interpolate import PchipInterpolator as SmoothPath,CubicSpline
from math import sin,cos
motion=read('caches/motion.json')
def marker(actor,t,which=0):
    q=min(960.,max(0.,t*8.))
    a,b=math.floor(q),math.ceil(q)
    return V(motion[actor][str(3*a)][which]).lerp(V(motion[actor][str(3*b)][which]),q-a)
def macro(t):
    f=(t-18)/5
    u=track(t)
    target=MACRO+rachis(u)+Z*.0046
    at=target+V((.038-.027*f,-.082-.019*f,.047-.012*f))
    return at,target+V((.002+f*.003,0,0)),64+f*11,23,0
def path(rows):
    a=np.array([[t,*eye,*target,lens,stop,bank] for t,eye,target,lens,stop,bank in rows])
    xyz=SmoothPath(a[:,0],a[:,1:])
    def follow(t):
        v=xyz(t)
        return V(v[:3]),V(v[3:6]),float(v[6]),float(v[7]),float(v[8])
    return follow
def ascent():
    # Guide first camera key to the end of the preceding close-up.
    start=macro(23)
    guide=[
      (23,*start),
      (23.52,(-20.007,-1.152,.665),(-20.028,-1.027,.627),71,22,0),
      (24.1,(-19.978,-1.261,.702),(-20.035,-1.003,.628),56,17,-.017),
      (24.72,(-19.906,-1.404,.723),(-20.052,-.823,.624),43,10,-.025),
      (25.38,(-19.76,-1.577,.662),(-20.229,-.544,.756),33,7,-.023),
      (25.94,(-19.618,-1.614,.593),(-20.082,-.541,.721),31,6.3,-.013),
      (26.43,(-19.587,-1.555,.621),(-20.007,-.541,.733),31,6.3,-.01),
      (27.0,(-19.626,-1.397,.834),(-19.981,-.532,1.176),33,5.6,-.02),
      (27.84,(-19.44,-1.416,1.662),(-19.37,-.49,2.076),32,5.6,-.014),
      (28.66,(-18.92,-1.79,2.42),(-18.38,-.38,2.63),28,5.6,.019),
      (29.41,(-18.76,-2.31,2.815),(-17.53,-.21,2.993),29,6.3,.032),
      (30.36,(-17.348,-2.664,3.002),(-15.77,-.19,3.34),31,6.3,.018),
      (31.44,(-14.67,-2.562,3.316),(-13.24,-.42,3.875),36,5.6,.016),
      (32.39,(-11.18,-2.295,4.053),(-10.45,-.56,4.79),38,5.6,-.029),
      (32.993,(-8.57,-2.356,4.409),(-8.572,-.605,5.115),44,5.6,-.021),
      (33.32,(-7.458,-2.537,4.507),(-7.805,-.474,5.074),49,5.6,-.016),
      (34.48,(-5.78,-2.131,4.454),(-6.503,-.108,4.93),57,4.5,0),
      (35.54,(-4.406,-2.149,4.321),(-5.516,-.151,4.722),54,4.5,.013),
      (36.68,(-3.636,-3.324,5.123),(-5.128,-.461,4.717),43,5.6,.033),
      (37.5,(-3.016,-5.761,6.154),(-6.847,-.446,4.438),34,6.3,.046),
      (38.58,(-2.711,-10.517,8.551),(-9.598,-.261,3.851),28,7.1,.037),
      (39.89,(-3.71,-17.27,14.13),(-11.379,.316,2.934),26,8.,.018),
      (41.20,(-6.077,-26.86,22.354),(-10.733,6.529,3.441),24,8.,.012),
      (43.,(-9.279,-46.96,35.36),(-6.713,40.46,5.053),20,8.,0.)]
    return path(guide)
def feeding(t):
    h=marker('Ochre',t)
    jaw=marker('Ochre',t,1)
    tgt=h.lerp(jaw,.491)+V((-.019,0,-.016))
    eye=V((-.716+.037*(t-43),-2.31,3.78+.037*(t-44)))
    return eye,tgt,61,6.3,.003
def prelude(t):
    f=(t-12)/6.
    return (-56+9*f,-117+16*f,45+12*f),(113+5*f,336,55+6*f),30.,8.,-.005
def grazer(t):
    return (-8.64-.171*(t-55),-31.75,1.256),(-12.31+.079*(t-55),-21.39,1.927),39.+(t-55)*.786,3.8,0.
def forest_watch(t):
    x=35.53+(marker('Ember',t,2).x-36.316)*.961
    return (26.18,1.20,1.356),(x,11.96,1.82),56.,4.5,0.
def predator(t):
    h=marker('Ember',t)
    f=(t-67)/7.
    eye=V((29.353-.27*f,5.451+.36*f,2.36+.18*f))
    return eye,h+V((.057,.018,-.159)),99.+15*f,4.5,0.
def storm(t):
    u=(t-74)/3.58
    return (-18.+4*u,-84.,28.3-2*u),(7,58,41+19*u),23,9.,0.
def rain(t):
    if t<83.33:return (7.37,-16.73,.21),(11.07,6.14,1.112),59.,5.6,0
    head=marker('Ember',t)
    return (29.44,9.67+.05*(t-84),2.936),head+V((-.273,0,-.046)),72.,4.5,0.
def sunset(t):
    return (7.912,54.742,1.663),(10.7,0.,1.669),72.,8.,0.
def sleep(t):
    return (-3.62,-27.9,1.07),(-7.023,-21.63,1.74),36.5,4.,0.
def cut(s,name,begin,end,callback,step=1):
    c=lens(name);c.data.clip_start=.0017
    c['Shot in']=frame(begin);c['Shot out']=frame(end)-1
    c['Duration (s)']=round(end-begin,4)
    f0,f1=frame(begin),frame(end)-1
    mark=next((m for m in s.timeline_markers if m.frame==f0),None) or s.timeline_markers.new(name,frame=f0)
    mark.name=name
    mark.camera=c
    poses={}
    for f in range(f0,f1+1,step):
        t=seconds(f)
        pose=callback(t)
        at,tgt,fl,stop,roll=pose[:5]
        look(c,at,tgt,fl,stop,roll,pose[5] if len(pose)>5 else None)
        if callback is macro:
            # Pull onto the near compound eye. Ease back to the bead and the
            # midrib before the shared first camera position of the rise.
            c.data.dof.focus_distance-=.00247*ramp(22.95,21.71,t)*ramp(17.86,18.74,t)
        for prop,owner in [('location',c),('rotation_quaternion',c),('lens',c.data),('focus_distance',c.data.dof),('aperture_fstop',c.data.dof)]:
            owner.keyframe_insert(data_path=prop,frame=f)
        poses[f]=[list(at),list(tgt),fl,stop,roll]
    return poses
def direct(s,callbacks=None):
    table={12:prelude,18:macro,23:ascent(),43:feeding,55:grazer,67:forest_watch,71+8/24:predator,74:storm,80:rain,95:sunset,103:sleep}
    # The rain sequence contains an insert on the watching animal.
    table[83.33333333]=rain
    if callbacks:table.update(callbacks)
    titles={t:n for t,n,_ in edit}
    titles[83.33333333]='Under the canopy'
    titles[71+8/24]='Behind the fronds'
    titles[77+5/24]='First drops'
    titles[55]='On the plates'
    titles[56+20/24]='Browsing low'
    titles[103]='Reed margin'
    titles[105+15/24]='Nocturne'
    times=sorted(set(titles)|set(table)|{120})
    poses={}
    for a,b in zip(times,times[1:]):
        if a not in table:continue
        poses.update(cut(s,titles.get(a,'Camera'),a,b,table[a]))
    assert set(poses)==set(range(1,2881))
    edit_map=sorted([{'frame':k.frame,'shot':k.name,'camera':k.camera.name,'last':k.camera['Shot out']} for k in s.timeline_markers if k.camera],key=lambda d:d['frame'])
    for i,shot in enumerate(edit_map):
        assert shot['last']==(edit_map[i+1]['frame']-1 if i+1<len(edit_map) else 2880)
    (ROOT/'caches/edit_map.json').write_text(json.dumps(edit_map,indent=2))
    s.frame_set(829)
    (ROOT/'caches/camera.json').write_text(json.dumps(poses))
