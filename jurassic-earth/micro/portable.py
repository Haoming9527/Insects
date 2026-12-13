"""Write the self-contained public scene, normalizing path slots only."""
import os,sys,hashlib,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'blender/Insects/Jurassic_Earth_Master.blend'
dst=root/'scenes/Beneath_the_Fronds.blend'
data=subprocess.check_output(['zstd','-dc',src])
assert data.startswith(b'BLENDER')
for path in [root/'micro/web/dist/world'/fn for fn in ['lattice.png','ocellus0.png','ocellus1.png']]+[Path.home()]:
    new='//' if path==Path.home() else '//../micro/web/dist/world/'+path.name
    old=os.fsencode(path)+b'\0'
    data=data.replace(old,os.fsencode(new).ljust(len(old),b'\0'))
assert os.fsencode(Path.home()) not in data
subprocess.run(['zstd','-4','-T3','-q','-f','-o',dst],input=data,check=True)
assert subprocess.check_output(['zstd','-dc',dst])==data
print(hashlib.sha256(dst.read_bytes()).hexdigest(),dst.name)
