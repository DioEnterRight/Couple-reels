"""Indoors for the date-life episodes (Dec 2026): a full home and a full office, and a casino-themed lounge. Same chibi
style, original designs only - no brands or logos, no real place. The prayer room is drawn with care: a small home
mandir with Ganpati Bappa's murti, diyas, flowers and a bell - never a joke, never a prop to play with.

Sets (casual kind, variant C):
  kitchen        day    - counter with a stove, pressure cooker and kettle, a sink, upper cabinets, a fridge, a spice
                          rack, a window, a small dining table
  bedroom        night  - a bed with pillows and a quilt, two bedside lamps, a wardrobe, fairy lights, a night window
  prayer_room    day    - a wooden home mandir with Ganpati's murti, diyas, marigold torans, a bell, a rangoli
  office         day    - an open office: desks with monitors, plants, a whiteboard, a coffee machine, a city window
  casino_lounge  night  - a game lounge on a cruise (no brand): card table, roulette table, light columns, neon
"""
import math
import random

from setkit import (INK, C, Canvas, E, L, P, R, Sprite, T, bulbs, darker, lighter, mix, poly, rose)

LW2 = 0.02


# ============================================================================================ hand props
def hp_laptop():
    sp = Sprite(0.42, 0.32, 1000)
    sp.add(P(poly([(0.04, 0.02), (0.38, 0.02), (0.38, 0.22), (0.04, 0.22)]), "#3a3540", 0.008))
    sp.add(R(0.06, 0.04, 0.3, 0.16, "#8FD3FF", 0.005))
    for k in range(3):
        sp.add(L(0.09, 0.08 + k * 0.035, 0.25 - k * 0.04, 0.08 + k * 0.035, "#FFFFFF", 0.008))
    sp.add(P(poly([(0.0, 0.22), (0.42, 0.22), (0.4, 0.3), (0.02, 0.3)]), "#9AA0AA", 0.008))
    return sp


def hp_coffee_mug():
    sp = Sprite(0.14, 0.16, 1500)
    sp.add(R(0.02, 0.05, 0.09, 0.1, "#FFFFFF", 0.006, 0.012))
    sp.add('<path d="M 0.11 0.07 Q 0.14 0.07 0.14 0.1 Q 0.14 0.13 0.11 0.13" stroke="%s" stroke-width="0.01" fill="none"/>' % INK)
    sp.add(E(0.065, 0.05, 0.045, 0.01, "#6B3E1E", 0.004))
    sp.add(C(0.065, 0.1, 0.018, "#E8467C", 0))
    for k in range(2):
        sp.add('<path d="M %.3f 0.035 q -0.012 -0.015 0 -0.03" stroke="#FFFFFF" stroke-width="0.006" fill="none" opacity="0.8"/>' % (0.05 + k * 0.03))
    return sp


def hp_office_file():
    sp = Sprite(0.26, 0.3, 1100)
    sp.add(R(0.02, 0.03, 0.22, 0.26, "#2B59C3", 0.008, 0.012))
    sp.add(R(0.05, 0.0, 0.18, 0.06, "#FFFFFF", 0.005) + R(0.06, 0.1, 0.14, 0.04, "#FFFFFF", 0.004))
    sp.add(T(0.13, 0.22, "REPORT", 0.032, "#FFFFFF"))
    return sp


def hp_ladle():
    sp = Sprite(0.1, 0.42, 1200)
    sp.add(R(0.04, 0.0, 0.02, 0.33, "#9AA0AA", 0.005))
    sp.add(E(0.05, 0.36, 0.045, 0.04, "#C9CED8", 0.006))
    return sp


def thali(sp, cx, cy, w):
    sp.add(E(cx, cy, w / 2, w * 0.13, "#C9CED8", 0.007) + E(cx, cy - 0.005, w / 2 - 0.015, w * 0.105, "#E3E6EB", 0.004))


def hp_food_thali():
    sp = Sprite(0.38, 0.18, 1100)
    thali(sp, 0.19, 0.12, 0.36)
    for x, col in ((0.09, "#F2B24A"), (0.15, "#7A3B1E"), (0.21, "#FFFFFF"), (0.27, "#5E9B3A")):
        sp.add(E(x, 0.1, 0.03, 0.014, "#E3E6EB", 0.004) + E(x, 0.098, 0.024, 0.01, col, 0))
    sp.add(E(0.2, 0.135, 0.06, 0.02, "#E8C98A", 0.005) + E(0.11, 0.14, 0.04, 0.012, "#FFF6DA", 0.004))
    return sp


def hp_aarti_thali():
    sp = Sprite(0.34, 0.2, 1100)
    thali(sp, 0.17, 0.15, 0.32)
    sp.add(E(0.17, 0.14, 0.03, 0.012, "#C98B5A", 0.005))
    sp.add('<path d="M 0.17 0.135 Q 0.155 0.11 0.17 0.08 Q 0.185 0.11 0.17 0.135 Z" fill="#FFB238" stroke="#E07A1F" stroke-width="0.003"/>')
    for x, col in ((0.08, "#F39C1F"), (0.25, "#E63946"), (0.11, "#FFC93C")):
        sp.add(C(x, 0.145, 0.014, col, 0.004))
    sp.add(C(0.23, 0.15, 0.008, "#FFFFFF", 0.003) + C(0.215, 0.148, 0.008, "#FFFFFF", 0.003))
    return sp


