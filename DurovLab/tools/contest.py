"""Download a researchers' sample via public contest cards. Never execute or unpack submissions."""
from pathlib import Path
import html, csv, re, subprocess, sys, time, zipfile

root = Path(__file__).resolve().parents[1]
src = root/'sources'
folder = src/'contest'
folder.mkdir(exist_ok=True)


def cards(page):
    raw = (src/page).read_text()
    return dict(re.findall(r'href="/artists/entry(\d+)" class="cd-entry">.*?class="cd-author"><span [^>]*>([^<]+)', raw, re.S))


def fetch(url, path):
    if not path.exists():
        tmp = path.with_suffix('.partial')
        subprocess.run(['curl', '-fsSL', '--proto', '=https', '--max-time', '360',
                        '--max-filesize', '52428800', '--retry', '1', '-o', str(tmp), url], check=True)
        tmp.replace(path)


def download(n):
    out = folder/(n+'.zip')
    if out.exists():
        return
    page = folder/(n+'.html')
    url = 'https://contest.com/artists/entry'+n
    fetch(url, page)
    addr = re.search(r'href="(https://cdn\d+\.telesco\.pe/file/entry'+n+r'[A-Za-z0-9%_.-]*\.zip\?[^"]+)"', page.read_text())
    if addr:
        fetch(html.unescape(addr.group(1)), out)
        print(n, authors[n], out.stat().st_size, flush=True)
    else:
        print('No ZIP', n, flush=True)
    time.sleep(0.4)


authors, awards = cards('artists.html'), cards('results.html')
if __name__ == '__main__':
    for n in sys.argv[1:]:
        assert n in authors
        try:
            download(n)
        except subprocess.CalledProcessError:
            print('Download failed', n, flush=True)
    with (root/'analysis/contest.csv').open('w', encoding='utf-8-sig') as out:
        rows = csv.writer(out)
        rows.writerow(('ID', 'Автор', 'Карточка', 'В результатах', 'ZIP, байт', 'AEP', 'TGS', 'AI', 'PNG', 'Другое'))
        for n in sorted(authors):
            path = folder/(n+'.zip')
            counts = ['']*6
            if path.exists() and zipfile.is_zipfile(path):
                entries = [Path(e.filename).suffix.lower() for e in zipfile.ZipFile(path).infolist()
                           if not e.is_dir() and not e.filename.startswith('__MACOSX/') and not Path(e.filename).name.startswith('.')]
                main = [entries.count('.'+typ) for typ in ['aep', 'tgs', 'ai', 'png']]
                counts = [path.stat().st_size, *main, len(entries)-sum(main)]
            rows.writerow([n, authors[n], 'https://contest.com/artists/entry'+n, 'да' if n in awards else 'нет', *counts])
    print(len(authors),len(awards))
