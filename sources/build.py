"""Build CuteNote from pinned OFL inputs. Run with Python 3.13."""

from fontTools.ttLib import TTFont
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.svgLib.path import parse_path
from fontTools.otlLib.builder import buildMathTable
from pathlib import Path
import pathops as po, unicodedata as ud
from fontTools.varLib.instancer import instantiateVariableFont
from optics import apply_grades
from hashlib import sha256
from urllib.request import urlopen
from io import BytesIO

version = "0.2.0"
revision = 0.200
root = Path(__file__).resolve().parent.parent
out = root / "fonts"
out.mkdir(exist_ok=True)
cache = root / ".build"
cache.mkdir(exist_ok=True)
credits, licenseText = (
    (root / "OFL.txt").read_text(encoding="utf8").strip().split("\n\n", 1)
)


def source(name, url, digest):
    target = cache / name
    raw = target.read_bytes() if target.exists() else urlopen(url, timeout=120).read()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"Check the source file {target}: unexpected SHA-256")
    if not target.exists():
        target.write_bytes(raw)
    return target


xiaolai = source(
    "Xiaolai.ttf",
    "https://github.com/lxgw/kose-font/releases/download/v3.126/Xiaolai-Regular.ttf",
    "e2f68daf0e72777a8cf58bc83de1b98634b251e537ddbfca24b0ae50d1802da2",
)
shantell = source(
    "Shantell.ttf",
    "https://raw.githubusercontent.com/google/fonts/8b4437f3c0cb803ab2d1a36c7fcebadee3b1a5d4/ofl/shantellsans/ShantellSans%5BBNCE%2CINFM%2CSPAC%2Cwght%5D.ttf",
    "d98a7913853f78d71aa0b86daf66b5eddb5a3266c07bfd51ef70632b88c41084",
)


def loadfont(name):
    f = TTFont(cache / (name + ".ttf"))
    return f, f.getGlyphSet(), f.getBestCmap()


def instance(w):
    f = instantiateVariableFont(
        TTFont(shantell), {"wght": w, "BNCE": 6, "INFM": 40, "SPAC": 0}
    )
    f.save(cache / (str(w) + ".ttf"))
    return loadfont(str(w))


xf, xg, xc = loadfont("Xiaolai")


def getpath(gs, key):
    p = po.Path()
    gs[key].draw(p.getPen(glyphSet=gs))
    return p


def glyph(path):
    pen = TTGlyphPen(None)
    path.draw(Cu2QuPen(pen, 0.75))
    return pen.glyph()


def outline(p, weight):
    p.stroke(weight, po.LineCap.ROUND_CAP, po.LineJoin.ROUND_JOIN, 4)
    p.convertConicsToQuads(0.4)
    p.simplify(clockwise=True)
    return p


def put(ch, adv, p):
    if type(ch) == int:
        ch = chr(ch)
    data[ch] = (round(adv), p)


def copy(ch, src, sx=1, sy=1, dx=0, dy=0, adv=None, sk=0, extra=0):
    a, p = data[src]
    q = p.transform(sx, 0, sk, sy, dx, dy)
    if extra:
        r = outline(q.transform(), extra * 2)
        q = po.op(q, r, po.PathOp.UNION, clockwise=True)
    put(ch, adv if adv else a * abs(sx) + dx * 2, q)


def draw(ch, a, s, t=1):
    p = po.Path()
    parse_path(s, p.getPen())
    put(ch, a, outline(p, weight * t))


def flip(ch, src):
    a, p = data[src]
    put(ch, a, p.transform(-1, 0, 0, 1, a, 0))
    data[ch][1].reverse()


def base():
    for c, n in sc.items():
        if 32 <= c <= 126 or 160 <= c <= 0x24F or chr(c) in "‒–—“”’‘…°‰•·πΩℓ∞∂′″€":
            put(c, sg[n].width, getpath(sg, n))
    for c, n in xc.items():
        if chr(c) not in data and (
            0x2190 <= c <= 0x22FF
            or 0x25A0 <= c <= 0x25FF
            or chr(c) in "‖‴⁗ℕℤℚℝℂℙℍℵℏℊ℘ℱℒℰℓℳℬℛ℃℉℧⌊⌋⌈⌉〈〉【】∅✓✗★☆〇○⟂⟨⟩⟶⟹⟺"
        ):
            p = getpath(xg, n)
            put(c, xg[n].width, p)
            if bold:
                copy(chr(c), chr(c), extra=11)
    for i in range(10):
        ch = str(i)
        a, p = data[ch]
        l, b, r, t = p.bounds
        copy(ch, ch, dx=(635 + bold * 35 - r - l) / 2, adv=635 + bold * 35)
    # Open zero with a pen dot. Crossbar on the numeral one.
    # Bold digits 2–9 measure about 131 units, versus 109 for operators.
    # Keep the dot light so the two sides stay open at script sizes.
    oval = "M 347 667 C 190 682 93 488 96 300 C 97 138 155 31 291 33 C 446 32 535 219 535 397 C 535 574 469 675 347 667 Z"
    dot = "M 320 367 L 312 328"
    if bold:
        draw("0", 670, oval, 130 / weight)
        mark = po.Path()
        parse_path(dot, mark.getPen())
        data["0"][1].addPath(outline(mark, 112))
    else:
        draw("0", 635, oval + " " + dot, 0.99)
    draw(
        "1",
        635 + 35 * bold,
        "M 129 546 Q 247 593 340 674 Q 319 396 327 58 M 120 43 Q 315 53 522 48",
        132 / weight if bold else 1,
    )
    if bold:
        for ch in "01":
            copy(ch, ch, dx=17, adv=670)
    draw("ℓ", 430, "M 63 172 C 270 317 427 675 274 680 C 122 681 50 -152 365 76")
    for c in "xylf":
        copy(c, c, dx=13, adv=data[c][0] + 26)
    put(" ", 260, po.Path())
    put("\xa0", 260, po.Path())
    for i, a in [
        (0x2000, 500),
        (0x2001, 1000),
        (0x2002, 500),
        (0x2003, 1000),
        (0x2004, 333),
        (0x2005, 250),
        (0x2006, 166),
        (0x2007, 635),
        (0x2008, 280),
        (0x2009, 180),
        (0x200A, 75),
        (0x202F, 180),
        (0x205F, 222),
        (0x200B, 0),
        (0x2061, 0),
        (0x2062, 0),
        (0x2063, 0),
        (0x2064, 0),
    ]:
        put(i, a, po.Path())


