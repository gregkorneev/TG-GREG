"""Crew neck tee, washed black denim and white low-top sneakers."""

from framing import CAMERA, crop_lower_body, framing
from motion import smooth
from rig import bez, keys, line, oval, sun

WHITE = "FFFFFF"
EDGE = "454250"
COOL = "A3A6B6"
PEARL = "E6E8F0"
BLACK = "0C0B11"


def sneaker(s, side):
    p = s.layer("Sneaker " + side, CAMERA, pivot=(256, 460), scale=(100 if side == "L" else -100, 100))
    p(
        "edge",
        "282533",
        "189 459 C196 452 221 451 233 458 C235 465 239 478 237 488 "
        "C230 491.5 215.5 496.5 200.875 498.75 C186.25 501 171.5 501.5 164 495 C155 485 165 473 178 469 189 459",
    )
    p(
        "rubber",
        line((165, 485), (233, 483), PEARL, WHITE, "CDCED9", COOL),
        "164 485 C180 492 206 482 234 476 234 486 C221 490 203.25 494.75 188.375 496.375 C173.5 498 163.5 498 164 491",
    )
    p("welt", EDGE, "164 484 234 474 235 479 C206 486 176 496 164 487")
    p(
        "leather",
        sun((181, 475), (229, 487), WHITE, "F8F8FA", "C2C4CF", COOL),
        "164 484 C166 476 172 474 179 471 193 459 231 460 234 476 C208 482 177 494 164 484",
    )
    p("heel", PEARL, "223 463 231 464 233 476 222 478 C226 470 220 466 223 463")
    p("quarters", COOL, "178 472 C191 469 199 475 201 483 205 482 C201 470 189 467 178 472")
    p("panel", WHITE, "204 478 C210 474 212 467 212 464 220 464 C218 473 211 479 204 478")
    p("toe", WHITE, "166 482 C172 472 187 470 194 480 C186 476 176 477 166 482")
    for i in range(3):
        x, y = 184 + 4 * i, 469 - 3 * i
        p("eyelet", EDGE, oval(x + 13, y + 2, 2, 2))
        p(
            "lace",
            PEARL,
            [
                (x, y + 1),
                (x + 4, y - 1, x + 9, y + 1, x + 13, y + 3),
                (x + 15, y + 2, x + 14, y, x + 13, y - 1),
                (x + 8, y - 3, x + 4, y - 4, x, y + 1),
            ],
        )
        p(
            "thread",
            WHITE,
            [(x, y), (x + 4, y - 4, x + 9, y - 2, x + 14, y + 1), (x + 9, y, x + 6, y - 2, x, y)],
        )


