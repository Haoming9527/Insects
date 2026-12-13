"""Analytic ballistic ejecta and a volume-preserving ring approximation at the ford.
The displacement fields live in world space. No sprites or screen-space particles.
"""
from world.water import *
from random import Random
from math import sqrt,pi
def dropbase(r=1.):
    m=Mesh()
    m.bulb((0,0,0),(r,r,r),0,9,6)
    return m
def splash(center,t,span=.23,height=.14,seed=23,drops=48,dirty=False):
    rng=Random(seed);X0=V(center)
    name='Ejecta • '+str(round(t,2))
    col=group(name,group('River'))
    g=Graph('Thrown water • '+str(seed),'695438' if dirty else 'b7b69f',.158 if dirty else .071)
    n=g.noise(g.coord(),174.51,4,.631)
    g.bs(Transmission_Weight=.61 if dirty else .858,IOR=1.333,Normal=g.bump(n,.81,.00238))
    wet=g.done()
    clay=plain('Expelled silt','38261a',.217)
    blob=dropbase()
    # Warped expanding crown with animation through a set of radial shell profiles.
    N=301 if dirty else 133
    a=rng.random()
    rim=Mesh()
    def pt(j,i):
        f=2*pi*i/N
        u=V((cos(f),sin(f),0))
        high=height*(.36+.22*sin(12*f)+.09*cos(25*f+a)+.19*math.sin(19*f+a)+.24*cos(4*f)**4)
        high*=.61+.34*math.sin(35*f+1)+.17*sin(67*f+a)+.21*cos(109*f+1.71)
        high+=height*.276*max(0,sin(14*f-a))**17
        high=max(.002,high)
        r=span*(.926+.047*sin(f*8)+.048*cos(f*13)+.016*sin(53*f))
        return u*(r*[.74,1.14,1.29,1.43,1.436,1.36,1.48,1.85][j])+Z*[-.019,.004,high*.66,high,high*.99,high*.39,.002,-.021][j]
    rim.patch([[pt(j,i) for i in range(N)] for j in range(8)],0,True)
    o=rim.build(name+' • sheet',[wet],col,at=center)
    sub(o,2)
    for u,r,h in [(-.12,.81,.015),(-.077,.84,.06),(.057,.951,.91),(.124,1.12,1.),(.219,1.28,.63),(.402,1.52,.13),(.61,1.9,.006)]:
        key(o,'scale',(r,r,h),t+u)
    animate_hide(o,t-.096,t+.514)
    objects=[]
    for i in range(drops):
        dirtydrop=dirty and i%3==0
        if i<2:
            ob=blob.build(name+' • drop',[clay if dirtydrop else wet],col)
            objects.append(ob)
        else:
            ob=copy(objects[int(not dirtydrop)],(0,0,0),col)
        r=(.00081+.00697*rng.random()**2) if dirty else rng.uniform(.0023,.0124)
        if i%9==0:r*=1.46
        a=rng.uniform(-pi,pi)
        v=V((sin(a),cos(a),0))
        start=X0+v*span*rng.uniform(.96,1.32)
        speed=rng.uniform(.62,1.36)*sqrt(2*9.81*height)
        horiz=span*rng.uniform(1.23,5.3)
        dt=2*speed/9.81
        begin=t+rng.uniform(-.076,.041)
        for j in range(8):
            u=j/7.;ti=dt*u
            loc=start+v*(ti*horiz)+Z*(ti*speed-4.905*ti*ti)
            key(ob,'location',loc,begin+ti)
            sy=r*(.76+.34*sin(u*pi))
            key(ob,'scale',(sy,sy*.88,r*1.21/(.61+sin(pi*u))),begin+ti)
        animate_hide(ob,begin,begin+dt)
    return o
def wallow():
    x,y=-19.98789978,-.543
    z=ground(x,y)+.0031
    # A shallow lens of standing water, clipped naturally by irregular mud.
    s=Mesh()
    for_disk=[]
    for i in range(58):
        u=.001+.999*i/57.
        ring=[]
        for j in range(114):
            a=2*pi*j/114
            r=.61*u*(1+.053*sin(a*3)+.032*cos(7*a))
            ring.append((r*1.22*cos(a),r*sin(a),.0008*sin(18*r)*cos(a*7)-.111*ramp(.682,.99,u)))
        for_disk.append(ring)
    s.patch(for_disk,0,True,False,True)
    m=Graph('Oxbow • silt','504534',.073)
    n=m.noise(m.coord(),16.,4,.56)
    m.bs(IOR=1.333,Transmission_Weight=.62,Coat_Weight=.74,Coat_Roughness=.036,Normal=m.bump(n,.45,.0019))
    o=s.build('Wallows • meniscus',[m.done()],'River',at=(x,y,z))
    for k in (0,1):
        mod=o.modifiers.new('Ring contact '+str(k+1),'WAVE')
        mod.width=.104;mod.narrowness=21.3
        mod.speed=.023;mod.height=.016/(1+k);mod.time_offset=frame(25.48+.17*k)
        mod.lifetime=33;mod.damping_time=9
        mod.use_cyclic=False
    splash((x,y,z),25.91,.215,.088,42,247,True)
def crossing():
    for i,e in enumerate(read('caches/contacts.json')):
        x,y,z=e['point']
        if e['limb']!='fore' or z>-.022:continue
        t=e['t']
        if (49<t<55.21 and e['actor']=='Flint') or (95<t<103 and z>-.89):
            if z<-.63 and t<60:continue
            splash((x,y,fall(y)),t-min(.23,abs(z)*.39),.25*e['size'],.177,17+i,23)
