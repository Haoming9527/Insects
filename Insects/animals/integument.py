"""Layered colour fields in rest coordinates with sculptural and micro relief."""
from shading import *
from geometry import attrib,make
from animals.surface import *
def create(p,name,col,res=1,ind=0):
    v,f=skin(p,res)
    d,dors,wt=masks(p,v)
    # Individual body condition and a crooked distal tail. Feet/joint centres unchanged.
    if ind:
        v=v.copy()
        v[:,1]*=1+(ind%3-1.25)*.065*wt*fade(p["skull"]-.42,p["skull"]-.98,v[:,0])
        v[:,1]+=(.65*np.sin(v[:,0]*.82+ind))*fade(-3,-12,v[:,0])
        v[:,2]+=(ind%4-1.7)*.023*wt*ga((v[:,0]-1)/2.1)
    ob=make(name,v,f,None,col)
    rest=ob.data.attributes.new('Rest metres','FLOAT_VECTOR','POINT')
    rest.data.foreach_set('vector',np.ascontiguousarray(v,dtype='f').ravel())
    attrib(ob.data,'Dorsoventral',dors)
    attrib(ob.data,'Axial',wt)
    attrib(ob.data,'Near joints',np.maximum(0,1-wt)*(.35+.65*ga((v[:,2]-p['hip']*.45)/.26)))
    ob.data.materials.append(dermis(p,name,v,ind))
    return ob,v,d,wt

def dermis(p,name,v,ind):
    g=Graph(name+' • osteoderms and reticula',p['palette'][1])
    # Rest space in metres. Stable through a deformed, moving pose.
    pos=g.node('Attribute',attribute_name='Rest metres',label='Rest metres').outputs['Vector']
    x,y,z=g.split(pos)
    ax=g.attr('Axial'); dors=g.attr('Dorsoventral')
    head=g.map(x,p['skull']-.32,p['skull']+.16)
    seed=g.vm('ADD',pos,(1.631*ind+.4,ind*.954,1.714*ind))
    broad=g.noise(seed,1.36,4,.55,.32,label='Pigment islands')
    broken=g.noise(g.vm('MULTIPLY',seed,(2.8,1.6,.76)),2.33,4,.58,.33)
    fine=g.noise(seed,21.,3,.53,.17)
    pattern=g.add(g.mad(broad,.73,-.42),g.mad(broken,.45,.38))
    # Faint transverse bars fragment into mottling. The ventral surface is paler.
    bars=g.op('SINE',g.add(g.mul(x,6.6+ind*.46),g.mul(broken,13.)))
    dark=g.mul(g.map(dors,.17,.76),g.mad(bars,.077,.126))
    fac=g.sub(g.add(pattern,g.map(dors,.0,.51,.239,0)),g.mul(dark,1.25))
    fac=g.mad(fac,1,.036+(.017*ind%0.076))
    color=g.ramp(fac,list(zip((.195,.375,.537,.719,.88),p['palette'])),label='Countershading')
    color=g.mix(.32,color,g.map(fine,.28,.72,.22,1.72),'MULTIPLY')
    # Soft orbital mask and streak under the eye.
    ex,ey,ez,er=p['eye'];k=er/.036
    dp=g.vm('MULTIPLY',g.vm('SUBTRACT',pos,(p['skull']+ex,0,p['head']+ez)),(8/k,1/k,17/k))
    orbit=g.vm('DOT_PRODUCT',dp,dp)
    color=g.mix(g.map(g.mad(fine,.45,orbit),.35,1.49,.79,0),color,'251c13')
    if p['kind']=='Allosaurus':
        blaze=g.vm('MULTIPLY',g.vm('SUBTRACT',pos,(p['skull']+.25,0,p['head']+.13)),(3.16,1.24,9.5))
        flare=g.vm('DOT_PRODUCT',blaze,blaze)
        mask=g.map(g.mad(fine,.88,flare),.36,1.77,.87,0.)
        color=g.mix(mask,color,g.ramp(fine,[(.3,'282315'),(.55,'714731'),(.7,'94663a')]))
        band=g.map(g.op('ABSOLUTE',g.add(g.sub(z,p['head']+.043),g.mul(broken,.07))),.032,.136,1.,0.)
        color=g.mix(g.mul(head,band),color,(.34,.301,.195),'MULTIPLY')
    clay=g.noise(seed,5.,5,.69,.1,label='Silt')
    toe=g.map(g.mad(clay,.51,z),.37,.96,1,0)
    muddy=g.mul(toe,g.map(fine,.28,.55,.55,1))
    color=g.mix(muddy,color,g.ramp(clay,[(.22,'271d15'),(.51,'4e3c26'),(.77,'897255')]))
    rain=g.wet()
    water=g.map(g.split(g.geo())[2],.0,.084,.87,0)
    wet=g.op('MAXIMUM',water,g.op('MAXIMUM',rain,g.mul(muddy,.71)))
    color=g.mix(g.attr('Labial shade'),color,.052,'MULTIPLY')
    rough=g.sub(g.mad(fine,.25,.43),g.mul(wet,.261))
    color=g.mix(wet,color,.66,'MULTIPLY')
    # Polygonal scales, field distorted by growth and graded by anatomical region.
    warp=g.noise(seed,8.1,2,.58,0,True)
    distorted=g.vm('ADD',seed,g.scale(warp,.026))
    part=g.vm('MULTIPLY',distorted,(.92,1.16,1.07))
    edge=g.cells(part,119)
    pebble=g.cells(g.vm('MULTIPLY',distorted,(1.33,.81,1.34)),213,False)
    s1=g.ramp(edge,[(.008,.05),(.052,.41),(.119,.79),(.32,.95)],label='Polygon contacts')
    s2=g.map(pebble,.31,.74,.91,.12)
    finepx=g.mix(g.add(g.mul(head,.27),g.map(broad,.32,.61,.05,.41)),s1,s2)
    # Coarser crinkles underneath the scales change orientation on the limbs.
    tex=g.mix(ax,g.vm('MULTIPLY',seed,(.96,1,4.3)),g.vm('MULTIPLY',seed,(2.48,.86,1.35)))
    wrinkles=g.noise(tex,3.83,4,.52,.4)
    folds=g.map(g.op('ABSOLUTE',g.sub(wrinkles,.53)),.0,.09,.05,.98)
    h=g.add(g.mul(folds,g.mad(g.attr('Near joints'),.56,.21)),g.mul(fine,.65))
    base=g.bump(h,.62,.017)
    pores=g.noise(seed,574,2,.62)
    n=g.bump(g.add(finepx,g.mul(pores,.27)),.60,.0018,base)
    g.bs(Base_Color=g.mix(.234,color,finepx,'MULTIPLY'),Roughness=rough,Normal=n,
        Specular_IOR_Level=.31,Coat_Weight=g.mul(.135,wet),Coat_Roughness=.186)
    return g.done()
