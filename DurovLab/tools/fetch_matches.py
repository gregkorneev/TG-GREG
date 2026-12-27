"""Select by size and CRC. Only a full byte comparison in submissions.py confirms a match."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, zlib, subprocess
from contest import folder,src,download

def candidates():
    docs={(p.stat().st_size,f'{zlib.crc32(p.read_bytes()):08x}'):p.stem for p in (src/'tgs').glob('*.tgs')}
    for file in sorted((folder/'directories').glob('*.json')):
        data=json.loads(file.read_bytes())
        names=[docs[(e['size'],e['crc'])] for e in data['entries'] if (e['size'],e['crc']) in docs]
        if names:
            yield file.stem,names

def run(n):
    try:
        download(n)
    except subprocess.CalledProcessError as e:
        print('failed',n,e.returncode,flush=True)

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(run,[n for n,names in candidates() if not (folder/(n+'.zip')).exists()]))
