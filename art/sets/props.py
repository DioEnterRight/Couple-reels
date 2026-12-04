"""Props (sprites) in the chibi style. Each returns a Sprite canvas in metres (base on the bottom edge, centred).
Original designs, no brands, no animals or animal motifs (no leather, nothing animal-shaped)."""
import math
import random

from setkit import (INK, LWS, SAND, C, E, G, L, P, R, Sprite, T, arch_opening, bulbs, bunting, catenary, chhatri, cloud,
                    darker, dome, drape, flower, garland, leaf, lighter, marigold, mix, poly, rose, smooth)

GOLD, GOLD_D = "#E8B64C", "#B9862C"
PINKS = ("#F7B6C8", "#FFFFFF", "#F28DB2", "#FFE1EA")
LW2 = 0.02


# ------------------------------------------------------------------------------------------------ palace & garden
def lamp_post(tod="night", h=3.2):
    sp = Sprite(0.9, h, 200, lwk=1.2)
    cx = 0.45
    s = [R(cx - 0.2, h - 0.25, 0.4, 0.25, "#3a3540", LW2, 0.04), R(cx - 0.05, 0.9, 0.1, h - 1.1, "#3a3540", LW2, 0.03)]
    for k in (-1, 1):
        s.append(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f" % (cx, 1.25, cx + k * 0.28, 1.15, cx + k * 0.3, 0.95), "none", 0.05, "#3a3540"))
    lit = "#FFD77A" if tod == "night" else "#FFF4D6"
    # lantern: chhatri-like cap, glass body, base
    s.append(P(poly([(cx - 0.24, 0.92), (cx + 0.24, 0.92), (cx + 0.18, 0.4), (cx - 0.18, 0.4)]), lit, LW2))
    for k in (-0.1, 0.0, 0.1):
        s.append(L(cx + k, 0.42, cx + k * 1.25, 0.9, GOLD_D, 0.015))
    s.append(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx - 0.3, 0.42, cx, 0.02, cx + 0.3, 0.42), GOLD, LW2))
    s.append(C(cx, 0.06, 0.04, GOLD, LW2))
    s.append(R(cx - 0.26, 0.9, 0.52, 0.07, GOLD, LW2, 0.02))
    sp.add("".join(s))
    return sp


def topiary(h=1.6, col="#5FA35A"):
    sp = Sprite(1.0, h, 220, lwk=1.2)
    cx = 0.5
    sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (cx - 0.32, h - 0.55, cx + 0.32, h - 0.55, cx + 0.22, h, cx - 0.22, h), "#D98E5A", LW2))
    sp.add(R(cx - 0.38, h - 0.62, 0.76, 0.1, "#E6A56E", LW2, 0.03))
    sp.add(L(cx, h - 0.6, cx, h - 0.9, "#7a5a3a", 0.05))
    sp.add(C(cx, h - 1.12 + 0.0, 0.36, col, LW2) + C(cx - 0.12, h - 1.22, 0.12, lighter(col, 0.25), 0))
    for i in range(7):
        a = i * 0.9
        sp.add(C(cx + math.cos(a) * 0.22, h - 1.12 + math.sin(a) * 0.22, 0.03, "#FFFFFF", 0.006))
    return sp


def flower_urn(h=1.4, cols=PINKS, seed=1):
    sp = Sprite(1.3, h, 220, lwk=1.2)
    cx = 0.65
    rnd = random.Random(seed)
    sp.add(R(cx - 0.24, h - 0.12, 0.48, 0.12, "#F3E4CC", LW2, 0.03))
    sp.add(P("M %.3f %.3f C %.3f %.3f %.3f %.3f %.3f %.3f L %.3f %.3f C %.3f %.3f %.3f %.3f %.3f %.3f Z" % (
        cx - 0.1, h - 0.12, cx - 0.12, h - 0.4, cx - 0.42, h - 0.45, cx - 0.4, h - 0.75, cx + 0.4, h - 0.75, cx + 0.42, h - 0.45, cx + 0.12, h - 0.4, cx + 0.1, h - 0.12), GOLD, LW2))
    sp.add(E(cx, h - 0.76, 0.42, 0.06, GOLD_D, LW2))
    for i in range(26):
        a = rnd.uniform(math.pi, 2 * math.pi)
        r = rnd.uniform(0.05, 0.5)
        x, y = cx + math.cos(a) * r * 1.1, h - 0.85 + math.sin(a) * r * 0.9
        if rnd.random() < 0.35:
            sp.add(leaf(x, y, 0.18, rnd.uniform(0, 360)))
        sp.add(rose(x, y, rnd.uniform(0.07, 0.11), rnd.choice(cols)))
    return sp


