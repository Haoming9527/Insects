"""Small node DSL. Hex colours are sRGB, tuples are scene-linear."""
from project import *
from geometry import key
def rgb(c):
    if isinstance(c,str):
        h=c.lstrip('#')
        x=[int(h[i:i+2],16)/255. for i in (0,2,4)]
        return tuple((a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4) for a in x)+(1.,)
    if isinstance(c,(float,int)): return (c,c,c,1.)
    return tuple(c)+(1.,) if len(c)==3 else c

def layout(tree,root):
    layers={}
    def depth(n,d):
        if n in layers and layers[n]>=d: return
        layers[n]=d
        for i in n.inputs:
            for link in i.links: depth(link.from_node,d+1)
    depth(root,0)
    y={}
    for node,d in layers.items():
        node.location=(660-d*285,y.get(d,500))
        y[d]=node.location.y - (740 if node.type=='BSDF_PRINCIPLED' else 370 if node.type in ['TEX_NOISE','TEX_VORONOI','TEX_SKY','VALTORGB','TEX_COORD','NEW_GEOMETRY'] else 245)
        if node.type=='VALTORGB':node.width=240
        node.select=False

class Graph:
    def __init__(self,name,base='8a765d',rough=.56,world=None,surface=True):
        self.m=m=world or bpy.data.materials.new(name)
        m.use_nodes=True
        self.tree=m.node_tree
        self.tree.nodes.clear()
        self.out=self.node('OutputWorld' if world else 'OutputMaterial')
        if not world and surface:
            self.b=self.node('BsdfPrincipled',{'Base Color':base,'Roughness':rough})
            self.set(self.out,'Surface',self.b.outputs[0])
            m.diffuse_color=rgb(base)
    def set(self,node,sock,v):
        i=node.inputs[sock]
        if isinstance(v,bpy.types.NodeSocket):self.tree.links.new(v,i)
        elif i.type=='RGBA': i.default_value=rgb(v)
        else: i.default_value=v
        return i
    def node(self,t,inputs=None,label='',**props):
        n=self.tree.nodes.new('ShaderNode'+t)
        if label:n.label=label
        for k,v in props.items():setattr(n,k,v)
        if inputs:
            for k,v in inputs.items(): self.set(n,k,v)
        return n
    def val(self,s,label):
        n=self.node('Value',label=label).outputs[0];n.default_value=s
        return n
    def wet(self):
        v=self.val(0,'Rainfall • film of water')
        for time,a in [(0,0),(78,0),(82,.63),(85,1),(92,.77),(106,.51),(113,0)]:
            key(v,'default_value',a,time)
        return v
    def attr(self,name):
        return self.node('Attribute',attribute_name=name,label=name).outputs['Fac']
    def coord(self,c='Object'):return self.node('TexCoord').outputs[c]
    def geo(self,c='Position'):return self.node('NewGeometry').outputs[c]
    def split(self,v):return self.node('SeparateXYZ',{0:v}).outputs
    def vec(self,x,y,z):return self.node('CombineXYZ',{0:x,1:y,2:z}).outputs[0]
    def vm(self,op,a,b):
        return self.node('VectorMath',{0:a,1:b},operation=op).outputs[1 if op=='DOT_PRODUCT' else 0]
    def scale(self,v,s):return self.node('VectorMath',{0:v,'Scale':s},operation='SCALE').outputs[0]
    def noise(self,v,s,d=4,r=.55,warp=0,color=False,label=''):
        return self.node('TexNoise',{'Vector':v,'Scale':s,'Detail':d,'Roughness':r,'Distortion':warp},label).outputs[int(color)]
    def cells(self,v,s,edge=True):
        return self.node('TexVoronoi',{'Vector':v,'Scale':s},feature='DISTANCE_TO_EDGE' if edge else 'F1').outputs[0]
    def op(self,op,*args,clip=False):
        return self.node('Math',dict(enumerate(args)),operation=op,use_clamp=clip).outputs[0]
    def add(self,a,b):return self.op('ADD',a,b)
    def sub(self,a,b):return self.op('SUBTRACT',a,b)
    def mul(self,a,b):return self.op('MULTIPLY',a,b)
    def mad(self,a,b,c):return self.op('MULTIPLY_ADD',a,b,c)
    def map(self,a,l,h,u=0,v=1):
        return self.node('MapRange',{0:a,1:l,2:h,3:u,4:v},clamp=True).outputs[0]
    def ramp(self,x,pts,mode='EASE',label=''):
        n=self.node('ValToRGB',{0:x},label)
        cr=n.color_ramp; cr.interpolation=mode
        cr.elements.remove(cr.elements[1])
        for i,(t,c) in enumerate(pts):
            e=cr.elements[0] if i==0 else cr.elements.new(t)
            e.position=t;e.color=rgb(c)
        return n.outputs[0]
    def mix(self,t,a,b,mode='MIX'):
        return self.node('MixRGB',{0:t,1:a,2:b},blend_type=mode).outputs[0]
    def bump(self,height,strength,dist,normal=None):
        m=self.node('Bump',{'Height':height,'Strength':strength,'Distance':dist})
        if normal is not None: self.set(m,'Normal',normal)
        return m.outputs[0]
    def bs(self,**kw):
        for i,v in kw.items(): self.set(self.b,i.replace('_',' '),v)
    def done(self):
        layout(self.tree,self.out)
        return self.m

def plain(name,c,r=.5,**kw):
    m=bpy.data.materials.get(name)
    if m:return m
    g=Graph(name,c,r); g.bs(**kw)
    return g.done()
def grain(name,colors,scale=3.,r=.63,rough=3.,bump=.003,wet=False):
    m=bpy.data.materials.get(name)
    if m:return m
    g=Graph(name,colors[len(colors)//2],r)
    p=g.coord('Generated')
    f=g.noise(p,scale,5,.62,.25)
    col=g.ramp(f,[(.24+.52*i/(len(colors)-1),c) for i,c in enumerate(colors)])
    if wet:
        w=g.wet()
        col=g.mix(w,col,.68,'MULTIPLY');r=g.mad(w,-.24,r)
    a=g.noise(p,scale*rough,3,.62)
    g.bs(Base_Color=col,Roughness=r,Normal=g.bump(a,.57,bump))
    return g.done()
