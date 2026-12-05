"""Festival art (24 Dec 2026 - Apr 2027): six sets + the festive props held in hand. Same chibi style, original
designs only: no brands, no real places, no animals (no reindeer, no bunnies, no birds), no religious figures.

Sets (casual kind, variant F, tools/stage3d.py, built by build_sets.py):
  home            day    - a living room: sofa, window, plants, photo frames, side table with flowers
  christmas_home  night  - the same room for Christmas: a lit tree with a star, presents, fireplace with stockings,
                           snow at the window, garlands of lights
  kite_terrace    day    - an Indian rooftop for Uttarayan / Sankranti / Republic Day: kites all over the sky, water
                           tanks, terraces around, snacks table, kite stack
  holi_gali       day    - a lane of old houses splashed with colour: gulal plates, water drum with pichkaris
  party_terrace   night  - a winter party rooftop: balloons, string lights, "let's celebrate" sign, DJ table, a
                           bonfire brazier (Lohri, Holika Dahan), cake table (birthdays)
  eid_lane        dusk   - lanterns across an old lane, arches and domes, a crescent moon, sweets stall, iftar table
Hand props: data/props.json (assets/sets/props/hand/).
"""
import math
import random

from setkit import (INK, C, Canvas, E, L, P, R, Sprite, T, bulbs, darker, leaf, lighter, mix, poly, rose, sky)
from valentine import bow, heart, sparkle, balloon_bunch, lantern

LW2 = 0.02
SAFFRON, WHITE, GREEN, NAVY = "#FF9933", "#FFFFFF", "#138808", "#1F3A93"
HOLI = ("#FF3E8A", "#FFD23F", "#2EC4B6", "#3A86FF", "#8338EC", "#FB5607")
GOLD = "#E3B94F"


def flame(x, y, s):
    return (P("M %.4f %.4f Q %.4f %.4f %.4f %.4f Q %.4f %.4f %.4f %.4f Z" % (x, y, x - s * 0.6, y - s * 0.9, x, y - s * 2.0, x + s * 0.6, y - s * 0.9, x, y), "#FFB238", s * 0.12)
            + P("M %.4f %.4f Q %.4f %.4f %.4f %.4f Q %.4f %.4f %.4f %.4f Z" % (x, y - s * 0.1, x - s * 0.3, y - s * 0.7, x, y - s * 1.3, x + s * 0.3, y - s * 0.7, x, y - s * 0.1), "#FFF3B0", 0))


def chakra(x, y, r):
    s = [C(x, y, r, "none", r * 0.12, ink=NAVY)]
    for i in range(24):
        a = 2 * math.pi * i / 24
        s.append(L(x, y, x + math.cos(a) * r, y + math.sin(a) * r, NAVY, r * 0.05))
    s.append(C(x, y, r * 0.18, NAVY, 0))
    return "".join(s)


def kite_shape(x, y, s, c1, c2, rot=0.0):
    """an Indian patang: a diamond with a cross spine, a contrasting half, a little tail"""
    pts = [(0, -s), (s * 0.8, 0), (0, s), (-s * 0.8, 0)]
    ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    tr = lambda p: (x + p[0] * ca - p[1] * sa, y + p[0] * sa + p[1] * ca)  # noqa: E731
    out = [P(poly([tr(p) for p in pts]), c1, s * 0.05)]
    out.append(P(poly([tr((0, -s)), tr((s * 0.8, 0)), tr((0, s))]), c2, s * 0.04))
    out.append(L(*tr((0, -s)), *tr((0, s)), INK, s * 0.035))
    out.append(P("M %.4f %.4f Q %.4f %.4f %.4f %.4f" % (*tr((-s * 0.8, 0)), *tr((0, -s * 0.35)), *tr((s * 0.8, 0))), "none", s * 0.035))
    out.append(P(poly([tr((0, s)), tr((-s * 0.25, s * 1.35)), tr((s * 0.25, s * 1.35))]), c2, s * 0.03))
    return "".join(out)


# ============================================================================================ hand props
def hp_candy_cane():
    sp = Sprite(0.2, 0.42, 1500)
    d = "M 0.14 0.41 L 0.14 0.11 Q 0.14 0.02 0.08 0.02 Q 0.03 0.02 0.03 0.08"
    sp.add('<path d="%s" stroke="%s" stroke-width="0.05" fill="none" stroke-linecap="round"/>' % (d, INK))
    sp.add('<path d="%s" stroke="#FFFFFF" stroke-width="0.036" fill="none" stroke-linecap="round"/>' % d)
    sp.add('<path d="%s" stroke="#D7263D" stroke-width="0.036" fill="none" stroke-dasharray="0.03 0.03"/>' % d)
    return sp


def hp_hot_choco():
    sp = Sprite(0.22, 0.26, 1500)
    sp.add(P("M 0.03 0.1 L 0.17 0.1 L 0.16 0.25 L 0.04 0.25 Z", "#D7263D", 0.007))
    sp.add(P("M 0.17 0.13 Q 0.215 0.13 0.215 0.17 Q 0.215 0.21 0.165 0.21", "none", 0.014, "#D7263D"))
    sp.add(E(0.1, 0.1, 0.07, 0.015, "#6B3E2E", 0.005))
    for x in (0.08, 0.11):
        sp.add(R(x - 0.012, 0.085, 0.024, 0.02, "#FFFFFF", 0.003, 0.004))
    for x in (0.07, 0.11, 0.14):
        sp.add(P("M %.3f 0.07 q -0.015 -0.02 0 -0.04 q 0.015 -0.02 0 -0.04" % x, "none", 0.006, "#E8E2DA"))
    sp.add(T(0.1, 0.2, "❄", 0.05, "#FFFFFF", family="DejaVu Sans"))
    return sp


def hp_party_popper():
    sp = Sprite(0.4, 0.46, 1200)
    sp.add(P("M 0.2 0.45 L 0.13 0.2 L 0.27 0.2 Z", GOLD, 0.008))
    for i in range(4):
        sp.add(L(0.15 + i * 0.03, 0.22, 0.19 + i * 0.006, 0.44, "#B98C2B", 0.006))
    rnd = random.Random(4)
    for i in range(26):
        a = rnd.uniform(-2.6, -0.5)
        d = rnd.uniform(0.05, 0.19)
        x, y = 0.2 + math.cos(a) * d, 0.18 + math.sin(a) * d
        sp.add(R(x - 0.008, y - 0.004, 0.016, 0.008, rnd.choice(HOLI), 0, extra='transform="rotate(%.0f %.3f %.3f)"' % (rnd.uniform(0, 180), x, y)))
    for i in range(3):
        sp.add(P("M 0.2 0.18 q %.3f -0.08 %.3f -0.16" % (-0.06 + i * 0.06, -0.02 + i * 0.04), "none", 0.005, rnd.choice(HOLI)))
    return sp


def hp_sparkler():
    sp = Sprite(0.3, 0.62, 1200)
    sp.add(L(0.15, 0.61, 0.15, 0.16, "#8a8a92", 0.008))
    sp.add(R(0.142, 0.16, 0.016, 0.16, "#5a5a62", 0.003))
    rnd = random.Random(2)
    for i in range(40):
        a = rnd.uniform(0, 6.283)
        d = rnd.uniform(0.03, 0.13)
        sp.add(L(0.15, 0.15, 0.15 + math.cos(a) * d, 0.15 + math.sin(a) * d, rnd.choice(("#FFF3B0", "#FFD27A", "#FFFFFF")), 0.004))
    sp.add(C(0.15, 0.15, 0.035, "#FFFFFF", 0) + C(0.15, 0.15, 0.07, "#FFE29A", 0, extra='opacity="0.35"'))
    return sp