def hp_modak_plate():
    sp = Sprite(0.32, 0.18, 1200)
    thali(sp, 0.16, 0.13, 0.3)
    for x, y in ((0.1, 0.12), (0.16, 0.11), (0.22, 0.12), (0.13, 0.08), (0.19, 0.08)):
        sp.add(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (x - 0.025, y + 0.01, x - 0.02, y - 0.03, x, y - 0.045,
                                                                             x + 0.02, y - 0.03, x + 0.025, y + 0.01), "#FFF3DC", 0.005))
        for k in (-1, 0, 1):
            sp.add(L(x + k * 0.008, y + 0.005, x + k * 0.003, y - 0.035, "#E8D9B8", 0.003))
    return sp


def hp_pillow():
    sp = Sprite(0.5, 0.34, 900)
    sp.add(P("M 0.04 0.06 Q 0.25 0.0 0.46 0.06 Q 0.5 0.17 0.46 0.28 Q 0.25 0.34 0.04 0.28 Q 0.0 0.17 0.04 0.06 Z", "#F6B3C8", 0.01))
    sp.add(C(0.25, 0.17, 0.05, "#FFFFFF", 0.006))
    return sp


def hp_alarm_clock():
    sp = Sprite(0.18, 0.2, 1400)
    for x in (0.045, 0.135):
        sp.add(C(x, 0.04, 0.03, "#E63946", 0.005))
    sp.add(C(0.09, 0.11, 0.07, "#E63946", 0.007) + C(0.09, 0.11, 0.055, "#FFFFFF", 0.005))
    sp.add(L(0.09, 0.11, 0.09, 0.075, INK, 0.006) + L(0.09, 0.11, 0.115, 0.11, INK, 0.006))
    sp.add(L(0.04, 0.18, 0.03, 0.195, INK, 0.008) + L(0.14, 0.18, 0.15, 0.195, INK, 0.008))
    return sp


HAND_PROPS = {"laptop": (hp_laptop, {}), "coffee_mug": (hp_coffee_mug, {}), "office_file": (hp_office_file, {}),
              "ladle": (hp_ladle, {}), "food_thali": (hp_food_thali, {}), "aarti_thali": (hp_aarti_thali, {}),
              "modak_plate": (hp_modak_plate, {}), "pillow": (hp_pillow, {}), "alarm_clock": (hp_alarm_clock, {})}


# ============================================================================================ shared walls
def wall_base(cv, col, w, h, panel=True):
    cv.add(R(0, 0, w, h, col, 0))
    if panel:
        for i in range(int(w / 0.6) + 1):
            cv.add(R(i * 0.6, 0, 0.3, h - 1.0, lighter(col, 0.1), 0, extra='opacity="0.5"'))
    cv.add(R(0, h - 0.15, w, 0.15, darker(col, 0.2), 0.015))


def window(cv, x, y, ww, wh, tod="day", view="garden"):
    cv.add(R(x - 0.08, y - 0.08, ww + 0.16, wh + 0.16, "#FFFFFF", 0.04, 0.04))
    if tod == "day":
        cv.add(R(x, y, ww, wh, cv.lin([(0, "#8FD3FF", 1), (1, "#DDF2FF", 1)]), 0))
        if view == "city":
            rnd = random.Random(int(x * 10))
            xx = x
            while xx < x + ww - 0.2:
                bw, bh = rnd.uniform(0.3, 0.6), rnd.uniform(wh * 0.3, wh * 0.8)
                cv.add(R(xx, y + wh - bh, bw, bh, rnd.choice(("#C9D6E8", "#BFCBE0", "#DCE3EE")), 0.01))
                xx += bw + 0.05
        else:
            for k in range(int(ww / 0.45)):
                cv.add(C(x + 0.2 + k * 0.45, y + wh - 0.1, 0.28, "#7CC35B", 0.015))
    else:
        cv.add(R(x, y, ww, wh, cv.lin([(0, "#151A45", 1), (1, "#3B2F6E", 1)]), 0))
        rnd = random.Random(int(x * 7))
        for k in range(int(ww * wh * 12)):
            cv.add(C(x + rnd.uniform(0.05, ww - 0.05), y + rnd.uniform(0.05, wh - 0.05), 0.015, "#FFFFFF", 0))
        cv.add(C(x + ww * 0.75, y + wh * 0.3, 0.16, "#FFF0B8", 0.01))
    cv.add(L(x + ww / 2, y, x + ww / 2, y + wh, "#FFFFFF", 0.05) + L(x, y + wh / 2, x + ww, y + wh / 2, "#FFFFFF", 0.05))


def side_wall(length=14.0, h=4.2, col="#F3E6D3", seed=2, frames=True):
    cv = Canvas(length, h, 70, lwk=1.3)
    wall_base(cv, col, length, h)
    if frames:
        rnd = random.Random(seed)
        for k in range(3):
            x = (k + 0.5) * length / 3
            fw, fh = rnd.uniform(0.7, 1.0), rnd.uniform(0.6, 0.9)
            cv.add(R(x - fw / 2, 1.1, fw, fh, "#3a3540", 0.02) + R(x - fw / 2 + 0.06, 1.16, fw - 0.12, fh - 0.12,
                                                                   rnd.choice(("#BDE6CF", "#F9D6E2", "#FDE6B2", "#DDF2FF")), 0.01))
    return cv


