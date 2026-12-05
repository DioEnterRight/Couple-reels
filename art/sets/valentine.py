"""Valentine's Week art (7-14 Feb): four sets + the props Abhishek and Vidhi hold in their hands.

Sets (3D, tools/stage3d.py, built by build_sets.py):
  rose_garden     day   - rose hedges, a heart-shaped rose frame, a white bench, a rose cart, heart balloons
  rooftop         night - city lights, fairy-light poles, candles, a rose-petal heart on the deck, cake table
  gift_shop       day   - shelves of plush teddies, chocolate boxes and gifts, rose buckets, card racks, a giant teddy
  valentine_cafe  night - candle-lit tables for two, heart balloons, rose vases, a heart neon (seated, like restaurant)
Hand props (assets/sets/props/hand/<name>.png, data/props.json says size, grip point and how it is held):
  rose, rose_yellow, bouquet, ring_box, choco_box, choco_bar, teddy, teddy_big, heart_balloon, gift_box, letter,
  hug_card, phone, promise_jar
Same chibi style as everything else: warm ink outline, flat colours, one shade, soft highlights.
No animals (a teddy is a stitched plush toy: button eyes, seams, a heart patch), no brands, no real places.
"""
import math
import random

from setkit import (INK, LWS, C, Canvas, E, L, P, R, Sprite, T, bulbs, darker, leaf, lighter, mix, poly, rose, sky)

LW2 = 0.02
RED, PINK, BLUSH, WINE, GOLD = "#C8102E", "#F28DB2", "#F6C1D4", "#7A1028", "#E8B64C"
ROSE_COLS = ("#C8102E", "#E0284F", "#F28DB2", "#FFFFFF", "#FF7A9C")


def heart_d(x, y, r):
    """heart path centred at (x, y), r = half width (y down)"""
    return ("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f "
            "C %.4f %.4f %.4f %.4f %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f Z"
            % (x, y + r * 0.95, x - r * 0.55, y + r * 0.55, x - r * 1.05, y + r * 0.15, x - r * 1.0, y - r * 0.35,
               x - r * 0.95, y - r * 0.95, x - r * 0.15, y - r * 1.0, x, y - r * 0.45,
               x + r * 0.15, y - r * 1.0, x + r * 0.95, y - r * 0.95, x + r * 1.0, y - r * 0.35,
               x + r * 1.05, y + r * 0.15, x + r * 0.55, y + r * 0.55, x, y + r * 0.95))


def heart(x, y, r, col, lw=None, shine=True):
    lw = r * 0.09 if lw is None else lw
    s = P(heart_d(x, y, r), col, lw)
    if shine:
        s += ('<path d="M %.4f %.4f q %.4f %.4f %.4f %.4f" stroke="#ffffff" stroke-width="%.4f" fill="none" '
              'stroke-linecap="round" opacity="0.6"/>' % (x - r * 0.62, y - r * 0.2, r * 0.05, -r * 0.4, r * 0.35, -r * 0.5, r * 0.13))
    return s


def heart_pts(cx, cy, r, n):
    """n points around a heart outline (for flower frames, light strings)"""
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        out.append((cx + x * r / 16, cy + y * r / 16))
    return out


