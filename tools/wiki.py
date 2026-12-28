"""Render the project catalog from local exports. Never modify animation files."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

from check import COMPOSITIONS, MODELS, POSES_DIR, ROOT, character
import library

WIKI = ROOT / "wiki"
CATALOG = WIKI / "catalog.md"
LABELS = {"aep": "After Effects", "svg": "SVG", "json": "JSON", "png": "PNG",
          "webp": "WebP", "player": "Плеер"}


def describe(pose, name):
    folder = POSES_DIR / pose
    prefix = folder.relative_to(ROOT).as_posix()
    raw = (folder / f"{name}.tgs").read_bytes()
    movie = json.loads(gzip.decompress(raw))
    playback, = json.loads((folder / "Tests/playback.json").read_bytes())
    frames = json.loads((folder / "Tests/AfterEffects.json").read_bytes())[name]
    digest = sha256(raw).hexdigest()
    if movie["nm"] != COMPOSITIONS.get(name, name) or playback["sha256"] != digest:
        raise ValueError(f"{pose}: сверьте TGS и Tests/playback.json")
    if [f["frame"] for f in frames] != list(range(movie["ip"], movie["op"])):
        raise ValueError(f"{pose}: неполный отчёт Tests/AfterEffects.json")

    return {
        "name": name,
        "character": character(pose),
        "files": {
            "tgs": f"{prefix}/{name}.tgs",
            "aep": f"{prefix}/{pose}.aep",
            "svg": f"{prefix}/Design/{name}.svg",
            "json": f"{prefix}/Design/{name}.json",
            "png": f"{prefix}/Design/{name}.png",
            "webp": f"{prefix}/Preview/{name}.webp",
            "player": f"{prefix}/index.html",
        },
        "archives": [p.relative_to(ROOT).as_posix()
                     for p in sorted((ROOT / "releases").glob(f"{pose}-v[0-9]*.zip"))],
        "bytes": len(raw),
        "sha256": digest,
        "width": movie["w"],
        "height": movie["h"],
        "fps": movie["fr"],
        "frames": movie["op"] - movie["ip"],
        "layers": len(movie["layers"]),
        "paths": playback["paths"],
        "min_margin_px": playback["minimum_margin"],
        "min_alpha_iou": min(f["alpha_iou"] for f in frames),
        "max_rgb_mae": max(f["rgb_mae"] for f in frames),
    }


def markdown(models):
    lines = [
        "# Каталог файлов и проверок",
        "",
        "[Начало](README.md) · [Карта модели](animation.md) · [Сборка](build.md)",
        "",
        "Страницу обновляет `make wiki`. Для обработки скриптом используй "
        "`python3 -B tools/wiki.py --json`. Пути в JSON отсчитываются от корня проекта.",
        "",
        "Для пака используй TGS. В AEP редактируются слои и ключи, в SVG — первый кадр. "
        "Метрики относятся к текущим файлам и сохранённым локальным проверкам.",
    ]
    for pose, data in models.items():
        files = data["files"]
        links = [f"[{label}](../{files[key]})" for key, label in LABELS.items()]
        archives = [f"[{Path(path).name}](../{path})" for path in data["archives"]]
        tgs = files["tgs"]
        tests = (Path(tgs).parent / "Tests").as_posix()
        overlap = f"{data['min_alpha_iou']:.5%}".replace(".", ",")
        error = f"{data['max_rgb_mae']:.5f}".replace(".", ",")
        lines.extend([
            "",
            f"## {pose}" if pose == data["name"] else f"## {pose} · {data['name']}",
            "",
            f"{data['character']} · **[{tgs}](../{tgs})** · {data['bytes']} Б",
            "",
            " · ".join(links + archives),
            "",
            "| Параметр | Значение |",
            "| --- | --- |",
            f"| Холст | {data['width']} × {data['height']} |",
            f"| Цикл | {data['frames']} кадров · {data['fps']} кадров/с · "
            f"{data['frames'] / data['fps']:g} с |",
            f"| Слоёв | {data['layers']} |",
            f"| Контуров | {data['paths']} |",
            f"| Минимальное поле | {data['min_margin_px']} пикселей |",
            f"| Минимальный IoU силуэтов в AE и tlottie | {overlap} |",
            f"| Максимальная средняя ошибка RGB | {error} из 255 |",
            "",
            f"SHA-256 TGS `{data['sha256']}`",
            "",
            f"[Воспроизведение](../{tests}/playback.json) · "
            f"[After Effects](../{tests}/AfterEffects.json) · "
            f"[Bodymovin-TG](../{tests}/Bodymovin-TG.json) · "
            f"[Суммы файлов](../{tests}/SHA256SUMS)",
        ])
        if pose == "MacBook":
            lines[-1] += f" · [Крышка, мимика и наушники](../{tests}/MacBook.json)"
        if pose == "Shrug":
            lines[-1] += f" · [Плечи, кисти и манжеты](../{tests}/Shrug.json)"
        if pose == "Flex":
            lines[-1] += f" · [Кулак и бицепс](../{tests}/Flex.json)"
        if pose == "LaughPolo":
            lines[-1] += f" · [Воротник, пуговицы и руки](../{tests}/LaughPolo.json)"
        if pose == "Laugh":
            lines[-1] += f" · [Прищур, улыбка и руки](../{tests}/Laugh.json)"
        if pose == "Tree":
            lines[-1] += f" · [Звезда и гирлянда](../{tests}/Tree.json)"
        if pose == "Heart":
            lines[-1] += f" · [Жест и читаемость сердца](../{tests}/Heart.json)"
    return "\n".join(lines) + "\n"


def check_links():
    # Wiki pages use inline Markdown links. Resolve paths without any network access.
    pages = set(WIKI.rglob("*.md"))
    index = WIKI / "README.md"
    errors = []
    graph = {}
    for page in [ROOT / "AGENTS.md", ROOT / "README.md", *sorted(pages)]:
        links = set()
        for href in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
            url = urlsplit(href)
            if url.scheme or not url.path:
                continue
            path = (page.parent / unquote(url.path)).resolve()
            if not path.is_relative_to(ROOT) or not path.exists():
                errors.append(f"{page.relative_to(ROOT)} → {href}")
            links.add(path)
        graph[page] = links
        if page.parent == ROOT and index not in links:
            errors.append(f"{page.name} → wiki/README.md")
    reachable = set()
    pending = {index}
    while pending:
        page = pending.pop()
        reachable.add(page)
        pending.update((graph.get(page, set()) & pages) - reachable)
    for page in sorted(pages - reachable):
        errors.append(f"Нет пути от wiki/README.md к {page.relative_to(ROOT)}")
    if errors:
        raise ValueError("\n".join(errors))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="refresh the Markdown catalog and offline skin library")
    mode.add_argument("--json", action="store_true", help="emit current metadata as JSON")
    args = parser.parse_args()
    models = {pose: describe(pose, name) for pose, name in MODELS}
    if args.json:
        print(json.dumps(models, indent=2, ensure_ascii=False))
        return
    expected = markdown(models)
    if not CATALOG.exists() or CATALOG.read_text(encoding="utf-8") != expected:
        if not args.write:
            raise ValueError("Каталог устарел. Выполните make wiki и проверьте изменения.")
        CATALOG.write_text(expected, encoding="utf-8")
    library.sync(models, args.write)
    check_links()
    print(f"Вики проверена. Поз в каталоге — {len(models)}. Локальные ссылки доступны.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(str(error)) from error
