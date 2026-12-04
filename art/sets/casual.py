"""Casual-life sets for the story reels (the couple in their casual looks): a candle-lit restaurant, a cinema hall
and a bridal boutique. Same chibi style. Invented names only - no real brands, no logos, no animals."""
import math
import random

from setkit import (INK, C, Canvas, E, L, P, R, Sprite, T, bulbs, darker, drape, flower, leaf, lighter, mix, poly, rose,
                    sky)

GOLD, GOLD_D = "#E8B64C", "#B9862C"
LW2 = 0.02


# ================================================================================================ restaurant
def city_night(cv, x0, y0, w, h, seed=2):
    rnd = random.Random(seed)
    cv.add(R(x0, y0, w, h, cv.lin([(0, "#151A45", 1), (0.7, "#3B2F6E", 1), (1, "#8A4E7A", 1)]), 0))
    for i in range(30):
        cv.add(C(x0 + rnd.uniform(0, w), y0 + rnd.uniform(0, h * 0.4), 0.012, "#FFF6D6", 0))
    x = x0 - 0.2
    while x < x0 + w:
        bw, bh = rnd.uniform(0.35, 0.8), rnd.uniform(h * 0.25, h * 0.7)
        col = rnd.choice(["#2B2F5E", "#36306A", "#262A52"])
        cv.add(R(x, y0 + h - bh, bw, bh, col, 0.012))
        for i in range(int(bw / 0.12)):
            for j in range(int(bh / 0.16)):
                if rnd.random() < 0.45:
                    cv.add(R(x + 0.05 + i * 0.12, y0 + h - bh + 0.08 + j * 0.16, 0.06, 0.08, rnd.choice(["#FFD86B", "#FFE9A8", "#FFB861"]), 0))
        x += bw + rnd.uniform(0.0, 0.1)


def resto_back(w=12.0, h=4.2):
    cv = Canvas(w, h, 110, lwk=1.3)
    cv.add(R(0, 0, w, h, "#7A4A3A", 0))
    for j in range(int(h / 0.16)):                                    # brick courses
        off = 0.12 if j % 2 else 0
        for i in range(int(w / 0.25) + 1):
            cv.add(R(i * 0.25 - off, j * 0.16, 0.24, 0.15, mix("#9B5A44", "#B8694C", (i * 7 + j * 3) % 5 / 5), 0))
    for k in range(3):                                                # three big arched windows
        x = w * (k + 0.5) / 3
        cv.add(P("M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z" % (x - 1.3, h - 0.9, x - 1.3, 1.2, x, -0.05, x + 1.3, 1.2, x + 1.3, h - 0.9), "#2B1C18", 0.03))
        i = "w%d" % k
        cv.d('<clipPath id="%s"><path d="M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z"/></clipPath>' % (i, x - 1.2, h - 1.0, x - 1.2, 1.25, x, 0.08, x + 1.2, 1.25, x + 1.2, h - 1.0))
        sub = Canvas(w, h, 110)
        city_night(sub, x - 1.3, 0.0, 2.6, h - 0.9, seed=k + 3)
        cv.add('<g clip-path="url(#%s)">%s</g>' % (i, "".join(sub.body)))
        cv.defs += sub.defs
        cv.add(L(x, 0.2, x, h - 1.0, "#2B1C18", 0.05) + L(x - 1.2, 1.9, x + 1.2, 1.9, "#2B1C18", 0.05))
        cv.add(bulbs(x - 1.3, 1.2, x + 1.3, 1.2, 0.25, 12, r=0.035))
    cv.add(R(0, h - 0.95, w, 0.95, "#5A3426", 0.02))                  # wainscot
    for i in range(int(w / 0.6)):
        cv.add(R(i * 0.6 + 0.06, h - 0.85, 0.48, 0.75, "#6B3E2E", 0.015, 0.03))
    # neon sign between windows
    cv.add(T(w / 3, 0.75, "date night", 0.34, "#FF8FC4", family="DejaVu Serif", weight="700", extra='font-style="italic"'))
    cv.add(T(2 * w / 3, 0.75, "♥", 0.42, "#FF8FC4", family="DejaVu Sans"))
    return cv


