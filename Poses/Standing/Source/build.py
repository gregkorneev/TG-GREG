"""Build the single Navy model locally."""
from rig import Scene, OUT
from portrait import face
from tailoring import outfit
import json
import gzip


def build(style):
    s=Scene(style)
    outfit(s)
    face(s)
    return s.movie()


if __name__=='__main__':
    style=json.loads((OUT/'Source/wardrobe.json').read_bytes())['Navy']
    doc=build(style)
    raw=json.dumps(doc,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode()
    (OUT/'Design/Navy.json').write_bytes(raw)
    data=gzip.compress(raw,compresslevel=9,mtime=0)
    (OUT/'Navy.tgs').write_bytes(data)
    print('Navy',len(doc['layers']),'layers',sum(len(l.get('shapes',[])) for l in doc['layers']),'paths',len(data),'bytes')
