"""Author in Blender 4.0.2 with project-local Python dependencies. See README.md."""
import sys,os,time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from project import *
from animals.profiles import species
from animals.skeleton import *
from animals.locomotion import *
from simulation.behaviour import simulate,cast
from simulation.interaction import wallow,crossing
from cinematography.lenses import *
from world import land,water,light,trees
t0=time.time()
def log(*args):print(f'[{time.time()-t0:5.1f}s]',*args,flush=True)
s=start()
agents=simulate(species)
skels={}
tracks={}
for a in agents:
    res=[.96,.63,.451,.516,.86,1.,.503][a.ind]
    sk=build_animal(a.p,a.name,a.ind,res,a.ind in (0,4,5))
    skels[a.name]=bake(sk,a,step=[2,4,5,5,3,2,6][a.ind])
    track={}
    for i in range(0,2882,3):
        t=i/24.
        base,mats=pose(sk,a,t)
        xyz=(base@mats['skull']@V((a.p['skull'],0,a.p['head'])))
        tip=base@mats['skull']@V((a.p['skull']+a.p['lip'][0],0,a.p['head']+a.p['lip'][1]))
        track[i]=[list(xyz),list(tip),list(base.translation)]
    tracks[a.name]=track
    log(a.name,len(sk.bones),'bones',len(sk.body.data.polygons),'skin triangles')
(ROOT/'caches/motion.json').write_text(json.dumps(tracks))
s.frame_set(596)
checkpoint('checkpoints/04_Population.blend')
if '--stop' not in sys.argv:
    ob,relief=land.ground_mesh()
    log('Catchment',len(ob.data.polygons),'quads')
    river=water.surface()
    sun=light.light();mist=light.atmosphere()
    wallow();crossing()
    trees.plant(relief)
    log('Biosphere')
    c=lens('Scout • ford')
    look(c,(-11.,-19.2,1.53),(-20.,0.,3.4),39,6.3)
    s.frame_set(716)
    checkpoint('checkpoints/05_Floodplain.blend')
    log('Saved')
