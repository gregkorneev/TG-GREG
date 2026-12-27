import json,numpy as np
from pathlib import Path
from render import Player
from preview import objects
from copy import deepcopy
d=json.load(open('Design/Navy.json'))
with Player(d) as player:
 original=player.pixels(90)
def compare(t,m):
 with Player(m,'rlottie') as r,Player(m) as a:
  x,y=r.pixels(90),a.pixels(90)
  print(t,'vs orig tl',np.abs(x.astype('int16')-original).mean(), 'vs new tl',np.abs(x.astype('int16')-y).mean())
compare('control',d)
for kind in ['e','r-front','no-r','bezt','hold','order','names']:
 m=deepcopy(d)
 for o in objects(m):
  if kind=='e' and o.get('a')==1 and 'k' in o:
   for k,z in zip(o['k'],o['k'][1:]):k['e']=z['s']
  if kind=='bezt' and 'i' in o and 't' in o and 's' in o:
   for e in ('i','o'):
    for k in ('x','y'): o[e][k]=[o[e][k]]
  if kind=='hold' and 'i' in o and 't' in o and 's' in o:
   o['h']=0
 for l in m['layers']:
  if kind=='r-front':
   l['ks']={'r':l['ks']['r'],**l['ks']}
  if kind=='no-r':
   l['ks']['r']={'a':0,'k':0}
  if kind=='order':
   l['ks']={k:l['ks'][k] for k in ('o','r','p','a','s')}
  if kind=='names':
   l['ks']['r']['ix']=10
 compare(kind,m)
