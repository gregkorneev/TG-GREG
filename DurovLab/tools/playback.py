"""Evaluate existing documents without writing modified artwork. Static renders and numerical results only."""
import json, gzip, time, sys
from contextlib import ExitStack
import numpy as np
from render import ROOT,Player,load,straight
from inspect_pack import csvout,sha,S,A,V

PROBES=['contest435','044','091','111','036','001','053','055','012']
PHASES=[0,36,80,103,125,160,178]


def mae(a,b):
    return float(np.mean(np.abs(a.astype(np.int16)-b)))


def run(label,path,markers=False):
    raw=load(path)
    doc=json.loads(raw)
    check=label=='contest435'
    if check:
        # Internal labels only. No modified artwork, compressed file or animation is saved.
        baseline=json.loads(raw)
        root=next(l for l in doc['layers'] if l['nm']=='all')
        root['nm']='LAB_ROOT'
        transient=gzip.compress(json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=9,mtime=0)
        assert json.loads(load(transient))==doc
        root['nm']='all'
        assert baseline==doc
    times=[]
    count=0
    blank=0
    first=None
    mismatched=0
    frame_ids=set()
    prev=None
    with ExitStack() as stack:
        a=stack.enter_context(Player(path,'tlottie'))
        b=stack.enter_context(Player(path,'rlottie'))
        if check:
            test=stack.enter_context(Player(transient,'tlottie'))
        assert a.frames==b.frames and a.fps==b.fps==doc['fr']
        for n in range(a.frames):
            t0=time.perf_counter()
            x=a.pixels(n)
            t1=time.perf_counter()
            y=b.pixels(n)
            t2=time.perf_counter()
            missing=int(not x[:,:,3].any()) + 2*int(not y[:,:,3].any())
            blank+=int(bool(missing))
            frame_ids.add(sha(x.tobytes()))
            if check and not np.array_equal(x,test.pixels(n)):
                mismatched+=1
            if n==0:
                first=x
            edge=any(z.any() for z in [x[[0,-1],:,3],x[:,[0,-1],3]])
            count+=int(edge)
            if n in PHASES and label in ['contest435','044','111','091','036','001','055']:
                straight(x).save(V/(label+'-'+str(n)+'.png'))
            times.append(dict(label=label,frame=n,tlottie_ms=round(1000*(t1-t0),4),rlottie_ms=round(1000*(t2-t1),4),
                              diff=round(mae(x,y),6),step=round(mae(x,prev),6) if prev is not None else 0.,edge=int(edge),blank_mask=missing))
            prev=x
    info=dict(label=label,frames=len(times),fps=a.fps,unique_frames_tlottie=len(frame_ids),
              bytes=path.stat().st_size,decoded=len(raw),blank=blank,edge_contact=count,
              mean_mae=round(float(np.mean([t['diff'] for t in times])),5),max_frame_mae=max(t['diff'] for t in times),
              seam_mae=round(mae(x,first),6),p95_step=round(float(np.percentile([t['step'] for t in times[1:]],95)),6),
              tlottie_median_ms=round(float(np.median([t['tlottie_ms'] for t in times])),4),
              rlottie_median_ms=round(float(np.median([t['rlottie_ms'] for t in times])),4))
    if check:
        info.update(renamed_frames_different=mismatched,renamed_gzip_bytes=len(transient))
    return info,times


if __name__=='__main__':
    summary,details=[],[]
    full='--all' in sys.argv
    ids=[r['label'] for r in json.loads((A/'catalog.json').read_bytes())] if full else PROBES
    name='full_playback' if full else 'playback'
    for label in ids:
        item,rows=run(label,S/'tgs'/(label+'.tgs'))
        print(item,flush=True)
        summary.append(item)
        details.extend(rows)
    csvout(name+'.csv',details)
    (A/(name+'.json')).write_text(json.dumps(summary,indent=1))
