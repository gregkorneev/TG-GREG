"""Read the single small ReadMe in public contest entry 7333 using byte ranges."""
from io import BytesIO
import html
import re
import struct
import subprocess
import zipfile
import zlib
from list_archives import read_url,store


def main():
    page=read_url('https://contest.com/artists/entry7333').decode()
    address=html.unescape(re.search(r'href="(https://cdn\d+\.telesco\.pe/file/entry7333[A-Za-z0-9%_.-]*\.zip\?[^"]+)"',page).group(1))
    tail=read_url(address,65536,65536)
    with zipfile.ZipFile(BytesIO(tail)) as z:
        f=z.getinfo('ReadMe.txt')
        total_offset=struct.unpack_from('<I',tail,tail.rfind(b'PK\x05\x06')+16)[0]
        offset=f.header_offset + total_offset-z.start_dir
        assert f.file_size==1173 and f.CRC==0x8bea54a0 and offset>=0
        r=subprocess.run(['curl','--disable','-fsS','--proto','=https','--max-time','25','--max-filesize','8192',
                          '--range',f'{offset}-{offset+8191}',address],stdout=subprocess.PIPE)
        assert not r.returncode
        raw=r.stdout
        assert raw.startswith(b'PK\x03\x04')
        start=30+sum(struct.unpack_from('<HH',raw,26))
        payload=raw[start:start+f.compress_size]
        data=zlib.decompress(payload,-15) if f.compress_type==8 else payload
        assert len(data)==1173 and zlib.crc32(data)==f.CRC
        (store.parent/'7333-ReadMe.txt').write_bytes(data)
        print(len(data),'bytes verified')


if __name__=='__main__':
    main()