def denim(s):
    fade = [(0, 100), (65, 100), (70, 0), (122, 0), (127, 100), (180, 100)]
    p = s.layer("Black jeans", CAMERA, opacity=fade)
    p(
        "outline",
        BLACK,
        "205 307 C198 328 200 358 197 375 188 445 184 458 "
        "C196 463 219 466 235 467 239 456 247 407 257 360 "
        "C266 392 271 433 276 467 C292 466 317 462 328 457 323 440 311 326 306 307",
    )
    p(
        "left",
        line((196, 397), (245, 403), "151419", "323137", "26252B", "19181E", "101015"),
        "207 320 264 327 253 359 233 463 C215 462 203 460 189 456 193 445 202 368",
    )
    p(
        "right",
        line((265, 407), (315, 399), "111116", "232228", "313037", "212026", "17161C"),
        "250 323 304 318 309 354 320 440 324 455 C312 459 300 461 280 463 C275 430 267 370 255 354",
    )
    p(
        "seat",
        sun((245, 330), (248, 363), "3D3B41", "28272C", "1C1B21"),
        "205 322 304 317 309 358 C295 355 271 348 258 355 C237 353 222 349 202 358",
    )
    p("hem shadow", BLACK, "205 313 305 314 307 330 C281 337 222 335 203 329", alpha=78)
    p("fly", BLACK, "252 329 253 351 C265 349 265 343 265 330 263 330 C263 339 264 346 255 348 255 329")
    p("centre seam", "4D4A54", "250 332 252 350 250 348")
    p("crease", BLACK, "215 344 C237 349 250 346 258 355 251 362 C254 351 231 353 215 344")
    p("fold", "45434A", "261 350 C268 344 291 349 299 343 C292 350 274 347 261 350")
    p("right break", "15141A", "275 433 C286 436 299 430 316 425 C302 434 285 433 279 439")
    p("left break", "17161C", "196 423 C211 433 224 434 235 432 C217 440 210 431 195 429")
    for side in ("L", "R"):
        p = s.layer(
            "Denim seams " + side,
            "Black jeans",
            (256, 440),
            scale=(100 if side == "L" else -100, 100),
            opacity=fade,
        )
        p("pocket", BLACK, "205 340 C219 340 228 335 230 329 233 329 C231 339 215 342 205 340")
        p("rivet", "A38970", oval(229, 333, 1.2, 1.2))
        p("outseam", "515059", "206 344 C205 381 198 418 194 448 C201 421 206 364 206 344")
        p("knee", "444249", "204 382 C226 405 221 405 235 410 C207 405 209 390 204 382", alpha=40)
        p(
            "cuff",
            line((189, 449), (235, 456), "242328", "393840", "222127"),
            "192 446 C210 445 215 455 235 453 233 463 C216 462 199 459 189 456",
        )
        p("stitch", "59565E", "191 454 C207 458 221 461 234 461 C224 463 196 457 191 454")


def outfit(s):
    framing(s)
    start = len(s.parts)
    for side in ("L", "R"):
        sneaker(s, side)
    denim(s)
    crop_lower_body(s.parts[start:])
    s.layer(
        "Orbit breath",
        CAMERA,
        pivot=(256, 325),
        scale=[
            (0, (100, 100)),
            (12, (100, 99.6)),
            (49, (101, 101.2)),
            (93, (100, 100.2)),
            (121, (100.6, 100.8)),
            (162, (100, 99.6)),
            (180, (100, 100)),
        ],
    )
    p = s.layer("Cotton tee", "Orbit breath")
    p(
        "edge",
        EDGE,
        "230 200 C214 205 201 207 194 224 202 264 201 298 "
        "C197 308 202 310 199 322 C226 333 287 333 313 321 310 305 312 300 "
        "C308 274 312 250 318 225 C312 210 298 205 281 200",
    )
    p(
        "jersey",
        line((201, 286), (311, 260), "C1C4CF", "F4F5F9", WHITE, "F6F7FA", "D0D2DC"),
        "232 203 C215 207 204 208 197 224 205 264 204 299 "
        "C200 310 205 311 203 320 C232 330 282 330 310 319 307 305 309 300 "
        "C305 273 309 248 315 226 C311 212 295 207 279 203",
    )
    p(
        "under chin",
        line((256, 204), (256, 223), "C5C8D6", WHITE),
        "230 204 C238 214 274 214 282 204 C278 230 234 230 230 204",
    )
    p("drape", WHITE, "212 221 C240 230 271 227 302 219 C285 242 272 274 211 287 C241 265 228 243 212 221")
    p("side fold", "B5B7C2", "304 247 C306 275 281 293 251 308 C280 302 302 282 306 269", alpha=54)
    p("tension", WHITE, "223 305 C245 311 284 296 298 279 C285 297 269 318 223 305")
    p("crease", "BEC1CC", "204 294 C214 297 229 295 246 285 C227 301 211 296 205 303")
    p("fold", PEARL, "205 313 C245 320 274 319 308 299 C284 320 241 325 205 313")
    p("hem", COOL, "204 315 C241 326 285 323 308 314 C291 324 237 327 204 315")
    p("binding", COOL, "228 203 C232 227 280 227 284 203")
    p("rib", PEARL, "230 202 C235 224 278 224 282 202")
    p("neckline", "8D431B", "232 201 C238 222 275 222 280 201 276 181 236 181")
    p(
        "neck",
        line((256, 201), (256, 217), "AA481D", "E58C48", "FFC589"),
        "235 201 C242 219 271 219 277 201 272 183 238 183",
    )
    p = s.layer(
        "Soft shadow", "Orbit breath", (256, 308),
        at=[(56, (0, -24)), (75, (0, -2)), (96, (0, 0)), (117, (0, -1)), (132, (0, -24))],
        opacity=[(0, 0), (48, 0), (56, 18), (75, 25), (117, 25), (132, 18), (140, 0), (180, 0)],
    )
    p(
        "on cotton",
        line((256, 285), (256, 317), "545168", "8B879F", "CECDD8"),
        "203 263 C224 271 240 292 256 300 C272 292 288 271 309 263 308 291 "
        "C288 299 268 317 256 317 C244 317 224 299 204 291",
    )