def operators():
    d = draw
    h = "M 133 316 Q 365 331 620 326"
    v = " M 365 555 Q 374 345 370 86"
    eq = "M 130 424 Q 325 438 628 429 M 133 211 Q 358 224 622 219"
    slash = " M 540 653 Q 360 344 219 -5"
    wave = "M 110 309 C 263 552 473 125 652 355"
    d("+", 755, h + v, 1.075)
    d("−", 755, h)
    copy("-", "−")
    d("=", 755, eq)
    d("≠", 755, eq + slash)
    d(
        "±",
        755,
        "M 140 408 Q 359 421 610 416 M 367 630 Q 376 415 371 214 M 113 53 Q 292 64 635 59",
        0.94,
    )
    d(
        "∓",
        755,
        "M 140 237 Q 359 251 610 246 M 367 453 Q 376 238 371 41 M 113 592 Q 292 603 635 598",
        0.94,
    )
    d("×", 702, "M 152 520 Q 359 314 547 128 M 151 126 Q 362 349 543 518")
    d("÷", 755, h + " M 377 572 l -3 -13 M 372 88 l 2 -17", 1.05)
    d("·", 340, "M 169 341 l -1 -29", 1.27)
    for c in "⋅∙":
        copy(c, "·")
    d("∶", 365, "M 181 475 l -3 -22 M 186 213 l -4 -22", 1.15)
    d("∼", 760, wave)
    d(
        "≈",
        760,
        "M 110 405 C 259 648 473 221 652 451 M 110 192 C 265 431 474 5 652 232",
        0.93,
    )
    d("≡", 755, eq + " M 126 0 Q 320 12 628 5", 0.88)
    copy("≡", "≡", dy=102)
    d(
        "≢",
        755,
        "M 127 529 Q 316 541 625 532 M 128 312 Q 358 329 622 325 M 126 103 Q 320 115 628 108"
        + slash,
        0.89,
    )
    d("<", 710, "M 580 564 Q 321 454 121 313 Q 326 197 569 89")
    d(
        "≤",
        710,
        "M 567 640 Q 312 536 118 417 Q 313 321 557 231 M 123 33 Q 370 51 584 43",
        0.95,
    )
    flip(">", "<")
    flip("≥", "≤")
    d(
        "≪",
        948,
        "M 470 569 Q 276 451 97 315 Q 284 178 447 83 M 843 569 Q 651 451 475 319 Q 658 186 824 80",
        0.94,
    )
    flip("≫", "≪")
    d(
        "∞",
        975,
        "M 489 316 C 361 482 311 538 218 531 C 39 514 33 108 240 113 C 433 118 564 536 734 535 C 947 535 910 96 732 110 C 618 117 541 262 489 316 Z",
    )
    d(
        "∝",
        885,
        "M 787 515 C 591 607 441 107 236 108 C 46 109 35 524 217 529 C 447 535 594 51 792 133",
    )
    d(
        "∑",
        849,
        "M 707 677 Q 414 692 134 660 Q 246 506 433 341 Q 251 178 120 -17 Q 441 -38 734 -19",
    )
    d(
        "∏",
        852,
        "M 89 657 Q 411 678 764 669 M 212 649 Q 215 361 193 -20 M 637 659 Q 622 323 649 -26",
    )
    integ = "M 476 756 C 405 815 304 805 290 631 C 265 328 317 76 258 -64 Q 210 -168 84 -109"
    d("∫", 556, integ, 0.95)
    d(
        "∮",
        556,
        integ + " M 296 492 C 75 494 46 148 266 152 C 506 155 514 492 296 492 Z",
        0.83,
    )
    for i, ch in enumerate("∬∭"):
        q = po.Path()
        for j in range(i + 2):
            q.addPath(data["∫"][1].transform(1, 0, 0, 1, 390 * j, 0))
        put(ch, 556 + 390 * (i + 1), q)
    d("√", 680, "M 65 292 L 186 333 Q 279 101 324 -6 Q 434 435 558 772 L 703 777", 0.93)
    d("∇", 805, "M 98 658 Q 393 680 705 662 Q 555 312 406 34 Q 225 383 98 658 Z")
    d(
        "∂",
        612,
        "M 148 651 C 373 805 583 496 511 222 C 426 -97 72 11 91 199 C 103 350 295 470 508 342",
    )
    d("∠", 787, "M 600 671 Q 344 378 101 36 Q 395 55 699 42")
    d("⊥", 757, "M 85 43 Q 326 56 668 46 M 384 652 Q 376 339 379 58")
    d("∥", 566, "M 195 703 Q 162 346 130 -58 M 437 700 Q 396 316 373 -59")
    d("△", 816, "M 399 689 Q 537 410 734 29 Q 457 24 83 37 Q 258 421 399 689 Z", 0.92)
    d("∴", 735, "M 371 547 l -2 -14 M 133 109 l -2 -15 M 607 109 l 2 -14", 1.28)
    d("∵", 735, "M 365 102 l -1 -14 M 133 552 l -2 -15 M 607 554 l 2 -14", 1.28)
    d("°", 420, "M 213 702 C 41 708 33 438 204 439 C 383 439 389 706 213 702 Z", 0.72)
    for i, c in enumerate("′″‴⁗"):
        d(
            c,
            76 + 188 * (i + 1),
            " ".join("M %s 763 l -81 -227" % (173 + j * 188) for j in range(i + 1)),
            0.85,
        )
    d("∣", 325, "M 165 772 Q 155 360 163 -123")
    copy("|", "∣")
    d("‖", 563, "M 168 772 Q 155 360 163 -123 M 405 770 Q 394 350 401 -127")
    d("(", 434, "M 330 775 C 26 592 32 108 330 -119")
    flip(")", "(")
    d("[", 450, "M 364 768 L 145 760 Q 132 317 148 -107 L 368 -116")
    flip("]", "[")
    d("{", 506, "M 406 776 C 109 787 410 358 80 332 C 410 304 84 -115 404 -119")
    flip("}", "{")
    d("⌊", 450, "M 145 760 Q 133 319 148 -111 L 368 -115")
    flip("⌋", "⌊")
    d("⌈", 450, "M 364 768 L 145 760 Q 133 318 148 -112")
    flip("⌉", "⌈")
    d("⟨", 476, "M 356 784 Q 210 535 110 328 L 350 -116")
    flip("⟩", "⟨")
    d("∧", 721, "M 98 84 Q 222 330 358 571 Q 486 352 623 85")
    d("∨", 721, "M 98 567 Q 227 302 363 76 Q 496 318 620 569")
    d("∩", 724, "M 113 51 Q 85 587 360 584 Q 645 581 607 53")
    d("∪", 724, "M 113 583 Q 85 42 360 49 Q 645 46 607 585")
    elem = "M 609 584 C -27 641 -43 -3 614 59 M 114 316 Q 284 331 553 326"
    d("∈", 729, elem)
    d("∉", 729, elem + slash, 0.93)
    flip("∋", "∈")
    subset = "M 603 545 C 352 562 113 558 108 330 C 100 101 364 96 612 107"
    d("⊂", 725, subset)
    flip("⊃", "⊂")
    d(
        "⊆",
        725,
        "M 606 648 C 352 665 113 660 108 432 C 100 203 364 198 612 209 M 112 17 Q 375 27 613 18",
        0.94,
    )
    flip("⊇", "⊆")
    d(
        "∅",
        786,
        "M 408 611 C 31 623 -7 34 388 35 C 785 35 770 607 408 611 Z M 624 709 Q 398 319 158 -55",
        0.9,
    )
    d(
        "∀",
        756,
        "M 84 674 Q 220 345 379 29 Q 537 370 675 678 M 211 421 Q 373 430 551 429",
    )
    d("∃", 687, "M 95 658 Q 332 671 572 663 L 569 40 L 96 36 M 181 344 L 560 355")
    for i, (c, a) in enumerate([("→", 1000), ("⟶", 1410)]):
        r = a - 104
        d(
            c,
            a,
            f"M 94 316 Q 388 334 {r} 325 M {r - 249} 548 Q {r - 120} 411 {r} 325 Q {r - 142} 224 {r - 241} 104",
            0.89,
        )
        flip("←⟵"[i], c)
        d(
            "↔⟷"[i],
            a,
            f"M 94 316 Q 388 334 {r} 325 M {r - 231} 540 L {r} 325 L {r - 219} 104 M 320 541 L 94 316 L 317 101",
            0.87,
        )
        d(
            "⇒⟹"[i],
            a,
            f"M 97 418 Q 338 428 {r - 251} 428 L {r - 251} 603 L {r} 321 L {r - 251} 35 L {r - 251} 217 L 97 209",
            0.82,
        )
        flip("⇐⟸"[i], "⇒⟹"[i])
        d(
            "⇔⟺"[i],
            a,
            f"M 90 316 L 310 591 L 309 424 L {r - 217} 428 L {r - 214} 597 L {r} 321 L {r - 219} 41 L {r - 219} 217 L 311 210 L 311 45 Z",
            0.77,
        )
    for c, src, rad in [("↑", "→", 1), ("↓", "→", -1), ("↕", "↔", 1)]:
        put(
            c,
            717,
            data[src][1].transform(
                0, 0.9 * rad, -rad, 0, 358 + rad * 320, 320 - 450 * rad
            ),
        )
    d(
        "↦",
        1010,
        "M 108 315 L 903 326 M 664 553 L 903 326 L 663 115 M 108 529 L 109 116",
        0.92,
    )
    for c, s in [
        ("⋯", "M 125 316 h 4 M 406 333 h 4 M 690 325 h 4"),
        ("⋱", "M 125 608 h 4 M 406 333 h 4 M 690 48 h 4"),
        ("⋮", "M 406 608 h 4 M 406 333 h 4 M 406 48 h 4"),
    ]:
        d(c, 820, s, 1.23)
    flip("⋰", "⋱")


