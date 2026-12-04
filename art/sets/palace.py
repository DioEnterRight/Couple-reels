"""A generic storybook wedding palace - drawn in the chibi style (golden sandstone, cusped arches, jharokhas,
chhatris, domes) - not any real venue. Day and night versions.
Textures: facade, sky, lawn, courtyard, gate, corridor walls, banquet hall, varmala backdrop, mandap floor.
"""
import math
import random

from setkit import (INK, LW, LWS, SAND, C, Canvas, E, G, L, P, R, T, arch_opening, bulbs, chhatri, cornice, cusped_arch_d,
                    darker, dome, drape, flower, garland, jharokha, leaf, lighter, lit_windows_glow, marigold, merlons, mix,
                    poly, rose, sky)

PINKS = ("#F7B6C8", "#FFFFFF", "#F28DB2", "#FFE1EA")


def stone_courses(cv, x0, x1, y0, y1, col, step=0.6, op=0.25):
    s = []
    y = y1 - step
    while y > y0:
        s.append('<path d="M %.3f %.3f L %.3f %.3f" stroke="%s" stroke-width="0.03" opacity="%.2f"/>' % (x0, y, x1, y, col, op))
        y -= step
    return "".join(s)


def wing(cv, x0, x1, base, tod, floors=2, roof_chhatris=True, garlands=False, seed=1):
    face, mid, shade, rec, mar = SAND[tod]
    night = tod == "night"
    H1, H2 = 4.6, 4.8
    top = base - H1 - H2 - 0.6
    s = [R(x0, top, x1 - x0, base - top, face, LW)]
    s.append(stone_courses(cv, x0, x1, top, base, darker(face, 0.2)))
    s.append(R(x0, base - 0.7, x1 - x0, 0.7, mid, LW))                                    # plinth
    n = max(1, int((x1 - x0) / 3.0))
    step = (x1 - x0) / n
    glows = []
    for i in range(n):
        cx = x0 + (i + 0.5) * step
        s.append(arch_opening(cx, base - 0.7, step * 0.68, 3.5, tod, glow=night and i % 2 == 0))
        if night and i % 2 == 0:
            glows.append((cx, base - 2.4))
    s.append(cornice(x0 - 0.2, x1 + 0.2, base - H1 - 0.35, 0.35, tod))
    for i in range(n):
        cx = x0 + (i + 0.5) * step
        if i % 2 == 0:
            s.append(jharokha(cx, base - H1 - 0.5, step * 0.62, 2.9, tod, glow=night))
            if night:
                glows.append((cx, base - H1 - 2.0))
        else:
            s.append(arch_opening(cx, base - H1 - 0.6, step * 0.42, 2.4, tod, glow=night and i % 4 == 1))
    s.append(cornice(x0 - 0.25, x1 + 0.25, top, 0.4, tod))
    s.append(merlons(x0, x1, top, 0.55, mar))
    if roof_chhatris:
        for cx in (x0 + 1.6, x1 - 1.6):
            s.append(chhatri(cx, top, 2.6, tod))
    s.append('<rect x="%.3f" y="%.3f" width="%.3f" height="%.3f" fill="%s"/>' % (
        x0, base - H1 - 0.05, x1 - x0, 0.8, cv.lin([(0, "#000000", 0.18), (1, "#000000", 0)])))      # shadow under cornice
    if night:
        s.append(lit_windows_glow(cv, glows, 1.6))
        s.append(bulbs(x0, base - H1 - 0.05, x1, base - H1 - 0.05, 0.35, int((x1 - x0) / 0.5), r=0.07))
        s.append(bulbs(x0, top + 0.4, x1, top + 0.4, 0.3, int((x1 - x0) / 0.5), r=0.07))
    if garlands:
        for i in range(n):
            a = x0 + i * step
            s.append(garland(a, base - H1 - 0.05, a + step, base - H1 - 0.05, 0.6, 0.11, tassel=0.0, rose_col="#F28DB2"))
    return "".join(s)


