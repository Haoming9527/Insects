#!/usr/bin/env python3
"""Render the master with one clean Blender process per camera interval.

Each pass retains persistent data inside its own job. A frame is complete
only after a file and matching journal entry both exist. Recovery is local.
"""
import argparse,datetime,json,hashlib,math,os,subprocess,sys,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
ap=argparse.ArgumentParser()
ap.add_argument('--profile',choices=['final','animatic','benchmark'],default='final')
ap.add_argument('--blend',type=Path,default=Path('blender/Jurassic_Earth_Master.blend'))
ap.add_argument('--folder',type=Path)
ap.add_argument('--start',type=int,default=1)
ap.add_argument('--end',type=int,default=2880)
ap.add_argument('--dry-run',action='store_true')
ap.add_argument('--chunk',type=int,default=240)
ap.add_argument('--tag')
a=ap.parse_args()
assert 1<=a.start<=a.end<=2880 and a.chunk>0
folder=a.folder or Path('renders')/a.profile
tag=a.tag or folder.name
master=hashlib.sha256(a.blend.read_bytes()).hexdigest()
table=json.loads(Path('caches/edit_map.json').read_text())
assert sum(x['last']-x['frame']+1 for x in table)==2880
def journal():
    p=folder/'frames.jsonl'
    if not p.is_file():return {}
    with p.open() as fp:
        return {e['frame']:e for l in fp if l.strip() and l.endswith('\n') for e in [json.loads(l)]}
def launch(lo,hi,name,repeat):
    args=['--profile',a.profile,'--blend',str(a.blend),'--folder',str(folder),'--tag',tag,
          '--start',str(lo),'--end',str(hi)]
    if repeat:args+=['--only',','.join(map(str,repeat)),'--replace']
    print(datetime.datetime.now(datetime.UTC).isoformat(),'Camera',name,'f',lo,hi,'repair',repeat,flush=True)
    if not a.dry_run:
        subprocess.run([sys.executable,'tools/queue_render.py',*args],check=True)
def stopped():
    if (folder/'STOP').exists():
        print('Paused by STOP',flush=True)
        sys.exit(0)
def valid(f,logs,cut):
    if f not in logs:return False
    row=logs[f];src=folder/row['name']
    if not (row['sha256']==master and row['camera']==cut['camera'] and row['profile']==a.profile):
        raise RuntimeError(f'Unrelated plate in {folder}, frame {f}. Select another destination.')
    return src.exists() and src.stat().st_size==row['size']
for cut in table:
    first=max(a.start,cut['frame']);last=min(a.end,cut['last'])
    if first>last:continue
    for lo in range(first,last+1,a.chunk):
        stopped()
        hi=min(last,lo+a.chunk-1)
        rows=journal()
        if all(valid(i,rows,cut) for i in range(lo,hi+1)):continue
        if not a.dry_run and hashlib.sha256(a.blend.read_bytes()).hexdigest()!=master:raise RuntimeError('Master changed during the render.')
        launch(lo,hi,cut['camera'],[])
        if a.dry_run:continue
        stopped()
        rows=journal()
        bad=[i for i in range(lo,hi+1) if not valid(i,rows,cut)]
        if bad:
            launch(lo,hi,cut['camera'],bad)
            stopped()
            rows=journal()
            assert all(valid(i,rows,cut) for i in range(lo,hi+1)),bad
print('COMPLETED' if not a.dry_run else 'DRY RUN',a.profile,a.start,a.end,master,flush=True)