def rose_side(x, y, r, col):
    """a rose bloom seen from the side (cup + spiral), stem end at the bottom"""
    dk, lt = darker(col, 0.28), lighter(col, 0.35)
    s = [P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f Z"
           % (x - r, y - r * 0.25, x - r * 1.05, y + r * 0.95, x + r * 1.05, y + r * 0.95, x + r, y - r * 0.25,
              x + r * 0.55, y - r * 0.85, x - r * 0.55, y - r * 0.85, x - r, y - r * 0.25), col, r * 0.1)]
    s.append(P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f" % (x - r * 0.7, y - r * 0.15, x - r * 0.5, y + r * 0.6, x + r * 0.3, y + r * 0.65, x + r * 0.55, y - r * 0.1), "none", r * 0.08, dk))
    s.append(P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f" % (x - r * 0.45, y - r * 0.45, x - r * 0.1, y - r * 0.75, x + r * 0.5, y - r * 0.55, x + r * 0.2, y - r * 0.15), "none", r * 0.08, dk))
    s.append(P("M %.4f %.4f q %.4f %.4f %.4f %.4f" % (x - r * 0.15, y - r * 0.3, r * 0.2, -r * 0.2, r * 0.3, 0), "none", r * 0.07, dk))
    s.append(E(x - r * 0.45, y + r * 0.05, r * 0.12, r * 0.25, lt, 0, extra='opacity="0.7"'))
    s.append(P("M %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f Z"                                 # sepals
               % (x - r * 0.55, y + r * 0.55, x - r * 0.15, y + r * 0.85, x, y + r * 1.15, x + r * 0.15, y + r * 0.85, x + r * 0.55, y + r * 0.55),
               "#4E9A4A", r * 0.07))
    return "".join(s)


def sparkle(x, y, r, col="#FFFFFF"):
    return P("M %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f Z"
             % (x, y - r, x + r * 0.22, y - r * 0.22, x + r, y, x + r * 0.22, y + r * 0.22, x, y + r, x - r * 0.22, y + r * 0.22, x - r, y, x - r * 0.22, y - r * 0.22),
             col, r * 0.08)


def bow(x, y, s, col):
    dk = darker(col, 0.25)
    return (P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f Z" % (x, y, x - s * 1.2, y - s * 0.9, x - s * 1.4, y + s * 0.6, x, y + s * 0.1), col, s * 0.08)
            + P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f Z" % (x, y, x + s * 1.2, y - s * 0.9, x + s * 1.4, y + s * 0.6, x, y + s * 0.1), col, s * 0.08)
            + P("M %.4f %.4f l %.4f %.4f l %.4f %.4f Z M %.4f %.4f l %.4f %.4f l %.4f %.4f Z"
                % (x - s * 0.1, y + s * 0.15, -s * 0.45, s * 1.1, s * 0.35, -s * 0.15, x + s * 0.1, y + s * 0.15, s * 0.45, s * 1.1, -s * 0.35, -s * 0.15), dk, s * 0.07)
            + E(x, y + s * 0.05, s * 0.28, s * 0.3, dk, s * 0.07))


# ============================================================================================ hand props
def hp_rose(col=RED):
    sp = Sprite(0.22, 0.58, 1500)
    x = 0.11
    sp.add(P("M %.4f 0.57 C %.4f 0.42 %.4f 0.28 %.4f 0.13" % (x - 0.005, x + 0.02, x - 0.02, x), "none", 0.03, INK))
    sp.add(P("M %.4f 0.57 C %.4f 0.42 %.4f 0.28 %.4f 0.13" % (x - 0.005, x + 0.02, x - 0.02, x), "none", 0.018, "#3F7A3A"))
    for y, k in ((0.38, -1), (0.27, 1)):
        sp.add(leaf(x + k * 0.005, y, 0.09, -90 + k * 55, "#5FA35A"))
    for y in (0.46, 0.33, 0.22):
        sp.add(P("M %.4f %.4f l 0.022 -0.012 l -0.016 0.02 Z" % (x + 0.006, y), "#3F7A3A", 0.004))
    sp.add(rose_side(x, 0.085, 0.075, col))
    return sp


def hp_bouquet():
    sp = Sprite(0.5, 0.62, 1100)
    cx = 0.25
    sp.add(P("M 0.05 0.22 L 0.45 0.22 L 0.3 0.6 L 0.2 0.6 Z", "#F7E3D1", 0.01))                   # kraft wrap (back)
    rnd = random.Random(7)
    for i in range(14):
        sp.add(leaf(cx + rnd.uniform(-0.17, 0.17), 0.2 + rnd.uniform(-0.03, 0.05), rnd.uniform(0.07, 0.1), rnd.uniform(-160, -20), rnd.choice(["#4E9A4A", "#5FA35A"])))
    pts = [(cx, 0.1), (cx - 0.1, 0.13), (cx + 0.1, 0.13), (cx - 0.16, 0.2), (cx + 0.16, 0.2), (cx - 0.05, 0.19), (cx + 0.06, 0.2),
           (cx, 0.03), (cx - 0.11, 0.05), (cx + 0.11, 0.05)]
    for i, (x, y) in enumerate(sorted(pts, key=lambda p: p[1])):
        sp.add(rose(x, y, 0.055, (RED, "#E0284F", PINK)[i % 3]))
    for x, y in ((cx - 0.19, 0.12), (cx + 0.19, 0.11), (cx - 0.02, 0.0)):                             # baby's-breath dots
        for k in range(5):
            sp.add(C(x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), 0.009, "#FFFFFF", 0.002))
    sp.add(P("M 0.02 0.2 L 0.2 0.34 L 0.26 0.6 L 0.21 0.6 Z", "#F6C1D4", 0.01))                     # pink paper wings
    sp.add(P("M 0.48 0.2 L 0.3 0.34 L 0.24 0.6 L 0.29 0.6 Z", "#F9D6E2", 0.01))
    sp.add(bow(cx, 0.42, 0.05, RED))
    return sp


def hp_ring_box():
    sp = Sprite(0.2, 0.2, 2000)
    sp.add(P("M 0.03 0.03 L 0.17 0.03 L 0.17 0.09 L 0.03 0.09 Z", WINE, 0.006))                        # open lid
    sp.add(R(0.04, 0.04, 0.12, 0.045, "#F6EFE6", 0.004, 0.01))
    sp.add(P("M 0.02 0.1 L 0.18 0.1 L 0.18 0.19 L 0.02 0.19 Z", RED, 0.006))                           # box
    sp.add(R(0.02, 0.1, 0.16, 0.025, darker(RED, 0.2), 0.004))
    sp.add(E(0.1, 0.105, 0.028, 0.032, "none", 0.007, ink=GOLD))                                        # the ring
    sp.add(E(0.1, 0.105, 0.028, 0.032, "none", 0.003, ink=INK))
    sp.add(P("M 0.088 0.072 L 0.112 0.072 L 0.12 0.08 L 0.1 0.095 L 0.08 0.08 Z", "#DFF4FF", 0.003))   # stone
    for x, y, r in ((0.135, 0.06, 0.016), (0.065, 0.065, 0.011), (0.12, 0.035, 0.009)):
        sp.add(sparkle(x, y, r))
    return sp


def hp_choco_box():
    sp = Sprite(0.4, 0.36, 1200)
    sp.add(P(heart_d(0.2, 0.2, 0.17), darker(RED, 0.25), 0.012))                                       # box side
    sp.add(heart(0.2, 0.17, 0.17, RED, 0.012))                                                           # lid
    sp.add('<path d="%s" fill="none" stroke="%s" stroke-width="0.028"/>' % ("M 0.2 0.04 L 0.2 0.33", GOLD))
    sp.add('<path d="%s" fill="none" stroke="%s" stroke-width="0.028"/>' % ("M 0.04 0.15 C 0.12 0.18 0.28 0.18 0.36 0.15", GOLD))
    sp.add(bow(0.2, 0.15, 0.045, GOLD))
    return sp


def hp_choco_bar():
    sp = Sprite(0.16, 0.3, 1500)
    sp.add(R(0.025, 0.03, 0.11, 0.08, "#C9CED8", 0.005, 0.005))                                         # foil
    for i in range(3):
        sp.add(R(0.035 + i * 0.033, 0.035, 0.028, 0.05, "#6B3E2E", 0.004, 0.004))
    sp.add(R(0.02, 0.09, 0.12, 0.2, "#8B1E3F", 0.006, 0.01))                                            # wrapper
    sp.add(R(0.02, 0.15, 0.12, 0.06, "#F6EFE6", 0.004))
    sp.add(heart(0.08, 0.18, 0.022, RED, 0.003))
    sp.add(T(0.08, 0.27, "choco", 0.026, "#FFE29A", weight="700"))
    return sp


def hp_teddy(h=0.46, col="#E7C39A", patch=RED, ribbon=PINK, ppm=1100):
    """a stitched plush toy: round head, round ears, sewn smile, button eyes, a heart patch in its paws"""
    w = h * 0.86
    sp = Sprite(w, h, ppm)
    k = h / 0.46
    cx = w / 2
    dk, lt = darker(col, 0.18), lighter(col, 0.3)
    S = lambda v: v * k                                                                               # noqa: E731
    for sx in (-1, 1):                                                                               # feet + legs
        sp.add(E(cx + sx * S(0.085), h - S(0.05), S(0.07), S(0.05), col, S(0.008)))
        sp.add(E(cx + sx * S(0.085), h - S(0.05), S(0.04), S(0.028), lt, 0))
    sp.add(E(cx, h - S(0.15), S(0.15), S(0.13), col, S(0.008)))                                       # body
    sp.add(E(cx, h - S(0.14), S(0.09), S(0.08), lt, 0))
    for sx in (-1, 1):                                                                               # ears
        sp.add(C(cx + sx * S(0.11), S(0.075), S(0.05), col, S(0.008)) + C(cx + sx * S(0.11), S(0.075), S(0.027), lighter(patch, 0.55), 0))
    sp.add(C(cx, S(0.16), S(0.13), col, S(0.008)))                                                    # head
    sp.add('<path d="M %.4f %.4f L %.4f %.4f" stroke="%s" stroke-width="%.4f" stroke-dasharray="%.4f %.4f"/>'
           % (cx, S(0.04), cx, S(0.12), dk, S(0.004), S(0.012), S(0.008)))                           # seam
    sp.add(E(cx, S(0.205), S(0.055), S(0.042), lt, S(0.006)))                                         # muzzle
    sp.add(E(cx, S(0.19), S(0.018), S(0.013), "#3b2620", 0))
    sp.add(P("M %.4f %.4f q %.4f %.4f %.4f 0 q %.4f %.4f %.4f 0" % (cx - S(0.025), S(0.215), S(0.0125), S(0.015), S(0.025), S(0.0125), S(0.015), S(0.025)), "none", S(0.005)))
    for sx in (-1, 1):                                                                               # button eyes
        sp.add(C(cx + sx * S(0.048), S(0.15), S(0.016), "#2a1d18", S(0.003)) + C(cx + sx * S(0.048) - S(0.005), S(0.145), S(0.005), "#ffffff", 0))
        sp.add(C(cx + sx * S(0.085), S(0.2), S(0.017), "#F59AB2", 0, extra='opacity="0.6"'))
    sp.add(heart(cx, h - S(0.17), S(0.07), patch, S(0.006)))                                          # heart patch
    for sx in (-1, 1):                                                                               # paws on the heart
        sp.add(E(cx + sx * S(0.075), h - S(0.18), S(0.04), S(0.05), col, S(0.007)))
    sp.add(bow(cx, S(0.29), S(0.035), ribbon))
    return sp


def hp_balloon(col=RED):
    sp = Sprite(0.5, 1.5, 700)
    cx = 0.25
    sp.add(P("M %.4f 1.49 C %.4f 1.2 %.4f 0.9 %.4f 0.47" % (cx, cx + 0.06, cx - 0.06, cx), "none", 0.008, "#8a7a70"))
    sp.add(heart(cx, 0.24, 0.22, col, 0.014))
    sp.add(P("M %.4f 0.45 l -0.025 0.035 l 0.05 0 Z" % cx, darker(col, 0.2), 0.006))
    sp.add(E(cx - 0.1, 0.13, 0.035, 0.06, "#ffffff", 0, extra='opacity="0.45" transform="rotate(-30 %.4f 0.13)"' % (cx - 0.1)))
    return sp


def hp_gift_box(col=PINK, ribbon=RED):
    sp = Sprite(0.36, 0.38, 1200)
    sp.add(R(0.04, 0.16, 0.28, 0.21, col, 0.01, 0.01))
    sp.add(R(0.02, 0.11, 0.32, 0.07, lighter(col, 0.15), 0.01, 0.01))
    sp.add(R(0.165, 0.11, 0.03, 0.26, ribbon, 0.006))
    sp.add(R(0.04, 0.24, 0.28, 0.03, ribbon, 0.006))
    for x, y in ((0.09, 0.3), (0.26, 0.21)):
        sp.add(heart(x, y, 0.025, "#ffffff", 0.004, shine=False))
    sp.add(bow(0.18, 0.09, 0.06, ribbon))
    return sp


def hp_letter():
    sp = Sprite(0.3, 0.22, 1300)
    sp.add(R(0.01, 0.02, 0.28, 0.19, "#FFF6EA", 0.008, 0.01))
    sp.add(P("M 0.01 0.02 L 0.15 0.12 L 0.29 0.02", "none", 0.008))
    sp.add(P("M 0.01 0.21 L 0.11 0.11 M 0.29 0.21 L 0.19 0.11", "none", 0.006, "#C9B8A6"))
    sp.add(heart(0.15, 0.12, 0.035, RED, 0.005))
    return sp


def hp_card(text="HUG COUPON", sub="valid forever", col=BLUSH):
    sp = Sprite(0.34, 0.24, 1300)
    sp.add(R(0.01, 0.01, 0.32, 0.22, col, 0.008, 0.02))
    sp.add(R(0.025, 0.025, 0.29, 0.19, "none", 0.004, 0.015, ink=RED, extra='stroke-dasharray="0.012 0.008"'))
    sp.add(T(0.17, 0.1, text, 0.036, RED, weight="800"))
    sp.add(T(0.17, 0.155, sub, 0.022, "#8B1E3F", weight="600"))
    sp.add(heart(0.065, 0.185, 0.02, RED, 0.003) + heart(0.275, 0.185, 0.02, RED, 0.003))
    return sp


def hp_phone():
    sp = Sprite(0.14, 0.26, 1600)
    sp.add(R(0.01, 0.01, 0.12, 0.24, "#F28DB2", 0.007, 0.02))
    sp.add(R(0.02, 0.025, 0.1, 0.205, "#20243A", 0.003, 0.01))
    for i, (x, w_, col) in enumerate(((0.028, 0.06, "#FFFFFF"), (0.052, 0.06, "#FF8FC4"), (0.028, 0.05, "#FFFFFF"), (0.045, 0.067, "#FF8FC4"))):
        sp.add(R(x, 0.05 + i * 0.04, w_, 0.026, col, 0, 0.01))
    sp.add(heart(0.09, 0.205, 0.012, RED, 0.002, shine=False))
    return sp


def hp_promise_jar():
    sp = Sprite(0.26, 0.34, 1300)
    sp.add(R(0.06, 0.02, 0.14, 0.05, GOLD, 0.006, 0.01))                                               # lid
    sp.add(P("M 0.05 0.07 L 0.21 0.07 Q 0.25 0.12 0.24 0.3 Q 0.24 0.33 0.2 0.33 L 0.06 0.33 Q 0.02 0.33 0.02 0.3 Q 0.01 0.12 0.05 0.07 Z",
             "#EAF6FA", 0.008, extra='fill-opacity="0.75"'))
    rnd = random.Random(3)
    for i in range(16):                                                                              # folded paper hearts
        x, y = rnd.uniform(0.06, 0.2), rnd.uniform(0.15, 0.31)
        sp.add(heart(x, y, 0.017, rnd.choice((RED, PINK, "#FFC93C", "#FFFFFF", "#FF7A9C")), 0.003, shine=False))
    sp.add(bow(0.13, 0.08, 0.03, RED))
    sp.add(P("M 0.045 0.12 Q 0.035 0.2 0.045 0.29", "none", 0.008, "#ffffff"))
    return sp


HAND_PROPS = {"rose": (hp_rose, {}), "rose_yellow": (hp_rose, {"col": "#FFC93C"}), "bouquet": (hp_bouquet, {}),
              "ring_box": (hp_ring_box, {}), "choco_box": (hp_choco_box, {}), "choco_bar": (hp_choco_bar, {}),
              "teddy": (hp_teddy, {}), "teddy_big": (hp_teddy, {"h": 1.25, "col": "#F6C1D4", "patch": RED, "ribbon": RED, "ppm": 520}),
              "heart_balloon": (hp_balloon, {}), "gift_box": (hp_gift_box, {}), "letter": (hp_letter, {}),
              "hug_card": (hp_card, {}), "phone": (hp_phone, {}), "promise_jar": (hp_promise_jar, {})}


# ============================================================================================ set pieces (sprites)
def rose_bush(h=1.1, seed=1, cols=(RED, "#E0284F", PINK)):
    w = h * 1.3
    sp = Sprite(w, h, 200, lwk=1.1)
    rnd = random.Random(seed)
    blobs = [(w * 0.5, h * 0.5, w * 0.46, h * 0.45), (w * 0.28, h * 0.62, w * 0.28, h * 0.36), (w * 0.72, h * 0.6, w * 0.27, h * 0.38)]
    for x, y, rx, ry in blobs:
        sp.add(E(x, y, rx, ry, "#4E9A4A", LW2))
    for x, y, rx, ry in blobs:
        sp.add(E(x - rx * 0.2, y - ry * 0.25, rx * 0.6, ry * 0.45, "#5FA35A", 0))
    for i in range(int(18 * h)):
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0, 0.85)
        x, y = w * 0.5 + math.cos(a) * rr * w * 0.42, h * 0.5 + math.sin(a) * rr * h * 0.38
        sp.add(leaf(x, y, h * 0.08, rnd.uniform(0, 360), rnd.choice(["#3F8A44", "#6DB24E"])))
    for i in range(int(14 * h)):
        a, rr = rnd.uniform(0, 6.28), rnd.uniform(0.1, 0.9)
        x, y = w * 0.5 + math.cos(a) * rr * w * 0.42, h * 0.48 + math.sin(a) * rr * h * 0.36
        sp.add(rose(x, y, h * 0.055, rnd.choice(cols)))
    return sp


