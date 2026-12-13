"""An unnamed beetle analogue at the fern and on the plates.

Dimensions in the modelling functions are in millimetres. All meshes are
converted to metres at construction. The two elytra, the mouth and ommatidia
are part of the same assembly. Each feeler and leg has a moving base.
"""
from project import *
from geometry import *
from shading import *
from random import Random
from mathutils.bvhtree import BVHTree
from math import atan,atan2,acos,asin,exp
mm=.001
def xyz(x,y,z):return V((x,y,z))*mm

def materials():
    g=Graph('Elytra • punctures and structural colour','16382f',.32)
    p=g.coord()
    wash=g.noise(p,430,5,.53,.142)
    cut=g.noise(p,5270,3,.567,.2)
    rim=g.cells(g.vm('MULTIPLY',p,(1.,1.28,1.4)),6190,False)
    angle=g.node('LayerWeight').outputs['Facing']
    base=g.ramp(g.mad(wash,.27,g.mad(angle,1.,-.146)),[(.07,'14291f'),(.39,'366044'),(.63,'6a6938'),(.825,'8a6535'),(.94,'254f47')])
    tone=g.mix(.29,base,g.map(cut,.29,.72,.17,1.49),'MULTIPLY')
    indent=g.map(rim,.118,.321,.08,1.)
    g.bs(Base_Color=g.mix(.64,tone,indent,'MULTIPLY'),Roughness=g.mad(cut,.32,.163),
        Normal=g.bump(g.add(g.mul(indent,.67),cut),.73,.000028,g.bump(wash,.75,.000094)),
        Metallic=.39,Coat_Weight=.326,Coat_Roughness=.235)
    cover=g.done()
    g=Graph('Insect cuticle • flexion','291c10',.37)
    n=g.noise(g.coord(),1668,4,.57)
    v=g.noise(g.coord(),8425,2,.63)
    g.bs(Base_Color=g.ramp(n,[(.214,'0d0b08'),(.493,'24160e'),(.81,'67411c')]),
         Roughness=g.mad(v,.251,.212),Normal=g.bump(v,.561,.000019,g.bump(n,.6,.000041)),Coat_Weight=.188)
    cuticle=g.done()
    g=Graph('Compound eye • facets','0e0b09',.213)
    p=g.coord()
    cell=g.cells(p,17370,True)
    tilt=g.map(cell,.01,.29,.03,.98)
    g.bs(Base_Color=g.mix(tilt,'281f12','070a08'),Normal=g.bump(tilt,.534,.000009),
         Roughness=g.map(tilt,0.,1.,.383,.19),Coat_Weight=.34,Coat_Roughness=.151)
    return [cover,cuticle,g.done(),plain('Edge • brassy chitin','745427',.387,Metallic=.31),
            plain('Setae • warm keratin','59361b',.56),plain('Spiracles','090707',.47)]

def hispid(m,a,b,d,mat=4,h=.017):
    m.tube([a,a+d*.63,b],[mm*h,mm*h*.58,mm*h*.07],mat,5)

def body(skin,col,root):
    m=Mesh()
    rng=Random(452)
    m.bulb(xyz(-1.,0,2.98),xyz(7.85,4.40,2.33),1,43,21)
    for s in [-1,1]:
        def case(u,a,ridge=0):
            x=-2.1+6.31*sin(u)
            re=.97+.097*cos(2.1*u+.55)
            flute=.073*sin(37.75*a+.55*sin(u+.5))+.016*sin(76*a+.8*sin(u))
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
                r=rng.uniform(.023,.056)
                m.bulb(pt,xyz(r*1.56,r*.71,r*.71),5,6,4)
                if j>5 and rng.random()<.127:
                    d=xyz(-.082,s*rng.uniform(.052,.14),.128)
                    hispid(m,pt,pt+d-xyz(.069,0,.032),d,h=.011)
        # Plates and small spiracles on the exposed edge of the abdomen.
        for j in range(5):
            x=-5.88+j*1.33
            w=(1-((x+1.)/7.85)**2)**.5
            m.bulb(xyz(x,s*4.14*w,2.654),xyz(.697,.303,.585),1,16,8,e=.873)
            m.bulb(xyz(x-.058,s*(4.147*w+.277),2.646),xyz(.162,.04,.069),5,11,7)
        # Rim around the compound eye, palps and inward hooked mandibles.
        m.bulb(xyz(6.427,s*2.162,3.587),xyz(1.64,1.024,1.48),1,38,21,e=.838)
        m.bulb(xyz(6.525,s*2.285,3.681),xyz(1.429,.995,1.362),2,48,26,e=.93)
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
    m.bulb(xyz(6.88,0,3.62),xyz(1.895,2.48,1.642),1,39,26,e=.823)
    m.bulb(xyz(8.24,0,3.06),xyz(.81,1.636,.587),1,28,13,e=.72)
    ob=m.build('Traveller • elytra, palps and eyes',skin,col)
    ob.parent=root