def hp_balloons_2027():
    sp = Sprite(0.9, 1.55, 500)
    for i, ch in enumerate("2027"):
        x = 0.14 + i * 0.205
        y = 0.22 + (0.05 if i % 2 else 0)
        sp.add(P("M %.3f %.3f Q %.3f %.3f 0.45 1.54" % (x, y + 0.2, (x + 0.45) / 2 + 0.05, y + 0.7), "none", 0.006, "#8a7a70"))
        sp.add(T(x, y + 0.13, ch, 0.36, GOLD, weight="900", family="DejaVu Sans", extra='stroke="%s" stroke-width="0.016"' % INK))
        sp.add(T(x - 0.012, y + 0.11, ch, 0.36, "none", weight="900", family="DejaVu Sans", extra='stroke="#FFF3C4" stroke-width="0.008" opacity="0.7"'))
    return sp


def hp_kite(c1="#FF3E8A", c2="#FFD23F"):
    sp = Sprite(0.6, 1.1, 800)
    sp.add(P("M 0.3 1.09 C 0.36 0.85 0.24 0.7 0.3 0.52", "none", 0.004, "#E04A7A"))
    sp.add(kite_shape(0.3, 0.26, 0.22, c1, c2, rot=8))
    return sp


def hp_firki():
    sp = Sprite(0.26, 0.4, 1300)
    sp.add(R(0.115, 0.3, 0.03, 0.09, "#C98B5A", 0.005, 0.01))
    sp.add(R(0.115, 0.02, 0.03, 0.06, "#C98B5A", 0.005, 0.01))
    sp.add(R(0.03, 0.07, 0.2, 0.24, "#E04A7A", 0.008, 0.06))
    for i in range(8):
        sp.add(L(0.04, 0.09 + i * 0.027, 0.22, 0.09 + i * 0.027, "#FF8FB7", 0.004))
    sp.add(R(0.02, 0.06, 0.22, 0.02, "#A8703F", 0.005) + R(0.02, 0.3, 0.22, 0.02, "#A8703F", 0.005))
    return sp


def plate(sp, cx, cy, w, col="#D9DDE3"):
    sp.add(E(cx, cy, w / 2, w * 0.12, darker(col, 0.15), 0.006) + E(cx, cy - 0.005, w / 2 - 0.01, w * 0.1, col, 0.004))


def hp_laddoo_plate():
    sp = Sprite(0.34, 0.2, 1300)
    plate(sp, 0.17, 0.15, 0.32)
    for x, y in ((0.1, 0.12), (0.17, 0.11), (0.24, 0.12), (0.135, 0.075), (0.205, 0.075)):
        sp.add(C(x, y, 0.035, "#C98B4A", 0.005))
        for k in range(5):
            sp.add(C(x - 0.02 + k * 0.01, y - 0.012 + (k % 2) * 0.02, 0.004, "#FFF3D6", 0))
    sp.add(R(0.04, 0.12, 0.08, 0.035, "#D8A24A", 0.004, 0.005, extra='transform="rotate(-12 0.08 0.14)"'))
    return sp


def hp_tiranga():
    sp = Sprite(0.36, 0.5, 1200)
    sp.add(L(0.04, 0.49, 0.04, 0.02, "#8a6a4a", 0.012))
    sp.add(C(0.04, 0.02, 0.012, GOLD, 0.004))
    for i, col in enumerate((SAFFRON, WHITE, GREEN)):
        sp.add(R(0.05, 0.04 + i * 0.06, 0.3, 0.06, col, 0))
    sp.add(R(0.05, 0.04, 0.3, 0.18, "none", 0.006))
    sp.add(chakra(0.2, 0.13, 0.024))
    return sp


def hp_pichkari():
    """a toy water gun for Holi; drawn pointing right (towards the partner when he holds it; flipped for her)"""
    sp = Sprite(0.5, 0.22, 1100)
    sp.add(R(0.04, 0.05, 0.3, 0.09, "#FFD23F", 0.008, 0.04))
    sp.add(R(0.34, 0.075, 0.13, 0.04, "#2EC4B6", 0.006, 0.01))
    sp.add(R(0.46, 0.085, 0.03, 0.02, "#3A86FF", 0.004))
    sp.add(R(0.08, 0.13, 0.06, 0.08, "#FF3E8A", 0.006, 0.015))
    sp.add(R(0.2, 0.02, 0.08, 0.05, "#8338EC", 0.005, 0.015))
    sp.add(C(0.12, 0.095, 0.02, "#FFFFFF", 0.004, extra='opacity="0.7"'))
    return sp


def hp_gulal_plate():
    sp = Sprite(0.38, 0.2, 1200)
    plate(sp, 0.19, 0.15, 0.36, "#C9CED8")
    for x, col in ((0.1, "#FF3E8A"), (0.19, "#FFD23F"), (0.28, "#2EC4B6")):
        sp.add(P("M %.3f 0.15 Q %.3f 0.05 %.3f 0.15 Z" % (x - 0.05, x, x + 0.05), col, 0.004))
    return sp


def hp_gujiya_plate():
    sp = Sprite(0.34, 0.18, 1300)
    plate(sp, 0.17, 0.14, 0.32)
    for x, y in ((0.1, 0.11), (0.19, 0.105), (0.25, 0.12), (0.15, 0.07)):
        sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (x - 0.05, y, x, y - 0.06, x + 0.05, y), "#F2C98A", 0.004))
        sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f" % (x - 0.045, y - 0.004, x, y - 0.055, x + 0.045, y - 0.004), "none", 0.004, "#C99A4A", extra='stroke-dasharray="0.006 0.006"'))
    return sp


def hp_thandai():
    sp = Sprite(0.14, 0.24, 1600)
    sp.add(P("M 0.02 0.04 L 0.12 0.04 L 0.11 0.23 L 0.03 0.23 Z", "#FFF6E6", 0.005))
    sp.add(P("M 0.025 0.08 L 0.115 0.08 L 0.107 0.225 L 0.033 0.225 Z", "#F7E3B5", 0))
    for x in (0.05, 0.07, 0.09):
        sp.add(C(x, 0.085, 0.006, "#8CC63F", 0.002))
    sp.add(L(0.09, 0.0, 0.07, 0.15, "#FF3E8A", 0.008))
    return sp


def hp_sheer_khurma():
    sp = Sprite(0.26, 0.2, 1400)
    sp.add(P("M 0.02 0.08 Q 0.13 0.22 0.24 0.08 Z", "#E9F6F0", 0.006))
    sp.add(E(0.13, 0.08, 0.11, 0.022, "#F5E6C8", 0.005))
    rnd = random.Random(5)
    for i in range(12):
        x = rnd.uniform(0.05, 0.21)
        sp.add(P("M %.3f 0.08 q 0.01 -0.01 0.02 0" % x, "none", 0.003, "#E0C080"))
    for i in range(6):
        sp.add(C(rnd.uniform(0.05, 0.21), rnd.uniform(0.07, 0.09), 0.006, rnd.choice(("#8CC63F", "#C98B4A", "#FFFFFF")), 0.002))
    sp.add(R(0.1, 0.17, 0.06, 0.02, "#D8B45A", 0.004))
    return sp


def hp_eidi():
    sp = Sprite(0.24, 0.16, 1500)
    sp.add(R(0.01, 0.02, 0.22, 0.13, "#1E7A46", 0.006, 0.01))
    sp.add(P("M 0.01 0.02 L 0.12 0.09 L 0.23 0.02", "none", 0.005, GOLD))
    sp.add(C(0.12, 0.1, 0.022, GOLD, 0.004) + C(0.128, 0.094, 0.018, "#1E7A46", 0))
    sp.add(sparkle(0.07, 0.06, 0.012, GOLD) + sparkle(0.18, 0.12, 0.01, GOLD))
    return sp


