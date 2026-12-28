"""Optional cross-check. Render the specified comp natively to a fresh temporary folder and compare to tlottie."""
import os
import json
import tempfile
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from render import Player
from rig import OUT, END

CLI=os.environ.get('AERENDER','/Applications/Adobe After Effects 2027/aerender')
TEMPLATE=os.environ.get('TEMPLATE','Последовательность TIFF с альфа-каналом')


def read_tiff(f):
    with Image.open(f) as im:
        tag=im.tag_v2
        assert tag[259]==1 and tag[277]==4 and tag[258]==(8,8,8,8) and tag[284]==1
        assert tag[274]==1 and len(tag[273])==1
        a=np.fromfile(f,offset=tag[273][0],count=tag[279][0],dtype='uint8').reshape(512,512,4)
    assert list(a[0,0]) in ([0,0,0,0],[255,255,255,0])
    matte=a[0,0,0]
    return a[:,:,:3].astype('int16')+((255-a[:,:,3:4]) if matte==0 else 0),a[:,:,3]


def compare(name, project='Standing.aep', *, composition=None):
    rows=[]
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/(name+'_[####].tif')
        args=[CLI,'-project',str(OUT/project),'-comp',composition or name,'-s','0','-e',str(END-1),
              '-OMtemplate',TEMPLATE,'-output',str(target),'-mfr','OFF','40','-close','DO_NOT_SAVE_CHANGES','-sound','OFF']
        run=subprocess.run(args,capture_output=True,timeout=180)
        if run.returncode:
            raise RuntimeError((run.stdout+run.stderr).decode(errors='replace')[-1500:])
        with Player(OUT/(name+'.tgs')) as player:
            for frame in range(END):
                f=Path(tmp)/(name+'_%04d.tif'%frame)
                ae,alpha=read_tiff(f)
                x=player.pixels(frame)
                rgb=x[:,:,:3].astype('int16')+(255-x[:,:,3:4])
                mask=x[:,:,3]>127
                mask2=alpha>127
                row=dict(frame=frame,rgb_mae=round(float(np.abs(rgb-ae).mean()),5),
                         alpha_iou=round(float((mask&mask2).sum()/(mask|mask2).sum()),7))
                rows.append(row)
                if frame in (0,35,60,90,134):
                    Image.fromarray(np.clip(ae,0,255).astype('uint8')).save(OUT/'Tests'/('AE-'+name+'-%03d.png'%frame))
    print(name,'min IoU',min(r['alpha_iou'] for r in rows),'max error',max(r['rgb_mae'] for r in rows),flush=True)
    return rows


if __name__=='__main__':
    report={'Navy':compare('Navy')}
    (OUT/'Tests/AfterEffects.json').write_text(json.dumps(report,indent=1))