def heart_frame(w=3.2, h=3.6, cols=(RED, "#E0284F", PINK, "#FFFFFF")):
    """the photo spot: a big heart of roses on a white stand, fairy lights woven through"""
    sp = Sprite(w, h, 130, lwk=1.2)
    cx, cy, r = w / 2, 1.45, 1.35
    sp.add(R(cx - 0.06, 2.6, 0.12, h - 2.6, "#F4F1EC", LW2))                                           # stand
    sp.add(E(cx, h - 0.04, 0.55, 0.06, "#E2DDD4", LW2))
    pts = heart_pts(cx, cy, r, 90)
    rnd = random.Random(4)
    for x, y in pts:
        sp.add(leaf(x, y, 0.16, rnd.uniform(0, 360), rnd.choice(["#4E9A4A", "#5FA35A"])))
    for i, (x, y) in enumerate(pts):
        sp.add(rose(x + rnd.uniform(-0.04, 0.04), y + rnd.uniform(-0.04, 0.04), 0.085, cols[i % len(cols)]))
    for i, (x, y) in enumerate(heart_pts(cx, cy, r * 0.86, 40)):                                       # warm bulbs
        sp.add(C(x, y, 0.03, "#FFE29A", 0.008))
    return sp


def bench(w=1.9, h=1.05):
    sp = Sprite(w, h, 220, lwk=1.1)
    wh, sh = "#F6F3EE", "#D8D2C8"
    for x in (0.18, w - 0.18):
        sp.add(R(x - 0.04, 0.3, 0.08, h - 0.3, wh, LW2, 0.02))
    sp.add(R(0.05, 0.58, w - 0.1, 0.1, wh, LW2, 0.02))
    sp.add(R(0.05, 0.68, w - 0.1, 0.04, sh, 0.01))
    sp.add(R(0.1, 0.08, w - 0.2, 0.06, wh, LW2, 0.02))
    for i in range(5):
        x = 0.35 + i * (w - 0.7) / 4
        sp.add(heart(x, 0.33, 0.11, "none" if i % 2 else "none", 0.025, shine=False).replace('fill="none"', 'fill="none"'))
    for x in (0.12, w - 0.12):
        sp.add(R(x - 0.035, 0.05, 0.07, 0.6, wh, LW2, 0.02))
    return sp