def sleeve_shapes(pose):
    """Anchor the neckline on the torso and drape the hem across the upper arm."""
    cx, cy, ux, uy, rise = pose

    def cuff(distance, up=0):
        return (cx + distance * ux + up * uy, cy + distance * uy - up * ux)

    x, y = cuff(-19, -3.2)
    a, b = cuff(19, -3.2)
    crown = 204 - rise * 0.42
    # Dark trim only along the silhouette and the underside of the armpit.
    # The open inner edge blends into the tee instead of encircling the joint.
    return {
        "edge": [
            (231, 200),
            (219, 203, 207, crown, 199 - rise, 211 - rise * 0.55),
            (189 - rise, 218 - rise, x + 5, y - 13, x, y),
            (*cuff(-8, -0.6), *cuff(9, -0.6), a, b),
            (a + 1, b - 6, 207, 242, 215, 232),
            (223, 218, 226, 214, 231, 200),
        ],
        "cotton": [
            (230, 202.6),
            (218, 206, 208, crown + 3, 201 - rise, 213 - rise * 0.55),
            (192 - rise, 219 - rise, x + 8, y - 15, *cuff(-15, 2)),
            (*cuff(-7, 4), *cuff(8, 4), *cuff(16, 2)),
            (a - 2, b - 11, 205, 241, 220, 232),
            (228, 218, 229, 208, 230, 202.6),
        ],
        "fold": [
            cuff(16, 2),
            (a - 4, b - 10, 207, 234, 216, 222),
            (208, 228, a - 3, b - 12, *cuff(3, 4)),
            (*cuff(8, 4), *cuff(12, 3), *cuff(16, 2)),
        ],
        "seam": [
            cuff(-15, 5),
            (*cuff(-6, 8), *cuff(7, 8), *cuff(13, 5)),
            (*cuff(8, 9.5), *cuff(-7, 9.5), *cuff(-15, 5)),
        ],
        "highlight": [
            (204 - rise, 213 - rise * 0.55),
            (195 - rise, 220 - rise, x + 10, y - 19, *cuff(-13, 10)),
            (x + 16, y - 19, 199 - rise, 219 - rise, 204 - rise, 213 - rise * 0.55),
        ],
    }


def sleeve(s, side, parent, track):
    p = s.layer("Sleeve " + side, parent)
    # The fabric follows the joint marks and the large swings between them.
    paths = [(t, sleeve_shapes(pose)) for t, pose in track]
    for name, ink in (
        ("edge", EDGE),
        ("cotton", line((182, 215), (213, 229), "BABCCB", "F3F5F8", WHITE)),
        ("fold", line((213, 221), (191, 258), "EDEFF5", "C3C6D3", "9296A9")),
        ("seam", COOL),
        ("highlight", WHITE),
    ):
        p(name, ink, paths[0][1][name])
        path = s.current["shapes"][0]["it"][0]
        path["ks"] = keys([(t, shapes[name]) for t, shapes in paths], lambda drawing: [bez(drawing)])
        smooth({"ks": path}, "ks")