def hp_khajoor():
    sp = Sprite(0.3, 0.16, 1400)
    plate(sp, 0.15, 0.12, 0.28, "#E9DCC6")
    for x, y in ((0.09, 0.1), (0.14, 0.095), (0.19, 0.1), (0.115, 0.07), (0.165, 0.07), (0.215, 0.09)):
        sp.add(E(x, y, 0.026, 0.014, "#6B2E1E", 0.004) + E(x - 0.008, y - 0.005, 0.01, 0.004, "#A8573E", 0))
    return sp


def hp_fanoos():
    sp = Sprite(0.26, 0.5, 1200)
    sp.add(P("M 0.13 0.0 L 0.13 0.06", "none", 0.008, "#8a6a4a"))
    sp.add(P("M 0.06 0.12 L 0.2 0.12 L 0.13 0.05 Z", GOLD, 0.006))
    sp.add(P("M 0.06 0.12 L 0.2 0.12 L 0.22 0.3 L 0.13 0.42 L 0.04 0.3 Z", "#FFD27A", 0.007))
    for x in (0.1, 0.13, 0.16):
        sp.add(L(x, 0.13, x + (x - 0.13) * 0.6, 0.38, "#B98C2B", 0.004))
    sp.add(C(0.13, 0.25, 0.05, "#FFF3B0", 0, extra='opacity="0.8"'))
    sp.add(P("M 0.04 0.3 L 0.13 0.42 L 0.22 0.3", "none", 0.008, GOLD))
    sp.add(L(0.13, 0.42, 0.13, 0.48, GOLD, 0.008) + C(0.13, 0.485, 0.012, GOLD, 0.003))
    return sp


def hp_bday_cake():
    sp = Sprite(0.42, 0.42, 1200)
    plate(sp, 0.21, 0.39, 0.4, "#FFFFFF")
    sp.add(R(0.06, 0.22, 0.3, 0.16, "#F9D6E2", 0.007, 0.02))
    sp.add(P("M 0.06 0.24 " + " ".join("Q %.3f %.3f %.3f 0.24" % (0.06 + i * 0.05 + 0.025, 0.3, 0.06 + (i + 1) * 0.05) for i in range(6)), "#FFFFFF", 0.004))
    for i, x in enumerate((0.12, 0.18, 0.24, 0.3)):
        col = ("#FF3E8A", "#3A86FF", "#FFD23F", "#2EC4B6")[i]
        sp.add(R(x - 0.008, 0.13, 0.016, 0.09, col, 0.003))
        sp.add(flame(x, 0.13, 0.016))
    for x in (0.1, 0.16, 0.22, 0.28, 0.32):
        sp.add(C(x, 0.33, 0.008, "#FF3E8A", 0))
    return sp


def hp_diya():
    sp = Sprite(0.2, 0.16, 1600)
    sp.add(P("M 0.02 0.1 Q 0.1 0.17 0.18 0.1 Q 0.15 0.08 0.1 0.08 Q 0.05 0.08 0.02 0.1 Z", "#C8673A", 0.006))
    sp.add(P("M 0.035 0.105 Q 0.1 0.15 0.165 0.105", "none", 0.004, "#FFC93C", extra='stroke-dasharray="0.01 0.008"'))
    sp.add(flame(0.16, 0.095, 0.022))
    return sp


def hp_candle():
    sp = Sprite(0.12, 0.32, 1600)
    sp.add(R(0.035, 0.1, 0.05, 0.2, "#FFF6EA", 0.005, 0.008))
    sp.add(E(0.06, 0.3, 0.05, 0.012, "#D8B45A", 0.004))
    sp.add(L(0.06, 0.1, 0.06, 0.08, INK, 0.004))
    sp.add(flame(0.06, 0.085, 0.022))
    return sp


def hp_easter_eggs():
    sp = Sprite(0.36, 0.3, 1200)
    rnd = random.Random(8)
    for i, (x, y) in enumerate(((0.1, 0.13), (0.17, 0.11), (0.24, 0.12), (0.29, 0.14), (0.14, 0.15), (0.21, 0.15))):
        col = rnd.choice(("#FF8FB7", "#8FD3FF", "#FFE066", "#B8F2B0", "#D6B8FF"))
        sp.add(E(x, y, 0.03, 0.04, col, 0.004))
        sp.add(P("M %.3f %.3f q 0.015 -0.01 0.03 0 q 0.015 0.01 0.03 0" % (x - 0.03, y), "none", 0.004, "#FFFFFF"))
    sp.add(P("M 0.03 0.15 L 0.33 0.15 L 0.29 0.29 L 0.07 0.29 Z", "#C98B5A", 0.007))
    for i in range(6):
        sp.add(L(0.06 + i * 0.045, 0.16, 0.09 + i * 0.035, 0.28, "#A8703F", 0.004))
    sp.add(P("M 0.05 0.15 Q 0.18 -0.04 0.31 0.15", "none", 0.012, "#A8703F"))
    sp.add(bow(0.31, 0.16, 0.025, "#FF8FB7"))
    return sp


def hp_rewari():
    sp = Sprite(0.3, 0.2, 1400)
    sp.add(P("M 0.02 0.07 Q 0.15 0.22 0.28 0.07 Z", "#C8673A", 0.006))
    rnd = random.Random(6)
    for i in range(22):
        x, y = rnd.uniform(0.05, 0.25), rnd.uniform(0.03, 0.09)
        k = rnd.random()
        if k < 0.4:
            sp.add(C(x, y, 0.012, "#FFF6E0", 0.003))
        elif k < 0.75:
            sp.add(E(x, y, 0.01, 0.007, "#C98B4A", 0.002))
        else:
            sp.add(R(x - 0.01, y - 0.006, 0.02, 0.012, "#F2E2C4", 0.002, 0.004))
    return sp


def hp_dhol():
    """a dhol drum on a strap, held across the chest with both hands"""
    sp = Sprite(0.62, 0.42, 1000)
    sp.add(P("M 0.12 0.04 Q 0.31 -0.06 0.5 0.04", "none", 0.014, "#C8102E"))
    sp.add(R(0.08, 0.08, 0.46, 0.28, "#C8673A", 0.01, 0.12))
    for i in range(7):
        x = 0.13 + i * 0.06
        sp.add(L(x, 0.1, x + 0.03, 0.34, "#FFFFFF", 0.005) + L(x + 0.03, 0.1, x, 0.34, "#FFFFFF", 0.005))
    for x in (0.08, 0.54):
        sp.add(E(x, 0.22, 0.05, 0.14, "#F6EFE6", 0.008))
    sp.add(R(0.2, 0.18, 0.22, 0.05, "#FFD23F", 0.005) + R(0.2, 0.18, 0.22, 0.05, "none", 0.004))
    return sp


def hp_mithai_box():
    sp = Sprite(0.36, 0.22, 1200)
    sp.add(R(0.02, 0.07, 0.32, 0.14, "#FFC93C", 0.008, 0.01))
    sp.add(R(0.02, 0.04, 0.32, 0.05, "#E8467C", 0.008, 0.01))
    sp.add(R(0.16, 0.04, 0.04, 0.17, "#E8467C", 0.004))
    sp.add(bow(0.18, 0.04, 0.035, "#E8467C"))
    sp.add(T(0.18, 0.165, "मिठाई", 0.045, "#8B1E3F", weight="700", family="DejaVu Sans"))
    return sp


