"""Write the self-contained public scene, normalizing path slots only."""
import os,hashlib,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=root/'blender/Insects/Insects.blend'
dst=root/'scenes/Insects.blend'
data=subprocess.check_output(['zstd','-dc',src])
assert data.startswith(b'BLENDER')
def replace_path(data, old, new):
    old=os.fsencode(old)+b'\0'
    new=os.fsencode(new)+b'\0'
    assert len(new)<=len(old)
    return data.replace(old,new.ljust(len(old),b'\0'))
for name in ['lattice.png','ocellus0.png','ocellus1.png']:
    path=root/'micro/web/dist/world'/name
    # Packed images and the source image datablocks have separate path slots.
    new='//'+os.path.relpath(path,dst.parent)
    data=replace_path(data,path,new)
    data=replace_path(data,'//'+os.path.relpath(path,src.parent),new)
data=replace_path(data,Path.home(),'//')
assert os.fsencode(Path.home()) not in data
subprocess.run(['zstd','-4','-T3','-q','-f','-o',dst],input=data,check=True)
assert subprocess.check_output(['zstd','-dc',dst])==data
print(hashlib.sha256(dst.read_bytes()).hexdigest(),dst.name)