def greek():
    d = draw
    for ch, v in zip("ΑΒΕΖΗΙΚΜΝΟΡΤΥΧο", "ABEZHIKMNOPTYXo"):
        copy(ch, v)
    d("Γ", 650, "M 138 32 Q 145 387 122 655 Q 354 677 566 668")
    copy("Δ", "△")
    copy("∆", "Δ")
    d(
        "Θ",
        799,
        "M 421 676 C -3 691 -24 33 389 29 C 785 24 824 681 421 676 Z M 246 347 L 551 354",
    )
    d("Λ", 731, "M 73 25 Q 229 412 355 677 Q 483 384 661 26")
    d(
        "Ξ",
        712,
        "M 90 649 Q 278 673 620 660 M 163 350 Q 305 364 550 354 M 84 33 Q 317 51 630 41",
    )
    copy("Π", "∏", 0.93, 0.92, dy=49)
    copy("Σ", "∑", 0.9, 0.92, dy=49)
    d(
        "Φ",
        844,
        "M 430 601 C -15 610 -45 120 415 116 C 865 110 871 599 430 601 Z M 425 728 Q 414 357 425 -31",
    )
    d(
        "Ψ",
        835,
        "M 97 673 Q 113 249 418 258 Q 742 261 737 674 M 410 681 Q 423 324 414 29",
    )
    d(
        "Ω",
        876,
        "M 78 34 L 303 40 C 11 304 113 677 435 678 C 769 682 842 290 565 43 L 801 37",
    )
    copy("Ω", "Ω")
    d(
        "α",
        676,
        "M 579 463 C 493 289 369 24 213 32 C 7 39 68 469 279 465 C 489 462 419 26 602 44",
    )
    d(
        "β",
        652,
        "M 93 -182 Q 96 128 125 398 C 170 811 571 734 536 519 Q 522 388 293 331 C 643 374 651 1 316 29 Q 225 34 160 95",
    )
    d("γ", 601, "M 65 437 C 233 586 365 -102 257 -182 C 139 -168 502 305 538 466")
    d(
        "δ",
        584,
        "M 425 660 C 138 747 91 626 347 483 C 612 334 531 23 276 28 C 25 33 2 443 355 473",
    )
    d("ε", 536, "M 450 427 C 206 547 10 343 287 270 C 12 247 31 -73 461 68")
    d("ϵ", 544, "M 462 461 C 23 536 -64 -28 466 36 M 110 245 L 400 247")
    d("ζ", 555, "M 83 646 Q 282 647 464 669 C 130 425 -77 120 256 53 Q 566 -5 336 -189")
    d("η", 621, "M 71 455 Q 149 476 124 43 C 131 391 533 700 516 226 Q 505 21 523 -184")
    d(
        "θ",
        604,
        "M 323 685 C 41 677 2 23 275 29 C 548 31 620 681 323 685 Z M 104 334 Q 290 350 495 351",
    )
    d("ι", 334, "M 103 454 Q 68 -48 265 65")
    d(
        "κ",
        543,
        "M 97 455 L 110 35 M 444 463 Q 277 332 118 229 M 235 300 Q 317 172 471 42",
    )
    d(
        "λ",
        609,
        "M 102 687 Q 228 724 323 390 Q 411 115 534 28 M 306 432 Q 228 236 63 31",
    )
    d(
        "μ",
        646,
        "M 131 453 Q 126 147 92 -163 M 128 301 C 118 -121 475 -7 502 454 Q 488 19 568 42",
    )
    d("ν", 572, "M 66 453 Q 132 226 240 32 Q 495 264 494 460")
    d(
        "ξ",
        563,
        "M 432 672 C 232 722 10 542 293 404 L 400 407 C 77 413 -70 116 283 54 Q 557 11 359 -180",
    )
    d(
        "π",
        658,
        "M 67 422 Q 269 480 594 459 M 228 444 Q 209 171 159 37 M 445 451 Q 411 -9 578 57",
    )
    d(
        "ρ",
        611,
        "M 88 -187 Q 84 38 117 268 C 156 521 511 556 530 302 C 548 21 255 -52 112 142",
    )
    d(
        "σ",
        650,
        "M 588 461 Q 398 445 240 443 C 36 428 26 30 285 27 C 529 26 580 354 334 443",
    )
    d("ς", 519, "M 437 446 C 133 539 -89 97 273 55 Q 505 29 335 -165")
    d("τ", 567, "M 63 421 Q 268 462 509 452 M 302 443 Q 209 -34 451 47")
    d("υ", 593, "M 90 451 C 4 -130 604 -92 479 462")
    d(
        "φ",
        723,
        "M 158 433 C -59 -6 647 -126 638 280 C 634 488 397 582 365 264 Q 357 68 349 -174",
    )
    d(
        "ϕ",
        679,
        "M 357 465 C 5 471 -5 25 338 27 C 656 24 696 465 357 465 Z M 351 647 Q 324 254 342 -149",
    )
    d("χ", 610, "M 66 458 C 178 528 373 -150 542 -145 M 60 -138 Q 310 163 532 457")
    d("ψ", 739, "M 80 441 C 64 -114 658 -102 659 456 M 385 616 Q 348 114 345 -176")
    d("ω", 787, "M 143 456 C -26 85 193 -149 381 214 C 565 -145 802 93 667 457")
    d(
        "ϑ",
        695,
        "M 64 325 C 60 -107 566 -55 567 397 C 567 810 157 729 280 474 Q 369 327 627 362",
    )
    for a, b in zip("ϱϰϖϐµ", "ρκπβμ"):
        copy(a, b)