def feelers(skin,col,root):
    rng=Random(2345)
    items=[]
    for s in [-1,1]:
        m=Mesh()
        org=xyz(7.72,s*1.64,3.54)
        up=xyz(0,0,1)
        m.bulb(xyz(0,0,0),xyz(.429,.37,.41),1,16,9)
        def point(t):return xyz(8.72*t,s*(4.03*t+1.2*sin(t*pi)),.541*t+1.392*sin(2.74*t))
        ticks=[0,.172,.25,.343,.437,.528,.614,.703,.785,.863,.937,1.]
        for i,(u,v) in enumerate(zip(ticks,ticks[1:])):
            r=(.231 if i==0 else .141-.0051*i+.056*ramp(7,10,i))*mm
            m.tube([point(u+(v-u)*k) for k in [0.,.18,.80,.933,1.]],[r*.538,r*.814,r*1.047,r,r*.58],1 if i<8 else 3,9)
            for j in range(5):
                t=rng.uniform(u,v)
                d=xyz(-.066,s*rng.uniform(-.239,.229),rng.choice([1,-1])*rng.uniform(.141,.323))
                hispid(m,point(t),point(t)+d,d,h=.0123)
        a=m.build('Traveller • antenna '+('L' if s>0 else 'R'),skin,col,at=org)
        a.parent=root;items.append((s,a))
    return items

def legs(skin,col,root):
    result=[]
    rng=Random(3877)
    for s in [-1,1]:
        for i in range(3):
            l=Mesh();u=i-1
            hip=xyz(3.48*u+.436,s*1.988,2.69)
            elbow=xyz(1.51*u+.422,s*(3.19+.242*(1-u)),.823+.16*u)
            heel=xyz(2.18*u+.31,s*(4.538+.34*abs(u)),-3.452)
            end=xyz(3.6*u+.69,s*(5.463+.27*abs(u)),-4.241)
            zero=xyz(0,0,0)
            def segment(lo,hi,rs,mat=1):
                t=[lo.lerp(hi,q) for q in np.linspace(0,1,len(rs))]
                l.tube(t,[r*mm for r in rs],mat,10)
            segment(zero,elbow,[.193,.28,.407,.423,.374,.264,.205])
            l.bulb(elbow,xyz(.256,.239,.245),1,15,9)
            ob=l.build('Traveller • tarsus chain',skin,col,at=hip)
            ob.parent=root;ob.rotation_mode='QUATERNION'
            l=Mesh()
            segment(elbow,heel,[.203,.163,.168,.186,.229,.149])
            for j in range(12):
                a=rng.uniform(.032,.945)
                b=elbow.lerp(heel,a)
                axis=xyz((1 if j%2 else -1)*rng.uniform(.248,.426),s*rng.uniform(.05,.22),-.213)
                hispid(l,b,b+axis+xyz(.041,.0,-.122),axis,4,.029)
            segment(heel,heel+xyz(.139,s*.324,-.465),[.119,.083,.019],3)
            arc=heel.lerp(end,.579)+xyz(.049,0,-.332)
            for j in range(5):
                def pt(v):return heel.lerp(arc,v).lerp(arc.lerp(end,v),v)
                segment(pt(j/5.),pt((j+1)/5.),[.071,.108,.128,.068])
            for a in [-1,1]:
                segment(end,end+xyz(.185,a*.137,-.117),[.07,.052,.011],3)
            l.v=[V(p)-elbow for p in l.v]
            tib=l.build('Traveller • distal claw',skin,col,at=elbow)
            tib.parent=ob;tib.rotation_mode='QUATERNION'
            toe=end+xyz(.185,s*.137,-.117)
            tib['toe_m']=list(toe-elbow)
            result.append((i,s,ob,tib,elbow,toe))
    return result