def tower(cv, x, base, w, h, tod):
    face, mid, shade, rec, mar = SAND[tod]
    s = [R(x - w / 2, base - h, w, h, mid, LW), stone_courses(cv, x - w / 2, x + w / 2, base - h, base, darker(mid, 0.2))]
    for k in range(3):
        s.append(jharokha(x, base - 2.0 - k * 4.4, w * 0.62, 2.4, tod, glow=tod == "night"))
    s.append(cornice(x - w / 2 - 0.2, x + w / 2 + 0.2, base - h, 0.4, tod))
    s.append(chhatri(x, base - h, w * 0.95, tod))
    return "".join(s)


def central(cv, x, base, w, tod, flowers=True):
    face, mid, shade, rec, mar = SAND[tod]
    night = tod == "night"
    h = 15.0
    top = base - h
    s = [R(x - w / 2, top, w, h, face, LW), stone_courses(cv, x - w / 2, x + w / 2, top, base, darker(face, 0.2))]
    s.append(R(x - w / 2, base - 0.8, w, 0.8, mid, LW))
    # great arch (pishtaq) with a frame
    s.append(R(x - 4.2, base - 11.2, 8.4, 11.2, mar, LW))
    s.append(R(x - 3.8, base - 10.8, 7.6, 10.8, mid, LW))
    s.append(arch_opening(x, base, 5.8, 9.4, tod, glow=night))
    for k in (-1, 1):
        for j in range(2):
            s.append(jharokha(x + k * (w / 2 - 2.6), base - 1.2 - j * 5.0, 2.6, 2.8, tod, glow=night))
    s.append(cornice(x - w / 2 - 0.3, x + w / 2 + 0.3, top, 0.5, tod))
    s.append(merlons(x - w / 2, x + w / 2, top, 0.6, mar))
    # drum + great dome + flanking domes + corner chhatris
    s.append(R(x - 3.6, top - 1.8, 7.2, 1.8, mid, LW))
    for k in range(-2, 3):
        s.append(arch_opening(x + k * 1.35, top, 0.7, 1.3, tod, trim=False, glow=night))
    s.append(dome(x, top - 1.8, 7.6, 6.4, face))
    for k in (-1, 1):
        s.append(R(x + k * 6.2 - 1.6, top - 1.2, 3.2, 1.2, mid, LW))
        s.append(dome(x + k * 6.2, top - 1.2, 3.2, 2.9, face))
        s.append(chhatri(x + k * (w / 2 - 0.8), top, 2.2, tod))
    if flowers:                                                                   # wedding garlands on the great arch
        s.append(garland(x - 3.4, base - 9.8, x + 3.4, base - 9.8, 1.4, 0.16, rose_col="#F28DB2"))
        for k in (-1, 1):
            for j in range(9):
                yy = base - 0.6 - j * 1.05
                s.append(rose(x + k * 3.25, yy, 0.26, PINKS[j % 4]))
                s.append(leaf(x + k * 3.25 + k * 0.2, yy + 0.25, 0.35, 90 - k * 40))
    if night:
        s.append(lit_windows_glow(cv, [(x, base - 4.5)], 3.6, "#FFC861", 0.55))
        s.append(bulbs(x - w / 2, top + 0.5, x + w / 2, top + 0.5, 0.6, int(w / 0.5), r=0.08))
        for k in (-1, 1):
            s.append(bulbs(x, top - 8.0, x + k * w / 2, top + 0.4, 1.0, 30, r=0.08))
    return "".join(s)