HAND_PROPS = {"candy_cane": (hp_candy_cane, {}), "hot_choco": (hp_hot_choco, {}), "party_popper": (hp_party_popper, {}),
              "sparkler": (hp_sparkler, {}), "balloons_2027": (hp_balloons_2027, {}), "kite": (hp_kite, {}),
              "kite_green": (hp_kite, {"c1": "#138808", "c2": "#FF9933"}), "firki": (hp_firki, {}),
              "laddoo_plate": (hp_laddoo_plate, {}), "tiranga": (hp_tiranga, {}), "pichkari": (hp_pichkari, {}),
              "gulal_plate": (hp_gulal_plate, {}), "gujiya_plate": (hp_gujiya_plate, {}), "thandai": (hp_thandai, {}),
              "sheer_khurma": (hp_sheer_khurma, {}), "eidi": (hp_eidi, {}), "khajoor": (hp_khajoor, {}),
              "fanoos": (hp_fanoos, {}), "bday_cake": (hp_bday_cake, {}), "diya": (hp_diya, {}), "candle": (hp_candle, {}),
              "easter_eggs": (hp_easter_eggs, {}), "rewari": (hp_rewari, {}), "dhol": (hp_dhol, {}),
              "mithai_box": (hp_mithai_box, {})}

# how each is held (data/props.json): grip (x, y from the top-left), mode, the motion idle/talk become, flip for her
HOLD = {"candy_cane": {"grip": [0.7, 0.85]}, "hot_choco": {"grip": [0.5, 0.92]}, "party_popper": {"grip": [0.5, 0.9]},
        "sparkler": {"grip": [0.5, 0.88], "motion": "hold_up", "talk": "hold_up"},
        "balloons_2027": {"grip": [0.5, 0.99], "motion": "hold_up", "talk": "hold_up"},
        "kite": {"grip": [0.5, 0.97], "motion": "hold_up", "talk": "hold_up"}, "kite_green": {"grip": [0.5, 0.97], "motion": "hold_up", "talk": "hold_up"},
        "firki": {"grip": [0.5, 0.6]}, "laddoo_plate": {"grip": [0.5, 0.9]}, "tiranga": {"grip": [0.12, 0.85], "points": True},
        "pichkari": {"grip": [0.2, 0.75], "points": True}, "gulal_plate": {"grip": [0.5, 0.9]}, "gujiya_plate": {"grip": [0.5, 0.9]},
        "thandai": {"grip": [0.5, 0.75]}, "sheer_khurma": {"grip": [0.5, 0.9]}, "eidi": {"grip": [0.3, 0.75]},
        "khajoor": {"grip": [0.5, 0.9]}, "fanoos": {"grip": [0.5, 0.02]}, "bday_cake": {"grip": [0.5, 0.95]},
        "diya": {"grip": [0.5, 0.95]}, "candle": {"grip": [0.5, 0.75]}, "easter_eggs": {"grip": [0.5, 0.05]},
        "rewari": {"grip": [0.5, 0.9]}, "dhol": {"grip": [0.5, 0.45], "mode": "chest", "motion": "drum", "talk": "drum", "layer": "under_arms"},
        "mithai_box": {"grip": [0.5, 0.92]}}


# ============================================================================================ set pieces
def sofa(w=2.6, h=1.1, col="#7FA7C9"):
    sp = Sprite(w, h, 220, lwk=1.1)
    dk = darker(col, 0.15)
    sp.add(R(0.05, 0.1, w - 0.1, 0.6, col, LW2, 0.12))
    sp.add(R(0.0, 0.45, 0.32, 0.5, dk, LW2, 0.1) + R(w - 0.32, 0.45, 0.32, 0.5, dk, LW2, 0.1))
    sp.add(R(0.25, 0.6, w - 0.5, 0.32, lighter(col, 0.1), LW2, 0.06))
    for x in (0.1, w - 0.16):
        sp.add(R(x, h - 0.12, 0.06, 0.12, "#6B3E2E", 0.01))
    for x, c in ((0.6, "#FFC93C"), (w - 0.6, "#F28DB2")):
        sp.add(R(x - 0.2, 0.3, 0.4, 0.36, c, LW2, 0.08))
    return sp


def side_table(h=1.05, flowers=True, fruit=True):
    sp = Sprite(0.8, h, 260)
    sp.add(R(0.08, 0.5, 0.64, 0.06, "#A8703F", LW2, 0.02) + R(0.36, 0.56, 0.08, h - 0.6, "#8A5A34", 0.012) + E(0.4, h - 0.03, 0.2, 0.03, "#8A5A34", 0.01))
    if flowers:
        sp.add(P("M 0.18 0.5 L 0.32 0.5 L 0.3 0.3 L 0.2 0.3 Z", "#BFE6F2", 0.01))
        for k, (x, y) in enumerate(((0.2, 0.16), (0.27, 0.12), (0.32, 0.2), (0.24, 0.24))):
            sp.add(L(0.25, 0.3, x, y, "#3F7A3A", 0.008) + rose(x, y, 0.035, ("#FFC93C", "#F28DB2", "#FF7A3D", "#FFFFFF")[k]))
    if fruit:
        sp.add(P("M 0.44 0.48 Q 0.58 0.56 0.72 0.48 Z", "#E9DCC6", 0.008))
        for x, c in ((0.5, "#FF7A3D"), (0.58, "#C8102E"), (0.66, "#FFC93C"), (0.55, "#7CC35B")):
            sp.add(C(x, 0.45, 0.035, c, 0.006))
    return sp


def floor_lamp(h=1.8):
    sp = Sprite(0.6, h, 220)
    sp.add(L(0.3, 0.4, 0.3, h - 0.04, "#3a3540", 0.025) + E(0.3, h - 0.02, 0.16, 0.03, "#3a3540", 0.01))
    sp.add(P("M 0.12 0.42 L 0.48 0.42 L 0.4 0.06 L 0.2 0.06 Z", "#FFF1C4", LW2))
    return sp


def xmas_tree(h=2.6):
    w = h * 0.7
    sp = Sprite(w, h, 160, lwk=1.1)
    cx = w / 2
    sp.add(R(cx - 0.12, h - 0.35, 0.24, 0.3, "#8A5A34", 0.015) + R(cx - 0.25, h - 0.18, 0.5, 0.18, "#C8102E", 0.015, 0.02))
    for k, (y0, y1, half) in enumerate(((0.35, 1.0, 0.45), (0.75, 1.55, 0.62), (1.25, 2.25, 0.8))):
        sp.add(P(poly([(cx, y0), (cx + half * w / 1.82, y1), (cx - half * w / 1.82, y1)]), ("#2E8B57", "#257A4A", "#1E6B40")[k], LW2))
    rnd = random.Random(3)
    for i in range(5):                                                   # light garlands
        y = 0.7 + i * 0.32
        sp.add(bulbs(cx - 0.18 - i * 0.12, y, cx + 0.18 + i * 0.12, y + 0.12, 0.08, 7 + i, col=rnd.choice(("#FFE29A", "#FFB3C7", "#BDE6F2")), r=0.03))
    for i in range(18):                                                  # baubles
        y = rnd.uniform(0.7, 2.15)
        half = (y - 0.3) / 2.0 * 0.42 * w
        sp.add(C(cx + rnd.uniform(-half, half) * 0.85, y, 0.05, rnd.choice(("#C8102E", "#FFC93C", "#3A86FF", "#FFFFFF", "#E8467C")), 0.008))
    sp.add(P("M %.3f 0.04 L %.3f 0.2 L %.3f 0.21 L %.3f 0.31 L %.3f 0.42 L %.3f 0.35 L %.3f 0.42 L %.3f 0.31 L %.3f 0.21 L %.3f 0.2 Z"
             % (cx, cx + 0.06, cx + 0.2, cx + 0.1, cx + 0.13, cx, cx - 0.13, cx - 0.1, cx - 0.2, cx - 0.06), "#FFD23F", 0.012))
    return sp