def floral_hoop(h=2.4, cols=("#F28DB2", "#FFFFFF", "#F39C1F", "#FFC93C")):
    sp = Sprite(1.8, h, 200, lwk=1.2)
    cx, cy, r = 0.9, 0.95, 0.75
    sp.add(L(cx - 0.45, h, cx - 0.1, cy + 0.5, GOLD_D, 0.04) + L(cx + 0.45, h, cx + 0.1, cy + 0.5, GOLD_D, 0.04))
    sp.add(C(cx, cy, r, "none", 0.05, GOLD))
    n = 34
    for i in range(n):
        a = i * 2 * math.pi / n
        x, y = cx + math.cos(a) * r, cy + math.sin(a) * r
        if i % 3 == 0:
            sp.add(leaf(x, y, 0.16, math.degrees(a) + 60))
        if 0.6 < (a % (2 * math.pi)) < 2.6 or i % 2 == 0:
            sp.add(rose(x, y, 0.1, cols[i % len(cols)]) if i % 2 else marigold(x, y, 0.08, cols[(i + 1) % len(cols)]))
    return sp


def drape_canopy(w=14.0, h=2.2, cols=("#F6C1D4", "#BFE6D8", "#FFE7A8", "#D9C8F2", "#FFFFFF"), lights=False):
    """pastel fabric swags strung across the lawn (hangs from the top edge)"""
    sp = Sprite(w, h, 90, lwk=1.4)
    n = 7
    for i in range(n):
        x0, x1 = i * w / n, (i + 1) * w / n
        sp.add(drape(x0, x1, 0.08, 0.6 + 0.15 * (i % 2), cols[i % len(cols)], 0.03, 4))
    for i in range(n + 1):
        sp.add(C(i * w / n, 0.1, 0.12, GOLD, 0.02))
        sp.add(rose(i * w / n, 0.22, 0.14, "#F28DB2"))
    if lights:
        sp.add(bulbs(0, 0.25, w, 0.25, 1.2, 60, r=0.05))
    return sp


def string_lights(w=12.0, h=1.6):
    sp = Sprite(w, h, 90, lwk=1.2)
    sp.add(bulbs(0, 0.05, w, 0.05, 1.2, int(w / 0.3), r=0.05))
    sp.add(bulbs(0, 0.25, w, 0.25, 0.9, int(w / 0.3), r=0.045))
    return sp


def fountain(tod="day", h=2.2):
    sp = Sprite(3.0, h, 180, lwk=1.3)
    face, mid, shade, rec, mar = SAND[tod]
    cx = 1.5
    water = "#8FD3F0" if tod == "day" else "#6E8FD8"
    sp.add(P("M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z" % (0.05, h, 0.15, h - 0.5, cx, h - 0.62, 2.85, h - 0.5, 2.95, h), mid, LW2))
    sp.add(E(cx, h - 0.5, 1.35, 0.14, water, LW2))
    sp.add(R(cx - 0.12, h - 1.35, 0.24, 0.85, face, LW2))
    sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx - 0.7, h - 1.35, cx, h - 1.05, cx + 0.7, h - 1.35), mid, LW2))
    sp.add(E(cx, h - 1.36, 0.7, 0.08, water, LW2))
    sp.add(R(cx - 0.07, h - 1.95, 0.14, 0.6, face, LW2))
    sp.add(C(cx, h - 2.0, 0.09, GOLD, LW2))
    for k in (-1, 1):
        for j in range(3):
            sp.add('<path d="M %.3f %.3f q %.3f %.3f %.3f %.3f" stroke="%s" stroke-width="0.035" fill="none" stroke-linecap="round" opacity="0.9"/>' % (
                cx, h - 1.98, k * (0.25 + j * 0.15), -0.15, k * (0.55 + j * 0.2), 0.55 + j * 0.05, lighter(water, 0.3)))
            sp.add('<path d="M %.3f %.3f q %.3f %.3f %.3f %.3f" stroke="%s" stroke-width="0.03" fill="none" stroke-linecap="round" opacity="0.85"/>' % (
                cx + k * 0.6, h - 1.35, k * 0.25, -0.05, k * 0.45, 0.8 - j * 0.1, lighter(water, 0.3)))
    return sp


