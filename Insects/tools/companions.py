#!/usr/bin/env python3
"""Resumable GPU runs for the three covers, 22 diagnostic plates and studio.

Pass one or more of 'covers', 'passes', 'studio'. Paths are project-relative.
"""
from pathlib import Path
import argparse,os,sys,subprocess,json,hashlib
base=Path(__file__).resolve().parents[1]
os.chdir(base)
ap=argparse.ArgumentParser()
ap.add_argument('jobs',nargs='+',choices=['covers','passes','studio'])
ap.add_argument('--dry-run',action='store_true')
ap.add_argument('--replace',action='store_true')
opt=ap.parse_args()

def queue(profile,frames,camera=None,studio=False):
    path=Path('renders')/profile
    master=Path('blender')/('Anatomy_of_the_Film.blend' if studio else 'Jurassic_Earth_Master.blend')
    args=[sys.executable,'tools/queue_render.py','--blend',str(master),
          '--profile',profile,'--only',','.join(map(str,frames))]
    if camera:args+=['--camera',camera]
    if opt.replace:args+=['--replace']
    print(profile,camera,'f',min(frames),max(frames),'count',len(frames),flush=True)
    if opt.dry_run:return
    subprocess.run(args,check=True)
    if (path/'STOP').exists():raise SystemExit('Stopped on request')
    sha=hashlib.file_digest(master.open('rb'),'sha256').hexdigest()
    rows={r['frame']:r for r in map(json.loads,(path/'frames.jsonl').read_text().splitlines())}
    for f in frames:
        r=rows[f]
        assert r['sha256']==sha and r['profile']==profile
        assert r['size']==(path/r['name']).stat().st_size
        assert not camera or r['camera']==camera

for job in opt.jobs:
    if job=='covers':
        for cover in json.loads(Path('config/covers.json').read_text()):
            queue('cover',[cover['frame']],camera=cover['name'])
    elif job=='passes':
        queue('passes',json.loads(Path('config/multilayer_frames.json').read_text()))
    elif job=='studio':
        # Film inserts occupy blocks 9, 11 and 12 in tools/cut_lab.py
        for fr in [range(1,241),range(241,481),range(541,601)]:
            queue('breakdown',list(fr),studio=True)
print('All jobs checked' if not opt.dry_run else 'Dry run only',flush=True)
