"""Standing winter portrait with ribbing and striped candy canes."""
import gzip
import json
from math import cos, radians, sin
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "JoyStanding/Source"))
from draw import scene, shape, coat, point, WHITE, SHADE
from rig import UNIT, line, mapped

GREEN = "174933"
RIB = "103B2B"
LIGHT = "39765A"


def cane(x, y, angle, size=1):
    c, s = cos(radians(angle))*size, sin(radians(angle))*size

    def yarn(color, path):
        shape("Candy cane", color, mapped(path, lambda u, v: (x+c*u-s*v, y+s*u+c*v)))

    yarn("FFFAE9", "-5 22 -5 -10 C-5 -29 23 -29 23 -10 C23 -3 14 -3 14 -10 "
         "C14 -17 5 -17 5 -10 5 22 C5 29 -5 29 -5 22")
    for v in (-7, 7, 21):
        yarn("CA1E34", [(-5, v-4), (5, v-9), (5, v-2), (-5, v+3)])
    yarn("CA1E34", "2 -22 C5 -24 9 -24 12 -23 9 -14 5 -12")
    yarn("CA1E34", "14 -10 22 -15 C27 -5 15 -1 14 -10")


def paw(x, y, tilt, far=False):
    scene.layer(f"Paw {x}", pivot=point(x, y), turn=tilt)

    def fur(name, ink, path, width=0):
        shape(name, ink, mapped(path, lambda a, b: (x+a, y+b)), width)

    fur("Stocking", "D6D3D6" if far else coat(y-118, y),
        "-35 -151 C-39 -98 -20 -78 -24 -44 -28 -49 -24 -27 "
        "C-30 -1 -20 2 -5 2 C9 5 38 6 35 -9 C34 -21 22 -26 21 -34 "
        "24 -58 28 -54 C21 -94 47 -129 30 -153", 3.5)
    for offset in (0, 14):
        fur("Toes", "ABA8B5" if far else "BEBCC6",
            [(offset, 1), (offset-1, -10, offset+6, -15, offset+10, -14),
             (offset+5, -11, offset+4, -5, offset+5, 2)])


def plume():
    scene.layer("Plume")
    shape("Feathers", coat(57, 178),
          "77 183 C46 138 69 89 123 85 107 76 133 78 123 64 "
          "C145 67 161 81 169 93 C189 99 215 91 223 85 218 99 "
          "C247 98 236 115 252 108 C238 130 226 134 209 132 220 140 "
          "C183 163 157 109 124 144 C112 157 119 176 123 183", 3.5)
    shape("Silk", SHADE, "85 156 C94 91 159 105 181 119 C139 106 111 125 85 156")
    shape("Silk", "EAE7E5", "135 91 C176 85 185 134 220 120 C184 146 170 96 135 91")


