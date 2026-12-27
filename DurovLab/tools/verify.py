"""Local checks. No network, execution of projects or changes to downloaded materials."""
import base64
import csv
import gzip
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import tarfile
from urllib.parse import unquote, urlsplit
import zipfile

ROOT=Path(__file__).resolve().parents[1]
S,A=ROOT/'sources',ROOT/'analysis'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def csvdata(name):
    with (A/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def verify_sources():
    manifest=load(S/'telegram_manifest.json')
    catalog=load(A/'catalog.json')
    assert len(catalog)==len(manifest)==113
    originals={}
    assert digest((S/'PD.aep').read_bytes())=='72d00956d228d572494eea3e8d43ebee86d3f49add3230e54578217b42861cd9'
    for row,stats in zip(manifest,catalog):
        k=row['label']
        raw=(S/'tgs'/(k+'.tgs')).read_bytes()
        assert stats['label']==k and stats['compressed']==row['bytes']==len(raw)
        assert digest(raw)==row['sha256']
        decoded=gzip.decompress(raw)
        assert decoded==(S/'pack'/(k+'.json')).read_bytes()
        assert digest(decoded)==row['json_sha256']
        originals[k]=raw
    pairs=load(A/'matches.json')
    for row in pairs:
        with zipfile.ZipFile(S/'contest'/(row['entry']+'.zip')) as z:
            assert z.read(row['member'])==originals[row['label']]
            if row['aep_same_stem']:
                assert row['aep_same_stem'] in z.namelist()
    assert len({r['label'] for r in pairs})==90 and len({r['entry'] for r in pairs})==42
    assert len(csvdata('contest.csv'))==196 and len(csvdata('pairs.csv'))==56
    assert len(csvdata('aep_geometry.csv'))==876 and len(csvdata('geometry111.csv'))==527
    assert len(csvdata('compositions.csv'))==261
    full=load(A/'full_playback.json')
    assert len(full)==113 and sum(r['frames'] for r in full)==19670
    assert full[0]['renamed_frames_different']==0
    for row, stats in zip(full,catalog):
        assert row['label']==stats['label'] and row['frames']==stats['tlottie']==stats['rlottie']
        assert row['blank']==0
    assert len(csvdata('full_playback.csv'))==19670
    assert len(list((S/'contest/directories').glob('*.json')))>=195
    for row in load(A/'wardrobe.json'):
        assert row['margin']>=16 and row['frames']==120 and not row['json_vs_tgs_pixels_different']
    assert sum(not x['passed_layer_checks'] for x in load(A/'telegram-check.json'))==86
    for key in ['navy','ivory']:
        raw=(ROOT/'experiments'/(key+'-tg.tgs')).read_bytes()
        assert json.loads(gzip.decompress(raw))==load(ROOT/'experiments'/(key+'.json'))
        originals[key]=raw
    bundle=json.loads((ROOT/'report/data.js').read_text().split('const study = ',1)[1])
    assert set(bundle['movies'])==set(originals)
    for key,raw in originals.items():
        assert base64.b64decode(bundle['movies'][key]['data'],validate=True)==raw
    assert base64.b64decode(bundle['wasm'],validate=True)==(S/'tlottie.nosimd.wasm').read_bytes()
    assert load(A/'adobe.json')['renamed_different_pixels']==0
    assert load(A/'aep.json')['after_bisection']==876
    print('Verified AEP, 113 original files, 90 archive matches, 2 generated tests, WASM payload and reports.')


def version_report():
    def get(archive, suffix):
        candidates=[t for t in archive.getmembers() if t.name.endswith(suffix)]
        assert len(candidates)==1
        return archive.extractfile(candidates[0]).read()
    def version(buf):
        return re.search(rb"var version_number\s*=\s*'([^']+)'",buf).group(1).decode()
    with tarfile.open(S/'bodymovin.tar.gz') as src,zipfile.ZipFile(S/'bodymovin-tg.zxp') as zxp:
        code=zxp.read('jsx/dataManager.jsx')
        assert get(src,'/bundle/jsx/dataManager.jsx')==code==(S/'validator/dataManager.jsx').read_bytes()
        assert get(src,'/src/helpers/DataCompressorHelper.js')==(S/'validator/DataCompressorHelper.js').read_bytes()
        data=dict(tag=load(S/'bodymovin-release.json')['tag_name'],
                  source_commit=load(S/'bodymovin-commit.json')['sha'],
                  source_render_version=version(get(src,'/bundle/jsx/renderManager.jsx')),
                  zxp_render_version=version(zxp.read('jsx/renderManager.jsx')),
                  dataManager_sha256=digest(code),same_dataManager=True,
                  zxp_sha256=digest((S/'bodymovin-tg.zxp').read_bytes()))
    with tarfile.open(S/'tlottie.tar.gz') as tl:
        assert get(tl,'/examples/web/tlottie.nosimd.wasm')==(S/'tlottie.nosimd.wasm').read_bytes()
        commit=next(x['sha'] for x in load(S/'mac-submodules.json') if x['name']=='tlottie')
        assert tl.getnames()[0].split('/')[0]=='tlottie-'+commit
        data['tlottie_commit']=commit
    data['rlottie_commit']=load(S/'rlottie-commit.json')['sha']
    print(data)
    if '--record' in sys.argv:
        (A/'versions.json').write_text(json.dumps(data,indent=2)+'\n')
    else:
        assert load(A/'versions.json')==data


class Links(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k not in ['src','href'] or not v:
                continue
            target=urlsplit(v)
            if not target.scheme and target.path:
                path=ROOT/unquote(target.path)
                assert path.exists(), path


if __name__=='__main__':
    verify_sources()
    version_report()
    if '--record' not in sys.argv:
        for name in ['index.html','study.html','run.html']:
            Links().feed((ROOT/name).read_text())
        print('All static local links resolved.')
