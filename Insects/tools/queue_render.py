#!/usr/bin/env python3
"""Resume a local render after interruption. All inputs are relative to the project."""
import os,sys,pathlib,argparse,datetime,time,json,subprocess,shutil
root=pathlib.Path(__file__).resolve().parents[1]
os.chdir(root)
ap=argparse.ArgumentParser()
ap.add_argument('--blend',default='blender/Jurassic_Earth_Master.blend')
ap.add_argument('--profile',default='animatic')
ap.add_argument('--folder')
ap.add_argument('--tag')
ap.add_argument('--retries',type=int,default=3)
ap.add_argument('--blender',default=os.getenv('BLENDER_RENDERER',str(root/'.build/app/blender') if (root/'.build/app/blender').exists() else 'blender'))
ap.add_argument('--threads',type=int,default=16)
args,params=ap.parse_known_args()
base=args.folder or 'renders/'+args.profile
dst=root/base
dst.mkdir(exist_ok=True,parents=True)
tag=args.tag or args.profile
logs=root/'logs'
logs.mkdir(exist_ok=True)
cmd=[args.blender,'-b','--factory-startup',args.blend,'-t',str(args.threads),'--python-exit-code','1','-P','render.py','--','--profile',args.profile,'--folder',base]+params
print('Rendering',args.blend,'to',dst,flush=True)
os.environ['XDG_CACHE_HOME']=str(root/'.cache')
os.environ['OPENBLAS_NUM_THREADS']='2'
for iteration in range(1+args.retries):
    with (logs/(tag+'.txt')).open('a') as log:
        print(datetime.datetime.now().isoformat(),'LAUNCH',cmd,file=log,flush=True)
        code=subprocess.call(cmd,stdout=log,stderr=log)
    if code==0:break
    print('Worker exited with',code,flush=True)
    if (dst/'STOP').exists() or '--replace' in params or code==1 or shutil.disk_usage(dst).free<40*10**9:break
    time.sleep(4)
if code:
    print((logs/(tag+'.txt')).read_text()[-1500:])
sys.exit(code)
