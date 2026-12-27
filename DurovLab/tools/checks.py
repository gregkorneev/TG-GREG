"""Functional checks, native AE white-background comparison and the two original wardrobe tests."""
import json, gzip, hashlib
from pathlib import Path
from contextlib import ExitStack
from PIL import Image
import numpy as np
from inspect_pack import S,A,V,ROOT,sha,summarize,csvout
from render import Player,load,straight
from playback import mae
from suit import OUT


def tiff(file):
    # Adobe TIFF stores the fourth component as unspecified and RGB matted against white.
    image=Image.open(file)
    tag=image.tag_v2
    assert tag[259]==1 and tag[277]==4 and tag[258]==(8,8,8,8) and tag[284]==1
    assert tag[274]==1 and len(tag[273])==1
    data=np.fromfile(file,offset=tag[273][0],count=tag[279][0],dtype='uint8').reshape(512,512,4)
    assert list(data[0,0])==[255,255,255,0]
    return data


def ae():
    d=OUT/'adobe'
    info=[]
    with Player(S/'tgs/contest435.tgs') as t,Player(S/'tgs/contest435.tgs','rlottie') as r:
        for n in [0,80,103]:
            reference=tiff(d/f'FunkoPD_{n:04d}.tif')
            Image.fromarray(reference[:,:,:3]).save(V/f'ae-{n}.png')
            for p in t,r:
                pixels=p.pixels(n)
                mask1=reference[:,:,3]>=128
                mask2=pixels[:,:,3]>=128
                rgb=np.minimum(255,pixels[:,:,:3].astype('int16')+(255-pixels[:,:,3:4])).astype('uint8')
                Image.fromarray(rgb).save(V/f'{p.engine}-{n}.png')
                diff=np.abs(rgb.astype('int16')-reference[:,:,:3])
                Image.fromarray(np.clip(diff*8,0,255).astype('uint8')).save(V/f'diff-{p.engine}-{n}.png')
                info.append(dict(frame=n,engine=p.engine,rgb_mae=round(float(diff.mean()),5),
                      alpha_mae=round(mae(pixels[:,:,3],reference[:,:,3]),5),
                      iou=round(float((mask1&mask2).sum()/(mask1|mask2).sum()),7),
                      pixels_max_gt10=int((diff.max(axis=2)>10).sum())))
    copy=tiff(d/'metadata_0080.tif')
    native=tiff(d/'FunkoPD_0080.tif')
    result=dict(comparison=info,renamed_different_pixels=int(np.any(copy!=native,axis=2).sum()))
    (A/'adobe.json').write_text(json.dumps(result,indent=2))
    print('AE',result)


def wardrobe():
    reports=[]
    for name in ('navy','ivory'):
        test=OUT/(name+'-tg.tgs')
        expected=load(OUT/(name+'.json'))
        obj=json.loads(expected)
        assert json.loads(load(test))==obj==json.loads(load(OUT/(name+'.tgs')))
        stats=summarize(obj)
        assert (obj['w'],obj['h'],obj['fr'],obj['op']-obj['ip'],obj['tgs'])==(512,512,60,120,1)
        assert not any(stats[k] for k in ['gs','ddd','images','texts','effects','masks','mattes','repeater','star','expressions','stretched','remap'])
        assert test.stat().st_size<65536
        frames=[]
        with Player(test) as p,Player(test,'rlottie') as q,Player(expected) as original:
            assert p.frames==q.frames==120 and p.fps==q.fps==60
            diffs=[]
            margin=512
            for n in range(p.frames):
                x,y=p.pixels(n),q.pixels(n)
                assert np.array_equal(x,original.pixels(n))
                diffs.append(mae(x,y))
                if n==0:
                    start=x
                for data in x,y:
                    ix,iy=np.nonzero(data[:,:,3])
                    margin=min(margin,int(min(ix.min(),iy.min(),511-ix.max(),511-iy.max())))
                if n%2==0:
                    frames.append(p.still(n,288))
            assert margin>0
            info=dict(name=name,frames=p.frames,rate=p.fps,bytes=test.stat().st_size,margin=margin,
                      cross_mae=round(float(np.mean(diffs)),5),seam_mae=round(mae(x,start),5),
                      json_vs_tgs_pixels_different=0,stats=stats)
            reports.append(info)
            p.still(0).save(V/(name+'.png'))
            for w in (20,32,100):
                p.still(0,w).save(V/(name+'-'+str(w)+'.png'))
            # Lossless animated WebP for the HTML page. Timing sums to exactly two seconds.
            frames[0].save(V/(name+'.webp'),save_all=True,append_images=frames[1:],format='WEBP',
                           loop=0,duration=[33,34,33]*20,lossless=True,method=3)
    d1,d2=[json.loads(load(OUT/(s+'-tg.tgs'))) for s in ('navy','ivory')]
    assert d1['layers'][1:]==d2['layers'][1:]
    assert d1['layers'][0]['ks']==d2['layers'][0]['ks']
    assert d1['layers'][0]['shapes']!=d2['layers'][0]['shapes']
    (A/'wardrobe.json').write_text(json.dumps(reports,indent=2))
    print('Wardrobe', [{k:v for k,v in z.items() if k!='stats'} for z in reports])


def pack():
    m=json.loads((S/'telegram_manifest.json').read_bytes())
    assert len(m)==113 and len(set(x['document_id'] for x in m))==113
    checks=json.loads((A/'telegram-check.json').read_bytes())
    results={row['label']:row['passed_layer_checks'] for row in checks}
    c=json.loads((A/'catalog.json').read_bytes())
    assert set(x['label'] for x in m)==set(x['label'] for x in c)
    for row in c:
        i=row['label']
        assert row['tlottie']==row['rlottie'] and (row['fr'],row['w'],row['h'])==(60,512,512)
        assert 0<row['seconds']<=3 and 0<row['compressed']<=65536
        assert all(int(k)>0 for key in ['tlottie_alpha','rlottie_alpha'] for k in row[key].split('/'))
    print('Missed gradient strokes', [r['label'] for r in c if results[r['label']] and r['gs']])
    assert (S/'PD.aep').read_bytes()==(OUT/'adobe/PD-copy.aep').read_bytes()
    assert sha((S/'PD.aep').read_bytes())==json.loads((A/'aep.json').read_bytes())['sha256']


if __name__=='__main__':
    pack()
    ae()
    wardrobe()