def extras():
    d = draw
    t = 0.72 if bold else 0.82
    d(
        "ℕ",
        811,
        "M 105 31 L 114 662 L 238 665 L 698 34 L 690 672 M 113 660 L 572 32 L 697 34 M 237 478 L 229 33",
        t,
    )
    d(
        "ℤ",
        740,
        "M 93 660 Q 330 670 631 657 L 231 41 M 504 656 L 101 40 Q 333 48 647 38",
        t,
    )
    d(
        "ℝ",
        772,
        "M 112 30 L 111 652 C 741 791 822 297 247 295 L 252 673 M 254 291 L 249 35 M 300 293 L 661 25",
        t,
    )
    d(
        "ℙ",
        727,
        "M 111 33 L 111 642 C 789 820 800 220 251 243 L 251 669 M 251 247 L 250 33",
        t,
    )
    d(
        "ℍ",
        786,
        "M 110 663 L 109 27 M 251 665 L 247 29 M 255 359 L 666 366 M 672 682 L 663 34",
        t,
    )
    for ch in "ℂℚ":
        main = (
            "M 660 561 C 551 784 95 710 93 337 C 92 4 462 -66 677 143 M 481 675 C 204 655 128 54 476 40"
            if ch == "ℂ"
            else "M 434 680 C 4 685 -35 36 393 34 C 799 31 846 682 434 680 Z M 440 674 C 199 649 142 61 425 34 M 535 207 L 706 -17"
        )
        d(ch, 820, main, t)
    for c, src in zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁱⁿ", "0123456789+−=()in"):
        copy(c, src, 0.58, 0.58, 18, 437, extra=5)
    for c, src in zip(
        "₀₁₂₃₄₅₆₇₈₉₊₋₌₍₎ₐₑₒₓₕₖₗₘₙₚₛₜᵢⱼᵣᵤᵥᵦᵧᵨᵩᵪ", "0123456789+−=()aeoxhklmnpstijruvβγρφχ"
    ):
        copy(c, src, 0.58, 0.58, 16, -162, extra=5)
    for ch in "ᵃᵇᶜᵈᵉᶠᵍʰʲᵏˡᵐᵒᵖʳˢᵗᵘᵛʷˣʸᶻᵅᵝᵞᵟᵋᶿᵠᵡᵀ":
        src = ud.normalize("NFKC", ch)
        if src in data:
            copy(ch, src, 0.61, 0.61, 18, 463, extra=6)
    for i, ch in enumerate("∛∜"):
        a, q = data["√"]
        p = q.transform()
        p.addPath(data[str(i + 3)][1].transform(0.43, 0, 0, 0.43, 40, 442))
        put(ch, a, p)
    for ch in "¼½¾⅐⅑⅒⅓⅔⅕⅖⅗⅘⅙⅚⅛⅜⅝⅞":
        n, m = ud.normalize("NFKC", ch).split("⁄")
        q = po.Path()
        s = 0.5
        for j, z in enumerate(n):
            q.addPath(data[z][1].transform(s, 0, 0, s, 316 * j, 344))
        offset = 316 * (len(n) - 1)
        for j, z in enumerate(m):
            q.addPath(data[z][1].transform(s, 0, 0, s, offset + 422 + j * 331, 0))
        line = po.Path()
        line.moveTo(125 + offset, 36)
        line.lineTo(627 + offset, 675)
        q.addPath(outline(line, weight * 0.75))
        put(ch, 750 + offset + 331 * (len(m) - 1), q)
    for ch, n in zip("∪∩∧∨", "⋃⋂⋀⋁"):
        copy(n, ch, 1.18, 1.23, dy=-70)
    for i in range(0x1D400, 0x1D800):
        name = ud.name(chr(i), "")
        if not name:
            continue
        s = ud.normalize("NFKC", chr(i))
        if s not in data:
            continue
        if "DOUBLE-STRUCK" in name and s in "NZQRCPH":
            s = "ℕℤℚℝℂℙℍ"["NZQRCPH".index(s)]
        if any(
            tag in name for tag in ["FRAKTUR", "SCRIPT", "MONOSPACE", "DOUBLE-STRUCK"]
        ):
            continue
        it = "ITALIC" in name
        copy(
            chr(i),
            s,
            dx=12 if it else 0,
            sk=0.115 if it else 0,
            adv=data[s][0] + (64 if it else 0),
            extra=(11 if bold else 16) if "BOLD" in name else 0,
        )
    copy("ℎ", "h", sk=0.115, adv=data["h"][0] + 64)
    for ch, src in zip("∘⊿∟", "°△∠"):
        if ch == "∘":
            copy(ch, src, dy=-239)
    for src in "＋－＝＜＞×÷":
        if ord(src) > 0xFF00:
            copy(src, ud.normalize("NFKC", src))
    for c, s in [("⟂", "⊥"), ("⎪", "∣"), ("∗", "*")]:
        copy(c, s)
    redesign()


