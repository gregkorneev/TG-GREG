"""Verify all poses, their archived releases and reproducible vector outputs."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
POSES_DIR = ROOT / "Poses"
SHARED = POSES_DIR / "Standing/Source"
MANIFEST = "Tests/SHA256SUMS"
MODELS = (("Standing", "Navy"), ("Seated", "Laptop"), ("Holiday", "Santa"), ("Like", "ThumbsUp"),
          ("Tablet", "iPadAir"), ("Casual", "Burgundy"), ("Heart", "Heart"),
          ("MacBook", "MacBookProSilver"), ("Tree", "Tree"), ("Laugh", "Laugh"),
          ("LaughPolo", "LaughPolo"), ("Flex", "Flex"), ("KseniaWave", "Ksenia-wave"),
          ("Ryzhaya", "Ryzhaya"), ("Hug", "Hug"), ("Together", "Together"),
          ("ShrugPolo", "ShrugPolo"), ("HeartHands", "HeartHands"), ("JoyStanding", "JoyStanding"),
          ("JoyBall", "JoyBall"), ("JoyKnit", "JoyKnit"), ("JoySnow", "JoySnow"))

# These scenes were supplied as finished exports without an After Effects project.
IMPORTS = {"Ryzhaya", "Hug"}
STILLS = {"JoyStanding", "JoyKnit"}
VECTOR_ONLY = IMPORTS | STILLS | {"JoyBall", "JoySnow"}

# The approved Telegram file keeps its original internal composition name.
COMPOSITIONS = {"Ksenia-wave": "Ksenia wave"}
CHARACTERS = {
    "JoySnow": ("Джой",),
    "JoyKnit": ("Джой",),
    "JoyBall": ("Джой",),
    "JoyStanding": ("Джой",),
    "KseniaWave": ("Ксения",),
    "Ryzhaya": ("Такса",),
    "Hug": ("Ксения", "Такса"),
    "Together": ("GREG", "Ксения"),
}


def characters(pose):
    return CHARACTERS.get(pose, ("GREG",))


def character(pose):
    return " и ".join(characters(pose))


# These pose-specific helpers are included alongside Standing in standalone builds.
LAUGH_SOURCES = (POSES_DIR / "Casual/Source/knit.py", POSES_DIR / "Tablet/Source/reader.py")
EXTRA_SOURCES = {
    "HeartHands": (POSES_DIR / "Tablet/Source/reader.py", POSES_DIR / "Heart/Source/motion.py"),
    "Together": (POSES_DIR / "Heart/Source/motion.py", POSES_DIR / "Tree/Design/Tree.json",
                 POSES_DIR / "KseniaWave/Design/Ksenia-wave.json"),
    "MacBook": (POSES_DIR / "Tablet/Source/reader.py",),
    "Laugh": LAUGH_SOURCES,
    "LaughPolo": (*LAUGH_SOURCES, *(POSES_DIR / "Laugh/Source" / name
                                    for name in ("sweater.py", "joy.py", "check_laugh.py"))),
    "Flex": (*LAUGH_SOURCES, POSES_DIR / "Laugh/Source/sweater.py",
             POSES_DIR / "Laugh/Source/check_laugh.py", POSES_DIR / "LaughPolo/Source/polo.py",
             POSES_DIR / "Heart/Source/motion.py"),
    "ShrugPolo": (POSES_DIR / "Casual/Source/knit.py", POSES_DIR / "Laugh/Source/sweater.py",
                  POSES_DIR / "LaughPolo/Source/polo.py"),
    "Tree": (POSES_DIR / "Heart/Source/motion.py",
             *(POSES_DIR / "Holiday/Source" / name
               for name in ("winter.py", "cap.py", "popper.py", "confetti.py"))),
}


def verify_manifest(manifest, read_bytes):
    rows = manifest.decode("utf-8").splitlines()
    for row in rows:
        expected, name = row.split("  ", 1)
        if sha256(read_bytes(name)).hexdigest() != expected:
            raise ValueError(f"Checksum mismatch: {name}")
    return len(rows)


def verify_archive(path):
    label = path.stem
    with ZipFile(path) as archive:
        def read(path):
            return archive.read(label + "/" + path)

        count = verify_manifest(read(MANIFEST), read)
        if len(archive.namelist()) != count + 1:
            raise ValueError(f"Unexpected file in {label}")


def verify_releases(pose, name):
    releases = ROOT / "releases"
    archives = sorted(releases.glob(f"{pose}-v[0-9]*.zip"))
    if pose == "ShrugPolo":
        if len(archives) != 1:
            raise ValueError("Keep only the current ShrugPolo release")
        current, = archives
        with ZipFile(current) as archive:
            packed = archive.read(f"{current.stem}/{name}.tgs")
            if packed != (POSES_DIR / pose / f"{name}.tgs").read_bytes():
                raise ValueError("ShrugPolo archive differs from the current animation")
    else:
        first = 2 if pose == "HeartHands" else 1
        if (releases / f"{pose}-v{first}.zip") not in archives:
            raise ValueError(f"Missing required release for {pose} v{first}")
    for path in archives:
        verify_archive(path)


def verify_seated_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    for name in ("Chair base", "Oxford planted", "MacBook base", "MacBook lid"):
        layer = layers[name]
        if "parent" in layer or any(prop["a"] for prop in layer["ks"].values()):
            raise ValueError(f"{name} should stay fixed")
    wrist = layers["Typing wrist"]
    if wrist["parent"] != layers["Forearm"]["ind"]:
        raise ValueError("Detached wrist")
    strikes = []
    for digit in ("index", "middle", "ring"):
        finger = layers["Key " + digit]
        if finger["parent"] != wrist["ind"]:
            raise ValueError(f"Detached {digit} finger")
        taps = [k["t"] for k in finger["ks"]["r"]["k"] if k["s"][0] < -5]
        if not taps or any(50 <= t <= 118 for t in taps):
            raise ValueError(f"Unexpected {digit} keystrokes")
        strikes.extend(taps)
    if len(set(strikes)) != len(strikes):
        raise ValueError("Simultaneous keystrokes")


def verify_parents(layers, parents):
    for child, parent in parents.items():
        if layers[child].get("parent") != layers[parent]["ind"]:
            raise ValueError(f"Detached {child}")


def verify_holiday_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    parents = {"Velvet cap": "Head", "Pom": "Velvet cap", "Chestnut quiff": "Head",
               "Frost beard": "Smile", "Left forearm": "Jacket",
               "Party popper": "Right mitten", "Grasp": "Right mitten"}
    if any("moustache" in name.lower() or "mustache" in name.lower() for name in layers):
        raise ValueError("Keep the smile visible above the short beard")
    verify_parents(layers, parents)
    cap = layers["Velvet cap"]["ks"]
    if cap["p"]["k"][1] - cap["a"]["k"][1] < 33:
        raise ValueError("Check the low fit of the cap on the forehead")
    for shoe in ("Oxford L", "Oxford R"):
        if "parent" in layers[shoe] or any(p["a"] for p in layers[shoe]["ks"].values()):
            raise ValueError(f"{shoe} should stay fixed")
    chips = [layer for layer in movie["layers"] if layer["nm"].startswith("Confetti ")]
    if not chips:
        raise ValueError("Missing confetti")
    first = min(k["t"] for layer in chips for k in layer["ks"]["o"]["k"] if k["s"][0] > 0)
    grip = layers["Left forearm"]["ks"]["r"]["k"]
    if not any(k["t"] < first and abs(k["s"][0]) < 6 for k in grip):
        raise ValueError("The second mitten must grip the tube before the burst")
    for layer in chips:
        visibility = layer["ks"]["o"]["k"]
        if visibility[0]["s"] != [0] or visibility[-1]["s"] != [0] or visibility[-1]["t"] >= movie["op"]:
            raise ValueError("Confetti must disappear before the loop repeats")


def verify_laugh_rig(movie, report, digest):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    parents = {"Orbit joy": "Head", "Smile": "Orbit joy", "Cheeks": "Orbit joy",
               "Polo collar": "Pullover", "White crew neck": "Pullover", "Zipper pull": "Pullover"}
    for side in ("L", "R"):
        parents.update({"Shoulder " + side: "Pullover", "Orbit elbow " + side: "Shoulder " + side,
                        "Hand " + side: "Orbit elbow " + side, "Forearm " + side: "Orbit elbow " + side,
                        "Laugh lid " + side: "Orbit joy"})
    if any(name.startswith(("Tear ", "Spray ")) for name in layers):
        raise ValueError("Keep the Laugh expression free of tears and spray")
    verify_parents(layers, parents)
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the Laugh report with --render")
    if (report["neck_min_px"] < 1 or report["mouth_outside_max_px"]
            or report["seam_head_step"] > 1 or report["max_head_step"] > 5
            or report["mouth_open_px"] < 3 * report["mouth_rest_px"]
            or report["poster_smile_px"]["32"] < 10):
        raise ValueError("Check the laugh, breathing pose and loop")
    for side in ("L", "R"):
        row = report["sides"][side]
        if (min(row["wrist_min_px"], row["eye_min_px"]) < 1
                or row["breath_eye_px"] < 1000 or row["poster_lid_32px"] < 2):
            raise ValueError(f"Check the Laugh cuff and eyelid on side {side}")


def verify_polo(layers):
    verify_parents(layers, {"Polo collar": "Polo", "Polo buttons": "Polo"})
    if sum(g["nm"] == "rim" for g in layers["Polo buttons"]["shapes"]) != 2:
        raise ValueError("Keep only the two lower placket buttons")


def verify_flex_rig(movie, report, digest):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_polo(layers)
    for side in ("L", "R"):
        shoulder, lower = "Shoulder " + side, "Forearm " + side
        orbit = "Orbit " + side
        verify_parents(layers, {
            orbit: "Head", "Eye " + side: orbit, "Lid " + side: orbit,
            shoulder: "Polo", "Biceps " + side: shoulder, "Sleeve band " + side: shoulder,
            lower: shoulder, "Fist " + side: lower,
        })
        # Lottie paints the back of the hand over the tucked thumb.
        hand = layers["Fist " + side]
        groups = [group["nm"] for group in hand["shapes"]]
        if groups.index("back") >= groups.index("thumb") or "palm" in groups:
            raise ValueError(f"Check the tucked thumb in Flex ({side})")
        if any(abs(key["s"][0]) > 5 for key in hand["ks"]["r"]["k"]):
            raise ValueError(f"Keep the wrist aligned with the forearm in Flex ({side})")
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the Flex report with --render")
    for side in ("L", "R"):
        gaze = report["steady_gaze"][side]
        if gaze["open_frames"] < 140 or gaze["max_changed_pixels"]:
            raise ValueError(f"Check eye movement relative to the head in Flex ({side})")
    overlaps = report["min_overlap_px"]
    joints = [joint + "_" + side for side in ("L", "R")
              for joint in ("shoulder", "sleeve", "elbow", "wrist")]
    if any(overlaps[j] < 1 for j in [*joints, "neck", "hip"]):
        raise ValueError("Disconnected joint in Flex")
    # A bent arm projects differently, but both hands should remain the same size.
    for part, tolerance in (("fist", .05), ("forearm", .05), ("arm", .15)):
        low, high = report["area_ratio_right_to_left"][part]
        if not 1 - tolerance <= low <= high <= 1 + tolerance:
            raise ValueError(f"Check {part} proportions in Flex")
    if report["fist_gap_min_px"] < 8 or not 7 <= report["poster_fist_px_at_32"] <= 12:
        raise ValueError("Check the fist silhouette and clearance in Flex")
    if report["fist_travel_y_px"] < 90 or report["max_step_px"] > 16 or report["seam_step_px"] > 1:
        raise ValueError("Check the motion and loop seam in Flex")


def verify_laugh_polo(movie, report, digest):
    # The polo has fewer layers. Compare by name and parent, not numeric IDs.
    original = json.loads((POSES_DIR / "Laugh/Design/Laugh.json").read_bytes())
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the LaughPolo coverage report with --render")
    if (report["neck_min_px"] < 1 or report["hand_face_max_px"] or
            report["collar_min_px"] < 500 or report["visible_buttons_min_px"] < 40):
        raise ValueError("Check the collar, buttons and arms in LaughPolo")
    if {"White crew neck", "Pullover", "Zipper pull"} & layers.keys():
        raise ValueError("Unexpected sweater layer in the polo outfit")
    verify_polo(layers)
    for side in ("L", "R"):
        arm = report["arms"][side]
        if min(arm["elbow_min_px"], arm["wrist_min_px"]) < 1:
            raise ValueError(f"Check the exposed arm on side {side}")

    names = {layer["ind"]: layer["nm"] for layer in original["layers"]}
    for layer in original["layers"]:
        name = layer["nm"]
        if name in ("Zipper pull", "White crew neck", "Polo collar"):
            continue
        other = layers["Polo" if name == "Pullover" else name]
        parent = names.get(layer.get("parent"))
        if parent == "Pullover":
            parent = "Polo"
        expected = layers[parent]["ind"] if parent else None
        if other.get("parent") != expected or other["ks"] != layer["ks"]:
            raise ValueError(f"LaughPolo motion differs from Laugh in {name}")
        if name != "Pullover" and not name.startswith(("Shoulder ", "Forearm ", "Hand ")):
            if other.get("shapes") != layer.get("shapes"):
                raise ValueError(f"LaughPolo portrait differs from Laugh in {name}")


def verify_together(movie, report, digest):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_parents(layers, {"Velvet cap": "Head", "Pom": "Velvet cap", "Holly": "Ksenia Head",
                            "Star socket": "Gold star", "Starshine": "Gold star", "Crown": "Fir",
                            "Back boot": "Orbit heel", "Front boot": "Orbit legs",
                            "GREG upper sleeve": "Jacket", "Orbit elbow": "GREG upper sleeve",
                            "GREG forearm": "Orbit elbow", "Mitten": "Orbit elbow",
                            "Sleeves": "Jacket", "Right mitten": "Sleeves", "Grasp": "Right mitten"})
    if "Frost beard" in layers or not {"Oxford L", "Oxford R", "Scarlet skirt"} <= layers.keys():
        raise ValueError("Keep both full figures and the clean-shaven portrait in Together")
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the Together contact report with --render")
    if (len(report["grip_min_px"]) != 2 or min(report["grip_min_px"]) < 20
            or report["seated_min_px"] < 10 or report["wrist_elbow_min_px"] < 40
            or report["released_max_px"] or report["eye_overlap_max_px"]
            or report["poster_star_32px"] < 5):
        raise ValueError("Check hand contact, star placement and eye visibility in Together")
    reach, rest = report["reaching_step"], report["resting_step"]
    if (report["greg_joint_min_px"] < 40 or reach["peak_px"] > 4.5 or rest["peak_px"] > 1
            or reach["loop_px"] > 1.5 or rest["loop_px"] > .5):
        raise ValueError("Check GREG's shoulders, free elbow and mitten motion in Together")
    crown, middle, lower = report["light_on"]
    if not 54 < crown < middle < lower < 102:
        raise ValueError("Check the three rows of lights in Together")


def verify_tree_rig(movie, report, digest):
    verify_holiday_rig(movie)
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_parents(layers, {"Reaching sleeve": "Jacket", "Turning cuff": "Jacket",
                            "Fir": "Orbit spruce", "Crown": "Fir", "Starshine": "Gold star",
                            "Lights crown": "Fir", "Lights middle": "Fir", "Lights lower": "Fir"})
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the Tree contact report with --render")
    if (min(report[key] for key in ("star_grip_min_px", "star_seated_min_px",
                                    "popper_grip_min_px", "wrist_min_px")) < 1
            or report["star_released_max_px"] or report["eye_overlap_max_px"]
            or report["seam_mitten_step"] > 2 or report["max_mitten_step"] > 10):
        raise ValueError("Check the star, popper, confetti and wrist trajectory")
    crown, middle, lower = report["light_on"]
    if not 86 < crown < middle < lower < min(report["light_off"]) <= max(report["light_off"]) < 163:
        raise ValueError("Check the order of the three lights after the pop")
    if report["poster_32px"]["star"] < 4 or report["poster_32px"]["fir"] < 65:
        raise ValueError("Check the silhouette of the star and spruce at emoji size")


def verify_like_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    parents = {"Raised sleeve": "Jacket", "Forearm": "Raised sleeve", "Palm": "Forearm",
               "Cuff": "Forearm", "Thumb pad": "Palm", "Gesture accent": "Palm"}
    for name in ("Index", "Middle", "Ring", "Little"):
        parents[name + " finger"] = "Palm"
    verify_parents(layers, parents)
    order = list(layers)
    if not order.index("Trousers") < order.index("Cuff") < order.index("Palm"):
        raise ValueError("Check the pocket and wrist overlap")
    if "Sleeve far" in layers:
        raise ValueError("The new arm replaces the far sleeve")
    # In hand space the tip moves well above the knuckles for the poster frame.
    outline = next(group for group in layers["Palm"]["shapes"] if group["nm"] == "outline")
    curve = outline["it"][0]["ks"]["k"]
    heights = [min(y for x, y in key["s"][0]["v"]) for key in curve]
    if heights[0] != heights[-1] or max(heights) - heights[0] < 30:
        raise ValueError("Check the extension and return of the thumb")
    angles = [key["s"][0] for key in layers["Forearm"]["ks"]["r"]["k"]]
    if angles[0] != angles[-1] or angles[0] - min(angles) < 90:
        raise ValueError("Check the reach from pocket to thumbs up")


def verify_tablet_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_parents(layers, {
        "AirPods Pro L": "Head", "AirPods Pro R": "Head", "Rear camera": "iPad Air",
        "Apple inlay": "iPad Air", "Pencil grip": "Writing hand", "Writing hand": "Orbit Grip",
        "Apple Pencil": "Orbit Pencil", "Orbit Pencil": "Orbit Grip",
    })

    def path(layer, name):
        group = next(g for g in layers[layer]["shapes"] if g["nm"] == name)
        return group["it"][0]["ks"]["k"]["v"]

    for name in ("iPad Air", "Magic Keyboard", "AirPods Pro L", "AirPods Pro R"):
        tr = layers[name]["ks"]
        if (any(p["a"] for p in tr.values()) or tr["a"]["k"] != tr["p"]["k"]
                or tr["s"]["k"] != [100, 100, 100] or tr["r"]["k"] != 0):
            raise ValueError(f"Unexpected offset or animation of {name}")
    case = path("iPad Air", "case silhouette")
    bottom = max(y for x, y in case)
    seam = sorted(x for x, y in case if y == bottom)
    deck = [x for x, y in path("Magic Keyboard", "deck silhouette")]
    if [min(deck), max(deck)] != seam:
        raise ValueError("The keyboard must align with the bottom of the iPad")
    for side in ("L", "R"):
        ys = [y for x, y in path("AirPods Pro " + side, "shell edge")]
        if max(ys) - min(ys) > 35:
            raise ValueError(f"Check the fit and stem length of the {side} earbud")
    order = list(layers)
    stack = [order.index(layer) for layer in ("iPad Air", "Pencil grip", "Apple Pencil", "Writing hand")]
    if stack != sorted(stack):
        raise ValueError("The stylus should pass between the fingers and the palm behind the tablet")
    pitch = layers["Orbit Pencil"]["ks"]["r"]["k"]
    if pitch[0]["s"] != [0] or pitch[-1]["s"] != [0] or min(k["s"][0] for k in pitch) > -40:
        raise ValueError("Check the tilt and return of the Pencil")
    for name in ("Orbit Grip", "Writing hand", "Apple Pencil"):
        track = layers[name]["ks"]["p"]["k"]
        if track[0]["s"] != track[-1]["s"]:
            raise ValueError(f"Broken loop on {name}")


def verify_casual_rig(movie):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_parents(layers, {
        "Head": "Pullover", "White crew neck": "Pullover", "Polo collar": "Pullover",
        "Zipper pull": "Pullover", "Pocket arm": "Pullover", "Relaxed sleeve": "Pullover",
        "Loose hand": "Relaxed sleeve", "Ribbed cuff": "Relaxed sleeve",
    })
    if {"Jacket", "Tie", "Lapels", "Pocket square"} & layers.keys():
        raise ValueError("Check for suit layers in the burgundy outfit")
    order = list(layers)
    if not order.index("Ribbed cuff") < order.index("Loose hand") < order.index("Jeans"):
        raise ValueError("Check that the cuff covers the wrist and the hand is in front of the jeans")
    for name in ("Jeans", "Oxford L", "Oxford R"):
        layer = layers[name]
        if "parent" in layer or any(prop["a"] for prop in layer["ks"].values()):
            raise ValueError(f"Check the standing position of {name}")
    for name in ("Relaxed sleeve", "Loose hand", "Zipper pull"):
        rotation = layers[name]["ks"]["r"]
        if not rotation["a"]:
            raise ValueError(f"Missing movement on {name}")
        angles = [key["s"][0] for key in rotation["k"]]
        if angles[0] != angles[-1] or min(angles) == max(angles):
            raise ValueError(f"Check the rotation loop of {name}")


def verify_heart_hands(movie, report, digest):
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the HeartHands report with --render")
    layers = {row["nm"]: row for row in movie["layers"]}
    verify_parents(layers, {"Head": "Orbit breath", "Ruby heart": "Orbit breath", "Smile": "Head"})
    for side in ("L", "R"):
        verify_parents(layers, {part + side: "Orbit arm " + side for part in ("Sleeve ", "Forearm ", "Palm ")})
    for part, channel in (("Eye ", "s"), ("Lid ", "o")):
        if layers[part + "L"]["ks"][channel] != layers[part + "R"]["ks"][channel]:
            raise ValueError("Both eyes must blink together in HeartHands")
    verify_parents(layers, {name: "Orbit framing" for name in ("Orbit breath", "Black jeans", "Sneaker L", "Sneaker R")})
    views = report["framing"]
    if views["0"] != views["179"] or not views["0"]["lower_body_px"]:
        raise ValueError("Restore the full figure at the HeartHands seam")
    for frame in ("74", "107"):
        view = views[frame]
        if view["hair_width_px"] < 1.5 * views["0"]["hair_width_px"] or view["hair_top_px"] < 5:
            raise ValueError("Check head size and clearance at the heart beats")
        if view["lower_body_px"] or not 490 <= view["shirt_bottom_px"] < 511:
            raise ValueError("Check the waist-up crop on both beats")
    if report["min_shoulder_overlap_px"] < 500 or report["min_sleeve_overlap_px"] < 25:
        raise ValueError("Check the shoulder and sleeve joins throughout HeartHands")
    if report["min_face_gap_px"] < 4 or report["lift_px"] < 85 or report["seam_px"] > 1:
        raise ValueError("Check clearance, lift and loop in HeartHands")
    if report["min_wrist_overlap_px"] < 1:
        raise ValueError("Disconnected wrist in HeartHands")
    if min(report["min_index_contact_px"], report["min_thumb_contact_px"]) < 2:
        raise ValueError("Fingertips must meet above and below the heart")
    start, first, trough, second, end = report["heart_areas_px"]
    if start or end or not first > trough > 0 or second <= trough:
        raise ValueError("Check the two heart beats")
    narrow, wide = report["joined_span_px"]
    if wide > 125 or wide - narrow > 4:
        raise ValueError("Keep joined hands compact and stable during the camera push-in")
    if report["max_heart_overlap_px"] or report["red_pixels"]["32"] < 16:
        raise ValueError("Check the heart silhouette in HeartHands")
    minimum = report["min_red_between_beats"]
    if minimum["20"] < 4 or minimum["32"] < 12:
        raise ValueError("Keep the heart readable between beats at emoji size")


def verify_heart_rig(movie, report, digest):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    parents = {"Breast pocket": "Jacket", "Shoulder": "Jacket", "Orbit elbow": "Jacket",
               "Forearm": "Orbit elbow", "Shirt cuff": "Orbit elbow", "Palm": "Orbit elbow",
               "Thumb": "Palm", "Silk heart": "Jacket", "Heart reflections": "Silk heart"}
    for finger in ("Index", "Middle", "Ring", "Little"):
        parents[finger + " finger"] = "Palm"
    verify_parents(layers, parents)
    order = list(layers)
    if "Pocket square" in layers or not order.index("Thumb") < order.index("Silk heart") < order.index("Index finger"):
        raise ValueError("Use one pocket square, held between the thumb and index finger")
    if layers["Shirt cuff"]["ks"]["p"] != layers["Palm"]["ks"]["p"]:
        raise ValueError("Shirt cuff and wrist must move together")

    silk = layers["Silk heart"]
    edge = next(shape for shape in silk["shapes"] if shape["nm"] == "silhouette")
    curve = edge["it"][0]["ks"]["k"]
    if (curve[0]["s"] != curve[-1]["s"] or len({json.dumps(k["s"]) for k in curve}) < 3
            or len({len(k["s"][0]["v"]) for k in curve}) != 1):
        raise ValueError("Preserve the closed loop through heart, cloth and pocket shapes")
    widths = [key["s"][0] for key in silk["ks"]["s"]["k"]]
    if widths[0] < 90 or widths[0] != widths[-1] or min(widths) > 20 or max(widths) <= widths[0]:
        raise ValueError("Check the poster, pulse and pocket scale")
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the Heart contact report with --render")
    if (report["min_hover_gap_px"] < 3 or report["min_grip_overlap_px"] < 25
            or report["min_visible_pocket_px"] < 60 or report["max_face_overlap_px"]
            or report["max_alpha_outside_silk"] > 8 or report["poster"]["32"]["red_pixels"] < 30):
        raise ValueError("Check the hand, silk, face clearance and small Heart preview")


def verify_shrug_polo(movie, report, digest):
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the ShrugPolo coverage report with --render")
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_polo(layers)
    polo = report["polo"]
    if (polo["min_buttons_px"] < 40 or not 0 < polo["max_waist_px"] < polo["min_chest_px"]
            or {"Jacket", "Tie", "Cuff L", "Cuff R", "Lapels"} & layers.keys()):
        raise ValueError("Check the tapered polo and bare wrists")

    if {"Trousers", "Oxford L", "Oxford R"} & layers.keys():
        raise ValueError("ShrugPolo is framed at the torso")
    if report["arms"]["L"]["highest_frame"] >= report["arms"]["R"]["highest_frame"]:
        raise ValueError("Keep the slight delay between the two hands")
    for side in ("L", "R"):
        root, elbow, axis = ("Orbit " + part + " " + side for part in ("arm", "elbow", "forearm"))
        verify_parents(layers, {root: "Polo", elbow: root, axis: elbow, "Shoulder " + side: root,
                                "Forearm " + side: axis, "Palm " + side: axis,
                                "Thumb " + side: "Palm " + side})
        arm = report["arms"][side]
        if (arm["shoulder_rise_px"] < 12 or arm["hand_rise_px"] < 90
                or arm["inward_travel_px"] < 40 or arm["release_lead_frames"] < 3
                or arm["lift_lead_frames"] < 3):
            raise ValueError(f"Check shoulder lead and palm trajectory on side {side}")
        if (min(arm["min_shoulder_px"], arm["min_sleeve_px"], arm["min_wrist_px"]) < 100
                or arm["max_buffer_overlap_px"] or arm["max_hand_step_px"] > 9
                or arm["loop_step_px"] > 1 or arm["poster_pixels"]["32"] < 10):
            raise ValueError(f"Check the sleeve, wrist and hand motion in ShrugPolo on side {side}")


def verify_macbook_rig(movie, report, digest):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_parents(layers, {"Apple inlay": "MacBook lid"})
    if report["sha256"] != digest or report["frames"] != movie["op"]:
        raise ValueError("Refresh the MacBook framing report with --render")
    for name in ("MacBook lid", "MacBook base", "Apple inlay"):
        if any(track["a"] for track in layers[name]["ks"].values()):
            raise ValueError(f"Keep {name} fixed during typing")
    if list(layers)[:3] != ["Apple inlay", "MacBook lid", "MacBook base"]:
        raise ValueError("Keep the silver enclosure in front of the portrait")
    for side in (" L", " R"):
        verify_parents(layers, {
            "AirPods Pro" + side: "Head", "Display reflection" + side: "Eye" + side,
            "Typing sleeve" + side: "Orbit sleeve" + side,
        })
    strokes = [layers["Typing sleeve " + side]["ks"]["r"] for side in ("L", "R")]
    if strokes[0] == strokes[1] or not all(track["a"] for track in strokes):
        raise ValueError("Keep both hands on independent typing rhythms")
    small = report["poster"]["32"]
    smile = report["smile_pixels"]
    if (not report["rigid_shell"] or report["min_eye_or_pod_gap_px"] < 4
            or report["min_chin_overlap_px"] < 5 or report["min_pod_in_ear"] < .95
            or min(small["eye_pixels"]) < 5 or small["inlay_pixels"] < 6
            or any(smile[str(t)] for t in (0, 66, 145, 179))
            or min(smile[str(t)] for t in (99, 114)) < 130):
        raise ValueError("Check the screen height, smile, earphones and small poster")


def verify_wave(movie, playback):
    layers = {layer["nm"]: layer for layer in movie["layers"]}
    verify_parents(layers, {"Wave": "Forearm", "Iris L": "Head", "Iris R": "Head",
                            "Lashes": "Head", "Glint": "Head", "Chestnut hair": "Head"})
    for name in ("Wave", "Forearm", "Head"):
        angles = [key["s"][0] for key in layers[name]["ks"]["r"]["k"]]
        if angles[0] != angles[-1] or max(angles) == min(angles):
            raise ValueError(f"Check the {name} rotation loop")
    wink = layers["Iris L"]["ks"]["o"]["k"]
    if not any(key["s"] == [0] for key in wink) or layers["Iris R"]["ks"]["o"]["a"]:
        raise ValueError("Check Ksenia’s wink")
    if playback["seam"] != 0 or playback["distinct_frames"] != 143:
        raise ValueError("Check the wave and the resting pose at the seam")


def imported_playback(folder, name, movie, raw):
    report = json.loads((folder / "Tests/playback.json").read_bytes())
    timing = movie["w"], movie["h"], movie["fr"], movie["ip"]
    frames = movie["op"]
    if timing != (512, 512, 60, 0) or not 0 < frames <= 180 or movie["tgs"] != 1:
        raise ValueError(f"{name}: invalid imported composition")
    if (len(raw) > 65536 or sha256(raw).hexdigest() != report["sha256"]
            or gzip.decompress(raw) != (folder / f"Design/{name}.json").read_bytes()):
        raise ValueError(f"{name}: check TGS, JSON and playback digest")
    if folder.name in STILLS and frames != 1:
        raise ValueError(f"{name}: expected a still")
    minimum = 1 if folder.name in STILLS else 2
    engines = ("tlottie", "rlottie")
    for engine in engines:
        data = report[engine]
        if (data["frames"] != frames or data["fps"] != movie["fr"]
                or not minimum <= data["distinct"] <= frames or data["minimum_margin"] < 1):
            raise ValueError(f"{name}: check {engine} playback")
    return min(report[engine]["minimum_margin"] for engine in engines)


def verify_import(folder, name):
    manifest = (folder / MANIFEST).read_bytes()
    count = verify_manifest(manifest, lambda path: (folder / path).read_bytes())
    tracked = {row.split("  ", 1)[1] for row in manifest.decode().splitlines()}
    files = {p.relative_to(folder).as_posix() for p in folder.rglob("*")
             if p.is_file() and not p.name.startswith(".")}
    if tracked != files - {MANIFEST} or count != len(tracked):
        raise ValueError(f"{name}: incomplete manifest")
    raw = (folder / f"{name}.tgs").read_bytes()
    movie = json.loads(gzip.decompress(raw))
    imported_playback(folder, name, movie, raw)
    # Bodymovin reserializes JSON. Check equivalence without replacing the delivered gzip.
    with TemporaryDirectory(prefix=".check-", dir=ROOT) as directory:
        dest = Path(directory)
        (dest / "Design").mkdir()
        (dest / "Tests").mkdir()
        source = folder / f"Design/{name}.json"
        shutil.copyfile(source, dest / "Design" / source.name)
        subprocess.run(["node", SHARED / "pack.cjs", dest, name], check=True)
        packed = (dest / f"{name}.tgs").read_bytes()
        if len(packed) > 65536 or json.loads(gzip.decompress(packed)) != movie:
            raise ValueError(f"{name}: Bodymovin-TG round trip failed")
    print(f"{folder.name}: {count} checksums, {movie['op']} frames, {len(raw)} bytes.", flush=True)


def verify_model(folder, name):
    def read(path):
        return (folder / path).read_bytes()

    count = verify_manifest(read(MANIFEST), read)
    movie = json.loads(read(f"Design/{name}.json"))
    raw = read(name + ".tgs")
    playback, = json.loads(read("Tests/playback.json"))
    frames = json.loads(read("Tests/AfterEffects.json"))[name]
    bodymovin, = json.loads(read("Tests/Bodymovin-TG.json"))
    timing = (movie["w"], movie["h"], movie["fr"], movie["ip"], movie["op"])
    if movie["nm"] != COMPOSITIONS.get(name, name) or timing != (512, 512, 60, 0, 180):
        raise ValueError(f"Check the {name} composition")
    if len(raw) > 65536 or json.loads(gzip.decompress(raw)) != movie:
        raise ValueError("Check TGS payload and file size")
    if not bodymovin["passed_layer_checks"] or bodymovin["official_compressor_bytes"] != len(raw):
        raise ValueError("Check Bodymovin-TG report")
    if playback["sha256"] != sha256(raw).hexdigest() or playback["blank"] or playback["minimum_margin"] < 1:
        raise ValueError("Recheck animation playback")
    if [row["frame"] for row in frames] != list(range(movie["op"])):
        raise ValueError("Missing frame in the After Effects comparison")
    if any(row["alpha_iou"] < .99 or row["rgb_mae"] >= 1 for row in frames):
        raise ValueError("Check After Effects rendering")
    if folder.name == "KseniaWave":
        verify_wave(movie, playback)
    elif folder.name == "Seated":
        verify_seated_rig(movie)
    elif folder.name == "Holiday":
        verify_holiday_rig(movie)
    elif folder.name == "Flex":
        verify_flex_rig(movie, json.loads(read("Tests/Flex.json")), playback["sha256"])
    elif folder.name == "LaughPolo":
        verify_laugh_polo(movie, json.loads(read("Tests/LaughPolo.json")), playback["sha256"])
    elif folder.name == "Laugh":
        verify_laugh_rig(movie, json.loads(read("Tests/Laugh.json")), playback["sha256"])
    elif folder.name == "Together":
        verify_together(movie, json.loads(read("Tests/Together.json")), playback["sha256"])
    elif folder.name == "Tree":
        verify_tree_rig(movie, json.loads(read("Tests/Tree.json")), playback["sha256"])
    elif folder.name == "Like":
        verify_like_rig(movie)
    elif folder.name == "Tablet":
        verify_tablet_rig(movie)
    elif folder.name == "Casual":
        verify_casual_rig(movie)
    elif folder.name == "HeartHands":
        verify_heart_hands(movie, json.loads(read("Tests/HeartHands.json")), playback["sha256"])
    elif folder.name == "Heart":
        verify_heart_rig(movie, json.loads(read("Tests/Heart.json")), playback["sha256"])
    elif folder.name == "ShrugPolo":
        verify_shrug_polo(movie, json.loads(read("Tests/ShrugPolo.json")), playback["sha256"])
    elif folder.name == "MacBook":
        verify_macbook_rig(movie, json.loads(read("Tests/MacBook.json")), playback["sha256"])
    print(f"{folder.name}: {count} checksums, {len(frames)} frames, {len(raw)} bytes.", flush=True)


def rebuild(folder, name):
    with TemporaryDirectory(prefix=".check-", dir=ROOT) as directory:
        dest = Path(directory)
        shutil.copytree(folder / "Source", dest / "Source")
        for subdir in ("Design", "Tests"):
            (dest / subdir).mkdir()
        if (folder / "Source/export.py").is_file():
            shutil.copytree(SHARED, dest / "Source/Base")
            for source in EXTRA_SOURCES.get(folder.name, ()):
                shutil.copyfile(source, dest / "Source/Base" / source.name)
            scripts = ("export.py",)
        else:
            scripts = ("build.py", "pack.cjs", "illustrator.py", "player.py")
        for script in scripts:
            cmd = ["node"] if script.endswith(".cjs") else [sys.executable, "-B"]
            subprocess.run([*cmd, "Source/" + script], cwd=dest, check=True)
        for path in (f"Design/{name}.json", name + ".tgs", f"Design/{name}.svg", "index.html",
                     "Tests/Bodymovin-TG.json"):
            if (dest / path).read_bytes() != (folder / path).read_bytes():
                raise ValueError(f"Output differs from the working model: {folder.name}/{path}")
    print("Reproduced JSON, TGS, SVG, offline player and Bodymovin-TG report.")


if __name__ == "__main__":
    wardrobe = json.loads((SHARED / "wardrobe.json").read_bytes())
    if set(wardrobe) != {"Navy"}:
        raise ValueError("Keep the Navy wardrobe")
    for pose, movie in MODELS:
        folder = POSES_DIR / pose
        if pose in VECTOR_ONLY:
            if pose not in IMPORTS:
                subprocess.run([sys.executable, "-B", folder / "Source/draw.py", "--check"], check=True)
            verify_import(folder, movie)
            continue
        verify_model(folder, movie)
        verify_releases(pose, movie)
        rebuild(folder, movie)
