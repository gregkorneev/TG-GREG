"""Measure JSON, retaining composition context. No transcription of artwork to new asset files."""
from pathlib import Path
import csv, collections, json, hashlib, gzip, zipfile
from render import ROOT, Player, load
from overlap import tracks, merged

S, A, V = ROOT/'sources', ROOT/'analysis', ROOT/'preview'
TH = V/'catalog'
TH.mkdir(exist_ok=True)
sha = lambda b: hashlib.sha256(b).hexdigest()


def objects(x):
    if isinstance(x, dict):
        yield x
        for child in x.values():
            if isinstance(child, (dict,list)):
                yield from objects(child)
    elif isinstance(x, list):
        for child in x:
            if isinstance(child,(dict,list)):
                yield from objects(child)


def csvout(file, rows):
    if not rows:
        return
    with (A/file).open('w', encoding='utf-8-sig', newline='') as fp:
        w = csv.DictWriter(fp, list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def data(x):
    tree = list(objects(x))
    types = collections.Counter(o.get('ty') for o in tree)
    timeline = [o['k'] for o in tree if o.get('a') == 1 and isinstance(o.get('k'),list)]
    return dict(groups=types['gr'], paths=types['sh'], morphs=sum(o.get('ty')=='sh' and o['ks'].get('a')==1 for o in tree),
                linear=sum(o.get('ty')=='gf' and o.get('t')==1 for o in tree),
                radial=sum(o.get('ty')=='gf' and o.get('t')==2 for o in tree),
                gf=types['gf'], gs=types['gs'], fl=types['fl'], st=types['st'], trim=types['tm'],
                animated=len(timeline), keys=sum(map(len,timeline)), repeater=types['rp'], star=types['sr'],
                merge=types['mm'], expressions=sum(isinstance(o.get('x'), str) for o in tree))


def layer_rows(x, sample):
    for comp in [x]+x.get('assets', []):
        parents = {l.get('ind'): l.get('nm','') for l in comp.get('layers', [])}
        for layer in comp.get('layers', []):
            ks = layer.get('ks',{})
            props = ' '.join(f"{k}/{len(v['k'])}" for k,v in ks.items() if isinstance(v,dict) and v.get('a')==1 and 'k' in v)
            yield dict(file=sample, comp=comp.get('id','root'), index=layer.get('ind'), name=layer.get('nm',''),
                       parent=layer.get('parent',''), parent_name=parents.get(layer.get('parent'),''), ty=layer.get('ty'),
                       ip=layer.get('ip'), op=layer.get('op'), transforms=props, **data(layer))


def flatten(x):
    return x['layers'] + [l for a in x.get('assets',[]) for l in a.get('layers',[])]


def summarize(x):
    ll = flatten(x)
    types = collections.Counter(l.get('ty') for l in ll)
    return dict(name=x.get('nm',''), version=x.get('v'), tgs=x.get('tgs',''), w=x['w'], h=x['h'], fr=x['fr'],
                ip=x['ip'], op=x['op'], seconds=round((x['op']-x['ip'])/x['fr'],5),
                main=len(x['layers']), total=len(ll), assets=len(x.get('assets',[])),
                shape=types[4], nulls=types[3], precomp=types[0], solids=types[1], images=types[2],
                texts=types[5], cameras=types[13], ddd=sum(bool(i.get('ddd')) for i in ll+[x]),
                mattes=sum(bool(i.get('tt')) for i in ll), masks=sum(bool(i.get('masksProperties')) for i in ll),
                effects=sum(bool(i.get('ef')) for i in ll), remap=sum('tm' in i for i in ll),
                stretched=sum(i.get('sr',1)!=1 for i in ll), auto_orient=sum(i.get('ao',0)!=0 for i in ll),
                **data(x))


def engines(src, name, d):
    from numpy import asarray, mean, abs as absolute
    r = {}
    frames = {}
    for engine in ('rlottie','tlottie'):
        try:
            with Player(src,engine) as p:
                r[engine]=p.frames
                ids = (0, p.frames//2, p.frames-1)
                pics = [p.pixels(i,128) for i in ids]
                r[engine+'_alpha'] = '/'.join(str((i[:,:,3]>0).sum()) for i in pics)
                frames[engine] = asarray(pics, dtype='int16')
                if engine == 'tlottie':
                    picked = max(range(3), key=lambda i: int(pics[i][:,:,3].sum()))
                    r['poster'] = ids[picked]
                    p.still(r['poster'], 184).save(TH/(name+'.png'))
        except Exception as err:
            r[engine] = str(err)
            r[engine+'_alpha'] = ''
    r.setdefault('poster','')
    r['mae_rgba8'] = round(float(mean(absolute(frames['tlottie']-frames['rlottie']))),4) if len(frames)==2 else ''
    return r


def probe():
    reference = json.loads((S/'pack/contest435.json').read_bytes())
    target = json.loads((S/'pack/044.json').read_bytes())
    rows=[]
    for ref,other in zip(reference['layers'], target['layers']):
        left,right = tracks(ref),tracks(other)
        rows.append(dict(layer=ref.get('nm'), identity=all(ref.get(k)==other.get(k) for k in ('ind','parent','nm','ty')),
                         transforms_equal=ref['ks']==other['ks'], shapes_equal=ref.get('shapes')==other.get('shapes'),
                         paths=len(left['paths']), common_paths=len(left['paths'] & right['paths']),
                         paths_equal=left['paths']==right['paths'],
                         path_motion_equal=left['morphs']==right['morphs']))
    csvout('compare044.csv',rows)
    reftracks=merged(reference['layers'])
    allrows, catalog=[],[]
    for p in [S/'pack/contest435.json']+sorted((S/'pack').glob('???.json')):
        raw=p.read_bytes()
        obj=json.loads(raw)
        src=S/'tgs'/(p.stem+'.tgs')
        if src.exists():
            assert load(src)==raw
        allrows.extend(layer_rows(obj,p.stem))
        tr=merged(flatten(obj))
        row=dict(label=p.stem, **summarize(obj), compressed=src.stat().st_size if src.exists() else '',
                 raw=len(raw), same_paths=len(tr['paths']&reftracks['paths']), same_morphs=len(tr['morphs']&reftracks['morphs']),
                 same_transforms=len(tr['transforms']&reftracks['transforms']), **engines(src if src.exists() else raw,p.stem,obj))
        catalog.append(row)
    csvout('layers.csv',allrows)
    csvout('catalog.csv',catalog)
    (A/'catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=1))


if __name__=='__main__':
    probe()
