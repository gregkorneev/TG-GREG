"""Build the offline GREG library from the same verified exports as wiki/catalog.md."""
import base64
import gzip
import json
from html import unescape
from pathlib import Path
import re

from check import STILLS, VECTOR_ONLY, POSES_DIR, ROOT, SHARED, characters

SOURCE = ROOT / "library"
OUTPUT = ROOT / "index.html"

# Only shared poses need an entry. The first scene is the default outfit.
POSE_STACKS = {
    "Джой стоит": ("JoyKnit", "JoyStanding"),
    "Стоя": ("Standing", "Casual"),
    "Хохот": ("LaughPolo", "Laugh"),
}
VECTOR_TITLES = {
    "JoySnow": ("Снежинка на носу", "Джой в новогоднем свитере косится на снежинку, чихает и встряхивает ушами."),
    "JoyBall": ("Красный мячик", "Джой прижимает лапой красный мячик и следит за отскоками, виляя хвостом."),
    "JoyKnit": ("Новогодний свитер", "Джой в тёмно-зелёном свитере с высоким воротом и красно-белыми леденцами."),
    "JoyStanding": ("Без свитера", "Мальтийская болонка. Джой чуть наклонил голову и показал кончик языка."),
    "Ryzhaya": ("Звезда на носу", "Такса держит гирлянду, следит за взлетающей звездой и подмигивает."),
    "Hug": ("Объятия", "Ксения прижимает Таксу к щеке. Обе закрывают глаза, вокруг кружатся снежинки."),
}

# These original players use the action as their heading.
OUTFIT_TITLES = {"Laugh": "Бордовый джемпер"}


def group_poses(skins):
    """Keep each pose at its newest variant's position without renumbering exports."""
    available = {skin["id"]: skin["character"] for skin in skins}
    groups = {}
    for title, variants in POSE_STACKS.items():
        for scene in variants:
            if scene not in available or scene in groups:
                raise ValueError(f"Неизвестный или повторный скин в стопке «{title}» — {scene}")
            if available[scene] != available[variants[0]]:
                raise ValueError(f"Разные персонажи в стопке «{title}»")
            groups[scene] = (title, variants)

    poses = []
    seen = set()
    for skin in skins:
        scene = skin["id"]
        if scene in seen:
            continue
        title, variants = groups.get(scene, (skin["title"], (scene,)))
        poses.append({"title": title, "variants": variants})
        seen.update(variants)
    return poses


def encoded(raw):
    return base64.b64encode(raw).decode("ascii")


def player_text(page, pattern, fallback=""):
    match = re.search(pattern, page, re.S)
    if not match:
        return fallback
    text = unescape(re.sub(r"<[^>]+>", "", match[1]))
    return " ".join(text.split()) or fallback


def categories(layers):
    rules = {
        "В полный рост": bool({"Oxford L", "Sneaker L"} & layers) and "Knee in front" not in layers,
        "В костюме": {"Tie", "Jacket"} <= layers,
        "За работой": bool({"MacBook lid", "iPad Air"} & layers),
        "Жесты": bool({"Fist R", "Palm", "Wave"} & layers) or {"Palm L", "Palm R"} <= layers,
        "Крупный план": bool({"AirPods Pro L", "Scarlet dress"} & layers) or {"Shoulder L", "Shoulder R"} <= layers,
    }
    return [title for title, matches in rules.items() if matches]


