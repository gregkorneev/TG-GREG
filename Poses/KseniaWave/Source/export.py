"""Build the KseniaWave package. Add --adobe, --render or --compare for native tests."""

import argparse
import json
import subprocess

from base import COMPOSITION, CORE, NAME, ROOT
from build import save_model
from illustrator import save as save_svg
from player import save as save_player


def viewer():
    template = (CORE / "player.template.html").read_text(encoding="utf-8")
    substitutions = {
        "Синий костюм · Анимация": "Приветствие · Анимация",
        "Персонаж · Версия 01": "Ксения · Алое платье",
        "Синий костюм": "Приветствие",
        "Standing.aep": "KseniaWave.aep",
        "Поворот, улыбка и подмигивание": "Ксения машет рукой и подмигивает",
        "Подмигивание": "Взмах руки и подмигивание",
        "Поворот к зрителю и улыбка": "Ксения в алом платье машет рукой и подмигивает. У глаза вспыхивает золотая искра.",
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
    parser.add_argument("--adobe", action="store_true", help="write KseniaWave.aep with py-aep")
    parser.add_argument("--render", action="store_true", help="validate all frames and render PNG/WebP")
    parser.add_argument("--compare", action="store_true", help="compare every AE frame to tlottie")
    args = parser.parse_args()
    for folder in ("Design", "Preview", "Tests"):
        (ROOT / folder).mkdir(exist_ok=True)
    save_model()
    subprocess.run(["node", CORE / "pack.cjs", ROOT, NAME], check=True)
    save_svg(NAME, "KseniaWave")
    viewer()
    if args.adobe:
        from adobe import build_ae

        build_ae(NAME, "KseniaWave", composition=COMPOSITION)
    if args.render:
        from preview import preview, validate

        write_report("playback.json", [validate(NAME, expected_distinct=143, hidden_turns=("Glint",))])
        preview(ROOT / (NAME + ".tgs"), NAME, 320)
    if args.compare:
        from after_effects_check import compare

        rows = compare(NAME, "KseniaWave.aep", composition=COMPOSITION)
        if min(row["alpha_iou"] for row in rows) < 0.99 or max(row["rgb_mae"] for row in rows) >= 1:
            raise ValueError("Check the After Effects and tlottie renders")
        write_report("AfterEffects.json", {NAME: rows})


if __name__ == "__main__":
    main()