def presents(w=1.6, h=0.6):
    sp = Sprite(w, h, 220)
    for x, ww, hh, col, rib in ((0.05, 0.45, 0.4, "#C8102E", "#FFD23F"), (0.45, 0.5, 0.55, "#1E7A46", "#C8102E"),
                                (0.95, 0.4, 0.32, "#3A86FF", "#FFFFFF"), (1.3, 0.28, 0.24, "#FFD23F", "#C8102E")):
        sp.add(R(x, h - hh, ww, hh, col, 0.012, 0.02) + R(x + ww / 2 - 0.025, h - hh, 0.05, hh, rib, 0.006))
        sp.add(bow(x + ww / 2, h - hh, 0.06, rib))
    return sp


def kite_table(h=1.0):
    """snacks for Uttarayan: chikki, til laddoo, undhiyu pot, and a stack of kites with a firki"""
    sp = Sprite(1.3, h + 0.5, 240)
    top = 0.5
    sp.add(R(0.05, top, 1.2, 0.07, "#E9DCC6", LW2, 0.02) + L(0.15, top + 0.07, 0.12, top + h, "#8A5A34", 0.03) + L(1.15, top + 0.07, 1.18, top + h, "#8A5A34", 0.03))
    sp.add(R(0.05, top + 0.07, 1.2, 0.25, "#FF7A3D", 0.012))
    for i in range(10):
        sp.add(P("M %.3f %.3f l 0.06 0.1 l 0.06 -0.1 Z" % (0.05 + i * 0.12, top + 0.32), "#FFC93C", 0.006))
    sp.add(P("M 0.15 %.3f Q 0.3 %.3f 0.45 %.3f Z" % (top, top + 0.1, top), "#C8673A", 0.01))        # undhiyu pot
    sp.add(E(0.3, top - 0.06, 0.15, 0.08, "#8C6A3A", 0.01) + P("M 0.15 %.3f Q 0.3 %.3f 0.45 %.3f" % (top - 0.06, top - 0.22, top - 0.06), "#C8673A", 0.012))
    for i in range(5):
        sp.add(C(0.5 + i * 0.06, top - 0.04, 0.03, "#C98B4A", 0.005))
    sp.add(R(0.82, top - 0.05, 0.2, 0.04, "#D8A24A", 0.005) + R(0.84, top - 0.09, 0.2, 0.04, "#D8A24A", 0.005))
    for i, (c1, c2) in enumerate((("#FF3E8A", "#FFD23F"), ("#2EC4B6", "#3A86FF"), ("#138808", "#FF9933"))):
        sp.add(kite_shape(1.08 + i * 0.03, top - 0.25 - i * 0.04, 0.16, c1, c2, rot=-20 + i * 15))
    return sp


def water_tank(h=1.6):
    sp = Sprite(1.2, h, 200)
    sp.add(R(0.1, h - 0.3, 1.0, 0.3, "#9AA0AD", LW2))
    sp.add(R(0.15, 0.25, 0.9, h - 0.55, "#2A2A30", LW2, 0.12))
    for i in range(3):
        sp.add(L(0.15, 0.5 + i * 0.3, 1.05, 0.5 + i * 0.3, "#444450", 0.015))
    sp.add(E(0.6, 0.27, 0.42, 0.08, "#3a3a44", LW2) + R(0.5, 0.12, 0.2, 0.12, "#3a3a44", 0.015, 0.03))
    return sp


def speaker(h=1.2):
    sp = Sprite(0.6, h, 240)
    sp.add(R(0.05, 0.05, 0.5, h - 0.1, "#1E1B1E", LW2, 0.04))
    sp.add(C(0.3, 0.3, 0.15, "#3a3540", 0.012) + C(0.3, 0.3, 0.06, "#55505A", 0.008) + C(0.3, 0.72, 0.2, "#3a3540", 0.012) + C(0.3, 0.72, 0.08, "#55505A", 0.008))
    return sp


def gulal_table(h=0.95):
    sp = Sprite(1.4, h + 0.3, 240)
    top = 0.3
    sp.add(R(0.05, top, 1.3, 0.07, "#C98B5A", LW2, 0.02) + L(0.15, top + 0.07, 0.12, top + h, "#8A5A34", 0.03) + L(1.25, top + 0.07, 1.28, top + h, "#8A5A34", 0.03))
    for i, col in enumerate(HOLI):
        x = 0.16 + i * 0.215
        sp.add(E(x, top, 0.1, 0.03, "#C9CED8", 0.008) + P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (x - 0.09, top, x, top - 0.18, x + 0.09, top), col, 0.006))
    sp.add(T(0.7, top + 0.5, "HOLI", 0.22, "#FF3E8A", weight="900", family="DejaVu Sans", extra='stroke="%s" stroke-width="0.012"' % INK))
    return sp


def water_drum(h=1.0):
    sp = Sprite(0.9, h + 0.3, 240)
    sp.add(R(0.12, 0.3, 0.66, h, "#3A86FF", LW2, 0.08))
    for y in (0.5, 0.9):
        sp.add(L(0.12, y, 0.78, y, darker("#3A86FF", 0.2), 0.02))
    sp.add(E(0.45, 0.3, 0.33, 0.07, "#8FC9FF", LW2) + E(0.45, 0.3, 0.26, 0.04, "#FF6FA8", 0, extra='opacity="0.8"'))
    for i, col in enumerate(("#FFD23F", "#2EC4B6", "#FF3E8A")):
        x = 0.22 + i * 0.2
        sp.add(L(x, 0.3, x + 0.1, 0.02, col, 0.04) + C(x + 0.1, 0.02, 0.03, col, 0.008))
    return sp


def holi_balloons(h=0.5):
    sp = Sprite(0.9, h, 260)
    sp.add(P("M 0.05 0.25 L 0.85 0.25 L 0.75 0.49 L 0.15 0.49 Z", "#C98B5A", LW2))
    rnd = random.Random(7)
    for i in range(12):
        x, y = 0.12 + (i % 6) * 0.13 + rnd.uniform(-0.02, 0.02), 0.2 - (i // 6) * 0.09
        sp.add(E(x, y, 0.06, 0.07, rnd.choice(HOLI), 0.008) + C(x - 0.02, y - 0.03, 0.012, "#FFFFFF", 0, extra='opacity="0.7"'))
    return sp


def bonfire(h=1.3):
    """a winter bonfire in a round brazier (Lohri, Holika Dahan, cold party nights)"""
    sp = Sprite(1.2, h, 220)
    sp.add(P("M 0.15 %.3f L 1.05 %.3f L 0.95 %.3f L 0.25 %.3f Z" % (h - 0.45, h - 0.45, h - 0.05, h - 0.05), "#3a3540", LW2))
    sp.add(E(0.6, h - 0.45, 0.45, 0.08, "#55505A", LW2))
    for x in (0.25, 0.95):
        sp.add(L(x, h - 0.05, x + (0.1 if x > 0.5 else -0.1), h, "#3a3540", 0.03))
    for k, (x, s) in enumerate(((0.6, 0.28), (0.4, 0.18), (0.8, 0.2), (0.5, 0.14), (0.72, 0.15))):
        sp.add(flame(x, h - 0.48, s))
    for i in range(4):
        sp.add(L(0.3 + i * 0.18, h - 0.42, 0.45 + i * 0.12, h - 0.55, "#6B3E2E", 0.05))
    return sp


def party_sign(text="let's celebrate", w=3.0, h=1.1):
    sp = Sprite(w, h, 200)
    sp.add(R(0.05, 0.05, w - 0.1, h - 0.1, "#1A1A22", 0.02, 0.1))
    sp.add(T(w / 2, h * 0.62, text, h * 0.36, GOLD, weight="800", family="DejaVu Serif", extra='font-style="italic"'))
    for i in range(int(w / 0.18)):
        x = 0.12 + i * 0.18
        sp.add(C(x, 0.1, 0.03, "#FFE29A", 0) + C(x, h - 0.1, 0.03, "#FFE29A", 0))
    return sp


def dj_table(h=1.1):
    sp = Sprite(1.4, h + 0.3, 220)
    sp.add(R(0.05, 0.3, 1.3, h, "#1E1B1E", LW2, 0.03))
    for i, col in enumerate(("#FF3E8A", "#3A86FF", "#8338EC", "#2EC4B6")):
        sp.add(R(0.15 + i * 0.3, 0.45, 0.2, 0.05, col, 0))
    sp.add(R(0.2, 0.18, 0.4, 0.12, "#3a3540", 0.01, 0.02) + C(0.4, 0.24, 0.05, "#8a8a92", 0.006))
    sp.add(R(0.8, 0.18, 0.4, 0.12, "#3a3540", 0.01, 0.02) + C(1.0, 0.24, 0.05, "#8a8a92", 0.006))
    return sp


def party_cake_table(h=0.95):
    sp = Sprite(1.2, h + 0.7, 240, lwk=1.1)
    top = 0.7
    sp.add(R(0.05, top, 1.1, h, "#FBF7F2", LW2, 0.02))
    for i in range(1, 6):
        sp.add(L(0.05 + i * 0.18, top + 0.05, 0.05 + i * 0.18, top + h - 0.03, "#E8DFD2", 0.01))
    sp.add(R(0.38, top - 0.28, 0.44, 0.28, "#FFFFFF", 0.012, 0.03) + R(0.45, top - 0.5, 0.3, 0.22, "#F9D6E2", 0.012, 0.03))
    for x in (0.52, 0.6, 0.68):
        sp.add(R(x - 0.008, top - 0.6, 0.016, 0.1, "#3A86FF", 0.003) + flame(x, top - 0.6, 0.018))
    for x in (0.15, 0.25, 0.95, 1.05):
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.04, top, x + 0.04, top, x + 0.05, top - 0.08, x - 0.05, top - 0.08), "#FF8FB7", 0.006))
        sp.add(C(x, top - 0.1, 0.045, "#FFF6EA", 0.006) + C(x, top - 0.14, 0.012, "#C8102E", 0))
    return sp