def sweater():
    scene.layer("Pine wool")
    shape("Pullover", line(point(200, 158), point(183, 356), "418362", "246042", "103727"),
          "106 163 C165 138 222 180 293 163 388 219 C429 301 410 359 366 368 "
          "C333 385 278 365 238 339 C201 314 180 303 146 310 "
          "C162 246 148 197 106 163", 3.5)
    shape("Hem", RIB, "100 166 C110 157 120 155 132 155 C179 197 181 258 157 313 "
          "141 311 C158 246 145 202 100 166")
    for i in range(15):
        t = i/14
        x, y = 112+107*t-71*t*t, 166+137*t
        shape("Rib", LIGHT, [(x, y), (x+12, y-6+10*t), (x+12, y-3+10*t), (x, y+3)])
    for motif in [(193, 198, -32), (230, 222, 25), (198, 270, 16), (235, 294, -25),
                  (349, 320, 25), (381, 303, -22)]:
        cane(*motif)
    shape("Sleeve", line(point(259, 287), point(337, 318), "347853", GREEN),
          "278 257 C242 278 243 338 248 375 C268 386 301 386 321 374 "
          "C325 338 342 315 323 286")
    cane(282, 321, -16)
    shape("Cuff", RIB, "246 356 C268 364 301 364 324 355 322 380 "
          "C305 391 263 390 245 380", 2)
    for x in range(250, 323, 6):
        y = 364 - .004*(x-285)**2
        shape("Rib", LIGHT, [(x, y), (x+2, y), (x+1, y+19), (x-1, y+19)])
    scene.layer("Folded collar")
    shape("Roll neck", RIB, "236 175 C251 152 278 153 306 164 404 216 "
          "C421 237 410 266 398 277 C335 297 254 257 236 175", 3)
    shape("Fold", GREEN, "239 164 C252 147 278 141 305 146 412 213 "
          "C422 225 416 252 403 262 C325 276 260 226 239 164", 3)
    for i in range(19):
        t = i/18
        x, y = 246+155*t, 172+173*t-87*t*t
        shape("Rib", LIGHT, [(x, y), (x+23-23*t, y-20-12*t),
                              (x+27-23*t, y-19-12*t), (x+3, y+2-2*t)])


def portrait():
    head = scene.parts[-1]
    scene.parts.clear()
    scene.ids.clear()
    plume()
    paw(157, 388, 6, True)
    paw(400, 438, -8, True)
    scene.layer("Hindquarters")
    shape("Haunch", coat(206, 425),
          "58 295 C37 216 64 158 116 155 C170 158 184 257 151 301 "
          "C132 323 116 335 115 369 111 365 104 399 "
          "C123 415 114 432 86 425 C34 424 64 394 60 365 64 368 C64 343 62 316 58 295", 3.5)
    shape("Knee", SHADE, "140 261 C147 302 95 318 107 357 C84 314 138 299 140 261")
    for x in (78, 94):
        shape("Toes", "BBBAC7", [(x, 422), (x-3, 413, x+4, 407, x+9, 407),
                                 (x+5, 410, x+3, 418, x+5, 424)])
    shape("Far cuff", RIB, "354 326 417 314 418 350 C405 361 378 365 354 359", 3)
    for x in range(361, 416, 6):
        y = 356 - (x-385)*.15
        shape("Rib", LIGHT, [(x, y), (x-2, y-24), (x, y-24), (x+2, y)])
    paw(283, 466, 1)
    sweater()
    scene.layer("Ears", pivot=point(174, 186), at=((357-174)/UNIT, (163-186)/UNIT),
                scale=(69, 70), turn=-6)
    shape("Folded ear", coat(84, 180), "121 92 C59 64 54 128 8 149 C1 176 73 163 92 146", 5)
    shape("Raised ear", coat(66, 176), "211 95 C235 55 289 73 342 80 "
          "C327 117 304 156 270 174", 5)
    shape("Rose", "D89B89", "249 89 C279 79 307 90 323 90 C311 122 288 147 265 151")
    shape("Tip", WHITE, "268 79 C289 79 316 78 340 82 320 111 C302 100 288 85 268 79")
    head["ks"] = scene.current["ks"]
    head["shapes"] = [g for g in head["shapes"] if g["nm"] not in
                      {"Left ear", "Right ear", "Ear fold", "Ear fringe"}]
    scene.parts.append(head)
    for index, layer in enumerate(scene.parts, 1):
        layer.update(ind=index, op=1)
    movie = scene.movie()
    movie.update(nm=ROOT.name, op=1)
    return json.dumps(movie, separators=(",", ":")).encode()


if __name__ == "__main__":
    raw = portrait()
    design = ROOT / "Design/JoyKnit.json"
    if "--check" in sys.argv:
        if design.read_bytes() != raw:
            raise SystemExit("Rebuild JoyKnit")
    else:
        design.write_bytes(raw)
        (ROOT / "JoyKnit.tgs").write_bytes(gzip.compress(raw, mtime=0))
