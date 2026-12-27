"""Map original contest ZIP members to released Telegram files. No media, links or scripts are executed."""
from io import BytesIO
from pathlib import Path
import json, zipfile, tempfile, collections, contextlib, warnings, gc
import py_aep
import pypdf
from pypdf.generic import ContentStream
from contest import authors,folder
from inspect_pack import S,A,csvout,sha,load
from aep import composition


def illustrator(b):
    result=dict(signature=b[:8].decode('ascii','replace'),pages='',curves='',images='',shadings='',creator='')
    if not b.startswith(b'%PDF'):
        return result
    reader=pypdf.PdfReader(BytesIO(b), strict=False)
    result.update(pages=len(reader.pages),creator=str((reader.metadata or {}).get('/Creator','')))
    page=reader.pages[0]
    counts=collections.Counter()
    seen=set()
    def collect(stream,resources):
        if stream is None:
            return
        for operands,op in ContentStream(stream,reader).operations:
            counts[op]+=1
            if op==b'Do':
                obj=resources['/XObject'][operands[0]]
                if obj.get('/Subtype')=='/Image':
                    counts[b'images']+=1
                elif obj.get('/Subtype')=='/Form' and id(obj) not in seen:
                    seen.add(id(obj))
                    collect(obj,obj.get('/Resources',resources))
    collect(page.get_contents(),page['/Resources'])
    result.update(curves=counts[b'c']+counts[b'y']+counts[b'v'],images=counts[b'images'],shadings=counts[b'sh'])
    return result


def scan():
    signatures={p.read_bytes():p.stem for p in (S/'tgs').glob('*.tgs')}
    unpacked={load(k):v for k,v in signatures.items()}
    hashes={sha(k):v for k,v in signatures.items()}
    print('Reference TGS:',len(signatures),flush=True)
    inventory,comps,ai,match,fail=[],[],[],[],[]
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'project.aep'
        for archive in sorted(folder.glob('*.zip')):
            pk=archive.stem
            with zipfile.ZipFile(archive) as z:
                entries=[x for x in z.infolist() if not x.is_dir() and not x.filename.startswith('__MACOSX/') and not Path(x.filename).name.startswith('.')]
                names={Path(e.filename).stem.casefold():e.filename for e in entries if e.filename.lower().endswith('.aep')}
                for e in entries:
                    name=Path(e.filename)
                    ext=name.suffix.lower()
                    line=dict(entry=pk,author=authors[pk],member=e.filename)
                    record=dict(**line,ext=ext,size=e.file_size,sha256='',pack='',status='ok')
                    try:
                        if e.file_size>48*1024*1024:
                            raise ValueError('large member skipped')
                        b=z.read(e)
                        record['sha256']=sha(b)
                        if ext=='.tgs' or b in signatures:
                            record['ext'] = '.tgs'
                            doc=load(b)
                            label=signatures.get(b,unpacked.get(doc,''))
                            record['pack']=label
                            if label:
                                match.append(dict(label=label,**line,identical_tgs=b in signatures,identical_json=doc in unpacked,
                                    aep_same_stem=names.get(name.stem.casefold(),''),sha256=sha(b),
                                    link='https://contest.com/artists/entry'+pk))
                        elif ext=='.aep':
                            path.write_bytes(b)
                            app=py_aep.parse(path)
                            info=[dict(**line,**composition(c)) for c in app.project.compositions]
                            comps.extend(info)
                            del app
                            gc.collect()
                        elif ext=='.ai':
                            ai.append(dict(**line,**illustrator(b)))
                    except Exception as exc:
                        record['status']=type(exc).__name__
                        fail.append(dict(**line,error=type(exc).__name__,reason=str(exc)[:180]))
                    inventory.append(record)
            print(pk,len(inventory),len(comps),len(match),flush=True)
    csvout('members.csv',inventory)
    csvout('compositions.csv',comps)
    csvout('illustrator.csv',ai)
    csvout('matches.csv',sorted(match,key=lambda r:r['label']))
    (A/'read_errors.json').write_text(json.dumps(fail,ensure_ascii=False,indent=2))
    (A/'matches.json').write_text(json.dumps(match,ensure_ascii=False,indent=1))
    print(collections.Counter(r['ext'] for r in inventory))
    print('Matches, files, entries, parsed compos, failures',len(match),len(set(m['label'] for m in match)),
          len(set(r['entry'] for r in match)),len(comps),len(fail))


if __name__=='__main__':
    scan()
