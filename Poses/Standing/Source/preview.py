"""Validate and render the Navy animation and lossless WebP preview."""
from contextlib import ExitStack
import gzip
import json
from hashlib import sha256
import numpy as np
from PIL import Image
from rig import END, OUT
from render import Player


def objects(root):
    if isinstance(root,dict):
        yield root
        for val in root.values():
            yield from objects(val)
    if isinstance(root,list):
        for row in root:
            yield from objects(row)


def valid(name, *, hidden_turns=()):
    packed=(OUT/(name+'.tgs')).read_bytes()
    doc=json.loads(gzip.decompress(packed))
    assert doc==json.loads((OUT/'Design'/(name+'.json')).read_bytes())
    assert (doc['tgs'],doc['ip'],doc['op'],doc['fr'],doc['w'],doc['h'])==(1,0,180,60,512,512)
    assert not doc['assets'] and len(packed)<=65536
    ids={layer['ind'] for layer in doc['layers']}
    assert len(ids)==len(doc['layers'])
    hidden_rotations=set()
    for layer in doc['layers']:
        # A fully faded spark may reset its angle while invisible at the seam.
        opacity=layer['ks']['o']
        if layer['nm'] in hidden_turns:
            assert opacity['a'] and opacity['k'][0]['s']==opacity['k'][-1]['s']==[0]
            assert not any(other.get('parent')==layer['ind'] for other in doc['layers'])
            hidden_rotations.add(id(layer['ks']['r']))
        assert layer['ty'] in [3,4] and layer.get('parent') in ids | {None}
    for ob in objects(doc):
        assert not ob.keys() & {'ef','masksProperties','tm','tt','refId'}
        assert ob.get('ty') in (None,3,4,'gr','sh','tr','fl','gf')
        assert not isinstance(ob.get('x'),str)
        if ob.get('a')==1 and isinstance(ob.get('k'),list):
            ks=ob['k']
            assert all(ks[i]['t']<ks[i+1]['t'] for i in range(len(ks)-1))
            assert ks[0]['s']==ks[-1]['s'] or id(ob) in hidden_rotations, (ks[0],ks[-1])
            if isinstance(ks[0]['s'][0],dict):
                assert len({len(k['s'][0]['v']) for k in ks})==1
        if 'v' in ob and isinstance(ob['v'],list):
            assert ob['c'] and len(ob['v'])==len(ob['i'])==len(ob['o'])
    return doc


def mae(x,y):
    return float(np.mean(np.abs(x.astype('int16')-y)))


def validate(name, *, expected_distinct=None, hidden_turns=()):
    data=OUT/(name+'.tgs')
    movie=valid(name, hidden_turns=hidden_turns)
    report=dict(name=name,bytes=data.stat().st_size,sha256=sha256(data.read_bytes()).hexdigest(),
                frames=END,rate=60,layers=len(movie['layers']),paths=sum(o.get('ty')=='sh' for o in objects(movie)),
                animated_paths=sum(o.get('ty')=='sh' and o['ks']['a'] for o in objects(movie)),gradients=sum(o.get('ty')=='gf' for o in objects(movie)))
    with ExitStack() as scope:
        t,r=[scope.enter_context(Player(data,kind)) for kind in ('tlottie','rlottie')]
        assert t.frames==r.frames==END and t.fps==r.fps==60
        diffs=[]
        steps=[]
        margins=[]
        unique=set()
        for i in range(END):
            a,b=t.pixels(i),r.pixels(i)
            for image in (a,b):
                ys,xs=np.nonzero(image[:,:,3])
                assert len(ys)>10000
                margins.append(int(min(xs.min(),ys.min(),511-xs.max(),511-ys.max())))
            if i==0:
                first=a
            else:
                steps.append(mae(a,prev))
            diffs.append(mae(a,b))
            unique.add(sha256(a.tobytes()).digest())
            prev=a
        report.update(minimum_margin=min(margins),blank=0,distinct_frames=len(unique),cross_mean=float(np.mean(diffs)),
                      largest_cross_difference=max(diffs),seam=mae(a,first),p95_delta=float(np.percentile(steps,95)))
        assert max(diffs)<1.0, 'Possible transform mismatch between renderers'
        assert report['minimum_margin']>0 and report['seam']<report['p95_delta']
        # An intentional hold can repeat the opening frame for part of the loop.
        if expected_distinct is None:
            assert len(unique)>150
        else:
            assert len(unique)==expected_distinct and report['seam']==0
        (OUT/'Preview').mkdir(exist_ok=True)
        t.still(0,1536).save(OUT/'Design'/(name+'.png'))
        for f in (0,35,60,90,125,179):
            t.still(f,512).save(OUT/'Tests'/('TGS-'+name+'-%03d.png'%f))
    print(report,flush=True)
    return report


def preview(src,name,side):
    with Player(src) as player:
        frames=[player.still(i,side) for i in range(0,180,2)]
        path=OUT/'Preview'/(name+'.webp')
        frames[0].save(path,format='WEBP',save_all=True,append_images=frames[1:],lossless=True,
                       method=3,duration=[33,34,33]*30,loop=0)
    with Image.open(path) as im:
        assert im.info['loop']==0
        duration=0
        for i in range(im.n_frames):
            im.seek(i)
            im.load()
            duration+=im.info['duration']
        assert duration==3000
    print(path.name,path.stat().st_size,flush=True)


if __name__=='__main__':
    results=[validate('Navy')]
    (OUT/'Tests/playback.json').write_text(json.dumps(results,indent=2)+'\n')
    preview(OUT/'Navy.tgs','Navy',420)