def resto_side(length=12.0, h=4.2, seed=1):
    cv = Canvas(length, h, 90, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0, length, h, "#E9C9A0", 0))
    cv.add(R(0, h - 1.0, length, 1.0, "#5A3426", 0.02))
    for i in range(int(length / 0.6)):
        cv.add(R(i * 0.6 + 0.06, h - 0.9, 0.48, 0.8, "#6B3E2E", 0.015, 0.03))
    for k in range(4):
        x = (k + 0.5) * length / 4
        fw, fh = rnd.uniform(0.7, 1.0), rnd.uniform(0.8, 1.1)
        cv.add(R(x - fw / 2 - 0.06, 1.0 - 0.06, fw + 0.12, fh + 0.12, GOLD_D, 0.02))
        cv.add(R(x - fw / 2, 1.0, fw, fh, rnd.choice(["#F7E7D1", "#DDEBF2", "#F6D9DF"]), 0.015))
        for j in range(4):                                       # abstract art: blobs + a flower
            cv.add(C(x + rnd.uniform(-0.25, 0.25), 1.0 + rnd.uniform(0.2, fh - 0.2), rnd.uniform(0.06, 0.16), rnd.choice(["#E8467C", "#2BB3A5", "#FFC93C", "#7B5CFF"]), 0.01))
        cv.add(C(x + length / 8, 1.6, 0.14, "#FFE29A", 0.015))
        cv.add(R(x + length / 8 - 0.06, 1.72, 0.12, 0.2, GOLD, 0.01))
    for k in range(int(length / 2)):                             # trailing plants on a shelf
        x = 1.0 + k * 2
        cv.add(R(x - 0.5, 0.5, 1.0, 0.06, "#6B3E2E", 0.015))
        cv.add(R(x - 0.15, 0.28, 0.3, 0.22, "#D98E5A", 0.015, 0.03))
        for j in range(6):
            cv.add(leaf(x + rnd.uniform(-0.15, 0.15), 0.4 + j * 0.15, 0.14, 90 + rnd.uniform(-40, 40)))
    return cv


def wood_floor(w=12.0, d=14.0):
    cv = Canvas(w, d, 90, lwk=1.2)
    cv.add(R(0, 0, w, d, "#A8703F", 0))
    rnd = random.Random(5)
    pw, pl = 0.18, 0.72
    for j in range(int(d / pl * 2) + 2):
        for i in range(int(w / pw) + 2):
            x = i * pw
            y = (j * pl / 2) + (pl / 2 if i % 2 else 0) - pl
            col = mix("#A8703F", "#C48A52", rnd.uniform(0, 1))
            cv.add(R(x, y, pw, pl, col, 0.012, ink="#6E4422"))
    return cv


def wood_ceiling(w=12.0, d=14.0):
    cv = Canvas(w, d, 40, lwk=1.2)
    cv.add(R(0, 0, w, d, "#5E3A28", 0))
    for j in range(int(d / 1.5) + 1):
        cv.add(R(0, j * 1.5, w, 0.25, "#3E2418", 0.02))
    return cv


