"""Shared metres datum. +Y downstream (southeast), X runs across the reach."""
import math
from math import sin,cos,exp,sqrt
def fall(y):return -.0004*y
def center(y):
    return 11.8+2.41*sin(y*.044)+82.*sin(y*.012)*(1-exp(-(y/95.)**2))+225*sin(y*.0052)*(1-exp(-(y/335.)**2))
def half(y):return 11.8+1.23*sin(.039*y)+3.9*sin(.019*y)**2+11*(1-exp(-(y/190.)**2))
def bank(x,y):return abs(x-center(y))-half(y)
def sm(v):
    a=max(0.,min(1.,v));return a*a*(3-2*a)
def ground(x,y):
    s=bank(x,y)
    if s<=0:
        bed=(-1.275-.246*sin(.042*y))*sm(-s/7)-.092*(1-exp(.88*s))
        return fall(y)+bed+sm(-s/4)*(.063*sin(x*1.32+y*.46)+.051*cos(x*.86-y*.92))
    broad=sm(s/111)
    fines=(.023*sin(x*.641+y*.72)+.035*cos(x*.413-y*.181)+.062*sin(x*.214+y*.421))
    undulation=.34*sin(.109*x)*cos(y*.065)+.56*sin(.074*y+.066*x)
    h=fall(y)+.214*(1-exp(-s*.45))+.015*s+sm(s/3)*fines+broad*undulation
    return h
