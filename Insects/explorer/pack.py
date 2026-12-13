"""Typed arrays for the live scene. Files contain a short JSON header and aligned data."""
from pathlib import Path
import os,sys,struct,gzip,json,time
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
if "bpy" in sys.modules:
    import project
import numpy as np
out=Path(os.getenv('INSECTS_WORLD_DIR',os.getenv('EARTH_WORLD_DIR',str(root/'micro/web/dist/world'))))
out.mkdir(parents=True,exist_ok=True)
master=root/'blender/Jurassic_Earth_Master.blend'
if not master.is_file():master=root/'scenes/Jurassic_Earth_Master.blend'
master=Path(os.getenv('EARTH_MASTER',str(master)))
def pack(name,meta,**arrays):
    blob=bytearray();directory={}
    for key,arr in arrays.items():
        arr=np.ascontiguousarray(arr)
        assert arr.dtype.kind in 'fui' and np.all(np.isfinite(arr)),key
        directory[key]=[arr.dtype.str,arr.size,len(blob)]
        blob+=arr.tobytes()
        blob+=bytes(-len(blob)%4)
    js=json.dumps(dict(meta=meta,buffers=directory),separators=(',',':'),ensure_ascii=False).encode()
    js+=b' '*(-len(js)%4)
    destination=out/(name+'.bin')
    with destination.with_suffix('.tmp').open('wb') as raw:
        with gzip.GzipFile(fileobj=raw,mode='wb',mtime=0,compresslevel=6) as fp:
            fp.write(struct.pack('<I',len(js)))
            fp.write(js)
            fp.write(blob)
    destination.with_suffix('.tmp').replace(destination)
    print('Packed',name,len(blob),destination.stat().st_size,flush=True)