def rose_cart(w=1.9, h=2.4):
    sp = Sprite(w, h, 200, lwk=1.1)
    cx = w / 2
    for x in (0.18, w - 0.18):                                                                       # awning poles
        sp.add(R(x - 0.025, 0.35, 0.05, 1.45, "#8a6a4a", 0.01))
    for i in range(8):                                                                               # striped awning
        x0 = i * w / 8
        sp.add(P(poly([(x0, 0.12), (x0 + w / 8, 0.12), (x0 + w / 8, 0.42), (x0, 0.42)]), RED if i % 2 else "#FFFFFF", 0.012))
    for i in range(8):
        x0 = i * w / 8
        sp.add(P("M %.3f 0.42 q %.3f 0.1 %.3f 0" % (x0, w / 16, w / 8), RED if i % 2 else "#FFFFFF", 0.012))
    sp.add(R(0.02, 0.06, w - 0.04, 0.08, "#8a6a4a", 0.012, 0.02))
    sp.add(R(0.08, 1.45, w - 0.16, 0.55, "#C98B5A", LW2, 0.03))                                       # cart body
    sp.add(R(0.08, 1.45, w - 0.16, 0.1, "#A8703F", 0.012))
    sp.add(R(cx - 0.42, 1.62, 0.84, 0.26, "#FFF6EA", 0.012, 0.03))
    sp.add(T(cx - 0.06, 1.81, "GULAB", 0.16, RED, weight="800") + heart(cx + 0.3, 1.75, 0.05, RED, 0.006, shine=False))
    for x in (0.4, w - 0.4):
        sp.add(C(x, 2.12, 0.26, "#3a3540", LW2) + C(x, 2.12, 0.08, "#C9CED8", 0.012))
    rnd = random.Random(9)
    for k, col in enumerate((RED, PINK, "#FFFFFF", "#FFC93C", "#E0284F")):                           # buckets of roses
        x = 0.28 + k * (w - 0.56) / 4
        sp.add(P(poly([(x - 0.15, 1.12), (x + 0.15, 1.12), (x + 0.12, 1.45), (x - 0.12, 1.45)]), "#C9CED8", 0.012))
        for j in range(6):
            sp.add(leaf(x + rnd.uniform(-0.12, 0.12), 1.08 + rnd.uniform(-0.05, 0.03), 0.08, rnd.uniform(-170, -10), "#5FA35A"))
        for j in range(7):
            sp.add(rose(x + rnd.uniform(-0.12, 0.12), 1.0 + rnd.uniform(-0.12, 0.08), 0.05, col))
    return sp