def resto_table(h=1.0):
    """small table for two, floor-length cloth (hides the couple's legs when they sit behind it), candle, mocktails, dessert"""
    sp = Sprite(1.7, h, 260, lwk=1.1)
    top = 0.32
    sp.add(P("M 0.1 %.3f L 1.6 %.3f L 1.68 %.3f L 0.02 %.3f Z" % (top, top, h, h), "#F6EFE6", LW2))
    for i in range(1, 7):
        x = 0.1 + i * 1.5 / 7
        sp.add(L(x, top + 0.05, x + (x - 0.85) * 0.05, h - 0.04, "#E2D5C3", 0.012))
    sp.add(P("M 0.1 %.3f L 1.6 %.3f L 1.6 %.3f L 0.1 %.3f Z" % (top, top, top + 0.22, top + 0.22), "#C8102E", 0.012))
    for i in range(15):                                                       # lace scallops on the runner
        x = 0.1 + (i + 0.5) * 1.5 / 15
        sp.add(P("M %.3f %.3f q %.3f 0.07 %.3f 0" % (x - 0.05, top + 0.22, 0.05, 0.1), "#FFFFFF", 0.008))
    for i in range(5):                                                        # tiny embroidered hearts on the cloth
        x, y = 0.25 + i * 0.3, top + 0.45 + (i % 2) * 0.12
        sp.add(T(x, y, "♥", 0.07, "#F28DB2", family="DejaVu Sans"))
    sp.add(E(0.85, top, 0.78, 0.08, "#FFFFFF", LW2))
    sp.add(R(0.81, top - 0.2, 0.08, 0.18, "#FFF6E6", 0.008) + P("M 0.85 %.3f q -0.03 -0.05 0 -0.1 q 0.03 0.05 0 0.1 Z" % (top - 0.2), "#FFB238", 0.006))
    for x, col in ((0.07, "#FF7A9C"), (1.63, "#FFC93C")):                   # two mocktails, at the ends (never over a face)
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.07, top - 0.24, x + 0.07, top - 0.24, x + 0.05, top - 0.02, x - 0.05, top - 0.02), col, 0.01))
        sp.add(L(x + 0.03, top - 0.3, x + 0.01, top - 0.12, "#FFFFFF", 0.012) + C(x - 0.05, top - 0.25, 0.03, "#7CC35B", 0.006))
    sp.add(E(1.05, top - 0.03, 0.12, 0.03, "#FFFFFF", 0.008) + P("M 0.99 %.3f L 1.11 %.3f L 1.09 %.3f L 1.01 %.3f Z" % (top - 0.04, top - 0.04, top - 0.12, top - 0.12), "#F6C1D4", 0.008))
    sp.add(rose(1.05, top - 0.14, 0.03, "#C8102E"))
    return sp


def booth_back(w=2.4, h=1.25, col="#8B1E3F"):
    sp = Sprite(w, h, 220, lwk=1.1)
    sp.add(P("M 0.05 %.3f L 0.05 0.25 Q 0.05 0.05 0.3 0.05 L %.3f 0.05 Q %.3f 0.05 %.3f 0.25 L %.3f %.3f Z" % (h, w - 0.3, w - 0.05, w - 0.05, w - 0.05, h), col, LW2))
    for i in range(1, 6):
        x = i * w / 6
        sp.add(L(x, 0.12, x, h - 0.3, darker(col, 0.25), 0.015))
        for y in (0.35, 0.7):
            sp.add(C(x - w / 12, y, 0.025, darker(col, 0.35), 0))
    return sp


def pendant_lamp(h=1.2, col="#2E3A3A"):
    sp = Sprite(0.6, h, 260, lwk=1.0)
    sp.add(L(0.3, 0, 0.3, h - 0.3, "#222", 0.012))
    sp.add(P("M 0.08 %.3f Q 0.3 %.3f 0.52 %.3f Z" % (h - 0.04, h - 0.4, h - 0.04), col, LW2))
    sp.add(E(0.3, h - 0.04, 0.22, 0.04, "#FFE9A8", 0.01))
    return sp


def monstera(h=1.6):
    sp = Sprite(1.4, h, 220, lwk=1.1)
    rnd = random.Random(2)
    sp.add(P("M 0.48 %.3f L 0.92 %.3f L 0.86 %.3f L 0.54 %.3f Z" % (h - 0.4, h - 0.4, h, h), "#E3E0DA", LW2))
    for i in range(9):
        a = -150 + i * 15 + rnd.uniform(-8, 8)
        L_ = rnd.uniform(0.45, 0.75)
        x0, y0 = 0.7, h - 0.42
        x1, y1 = x0 + math.cos(math.radians(a)) * L_ * 0.7, y0 + math.sin(math.radians(a)) * L_ * 0.8
        sp.add(L(x0, y0, x1, y1, "#3F7D3F", 0.015))
        sp.add(leaf(x1, y1, rnd.uniform(0.25, 0.35), a + rnd.uniform(-30, 30), rnd.choice(["#4E9A4A", "#5FA35A", "#3F8A44"])))
    return sp


