"""Generate the animated set with Blender 4.0.2 from its factory scene."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from scene import *
import traveller,aerial,shore,flier,unit,occlusion
for name in ['output/Insects/notes','output/Insects/covers','blender/Insects','previews/insects']:
    (ROOT/name).mkdir(parents=True,exist_ok=True)
s=initialize()
subjects=[traveller.build(),aerial.build(False),aerial.build(True)]
occlusion.bake(s)
shore.build()
flier.build()
frames,cuts=unit.shoot(s)
export(s,frames,cuts,subjects)
save(s)