def balloon_bunch(h=2.6, cols=(RED, PINK, "#E0284F", "#FFFFFF", BLUSH), seed=2):
    w = 1.3
    sp = Sprite(w, h, 170, lwk=1.1)
    rnd = random.Random(seed)
    base = (w / 2, h - 0.12)
    sp.add(R(base[0] - 0.12, h - 0.2, 0.24, 0.2, RED, 0.012, 0.03) + heart(base[0], h - 0.1, 0.05, "#FFFFFF", 0.006, shine=False))
    tops = []
    for i in range(7):
        tops.append((rnd.uniform(0.22, w - 0.22), rnd.uniform(0.25, 1.0)))
    for (x, y) in tops:
        sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f" % (base[0], base[1] - 0.1, (x + base[0]) / 2 + rnd.uniform(-0.1, 0.1), (y + base[1]) / 2, x, y + 0.2), "none", 0.008, "#8a7a70"))
    for i, (x, y) in enumerate(sorted(tops, key=lambda p: p[1])):
        sp.add(heart(x, y, 0.2, cols[i % len(cols)], 0.014))
    return sp


def lantern(h=0.5, glow="#FFD27A"):
    sp = Sprite(0.32, h, 400)
    sp.add(R(0.04, 0.1, 0.24, h - 0.12, "#3a3540", 0.01, 0.02))
    sp.add(R(0.07, 0.14, 0.18, h - 0.2, "#FFF1C4", 0.006, 0.01))
    sp.add(E(0.16, h - 0.16, 0.035, 0.06, glow, 0) + C(0.16, h - 0.2, 0.08, glow, 0, extra='opacity="0.4"'))
    sp.add(P("M 0.04 0.1 L 0.16 0.02 L 0.28 0.1 Z", "#3a3540", 0.01) + P("M 0.12 0.03 q 0.04 -0.05 0.08 0", "none", 0.012, "#3a3540"))
    return sp


def candles(n=3, h=0.36):
    sp = Sprite(0.5, h, 420)
    for i in range(n):
        x, hh = 0.1 + i * 0.15, h * (0.55 + 0.25 * ((i * 7) % 3) / 2)
        sp.add(R(x - 0.05, h - hh + 0.06, 0.1, hh - 0.06, "#FFF6EA", 0.008, 0.01))
        sp.add(L(x, h - hh + 0.06, x, h - hh + 0.03, INK, 0.006))
        sp.add(P("M %.3f %.3f q -0.025 -0.04 0 -0.08 q 0.025 0.04 0 0.08 Z" % (x, h - hh + 0.04), "#FFB238", 0.004))
    return sp


def cushion_pair():
    sp = Sprite(1.6, 0.42, 260)
    for x, col in ((0.42, RED), (1.18, PINK)):
        sp.add(P("M %.3f 0.4 Q %.3f 0.02 %.3f 0.12 Q %.3f 0.02 %.3f 0.4 Z" % (x - 0.36, x - 0.4, x, x + 0.4, x + 0.36), col, LW2))
        sp.add(heart(x, 0.24, 0.07, "#FFFFFF", 0.008, shine=False))
    return sp


def cake_table(h=0.95):
    """a small round table: a two-tier heart cake on a stand, two glasses, a rose vase"""
    sp = Sprite(1.1, h + 0.55, 260, lwk=1.1)
    top = 0.55
    sp.add(P("M 0.12 %.3f L 0.98 %.3f L 1.06 %.3f L 0.04 %.3f Z" % (top + 0.04, top + 0.04, top + h, top + h), "#FBF7F2", LW2))
    sp.add(E(0.55, top + 0.04, 0.46, 0.06, "#FFFFFF", LW2))
    for i in range(1, 6):
        x = 0.12 + i * 0.86 / 6
        sp.add(L(x, top + 0.1, x + (x - 0.55) * 0.08, top + h - 0.03, "#E8DFD2", 0.01))
    sp.add(E(0.55, top - 0.02, 0.2, 0.025, GOLD, 0.008) + R(0.53, top - 0.06, 0.04, 0.05, GOLD, 0.008))
    sp.add(R(0.39, top - 0.23, 0.32, 0.17, "#F9D6E2", 0.01, 0.02))                                      # tier 1
    sp.add(R(0.45, top - 0.36, 0.2, 0.13, "#FFFFFF", 0.01, 0.02))                                       # tier 2
    for x in (0.43, 0.5, 0.57, 0.64):
        sp.add(C(x, top - 0.23, 0.018, RED, 0.004))
    sp.add(heart(0.55, top - 0.42, 0.07, RED, 0.008))
    for x in (0.17, 0.93):
        sp.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (x - 0.05, top - 0.2, x + 0.05, top - 0.2, x + 0.015, top - 0.08, x - 0.015, top - 0.08), "#FFE3EA", 0.008))
        sp.add(L(x, top - 0.08, x, top - 0.02, INK, 0.008) + E(x, top - 0.01, 0.04, 0.012, "#FFFFFF", 0.006))
    sp.add(P("M 0.24 %.3f L 0.32 %.3f L 0.31 %.3f L 0.25 %.3f Z" % (top - 0.12, top - 0.12, top - 0.01, top - 0.01), "#BFE6F2", 0.006))
    sp.add(rose(0.28, top - 0.17, 0.04, RED))
    return sp


