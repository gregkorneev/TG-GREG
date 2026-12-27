"""Index two public contest downloads that only offer a full archive via their form.
Keep no large ZIPs. Use readme_member.py for the separate small text file.
"""
import html
import json
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path
from list_archives import read_url, store


def inspect(n, size):
    url = 'https://contest.com/artists/entry'+n
    page = read_url(url).decode()
    action = re.search(r'action="(https://cdn\d+\.telesco\.pe/file/entry'+n+r'[A-Za-z0-9%_.-]*\.zip)" method="POST"><input type="hidden" name="token" value="([^"]+)"',page)
    args = ['curl','--disable','-fsS','--proto','=https','--max-time','165','--max-filesize',str(size*1024*1024)]
    if action:
        addr = html.unescape(action.group(1))
        args += ['--data-urlencode','token='+html.unescape(action.group(2))]
    else:
        ref = re.search(r'href="(https://cdn\d+\.telesco\.pe/file/entry'+n+r'[A-Za-z0-9%_.-]*\.zip\?[^"]+)"',page)
        if not ref:
            raise ValueError('No public download on card')
        addr = html.unescape(ref.group(1))
    with tempfile.TemporaryFile() as data:
        code = subprocess.run([*args,addr],stdout=data).returncode
        if code:
            raise ValueError(f'curl {code}')
        total=data.tell()
        with zipfile.ZipFile(data) as z:
            entries=[dict(name=e.filename,size=e.file_size,crc=f'{e.CRC:08x}') for e in z.infolist()
                     if not e.is_dir() and not e.filename.startswith('__MACOSX/') and not Path(e.filename).name.startswith('.')]
            print(n,total,len(entries), flush=True)
            (store/(n+'.json')).write_text(json.dumps(dict(source=url,archive_size=total,entries=entries),ensure_ascii=False,indent=1))


if __name__=='__main__':
    for n,limit in [('7270',250),('7278',470)]:
        if (store/(n+'.json')).exists():
            continue
        try:
            inspect(n,limit)
        except (OSError,ValueError,zipfile.BadZipFile,KeyError) as exc:
            print(n,type(exc).__name__,str(exc)[:100],flush=True)