def facade(tod, flowers=True):
    """64 m x 26 m elevation, base at the bottom edge"""
    cv = Canvas(64, 26, 40, lwk=2.2)
    base = 26
    cv.add(wing(cv, 3, 22, base, tod, garlands=flowers, seed=1))
    cv.add(wing(cv, 42, 61, base, tod, garlands=flowers, seed=2))
    cv.add(tower(cv, 2.2, base, 4.4, 16.0, tod))
    cv.add(tower(cv, 61.8, base, 4.4, 16.0, tod))
    cv.add(central(cv, 32, base, 20.0, tod, flowers))
    if tod == "night":                                       # cool moonlight from above, warm uplight from below
        cv.add(R(0, 0, 64, 14, cv.lin([(0, "#3A3F7A", 0.28), (1, "#3A3F7A", 0.0)]), 0))
        cv.add(R(0, 14, 64, 12, cv.lin([(0, "#FFB861", 0), (1, "#FFB861", 0.26)]), 0))
    else:
        cv.add(R(0, 0, 64, 26, cv.lin([(0, "#BFE4F7", 0.10), (1, "#BFE4F7", 0.0)]), 0))   # a breath of haze
    return cv


def sky_tex(tod):
    cv = Canvas(260, 110, 8)
    sky(cv, tod, seed=4)
    return cv


# ---------------------------------------------------------------------------------------------- floors
def lawn(tod, w=60.0, d=60.0, seed=5):
    """grass with mowing stripes, clover dots and little flowers; texture top = far"""
    cv = Canvas(w, d, 40)
    rnd = random.Random(seed)
    g1, g2 = ("#7CC35B", "#6DB24E") if tod == "day" else ("#3E7F4A", "#356F42")
    cv.add(R(0, 0, w, d, g1, 0))
    for i in range(0, int(w / 3) + 1, 2):
        cv.add(R(i * 3, 0, 3, d, g2, 0, extra='opacity="0.55"'))
    for i in range(60):                                                     # soft darker / lighter patches
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, d), rnd.uniform(1.0, 3.0)
        cv.add(E(x, y, r * 1.4, r, darker(g1, 0.12) if i % 2 else lighter(g1, 0.08), 0, extra='opacity="0.35"'))
    for i in range(2600):
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        c = darker(g1, rnd.uniform(0.08, 0.22))
        cv.add('<path d="M %.3f %.3f l -0.03 -0.12 M %.3f %.3f l 0.0 -0.15 M %.3f %.3f l 0.04 -0.11" stroke="%s" stroke-width="0.025" stroke-linecap="round"/>'
               % (x - 0.04, y, x, y, x + 0.04, y, c))
    for i in range(40):                                                     # little flower clusters
        cx_, cy_ = rnd.uniform(0, w), rnd.uniform(0, d)
        for j in range(7):
            col = rnd.choice(["#FFFFFF", "#FFE066", "#FFB3C7"]) if tod == "day" else rnd.choice(["#D9E8D0", "#C9C27A"])
            cv.add(flower(cx_ + rnd.uniform(-0.4, 0.4), cy_ + rnd.uniform(-0.3, 0.3), 0.09, col, "#FFC93C", 5, rnd.uniform(0, 6), lw=0.01))
    for i in range(380):
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        col = rnd.choice(["#FFFFFF", "#FFE066", "#FFB3C7"]) if tod == "day" else rnd.choice(["#D9E8D0", "#C9C27A"])
        cv.add(flower(x, y, 0.07, col, "#FFC93C", 5, rnd.uniform(0, 6), lw=0.008))
    return cv


def courtyard(tod, w=50.0, d=46.0, tile=1.6):
    """sandstone flags with marble inlay stars; texture top = far"""
    face, mid, shade, rec, mar = SAND[tod]
    base = mix(face, "#E9D2B0", 0.35) if tod == "day" else mix(face, "#5A5878", 0.25)
    cv = Canvas(w, d, 40)
    cv.add(R(0, 0, w, d, base, 0))
    for i in range(int(w / tile) + 1):
        for j in range(int(d / tile) + 1):
            x, y = i * tile, j * tile
            if (i + j) % 2:
                cv.add(R(x, y, tile, tile, darker(base, 0.06), 0))
            cv.add(R(x, y, tile, tile, "none", 0.025, ink=darker(base, 0.25)))
            if (i % 3 == 1) and (j % 3 == 1):
                cx, cy = x + tile / 2, y + tile / 2
                cv.add(P(poly([(cx, cy - 0.55), (cx + 0.16, cy - 0.16), (cx + 0.55, cy), (cx + 0.16, cy + 0.16), (cx, cy + 0.55), (cx - 0.16, cy + 0.16), (cx - 0.55, cy), (cx - 0.16, cy - 0.16)]),
                         mar, 0.02, darker(base, 0.3)))
    return cv


