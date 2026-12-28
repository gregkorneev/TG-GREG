"""Embed the TGS, the viewer and the WASM renderer."""
import base64
from pathlib import Path
import json
from rig import OUT

def b64(path):
    return base64.b64encode(path.read_bytes()).decode('ascii')

def save(name, source, template):
    data={name:b64(OUT/(name+'.tgs'))}
    data.update(wasm=b64(source/'tlottie.nosimd.wasm'))
    code=template.replace('/*LOCAL_FILES*/null',json.dumps(data,separators=(',',':')))
    license=(source/'LICENSE-tlottie').read_text()
    (OUT/'index.html').write_text(code.replace('</html>','<!--\n'+license+'\n-->\n</html>'))

if __name__=='__main__':
    save('Navy', OUT/'Source', (OUT/'Source/player.template.html').read_text())