def chalkboard(h=1.7, lines=("TODAY'S SPECIAL", "Paneer Tikka", "Masala Chai", "Mango Mojito", "Love Cake")):
    sp = Sprite(1.1, h, 240, lwk=1.1)
    sp.add(L(0.2, 0.2, 0.05, h, "#7a5a3a", 0.04) + L(0.9, 0.2, 1.05, h, "#7a5a3a", 0.04))
    sp.add(R(0.05, 0.05, 1.0, 1.2, "#2F3A33", 0.03, 0.04))
    sp.add(R(0.09, 0.09, 0.92, 1.12, "none", 0.02, 0.03, ink="#8a6a4a"))
    for i, t in enumerate(lines):
        sp.add(T(0.55, 0.28 + i * 0.2, t, 0.1 if i else 0.09, "#FFFFFF" if i else "#FFD86B", weight="700"))
    sp.add(T(0.85, 1.16, "♥", 0.12, "#FF8FC4", family="DejaVu Sans"))
    return sp


def counter(w=3.0, h=1.4):
    sp = Sprite(w, h, 200, lwk=1.2)
    sp.add(R(0.0, 0.3, w, 0.12, "#3E2418", LW2) + R(0.05, 0.42, w - 0.1, h - 0.42, "#6B3E2E", LW2))
    for i in range(int(w / 0.5)):
        sp.add(R(0.12 + i * 0.5, 0.5, 0.38, h - 0.6, "#5A3426", 0.012, 0.03))
    sp.add(R(0.3, 0.0, 0.5, 0.3, "#C9CED8", LW2, 0.04) + C(0.55, 0.15, 0.06, "#3a3540", 0.01))         # coffee machine
    for i, col in enumerate(("#F6C1D4", "#FFE7A8", "#BFE6D8")):                                       # cake stand
        sp.add(E(1.8 + i * 0.35, 0.22, 0.14, 0.1, col, 0.012))
    sp.add(R(2.5, 0.12, 0.3, 0.18, "#2BB3A5", 0.012, 0.03))
    return sp


# ================================================================================================ cinema
def cinema_back(w=16.0, h=7.0, projector=True):
    cv = Canvas(w, h, 80, lwk=1.3)
    cv.add(R(0, 0, w, h, "#2A0F1C", 0))
    for i in range(int(w / 0.8)):
        for j in range(int(h / 0.8)):
            cv.add(R(i * 0.8 + 0.04, j * 0.8 + 0.04, 0.72, 0.72, mix("#3A1426", "#4A1A30", ((i + j) % 3) / 3), 0.012, 0.06))
    if projector:
        cv.add(R(w / 2 - 0.5, 0.8, 1.0, 0.6, "#FFF2C4", 0.03, 0.05))                  # projector window
        cv.add(C(w / 2, 1.1, 0.16, "#FFFFFF", 0.02))
    cv.add(R(1.0, 1.0, 1.0, 0.4, "#1FAF5A", 0.02, 0.05) + T(1.5, 1.32, "EXIT", 0.28, "#FFFFFF"))
    cv.add(R(w - 2.0, 1.0, 1.0, 0.4, "#1FAF5A", 0.02, 0.05) + T(w - 1.5, 1.32, "EXIT", 0.28, "#FFFFFF"))
    return cv


def cinema_side(length=14.0, h=7.0):
    cv = Canvas(length, h, 70, lwk=1.3)
    cv.add(R(0, 0, length, h, "#5C0F24", 0))
    n = int(length / 0.35)
    for i in range(n):
        x = i * length / n
        cv.add(R(x, 0, length / n, h, cv.lin([(0, "#7A1530", 1), (0.5, "#9E1E3C", 1), (1, "#6A1229", 1)], 0, 0, 1, 0), 0.012))
    for k in range(int(length / 3)):
        x = (k + 0.5) * length / int(length / 3)
        cv.add(P("M %.3f 2.2 L %.3f 2.2 L %.3f 2.7 L %.3f 2.7 Z" % (x - 0.2, x + 0.2, x + 0.12, x - 0.12), GOLD, 0.02))
        cv.add(E(x, 2.15, 0.22, 0.06, "#FFE29A", 0.012))
    cv.add(R(0, h - 0.4, length, 0.4, "#2A0F1C", 0.02))
    return cv