def marble(tod, w=24.0, d=30.0, tile=1.2, base="#F4ECE0", inlay="#D8B65A"):
    cv = Canvas(w, d, 64)
    cv.add(R(0, 0, w, d, base, 0))
    rnd = random.Random(9)
    for i in range(int(w / tile) + 1):
        for j in range(int(d / tile) + 1):
            x, y = i * tile, j * tile
            cv.add(R(x, y, tile, tile, darker(base, rnd.uniform(0.0, 0.05)), 0))
            cv.add(R(x, y, tile, tile, "none", 0.02, ink=darker(base, 0.16)))
            if (i + j) % 2 == 0:
                cx, cy = x + tile / 2, y + tile / 2
                cv.add(P(poly([(cx, cy - 0.3), (cx + 0.3, cy), (cx, cy + 0.3), (cx - 0.3, cy)]), "none", 0.03, inlay))
    for k in range(40):                                                     # veins
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        cv.add('<path d="M %.3f %.3f q %.3f %.3f %.3f %.3f" stroke="%s" stroke-width="0.02" fill="none" opacity="0.35"/>' % (
            x, y, rnd.uniform(-0.6, 0.6), rnd.uniform(-0.4, 0.4), rnd.uniform(-1.2, 1.2), rnd.uniform(-0.6, 0.6), darker(base, 0.25)))
    return cv


def carpet_runner(w, d, col="#C8102E", border="#E8B64C", petals=True, seed=2):
    cv = Canvas(w, d, 60)
    rnd = random.Random(seed)
    cv.add(R(0, 0, w, d, col, 0))
    cv.add(R(0.12, -0.1, w - 0.24, d + 0.2, "none", 0.08, ink=border))
    if petals:
        for i in range(int(w * d * 14)):
            x, y = rnd.uniform(0, w), rnd.uniform(0, d)
            c = rnd.choice(["#F28DB2", "#FFFFFF", "#F39C1F", "#FFC93C"])
            cv.add('<ellipse cx="%.3f" cy="%.3f" rx="0.05" ry="0.03" transform="rotate(%d %.3f %.3f)" fill="%s"/>' % (x, y, rnd.randint(0, 180), x, y, c))
    return cv