def floor_tiles(w=12.0, d=14.0, a="#E9E2D6", b="#DCD2C2", tile=0.6):
    cv = Canvas(w, d, 60, lwk=1.2)
    for j in range(int(d / tile) + 1):
        for i in range(int(w / tile) + 1):
            cv.add(R(i * tile, j * tile, tile, tile, a if (i + j) % 2 else b, 0.006, ink=darker(b, 0.1)))
    return cv


def carpet(w=12.0, d=14.0, a="#7F8EA3", b="#738299"):
    cv = Canvas(w, d, 50, lwk=1.2)
    for j in range(int(d / 0.5) + 1):
        for i in range(int(w / 0.5) + 1):
            cv.add(R(i * 0.5, j * 0.5, 0.5, 0.5, a if (i + j) % 2 else b, 0.004, ink=darker(b, 0.1)))
    return cv


# ============================================================================================ kitchen
def kitchen_back(w=12.0, h=4.2):
    cv = Canvas(w, h, 100, lwk=1.3)
    wall_base(cv, "#FFF3DC", w, h, panel=False)
    for j in range(int(1.2 / 0.15)):                                               # backsplash tiles
        for i in range(int(w / 0.15)):
            cv.add(R(i * 0.15, h - 2.25 + j * 0.15, 0.15, 0.15, "#DDF2FF" if (i + j) % 2 else "#FFFFFF", 0.004, ink="#C9D6E2"))
    for k in range(6):                                                              # upper cabinets
        x = 0.4 + k * 1.0
        if 4.6 < x < 7.4:
            continue
        cv.add(R(x, 0.35, 0.95, 1.1, "#7FB7A4", 0.02, 0.03) + C(x + 0.8, 1.3, 0.035, "#E3B94F", 0.008))
    window(cv, 4.9, 0.5, 2.2, 1.3, "day")
    for k in range(6):                                                              # spice rack
        cv.add(R(8.6 + k * 0.28, 1.55, 0.2, 0.3, ("#E63946", "#FFC93C", "#7A3B1E", "#3E8E41", "#FF7A3D", "#F4F1EC")[k], 0.008, 0.02))
    cv.add(R(8.5, 1.85, 1.8, 0.06, "#8A5A34", 0.01))
    return cv


def kitchen_counter(w=5.0, h=1.15):
    sp = Sprite(w, h, 160, lwk=1.1)
    sp.add(R(0.05, 0.35, w - 0.1, h - 0.35, "#7FB7A4", LW2, 0.02))
    for k in range(int(w / 0.8)):
        x = 0.1 + k * 0.8
        sp.add(R(x, 0.45, 0.72, h - 0.55, lighter("#7FB7A4", 0.1), 0.012, 0.02) + R(x + 0.28, 0.55, 0.16, 0.04, "#E3B94F", 0.006))
    sp.add(R(0.0, 0.3, w, 0.08, "#E9ECF1", 0.015))
    sp.add(R(0.6, 0.22, 1.2, 0.08, "#3a3540", 0.012))                               # stove + cooker + kettle
    sp.add(P("M 0.75 0.22 L 0.78 -0.05 L 1.12 -0.05 L 1.15 0.22 Z", "#C9CED8", 0.012) if False else
           R(0.72, -0.1, 0.42, 0.32, "#C9CED8", 0.012, 0.06))
    sp.add(R(0.82, -0.18, 0.22, 0.08, "#1E1B1E", 0.01, 0.02) + C(0.93, -0.22, 0.03, "#1E1B1E", 0.008))
    sp.add(P("M 1.3 0.22 Q 1.28 0.0 1.48 -0.02 Q 1.68 0.0 1.66 0.22 Z", "#E63946", 0.012))
    sp.add(R(3.0, 0.24, 1.0, 0.08, "#9AA0AA", 0.01) + P("M 3.5 0.24 L 3.5 0.02 Q 3.6 -0.05 3.7 0.05", "none", 0.02))     # sink + tap
    sp.add(R(2.2, 0.16, 0.5, 0.14, "#C98B5A", 0.01, 0.02) + C(2.35, 0.13, 0.05, "#E63946", 0.006) + C(2.5, 0.14, 0.04, "#7CC35B", 0.006))
    return sp


def fridge(h=2.0):
    sp = Sprite(0.9, h, 200)
    sp.add(R(0.05, 0.05, 0.8, h - 0.05, "#E9ECF1", LW2, 0.08) + L(0.05, 0.75, 0.85, 0.75, INK, 0.015))
    sp.add(R(0.7, 0.3, 0.05, 0.3, "#9AA0AA", 0.008) + R(0.7, 0.9, 0.05, 0.4, "#9AA0AA", 0.008))
    for k, c in enumerate(("#FFC93C", "#E8467C", "#2EC4B6")):
        sp.add(C(0.25 + k * 0.15, 1.05 + (k % 2) * 0.12, 0.05, c, 0.006))
    return sp