def carpet(w=16.0, d=14.0, col="#2B1530"):
    cv = Canvas(w, d, 50, lwk=1.2)
    cv.add(R(0, 0, w, d, col, 0))
    rnd = random.Random(1)
    for i in range(int(w * d * 2)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        cv.add(C(x, y, 0.06, rnd.choice(["#3A1E42", "#4A2858", "#25122B"]), 0))
    return cv


def dark_ceiling(w=16.0, d=14.0):
    cv = Canvas(w, d, 30, lwk=1.2)
    cv.add(R(0, 0, w, d, "#140A16", 0))
    rnd = random.Random(3)
    for i in range(140):
        cv.add(C(rnd.uniform(0, w), rnd.uniform(0, d), 0.03, "#FFF6D6", 0))
    return cv


SEAT, SEAT_D = "#B0173A", "#7E0F28"


def seat_row_back(w=14.0, h=1.15, pitch=0.84, x0=-7.0):
    """backrests of one row seen from the screen; seat centres at 0.42 + k*0.84 so the couple fits two seats"""
    sp = Sprite(w, h, 150, lwk=1.2)
    k0 = math.ceil((x0 - 0.42) / pitch)
    x = 0.42 + k0 * pitch
    while x < x0 + w:
        cx = x - x0
        sp.add(P("M %.3f %.3f L %.3f 0.22 Q %.3f 0.02 %.3f 0.02 Q %.3f 0.02 %.3f 0.22 L %.3f %.3f Z" % (
            cx - 0.36, h, cx - 0.36, cx - 0.36, cx, cx + 0.36, cx + 0.36, cx + 0.36, h), SEAT, LW2))
        sp.add(P("M %.3f 0.2 Q %.3f 0.12 %.3f 0.2 L %.3f %.3f L %.3f %.3f Z" % (cx - 0.24, cx, cx + 0.24, cx + 0.24, h - 0.3, cx - 0.24, h - 0.3), darker(SEAT, 0.12), 0.01))
        x += pitch
    return sp


def seat_row_front(w=14.0, h=0.95, pitch=0.84, x0=-7.0, riser=True):
    """seat cushions + armrests + the riser below (covers the sitters' legs); top edge = cushion/arm height"""
    sp = Sprite(w, h, 150, lwk=1.2)
    if riser:
        sp.add(R(0, 0.5, w, h - 0.5, "#1E0E20", 0.015))
        for i in range(int(w / 1.2)):
            sp.add(C(0.6 + i * 1.2, 0.62, 0.03, "#FFD86B", 0.006))
    k0 = math.ceil((x0 - 0.42) / pitch)
    x = 0.42 + k0 * pitch
    while x < x0 + w + pitch:
        cx = x - x0
        sp.add(R(cx - 0.36, 0.2, 0.72, 0.32, SEAT_D, LW2, 0.08))
        ax = cx - pitch / 2
        sp.add(R(ax - 0.07, 0.0, 0.14, 0.52, "#3a2a2e", LW2, 0.04))
        sp.add(C(ax, 0.06, 0.05, "#5a4a4e", 0.008))
        x += pitch
    return sp


def popcorn(h=0.42):
    sp = Sprite(0.4, h, 400, lwk=1.0)
    sp.add(P("M 0.06 0.14 L 0.34 0.14 L 0.3 %.3f L 0.1 %.3f Z" % (h, h), "#FFFFFF", 0.012))
    for i in range(4):
        sp.add(P("M %.3f 0.14 L %.3f 0.14 L %.3f %.3f L %.3f %.3f Z" % (0.08 + i * 0.07, 0.115 + i * 0.07, 0.11 + i * 0.05, h, 0.09 + i * 0.05, h), "#E8333E", 0))
    for i in range(9):
        sp.add(C(0.08 + (i % 5) * 0.06, 0.1 + (i // 5) * -0.04, 0.04, "#FFF2B0", 0.008))
    return sp


def soda(h=0.36, col="#2BB3A5"):
    sp = Sprite(0.2, h, 400, lwk=1.0)
    sp.add(P("M 0.03 0.08 L 0.17 0.08 L 0.15 %.3f L 0.05 %.3f Z" % (h, h), col, 0.01))
    sp.add(R(0.02, 0.05, 0.16, 0.04, "#FFFFFF", 0.008) + L(0.11, 0.06, 0.14, -0.0, "#FF5FA2", 0.015))
    return sp


def screen_tex(lines, w=9.2, h=4.0):
    """the movie screen for the reverse shot: our 'trailer' title card"""
    cv = Canvas(w, h, 80, lwk=1.3)
    cv.add(R(0, 0, w, h, "#120A14", 0))
    cv.add(R(0.3, 0.3, w - 0.6, h - 0.6, cv.lin([(0, "#2A1B4F", 1), (0.6, "#7A3E7A", 1), (1, "#F0A36B", 1)]), 0.04))
    from palace import facade                                     # the palace, small, at the bottom of the screen
    fac = facade("night", flowers=False)
    cv.defs += fac.defs
    cv.add('<g transform="translate(%.3f %.3f) scale(0.09)">%s</g>' % (w / 2 - 64 * 0.045, h - 0.22 - 26 * 0.09, "".join(fac.body)))
    cv.add(T(w / 2, 0.8, lines[0], 0.3, "#FFD86B", weight="700"))
    cv.add(T(w / 2, 1.55, lines[1], 0.62, "#FFFFFF", weight="800", stroke=INK, lw=0.04))
    cv.add(T(w / 2, 2.05, lines[2], 0.28, "#FFE1EA", weight="700"))
    return cv


def seat_backs_from_behind(w=14.0, h=1.0, pitch=0.84, x0=-7.0, heads=True, seed=4):
    """reverse view: dark seat backs with the audience's heads in silhouette"""
    sp = Sprite(w, h + 0.5, 150, lwk=1.2)
    rnd = random.Random(seed)
    k0 = math.ceil((x0 - 0.42) / pitch)
    x = 0.42 + k0 * pitch
    while x < x0 + w:
        cx = x - x0
        if heads and rnd.random() < 0.6:
            hr = rnd.uniform(0.2, 0.26)
            sp.add(C(cx, 0.5 - hr * 0.3, hr, rnd.choice(["#1A1214", "#241818", "#2E1F1A"]), 0.015))
        sp.add(P("M %.3f %.3f L %.3f 0.72 Q %.3f 0.52 %.3f 0.52 Q %.3f 0.52 %.3f 0.72 L %.3f %.3f Z" % (
            cx - 0.36, h + 0.5, cx - 0.36, cx - 0.36, cx, cx + 0.36, cx + 0.36, cx + 0.36, h + 0.5), "#4A0E1E", LW2))
        x += pitch
    return sp


# ================================================================================================ boutique
BLUSH = "#F6D6DC"


def boutique_back(w=12.0, h=4.6):
    cv = Canvas(w, h, 110, lwk=1.3)
    cv.add(R(0, 0, w, h, cv.lin([(0, "#F9E3E7", 1), (1, BLUSH, 1)]), 0))
    for i in range(int(w / 0.6)):
        cv.add(L(i * 0.6, 0.6, i * 0.6, h - 0.5, "#EFC9D0", 0.02))
    cv.add(R(0, h - 0.5, w, 0.5, "#FFFFFF", 0.02) + R(0, 0, w, 0.5, "#FFFFFF", 0.02))
    for k in range(3):
        x = w * (k + 0.5) / 3
        cv.add(P("M %.3f %.3f L %.3f 1.6 Q %.3f 0.55 %.3f 0.55 Q %.3f 0.55 %.3f 1.6 L %.3f %.3f Z" % (
            x - 1.15, h - 0.5, x - 1.15, x - 1.15, x, x + 1.15, x + 1.15, x + 1.15, h - 0.5), "#FCEFF2", 0.03))
        cv.add(P("M %.3f %.3f L %.3f 1.6 Q %.3f 0.55 %.3f 0.55 Q %.3f 0.55 %.3f 1.6 L %.3f %.3f" % (
            x - 1.15, h - 0.5, x - 1.15, x - 1.15, x, x + 1.15, x + 1.15, x + 1.15, h - 0.5), "none", 0.08, GOLD))
        cv.add(C(x, 0.85, 0.12, "#FFE29A", 0.015))
    cv.add(R(w / 2 - 2.2, 0.08, 4.4, 0.36, "#FFFFFF", 0.0))
    cv.add(T(w / 2, 0.37, "BRIDAL  STUDIO", 0.3, GOLD_D, weight="700", family="DejaVu Serif"))
    return cv


def boutique_side(length=12.0, h=4.6, seed=2):
    cv = Canvas(length, h, 90, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0, length, h, BLUSH, 0))
    cv.add(R(0, h - 0.5, length, 0.5, "#FFFFFF", 0.02))
    for k in range(int(length / 2.4)):                                 # shelves of folded fabric
        x0 = 0.3 + k * 2.4
        cv.add(R(x0, 0.6, 2.0, 3.4, "#FFFFFF", 0.02, 0.05))
        for j in range(4):
            y = 0.8 + j * 0.8
            cv.add(R(x0, y + 0.55, 2.0, 0.06, GOLD, 0.012))
            xx = x0 + 0.12
            while xx < x0 + 1.8:
                fw = rnd.uniform(0.25, 0.4)
                for q in range(3):
                    cv.add(R(xx, y + 0.42 - q * 0.13, fw, 0.12, rnd.choice(["#C8102E", "#E8467C", "#FFC93C", "#2BB3A5", "#D2E3BE", "#7B5CFF", "#F7B6C8", "#D8B65A"]), 0.012, 0.03))
                xx += fw + 0.06
    return cv


def boutique_floor(w=12.0, d=14.0):
    cv = Canvas(w, d, 70, lwk=1.2)
    cv.add(R(0, 0, w, d, "#F7EFE8", 0))
    for i in range(int(w / 1.0) + 1):
        for j in range(int(d / 1.0) + 1):
            cv.add(R(i, j, 1.0, 1.0, "none", 0.015, ink="#E6D6CB"))
            if (i + j) % 2 == 0:
                cv.add(P(poly([(i + 0.5, j + 0.2), (i + 0.8, j + 0.5), (i + 0.5, j + 0.8), (i + 0.2, j + 0.5)]), "#F6D6DC", 0.012, "#E3B7C0"))
    return cv


def white_ceiling(w=12.0, d=14.0):
    cv = Canvas(w, d, 30, lwk=1.2)
    cv.add(R(0, 0, w, d, "#FBF6F2", 0))
    for j in range(int(d / 2) + 1):
        cv.add(R(0.5, j * 2 + 0.2, w - 1.0, 1.6, "none", 0.04, ink="#EADCD2"))
    return cv


def mannequin(col="#C8102E", border="#E8B64C", h=1.9, blouse=None):
    """dress form wearing a lehenga (headless, on a stand)"""
    sp = Sprite(1.2, h, 240, lwk=1.1)
    cx = 0.6
    blouse = blouse or darker(col, 0.1)
    sp.add(L(cx, 0.08, cx, 0.2, "#3a3540", 0.03) + C(cx, 0.08, 0.04, GOLD, 0.008))
    sp.add(P("M %.3f 0.2 Q %.3f 0.2 %.3f 0.32 L %.3f 0.62 Q %.3f 0.68 %.3f 0.62 L %.3f 0.32 Q %.3f 0.2 %.3f 0.2 Z" % (
        cx - 0.08, cx - 0.22, cx - 0.24, cx - 0.17, cx, cx + 0.17, cx + 0.24, cx + 0.22, cx + 0.08), blouse, LW2))
    sp.add(P("M %.3f 0.62 L %.3f 0.62 L %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx - 0.16, cx + 0.16, cx + 0.5, h - 0.12, cx, h - 0.04, cx - 0.5, h - 0.12), col, LW2))
    sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (
        cx - 0.47, h - 0.24, cx, h - 0.16, cx + 0.47, h - 0.24, cx + 0.5, h - 0.12, cx, h - 0.04, cx - 0.5, h - 0.12), border, 0.012))
    rnd = random.Random(hash(col) % 100)
    for i in range(22):
        y = rnd.uniform(0.7, h - 0.3)
        k = (y - 0.62) / (h - 0.74)
        x = cx + rnd.uniform(-1, 1) * (0.16 + 0.32 * k)
        sp.add(C(x, y, 0.018, border, 0))
    sp.add(P("M %.3f 0.24 Q %.3f 0.6 %.3f 1.2" % (cx + 0.2, cx + 0.4, cx + 0.36), "none", 0.06, lighter(border, 0.3)))   # dupatta
    sp.add(R(cx - 0.22, h - 0.04, 0.44, 0.04, "#3a3540", 0.01))
    return sp


def clothes_rack(w=2.2, h=1.9, seed=1):
    sp = Sprite(w, h, 200, lwk=1.1)
    rnd = random.Random(seed)
    sp.add(L(0.1, 0.25, 0.1, h, GOLD_D, 0.04) + L(w - 0.1, 0.25, w - 0.1, h, GOLD_D, 0.04) + L(0.05, 0.25, w - 0.05, 0.25, GOLD, 0.04))
    x = 0.25
    while x < w - 0.3:
        col = rnd.choice(["#C8102E", "#E8467C", "#FFC93C", "#2BB3A5", "#D2E3BE", "#7B5CFF", "#F7B6C8", "#D8B65A", "#FFFFFF"])
        gw = rnd.uniform(0.16, 0.24)
        ln = rnd.uniform(0.9, 1.35)
        sp.add(P("M %.3f 0.22 q 0.03 -0.06 0.06 0 L %.3f 0.32 L %.3f %.3f L %.3f %.3f L %.3f 0.32 Z" % (
            x - 0.03, x + gw / 2, x + gw / 2 + 0.05, 0.3 + ln, x - gw / 2 - 0.05, 0.3 + ln, x - gw / 2), col, 0.012))
        sp.add(L(x - gw / 2 - 0.04, 0.3 + ln - 0.05, x + gw / 2 + 0.04, 0.3 + ln - 0.05, GOLD, 0.02))
        x += gw * 0.75
    return sp


def mirror(h=2.2):
    sp = Sprite(1.1, h, 220, lwk=1.1)
    sp.add(P("M 0.08 %.3f L 0.08 0.5 Q 0.08 0.04 0.55 0.04 Q 1.02 0.04 1.02 0.5 L 1.02 %.3f Z" % (h, h), GOLD, LW2))
    sp.add(P("M 0.16 %.3f L 0.16 0.52 Q 0.16 0.12 0.55 0.12 Q 0.94 0.12 0.94 0.52 L 0.94 %.3f Z" % (h - 0.06, h - 0.06), "#DDEAF6", 0.012))
    sp.add(L(0.3, 0.8, 0.6, 0.45, "#FFFFFF", 0.06) + L(0.35, 1.2, 0.75, 0.75, "#FFFFFF", 0.04))
    return sp


def pouf_sofa(w=2.2, h=0.9, col="#E89AB0"):
    sp = Sprite(w, h, 220, lwk=1.1)
    sp.add(P("M 0.1 %.3f L 0.1 0.3 Q 0.1 0.05 0.4 0.05 L %.3f 0.05 Q %.3f 0.05 %.3f 0.3 L %.3f %.3f Z" % (h - 0.1, w - 0.4, w - 0.1, w - 0.1, w - 0.1, h - 0.1), col, LW2))
    sp.add(R(0.0, 0.45, w, 0.3, lighter(col, 0.15), LW2, 0.12))
    for x in (0.2, w - 0.2):
        sp.add(R(x - 0.04, h - 0.12, 0.08, 0.12, GOLD_D, 0.01))
    return sp


def shopping_bags(h=0.5):
    sp = Sprite(0.8, h, 300, lwk=1.0)
    for x, col, hh in ((0.25, "#E8467C", 0.4), (0.52, "#E8B64C", 0.33)):
        sp.add(R(x - 0.13, h - hh, 0.26, hh, col, 0.012, 0.02))
        sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f" % (x - 0.07, h - hh, x, h - hh - 0.12, x + 0.07, h - hh), "none", 0.015, darker(col, 0.3)))
        sp.add(T(x, h - hh / 2 + 0.03, "♥", 0.08, "#FFFFFF", family="DejaVu Sans"))
    return sp