# ---------------------------------------------------------------------------------------------- gate, corridor, hall
def gate(tod):
    """14 m x 13 m gateway with a see-through arch (transparent opening) dressed in roses and marigolds"""
    face, mid, shade, rec, mar = SAND[tod]
    night = tod == "night"
    cv = Canvas(16, 13, 110, lwk=1.4)
    base = 13
    s = [R(0, base - 10.5, 16, 10.5, face, LW), stone_courses(cv, 0, 16, base - 10.5, base, darker(face, 0.2))]
    s.append(R(0, base - 0.6, 16, 0.6, mid, LW))
    s.append(R(4.2, base - 9.6, 7.6, 9.6, mar, LW))
    s.append(R(4.6, base - 9.2, 6.8, 9.2, mid, LW))
    for k in (-1, 1):
        s.append(jharokha(8 + k * 5.6, base - 4.2, 2.4, 2.6, tod, glow=night))
        s.append(arch_opening(8 + k * 5.6, base - 0.6, 1.6, 2.8, tod, glow=night))
    s.append(cornice(-0.2, 16.2, base - 10.5, 0.5, tod))
    s.append(merlons(0, 16, base - 10.5, 0.55, mar))
    s.append(dome(8, base - 10.5, 3.6, 2.4, face))
    for k in (-1, 1):
        s.append(chhatri(8 + k * 6.2, base - 10.5, 2.4, tod))
    cv.add("".join(s))
    hole = cusped_arch_d(8, base, 5.2, 8.4)
    cv.add(P(cusped_arch_d(8, base, 5.6, 8.7), mar, LW))
    i = "gm"
    cv.d('<mask id="%s"><rect x="0" y="0" width="16" height="13" fill="white"/><path d="%s" fill="black"/></mask>' % (i, hole))
    cv.body = ['<g mask="url(#%s)">%s</g>' % (i, "".join(cv.body))]
    cv.add(P(hole, "none", LW))
    # floral frame: roses up both sides and over the top, marigold strings and bells
    for k in (-1, 1):
        for j in range(13):
            yy = base - 0.3 - j * 0.62
            cv.add(rose(8 + k * 2.85, yy, 0.27, PINKS[j % 4]))
            cv.add(leaf(8 + k * 3.1, yy + 0.2, 0.32, 90 - k * 50))
    for j in range(11):
        a = math.pi * (j + 0.5) / 11
        cv.add(rose(8 - math.cos(a) * 2.9, base - 8.0 - math.sin(a) * 0.95, 0.3, PINKS[j % 4]))
    for k in range(5):
        x = 6.0 + k * 1.0
        cv.add(garland(x, base - 8.4, x, base - 5.6 - (k % 2) * 0.6, 0.0, 0.09))
    cv.add(garland(0.3, base - 9.9, 15.7, base - 9.9, 1.2, 0.13, tassel=0.6, rose_col="#F28DB2"))
    if night:
        cv.add(bulbs(0.3, base - 10.2, 15.7, base - 10.2, 0.7, 50, r=0.06))
        cv.add(lit_windows_glow(cv, [(2.4, base - 2.0), (13.6, base - 2.0)], 1.2))
    return cv


def courtyard_beyond(tod):
    """what you see THROUGH the gate: a lit courtyard, fountain and the palace far behind"""
    cv = Canvas(12, 9, 70, lwk=1.6)
    face, mid, shade, rec, mar = SAND[tod]
    sk = Canvas(12, 9, 70)
    sky(cv, tod, seed=8, clouds=True, moon=False)
    cv.add(R(0, 4.0, 12, 5.0, mid, LW))
    for i in range(4):
        cv.add(arch_opening(1.5 + i * 3, 9, 1.8, 3.4, tod, glow=tod == "night"))
    cv.add(dome(6, 4.0, 3.0, 2.2, face))
    cv.add(R(0, 8.2, 12, 0.8, mix(face, "#E9D2B0", 0.35), 0))
    return cv


def corridor_wall(tod, length=26.0, h=6.0, side="l"):
    """arcade wall seen from inside the corridor: pillars + cusped arches open to the garden (transparent)"""
    face, mid, shade, rec, mar = SAND[tod]
    night = tod == "night"
    cv = Canvas(length, h, 70, lwk=1.4)
    s = [R(0, 0, length, h, face, LW)]
    n = int(length / 3.2)
    holes = []
    for i in range(n):
        cx = (i + 0.5) * length / n
        holes.append(cusped_arch_d(cx, h - 0.35, 2.3, 4.2))
    s.append(R(0, h - 0.35, length, 0.35, mid, LW))
    s.append(cornice(0, length, 0.25, 0.32, tod))
    cv.add("".join(s))
    i = "cm" + side
    cv.d('<mask id="%s"><rect x="0" y="0" width="%s" height="%s" fill="white"/>%s</mask>' % (i, length, h, "".join('<path d="%s" fill="black"/>' % d for d in holes)))
    cv.body = ['<g mask="url(#%s)">%s</g>' % (i, "".join(cv.body))]
    for k, d in enumerate(holes):
        cx = (k + 0.5) * length / n
        cv.add(P(cusped_arch_d(cx, h - 0.35, 2.5, 4.35), "none", 0.16, mar))
        cv.add(P(d, "none", LW))
        cv.add(garland(cx - 1.25, 1.4, cx + 1.25, 1.4, 0.55, 0.075, rose_col="#F28DB2"))
        if night:
            cv.add(C(cx + length / n / 2, 1.7, 0.16, "#FFE29A", 0.02))
    return cv