def dining_table(h=0.85):
    sp = Sprite(2.2, h, 180)
    sp.add(R(0.1, 0.25, 2.0, 0.1, "#A8703F", LW2, 0.02))
    for x in (0.25, 1.85):
        sp.add(R(x, 0.35, 0.08, h - 0.35, "#8A5A34", 0.012))
    sp.add(E(0.6, 0.22, 0.2, 0.05, "#E3E6EB", 0.008) + E(1.6, 0.22, 0.2, 0.05, "#E3E6EB", 0.008))
    sp.add(P("M 1.0 0.25 L 1.05 0.05 L 1.2 0.05 L 1.25 0.25 Z", "#BFE6F2", 0.008))
    return sp


# ============================================================================================ bedroom
def bedroom_back(w=12.0, h=4.2):
    cv = Canvas(w, h, 100, lwk=1.3)
    wall_base(cv, "#C9C2E8", w, h)
    window(cv, 7.6, 0.6, 2.0, 1.6, "night")
    cv.add(bulbs(0.4, 0.3, 6.4, 0.35, 0.4, 24, col="#FFE29A", r=0.035))
    for k, (x, y, fw, fh, c) in enumerate(((2.0, 0.9, 0.8, 0.6, "#F9D6E2"), (3.0, 0.8, 0.6, 0.8, "#DDF2FF"), (4.0, 1.0, 0.7, 0.5, "#FDE6B2"))):
        cv.add(R(x, y, fw, fh, "#3a3540", 0.02) + R(x + 0.05, y + 0.05, fw - 0.1, fh - 0.1, c, 0.01))
    return cv


def bed(h=1.3):
    sp = Sprite(3.0, h, 150, lwk=1.1)
    sp.add(R(0.1, 0.0, 2.8, 0.75, "#6B4A2E", LW2, 0.15))
    sp.add(R(0.0, 0.55, 3.0, h - 0.65, "#F4F1EC", LW2, 0.06))
    sp.add(R(0.0, 0.75, 3.0, h - 0.85, "#E8A0A8", LW2, 0.06))
    for k in range(6):
        sp.add(L(0.2 + k * 0.5, 0.8, 0.2 + k * 0.5, h - 0.12, darker("#E8A0A8", 0.12), 0.01))
    sp.add(P("M 0.4 0.62 Q 0.8 0.42 1.3 0.62 Q 1.3 0.78 0.85 0.8 Q 0.4 0.78 0.4 0.62 Z", "#FFFFFF", 0.012))
    sp.add(P("M 1.7 0.62 Q 2.1 0.42 2.6 0.62 Q 2.6 0.78 2.15 0.8 Q 1.7 0.78 1.7 0.62 Z", "#FFFFFF", 0.012))
    sp.add(R(0.05, h - 0.1, 0.12, 0.1, "#6B4A2E", 0.008) + R(2.83, h - 0.1, 0.12, 0.1, "#6B4A2E", 0.008))
    return sp


def bedside(h=1.05):
    sp = Sprite(0.7, h, 240)
    sp.add(R(0.05, 0.55, 0.6, h - 0.55, "#A8703F", LW2, 0.03) + C(0.35, 0.75, 0.025, "#E3B94F", 0.006))
    sp.add(R(0.32, 0.25, 0.06, 0.3, "#3a3540", 0.008) + P("M 0.15 0.27 L 0.55 0.27 L 0.47 0.02 L 0.23 0.02 Z", "#FFE7A8", 0.012))
    return sp


def wardrobe(h=2.4):
    sp = Sprite(1.6, h, 150)
    sp.add(R(0.05, 0.05, 1.5, h - 0.05, "#B98A5A", LW2, 0.04) + L(0.8, 0.1, 0.8, h - 0.05, INK, 0.015))
    sp.add(R(0.68, 1.0, 0.05, 0.3, "#E3B94F", 0.006) + R(0.87, 1.0, 0.05, 0.3, "#E3B94F", 0.006))
    sp.add(R(0.2, 0.25, 0.45, 0.6, "#DDF2FF", 0.01, 0.02))
    return sp


# ============================================================================================ prayer room
def mandir_back(w=12.0, h=4.2):
    cv = Canvas(w, h, 100, lwk=1.3)
    wall_base(cv, "#FFE9C7", w, h)
    for i in range(int(w / 0.14)):                                                  # marigold toran across the top
        x = i * 0.14
        y = 0.35 + 0.08 * math.sin(i * 0.6)
        cv.add(C(x, y, 0.07, "#F39C1F" if i % 3 else "#FFC93C", 0.008))
        if i % 6 == 0:
            for k in range(4):
                cv.add(C(x, y + 0.12 + k * 0.12, 0.055, "#F39C1F" if k % 2 else "#FFC93C", 0.006))
            cv.add(P("M %.2f %.2f q 0.05 0.12 0 0.2 q -0.05 -0.08 0 -0.2 Z" % (x, y + 0.6), "#3E8E41", 0.006))
    for x in (2.0, 10.0):                                                           # two lotus rosettes
        cv.add(C(x, 1.6, 0.35, "none", 0.03, ink="#E07A1F") + C(x, 1.6, 0.2, "#FFD27A", 0.02))
        for k in range(8):
            a = k * math.pi / 4
            cv.add(E(x + 0.32 * math.cos(a), 1.6 + 0.32 * math.sin(a), 0.1, 0.05, "#F28DB2", 0.01,
                     extra='transform="rotate(%.1f %.3f %.3f)"' % (math.degrees(a), x + 0.32 * math.cos(a), 1.6 + 0.32 * math.sin(a))))
    return cv


