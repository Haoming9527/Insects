"""Deterministic, low-frequency state simulation with directed editorial beats.
A lane is a slowly bending ground path parameterised by signed arc length.
The herd has offset routes to maintain spacing at the crossing.
"""
from project import *
from geometry import *
from world.hydrology import ground,bank
from math import sin,cos,sqrt
from random import Random
import numpy as np
# Species, identity, phenotype, size, anchor t, anchor hip XY, heading, curvature,
# intended speeds in m/s. Speeds are reached over time with bounded acceleration.
cast=[
 ('D','Ochre',0,1.,25.92,(-23.26,0.),0.,.0009,[(0,0),(10,.63),(21,.846),(39,.846),(40.9,0),(56,0),(57.4,.67),(73,.72),(75,0),(90,0),(93,.67),(108,.56),(110,0)]),
 ('D','Flint',1,.91,51.78,(.18,10.4),-.12,.0017,[(0,0),(13,.64),(29,.764),(47,.682),(54,.85),(59,0),(88,0),(90,.53),(100,.61),(104,0)]),
 ('D','Silt',2,.67,30.,(-30.1,5.59),.03,-.002,[(0,.51),(13,.56),(42,.8),(50,.85),(68,.45),(73,0),(89,.21),(97,.72),(107,.74),(111,0)]),
 ('D','Shale',3,1.035,30.,(-31.,-9.),.016,.00077,[(0,0),(15,.8),(34,.69),(49,.73),(70,.46),(74,0),(89,0),(94,.72),(109,.67),(111,0)]),
 ('S','Cinder',4,1.,57.,(-12.4,-21.45),-.06,-.0053,[(0,0),(29,0),(33,.35),(48,.39),(55,.19),(57,0),(61,0),(64,.28),(73,.35),(76,0),(111,0)]),
 ('A','Ember',5,1.,69.,(36.1,12.),3.21,-.013,[(0,0),(35,0),(41,.41),(52,.42),(57,0),(67.8,0),(69.46,.73),(71.48,.75),(73.,0),(112,0)]),
 ('C','Delta',6,1.,48.,(-27.,17.48),-.052,-.0028,[(0,0),(36,0),(41,.31),(59,.36),(67,.1),(72,0),(111,0)]),
]
class Agent:
    def __init__(self,entry,p):
        self.entry=entry
        self.kind,self.name,self.ind,self.size,self.anchor,self.org,self.yaw,self.bend,speeds=entry
        self.p=p
        self.stride=p['stride']*self.size
        self.duty=p['duty']
        self.rng=Random(1581+31*self.ind)
        self.time=np.arange(2882)/24.
        self.intent=np.interp(self.time,*zip(*speeds))
        self.loc=V((*self.org,0))
        self.velocity=min(.4,self.intent[0])
        self.thirst=.54+.07*self.rng.random()
        self.hunger=.41+self.rng.random()*.1
        self.alarm=.04
        self.fatigue=.19
        self.state='rest'
        self.seed=self.rng.random()*9.
        self.traces=[]
        self.d=0.
        self.hold=0.
        self.attention=0.
    def step(self,i,peers):
        t=i/24.
        rain=ramp(76,81,t)*ramp(90,86,t)
        impulse=0.
        if self.name=='Ochre':
            impulse=.30*ramp(67,69,t)*ramp(75,70,t)
        if i%96==0:self.attention=self.rng.uniform(-.035,.035)
        self.alarm+=.042*(max(rain*.47,impulse)-self.alarm)
        self.thirst=min(1.,self.thirst+.00015)
        self.hunger=min(1.,self.hunger+.000103)
        target=self.intent[i]
        # The guide's two landmarks are constrained for cinematography.
        if 2<=self.ind<=3 and target>.01:
            target*=1+.052*sin(.37*t+self.seed)+.028*sin(.193*t+2*self.seed)
            if i%24==0 and self.hunger>.514 and 42<t<66 and self.rng.random()<.11:
                self.hold=t+self.rng.uniform(1.15,3.3)
            if t<self.hold: target=0.
        if peers and 2<=self.ind<=3:
            # Clearance evaluated along the route, slowing a follower in the lead's wake.
            for other in peers:
                dx=other.loc.x-self.loc.x;dy=other.loc.y-self.loc.y
                if other is not self and 0<dx<9 and abs(dy)<2.4:
                    target*=ramp(3.5,9,dx)
        self.velocity+=max(-.417/24,min(.362/24,(target-self.velocity)*.157))
        self.d+=self.velocity/24.
        self.loc,_=self.route(self.d-self.d0)
        self.fatigue=max(.05,min(1.,self.fatigue+.0001*(self.velocity-.15)))
        if self.velocity>.08: self.state='advance'
        elif self.alarm>.16:self.state='attend'
        elif self.hunger>.45 or self.hold>t:self.state='browse';self.hunger-=.00043
        else:self.state='rest'
        self.traces.append((self.d,self.velocity,self.thirst,self.hunger,self.alarm,self.fatigue,self.attention,self.state))
    def finish(self):
        self.trace=np.array([q[:-1] for q in self.traces])
        self.travel=self.trace[:,0]-np.interp(self.anchor,self.time,self.trace[:,0])
        self.trace[:,0]=self.travel
    def route(self,d):
        k=self.bend
        ang=self.yaw+d*k
        if abs(k)<1e-6: x,y=d*cos(ang),d*sin(ang)
        else:x,y=(sin(ang)-sin(self.yaw))/k,(cos(self.yaw)-cos(ang))/k
        x+=self.org[0];y+=self.org[1]
        return V((x,y,ground(x,y))),ang
    def pos(self,t):
        d=float(np.interp(t,self.time,self.travel));pt,a=self.route(d)
        return d,pt,a
    def phase(self,part,s):
        # RH leads the corresponding forelimb by the phase at construction.
        u=self.p['phase']
        return ((0 if part=='fore' else -u)+(.5 if s==1 else 0))%1.
    def locked(self,part,s,d):
        pt,a=self.route(d)
        rel=self.p['joints'][part][-2]
        dx=(rel[0]*self.size+self.stride*.5*self.duty)
        dy=s*rel[1]*self.size
        x=pt.x+dx*cos(a)-dy*sin(a)
        y=pt.y+dx*sin(a)+dy*cos(a)
        z=ground(x,y)
        return V((x,y,z))
    def foot(self,part,s,d):
        phase=self.phase(part,s)
        f=d/self.stride-phase
        i=math.floor(f);q=f-i
        dd=(i+phase)*self.stride
        a=self.locked(part,s,dd)
        u=clamp((q-self.duty)/(1-self.duty))
        if u>0:
            b=self.locked(part,s,dd+self.stride)
            a=a.lerp(b,smooth(u))
            a.z+=self.size*self.p['lift']*sin(u*pi)**1.31*(1.06-.12*u)
        return a,q,u
    def events(self):
        out=[]
        for part in self.p['joints']:
            for s in [-1,1]:
                off=self.phase(part,s)
                for i in range(math.floor(self.travel[0]/self.stride)-1,math.ceil(self.travel[-1]/self.stride)+1):
                    d=(i+off)*self.stride
                    if self.travel[0]<d<self.travel[-1]:
                        t=float(np.interp(d,self.travel,self.time))
                        at=self.locked(part,s,d)
                        out.append(dict(t=t,actor=self.name,limb=part,side=s,point=list(at),size=self.size,yaw=self.yaw+self.bend*d))
        return sorted(out,key=lambda e:e['t'])
def simulate(profiles,entries=None):
    a=[Agent(q,profiles[q[0]]) for q in (entries or cast)]
    for k in a:k.d0=float(np.sum(k.intent[:frame(k.anchor)]))/24.
    for i in range(2882):
        for k in a:k.step(i,a)
    for k in a:
        k.finish()
        np.savez_compressed(path('caches/'+k.name+'_behaviour.npz'),states=k.trace,activity=np.array([q[-1] for q in k.traces]))
    contacts=sorted([e for k in a for e in k.events()],key=lambda e:e['t'])
    (ROOT/'caches/contacts.json').write_text(json.dumps(contacts,indent=1))
    return a
