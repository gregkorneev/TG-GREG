"""Joy in a single held pose. Artwork coordinates are in output pixels."""
import gzip
import json
from pathlib import Path
import sys

FOLDER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FOLDER.parent / "Standing/Source"))
from rig import Scene, CX, CY, UNIT, fixed, hexrgb, line, mapped, oval

WHITE = "FFFFFF"
EDGE = "514C59"
SHADE = "D3D5E1"


def point(x, y):
    return CX + (x - 256) / UNIT, CY + (y - 256) / UNIT


def coat(top, bottom, last=SHADE):
    return line(point(0, top), point(0, bottom), WHITE, "FFFCF6", last)


def shape(name, color, path, width=0):
    scene.paint(name, color, mapped(path, point))
    if width:
        stroke = dict(ty="st", c=fixed(hexrgb(EDGE) + [1]), w=fixed(width),
                      o=fixed(100), lc=2, lj=2)
        scene.current["shapes"][0]["it"].insert(1, stroke)


def leg(x, y, far=False):
    scene.layer("Paw " + str(x))
    def local(name, color, path, width=0):
        shape(name, color, mapped(path, lambda a, b: (x+a, y+b)), width)

    local("Leg", "C4C5D2" if far else coat(y-99, y),
          "-36 -131 C-42 -97 -24 -68 -26 -42 -32 -45 -29 -32 "
          "C-52 -14 -39 2 -22 0 C-6 4 28 2 28 -13 "
          "C31 -36 21 -61 35 -79 30 -79 C52 -115 45 -146 28 -156", 4)
    local("Toes", "9999AD" if far else "BEBFCE",
          "-23 0 C-29 -7 -24 -17 -17 -17 C-23 -12 -21 -4 -18 0")
    local("Toes", "9999AD" if far else "BEBFCE",
          "-6 1 C-10 -8 -6 -13 0 -15 C-4 -11 -4 -5 0 1")


def eye(x, y, r):
    shape("Warm fur", "EFE2D8", oval(x, y+3, r+6, r+7))
    shape("Lid", "302833", oval(x, y, r+2, r))
    shape("Iris", line(point(x, y), point(x, y+r), "211C24", "895741"),
          oval(x, y+1, r-1, r-2))
    shape("Pupil", "12111A", oval(x-1, y-2, r-4, r-4))
    shape("Window", WHITE, oval(x-6, y-8, 5, 5))
    shape("Glint", WHITE, oval(x+6, y-2, 2, 2))


scene = Scene({"name": "JoyStanding"})
scene.layer("Plume")
shape("Curl", coat(119, 238),
      "381 243 C429 209 465 141 394 148 C372 149 357 165 348 187 "
      "C338 167 345 149 358 138 343 144 C366 89 462 91 471 169 "
      "477 158 C492 213 453 251 418 269", 4)
shape("Silk", SHADE, "413 231 C453 199 459 145 407 134 C467 136 471 201 413 231")
leg(331, 405, True)
leg(150, 444, True)
scene.layer("Body")
shape("Back", coat(195, 371),
      "123 233 C192 159 316 218 381 207 C443 199 463 265 439 313 "
      "C415 361 351 332 293 356 302 359 C252 381 228 368 202 380 "
      "C121 393 83 305 123 233", 4)
leg(397, 429)
scene.layer("Haunch")
shape("Rump", coat(330, 429), "346 252 C367 200 436 203 444 258 C451 290 429 336 418 359 371 357 C365 320 329 320 346 252")
shape("Knee", SHADE, "349 261 C320 320 380 316 371 373 C395 324 342 319 349 261")
shape("Waves", "EBE9ED", "282 294 C315 307 332 275 333 262 C337 290 323 302 309 306 321 306 C304 324 282 310 270 301 296 306")
leg(241, 460)
scene.layer("Bib")
shape("Chest", coat(330, 460), "112 246 C99 280 99 319 124 346 121 333 C146 382 182 374 201 389 199 378 C238 391 283 340 294 281 289 249")
shape("Ruff", SHADE, "123 286 C164 312 245 302 290 248 C280 306 209 345 171 335 184 331 C150 328 132 310 123 286")
scene.layer("Head", pivot=point(174, 186), turn=6)
shape("Left ear", coat(118, 245, "C2BFCB"), "110 104 C62 96 38 135 36 177 31 169 C21 213 59 244 93 226", 4)
shape("Face", coat(85, 309),
      "62 187 C53 130 91 85 143 76 130 68 158 69 150 54 C166 55 176 62 181 71 "
      "C187 58 196 54 205 53 198 69 224 63 215 75 C286 82 318 150 299 211 "
      "307 203 C305 258 251 293 216 295 224 300 C198 312 174 308 154 305 "
      "C115 307 70 285 62 252 54 258 C44 240 46 214 62 187", 4)
shape("Right ear", coat(99, 239, "C6C2CD"),
      "253 113 C293 76 337 128 336 180 342 170 C349 216 313 246 277 239 "
      "286 233 C257 236 245 201 250 181 C256 156 236 135 253 113", 4)
shape("Ear fold", "E9D7CE", "262 122 C298 106 326 161 315 191 C310 158 295 149 286 145 291 157 C277 137 270 128 262 122")
shape("Ear fringe", WHITE, "263 128 C284 149 250 208 301 223 C234 216 268 160 263 128")
shape("Part", "EFEDEE", "165 163 C163 111 218 90 245 107 C206 104 184 125 177 139 202 125 C186 136 175 146 165 163")
shape("Brow", "F0EEF0", "77 152 C90 112 135 105 150 151 C127 123 97 129 77 152")
eye(105, 181, 20)
eye(212, 183, 23)
shape("Chin", coat(249, 301), "94 251 C98 304 197 333 224 248")
shape("Smile", "372733", "108 241 C114 285 180 288 193 241")
shape("Tongue", line(point(145, 251), point(145, 278), "CB5268", "FF94A1"),
      "132 250 C126 290 166 287 161 250", 3)
shape("Crease", "BF4F66", "144 252 149 252 146 268")
shape("Muzzle", coat(204, 275, "E6DFDC"),
      "145 203 C123 185 76 202 68 241 77 235 C73 265 107 278 127 263 123 272 "
      "C136 268 143 261 147 251 C154 265 180 276 195 271 188 265 "
      "C211 276 236 251 230 228 237 233 C224 202 181 186 145 203")
shape("Nose", line(point(144, 207), point(144, 246), "49434A", "100F18"),
      "115 221 C115 197 173 195 173 220 C173 233 155 248 145 248 C132 248 115 233 115 221")
for x in (127, 161):
    shape("Nostril", "0D0C11", oval(x, 227, 6, 4))
shape("Shine", "A8A6AF", oval(138, 211, 9, 3))

if __name__ == "__main__":
    movie = scene.movie()
    movie["op"] = 1
    for layer in movie["layers"]:
        layer["op"] = 1
    raw = json.dumps(movie, separators=(",", ":")).encode()
    design = FOLDER / "Design/JoyStanding.json"
    if "--check" in sys.argv:
        if design.read_bytes() != raw:
            raise SystemExit("Rebuild JoyStanding from draw.py")
        sys.exit(0)
    design.write_bytes(raw)
    (FOLDER / "JoyStanding.tgs").write_bytes(gzip.compress(raw, mtime=0))