def corridor_floor(tod, w=4.6, d=28.0):
    face, mid, shade, rec, mar = SAND[tod]
    cv = Canvas(w, d, 90)
    base = mix(face, "#F3E4CC", 0.5)
    cv.add(R(0, 0, w, d, base, 0))
    cv.add(R(0.5, 0, w - 1.0, d, "none", 0.06, ink=darker(base, 0.25)))
    for j in range(int(d / 1.15)):
        cy = 0.6 + j * 1.15
        cv.add(P(poly([(w / 2, cy - 0.42), (w / 2 + 0.7, cy), (w / 2, cy + 0.42), (w / 2 - 0.7, cy)]), mar, 0.025, darker(base, 0.3)))
        cv.add(flower(w / 2, cy, 0.2, "#D8B65A", "#B5462F", 8, 0, 0.012))
        cv.add(L(0.5, j * 1.15, w - 0.5, j * 1.15, darker(base, 0.18), 0.02))
    return cv


def corridor_ceiling(tod, w=4.6, d=28.0):
    face, mid, shade, rec, mar = SAND[tod]
    cv = Canvas(w, d, 50)
    cv.add(R(0, 0, w, d, darker(face, 0.12), 0))
    for j in range(int(d / 3.2) + 1):
        y = j * 3.2
        cv.add(R(0, y - 0.25, w, 0.5, mid, 0.02))
        cv.add(flower(w / 2, y + 1.6, 0.55, mar, "#D8B65A", 8, 0, 0.02))
    return cv


def outside_garden(tod, w=40, h=8):
    cv = Canvas(w, h, 30)
    sky(cv, tod, seed=11, moon=False)
    rnd = random.Random(4)
    g = "#5FA35A" if tod == "day" else "#2F5E3E"
    for i in range(30):
        x = rnd.uniform(0, w)
        r = rnd.uniform(0.9, 1.6)
        cv.add(C(x, h - 2.2 - r * 0.4, r, g, 0.05))
        cv.add(C(x - r * 0.3, h - 2.4 - r * 0.6, r * 0.45, lighter(g, 0.2), 0))
    cv.add(R(0, h - 2.0, w, 2.0, darker(g, 0.1), 0))
    return cv


# ---------------------------------------------------------------------------------------------- banquet hall
IVORY, IVORY2, GILT = "#FBF4E6", "#EFE2C8", "#D8B65A"


def hall_back(tod, w=18.0, h=7.5, retro=False):
    """ivory hall wall: three tall cusped windows with jaali, gilded pilasters, sconces"""
    cv = Canvas(w, h, 90, lwk=1.4)
    wall = IVORY if not retro else "#3A2340"
    cv.add(R(0, 0, w, h, cv.lin([(0, darker(wall, 0.06), 1), (1, wall, 1)]), 0))
    cv.add(R(0, h - 0.5, w, 0.5, darker(wall, 0.1), 0.02))
    cv.add(R(0, 0.0, w, 0.7, GILT if not retro else "#B9862C", 0.02))
    cv.add(R(0, 0.7, w, 0.12, darker(GILT, 0.2), 0.0))
    night_sky = cv.lin([(0, "#1B1F4F", 1), (1, "#4A3C78", 1)])
    for k in range(5):
        x = w * (k + 0.5) / 5
        if k % 2 == 0:
            cv.add(P(cusped_arch_d(x, h - 0.5, 2.6, 5.4), GILT, 0.03))
            cv.add(P(cusped_arch_d(x, h - 0.6, 2.3, 5.1), night_sky if tod == "night" else cv.lin([(0, "#BFE4F7", 1), (1, "#FFFFFF", 1)]), 0.02))
            for i in range(5):                                         # jaali grid
                yy = h - 0.6 - (i + 1) * 0.85
                cv.add(L(x - 1.15, yy, x + 1.15, yy, GILT, 0.02))
            for i in range(-2, 3):
                cv.add(L(x + i * 0.45, h - 0.6, x + i * 0.45, h - 4.6, GILT, 0.02))
            if tod == "night":
                for i in range(8):
                    cv.add(C(x - 0.9 + (i * 0.37) % 1.8, h - 4.5 + (i * 0.71) % 3.5, 0.03, "#FFF6D6", 0))
        else:
            cv.add(R(x - 0.9, h - 5.6, 1.8, 5.1, darker(wall, 0.04), 0.02))
            cv.add(P(cusped_arch_d(x, h - 0.6, 1.4, 4.6), cv.lin([(0, "#E9F2FF", 1), (1, "#C8D6EE", 1)]), 0.02))   # mirror niche
            cv.add(L(x - 0.4, h - 3.8, x + 0.1, h - 4.3, "#FFFFFF", 0.05) + L(x - 0.2, h - 3.2, x + 0.3, h - 3.7, "#FFFFFF", 0.03))
        px = w * k / 5
        cv.add(R(px - 0.22, 0.8, 0.44, h - 1.3, darker(wall, 0.03), 0.02))
        cv.add(R(px - 0.32, 0.8, 0.64, 0.3, GILT, 0.02))
        cv.add(C(px, 2.6, 0.12, "#FFE29A", 0.015))
    return cv


