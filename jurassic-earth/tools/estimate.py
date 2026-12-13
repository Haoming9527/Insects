#!/usr/bin/env python3
"""Duration-weighted prediction based on measured, real 4K test frames.

Use the median of repeated timings per camera. For a sample-cap change, scale
the time above a small fixed per-frame cost. This is a planning device. It
does not infer the number of paths chosen by the adaptive sampler.
"""
import json,statistics,sys,argparse,datetime,collections,time,math
from pathlib import Path
base=Path(__file__).resolve().parents[1]
def load(f):return json.loads((base/f).read_text())
def measurements(f):
    if not f.exists():return {}
    with f.open() as log:
        return {d['frame']:d for line in log if line.endswith('\n') and line.strip() for d in [json.loads(line)]}
def estimate(folder,run,overhead,now):
    shots=load('caches/edit_map.json')
    opts=load('config/renders.json')['final']
    prior=measurements(base/folder/'frames.jsonl')
    done=measurements(base/run/'frames.jsonl')
    if not prior:raise SystemExit('No benchmark results yet')
    default=statistics.mean(e['elapsed'] for e in prior.values())
    total=0;projected=0;count=0;bytes_out=0;results=[]
    for s in shots:
        seq=range(s['frame'],s['last']+1)
        n=s['camera']
        budget=opts.get('shots',{}).get(n,{}).get('samples',opts['samples'])
        row=[prior[f] for f in seq if f in prior]
        actual=[done[f] for f in seq if f in done]
        left=len(seq)-len(actual)
        sec0=statistics.mean(e['elapsed'] for e in row) if row else default
        sz=statistics.mean(e['size'] for e in (row or list(prior.values())))
        sec=statistics.mean(overhead+max(0,e['elapsed']-overhead)*budget/e['samples'] for e in row) if row else default
        measured=statistics.mean(e['elapsed'] for e in actual) if actual else None
        total+=sec0*len(seq)
        count+=len(seq) if row else 0
        forecast=measured if len(actual)>18 else sec
        projected+=forecast*left;bytes_out+=sz*left
        results.append(dict(shot=n,frames=len(seq),tests=[e['frame'] for e in row],seconds_per_test=round(sec0,4) if row else None,
                  sample_cap=budget,elapsed_in_final=round(sum(e['elapsed'] for e in actual),4),
                  seconds_per_frame=round(forecast,4),remaining=left,remaining_seconds=round(forecast*left,4)))
        print(f"{n:<28} {len(row):2d} tests   {sec0:5.2f} s / {budget:2d}    {forecast:5.2f} s   {left:3d} left    {forecast*left/60:6.1f} min")
    stamp=datetime.datetime.fromtimestamp(now+projected,datetime.UTC)
    print(f'{len(prior)} test plates | {count} frames in tested intervals | observed weighted baseline {total/3600:.2f} h')
    print(f'{len(done)} delivered | {bytes_out/10**9:.2f} GB projected additional EXRs | {projected/3600:.2f} hours remaining | ETA {stamp.isoformat()}')
    return dict(cut_intervals=results,measured_benchmark_frames=len(prior),frames_in_tested_intervals=count,
        assumed_fixed_overhead=overhead,baseline_seconds=total,planned_seconds_remaining=projected,completed_frames=len(done),
        planned_finish=stamp.isoformat(),exr_size_remaining=bytes_out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--folder',type=Path,default=Path('renders/benchmark'))
    p.add_argument('--run',type=Path,default=Path('renders/final'))
    p.add_argument('--save',type=Path)
    p.add_argument('--overhead',type=float,default=1.3)
    a=p.parse_args()
    data=estimate(a.folder,a.run,a.overhead,time.time())
    if a.save:a.save.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
