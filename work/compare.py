from PIL import Image
from pathlib import Path
from render import Player
import numpy as np
import json,sys
results=[]
for f in sorted(Path(sys.argv[1]).glob('*.tif')):
 tag=Image.open(f).tag_v2
 a=np.fromfile(f,offset=tag[273][0],count=tag[279][0],dtype='uint8').reshape(512,512,4)
 name,fr=f.stem.split('_')
 assert list(a[0,0]) in ([0,0,0,0],[255,255,255,0])
 bg=int(a[0,0][0])
 ae=a[:,:,:3].astype('int16')+((255-a[:,:,3:4]) if bg==0 else 0)
 Image.fromarray(np.clip(ae,0,255).astype('uint8')).save(f.with_suffix('.png'))
 with Player(Path(name+'.tgs')) as p:
  x=p.pixels(int(fr))
  rgb=x[:,:,:3].astype('int16')+(255-x[:,:,3:4])
  mask=x[:,:,3]>127
  mask2=a[:,:,3]>127
  row=dict(suit=name,frame=int(fr),rgb_mae=float(np.abs(rgb-ae).mean()),alpha_iou=float((mask&mask2).sum()/(mask|mask2).sum()))
  results.append(row)
  print(row)
Path('Tests/AfterEffects.json').write_text(json.dumps(results,indent=2))