def diya_stand(h=1.0, tod="night"):
    sp = Sprite(0.6, h, 240, lwk=1.2)
    cx = 0.3
    sp.add(R(cx - 0.18, h - 0.06, 0.36, 0.06, GOLD_D, LW2, 0.02) + R(cx - 0.035, 0.32, 0.07, h - 0.38, GOLD, LW2))
    sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx - 0.16, 0.32, cx, 0.46, cx + 0.16, 0.32), GOLD, LW2))
    sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx, 0.32, cx - 0.06, 0.22, cx, 0.12, cx + 0.06, 0.22, cx, 0.32), "#FFB238", 0.01))
    sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx, 0.31, cx - 0.03, 0.25, cx, 0.18, cx + 0.03, 0.25, cx, 0.31), "#FFF2B0", 0))
    return sp


def palace_pillar(h=4.5, tod="day", flowers=True):
    face, mid, shade, rec, mar = SAND[tod]
    sp = Sprite(1.0, h, 180, lwk=1.3)
    cx = 0.5
    sp.add(R(cx - 0.4, h - 0.35, 0.8, 0.35, mid, LW2) + R(cx - 0.32, h - 0.55, 0.64, 0.2, mar, LW2))
    sp.add(R(cx - 0.2, 0.6, 0.4, h - 1.15, face, LW2))
    for j in range(int((h - 1.2) / 0.5)):
        sp.add(L(cx - 0.2, 0.75 + j * 0.5, cx + 0.2, 0.75 + j * 0.5, darker(face, 0.2), 0.012))
    sp.add(L(cx + 0.08, 0.62, cx + 0.08, h - 0.57, darker(face, 0.15), 0.05))
    sp.add(P(poly([(cx - 0.42, 0.6), (cx + 0.42, 0.6), (cx + 0.28, 0.35), (cx - 0.28, 0.35)]), mar, LW2))
    sp.add(R(cx - 0.36, 0.2, 0.72, 0.16, mid, LW2))
    if flowers:
        for j in range(int((h - 1.0) / 0.32)):
            y = 0.7 + j * 0.32
            sp.add(rose(cx + (0.18 if j % 2 else -0.18), y, 0.11, PINKS[j % 4]))
            if j % 2:
                sp.add(leaf(cx, y + 0.1, 0.14, 120))
    return sp


# ------------------------------------------------------------------------------------------------ E1 games night
def scoreboard(h=3.0):
    sp = Sprite(3.6, h, 200, lwk=1.3)
    sp.add(R(0.35, 1.9, 0.12, h - 1.9, "#3a3540", LW2) + R(3.13, 1.9, 0.12, h - 1.9, "#3a3540", LW2))
    sp.add(R(0.1, 0.1, 3.4, 1.9, "#22315E", 0.03, 0.12))
    sp.add(R(0.22, 0.22, 3.16, 1.66, "#1a2448", 0.015, 0.08))
    sp.add(T(1.0, 0.62, "TEAM", 0.26, "#B7A3D9") + T(1.0, 0.92, "BRIDE", 0.32, "#FFFFFF"))
    sp.add(T(2.6, 0.62, "TEAM", 0.26, "#FF7A3D") + T(2.6, 0.92, "GROOM", 0.32, "#FFFFFF"))
    sp.add(T(1.8, 0.85, "VS", 0.3, "#FFC93C"))
    for x, n in ((1.0, "0"), (2.6, "0")):
        sp.add(R(x - 0.36, 1.08, 0.72, 0.62, "#0E1330", 0.015, 0.06) + T(x, 1.58, n, 0.55, "#FFD86B", family="Poppins"))
    for i in range(7):
        sp.add(C(0.3 + i * 0.5, 0.1, 0.05, "#FFE29A", 0.01))
    return sp