def string_light_pole(h=3.0):
    sp = Sprite(0.3, h, 220)
    sp.add(R(0.12, 0.1, 0.06, h - 0.1, "#3a3540", 0.01, 0.02) + E(0.15, h - 0.03, 0.14, 0.04, "#3a3540", 0.01))
    sp.add(C(0.15, 0.1, 0.05, "#FFE29A", 0.008))
    return sp


def light_canopy(w=8.0, h=1.4, n=5):
    """strings of warm bulbs criss-crossing overhead (hung from the poles)"""
    sp = Sprite(w, h, 120)
    for i in range(n):
        y0 = 0.1 + i * 0.12
        sp.add(bulbs(0.0, y0, w, 0.1 + (n - 1 - i) * 0.12, 0.5 + 0.12 * i, 26, r=0.04))
    return sp


def neon_sign(text="you + me", sub="♥", w=2.4, h=1.0, col="#FF5FA2"):
    sp = Sprite(w, h, 200)
    sp.add(R(0.05, 0.05, w - 0.1, h - 0.1, "#2A1A2E", 0.015, 0.06, extra='fill-opacity="0.55"'))
    for sw, op in ((0.07, 0.25), (0.04, 0.45)):
        sp.add(T(w / 2, h * 0.52, text, h * 0.32, "none", weight="700", family="DejaVu Serif",
                 extra='stroke="%s" stroke-width="%.3f" stroke-opacity="%.2f" font-style="italic"' % (col, sw, op)))
    sp.add(T(w / 2, h * 0.52, text, h * 0.32, "#FFE3F0", weight="700", family="DejaVu Serif", extra='font-style="italic"'))
    sp.add(T(w / 2, h * 0.86, sub, h * 0.26, col, family="DejaVu Sans"))
    return sp


def heart_garland(w=6.0, h=0.9, cols=(RED, PINK, "#FFFFFF", "#E0284F")):
    sp = Sprite(w, h, 150)
    n = 18
    for i in range(n):
        x = (i + 0.5) * w / n
        y = 0.1 + 0.35 * math.sin(math.pi * (i + 0.5) / n)
        sp.add(heart(x, y + 0.12, 0.09, cols[i % len(cols)], 0.012, shine=False))
    pts = [((i + 0.5) * w / n, 0.1 + 0.35 * math.sin(math.pi * (i + 0.5) / n)) for i in range(n)]
    sp.add('<path d="M %s" stroke="%s" stroke-width="0.012" fill="none"/>' % (" L ".join("%.3f %.3f" % p for p in pts), "#8a7a70"))
    return sp


def rose_buckets(w=1.8, h=1.1):
    sp = Sprite(w, h, 220)
    rnd = random.Random(5)
    sp.add(R(0.02, h - 0.38, w - 0.04, 0.36, "#C98B5A", LW2, 0.02))                                   # low stand
    for k, col in enumerate((RED, PINK, "#FFFFFF", "#FFC93C")):
        x = 0.26 + k * (w - 0.52) / 3
        sp.add(P(poly([(x - 0.17, h - 0.72), (x + 0.17, h - 0.72), (x + 0.13, h - 0.38), (x - 0.13, h - 0.38)]), "#C9CED8", 0.012))
        for j in range(6):
            sp.add(leaf(x + rnd.uniform(-0.14, 0.14), h - 0.76 + rnd.uniform(-0.05, 0.03), 0.09, rnd.uniform(-170, -10), "#5FA35A"))
        for j in range(8):
            sp.add(rose(x + rnd.uniform(-0.14, 0.14), h - 0.86 + rnd.uniform(-0.12, 0.08), 0.055, col))
    return sp


def card_rack(h=1.9):
    sp = Sprite(0.9, h, 220)
    sp.add(R(0.4, 0.05, 0.1, h - 0.1, "#C9CED8", 0.01) + E(0.45, h - 0.04, 0.35, 0.05, "#9aa0ad", 0.01))
    rnd = random.Random(8)
    for r in range(5):
        y = 0.1 + r * 0.32
        for sx in (-1, 1):
            col = rnd.choice((BLUSH, "#FFFFFF", "#FFE3EA", "#FDE6B2", "#E3D6F6"))
            x = 0.45 + sx * 0.22
            sp.add(R(x - 0.15, y, 0.3, 0.26, col, 0.01, 0.01))
            sp.add(heart(x, y + 0.13, 0.05, rnd.choice((RED, PINK, "#E0284F")), 0.006, shine=False))
    return sp


def choco_tower(h=1.3):
    """a display tower of heart chocolate boxes"""
    sp = Sprite(1.0, h, 220)
    sp.add(R(0.1, h - 0.08, 0.8, 0.08, "#F4F1EC", 0.01))
    y = h - 0.08
    for i, (w_, col) in enumerate(((0.8, RED), (0.62, PINK), (0.48, "#8B1E3F"), (0.34, RED))):
        hh = 0.24
        sp.add(P(heart_d(0.5, y - hh / 2 - 0.02, w_ / 2), darker(col, 0.25), 0.01))
        sp.add(heart(0.5, y - hh / 2 - 0.06, w_ / 2, col, 0.01))
        sp.add(L(0.5, y - hh - 0.08, 0.5, y - 0.02, GOLD, 0.02))
        y -= hh
    return sp


def giant_teddy():
    return hp_teddy(h=1.55, col="#F6C1D4", patch=RED, ribbon=RED, ppm=260)


