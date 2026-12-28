"""Build the GREG Shrug package. Add --adobe, --render or --compare for native tests."""
import argparse
import json
import subprocess

from base import CORE, NAME, ROOT
from build import save_model
from illustrator import save as save_svg
from player import save as save_player


def viewer():
    template = (CORE / "player.template.html").read_text(encoding="utf-8")
    substitutions = {
        "Синий костюм · Анимация": "Пожимание плечами · GREG",
        "Персонаж · Версия 01": "Персонаж · Поза 08",
        "Синий костюм": "Пожимание плечами",
        "Standing.aep": "Shrug.aep",
        "Поворот, улыбка и подмигивание": "GREG приподнимает плечи и разводит руки ладонями вверх",
        "Подмигивание": "Синий костюм",
        "Поворот к зрителю и улыбка": "GREG разводит руками и вопросительно поднимает брови",
        "Navy": NAME,
    }
    for key, value in substitutions.items():
        if key not in template:
            raise ValueError(f"Update the viewer template for {key}")
        template = template.replace(key, value)
    save_player(NAME, CORE, template)


def write_report(file, data):
    (ROOT / "Tests" / file).write_text(json.dumps(data, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--adobe", action="store_true", help="write Shrug.aep with py-aep")
    parser.add_argument("--render", action="store_true", help="validate all frames and render PNG/WebP")
    parser.add_argument("--compare", action="store_true", help="compare every AE frame to tlottie")
    args = parser.parse_args()
    for folder in ("Design", "Preview", "Tests"):
        (ROOT / folder).mkdir(exist_ok=True)
    save_model()
    subprocess.run(["node", CORE / "pack.cjs", ROOT, NAME], check=True)
    save_svg(NAME, "Shrug")
    viewer()
    if args.adobe:
        from adobe import build_ae
        build_ae(NAME, "Shrug")
    if args.render:
        from clearance import inspect
        from preview import preview, validate
        write_report("playback.json", [validate(NAME)])
        write_report("Shrug.json", inspect())
        preview(ROOT / (NAME + ".tgs"), NAME, 420)
    if args.compare:
        from after_effects_check import compare
        rows = compare(NAME, "Shrug.aep")
        if min(row["alpha_iou"] for row in rows) < .99 or max(row["rgb_mae"] for row in rows) >= 1:
            raise ValueError("Check the After Effects and tlottie renders")
        write_report("AfterEffects.json", {NAME: rows})


if __name__ == "__main__":
    main()