def hall_side(tod, length=24.0, h=7.5, retro=False):
    cv = Canvas(length, h, 70, lwk=1.4)
    wall = IVORY if not retro else "#3A2340"
    cv.add(R(0, 0, length, h, cv.lin([(0, darker(wall, 0.08), 1), (1, darker(wall, 0.02), 1)]), 0))
    cv.add(R(0, 0, length, 0.7, GILT if not retro else "#B9862C", 0.02))
    cv.add(R(0, h - 0.5, length, 0.5, darker(wall, 0.12), 0.02))
    n = int(length / 3)
    for k in range(n):
        x = (k + 0.5) * length / n
        cv.add(P(cusped_arch_d(x, h - 0.5, 1.8, 4.6), GILT, 0.03))
        cv.add(P(cusped_arch_d(x, h - 0.6, 1.55, 4.3), cv.lin([(0, "#E9F2FF", 1), (1, "#BFD0EA", 1)]) if not retro else "#5B3A66", 0.02))
        cv.add(C(x + length / n / 2, 2.4, 0.12, "#FFE29A", 0.015))
    return cv


def ceiling_tex(tod, w=18.0, d=24.0, retro=False):
    cv = Canvas(w, d, 40, lwk=1.4)
    base = "#F3E7CF" if not retro else "#2A1A30"
    cv.add(R(0, 0, w, d, base, 0))
    for i in range(int(w / 3) + 1):
        for j in range(int(d / 3) + 1):
            cv.add(R(i * 3 + 0.1, j * 3 + 0.1, 2.8, 2.8, "none", 0.06, ink=GILT))
            cv.add(flower(i * 3 + 1.5, j * 3 + 1.5, 0.6, darker(base, 0.06), GILT, 8, 0, 0.03))
    return cv


def dance_floor(w=8.0, d=8.0, tile=1.0):
    cv = Canvas(w, d, 60, lwk=1.2)
    cols = ("#FF5FA2", "#FFD86B", "#8F6BFF", "#5FE0D2", "#FFFFFF")
    for i in range(int(w / tile)):
        for j in range(int(d / tile)):
            c = cols[(i * 2 + j * 3) % len(cols)]
            cv.add(R(i * tile + 0.04, j * tile + 0.04, tile - 0.08, tile - 0.08, cv.rad([(0, lighter(c, 0.5), 1), (1, c, 1)]), 0.02, 0.06))
    cv.add(R(0, 0, w, d, "none", 0.1, ink="#D8B65A"))
    return cv