# ============================================================================================ textures
def garden_back(w=40.0, h=12.0):
    """day sky, soft trees, a white gazebo, and the rose hedge wall at the bottom"""
    cv = Canvas(w, h, 50, lwk=1.4)
    sub = Canvas(w, h, 50)
    sky(sub, "day", seed=7)
    cv.body += sub.body
    cv.defs += sub.defs
    rnd = random.Random(2)
    for i in range(26):                                                                              # distant trees
        x, r = rnd.uniform(0, w), rnd.uniform(1.0, 1.9)
        y = h - 2.6 - rnd.uniform(0, 0.8)
        cv.add(R(x - 0.08, y, 0.16, 1.4, "#8a6a4a", 0.02) + C(x, y - r * 0.4, r, rnd.choice(["#7CC35B", "#6DB24E", "#8FCB6A"]), 0.03))
    gx = w / 2 + 6.5                                                                                  # gazebo
    cv.add(R(gx - 1.6, h - 4.6, 3.2, 0.2, "#FFFFFF", 0.03))
    for x in (gx - 1.4, gx - 0.5, gx + 0.5, gx + 1.4):
        cv.add(R(x - 0.08, h - 4.4, 0.16, 2.6, "#FFFFFF", 0.025))
    cv.add(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (gx - 1.9, h - 4.6, gx, h - 6.2, gx + 1.9, h - 4.6), "#F6C1D4", 0.03))
    cv.add(heart(gx, h - 6.4, 0.25, RED, 0.03, shine=False))
    hedge_y = h - 1.9                                                                                 # rose hedge wall
    cv.add(R(0, hedge_y, w, 1.9, "#4E9A4A", 0.03))
    for i in range(int(w / 0.55)):
        x = i * 0.55 + rnd.uniform(-0.1, 0.1)
        cv.add(C(x, hedge_y + 0.05, 0.38, rnd.choice(["#4E9A4A", "#5FA35A", "#468F45"]), 0.02))
    for i in range(int(w * 6)):
        x, y = rnd.uniform(0, w), rnd.uniform(hedge_y - 0.2, h - 0.2)
        cv.add(rose(x, y, 0.11, rnd.choice(ROSE_COLS)))
    return cv


def hedge_side(length=24.0, h=2.2, seed=3):
    cv = Canvas(length, h, 70, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0.3, length, h - 0.3, "#4E9A4A", 0.02))
    for i in range(int(length / 0.5)):
        cv.add(C(i * 0.5 + rnd.uniform(-0.1, 0.1), 0.35, 0.34, rnd.choice(["#4E9A4A", "#5FA35A", "#468F45"]), 0.02))
    for i in range(int(length * 9)):
        cv.add(rose(rnd.uniform(0, length), rnd.uniform(0.1, h - 0.15), 0.1, rnd.choice(ROSE_COLS)))
    return cv


def garden_floor(w=40.0, d=36.0, seed=6):
    """lawn + a stone path up the middle + rose petals scattered on it; texture top = far"""
    cv = Canvas(w, d, 36, lwk=1.2)
    rnd = random.Random(seed)
    g1, g2 = "#7CC35B", "#6DB24E"
    cv.add(R(0, 0, w, d, g1, 0))
    for i in range(0, int(w / 3) + 1, 2):
        cv.add(R(i * 3, 0, 3, d, g2, 0, extra='opacity="0.5"'))
    for i in range(1800):
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        cv.add('<path d="M %.3f %.3f l -0.03 -0.12 M %.3f %.3f l 0.04 -0.11" stroke="%s" stroke-width="0.025"/>' % (x - 0.03, y, x + 0.03, y, darker(g1, 0.18)))
    px = w / 2
    cv.add(R(px - 1.4, 0, 2.8, d, "#E9DCC6", 0))
    for j in range(int(d / 0.7)):
        for i in range(4):
            cv.add(R(px - 1.35 + i * 0.68 + (0.3 if j % 2 else 0) - 0.15, j * 0.7 + 0.03, 0.62, 0.62, mix("#E9DCC6", "#D8C7AA", rnd.uniform(0, 1)), 0.02, 0.08))
    for i in range(260):
        x, y = px + rnd.gauss(0, 1.1), rnd.uniform(0, d)
        a = rnd.uniform(0, 6.28)
        cv.add(E(x, y, 0.07, 0.045, rnd.choice([RED, "#E0284F", PINK]), 0.006, extra='transform="rotate(%.1f %.3f %.3f)"' % (math.degrees(a), x, y)))
    return cv


def petal_heart(w=3.2, d=3.0):
    """rose petals laid in a heart on the floor (a decal: drawn just above the floor)"""
    cv = Canvas(w, d, 120)
    rnd = random.Random(11)
    for x, y in heart_pts(w / 2, d / 2 - 0.05, 1.25, 150):
        for k in range(2):
            px, py = x + rnd.uniform(-0.07, 0.07), y + rnd.uniform(-0.07, 0.07)
            a = rnd.uniform(0, 180)
            cv.add(E(px, py, 0.075, 0.05, rnd.choice([RED, "#E0284F", "#B00D28"]), 0.008, extra='transform="rotate(%.1f %.3f %.3f)"' % (a, px, py)))
    return cv


def rooftop_back(w=60.0, h=16.0):
    """night sky + the city skyline (invented) beyond the railing"""
    import casual
    cv = Canvas(w, h, 30, lwk=1.4)
    sub = Canvas(w, h, 30)
    sky(sub, "night", seed=12)
    cv.body += sub.body
    cv.defs += sub.defs
    sub2 = Canvas(w, h, 30)
    casual.city_night(sub2, 0, h * 0.42, w, h * 0.58, seed=9)
    cv.body += sub2.body[1:]                                                                          # skyline without its sky
    cv.defs += sub2.defs
    return cv


def deck_floor(w=16.0, d=18.0):
    cv = Canvas(w, d, 70, lwk=1.2)
    cv.add(R(0, 0, w, d, "#7A5236", 0))
    rnd = random.Random(4)
    for i in range(int(w / 0.22) + 1):
        cv.add(R(i * 0.22, 0, 0.2, d, mix("#7A5236", "#9A6A44", rnd.uniform(0, 1)), 0.01, ink="#4E3222"))
    return cv


def railing(w=20.0, h=1.15):
    cv = Canvas(w, h, 80, lwk=1.2)
    cv.add(R(0, 0.08, w, h - 0.08, "#BFE6F2", 0, extra='fill-opacity="0.18"'))
    cv.add(R(0, 0.02, w, 0.08, "#3a3540", 0.01))
    for i in range(int(w / 1.6) + 1):
        cv.add(R(i * 1.6, 0.02, 0.06, h - 0.02, "#3a3540", 0.01))
    return cv