def lantern_string(w=8.0, h=1.2, cols=("#FFD27A", "#FF8F5A", "#7FC3AA", "#FFE3A0")):
    sp = Sprite(w, h, 140)
    n = 12
    pts = [((i + 0.5) * w / n, 0.1 + 0.3 * math.sin(math.pi * (i + 0.5) / n)) for i in range(n)]
    sp.add('<path d="M %s" stroke="%s" stroke-width="0.012" fill="none"/>' % (" L ".join("%.3f %.3f" % p for p in pts), "#8a7a70"))
    for i, (x, y) in enumerate(pts):
        c = cols[i % len(cols)]
        sp.add(L(x, y, x, y + 0.12, "#8a7a70", 0.008))
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.08, y + 0.2, x + 0.08, y + 0.2, x + 0.1, y + 0.45, x - 0.1, y + 0.45), c, 0.012))
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.1, y + 0.2, x + 0.1, y + 0.2, x, y + 0.1), GOLD, 0.01))
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.1, y + 0.45, x + 0.1, y + 0.45, x, y + 0.56), GOLD, 0.01))
    return sp


def sweets_stall(h=2.2):
    sp = Sprite(2.0, h, 200, lwk=1.1)
    for i in range(6):
        sp.add(P(poly([(i * 0.34, 0.1), ((i + 1) * 0.34, 0.1), ((i + 1) * 0.34, 0.4), (i * 0.34, 0.4)]), "#1E7A46" if i % 2 else "#FFF6EA", 0.012))
    for x in (0.06, 1.94):
        sp.add(R(x - 0.03, 0.4, 0.06, h - 0.4, "#8A5A34", 0.01))
    sp.add(R(0.05, 1.3, 1.9, 0.9, "#C98B5A", LW2, 0.03))
    for k, col in enumerate(("#F5E6C8", "#FFC93C", "#FF8FB7", "#E9DCC6")):
        x = 0.3 + k * 0.45
        sp.add(E(x, 1.3, 0.2, 0.05, "#C9CED8", 0.01))
        for j in range(6):
            sp.add(C(x - 0.12 + (j % 3) * 0.12, 1.24 - (j // 3) * 0.07, 0.045, col, 0.006))
    return sp


def iftar_table(h=0.9):
    sp = Sprite(1.6, h + 0.45, 240, lwk=1.1)
    top = 0.45
    sp.add(R(0.05, top, 1.5, h, "#FFF6EA", LW2, 0.02) + R(0.05, top, 1.5, 0.16, "#1E7A46", 0.012) + R(0.05, top + 0.16, 1.5, 0.03, GOLD, 0))
    for x in (0.25, 0.65):
        sp.add(E(x, top, 0.16, 0.035, "#E9DCC6", 0.008))
        for j in range(5):
            sp.add(E(x - 0.1 + j * 0.05, top - 0.03, 0.025, 0.014, "#6B2E1E", 0.004))
    sp.add(P("M 0.85 %.3f Q 1.0 %.3f 1.15 %.3f Z" % (top - 0.02, top + 0.08, top - 0.02), "#E9F6F0", 0.008))
    for x, c in ((0.92, "#FF7A3D"), (1.0, "#C8102E"), (1.08, "#7CC35B"), (0.97, "#FFC93C")):
        sp.add(C(x, top - 0.06, 0.04, c, 0.006))
    for x in (1.3, 1.42):
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.04, top - 0.18, x + 0.04, top - 0.18, x + 0.03, top, x - 0.03, top), "#FF8FB7", 0.006))
    return sp


def crescent(x, y, r, col="#FFF0B8"):
    return C(x, y, r, col, r * 0.06) + C(x + r * 0.45, y - r * 0.2, r * 0.85, "#3B2E6B", 0)


