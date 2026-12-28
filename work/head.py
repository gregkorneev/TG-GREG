import gzip
import json
from pathlib import Path

from rig import Scene, fixed
from portrait import face
from render import Player
s=Scene({'name':'Head','cut':'single'})
face(s)
s.ids['Jacket']=999
m=s.movie()
m['layers'][-2].pop('parent')
for l in m['layers']:
    if l["nm"]=="Head":
        l["ks"]["s"] = fixed([210,210,100])
        for k in l["ks"]["p"]["k"]:
            k["s"][1]+=131
    if l.get("parent")==999:
        del l['parent']
print(len(gzip.compress(json.dumps(m,separators=(',',':')).encode())))
with Player(m) as p:
    for i in (0,57,90):
        p.still(i,610).save(Path(__file__).with_name(f'head{i}.png'))