def parapet(length=18.0, h=1.15, seed=2):
    cv = Canvas(length, h, 70, lwk=1.2)
    rnd = random.Random(seed)
    cv.add(R(0, 0, length, h, "#D9C7B0", 0.02))
    cv.add(R(0, 0, length, 0.12, "#BFA88C", 0.02))
    for i in range(int(length / 1.8)):
        x = 0.9 + i * 1.8
        cv.add(P(poly([(x - 0.3, h - 0.45), (x + 0.3, h - 0.45), (x + 0.24, h), (x - 0.24, h)]), "#C98B5A", 0.015))
        for j in range(7):
            cv.add(leaf(x + rnd.uniform(-0.2, 0.2), h - 0.5, rnd.uniform(0.25, 0.4), rnd.uniform(-160, -20), rnd.choice(["#4E9A4A", "#5FA35A"])))
    return cv


def shop_back(w=12.0, h=4.6):
    """blush wall, three shelving units full of plush teddies, chocolate boxes and gift boxes, a heart sign"""
    cv = Canvas(w, h, 100, lwk=1.3)
    cv.add(R(0, 0, w, h, "#FBE3EA", 0))
    for i in range(int(w / 0.5) + 1):
        cv.add(R(i * 0.5, 0, 0.25, h, "#F9D6E2", 0, extra='opacity="0.6"'))
    rnd = random.Random(3)
    teddy_cols = ("#E7C39A", "#F6C1D4", "#FFFFFF", "#E3D6F6", "#FDE6B2")
    for u in range(3):
        x0 = 0.7 + u * 3.7
        cv.add(R(x0, 1.0, 3.2, 3.3, "#FFFFFF", 0.025, 0.04))
        for s in range(4):
            y = 1.9 + s * 0.8
            cv.add(R(x0, y, 3.2, 0.07, "#E8DFD2", 0.015))
            for k in range(5):
                x = x0 + 0.33 + k * 0.63
                kind = (u + s + k) % 3
                if kind == 0:                                                                        # a little plush
                    col = rnd.choice(teddy_cols)
                    cv.add(E(x, y - 0.16, 0.15, 0.14, col, 0.012) + C(x, y - 0.4, 0.13, col, 0.012))
                    for sx in (-1, 1):
                        cv.add(C(x + sx * 0.1, y - 0.5, 0.05, col, 0.01))
                        cv.add(C(x + sx * 0.045, y - 0.42, 0.016, "#2a1d18", 0))
                    cv.add(E(x, y - 0.36, 0.05, 0.035, lighter(col, 0.3), 0.008))
                    cv.add(heart(x, y - 0.15, 0.06, rnd.choice((RED, PINK)), 0.008, shine=False))
                elif kind == 1:                                                                      # heart chocolate box
                    col = rnd.choice((RED, "#8B1E3F", PINK))
                    cv.add(heart(x, y - 0.2, 0.2, col, 0.012) + L(x, y - 0.38, x, y - 0.03, GOLD, 0.02))
                else:                                                                                # gift box
                    col = rnd.choice((PINK, "#FFFFFF", "#E3D6F6", RED))
                    cv.add(R(x - 0.18, y - 0.34, 0.36, 0.34, col, 0.012, 0.01) + R(x - 0.02, y - 0.34, 0.04, 0.34, rnd.choice((RED, GOLD)), 0.006))
    cv.add(R(w / 2 - 1.5, 0.15, 3.0, 0.7, "#FFFFFF", 0.02, 0.2))
    cv.add(T(w / 2 - 0.15, 0.65, "gifts & roses", 0.32, RED, weight="800", family="DejaVu Serif", extra='font-style="italic"'))
    cv.add(heart(w / 2 + 1.25, 0.5, 0.12, RED, 0.01))
    return cv


def shop_side(length=14.0, h=4.6, seed=3):
    cv = Canvas(length, h, 80, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0, length, h, "#FBE3EA", 0))
    for i in range(int(length * h / 1.2)):
        x, y = rnd.uniform(0, length), rnd.uniform(0.3, h - 0.3)
        cv.add(heart(x, y, rnd.uniform(0.08, 0.16), rnd.choice((PINK, "#FFFFFF", BLUSH, "#FF8FC4")), 0.008, shine=False))
    cv.add(R(0, h - 1.0, length, 1.0, "#F6C1D4", 0.02))
    return cv


def checker_floor(w=12.0, d=14.0, a="#FFFFFF", b="#F6C1D4", tile=0.6):
    cv = Canvas(w, d, 60, lwk=1.2)
    for j in range(int(d / tile) + 1):
        for i in range(int(w / tile) + 1):
            cv.add(R(i * tile, j * tile, tile, tile, a if (i + j) % 2 else b, 0.008, ink="#E4C7D1"))
    return cv


def cafe_back(w=12.0, h=4.2):
    """the restaurant's arched windows, repainted for the week: rose-pink wall, heart neon, felt heart strings"""
    import casual
    cv = casual.resto_back(w, h)
    rnd = random.Random(6)
    for i in range(int(w / 0.9)):
        x = 0.45 + i * 0.9
        for j in range(4):
            cv.add(heart(x + (0.12 if j % 2 else -0.12), 0.25 + j * 0.28, 0.08, rnd.choice((RED, PINK, "#FFFFFF")), 0.008, shine=False))
    return cv


def cafe_side(length=12.0, h=4.2, seed=1):
    cv = Canvas(length, h, 90, lwk=1.3)
    rnd = random.Random(seed)
    cv.add(R(0, 0, length, h, "#F3C6CF", 0))
    for i in range(int(length / 0.4)):
        cv.add(R(i * 0.4, 0, 0.2, h - 1.0, "#EDB6C1", 0, extra='opacity="0.7"'))
    cv.add(R(0, h - 1.0, length, 1.0, "#7A1028", 0.02))
    for i in range(int(length / 0.6)):
        cv.add(R(i * 0.6 + 0.06, h - 0.9, 0.48, 0.8, "#8B1E3F", 0.015, 0.03))
    for k in range(4):
        x = (k + 0.5) * length / 4
        cv.add(R(x - 0.45, 0.9, 0.9, 1.1, GOLD, 0.02, 0.02) + R(x - 0.38, 0.97, 0.76, 0.96, "#FFF6EA", 0.015))
        cv.add(heart(x, 1.45, 0.25, rnd.choice((RED, PINK, "#E0284F")), 0.015))
    return cv