def ganpati_murti(cx, cy, s):
    """Ganpati Bappa's murti, simple and respectful: seated, a crown, the curled trunk, a modak in one hand"""
    out = []
    out.append(E(cx, cy + 0.42 * s, 0.38 * s, 0.2 * s, "#FF8F3D", 0.012))                           # seated legs
    out.append(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f L %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (
        cx - 0.26 * s, cy + 0.38 * s, cx - 0.3 * s, cy + 0.05 * s, cx - 0.12 * s, cy - 0.05 * s, cx + 0.12 * s, cy - 0.05 * s,
        cx + 0.3 * s, cy + 0.05 * s, cx + 0.26 * s, cy + 0.38 * s), "#FF8F3D", 0.012))                # body
    out.append(E(cx, cy + 0.2 * s, 0.14 * s, 0.12 * s, "#FFB065", 0.008))                           # belly
    for sx in (-1, 1):                                                                             # ears
        out.append(E(cx + sx * 0.2 * s, cy - 0.22 * s, 0.13 * s, 0.16 * s, "#FFA45A", 0.01))
    out.append(C(cx, cy - 0.22 * s, 0.16 * s, "#FF8F3D", 0.012))                                    # head
    out.append('<path d="M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f" stroke="%s" stroke-width="%.4f" fill="none" stroke-linecap="round"/>'
               % (cx, cy - 0.16 * s, cx - 0.02 * s, cy + 0.02 * s, cx + 0.08 * s, cy + 0.06 * s, cx + 0.16 * s, cy + 0.08 * s,
                  cx + 0.12 * s, cy - 0.02 * s, INK, 0.1 * s))
    out.append('<path d="M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f" stroke="#FF8F3D" stroke-width="%.4f" fill="none" stroke-linecap="round"/>'
               % (cx, cy - 0.16 * s, cx - 0.02 * s, cy + 0.02 * s, cx + 0.08 * s, cy + 0.06 * s, cx + 0.16 * s, cy + 0.08 * s,
                  cx + 0.12 * s, cy - 0.02 * s, 0.075 * s))
    for sx in (-1, 1):
        out.append(C(cx + sx * 0.06 * s, cy - 0.26 * s, 0.018 * s, INK, 0))                         # eyes
    out.append(P("M %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f L %.3f %.3f Z" % (
        cx - 0.13 * s, cy - 0.34 * s, cx - 0.1 * s, cy - 0.5 * s, cx, cy - 0.58 * s, cx + 0.1 * s, cy - 0.5 * s,
        cx + 0.13 * s, cy - 0.34 * s), "#E3B94F", 0.01))                                           # crown
    out.append(C(cx, cy - 0.45 * s, 0.025 * s, "#E63946", 0.004))
    out.append(C(cx, cy - 0.3 * s, 0.02 * s, "#E63946", 0))                                         # tilak
    out.append(P("M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" % (
        cx + 0.2 * s, cy + 0.18 * s, cx + 0.21 * s, cy + 0.08 * s, cx + 0.25 * s, cy + 0.05 * s, cx + 0.29 * s, cy + 0.08 * s,
        cx + 0.3 * s, cy + 0.18 * s), "#FFF3DC", 0.006))                                           # a modak
    out.append(R(cx - 0.42 * s, cy + 0.55 * s, 0.84 * s, 0.1 * s, "#E63946", 0.01, 0.02 * s))        # cushion
    return "".join(out)


def mandir(h=2.6):
    sp = Sprite(2.2, h, 170, lwk=1.1)
    sp.add(R(0.1, h - 0.9, 2.0, 0.9, "#A8703F", LW2, 0.03))                                         # base cabinet
    for k in range(2):
        sp.add(R(0.25 + k * 0.95, h - 0.75, 0.75, 0.6, lighter("#A8703F", 0.1), 0.012, 0.02) + C(0.62 + k * 0.95, h - 0.45, 0.03, "#E3B94F", 0.006))
    sp.add(R(0.2, 0.75, 1.8, h - 1.65, "#F3D9A8", LW2, 0.02))                                       # the shrine
    for x in (0.28, 1.92):
        sp.add(R(x - 0.06, 0.75, 0.12, h - 1.65, "#C98B5A", 0.012))
    sp.add(P("M 0.1 0.78 L 1.1 0.05 L 2.1 0.78 Z", "#C98B5A", LW2))                                 # the dome / shikhara
    sp.add(P("M 0.5 0.72 L 1.1 0.25 L 1.7 0.72 Z", "#E3B94F", 0.012))
    sp.add(C(1.1, 0.04, 0.05, "#E3B94F", 0.01) + L(1.1, -0.0, 1.1, 0.02, "#E63946", 0.01))
    sp.add(ganpati_murti(1.1, 1.15, 0.85))
    for x in (0.45, 1.75):                                                                         # diyas
        sp.add(E(x, h - 0.92, 0.09, 0.03, "#C98B5A", 0.008))
        sp.add('<path d="M %.3f %.3f Q %.3f %.3f %.3f %.3f Q %.3f %.3f %.3f %.3f Z" fill="#FFB238" stroke="#E07A1F" stroke-width="0.006"/>'
               % (x, h - 0.94, x - 0.03, h - 0.99, x, h - 1.06, x + 0.03, h - 0.99, x, h - 0.94))
    for k in range(5):                                                                             # flowers at the feet
        sp.add(C(0.75 + k * 0.17, h - 0.94, 0.045, ("#F39C1F", "#FFC93C", "#E63946", "#F39C1F", "#FFC93C")[k], 0.006))
    sp.add(L(1.85, 0.8, 1.85, 1.05, "#9A7B3A", 0.01) + P("M 1.77 1.05 Q 1.85 0.95 1.93 1.05 L 1.95 1.15 L 1.75 1.15 Z", "#E3B94F", 0.008))   # bell
    return sp