def caraboid(parent,leaf,track,rachis):
    col=group('Coleoptera',group('Animals'))
    root=obj('Traveller • beetle',None,col);root.empty_display_size=.008
    root['Animal']='Beetle analogue';root.parent=parent
    skin=materials()
    body(skin,col,root)
    antennae=feelers(skin,col,root)
    feet=legs(skin,col,root)
    surface=BVHTree.FromPolygons(leaf.v,leaf.f,all_triangles=False)
    # Alternate tripods. Store a contact in the moving leaf's coordinates
    # through the stance interval. A two-link triangle preserves the lengths
    # either side of the joint while the body passes over the foot.
    def basis(t):
        u=track(t)
        pos=rachis(u)+Z*(.00415+.000124*sin(t*28)+.00015*cos(t*6.98))
        angles=(.081+.028*sin(13*t),atan(.089+1.92*u),.074*sin(2.51*t))
        return pos,angles,Euler(angles).to_matrix()
    def blade_hit(vec):
        return surface.ray_cast(V((vec.x,vec.y,.04)),-Z,.08)[0]
    cadence=2.462
    memory={}
    def purchase(i,s,ob,elbow,toe,k):
        ref=(i,s,k)
        if ref in memory:return memory[ref]
        t=(k+.313-i*.5-(.5 if s==1 else 0.))/cadence
        pos,_,ax=basis(t)
        neutral=pos+ax@(ob.location+toe)
        bases=[basis(t+v) for v in (-.127,0.,.127)]
        pivots=[p+a@ob.location for p,_,a in bases]
        length=(elbow.length+(toe-elbow).length)*.964
        close=abs(elbow.length-(toe-elbow).length)+.00072
        answer=None;best=1.e6
        for r in (0.,.00045,.00091,.00142,.00189,.00232,.003):
            for angle in np.linspace(0.,2*pi,13 if r else 1,endpoint=False):
                land=blade_hit(neutral+V((r*cos(angle),r*sin(angle),0)))
                if land is None:continue
                land.z+=.000032
                span=[(land-p).length for p in pivots]
                penalty=max(0.,max(span)-length,close-min(span))
                cost=r+abs(span[1]-toe.length)*.533+18*penalty
                if cost<best:best=cost;answer=land
            if best<r+.00033:break
        if answer is None:raise RuntimeError('Unreachable fern')
        memory[ref]=answer
        return answer
    for f in range(frame(17),frame(27)):
        t=seconds(f)
        pos,angles,ax=basis(t)
        key(root,'location',pos,t);key(root,'rotation_euler',angles,t)
        for s,ob in antennae:
            a=t*4.65+1.97*s
            yaw=.142*sin(a+.8*sin(t*6.3))+.072*sin(t*11.63+s*5.)
            key(ob,'rotation_euler',(s*.069*sin(a),.185*cos(1.48*a)+.07*sin(4*a),s*yaw),t)
        for i,s,ob,tib,elbow,toe in feet:
            time=min(t*cadence,56.57)+i*.5+(.5 if s==1 else 0.)
            k=int(time)
            swing=clamp((time-k-.626)/.374)
            foot=purchase(i,s,ob,elbow,toe,k)
            if swing>0:
                b=purchase(i,s,ob,elbow,toe,k+1)
                foot=foot.lerp(b,smooth(swing))
                lift=sin(pi*swing)
                foot.z+=.001624*lift
                touch=blade_hit(foot)
                if touch is not None:foot.z=max(foot.z,touch.z+.000427*lift+.00003)
            local=ax.transposed()@(foot-pos)-ob.location
            a=elbow.length;b=(toe-elbow).length
            d=min(a+b-.000001,max(abs(a-b)+.000001,local.length))
            e=local.normalized()
            base=(a*a-b*b+d*d)/(2*d)
            pole=(elbow-e*e.dot(elbow)).normalized()
            mid=base*e+sqrt(max(0,a*a-base*base))*pole
            femur=elbow.rotation_difference(mid)
            distal=femur.inverted()@(toe-elbow).rotation_difference(e*d-mid)
            for joint,q in [(ob,femur),(tib,distal)]:
                if q.dot(joint.rotation_quaternion)<0:q.negate()
                key(joint,'rotation_quaternion',q,t)
    return root