# ============================================================================================ textures
def living_back(tod="day", w=12.0, h=4.2, xmas=False):
    cv = Canvas(w, h, 100, lwk=1.3)
    wall = "#F3E6D3" if tod == "day" else "#D9C4A6"
    cv.add(R(0, 0, w, h, wall, 0))
    for i in range(int(w / 0.6) + 1):
        cv.add(R(i * 0.6, 0, 0.3, h - 1.0, lighter(wall, 0.12), 0, extra='opacity="0.6"'))
    cv.add(R(0, h - 1.0, w, 1.0, darker(wall, 0.08), 0.02))
    wx = w * 0.62                                                                     # window
    cv.add(R(wx - 1.3, 0.6, 2.6, 2.0, "#FFFFFF", 0.04, 0.04))
    sub = Canvas(w, h, 100)
    if tod == "day":
        sub.add(R(wx - 1.2, 0.7, 2.4, 1.8, sub.lin([(0, "#8FD3FF", 1), (1, "#DDF2FF", 1)]), 0))
        for k in range(5):
            sub.add(C(wx - 1.0 + k * 0.5, 2.3, 0.35, "#7CC35B", 0.02))
    else:
        sub.add(R(wx - 1.2, 0.7, 2.4, 1.8, sub.lin([(0, "#151A45", 1), (1, "#3B2F6E", 1)]), 0))
        rnd = random.Random(4)
        for k in range(40):
            sub.add(C(wx - 1.15 + rnd.uniform(0, 2.3), 0.75 + rnd.uniform(0, 1.7), 0.02, "#FFFFFF", 0))
        sub.add(P("M %.3f 2.5 Q %.3f 2.2 %.3f 2.5 Z" % (wx - 1.2, wx, wx + 1.2), "#F4F7FB", 0.01))
    cv.add(sub.body[0] if len(sub.body) == 1 else "".join(sub.body))
    cv.defs += sub.defs
    cv.add(L(wx, 0.6, wx, 2.6, "#FFFFFF", 0.05) + L(wx - 1.3, 1.6, wx + 1.3, 1.6, "#FFFFFF", 0.05))
    for sx in (-1, 1):                                                                # curtains
        x = wx + sx * 1.45
        cv.add(P("M %.3f 0.45 Q %.3f 1.6 %.3f 2.9 L %.3f 2.9 Q %.3f 1.6 %.3f 0.45 Z" % (x - 0.25, x - 0.1, x - 0.2, x + 0.2, x + 0.1, x + 0.25),
                 "#E8A0A8" if not xmas else "#C8102E", 0.02))
    cv.add(R(wx - 1.8, 0.4, 3.6, 0.08, "#8A5A34", 0.015))
    px = w * 0.2                                                                      # photo frames
    for k, (dx, dy, fw, fh) in enumerate(((-0.6, 0.8, 0.6, 0.8), (0.2, 0.9, 0.7, 0.55), (-0.3, 1.8, 0.55, 0.55), (0.45, 1.65, 0.45, 0.6))):
        cv.add(R(px + dx, dy, fw, fh, GOLD if k % 2 else "#3a3540", 0.02, 0.01) + R(px + dx + 0.06, dy + 0.06, fw - 0.12, fh - 0.12, ("#F9D6E2", "#DDF2FF", "#FDE6B2", "#E3D6F6")[k], 0.01))
        cv.add(heart(px + dx + fw / 2, dy + fh / 2, 0.08, ("#E8467C", "#3A86FF", "#FF7A3D", "#8338EC")[k], 0.008, shine=False))
    if xmas:                                                                          # fireplace + stockings + lights
        fx = w * 0.2
        cv.add(R(fx - 1.0, h - 2.0, 2.0, 1.95, "#C8673A", 0.03) + R(fx - 1.15, h - 2.1, 2.3, 0.16, "#F4F1EC", 0.025))
        for j in range(int(1.95 / 0.18)):
            for i in range(int(2.0 / 0.36)):
                cv.add(R(fx - 1.0 + i * 0.36 + (0.18 if j % 2 else 0), h - 2.0 + j * 0.18, 0.34, 0.16, mix("#C8673A", "#A8573E", ((i + j) % 3) / 3), 0.006))
        cv.add(R(fx - 0.6, h - 1.4, 1.2, 1.35, "#2A1A16", 0.02, 0.3))
        for k in range(5):
            cv.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (fx - 0.4 + k * 0.2, h - 0.1, fx - 0.5 + k * 0.2, h - 0.5, fx - 0.4 + k * 0.2, h - 0.8,
                                                                                   fx - 0.3 + k * 0.2, h - 0.5, fx - 0.4 + k * 0.2, h - 0.1), ("#FFB238", "#FF7A3D")[k % 2], 0.01))
        for k, col in enumerate(("#C8102E", "#1E7A46", "#C8102E")):
            x = fx - 0.7 + k * 0.6
            cv.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z"
                     % (x, h - 2.0, x + 0.2, h - 2.0, x + 0.2, h - 1.55, x + 0.32, h - 1.45, x + 0.1, h - 1.4, x, h - 1.55), col, 0.012))
            cv.add(R(x - 0.01, h - 2.02, 0.22, 0.08, "#FFFFFF", 0.008, 0.02))
        cv.add(bulbs(0.2, 0.25, w - 0.2, 0.3, 0.35, 40, col="#FFE29A", r=0.035))
    return cv


def living_side(length=14.0, h=4.2, tod="day"):
    cv = Canvas(length, h, 80, lwk=1.3)
    wall = "#F3E6D3" if tod == "day" else "#D9C4A6"
    cv.add(R(0, 0, length, h, wall, 0) + R(0, h - 1.0, length, 1.0, darker(wall, 0.08), 0.02))
    rnd = random.Random(2)
    for k in range(4):
        x = (k + 0.5) * length / 4
        fw, fh = rnd.uniform(0.7, 1.0), rnd.uniform(0.7, 1.0)
        cv.add(R(x - fw / 2, 1.0, fw, fh, "#3a3540", 0.02) + R(x - fw / 2 + 0.06, 1.06, fw - 0.12, fh - 0.12, rnd.choice(("#BDE6CF", "#F9D6E2", "#FDE6B2", "#DDF2FF")), 0.01))
        for j in range(3):
            cv.add(C(x + rnd.uniform(-0.2, 0.2), 1.0 + rnd.uniform(0.2, fh - 0.2), rnd.uniform(0.06, 0.14), rnd.choice(("#E8467C", "#2BB3A5", "#FFC93C")), 0.01))
    return cv


def tile_floor(w=12.0, d=14.0, a="#E9DCC6", b="#DCCAB0", tile=0.8, rug=True):
    cv = Canvas(w, d, 60, lwk=1.2)
    for j in range(int(d / tile) + 1):
        for i in range(int(w / tile) + 1):
            cv.add(R(i * tile, j * tile, tile, tile, a if (i + j) % 2 else b, 0.008, ink="#C9B79B"))
    if rug:
        cv.add(R(w / 2 - 2.2, d - 9.5, 4.4, 3.0, "#EFC9CC", 0.03, 0.2) + R(w / 2 - 1.9, d - 9.2, 3.8, 2.4, "none", 0.02, 0.15, ink="#FFFFFF"))
    return cv


def terrace_back(w=60.0, h=18.0):
    """bright sky full of kites over invented city rooftops"""
    cv = Canvas(w, h, 30, lwk=1.4)
    sub = Canvas(w, h, 30)
    sky(sub, "day", seed=11)
    cv.body += sub.body
    cv.defs += sub.defs
    rnd = random.Random(14)
    for i in range(70):                                                                # kites
        x, y, s = rnd.uniform(0, w), rnd.uniform(0.6, h * 0.55), rnd.uniform(0.22, 0.5)
        c1, c2 = rnd.sample(HOLI + ("#138808", "#FF9933", "#FFFFFF"), 2)
        cv.add(kite_shape(x, y, s, c1, c2, rot=rnd.uniform(-30, 30)))
        cv.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f" % (x, y + s, x + rnd.uniform(-2, 2), y + 4, x + rnd.uniform(-6, 6), h), "none", 0.02, "#E8B0C0", extra='opacity="0.6"'))
    x = -0.5
    while x < w:                                                                       # buildings + water tanks
        bw, bh = rnd.uniform(1.6, 3.4), rnd.uniform(h * 0.18, h * 0.38)
        col = rnd.choice(("#F2D3A8", "#E9C4C9", "#CFE3D4", "#F6E6B8", "#D6D9F0", "#F0C8A0"))
        cv.add(R(x, h - bh, bw, bh, col, 0.03))
        for i in range(int(bw / 0.5)):
            for j in range(int(bh / 0.8)):
                if rnd.random() < 0.6:
                    cv.add(R(x + 0.15 + i * 0.5, h - bh + 0.4 + j * 0.8, 0.25, 0.35, darker(col, 0.25), 0.012))
        if rnd.random() < 0.6:
            tx = x + rnd.uniform(0.2, bw - 0.6)
            cv.add(R(tx, h - bh - 0.55, 0.5, 0.55, "#2A2A30", 0.015, 0.06))
        x += bw + rnd.uniform(0, 0.3)
    return cv


def terrace_floor(w=20.0, d=16.0):
    cv = Canvas(w, d, 50, lwk=1.2)
    rnd = random.Random(3)
    for j in range(int(d / 0.5) + 1):
        for i in range(int(w / 0.5) + 1):
            cv.add(R(i * 0.5, j * 0.5, 0.5, 0.5, mix("#C9B8A2", "#B8A68E", rnd.random()), 0.006, ink="#9E8D76"))
    for i in range(40):                                                               # cut kite strings + a fallen kite
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        cv.add(P("M %.3f %.3f q %.3f %.3f %.3f %.3f" % (x, y, rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-2, 2), rnd.uniform(-2, 2)), "none", 0.015, "#E8B0C0"))
    return cv