def rangoli_floor(w=12.0, d=14.0):
    cv = floor_tiles(w, d, "#F3E6D3", "#E9DCC6", 0.7)
    cx, cy = w / 2, d - 8.0
    cols = ("#E63946", "#FFC93C", "#2EC4B6", "#F28DB2", "#FF7A3D", "#8338EC")
    for ring, r in enumerate((1.3, 1.0, 0.7, 0.4)):
        n = 8 + ring * 4
        for k in range(n):
            a = 2 * math.pi * k / n
            cv.add(E(cx + r * math.cos(a), cy + r * math.sin(a) * 0.6, 0.18, 0.1, cols[(k + ring) % 6], 0.008,
                     extra='transform="rotate(%.1f %.3f %.3f)"' % (math.degrees(a), cx + r * math.cos(a), cy + r * math.sin(a) * 0.6)))
    cv.add(C(cx, cy, 0.22, "#FFC93C", 0.01))
    return cv


def incense_stand(h=0.8):
    sp = Sprite(0.4, h, 300)
    sp.add(R(0.12, h - 0.06, 0.16, 0.06, "#8A5A34", 0.006))
    for k in range(3):
        x = 0.16 + k * 0.04
        sp.add(L(x, h - 0.06, x + (k - 1) * 0.03, 0.3, "#7A3B1E", 0.006))
        sp.add('<path d="M %.3f 0.3 q -0.03 -0.08 0 -0.15 q 0.03 -0.08 0 -0.15" stroke="#DDE3EA" stroke-width="0.008" fill="none" opacity="0.8"/>' % (x + (k - 1) * 0.03))
    return sp


# ============================================================================================ office
def office_back(w=12.0, h=4.2):
    cv = Canvas(w, h, 100, lwk=1.3)
    wall_base(cv, "#EEF2F7", w, h, panel=False)
    for k in range(4):
        window(cv, 0.6 + k * 2.9, 0.4, 2.5, 2.4, "day", "city")
    cv.add(T(w / 2, 3.35, "TEAM SPIRIT", 0.32, "#2B59C3"))
    return cv


def office_desk(h=1.25):
    sp = Sprite(1.9, h, 170, lwk=1.1)
    sp.add(R(0.05, 0.62, 1.8, 0.08, "#E9ECF1", LW2) + R(0.1, 0.7, 0.06, h - 0.7, "#6B7280", 0.01) + R(1.74, 0.7, 0.06, h - 0.7, "#6B7280", 0.01))
    sp.add(R(0.55, 0.1, 0.8, 0.48, "#1E1B1E", 0.015, 0.03) + R(0.6, 0.15, 0.7, 0.38, "#8FD3FF", 0.008))
    for k in range(3):
        sp.add(L(0.68, 0.24 + k * 0.08, 1.15 - k * 0.12, 0.24 + k * 0.08, "#FFFFFF", 0.02))
    sp.add(R(0.9, 0.58, 0.1, 0.05, "#3a3540", 0.006) + R(0.6, 0.6, 0.6, 0.03, "#9AA0AA", 0.006))
    sp.add(R(1.45, 0.48, 0.12, 0.14, "#FFFFFF", 0.008) + C(1.51, 0.55, 0.02, "#E8467C", 0))
    sp.add(R(0.2, 0.5, 0.18, 0.12, "#C98B5A", 0.008) + C(0.29, 0.42, 0.1, "#5FA35A", 0.01))
    return sp


def whiteboard(h=2.0):
    sp = Sprite(2.0, h, 160)
    sp.add(R(0.05, 0.05, 1.9, 1.2, "#FFFFFF", LW2, 0.03))
    sp.add('<path d="M 0.2 1.0 L 0.6 0.75 L 0.95 0.85 L 1.4 0.4 L 1.75 0.3" stroke="#2EC4B6" stroke-width="0.04" fill="none"/>')
    sp.add(T(0.55, 0.3, "Q4 PLAN", 0.13, "#E8467C") + R(1.2, 0.85, 0.5, 0.25, "#FFE066", 0.008) + R(0.15, 1.12, 0.4, 0.05, "#9AA0AA", 0.006))
    for x in (0.25, 1.75):
        sp.add(L(x, 1.25, x - 0.1, h, "#6B7280", 0.02))
    return sp


