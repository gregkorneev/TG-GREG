"""Test whether the same-stem AEP and exact pack TGS also share root-comp geometry."""
import gc
import json
from pathlib import Path
import tempfile
import zipfile
import py_aep
from aep import S,A,csvout,tree,paths,layout,compare


def inspect(record, tmp):
    label=record['label']
    doc=json.loads((S/'pack'/(label+'.json')).read_bytes())
    with zipfile.ZipFile(S/'contest'/(record['entry']+'.zip')) as archive:
        tmp.write_bytes(archive.read(record['aep_same_stem']))
    project=py_aep.parse(tmp).project
    comps=[c for c in project.compositions if c.name==doc.get('nm') and c.frame_rate==60]
    meta=dict(label=label,entry=record['entry'],project=record['aep_same_stem'],comp=doc.get('nm',''),
              layers=len(doc['layers']),root_paths=0,samples=0,matched=0,max_error=None,compared_frames=0,
              max_time_error=None,unpaired_paths=0,outcome='')
    if len(comps)!=1:
        meta['outcome']='no_unique_60fps_comp'
        return meta,[]
    comp=comps[0]
    if [item[:3] for item in layout(comp)]!=[[l['ind'],l.get('nm'),l.get('parent')] for l in doc['layers']]:
        meta['outcome']='different_layout'
        return meta,[]
    samples=[]
    for l,r in zip(comp.layers,doc['layers']):
        src=[p for p,v in tree(l) if v and p.match_name=='ADBE Vector Shape']
        dst=list(paths(r.get('shapes',[])))
        meta['root_paths']+=len(dst)
        if len(src)!=len(dst):
            meta['unpaired_paths']+=max(len(src),len(dst))
            continue
        for idx,(a,b) in enumerate(zip(src,dst),1):
            try:
                rows=list(compare(b,a,l.name,idx))
                samples.extend(rows)
            except (AssertionError,KeyError,IndexError,TypeError,ValueError):
                meta['unpaired_paths']+=1
    errors=[r['normalized_error'] for r in samples if r['normalized_error'] is not None]
    times=[r['error_frame'] for r in samples if r['error_frame'] is not None]
    meta.update(samples=len(samples),matched=sum(r['closed_match'] and r['normalized_error'] is not None and
               r['normalized_error']<=.001 for r in samples),max_error=max(errors,default=None),
               compared_frames=len(times),max_time_error=max(times,default=None))
    meta['outcome']='all_root_shapes' if len(samples)>0 and meta['matched']==len(samples) and not meta['unpaired_paths'] else 'partial'
    return meta,samples


def run():
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        for r in sorted(json.loads((A/'matches.json').read_bytes()),key=lambda x:x['label']):
            if not r['aep_same_stem'] or not r['identical_tgs']:
                continue
            row,detail=inspect(r,Path(tmp)/'sample.aep')
            rows.append(row)
            if r['label']=='111':
                csvout('geometry111.csv',detail)
            gc.collect()
    csvout('pairs.csv',rows)
    from collections import Counter
    print(Counter(r['outcome'] for r in rows))
    print('Tested samples, matched samples',sum(r['samples'] for r in rows),sum(r['matched'] for r in rows))
    print([r for r in rows if r['label']=='111'])


if __name__=='__main__':
    run()
