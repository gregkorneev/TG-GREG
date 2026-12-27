"""Build a file://-friendly data bundle. Author attribution and document IDs remain strings."""
from pathlib import Path
import base64
import json

ROOT=Path(__file__).resolve().parents[1]
S,A=ROOT/'sources',ROOT/'analysis'


def load(path):
    return json.loads(path.read_bytes())


def pack(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')


def build():
    movies={}
    checks={r['label']:r['passed_layer_checks'] for r in load(A/'telegram-check.json')}
    matches={r['label']:r for r in load(A/'matches.json') if r['identical_tgs']}
    ids={r['label']:r for r in load(S/'telegram_manifest.json')}
    for row in load(A/'catalog.json'):
        key=row['label']
        movies[key]={**row,**ids[key],'match':matches.get(key),'check':checks[key],
                     'data':pack(S/'tgs'/(key+'.tgs'))}
    for row in load(A/'wardrobe.json'):
        key=row['name']
        movies[key]={**row['stats'],'label':key,'check':checks[key],'bytes':row['bytes'],
                     'data':pack(ROOT/'experiments'/(key+'-tg.tgs'))}
    assert len(movies)==115
    evidence=dict(movies=movies,wasm=pack(S/'tlottie.nosimd.wasm'),ae=load(A/'adobe.json')['comparison'])
    out=ROOT/'report'/'data.js'
    out.write_text('/* Private offline copies. See sources/LICENSE-tlottie and README.md */\nconst study = '+
                   json.dumps(evidence,separators=(',',':'),ensure_ascii=True)+'\n')
    print(len(movies), 'documents in',out.name,out.stat().st_size,'bytes')


if __name__=='__main__':
    build()