def parapet_wall(length=18.0, h=1.1, seed=2, col="#E9DCC6"):
    cv = Canvas(length, h, 60, lwk=1.2)
    cv.add(R(0, 0, length, h, col, 0.02) + R(0, 0, length, 0.1, darker(col, 0.12), 0.02))
    rnd = random.Random(seed)
    for i in range(int(length / 1.5)):
        x = 0.7 + i * 1.5
        cv.add(P(poly([(x - 0.2, h - 0.35), (x + 0.2, h - 0.35), (x + 0.16, h), (x - 0.16, h)]), "#C8673A", 0.012))
        for j in range(5):
            cv.add(leaf(x + rnd.uniform(-0.15, 0.15), h - 0.4, rnd.uniform(0.2, 0.3), rnd.uniform(-160, -20), "#5FA35A"))
    return cv


def gali_back(w=20.0, h=8.0, side=False, seed=5):
    """old houses with balconies and doors, splashed with Holi colour, marigold strings"""
    cv = Canvas(w, h, 60, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0, w, h, "#9FD8F5", 0))
    x = 0.0
    while x < w:
        bw = rnd.uniform(2.6, 3.6)
        col = rnd.choice(("#F2D3A8", "#E9C4C9", "#CFE3D4", "#F6E6B8", "#D6D9F0", "#F0C8A0"))
        top = rnd.uniform(0.3, 1.2)
        cv.add(R(x, top, bw, h - top, col, 0.03))
        cv.add(R(x, top, bw, 0.2, darker(col, 0.15), 0.02))
        dx = x + bw / 2
        cv.add(P("M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z" % (dx - 0.5, h, dx - 0.5, h - 1.9, dx, h - 2.5, dx + 0.5, h - 1.9, dx + 0.5, h),
                 rnd.choice(("#2E6B8A", "#8B1E3F", "#1E7A46", "#6B3E2E")), 0.025))
        for wy in (top + 0.8, top + 2.3):
            for k in (-1, 1):
                wx = dx + k * bw * 0.28
                cv.add(R(wx - 0.3, wy, 0.6, 0.8, "#3B4A5A", 0.02, 0.02) + R(wx - 0.4, wy + 0.8, 0.8, 0.1, darker(col, 0.2), 0.015))
        cv.add(R(x + 0.2, top + 1.75, bw - 0.4, 0.08, "#3a3540", 0.01))
        for k in range(int((bw - 0.4) / 0.15)):
            cv.add(L(x + 0.25 + k * 0.15, top + 1.83, x + 0.25 + k * 0.15, top + 2.15, "#3a3540", 0.012))
        x += bw
    for i in range(60):                                                                 # colour splashes
        cx, cy, r = rnd.uniform(0, w), rnd.uniform(h * 0.4, h - 0.2), rnd.uniform(0.15, 0.5)
        c = rnd.choice(HOLI)
        cv.add(C(cx, cy, r, c, 0, extra='opacity="0.8"'))
        for k in range(5):
            a = rnd.uniform(0, 6.28)
            cv.add(C(cx + math.cos(a) * r * 1.5, cy + math.sin(a) * r * 1.5, r * 0.2, c, 0, extra='opacity="0.8"'))
    if not side:
        for (x0, x1, y0) in ((0.0, w * 0.55, 0.5), (w * 0.45, w, 0.4)):                 # marigold strings
            for i in range(int((x1 - x0) / 0.12)):
                t = i / ((x1 - x0) / 0.12)
                xx = x0 + (x1 - x0) * t
                yy = y0 + 0.8 * math.sin(math.pi * t)
                cv.add(C(xx, yy, 0.07, "#F39C1F" if i % 3 else "#FFC93C", 0.008))
    return cv


def lane_floor(w=20.0, d=18.0, holi=True):
    cv = Canvas(w, d, 50, lwk=1.2)
    rnd = random.Random(9)
    cv.add(R(0, 0, w, d, "#C9B79B", 0))
    for j in range(int(d / 0.45) + 1):
        for i in range(int(w / 0.9) + 1):
            cv.add(R(i * 0.9 + (0.45 if j % 2 else 0), j * 0.45, 0.88, 0.43, mix("#C9B79B", "#B8A68E", rnd.random()), 0.008, 0.06, ink="#9E8D76"))
    if holi:
        for i in range(80):
            cx, cy, r = rnd.uniform(0, w), rnd.uniform(0, d), rnd.uniform(0.2, 0.7)
            c = rnd.choice(HOLI)
            cv.add(E(cx, cy, r * 1.3, r, c, 0, extra='opacity="0.75"'))
    return cv


def eid_back(w=40.0, h=14.0):
    """a dusk sky with a crescent moon over arches and domes, lantern-lit"""
    cv = Canvas(w, h, 40, lwk=1.4)
    cv.add(R(0, 0, w, h, cv.lin([(0, "#2A1F5A", 1), (0.55, "#6B4A8A", 1), (0.85, "#E39A7A", 1), (1, "#F6C890", 1)]), 0))
    rnd = random.Random(21)
    for i in range(90):
        cv.add(C(rnd.uniform(0, w), rnd.uniform(0, h * 0.45), 0.03, "#FFF6D6", 0, extra='opacity="%.2f"' % rnd.uniform(0.4, 1)))
    cv.add(C(w * 0.7, h * 0.18, 1.2, cv.rad([(0, "#FFF3C4", 0.5), (1, "#FFF3C4", 0)]), 0))
    cv.add('<circle cx="%.3f" cy="%.3f" r="0.55" fill="#FFF0B8" stroke="%s" stroke-width="0.04"/>' % (w * 0.7, h * 0.18, INK))
    cv.add('<circle cx="%.3f" cy="%.3f" r="0.48" fill="#3B2E6B"/>' % (w * 0.7 + 0.25, h * 0.18 - 0.1))
    x = 0.0
    while x < w:
        bw = rnd.uniform(3.0, 4.5)
        col = rnd.choice(("#E9D6C0", "#DCC4A8", "#F0E0C8"))
        top = h - rnd.uniform(4.0, 6.0)
        cv.add(R(x, top, bw, h - top, col, 0.03))
        for k in range(3):
            ax = x + (k + 0.5) * bw / 3
            cv.add(P("M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z" % (ax - 0.4, h, ax - 0.4, h - 1.6, ax, h - 2.3, ax + 0.4, h - 1.6, ax + 0.4, h),
                     "#5A3A6A", 0.02))
            cv.add(C(ax, h - 1.4, 0.18, "#FFD27A", 0, extra='opacity="0.7"'))
        if rnd.random() < 0.45:
            dx = x + bw / 2
            cv.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (dx - 1.0, top, dx - 1.0, top - 1.4, dx, top - 1.6, dx + 1.0, top - 1.4, dx + 1.0, top),
                     "#F6E6C8", 0.03))
            cv.add(L(dx, top - 1.6, dx, top - 2.0, GOLD, 0.04))
        x += bw
    return cv


def eid_side(length=18.0, h=6.0, seed=3):
    cv = Canvas(length, h, 50, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0, length, h, "#E9D6C0", 0))
    for k in range(int(length / 2.4)):
        x = 0.4 + k * 2.4
        cv.add(P("M %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Z" % (x, h, x, h - 2.2, x + 0.9, h - 3.0, x + 1.8, h - 2.2, x + 1.8, h),
                 rnd.choice(("#5A3A6A", "#2E6B8A", "#1E7A46")), 0.025))
        cv.add(R(x + 0.2, h - 1.2, 1.4, 0.5, "#FFD27A", 0.015, extra='opacity="0.85"'))
        cv.add(C(x + 0.9, h - 3.4, 0.2, rnd.choice(("#FFD27A", "#FF8F5A", "#7FC3AA")), 0.02))
    return cv