def coffee_machine(h=1.6):
    sp = Sprite(0.9, h, 220)
    sp.add(R(0.05, h - 0.75, 0.8, 0.75, "#A8703F", LW2, 0.02))
    sp.add(R(0.15, 0.15, 0.6, h - 0.9, "#3a3540", LW2, 0.05) + R(0.25, 0.25, 0.4, 0.15, "#8FD3FF", 0.008))
    sp.add(R(0.4, 0.5, 0.1, 0.1, "#1E1B1E", 0.006) + R(0.34, h - 0.95, 0.22, 0.14, "#FFFFFF", 0.006))
    return sp


def office_plant(h=1.4):
    sp = Sprite(0.8, h, 220)
    sp.add(P("M 0.2 %.2f L 0.6 %.2f L 0.55 %.2f L 0.25 %.2f Z" % (h - 0.4, h - 0.4, h, h), "#FFFFFF", 0.012))
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.35
        sp.add(P("M 0.4 %.2f Q %.2f %.2f %.2f %.2f Q %.2f %.2f 0.42 %.2f Z" % (h - 0.42, 0.4 + 0.25 * math.cos(a), h - 0.8, 0.4 + 0.4 * math.cos(a),
                                                                       h - 0.42 + 0.9 * math.sin(a), 0.45 + 0.2 * math.cos(a), h - 0.7, h - 0.42),
                 "#5FA35A", 0.01))
    return sp


# ============================================================================================ casino lounge
def lounge_back(w=12.0, h=4.2):
    cv = Canvas(w, h, 100, lwk=1.3)
    cv.add(R(0, 0, w, h, "#5A1420", 0))
    for k in range(int(w / 1.2)):
        x = k * 1.2
        cv.add(P("M %.2f %.2f L %.2f 0.6 L %.2f %.2f" % (x + 0.1, h - 0.4, x + 0.6, x + 1.1, h - 0.4), "none", 0.03, ink="#E3B94F"))
    cv.add(R(w / 2 - 2.2, 0.5, 4.4, 1.0, "#1E1B1E", 0.04, 0.12) + T(w / 2, 1.2, "LUCKY NIGHT", 0.55, "#FF5FA2", stroke="#FFE3F0", lw=0.01))
    cv.add(bulbs(0.3, 0.25, w - 0.3, 0.25, 0.25, 50, col="#FFE29A"))
    cv.add(R(0, h - 0.3, w, 0.3, "#2A0A10", 0.02))
    return cv


def card_table(h=0.95):
    sp = Sprite(2.4, h, 170, lwk=1.1)
    sp.add(E(1.2, 0.35, 1.15, 0.3, "#1E6B46", LW2) + E(1.2, 0.35, 1.0, 0.24, "none", 0.012, ink="#E3B94F"))
    sp.add(R(1.12, 0.55, 0.16, h - 0.55, "#5A1420", 0.012) + E(1.2, h - 0.03, 0.4, 0.04, "#5A1420", 0.01))
    for k, (x, c) in enumerate(((0.6, "#E63946"), (0.9, "#2B59C3"), (1.5, "#2A2A30"), (1.8, "#E63946"))):
        for j in range(3):
            sp.add(E(x, 0.33 - j * 0.03, 0.08, 0.025, c, 0.006))
    for k in range(3):
        sp.add(R(1.0 + k * 0.14, 0.27, 0.1, 0.12, "#FFFFFF", 0.006, 0.01))
    return sp


def roulette_table(h=1.0):
    sp = Sprite(2.6, h, 160, lwk=1.1)
    sp.add(R(0.05, 0.3, 2.5, 0.18, "#1E6B46", LW2, 0.04) + R(0.05, 0.48, 2.5, h - 0.48, "#5A1420", LW2, 0.03))
    sp.add(E(0.6, 0.28, 0.42, 0.14, "#3a1a10", 0.015) + E(0.6, 0.27, 0.34, 0.1, "#C98B5A", 0.01))
    for k in range(12):
        a = k * math.pi / 6
        sp.add(L(0.6, 0.27, 0.6 + 0.32 * math.cos(a), 0.27 + 0.09 * math.sin(a), ("#E63946", "#1E1B1E")[k % 2], 0.03))
    sp.add(C(0.6, 0.27, 0.04, "#E3B94F", 0.006))
    for i in range(6):
        for j in range(2):
            sp.add(R(1.2 + i * 0.2, 0.32 + j * 0.07, 0.18, 0.06, ("#E63946", "#1E1B1E")[(i + j) % 2], 0.004))
    return sp


def light_column(h=2.2):
    sp = Sprite(0.8, h, 190)
    sp.add(R(0.1, 0.1, 0.6, h - 0.1, "#2A2A30", LW2, 0.08))
    for k in range(5):
        sp.add(C(0.4, 0.35 + k * 0.35, 0.12, ("#FF5FA2", "#FFE066", "#5BC0EB", "#7CFFB2", "#FF8F3D")[k], 0.01))
    sp.add(R(0.18, h - 0.55, 0.44, 0.3, "#E3B94F", 0.01, 0.04))
    return sp