def redesign():
    # Centre lines are recomputed at every optical size before drawing the ink.
    def path(key, w, s, th):
        p = po.Path()
        parse_path(s, p.getPen())
        put(key, w, outline(p, th))

    def newsize(c, h, base=False):
        if base:
            variants[c] = [(c, h)]
            return c
        key = f"var{ord(c):04X}_{h}"
        variants[c].append((key, h))
        return key

    for n, c in enumerate("′″‴⁗", 1):
        th = 126 if bold else 102
        step = 240 if bold else 220
        path(
            c,
            75 + n * step,
            " ".join(
                f"M {205 + step * j} 766 Q {155 + step * j} 593 {96 + step * j} 463"
                for j in range(n)
            ),
            th,
        )
    copy("'", "′")
    def circle(cx, r):
        p = po.Path()
        d = 0.552285 * r
        p.moveTo(cx + r, 320)
        p.cubicTo(cx + r, 320 + d, cx + d, 320 + r, cx, 320 + r)
        p.cubicTo(cx - d, 320 + r, cx - r, 320 + d, cx - r, 320)
        p.cubicTo(cx - r, 320 - d, cx - d, 320 - r, cx, 320 - r)
        p.cubicTo(cx + d, 320 - r, cx + r, 320 - d, cx + r, 320)
        p.close()
        return p

    for h in [920, 1408, 1800, 2220]:
        key = newsize("∑", h, h == 920)
        th = (124 if bold else 99) if h >= 1400 else (109 if bold else 84)
        w = round(h * 0.939 + 110)
        a = 95
        r = w - a
        top = 320 + (h - th) * 0.5
        bot = 640 - top
        path(
            key,
            w,
            f"M {r - 18} {top - 4} Q {w * 0.58} {top + 5} {a + 6} {top - 6} Q {w * 0.295} {320 + h * 0.244} {w * 0.534} 334 Q {w * 0.29} {320 - h * 0.253} {a} {bot + 6} Q {w * 0.44} {bot - 5} {r} {bot + 5}",
            th,
        )
        key = newsize("∏", h, h == 920)
        path(
            key,
            w,
            f"M {a - 5} {top - 6} Q {w * 0.45} {top + 4} {r + 5} {top - 3} M {w * 0.221} {top - 3} Q {w * 0.23} 250 {w * 0.211} {bot} M {w * 0.78} {top - 4} Q {w * 0.767} 379 {w * 0.788} {bot}",
            th,
        )
        # Reflect the product about the math axis for the coproduct.
        coproduct = newsize("∐", h, h == 920)
        copy(coproduct, key, sy=-1, dy=640)
        data[coproduct][1].reverse()
        for ch in "⨁⨂⨀":
            k = newsize(ch, h, h == 920)
            radius = (h - th) / 2
            cx = h / 2 + 60

            ring = outline(circle(cx, radius), th)
            if ch == "⨀":
                mark = circle(cx, th * 1.15)
            else:
                mark = po.Path()
                arm = radius * 0.58
                x, y = (arm, 0) if ch == "⨁" else (arm / 2**0.5,) * 2
                for dx, dy in [(x, y), (-y, x)]:
                    mark.moveTo(cx - dx, 320 - dy)
                    mark.lineTo(cx + dx, 320 + dy)
                mark = outline(mark, th)
            put(k, h + 120, po.op(ring, mark, po.PathOp.UNION, clockwise=True))
    # Custom integral shapes, preserving the sweep of the stem and the rounded terminals.
    for h in [1150, 2220, 2800, 3600]:
        large = h > 1200
        t = (116 if bold else 90) if large else (94 if bold else 73)
        w = (915 if large else 608) + max(0, h - 2220) * 0.09
        top = 320 + (h - t) / 2
        bot = 640 - top
        mid = w / 2
        dx = w * (0.15 if large else 0.093)
        hook = 206 if large else 134
        stem = f"M {w - 79} {top - 0.46 * hook} C {w - 90} {top + 0.25 * hook} {mid + dx + 42} {top + 0.31 * hook} {mid + dx} {top - hook} C {mid + dx - 39} {top - hook * 2.33} {mid - dx + 39} {bot + hook * 2.33} {mid - dx} {bot + hook} C {mid - dx - 42} {bot - 0.31 * hook} 90 {bot - 0.25 * hook} 79 {bot + 0.46 * hook}"
        p = po.Path()
        parse_path(stem, p.getPen())
        p = outline(p, t)
        # Fit to the requested ink height while retaining exactly the same weight on all display sizes.
        _, lo, _, hi = p.bounds
        p = p.transform(
            1, 0, 0, h / (hi - lo), 0, 320 - h * (hi + lo) / (2 * (hi - lo))
        )
        for i, c in enumerate("∫∬∭∮∯∰"):
            key = newsize(c, h, not large)
            q = po.Path()
            step = 530 if large else 365
            cnt = i % 3 + 1
            for j in range(cnt):
                q.addPath(p.transform(1, 0, 0, 1, step * j, 0))
            if i >= 3:
                rx = (293 if large else 205) + (cnt - 1) * step / 2
                ry = 286 if large else 190
                cx = mid + (cnt - 1) * step / 2
                oval = po.Path()
                parse_path(
                    f"M {cx} {320 + ry} C {cx + 1.335 * rx} {320 + ry} {cx + 1.335 * rx} {320 - ry} {cx} {320 - ry} C {cx - 1.335 * rx} {320 - ry} {cx - 1.335 * rx} {320 + ry} {cx} {320 + ry} Z",
                    oval.getPen(),
                )
                q = po.op(q, outline(oval, t), po.PathOp.UNION, clockwise=True)
            put(key, w + (cnt - 1) * step, q)
    # One level flat cap that overlaps the layout engine's rule.
    for h in [
        892,
        975,
        1060,
        1150,
        1240,
        1360,
        1520,
        1730,
        1970,
        2200,
        2480,
        2730,
        2880,
        3030,
        3300,
        3700,
        4100,
        4450,
        5300,
        6900,
    ]:
        if h == 892:
            variants["√"] = []
            path(
                "√",
                680,
                "M 65 285 L 175 345 L 322 -15 L 531 691 Q 555 772 622 772 H 682",
                109 if bold else 84,
            )
        key = newsize("√", h)
        t = 109 if bold else 84
        lo = -58 + t / 2
        hi = lo + h - t / 2
        shoulder = lo + min(610, h * 0.398)
        valley = 326 + min(82, (h - 892) * 0.046)
        joint = round(562 + min(165, (h - 892) * 0.089))
        w = joint + 140
        # The rule starts at the top edge of the radical in the MathML renderer.
        # Cut the diagonal exactly on the rule centre without stretching a horizontal stub.
        path(
            key,
            joint - t * 0.31,
            f"M 58 {shoulder - 65} Q 115 {shoulder - 24} 175 {shoulder} Q {(175 + valley) / 2 + 6} {(shoulder + lo) / 2 + 18} {valley} {lo} Q {(joint + valley) / 2 - 15} {(hi + lo) / 2 + 25} {joint + ((joint - valley) * 120 / (hi - lo))} {hi + 120}",
            t,
        )
        cap = po.Path()
        parse_path(f"M -100 -300 H 1100 V {hi} H -100 Z", cap.getPen())
        put(
            key,
            joint - t * 0.31,
            po.op(data[key][1], cap, po.PathOp.INTERSECTION, clockwise=True),
        )
    for i, ch in enumerate("∛∜"):
        a, q = data["√"]
        p = q.transform()
        p.addPath(data[str(i + 3)][1].transform(0.39, 0, 0, 0.39, 33, 461))
        put(ch, a, p)
    for h in [
        960,
        1100,
        1250,
        1400,
        1550,
        1700,
        1850,
        2000,
        2200,
        2400,
        2600,
        2850,
        3100,
        3350,
        3600,
        3900,
        4200,
        4600,
        5000,
        5400,
        6000,
        7000,
        8000,
    ]:

        def start(c):
            return newsize(c, h, h == 960)

        t = (100 if bold else 76) if h > 1100 else (102 if bold else 76)
        hi = 320 + (h - t) * 0.5
        lo = 640 - hi
        ext = min(96, (h - 960) * 0.037)
        for left, right in ["[]", "()", "{}", "⌈⌉", "⌊⌋", "⟨⟩"]:
            k = start(left)
            kr = start(right)
            edge = 320 + ext
            w = edge + 79
            if left == "[":
                path(
                    k,
                    w,
                    f"M {edge} {hi} L 123 {hi} Q 115 320 123 {lo} L {edge} {lo}",
                    t,
                )
            elif left == "⌈":
                path(k, w, f"M {edge} {hi} L 123 {hi} L 123 {lo}", t)
            elif left == "⌊":
                path(k, w, f"M 123 {hi} L 123 {lo} L {edge} {lo}", t)
            elif left == "⟨":
                path(k, w + 25, f"M {edge + 25} {hi} L 100 320 L {edge + 25} {lo}", t)
            elif left == "(":
                path(
                    k,
                    w,
                    f"M {edge} {hi} C {36 - ext * 0.32} {hi - 0.197 * h} {36 - ext * 0.32} {lo + 0.197 * h} {edge} {lo}",
                    t + 4,
                )
            else:
                r = edge + 43
                v = 238 + ext * 0.38
                dy = min(0.228 * h, 305)
                path(
                    k,
                    w + 48,
                    f"M {r} {hi} Q {v} {hi - 10} {v} {hi - dy} L {v} {320 + dy} Q {v} 338 70 320 Q {v} 302 {v} {320 - dy} L {v} {lo + dy} Q {v} {lo + 10} {r} {lo}",
                    t + 2,
                )
            flip(kr, k)
        for c in "|∣‖":
            k = start(c)
            if c == "‖":
                path(k, 485, f"M 135 {hi} L 135 {lo} M 350 {hi} L 350 {lo}", t)
            else:
                path(k, 266, f"M 133 {hi} L 133 {lo}", t)
    for c in "⋃⋂⋀⋁":
        a, p = data[c]
        h = p.bounds[3] - p.bounds[1]
        newsize(c, round(h), True)
        for size in [1408, 1800, 2200]:
            key = newsize(c, size)
            sy = size / h
            copy(key, c, sy**0.62, sy, dy=320 * (1 - sy))
    # Separate larger integrals in stacked settings from normal inline size.


