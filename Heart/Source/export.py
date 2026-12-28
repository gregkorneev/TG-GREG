"""Build the GREG Heart package. Add --adobe, --render or --compare for native tests."""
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
        "Синий костюм · Анимация": "GREG Heart · Анимация",
        "Персонаж · Версия 01": "Персонаж · Поза 07",
        "Синий костюм": "GREG Heart",
        "Standing.aep": "Heart.aep",
        "Поворот, улыбка и подмигивание": "GREG достаёт красный платок, и над ладонью вырастает сердце",
        "Подмигивание": "Сердце",
        "Поворот к зрителю и улыбка": "Красный платок превращается в парящее сердце",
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
    parser.add_argument("--adobe", action="store_true", help="write Heart.aep with py-aep")
    parser.add_argument("--render", action="store_true", help="validate all frames and render PNG/WebP")
    parser.add_argument("--compare", action="store_true", help="compare every AE frame to tlottie")
    args = parser.parse_args()
    for folder in ("Design", "Preview", "Tests"):
        (ROOT / folder).mkdir(exist_ok=True)
    save_model()
    subprocess.run(["node", CORE / "pack.cjs", ROOT, NAME], check=True)
    save_svg(NAME, "Heart")
    viewer()
    if args.adobe:
        from adobe import build_ae
        build_ae(NAME, "Heart")
    if args.render:
        from preview import preview, validate
        from contact import inspect
        write_report("playback.json", [validate(NAME)])
        preview(ROOT / (NAME + ".tgs"), NAME, 420)
        write_report("Heart.json", inspect())
    if args.compare:
        from after_effects_check import compare
        rows = compare(NAME, "Heart.aep")
        if min(row["alpha_iou"] for row in rows) < .99 or max(row["rgb_mae"] for row in rows) >= 1:
            raise ValueError("Check the After Effects and tlottie renders")
        write_report("AfterEffects.json", {NAME: rows})


if __name__ == "__main__":
    main()
