"""Embed the Navy TGS, the viewer and the WASM renderer."""
import base64
from pathlib import Path
import json
from rig import OUT

def b64(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')

if __name__=='__main__':
    data={'Navy':b64(OUT/'Navy.tgs')}
    data.update(wasm=b64(OUT/'Source/tlottie.nosimd.wasm'))
    template=(OUT/'Source/player.template.html').read_text()
    code=template.replace('/*LOCAL_FILES*/null',json.dumps(data,separators=(',',':')))
    license=(OUT/'Source/LICENSE-tlottie').read_text()
    (OUT/'index.html').write_text(code.replace('</html>','<!--\n'+license+'\n-->\n</html>'))