# ---------------------------------------------------------------------------------------------- mandap & stage floors
def rangoli_floor(tod, w=14.0, d=14.0):
    cv = Canvas(w, d, 70, lwk=1.2)
    cv.add(R(0, 0, w, d, "#F7EEDD" if tod == "day" else "#EBD9BD", 0))
    for i in range(int(w / 1.4) + 1):
        for j in range(int(d / 1.4) + 1):
            cv.add(R(i * 1.4, j * 1.4, 1.4, 1.4, "none", 0.02, ink="#D9C39C"))
    cx, cy = w / 2, d / 2
    rings = (("#C8102E", 2.6, 16), ("#FFC93C", 2.1, 12), ("#F28DB2", 1.6, 10), ("#2BB3A5", 1.1, 8), ("#FF7A3D", 0.6, 6))
    cv.add(C(cx, cy, 2.9, "#FFF6E6", 0.03))
    for col, r, n in rings:
        for k in range(n):
            a = k * 2 * math.pi / n
            x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
            cv.add('<ellipse cx="%.3f" cy="%.3f" rx="%.3f" ry="%.3f" transform="rotate(%.1f %.3f %.3f)" fill="%s" stroke="%s" stroke-width="0.02"/>' % (
                x, y, r * 0.32, r * 0.14, math.degrees(a), x, y, col, INK))
        cv.add(C(cx, cy, r - r * 0.2, "none", 0.03, ink=col))
    cv.add(flower(cx, cy, 0.45, "#FFC93C", "#C8102E", 8))
    return cv


def stage_floor(w=10.0, d=7.0, col="#FFFFFF", trim="#D9B65C"):
    cv = Canvas(w, d, 70, lwk=1.2)
    cv.add(R(0, 0, w, d, col, 0))
    rnd = random.Random(7)
    for i in range(int(w * d * 6)):
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        cv.add('<ellipse cx="%.3f" cy="%.3f" rx="0.05" ry="0.03" transform="rotate(%d %.3f %.3f)" fill="%s"/>' % (
            x, y, rnd.randint(0, 180), x, y, rnd.choice(["#F7B6C8", "#F28DB2", "#FFE1EA", "#D2E3BE"])))
    cv.add(R(0.1, 0.1, w - 0.2, d - 0.2, "none", 0.08, ink=trim))
    return cv


def chalk_court(w=12.0, d=12.0):
    """E1 games night: chalk lines of a playing field painted on the lawn around the couple"""
    cv = Canvas(w, d, 60, lwk=1.0)
    col = "#F4F6FF"
    st = 'stroke="%s" stroke-width="0.09" fill="none" opacity="0.85"' % col
    cv.add('<circle cx="%.2f" cy="%.2f" r="2.4" %s/>' % (w / 2, d / 2, st))
    cv.add('<path d="M 0.2 %.2f L %.2f %.2f" %s/>' % (d / 2, w - 0.2, d / 2, st))
    cv.add('<rect x="0.2" y="0.2" width="%.2f" height="%.2f" %s/>' % (w - 0.4, d - 0.4, st))
    cv.add('<circle cx="%.2f" cy="%.2f" r="0.18" fill="%s" opacity="0.85"/>' % (w / 2, d / 2, col))
    cv.add(T(w / 2, 1.6, "TEAM BRIDE", 0.7, "#B7A3D9", stroke=col, lw=0.05, extra='opacity="0.9"'))
    cv.add(T(w / 2, d - 0.9, "TEAM GROOM", 0.7, "#FF7A3D", stroke=col, lw=0.05, extra='opacity="0.9"'))
    return cv


def dhurrie(w=3.0, d=2.0, cols=("#E8467C", "#FFC93C", "#2BB3A5", "#7B5CFF"), seed=1):
    """E2: a striped cotton rug on the lawn"""
    cv = Canvas(w, d, 80, lwk=1.0)
    n = 10
    for i in range(n):
        cv.add(R(i * w / n, 0, w / n + 0.01, d, cols[(i + seed) % len(cols)], 0))
    cv.add(R(0.05, 0.05, w - 0.1, d - 0.1, "none", 0.04, ink="#FFFFFF"))
    for i in range(int(w / 0.12)):
        cv.add(L(i * 0.12 + 0.05, 0, i * 0.12 + 0.05, -0.0001 + 0.12, "#FFFFFF", 0.02))
    return cv