def entry(number, pose, item):
    folder = POSES_DIR / pose
    files = item["files"]
    name = item["name"]
    archives = sorted(item["archives"], key=lambda path: int(Path(path).stem.rsplit("-v", 1)[1]),
                      reverse=True)
    for path in [*files.values(), *archives]:
        if not (ROOT / path).is_file():
            raise FileNotFoundError(path)
    raw = (ROOT / files["tgs"]).read_bytes()
    if pose in VECTOR_ONLY:
        title, description = VECTOR_TITLES[pose]
        action = "собака стоя мальтезе" if pose in STILLS else "собака Новый год"
        if pose == "JoyKnit":
            action += " Новый год вязка"
        elif pose == "JoySnow":
            action += " мальтезе болонка снег зима свитер"
        elif pose == "JoyBall":
            action = "собака мальтезе болонка игра мяч"
        tags = ["В полный рост"] if "Джой" in characters(pose) else []
        passed = item["min_margin_px"] > 0 and item["bytes"] == len(raw) <= 65536
    else:
        layers = json.loads(gzip.decompress(raw))["layers"]
        page = (ROOT / files["player"]).read_text(encoding="utf-8").split("<script>", 1)[0]
        bodymovin, = json.loads((folder / "Tests/Bodymovin-TG.json").read_bytes())
        playback, = json.loads((folder / "Tests/playback.json").read_bytes())
        passed = (bodymovin["passed_layer_checks"] and bodymovin["official_compressor_bytes"] == len(raw)
                  and not playback["blank"] and item["min_margin_px"] > 0
                  and item["min_alpha_iou"] >= .99 and item["max_rgb_mae"] < 1)
        title = OUTFIT_TITLES.get(pose) or player_text(page, r"<h1\b[^>]*>(.*?)</h1>", name)
        action = player_text(page, r"<h2\b[^>]*>(.*?)</h2>")
        description = player_text(page, r'<p class="sub">(.*?)</p>', name)
        tags = categories({layer["nm"] for layer in layers})
    if len(characters(pose)) > 1:
        tags.append("Вдвоём")
    poster = folder / "Tests" / f"TGS-{name}-000.png"
    return {
        "id": pose,
        "character": item["character"],
        "number": number,
        "name": name,
        "characters": characters(pose),
        "title": title,
        "action": action,
        "description": description,
        "categories": tags,
        "files": files,
        "archives": archives,
        "passed": passed,
        **{key: item[key] for key in ("width", "height", "frames", "fps", "layers", "paths", "gradients", "bytes")},
        "data": encoded(raw),
        "poster": encoded(poster.read_bytes()),
    }


def render(models):
    skins = [entry(i, pose, data) for i, (pose, data) in enumerate(models.items(), 1)]
    icons = SOURCE / "icons"
    if len({skin["name"] for skin in skins}) != len(skins):
        raise ValueError("У каждой анимации должно быть своё имя файла TGS.")
    skins.reverse()
    bundle = {
        "skins": skins,
        "poses": group_poses(skins),
        "wasm": encoded((SHARED / "tlottie.nosimd.wasm").read_bytes()),
    }
    # All preview assets are local even when Safari disallows fetch on file://.
    template = (SOURCE / "template.html").read_text(encoding="utf-8")
    values = {
        "tlottie_license": (SHARED / "LICENSE-tlottie").relative_to(ROOT).as_posix(),
        "base": (ROOT / "DurovLab/report/style.css").read_text(encoding="utf-8"),
        "css": (SOURCE / "style.css").read_text(encoding="utf-8"),
        "js": (SOURCE / "player.js").read_text(encoding="utf-8"),
        "catalog": json.dumps(bundle, ensure_ascii=False, indent=1).replace("<", "\\u003c"),
        "licenses": "\n".join(p.read_text(encoding="utf-8") for p in
                              (SHARED / "LICENSE-tlottie", icons / "LICENSE")),
    }
    for icon in sorted(icons.glob("*.svg")):
        values[icon.stem] = "data:image/svg+xml;base64," + encoded(icon.read_bytes())
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], template)


def sync(models, write):
    expected = render(models).encode("utf-8")
    if OUTPUT.is_file() and OUTPUT.read_bytes() == expected:
        return
    if not write:
        raise ValueError("Библиотека скинов устарела. Запустите make library.")
    OUTPUT.write_bytes(expected)
    print(f"Библиотека обновлена. Скинов — {len(models)}.")
