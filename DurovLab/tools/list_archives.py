"""Read public competition ZIP directories using bounded HTTP Range requests. Do not run submissions."""
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json, time, subprocess, zipfile, re, html, csv
from pathlib import Path
from collections import Counter
from contest import authors,awards,folder,root

store = folder/'directories'
store.mkdir(exist_ok=True)


def read_url(url, limit=200000, tail=None, form=None):
    cmd=['curl','--disable','-fsS','--proto','=https','--max-time','30','--max-filesize',str(limit)]
    if tail:
        cmd.extend(['-r','-'+str(tail)])
    if form:
        cmd.extend(['--data-urlencode','token='+form])
    r=subprocess.run(cmd+[url],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if r.returncode not in (0,):
        raise ValueError('curl '+str(r.returncode))
    return r.stdout


def directory(n):
    dst=store/(n+'.json')
    full=folder/(n+'.zip')
    url='https://contest.com/artists/entry'+n
    try:
        if (folder/(n+'.rar')).exists():
            import zlib
            archive=folder/(n+'.rar')
            names=subprocess.check_output(['tar','-tf',str(archive)]).decode().splitlines()
            items=[]
            for name in names:
                if name.endswith('/') or '.' not in name or name.startswith('-'):
                    continue
                b=subprocess.check_output(['tar','-xOf',str(archive),'--',name])
                items.append(dict(name=name,size=len(b),crc=f'{zlib.crc32(b):08x}'))
            result=dict(source=url,archive_size=archive.stat().st_size,entries=items)
            dst.write_text(json.dumps(result,ensure_ascii=False,indent=1))
            return result
        if full.is_file():
            payload=full
            size=full.stat().st_size
        elif dst.exists():
            return json.loads(dst.read_text())
        else:
            card=read_url(url).decode()
            ref=re.search(r'href="(https://cdn\d+\.telesco\.pe/file/entry'+n+r'[A-Za-z0-9%_.-]*\.zip\?[^"]+)"',card)
            form=None
            if not ref:
                ref=re.search(r'action="(https://cdn\d+\.telesco\.pe/file/entry'+n+r'[A-Za-z0-9%_.-]*\.zip)" method="POST"><input type="hidden" name="token" value="([^"]+)"',card)
                if not ref:
                    return dict(error='no zip link')
                form=html.unescape(ref.group(2))
            size=re.search(r'Download ZIP \(([^)]+)\)',card)
            size=size.group(1) if size else ''
            for tail in [8192,65536,262144]:
                try:
                    data=read_url(html.unescape(ref.group(1)),tail,tail,form)
                except ValueError:
                    if tail<262144:
                        continue
                    raise
                payload=BytesIO(data)
                try:
                    zipfile.ZipFile(payload).close()
                    break
                except (zipfile.BadZipFile, ValueError):
                    continue
        with zipfile.ZipFile(payload) as z:
            items=[dict(name=e.filename,size=e.file_size,crc=f'{e.CRC:08x}') for e in z.infolist()
                   if not e.is_dir() and not e.filename.startswith('__MACOSX/') and not Path(e.filename).name.startswith('.')]
        result=dict(source=url, archive_size=size, entries=items)
        dst.write_text(json.dumps(result,ensure_ascii=False,indent=1))
        return result
    except (ValueError,OSError,zipfile.BadZipFile,subprocess.CalledProcessError) as e:
        return dict(error=type(e).__name__+': '+str(e)[:32] if type(e)==ValueError else type(e).__name__)
    finally:
        if not dst.exists() or not full.exists():
            time.sleep(0.35)


def write(result):
    with (root/'analysis/contest.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        dst=csv.writer(fp)
        dst.writerow(['ID','Автор','Страница','В результатах','Локально','Размер архива','AEP','TGS','AI','PNG','Прочее','Проверить условия'])
        for n in sorted(authors):
            obj=result.get(n,{})
            entries=obj.get('entries',[])
            main=Counter('.tgs' if v['name'].lower().endswith('tgs') else Path(v['name']).suffix.lower() for v in entries)
            cnt=[main[k] for k in ('.aep','.tgs','.ai','.png')]
            labels=[e['name'] for e in entries if re.search(r'license|copyright|terms|условия|лиценз|readme',e['name'],re.I)]
            state='ZIP' if (folder/(n+'.zip')).exists() else ('оглавление' if 'entries' in obj else obj.get('error',''))
            if (folder/(n+'.rar')).exists():
                state='RAR'
            if n in ('7270','7278','7369') and not entries:
                size, state={'7270':('244.2 MB','полный ответ вместо диапазона, тайм-аут'),'7278':('463.7 MB','полный ответ вместо диапазона'),'7369':('2.7 KB','HTTP 500')}[n]
                obj['archive_size']=size
            dst.writerow([n,authors[n],'https://contest.com/artists/entry'+n,'да' if n in awards else 'нет',state,
                          obj.get('archive_size',''),*(cnt+[len(entries)-sum(cnt)] if 'entries' in obj else ['']*5),' | '.join(labels)])


if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        result={}
        ids=list(awards)+[n for n in sorted(authors) if n not in awards]
        for n,obj in zip(ids,pool.map(directory,ids)):
            result[n]=obj
            if 'error' in obj:
                print(n,obj['error'],flush=True)
            if len(result)%20==0:
                print('Checked',len(result),flush=True)
                write(result)
        write(result)
        print('Read',sum('entries' in s for s in result.values()),'of',len(result))
