"""Index only the active production caches. Run with the authoring Blender."""
from pathlib import Path
import hashlib, json, sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from animals.profiles import species
from animals import surface
from simulation.behaviour import cast

paths = []
def add(group, name):
    f = root / 'caches' / name
    digest = hashlib.sha256(f.read_bytes()).hexdigest()
    paths.append({'group':group, 'path':str(f.relative_to(root)), 'bytes':f.stat().st_size, 'sha256':digest})

for code,name,ind,*_ in cast:
    add('behaviour', name+'_behaviour.npz')
    p = species[code]
    res = [.96,.63,.451,.516,.86,1.,.503][ind]
    key = hashlib.sha1(Path(surface.__file__).read_bytes()+str(p).encode()+str(res).encode()).hexdigest()[:10]
    add('geometry', 'form_'+p['kind']+'_'+key+'.npz')
add('terrain', 'catchment_2831.npz')
add('geometry', 'caudal_fossil.npz')
for key in ('motion', 'contacts', 'camera', 'edit_map'):
    add('animation' if key in ('motion','contacts') else 'photography', key+'.json')
for f in sorted((root/'caches/titles').iterdir()):
    if f.suffix in {'.svg','.npz'}:
        add('titles', 'titles/'+f.name)
for key in sorted({x['group'] for x in paths}):
    print(key, sum(x['bytes'] for x in paths if x['group']==key), 'bytes')
(root/'documentation').mkdir(exist_ok=True)
(root/'documentation/cache_index.json').write_text(json.dumps(paths,indent=2)+'\n')