def velvet_rope(w=2.4, h=1.0):
    sp = Sprite(w, h, 180)
    for x in (0.15, w - 0.15):
        sp.add(R(x - 0.04, 0.15, 0.08, h - 0.2, "#E3B94F", 0.01) + E(x, h - 0.04, 0.14, 0.04, "#E3B94F", 0.008) + C(x, 0.13, 0.06, "#E3B94F", 0.008))
    sp.add('<path d="M 0.15 0.2 Q %.2f 0.55 %.2f 0.2" stroke="%s" stroke-width="0.07" fill="none"/>' % (w / 2, w - 0.15, INK))
    sp.add('<path d="M 0.15 0.2 Q %.2f 0.55 %.2f 0.2" stroke="#8B1E3F" stroke-width="0.05" fill="none"/>' % (w / 2, w - 0.15))
    return sp


# ============================================================================================ the sets
def room(S, tex, back_fn, back_name, side_col, floor_tex, ceiling_tex):
    S.back(tex(back_fn, back_name), -6, 6, 6, 0, 4.2)
    S.lwall(tex(side_wall, back_name + "_side_l", col=side_col, seed=3), -6, -8, 6, 0, 4.2)
    S.rwall(tex(side_wall, back_name + "_side_r", col=side_col, seed=5), 6, -8, 6, 0, 4.2)
    S.ceiling(ceiling_tex, -6, 6, -8, 6, 4.2)
    S.floor(floor_tex, -6, 6, -8, 6)


def kitchen(S, tex, prop, CA):
    room(S, tex, kitchen_back, "w_kitchen_back", "#FFF3DC", tex(floor_tiles, "w_kitchen_floor"), tex(CA.white_ceiling, "white_ceiling"))
    S.sp(prop(kitchen_counter, "w_kitchen_counter"), 0.2, 5.4)
    S.sp(prop(fridge, "w_fridge"), 4.6, 5.0)
    S.sp(prop(dining_table, "w_dining_table"), -3.8, 2.6)
    S.sp(prop(CA.monstera, "monstera"), -5.2, 4.8)
    S.zone(-5.5, -4.6, 4.5, 5.5)


def bedroom(S, tex, prop, CA):
    room(S, tex, bedroom_back, "w_bedroom_back", "#C9C2E8", tex(CA.wood_floor, "wood_floor"), tex(CA.white_ceiling, "white_ceiling"))
    S.sp(prop(bed, "w_bed"), -0.2, 3.6)
    S.sp(prop(bedside, "w_bedside"), -2.3, 4.6)
    S.sp(prop(bedside, "w_bedside"), 1.9, 4.6)
    S.glow(-2.3, 4.6, 0.9, 0.3, "#FFD27A", 0.9, 0.1)
    S.glow(1.9, 4.6, 0.9, 0.3, "#FFD27A", 0.9, 0.1)
    S.sp(prop(wardrobe, "w_wardrobe"), 4.6, 4.8)
    S.zone(-5.5, -4.8, 4.5, 5.5)


def prayer_room(S, tex, prop, CA):
    room(S, tex, mandir_back, "w_mandir_back", "#FFE9C7", tex(rangoli_floor, "w_rangoli_floor"), tex(CA.white_ceiling, "white_ceiling"))
    S.sp(prop(mandir, "w_mandir"), 0.0, 4.6)
    S.glow(-0.65, 4.6, 1.7, 0.3, "#FFB238", 1.0, 0.5)
    S.glow(0.65, 4.6, 1.7, 0.3, "#FFB238", 1.0, 0.5)
    S.sp(prop(incense_stand, "w_incense"), -1.8, 3.8)
    S.sp(prop(CA.monstera, "monstera"), 4.8, 4.6, flip=True)
    S.zone(-5.5, -4.6, 4.5, 5.5)


def office(S, tex, prop, CA):
    room(S, tex, office_back, "w_office_back", "#EEF2F7", tex(carpet, "w_office_carpet"), tex(CA.white_ceiling, "white_ceiling"))
    for x, y in ((-3.6, 2.4), (3.6, 2.4), (-3.6, 4.6), (3.6, 4.6)):
        S.sp(prop(office_desk, "w_office_desk"), x, y)
    S.sp(prop(whiteboard, "w_whiteboard"), 0.0, 5.4)
    S.sp(prop(coffee_machine, "w_coffee_machine"), -5.2, 1.0)
    S.sp(prop(office_plant, "w_office_plant"), 5.3, 1.2)
    S.sp(prop(office_plant, "w_office_plant"), 1.6, 5.6)
    S.zone(-5.5, -2.5, 3.0, 5.5)
    S.zone(2.5, 5.5, 3.0, 5.5)


def casino_lounge(S, tex, prop, CA):
    room(S, tex, lounge_back, "w_lounge_back", "#5A1420", tex(carpet, "w_lounge_carpet", 12.0, 14.0, "#7A1E2E", "#6A1826"), tex(CA.wood_ceiling, "wood_ceiling"))
    S.sp(prop(card_table, "w_card_table"), -1.55, 2.7)          # both tables where the two-shot sees them
    S.sp(prop(roulette_table, "w_roulette_table"), 1.65, 3.3)
    for x in (-5.0, -4.0, 4.2, 5.2):
        S.sp(prop(light_column, "w_light_column"), x, 5.3)
        S.glow(x, 5.3, 1.2, 0.5, "#FF5FA2", 0.5, 0.4)
    S.sp(prop(velvet_rope, "w_velvet_rope"), 0.0, 1.4)
    S.zone(-5.5, -3.8, 3.5, 5.5)
    S.zone(4.0, 5.5, 1.0, 3.0)
