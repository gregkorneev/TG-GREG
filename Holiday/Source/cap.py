"""Attach the velvet cap and short beard in the portrait's local space."""
from portrait import face
from rig import line, sun, oval

FUR = line((580, 514), (598, 565), "FFFFFF", "DBF2FF", "88ADCB")
EDGE = "445D77"
# Lower the brim in head space so it follows the turn and clears both eyebrows.
BRIM_OFFSET = (0, 72)


def portrait(s):
    first = len(s.parts)
    face(s)
    # Hold eye contact until the paper starts to land. The shared portrait
    # keeps all of its own in-betweens and the other poses are untouched.
    for layer in s.parts[first:]:
        retime(layer)
    beard(s)
    hat(s)


def retime(item):
    if isinstance(item, list):
        for child in item:
            retime(child)
    elif isinstance(item, dict):
        if item.get("a") == 1:
            for key in item["k"]:
                f = key["t"]
                if 78 < f <= 113:
                    key["t"] = round(78 + (f-78)*51/35)
                elif f > 113:
                    key["t"] = round(129 + (f-113)*51/67)
        else:
            for child in item.values():
                retime(child)


def beard(s):
    p = s.layer("Frost beard", "Smile", (572, 504), at=(0, 4),
                turn=[(0, 0), (36, -4), (80, 0), (94, -10), (106, 5), (131, 0), (180, 0)])
    p("trim", EDGE, "531 504 C531 493 538 490 549 495 C564 500 582 498 598 491 C607 486 615 490 615 500 C618 525 604 544 591 551 C587 559 581 568 575 570 C568 570 562 561 557 554 C541 547 529 527 531 504")
    p("snow", FUR, "536 505 C536 493 544 500 552 501 C565 505 589 501 598 496 C608 491 611 496 610 508 C608 528 599 537 589 544 589 537 C585 547 581 556 575 563 C568 558 564 548 562 540 562 550 C548 542 535 522 536 505")
    p("tufts", "FFFFFF", "544 501 C548 519 552 525 556 530 L554 506 567 508 C566 527 570 541 574 548 573 506 C578 505 589 504 593 501 588 531 C598 522 600 505 601 498 C589 504 563 509 544 501")


def hat(s):
    p = s.layer("Velvet cap", "Head", (606, 212), at=BRIM_OFFSET,
                turn=[(0, 0), (18, 1), (58, 0), (84, -1), (96, 1.6), (113, -.8), (148, 0)])
    p("silhouette", "5B1423", "312 266 C306 180 363 91 473 62 C564 36 677 53 746 112 C784 145 805 194 796 245 C715 184 505 206 409 280 391 232 C365 245 358 266 336 281")
    p("velvet", sun((513, 94), (555, 256), "FF6251", "F33337", "CC1529", "950E24"),
      "321 259 C325 140 433 62 554 61 C702 54 794 139 787 234 C710 172 520 189 414 269 399 204 C368 218 353 251 336 270")
    p("satin", "FF8E76", "366 150 C418 65 588 36 692 100 C574 60 451 84 366 150")
    p("gleam", "FFD3AC", "424 103 C469 73 554 63 602 73 C536 72 474 84 424 103")
    p("fold", "B31129", "367 228 C389 174 426 139 486 130 C454 142 423 163 411 207 L457 188 399 251 394 217")
    p("crease", "7D0F23", "342 259 C368 205 383 182 418 166 C392 193 389 206 392 222 C372 232 356 248 342 268")
    p("fold highlight", "FF6755", "402 191 C436 124 525 121 543 134 C489 132 438 152 402 191")
    p("bounce", "FF6448", "723 120 C765 142 790 204 781 223 C764 178 755 156 723 120")
    p("shade", "650F25", "635 200 C671 180 714 179 768 207 754 186 C787 201 788 225 787 229")
    p("brim edge", EDGE, "386 260 C390 217 488 171 590 158 C704 143 773 172 806 214 C821 232 819 258 808 277 C802 288 789 288 781 277 C738 223 661 222 595 232 C501 243 447 274 421 310 C412 323 397 317 393 302 C388 286 384 273 386 260")
    p("ermine", line((561, 167), (578, 254), "ADCADC", "FFFEFF", "E7F5FF", "A2C6DA"),
      "394 261 C399 225 485 181 591 166 C693 152 768 175 799 217 C814 237 811 256 801 273 C794 284 784 265 779 260 C738 215 665 213 594 224 C516 233 445 262 414 306 C405 317 395 280 394 261")
    p("fluff", "FFFFFF", "415 261 C424 228 512 184 608 173 C692 164 767 180 794 224 C800 232 800 254 792 249 C733 191 636 207 590 213 C496 225 452 250 421 275 C410 283 405 272 415 261")
    p("tip", "C4DBEA", "397 259 C406 238 435 215 471 203 C432 223 424 244 424 251 408 248 405 275")
    p("silk", "F7FCFF", "536 207 C591 193 658 191 694 201 C657 196 600 202 536 207")

    p = s.layer("Pom", "Velvet cap", (377, 188),
                turn=[(0, 0), (18, 9), (42, -10), (63, 2), (85, -3), (96, -20),
                      (110, 13), (131, -4), (158, 5), (180, 0)])
    p("trim", EDGE, oval(321, 274, 48, 48))
    p("wool", sun((307, 256), (333, 314), "FFFFFF", "EFFAFF", "BDDCE9", "8FAFC7"), oval(321, 274, 41, 41))
    p("light", "FFFFFF", "287 269 C291 238 328 230 345 249 C326 244 331 259 320 266 C307 274 298 264 292 278")
    p("underlight", "DAF3FE", "312 309 C333 310 348 294 357 275 C361 291 341 317 312 309")