def mathTable(f, keys, sizes):
    rule = 75 if not bold else 98
    k = dict(
        ScriptPercentScaleDown=70,
        ScriptScriptPercentScaleDown=53,
        DelimitedSubFormulaMinHeight=1240,
        DisplayOperatorMinHeight=1330,
        MathLeading=110,
        AxisHeight=320,
        AccentBaseHeight=500,
        FlattenedAccentBaseHeight=690,
        SubscriptShiftDown=215,
        SubscriptTopMax=355,
        SubscriptBaselineDropMin=105,
        SuperscriptShiftUp=425,
        SuperscriptShiftUpCramped=373,
        SuperscriptBottomMin=155,
        SuperscriptBaselineDropMax=280,
        SubSuperscriptGapMin=165,
        SuperscriptBottomMaxWithSubscript=330,
        SpaceAfterScript=50,
        UpperLimitGapMin=110,
        UpperLimitBaselineRiseMin=370,
        LowerLimitGapMin=110,
        LowerLimitBaselineDropMin=585,
        StackTopShiftUp=430,
        StackTopDisplayStyleShiftUp=720,
        StackBottomShiftDown=350,
        StackBottomDisplayStyleShiftDown=690,
        StackGapMin=160,
        StackDisplayStyleGapMin=240,
        StretchStackTopShiftUp=105,
        StretchStackBottomShiftDown=600,
        StretchStackGapAboveMin=100,
        StretchStackGapBelowMin=100,
        FractionNumeratorShiftUp=455,
        FractionNumeratorDisplayStyleShiftUp=650,
        FractionDenominatorShiftDown=380,
        FractionDenominatorDisplayStyleShiftDown=645,
        FractionNumeratorGapMin=105,
        FractionNumDisplayStyleGapMin=187,
        FractionRuleThickness=rule,
        FractionDenominatorGapMin=105,
        FractionDenomDisplayStyleGapMin=168,
        SkewedFractionHorizontalGap=95,
        SkewedFractionVerticalGap=95,
        OverbarVerticalGap=120,
        OverbarRuleThickness=rule,
        OverbarExtraAscender=rule,
        UnderbarVerticalGap=120,
        UnderbarRuleThickness=rule,
        UnderbarExtraDescender=rule,
        RadicalVerticalGap=87,
        RadicalDisplayStyleVerticalGap=126,
        RadicalRuleThickness=109 if bold else 84,
        RadicalExtraAscender=rule,
        RadicalKernBeforeDegree=100,
        RadicalKernAfterDegree=-345,
        RadicalDegreeBottomRaisePercent=59,
    )
    v = {keys[c]: [(keys[ch], h) for ch, h in lst] for c, lst in sizes.items() if lst}
    buildMathTable(
        f,
        constants=k,
        italicsCorrections={
            keys[gg]: (382 if hh > 1200 else 156)
            for x in "∫∬∭∮∯∰"
            for gg, hh in sizes[x]
        },
        vertGlyphVariants=v,
        extendedShapes=set(v),
        minConnectorOverlap=30,
    )