def trophy_table(h=1.3):
    sp = Sprite(1.6, h, 240, lwk=1.2)
    sp.add(R(0.1, 0.7, 1.4, 0.12, "#FFFFFF", LW2, 0.03))
    sp.add(P("M 0.12 0.8 L 1.48 0.8 L 1.4 %.3f L 0.2 %.3f Z" % (h, h), "#2C3E75", LW2))
    sp.add(P("M 0.12 0.8 Q 0.45 1.0 0.8 0.8 Q 1.15 1.0 1.48 0.8" , "none", 0.03, "#B7A3D9"))
    cx = 0.8
    sp.add(R(cx - 0.16, 0.6, 0.32, 0.12, "#3a3540", LW2, 0.02) + R(cx - 0.05, 0.42, 0.1, 0.2, GOLD, LW2))
    sp.add(P("M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (cx - 0.22, 0.05, cx + 0.22, 0.05, cx + 0.22, 0.38, cx, 0.42, cx - 0.22, 0.38, cx - 0.22, 0.05), GOLD, LW2))
    for k in (-1, 1):
        sp.add(P("M %.3f 0.1 q %.3f 0.04 %.3f 0.18 q -0.02 0.06 %.3f 0.04" % (cx + k * 0.22, k * 0.14, k * 0.0, -k * 0.12), "none", 0.03, GOLD_D))
    sp.add(T(cx, 0.28, "★", 0.16, "#FFFFFF", family="DejaVu Sans"))
    for x, c in ((0.3, "#FF7A3D"), (1.3, "#B7A3D9")):
        sp.add(C(x, 0.6, 0.11, c, LW2) + P("M %.3f 0.5 q 0.05 0.1 0 0.2" % (x - 0.03), "none", 0.012, "#FFFFFF"))
    return sp


def cone(h=0.5, col="#FF7A3D"):
    sp = Sprite(0.5, h, 260, lwk=1.0)
    sp.add(R(0.02, h - 0.06, 0.46, 0.06, col, LW2, 0.02))
    sp.add(P("M 0.25 0.02 L 0.4 %.3f L 0.1 %.3f Z" % (h - 0.06, h - 0.06), col, LW2))
    sp.add(P("M 0.2 0.18 L 0.3 0.18 L 0.34 0.28 L 0.16 0.28 Z", "#FFFFFF", 0))
    return sp


def balloon_arch(w=6.0, h=4.2, cols=("#B7A3D9", "#2C3E75", "#FFFFFF", "#FF7A3D")):
    sp = Sprite(w, h, 110, lwk=1.3)
    cx = w / 2
    n = 40
    for i in range(n + 1):
        a = math.pi * i / n
        x, y = cx - math.cos(a) * (w / 2 - 0.35), h - math.sin(a) * (h - 0.4)
        for j, (dx, dy) in enumerate(((0, 0), (0.18, 0.12), (-0.18, 0.1))):
            col = cols[(i + j) % len(cols)]
            sp.add(E(x + dx, y + dy - 0.1, 0.2, 0.23, col, LW2) + E(x + dx - 0.07, y + dy - 0.18, 0.05, 0.07, lighter(col, 0.5), 0))
    return sp


# ------------------------------------------------------------------------------------------------ E2 around the globe
def globe_prop(h=2.2):
    sp = Sprite(1.6, h, 220, lwk=1.3)
    cx, cy, r = 0.8, 0.8, 0.62
    sp.add(R(cx - 0.4, h - 0.12, 0.8, 0.12, GOLD_D, LW2, 0.03) + R(cx - 0.05, cy + r, 0.1, h - cy - r - 0.1, GOLD, LW2))
    sp.add(P("M %.3f %.3f A %.3f %.3f 0 0 0 %.3f %.3f" % (cx - r - 0.1, cy, r + 0.1, r + 0.1, cx + r * 0.3, cy + r + 0.06), "none", 0.05, GOLD))
    sp.add(C(cx, cy, r, "#7CC7EA", LW2))
    for (dx, dy, rx, ry, a) in ((-0.2, -0.2, 0.22, 0.16, 20), (0.2, 0.1, 0.18, 0.28, -10), (-0.1, 0.3, 0.12, 0.1, 0), (0.3, -0.3, 0.1, 0.08, 30)):
        sp.add('<ellipse cx="%.3f" cy="%.3f" rx="%.3f" ry="%.3f" transform="rotate(%d %.3f %.3f)" fill="#8BCB6A" stroke="%s" stroke-width="0.012"/>' % (
            cx + dx, cy + dy, rx, ry, a, cx + dx, cy + dy, INK))
    sp.add(E(cx - 0.22, cy - 0.3, 0.12, 0.08, "#FFFFFF", 0, extra='opacity="0.6"'))
    return sp


def food_cart(label="PASTA", col="#E8467C", h=2.4):
    sp = Sprite(2.2, h, 200, lwk=1.3)
    sp.add(C(0.5, h - 0.2, 0.2, "#3a3540", LW2) + C(1.7, h - 0.2, 0.2, "#3a3540", LW2) + C(0.5, h - 0.2, 0.07, "#cccccc", 0.01) + C(1.7, h - 0.2, 0.07, "#cccccc", 0.01))
    sp.add(R(0.15, h - 1.25, 1.9, 0.95, "#FFF6E6", LW2, 0.06))
    sp.add(R(0.15, h - 1.25, 1.9, 0.25, col, LW2, 0.05))
    sp.add(T(1.1, h - 0.6, label, 0.3, col))
    sp.add(R(0.25, 0.75, 0.06, h - 2.0, "#8a6a4a", LW2) + R(1.89, 0.75, 0.06, h - 2.0, "#8a6a4a", LW2))
    n = 6
    for i in range(n):
        x0 = 0.05 + i * 2.1 / n
        sp.add(P("M %.3f 0.75 L %.3f 0.75 L %.3f 0.3 L %.3f 0.3 Z" % (x0, x0 + 2.1 / n, x0 + 2.1 / n - 0.02, x0 + 0.02), col if i % 2 else "#FFFFFF", LW2))
        sp.add(P("M %.3f 0.75 Q %.3f 0.95 %.3f 0.75 Z" % (x0, x0 + 1.05 / n, x0 + 2.1 / n), col if i % 2 else "#FFFFFF", LW2))
    sp.add(P("M 0.0 0.32 L 1.1 0.02 L 2.2 0.32 Z", lighter(col, 0.2), LW2))
    return sp


def parasol(h=2.6, col="#FFC93C", col2="#E8467C"):
    sp = Sprite(2.4, h, 200, lwk=1.3)
    cx = 1.2
    sp.add(L(cx, 0.4, cx, h, "#6b4a2a", 0.05))
    n = 8
    for i in range(n):
        x0, x1 = 0.05 + i * 2.3 / n, 0.05 + (i + 1) * 2.3 / n
        sp.add(P("M %.3f 0.7 L %.3f 0.1 L %.3f 0.7 Q %.3f 0.8 %.3f 0.7 Z" % (x0, cx, x1, (x0 + x1) / 2, x0), col if i % 2 else col2, LW2))
    for i in range(n + 1):
        sp.add(C(0.05 + i * 2.3 / n, 0.74, 0.05, "#FFFFFF", 0.01))
    sp.add(C(cx, 0.08, 0.06, GOLD, LW2))
    return sp


def flag_bunting(w=12.0, h=1.4, cols=("#E8467C", "#FFC93C", "#2BB3A5", "#7B5CFF", "#FF7A3D", "#FFFFFF")):
    sp = Sprite(w, h, 90, lwk=1.3)
    sp.add(bunting(0, 0.1, w, 0.1, 0.8, int(w / 0.5), cols, 0.32))
    return sp


# ------------------------------------------------------------------------------------------------ E4 / E5 ceremony
def floral_arch(w=4.2, h=4.0, cols=PINKS):
    sp = Sprite(w, h, 150, lwk=1.3)
    cx = w / 2
    for k in (-1, 1):
        sp.add(R(cx + k * (w / 2 - 0.3) - 0.08, 1.2, 0.16, h - 1.2, GOLD, LW2))
    n = 30
    for i in range(n + 1):
        a = math.pi * i / n
        x, y = cx - math.cos(a) * (w / 2 - 0.3), 1.3 - math.sin(a) * 1.05
        sp.add(leaf(x, y, 0.22, math.degrees(a) * 2))
        sp.add(rose(x, y, 0.15, cols[i % len(cols)]))
    for k in (-1, 1):
        for j in range(9):
            y = 1.4 + j * 0.3
            sp.add(rose(cx + k * (w / 2 - 0.3) + (0.1 if j % 2 else -0.1), y, 0.12, cols[(j + 1) % len(cols)]))
    return sp


def havan_kund(h=0.65):
    sp = Sprite(1.1, h + 0.5, 260, lwk=1.2)
    H = h + 0.5
    sp.add(P("M 0.08 %.3f L 1.02 %.3f L 0.9 %.3f L 0.2 %.3f Z" % (H, H, H - 0.32, H - 0.32), "#C8463C", LW2))
    sp.add(R(0.12, H - 0.42, 0.86, 0.12, "#F3E4CC", LW2, 0.02))
    for i in range(5):
        sp.add(R(0.18 + i * 0.16, H - 0.28, 0.08, 0.06, "#FFC93C", 0.008))
    sp.add(P("M 0.3 %.3f Q 0.33 %.3f 0.45 %.3f Q 0.5 %.3f 0.55 %.3f Q 0.62 %.3f 0.68 %.3f Q 0.8 %.3f 0.8 %.3f Z" % (
        H - 0.42, H - 0.7, H - 0.62, H - 1.05, H - 0.72, H - 0.95, H - 0.6, H - 0.68, H - 0.42), "#FF9A2E", 0.012))
    sp.add(P("M 0.42 %.3f Q 0.47 %.3f 0.55 %.3f Q 0.62 %.3f 0.66 %.3f Z" % (H - 0.42, H - 0.72, H - 0.85, H - 0.68, H - 0.42), "#FFE07A", 0))
    return sp


def mandap_pillar(h=3.2):
    sp = Sprite(0.8, h, 220, lwk=1.2)
    cx = 0.4
    sp.add(R(cx - 0.3, h - 0.25, 0.6, 0.25, GOLD_D, LW2, 0.04) + R(cx - 0.11, 0.15, 0.22, h - 0.4, GOLD, LW2))
    for j in range(int((h - 0.4) / 0.26)):
        y = 0.3 + j * 0.26
        sp.add(rose(cx + (0.1 if j % 2 else -0.1), y, 0.1, ("#FFFFFF", "#F28DB2", "#FFE1EA")[j % 3]))
        if j % 3 == 0:
            sp.add(leaf(cx, y + 0.08, 0.12, 30))
    sp.add(R(cx - 0.22, 0.02, 0.44, 0.15, GOLD_D, LW2, 0.03))
    return sp


def mandap_canopy(w=4.4, h=1.6):
    sp = Sprite(w, h, 150, lwk=1.3)
    sp.add(R(0.1, 0.08, w - 0.2, 0.28, GOLD, LW2, 0.04))
    for i in range(4):
        x0, x1 = 0.15 + i * (w - 0.3) / 4, 0.15 + (i + 1) * (w - 0.3) / 4
        sp.add(drape(x0, x1, 0.32, 0.35, "#FFFFFF", 0.02, 3))
    for i in range(16):
        x = 0.2 + i * (w - 0.4) / 15
        sp.add(rose(x, 0.22, 0.09, ("#F28DB2", "#FFFFFF", "#C8102E")[i % 3]))
    for i in range(9):
        x = 0.3 + i * (w - 0.6) / 8
        sp.add(garland(x, 0.36, x, 0.36 + 0.5 + 0.35 * (i % 2), 0, 0.045, cols=("#FFFFFF", "#F7B6C8")))
    sp.add(P("M %.3f 0.08 L %.3f -0.0 L %.3f 0.08 Z" % (w / 2 - 0.5, w / 2, w / 2 + 0.5), GOLD, LW2))
    return sp


def floral_wall(w=8.0, h=4.6, tod="day", seed=3):
    """varmala backdrop: big pastel blooms, gold frame, drapes"""
    sp = Sprite(w, h, 120, lwk=1.3)
    rnd = random.Random(seed)
    sp.add(R(0.2, 0.2, w - 0.4, h - 0.2, "#FCEFF2", 0.03, 0.05))
    big = ("#F7B6C8", "#FFFFFF", "#FFE1EA", "#F9D3A8", "#E8D9F5")
    for i in range(40):
        x, y = rnd.uniform(0.4, w - 0.4), rnd.uniform(0.4, h - 0.4)
        r = rnd.uniform(0.25, 0.55)
        col = rnd.choice(big)
        sp.add(leaf(x + r * 0.8, y + r * 0.3, r * 0.9, rnd.uniform(0, 360), "#8FC28A"))
        sp.add(flower(x, y, r, col, "#F7D774", 6, rnd.uniform(0, 6), lw=0.02))
    for i in range(70):
        x, y = rnd.uniform(0.3, w - 0.3), rnd.uniform(0.3, h - 0.3)
        sp.add(rose(x, y, rnd.uniform(0.08, 0.14), rnd.choice(PINKS)))
    sp.add(R(0.15, 0.15, w - 0.3, h - 0.15, "none", 0.1, ink=GOLD))
    for k in (0.15, w - 0.15):
        sp.add(R(k - 0.18, 0.0, 0.36, h, GOLD, 0.02, 0.05))
    sp.add(R(0, 0, w, 0.3, GOLD, 0.02, 0.05))
    return sp


def throne_sofa(h=1.6, col="#F7E7C6"):
    sp = Sprite(2.6, h, 220, lwk=1.2)
    sp.add(P("M 0.2 %.3f L 0.2 0.5 Q 0.2 0.05 1.3 0.05 Q 2.4 0.05 2.4 0.5 L 2.4 %.3f Z" % (h - 0.25, h - 0.25), GOLD, LW2))
    sp.add(P("M 0.36 %.3f L 0.36 0.55 Q 0.36 0.2 1.3 0.2 Q 2.24 0.2 2.24 0.55 L 2.24 %.3f Z" % (h - 0.5, h - 0.5), col, LW2))
    sp.add(R(0.1, h - 0.65, 2.4, 0.3, col, LW2, 0.1) + R(0.05, h - 0.8, 0.35, 0.55, GOLD, LW2, 0.1) + R(2.2, h - 0.8, 0.35, 0.55, GOLD, LW2, 0.1))
    for x in (0.3, 2.3):
        sp.add(R(x - 0.06, h - 0.35, 0.12, 0.35, GOLD_D, LW2))
    for i in range(7):
        sp.add(rose(0.5 + i * 0.27, 0.16, 0.08, ("#F28DB2", "#FFFFFF")[i % 2]))
    return sp


# ------------------------------------------------------------------------------------------------ E3 retro night
def disco_ball(h=1.6):
    sp = Sprite(0.9, h, 240, lwk=1.0)
    cx, cy, r = 0.45, h - 0.42, 0.4
    sp.add(L(cx, 0, cx, cy - r, "#555", 0.02))
    sp.add(C(cx, cy, r, "#B9BEC8", LW2))
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = cx + i * 0.1, cy + j * 0.1
            if (x - cx) ** 2 + (y - cy) ** 2 < (r - 0.05) ** 2:
                sp.add(R(x - 0.04, y - 0.04, 0.08, 0.08, ("#E9ECF2", "#9AA2B1", "#FFFFFF", "#C9CED8")[(i * 3 + j) % 4], 0.004, 0.01))
    sp.add(C(cx - 0.14, cy - 0.16, 0.06, "#FFFFFF", 0))
    return sp


def marquee_sign(text="RETRO NIGHT", h=1.5, tod="night"):
    w = 0.62 * len(text) + 0.8
    sp = Sprite(w, h, 180, lwk=1.3)
    sp.add(R(0.1, 0.1, w - 0.2, h - 0.2, "#1E1B1E", 0.03, 0.2))
    sp.add(R(0.22, 0.22, w - 0.44, h - 0.44, "none", 0.02, 0.15, ink=GOLD))
    sp.add(T(w / 2, h / 2 + 0.24, text, 0.66, "#FFD86B", stroke=INK, lw=0.03))
    n = int((w - 0.4) / 0.25)
    for i in range(n + 1):
        x = 0.2 + i * (w - 0.4) / n
        for y in (0.16, h - 0.16):
            sp.add(C(x, y, 0.05, "#FFF2B0", 0.01))
    return sp


def gold_curtains(w=10.0, h=5.0):
    sp = Sprite(w, h, 90, lwk=1.4)
    col, dk = "#D8A93B", "#A8771F"
    n = 24
    for i in range(n):
        x0 = i * w / n
        sp.add(P("M %.3f 0 L %.3f 0 L %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (x0, x0 + w / n, x0 + w / n + 0.02, h, x0 + w / n / 2, h + 0.08, x0 - 0.02, h), col if i % 2 else dk, 0.02))
    sp.add(drape(0, w, 0.0, 0.5, "#8B1E3F", 0.03, 5))
    return sp


def chandelier(h=1.8, tod="night", col="#E8C46A"):
    sp = Sprite(1.8, h, 220, lwk=1.1)
    cx = 0.9
    sp.add(L(cx, 0, cx, 0.45, "#6b5a3a", 0.03))
    sp.add(E(cx, 0.5, 0.12, 0.08, col, LW2))
    for tier, (y, r, n) in enumerate(((0.75, 0.75, 9), (1.05, 0.55, 7), (1.32, 0.32, 5))):
        sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f" % (cx - r, y, cx, y + 0.22, cx + r, y), "none", 0.035, col))
        for i in range(n):
            x = cx - r + 2 * r * i / (n - 1)
            yy = y + 0.22 * 4 * ((x - cx + r) / (2 * r)) * (1 - (x - cx + r) / (2 * r)) * 0.5
            sp.add(L(x, yy, x, yy + 0.18, "#E9F1FF", 0.012))
            sp.add(P("M %.3f %.3f l 0.035 0.06 l -0.035 0.07 l -0.035 -0.07 Z" % (x, yy + 0.16), "#F2F7FF", 0.008))
            sp.add(C(x, y - 0.05, 0.035, "#FFF2B0", 0.006))
    sp.add(P("M %.3f 0.52 L %.3f 1.4 M %.3f 0.52 L %.3f 1.4" % (cx - 0.05, cx - 0.3, cx + 0.05, cx + 0.3), "none", 0.015, col))
    sp.add(P("M %.3f 1.45 l 0.06 0.12 l -0.06 0.16 l -0.06 -0.16 Z" % cx, "#F2F7FF", 0.01))
    return sp


def round_table(h=1.15, cloth="#FFFFFF", runner="#D8B65A", flowers=PINKS, candle=True):
    """banquet/restaurant table with a floor-length cloth and a centrepiece"""
    sp = Sprite(1.8, h, 240, lwk=1.1)
    top = h - 0.75
    sp.add(P("M 0.12 %.3f L 1.68 %.3f L 1.78 %.3f Q 0.9 %.3f 0.02 %.3f Z" % (top, top, h - 0.02, h + 0.04, h - 0.02), cloth, LW2))
    for i in range(1, 6):
        x = 0.12 + i * 1.56 / 6
        sp.add(L(x, top + 0.05, x + (x - 0.9) * 0.07, h - 0.05, darker(cloth, 0.12), 0.012))
    sp.add(E(0.9, top, 0.8, 0.12, lighter(cloth, 0.3), LW2))
    if runner:
        sp.add(P("M 0.4 %.3f L 1.4 %.3f L 1.42 %.3f L 0.38 %.3f Z" % (top - 0.03, top - 0.03, top + 0.03, top + 0.03), runner, 0.008))
    if candle:
        for x in (0.62, 1.18):
            sp.add(R(x - 0.03, top - 0.2, 0.06, 0.18, "#FFF6E6", 0.008) + P("M %.3f %.3f q -0.025 -0.04 0 -0.08 q 0.025 0.04 0 0.08 Z" % (x, top - 0.2), "#FFB238", 0.005))
    if flowers:
        sp.add(P("M 0.82 %.3f L 0.98 %.3f L 0.95 %.3f L 0.85 %.3f Z" % (top - 0.02, top - 0.02, top - 0.2, top - 0.2), "#E9F1FF", 0.008))
        for i, (dx, dy) in enumerate(((0, -0.3), (-0.09, -0.24), (0.09, -0.25), (-0.04, -0.36), (0.05, -0.37))):
            sp.add(rose(0.9 + dx, top + dy, 0.055, flowers[i % len(flowers)]))
    return sp


def chair_back(h=1.0, col="#FFFFFF", sash="#F28DB2"):
    sp = Sprite(0.6, h, 260, lwk=1.0)
    sp.add(P("M 0.08 %.3f L 0.1 0.1 Q 0.3 -0.02 0.5 0.1 L 0.52 %.3f Z" % (h, h), col, LW2))
    if sash:
        sp.add(P("M 0.1 0.35 L 0.5 0.35 L 0.5 0.47 L 0.1 0.47 Z", sash, 0.01) + C(0.3, 0.41, 0.07, sash, 0.01))
    return sp