def build(chinese, *, text):
    family = "CuteNote" + (" Text" if text else "") + (" SC" if chinese else "")
    style = "Bold" if bold else "Regular"
    ps = family.replace(" ", "") + "-" + style

    fb = FontBuilder(1000, isTTF=True)
    # Android can reserve the entire font bounding box for a single line.
    # Drop only unencoded stretch variants, keeping the actual inline symbols.
    sizes = variants
    omit = set()
    if text:
        omit = {k for group in variants.values() for k, _ in group if len(k) > 1}
        sizes = {
            c: [(k, h) for k, h in group if k not in omit]
            for c, group in variants.items()
        }
    keys = {c: ("cn%05X" % ord(c) if len(c) == 1 else c) for c in data if c not in omit}
    order = list(keys.values())
    g = {}
    m = {}
    cmap = {}
    for c, k in keys.items():
        width, p = data[c]
        gl = glyph(p)
        gl.recalcBounds(None)
        g[k] = gl
        m[k] = (width, gl.xMin)
        if len(c) == 1:
            cmap[ord(c)] = k
    if chinese:
        f = TTFont(xiaolai)
        for name in ["vhea", "vmtx", "GSUB", "GDEF", "DSIG"]:
            if name in f:
                del f[name]
        for name in order:
            f["glyf"][name] = g[name]
            f["hmtx"][name] = m[name]
        f["maxp"].numGlyphs = len(f.getGlyphOrder())
        for table in f["cmap"].tables:
            table.cmap.update(
                {c: n for c, n in cmap.items() if c < 65535 or table.format == 12}
            )
        fb.font = f
    else:
        pen = TTGlyphPen(None)
        p = po.Path()
        parse_path("M 88 0 L 88 686 L 527 686 L 527 0 Z", p.getPen())
        g[".notdef"] = glyph(outline(p, 43))
        m[".notdef"] = (615, 66)
        fb.setupGlyphOrder([".notdef"] + order)
        fb.setupCharacterMap(cmap)
        fb.setupGlyf(g)
        fb.setupHorizontalMetrics(m)
        fb.setupHorizontalHeader(ascent=1020, descent=-303)
        fb.setupOS2()
        fb.setupPost(keepGlyphNames=False)
        f = fb.font
    f["head"].fontRevision = revision
    f["head"].macStyle = 1 if bold else 0
    f["hhea"].ascent = 1020
    f["hhea"].descent = -303
    f["hhea"].lineGap = 0
    o = f["OS/2"]
    o.usWeightClass = 700 if bold else 400
    o.fsType = 0
    o.fsSelection = 32 if bold else 64
    o.usWinAscent = 1060
    o.usWinDescent = 325
    o.sTypoAscender = 1020
    o.sTypoDescender = -303
    o.sTypoLineGap = 0
    o.sxHeight = 495
    o.sCapHeight = 705
    o.achVendID = "CUTE"
    o.recalcUnicodeRanges(f)
    o.recalcCodePageRanges(f)
    fb.setupNameTable(
        {
            "copyright": credits,
            "familyName": {"en": family, "zh": family},
            "styleName": {"en": style, "zh": "粗体" if bold else "常规"},
            "uniqueFontIdentifier": f"{revision:.3f};CUTE;{ps}",
            "fullName": {
                "en": family + " " + style,
                "zh": family + (" 粗体" if bold else " 常规"),
            },
            "psName": ps,
            "version": f"Version {revision:.3f}; CuteNote {version}",
            "description": "Handwritten math, based on Shantell Sans and Xiaolai, with new math symbols, Greek letters, scripts, optical variants and metrics.",
            "licenseDescription": licenseText,
            "licenseInfoURL": "https://openfontlicense.org/",
        },
        mac=False,
    )
    mathTable(f, keys, sizes)
    # Round-trip once before generating the optical variants to use final TrueType coordinates.
    buf = BytesIO()
    f.save(buf)
    f = TTFont(buf, recalcTimestamp=False)
    f["head"].created = f["head"].modified = 3880051200
    apply_grades(f, bold)
    f.save(out / (ps + ".ttf"))
    if not chinese and not text:
        f.flavor = "woff2"
        f.save(out / (ps + ".woff2"))
    print(ps, len(f.getBestCmap()), "codepoints")


for bold in [False, True]:
    weight = 109 if bold else 80
    sf, sg, sc = instance(610 if bold else 400)
    data = {}
    variants = {}
    base()
    operators()
    greek()
    extras()
    for text in (False, True):
        build(False, text=text)
        if not bold:
            build(True, text=text)
