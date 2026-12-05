"""The wide world for the date-life episodes (Dec 2026): sport, travel, sea, mountains. Same chibi style, original
designs only - no league, team, club, cruise line, casino, car or bike brand, no real place, no animals (no birds over
the sea, no fish, no yaks on the trail).

Sets (casual kind, variant C; built by build_sets.py; couple at x = -0.42 / +0.42, y = 0):
  cricket_ground  day    - a club ground: stumps, a sightscreen, a scoreboard, small stands, boundary boards
  football_ground day    - a turf: a goal with a net, corner flags, white lines, a small stand
  stadium_stands  night  - in the stands at a floodlit match: a railing, seats, the bright field and the far stands
  beach           day    - sand, sea, palm trees, an umbrella and deck chairs, a coconut shack
  cruise_deck     day    - a ship deck at sea: railing, a pool, deck chairs, lifebuoys, the funnel
  bus_stop        day    - a city bus shelter, a bus pulling in, the road, shops behind
  road_trip       day    - a highway pull-over: their car, a sports bike, hills and far mountains, a dhaba board
  mountain_trail  day    - a Himalayan-style trail: pines, snow peaks, prayer flags, a signpost, a rest rock
  glacier         day    - a snowfield under ice peaks: a tent, ice blocks, a snowman
"""
import math
import random

from setkit import (INK, C, Canvas, E, L, P, R, Sprite, T, bulbs, darker, lighter, mix, poly, sky, cloud)

LW2 = 0.02
BLUE, ORANGE = "#2B59C3", "#FF7A3D"


def strip_sky(cv, tod="day", seed=3, horizon=0.7):
    sub = Canvas(cv.w, cv.h, cv.ppm)
    sky(sub, tod, seed=seed)
    cv.body += sub.body
    cv.defs += sub.defs


# ============================================================================================ hand props
def hp_cricket_bat():
    sp = Sprite(0.14, 0.86, 900)
    sp.add(R(0.055, 0.0, 0.03, 0.3, "#3a3540", 0.006, 0.01))
    for k in range(6):
        sp.add(L(0.055, 0.03 + k * 0.045, 0.085, 0.05 + k * 0.045, "#7F8C99", 0.004))
    sp.add(P("M 0.03 0.3 L 0.11 0.3 L 0.12 0.82 Q 0.07 0.86 0.02 0.82 Z", "#E8C98A", 0.008))
    sp.add(L(0.07, 0.34, 0.07, 0.8, "#C9A66A", 0.006))
    return sp


def hp_cricket_ball():
    sp = Sprite(0.09, 0.09, 1600)
    sp.add(C(0.045, 0.045, 0.036, "#C0262E", 0.006))
    sp.add('<path d="M 0.025 0.02 Q 0.045 0.045 0.025 0.07" stroke="#FFFFFF" stroke-width="0.004" fill="none" stroke-dasharray="0.004 0.003"/>')
    return sp


def hp_football():
    sp = Sprite(0.24, 0.24, 1200)
    sp.add(C(0.12, 0.12, 0.11, "#FFFFFF", 0.008))
    for a in range(5):
        x, y = 0.12 + 0.065 * math.cos(a * 1.2566 - 1.57), 0.12 + 0.065 * math.sin(a * 1.2566 - 1.57)
        sp.add(P(poly([(x + 0.022 * math.cos(b * 1.2566), y + 0.022 * math.sin(b * 1.2566)) for b in range(5)]), "#2A2A30", 0.004))
    sp.add(P(poly([(0.12 + 0.025 * math.cos(b * 1.2566 + 0.6), 0.12 + 0.025 * math.sin(b * 1.2566 + 0.6)) for b in range(5)]), "#2A2A30", 0.004))
    return sp


def hp_foam_finger():
    sp = Sprite(0.2, 0.48, 1000)
    sp.add(P("M 0.04 0.47 L 0.04 0.22 Q 0.04 0.16 0.08 0.16 L 0.08 0.04 Q 0.1 0.0 0.12 0.04 L 0.12 0.16 Q 0.17 0.16 0.17 0.22 L 0.17 0.47 Z", ORANGE, 0.008))
    sp.add(T(0.105, 0.36, "WIN!", 0.045, "#FFFFFF"))
    return sp


def hp_bike_helmet():
    sp = Sprite(0.32, 0.26, 1100)
    sp.add(P("M 0.02 0.22 Q 0.02 0.02 0.16 0.02 Q 0.3 0.02 0.3 0.22 Z", "#1E1B1E", 0.008))
    sp.add(P("M 0.08 0.2 Q 0.08 0.1 0.2 0.1 L 0.29 0.12 L 0.29 0.2 Z", "#5BC0EB", 0.006, extra='opacity="0.85"'))
    sp.add(L(0.06, 0.08, 0.2, 0.05, ORANGE, 0.012))
    return sp


def hp_car_keys():
    sp = Sprite(0.1, 0.14, 1600)
    sp.add(C(0.05, 0.03, 0.022, "none", 0.006))
    sp.add(R(0.025, 0.05, 0.05, 0.05, "#1E1B1E", 0.005, 0.012) + C(0.05, 0.072, 0.008, "#E63946", 0))
    sp.add(R(0.043, 0.1, 0.014, 0.038, "#C9CED8", 0.004))
    return sp


def hp_backpack():
    sp = Sprite(0.4, 0.5, 900)
    sp.add(R(0.04, 0.06, 0.32, 0.42, "#E63946", 0.01, 0.06))
    sp.add(R(0.08, 0.26, 0.24, 0.16, darker("#E63946", 0.15), 0.008, 0.03))
    sp.add('<path d="M 0.14 0.07 Q 0.2 0.0 0.26 0.07" stroke="%s" stroke-width="0.024" fill="none"/>' % INK)
    sp.add(R(0.06, 0.46, 0.28, 0.04, "#3a3540", 0.006, 0.01))
    return sp


def hp_trek_pole():
    sp = Sprite(0.06, 1.0, 800)
    sp.add(R(0.022, 0.0, 0.018, 0.14, "#1E1B1E", 0.005, 0.006))
    sp.add(L(0.031, 0.14, 0.031, 0.97, "#9AA0AA", 0.012) + L(0.031, 0.14, 0.031, 0.97, "#C9CED8", 0.007))
    sp.add(E(0.031, 0.86, 0.024, 0.006, "#3a3540", 0.004))
    return sp


def hp_snowball():
    sp = Sprite(0.11, 0.11, 1500)
    sp.add(C(0.055, 0.055, 0.045, "#FFFFFF", 0.006) + C(0.04, 0.04, 0.012, "#EAF4FB", 0))
    return sp


def hp_coconut():
    sp = Sprite(0.16, 0.24, 1300)
    sp.add(C(0.08, 0.15, 0.07, "#6DAF4B", 0.007) + E(0.08, 0.09, 0.04, 0.012, "#F4F1EC", 0.005))
    sp.add(L(0.09, 0.09, 0.12, 0.0, "#E63946", 0.01) + L(0.12, 0.0, 0.14, 0.0, "#E63946", 0.01))
    return sp


def hp_beach_ball():
    sp = Sprite(0.3, 0.3, 1100)
    cols = ("#E63946", "#FFFFFF", "#FFC93C", "#FFFFFF", "#2B59C3", "#FFFFFF")
    for k, c in enumerate(cols):
        a0, a1 = k * math.pi / 3, (k + 1) * math.pi / 3
        sp.add(P("M 0.15 0.15 L %.4f %.4f A 0.13 0.13 0 0 1 %.4f %.4f Z" % (0.15 + 0.13 * math.cos(a0), 0.15 + 0.13 * math.sin(a0),
                                                                          0.15 + 0.13 * math.cos(a1), 0.15 + 0.13 * math.sin(a1)), c, 0.004))
    sp.add(C(0.15, 0.15, 0.13, "none", 0.008) + C(0.15, 0.15, 0.02, "#FFFFFF", 0.004))
    return sp


def hp_mocktail():
    sp = Sprite(0.12, 0.26, 1500)
    sp.add(P("M 0.015 0.08 L 0.105 0.08 L 0.085 0.24 L 0.035 0.24 Z", "#FF8FB7", 0.006, extra='opacity="0.9"'))
    sp.add(P("M 0.015 0.08 L 0.105 0.08 L 0.1 0.12 L 0.02 0.12 Z", "#FFC93C", 0))
    sp.add(L(0.07, 0.08, 0.095, 0.0, "#2EC4B6", 0.008) + C(0.025, 0.08, 0.018, "#FFE066", 0.004))
    return sp


def hp_chips_stack():
    sp = Sprite(0.14, 0.16, 1400)
    for k, c in enumerate(("#E63946", "#2B59C3", "#2A2A30", "#E63946", "#1E7A46")):
        y = 0.14 - k * 0.024
        sp.add(E(0.07, y, 0.055, 0.016, c, 0.005) + E(0.07, y, 0.03, 0.008, "none", 0.003, ink="#FFFFFF"))
    return sp


def hp_playing_cards():
    sp = Sprite(0.18, 0.16, 1300)
    for k, (rot, col) in enumerate(((-16, "#E63946"), (0, "#2A2A30"), (16, "#E63946"))):
        g = 'transform="rotate(%d 0.09 0.15)"' % rot
        sp.add(R(0.055, 0.02, 0.07, 0.1, "#FFFFFF", 0.005, 0.008, extra=g))
        sp.add(C(0.09, 0.07, 0.012, col, 0, extra=g))
    return sp


def hp_camera():
    sp = Sprite(0.22, 0.16, 1200)
    sp.add(R(0.01, 0.04, 0.2, 0.11, "#2A2A30", 0.007, 0.015) + R(0.03, 0.02, 0.06, 0.03, "#2A2A30", 0.005))
    sp.add(C(0.12, 0.095, 0.04, "#5B6470", 0.006) + C(0.12, 0.095, 0.022, "#5BC0EB", 0.004) + C(0.18, 0.06, 0.008, ORANGE, 0))
    return sp


def hp_map():
    sp = Sprite(0.26, 0.2, 1200)
    for k in range(3):
        x = 0.02 + k * 0.075
        sp.add(P(poly([(x, 0.03 + (k % 2) * 0.015), (x + 0.075, 0.03 + ((k + 1) % 2) * 0.015), (x + 0.075, 0.18 + ((k + 1) % 2) * 0.015), (x, 0.18 + (k % 2) * 0.015)]),
                 ("#F3E6C4", "#EADBB4", "#F3E6C4")[k], 0.005))
    sp.add('<path d="M 0.05 0.15 Q 0.1 0.06 0.16 0.12 T 0.23 0.06" stroke="#E63946" stroke-width="0.006" fill="none" stroke-dasharray="0.01 0.006"/>')
    sp.add(L(0.215, 0.05, 0.235, 0.07, "#E63946", 0.006) + L(0.235, 0.05, 0.215, 0.07, "#E63946", 0.006))
    return sp


HAND_PROPS = {"cricket_bat": (hp_cricket_bat, {}), "cricket_ball": (hp_cricket_ball, {}), "football": (hp_football, {}),
              "foam_finger": (hp_foam_finger, {}), "bike_helmet": (hp_bike_helmet, {}), "car_keys": (hp_car_keys, {}),
              "backpack": (hp_backpack, {}), "trek_pole": (hp_trek_pole, {}), "snowball": (hp_snowball, {}),
              "coconut": (hp_coconut, {}), "beach_ball": (hp_beach_ball, {}), "mocktail": (hp_mocktail, {}),
              "chips_stack": (hp_chips_stack, {}), "playing_cards": (hp_playing_cards, {}), "camera": (hp_camera, {}),
              "map": (hp_map, {})}


# ============================================================================================ sport
def grass_turf(w=40.0, d=40.0, stripe=2.0, a="#6CBF5A", b="#5DAE4D", lines=False):
    cv = Canvas(w, d, 30, lwk=1.2)
    for j in range(int(d / stripe) + 1):
        cv.add(R(0, j * stripe, w, stripe, a if j % 2 else b, 0))
    if lines:
        cv.add(R(2, 2, w - 4, d - 4, "none", 0.06, ink="#FFFFFF"))
        cv.add(L(2, d * 0.5, w - 2, d * 0.5, "#FFFFFF", 0.06) + C(w / 2, d / 2, 4.0, "none", 0.06, ink="#FFFFFF"))
    return cv


def pitch_strip(w=3.0, d=20.0):
    cv = Canvas(w, d, 40)
    cv.add(R(0, 0, w, d, "#D8C89A", 0) + R(0, 0, w, d, "none", 0.03, ink="#C9B78A"))
    for y in (1.2, d - 1.2):
        cv.add(L(0.2, y, w - 0.2, y, "#FFFFFF", 0.05))
    return cv


def stands_back(w=60.0, h=14.0, tod="day", seed=7, near=False, board="SIXER!"):
    """stands full of fans (dots of colour), a roof, floodlights at night, a big screen"""
    cv = Canvas(w, h, 30, lwk=1.4)
    strip_sky(cv, tod, seed=seed)
    rnd = random.Random(seed)
    top = h * 0.28
    cv.add(P(poly([(0, top), (w, top), (w, h), (0, h)]), "#6B7280", 0.04))
    rows = int((h - top) / 0.45)
    for r_ in range(rows):
        y = top + 0.2 + r_ * 0.45
        cv.add(L(0, y + 0.3, w, y + 0.3, "#4B5260", 0.03))
        x = rnd.uniform(0, 0.3)
        while x < w:
            col = rnd.choice((BLUE, ORANGE, "#FFFFFF", "#FFC93C", BLUE, "#E63946", "#2EC4B6"))
            cv.add(C(x, y + 0.12, 0.13, mix(col, "#B79A84", 0.25), 0) + C(x, y - 0.06, 0.09, rnd.choice(("#C99070", "#EDBD9C", "#8D5A3B")), 0))
            x += rnd.uniform(0.32, 0.5)
    cv.add(P(poly([(0, top - 0.3), (w, top - 0.3), (w, top), (0, top)]), "#3a3540", 0.03))
    for k in range(4):                                                               # floodlight towers
        x = w * (0.12 + 0.25 * k)
        cv.add(L(x, top, x, 0.9, "#4B5260", 0.12))
        night = tod == "night"
        if night:                                                                    # a soft halo, then the panel
            cv.add(E(x, 0.6, 1.7, 0.9, cv.rad([(0, "#FFF6D6", 0.55), (1, "#FFF6D6", 0)]), 0))
        cv.add(R(x - 0.9, 0.2, 1.8, 0.8, "#2B2F3A" if night else "#C9CED8", 0.04, 0.05))
        for i in range(5):
            for j in range(3):
                cv.add(C(x - 0.68 + i * 0.34, 0.36 + j * 0.24, 0.085, "#FFF8E1" if night else "#F4F6F8", 0.012))
    sx = w * 0.62
    cv.add(R(sx - 2.6, top + 0.4, 5.2, 2.4, "#1E1B1E", 0.06, 0.1))
    cv.add(T(sx, top + 1.95, board, 1.0, "#FFC93C", stroke=INK, lw=0.04))
    return cv


def sightscreen(h=3.2):
    sp = Sprite(4.2, h, 120, lwk=1.2)
    sp.add(R(0.1, 0.1, 4.0, h - 0.6, "#FFFFFF", LW2, 0.04))
    for x in (0.4, 3.8):
        sp.add(R(x - 0.06, h - 0.5, 0.12, 0.5, "#6B7280", 0.012))
    return sp


def scoreboard(h=3.4):
    sp = Sprite(3.6, h, 140, lwk=1.2)
    sp.add(R(0.1, 0.1, 3.4, 2.0, "#1E3A2F", LW2, 0.05))
    sp.add(T(1.8, 0.55, "HOME  142/3", 0.32, "#FFE066"))
    sp.add(T(1.8, 1.05, "OVERS 17.2", 0.28, "#FFFFFF"))
    sp.add(T(1.8, 1.55, "TARGET 168", 0.28, "#FFFFFF"))
    for x in (0.5, 3.1):
        sp.add(R(x - 0.08, 2.1, 0.16, h - 2.1, "#6B7280", 0.012))
    return sp


def stumps(h=0.9):
    sp = Sprite(0.32, h, 400)
    for x in (0.08, 0.16, 0.24):
        sp.add(R(x - 0.018, 0.06, 0.036, h - 0.06, "#F3E6C4", 0.008))
    sp.add(R(0.05, 0.03, 0.11, 0.03, "#C98B5A", 0.006) + R(0.16, 0.03, 0.11, 0.03, "#C98B5A", 0.006))
    return sp


def boundary_boards(w=6.0, h=0.8, words=("FOUR", "SIX", "GO TEAM", "CATCH IT")):
    sp = Sprite(w, h, 150)
    n = len(words)
    for k, wd in enumerate(words):
        x = k * w / n
        col = (BLUE, ORANGE, "#1E7A46", "#E63946")[k % 4]
        sp.add(R(x + 0.04, 0.05, w / n - 0.08, h - 0.1, col, 0.015, 0.03))
        sp.add(T(x + w / n / 2, h * 0.68, wd, h * 0.4, "#FFFFFF"))
    return sp


def small_stand(w=6.0, h=2.6):
    sp = Sprite(w, h, 120, lwk=1.2)
    rnd = random.Random(int(w * 10))
    for r_ in range(4):
        y = h - 0.4 - r_ * 0.55
        sp.add(R(0.1 + r_ * 0.1, y, w - 0.2 - r_ * 0.2, 0.25, "#9AA0AA", 0.012))
        x = 0.4 + r_ * 0.1
        while x < w - 0.4 - r_ * 0.1:
            if rnd.random() < 0.6:
                col = rnd.choice((BLUE, ORANGE, "#FFFFFF", "#FFC93C", "#E63946"))
                sp.add(C(x, y - 0.12, 0.15, col, 0.012) + C(x, y - 0.36, 0.11, rnd.choice(("#C99070", "#EDBD9C", "#8D5A3B")), 0.01))
            x += 0.42
    sp.add(P(poly([(0, 0.5), (w, 0.5), (w - 0.2, 0.2), (0.2, 0.2)]), BLUE, 0.015))
    return sp


def goalpost(h=2.6):
    sp = Sprite(5.6, h, 120, lwk=1.2)
    sp.add(R(0.15, 0.15, 5.3, 0.12, "#FFFFFF", 0.015) + R(0.15, 0.15, 0.12, h - 0.15, "#FFFFFF", 0.015) + R(5.33, 0.15, 0.12, h - 0.15, "#FFFFFF", 0.015))
    for k in range(1, 18):
        x = 0.27 + k * 0.3
        sp.add(L(x, 0.3, x - 0.1, h - 0.05, "#D9DDE3", 0.008))
    for k in range(1, 8):
        y = 0.3 + k * 0.3
        sp.add(L(0.27, y, 5.33, y, "#D9DDE3", 0.008))
    return sp


def corner_flag(h=1.5):
    sp = Sprite(0.5, h, 300)
    sp.add(L(0.06, 0.05, 0.06, h, "#FFFFFF", 0.02) + P(poly([(0.07, 0.05), (0.45, 0.15), (0.07, 0.3)]), ORANGE, 0.008))
    return sp


def railing_back(w=40.0, h=1.2, col="#C9CED8"):
    cv = Canvas(w, h, 60)
    cv.add(R(0, 0.05, w, 0.08, col, 0.015))
    for k in range(int(w / 0.25)):
        cv.add(L(k * 0.25, 0.1, k * 0.25, h, col, 0.02))
    cv.add(R(0, h - 0.1, w, 0.1, darker(col, 0.15), 0.01))
    return cv


def seats_floor(w=20.0, d=6.0):
    cv = Canvas(w, d, 40)
    cv.add(R(0, 0, w, d, "#8A909A", 0))
    for j in range(int(d / 0.9)):
        cv.add(R(0, j * 0.9, w, 0.06, "#6B7280", 0))
        for i in range(int(w / 0.6)):
            cv.add(R(i * 0.6 + 0.06, j * 0.9 + 0.2, 0.48, 0.45, BLUE if (i + j) % 2 else ORANGE, 0.01, 0.06))
    return cv


def stadium_field(w=80.0, h=20.0):
    """the view from the stands: the floodlit field below, the far stands across it, the night sky"""
    cv = Canvas(w, h, 24, lwk=1.4)
    strip_sky(cv, "night", seed=21)
    far = stands_back(w, h * 0.55, "night", seed=23)
    cv.add('<g transform="translate(0 %.2f)">%s</g>' % (h * 0.08, "".join(far.body)))
    cv.defs += far.defs
    cv.add(R(0, h * 0.55, w, h * 0.45, cv.lin([(0, "#5DBB63", 1), (1, "#3E8E41", 1)]), 0))
    for k in range(12):
        cv.add(R(k * w / 12, h * 0.55, w / 24, h * 0.45, "#6DCB6E", 0, extra='opacity="0.35"'))
    cv.add(P(poly([(w * 0.47, h * 0.62), (w * 0.53, h * 0.62), (w * 0.56, h), (w * 0.44, h)]), "#D8C89A", 0.03, extra='opacity="0.85"'))
    return cv


# ============================================================================================ sea
def sea_back(w=80.0, h=16.0, tod="day", ship=False):
    cv = Canvas(w, h, 24, lwk=1.4)
    strip_sky(cv, tod, seed=31)
    hz = h * 0.62
    if tod == "sunset":                                  # warm water and the sun's golden path on it
        cv.add(R(0, hz, w, h - hz, cv.lin([(0, "#6B4A86", 1), (0.4, "#C8687A", 1), (1, "#F2A06A", 1)]), 0))
        rs = random.Random(35)
        for i in range(70):
            y = rs.uniform(hz + 0.1, h - 0.1)
            half = 0.6 + (y - hz) * 0.55
            x = w * 0.5 + rs.uniform(-half, half)
            cv.add(L(x, y, x + rs.uniform(0.4, 1.4), y, "#FFE3A1", 0.07, extra='opacity="0.85"'))
    else:
        cv.add(R(0, hz, w, h - hz, cv.lin([(0, "#2E8FC7", 1), (1, "#5BC0EB", 1)]), 0))
    rnd = random.Random(33)
    for i in range(160):
        x, y = rnd.uniform(0, w), rnd.uniform(hz + 0.2, h - 0.1)
        cv.add(L(x, y, x + rnd.uniform(0.3, 1.0), y, "#FFFFFF", 0.04, extra='opacity="0.5"'))
    if not ship:
        cv.add(P("M 0 %.2f Q %.2f %.2f %.2f %.2f L %.2f %.2f L 0 %.2f Z" % (hz, w * 0.08, hz - 1.6, w * 0.18, hz, w * 0.18, hz, hz), "#6DAF4B", 0.03))
    return cv


def sand_floor(w=40.0, d=40.0):
    cv = Canvas(w, d, 30, lwk=1.2)
    cv.add(R(0, 0, w, d, "#F2DDB0", 0))
    rnd = random.Random(5)
    for i in range(400):
        cv.add(C(rnd.uniform(0, w), rnd.uniform(0, d), rnd.uniform(0.02, 0.06), rnd.choice(("#E8CF9A", "#F7E8C6", "#DCC08A")), 0))
    cv.add(P("M 0 %.2f Q %.2f %.2f %.2f %.2f T %.2f %.2f L %.2f %.2f L 0 %.2f Z" % (d * 0.18, w * 0.25, d * 0.12, w * 0.5, d * 0.18, w, d * 0.16, w, 0, 0),
             "#7FD3F2", 0.03, extra='opacity="0.75"'))
    cv.add(P("M 0 %.2f Q %.2f %.2f %.2f %.2f T %.2f %.2f" % (d * 0.18, w * 0.25, d * 0.12, w * 0.5, d * 0.18, w, d * 0.16), "none", 0.08, ink="#FFFFFF"))
    for k in range(5):
        x, y = rnd.uniform(2, w - 2), rnd.uniform(d * 0.4, d - 2)
        cv.add(P("M %.2f %.2f q 0.15 -0.2 0.3 0 q -0.15 0.08 -0.3 0 Z" % (x, y), "#FFFFFF", 0.012))       # shells
    return cv


def palm_tree(h=5.5, lean=1, seed=1):
    sp = Sprite(4.0, h, 100, lwk=1.2)
    rnd = random.Random(seed)
    bx, tx = 2.0, 2.0 + lean * 0.8
    sp.add(P("M %.2f %.2f Q %.2f %.2f %.2f 1.2 L %.2f 1.2 Q %.2f %.2f %.2f %.2f Z" % (bx - 0.2, h, bx + lean * 0.2, h * 0.5, tx - 0.12, tx + 0.12, bx + lean * 0.35, h * 0.5, bx + 0.2, h), "#A9773E", LW2))
    for k in range(8):
        y = 1.4 + k * (h - 1.6) / 8
        x = bx + (tx - bx) * (1 - (y - 1.2) / (h - 1.2))
        sp.add(L(x - 0.17, y, x + 0.17, y + 0.08, darker("#A9773E", 0.2), 0.015))
    for k in range(7):
        a = -math.pi / 2 + (k - 3) * 0.45
        ex, ey = tx + math.cos(a) * 1.7 * (1 if k != 3 else 0.6), 1.2 + math.sin(a) * 0.4 + 0.9 * abs(k - 3) / 3
        sp.add(P("M %.2f 1.2 Q %.2f %.2f %.2f %.2f Q %.2f %.2f %.2f 1.25 Z" % (tx, (tx + ex) / 2, 0.6, ex, ey, (tx + ex) / 2, 1.0, tx),
                 rnd.choice(("#4E9F3D", "#5CB85C", "#3E8E41")), LW2))
    for k in range(3):
        sp.add(C(tx - 0.15 + k * 0.15, 1.32, 0.11, "#7A5235", 0.015))
    return sp


def beach_umbrella(h=2.4):
    sp = Sprite(2.4, h, 150, lwk=1.2)
    sp.add(L(1.2, 0.3, 1.2, h, "#FFFFFF", 0.04))
    for k in range(6):
        x0, x1 = 0.1 + k * 0.367, 0.1 + (k + 1) * 0.367
        sp.add(P("M 1.2 0.05 L %.3f 0.6 L %.3f 0.6 Z" % (x0, x1), ("#E63946", "#FFFFFF")[k % 2], 0.015))
    return sp


def deck_chair(h=0.9, col="#2EC4B6"):
    sp = Sprite(1.3, h, 220)
    sp.add(L(0.1, h, 0.9, 0.2, "#A9773E", 0.04) + L(0.45, h, 1.2, h - 0.25, "#A9773E", 0.04))
    sp.add(P(poly([(0.12, h - 0.1), (0.85, 0.25), (1.15, h - 0.3), (0.45, h - 0.12)]), col, 0.015))
    for k in range(4):
        sp.add(L(0.3 + k * 0.18, h - 0.2 - k * 0.12, 0.6 + k * 0.15, h - 0.25 - k * 0.12, "#FFFFFF", 0.012))
    return sp


def beach_shack(h=3.2):
    sp = Sprite(3.6, h, 120, lwk=1.2)
    sp.add(P(poly([(0.0, 1.1), (3.6, 1.1), (3.2, 0.2), (0.4, 0.2)]), "#D9B26B", LW2))
    for k in range(14):
        sp.add(L(0.4 + k * 0.2, 0.22, 0.05 + k * 0.25, 1.08, "#B8923F", 0.012))
    for x in (0.4, 3.2):
        sp.add(R(x - 0.06, 1.1, 0.12, h - 1.1, "#8A5A34", 0.012))
    sp.add(R(0.3, 2.0, 3.0, h - 2.0, "#A9773E", LW2, 0.03))
    sp.add(R(0.8, 1.3, 2.0, 0.45, "#FFFFFF", 0.015, 0.04) + T(1.8, 1.65, "COCONUT", 0.3, "#3E8E41"))
    for k in range(4):
        sp.add(C(0.7 + k * 0.7, 1.95, 0.13, "#6DAF4B", 0.012))
    return sp


def deck_floor(w=24.0, d=24.0):
    cv = Canvas(w, d, 40, lwk=1.2)
    cv.add(R(0, 0, w, d, "#C98B5A", 0))
    rnd = random.Random(8)
    for j in range(int(d / 0.25)):
        cv.add(R(0, j * 0.25, w, 0.25, mix("#C98B5A", "#B87A4A", rnd.random()), 0.006, ink="#8A5A34"))
    return cv


def pool(w=4.0, d=3.0):
    cv = Canvas(w, d, 60)
    cv.add(R(0, 0, w, d, "#E9ECF1", 0.04, 0.2) + R(0.2, 0.2, w - 0.4, d - 0.4, cv.lin([(0, "#5BC0EB", 1), (1, "#2E8FC7", 1)]), 0.02, 0.15))
    rnd = random.Random(2)
    for i in range(20):
        x, y = rnd.uniform(0.4, w - 0.6), rnd.uniform(0.4, d - 0.4)
        cv.add('<path d="M %.2f %.2f q 0.1 -0.06 0.2 0 t 0.2 0" stroke="#FFFFFF" stroke-width="0.03" fill="none" opacity="0.7"/>' % (x, y))
    return cv


def lifebuoy(h=0.9):
    sp = Sprite(0.9, h, 220)
    sp.add(C(0.45, 0.45, 0.38, ORANGE, 0.015) + C(0.45, 0.45, 0.19, "none", 0.015))
    for a in (0.6, 2.2, 3.8, 5.4):
        sp.add(L(0.45 + 0.2 * math.cos(a), 0.45 + 0.2 * math.sin(a), 0.45 + 0.37 * math.cos(a), 0.45 + 0.37 * math.sin(a), "#FFFFFF", 0.09))
    sp.add(C(0.45, 0.45, 0.38, "none", 0.015) + C(0.45, 0.45, 0.19, "none", 0.015))
    return sp


def ship_funnel(h=6.0):
    sp = Sprite(3.0, h, 90, lwk=1.2)
    sp.add(P(poly([(0.6, h), (2.4, h), (2.2, 0.6), (0.8, 0.6)]), "#FFFFFF", LW2))
    sp.add(P(poly([(0.8, 0.6), (2.2, 0.6), (2.2, 1.5), (0.78, 1.5)]), "#2B59C3", LW2) + R(0.8, 1.5, 1.4, 0.3, ORANGE, 0.015))
    for k in range(3):
        sp.add(C(1.5 + k * 0.3, 0.3 - k * 0.12, 0.25 + k * 0.08, "#EEF2F7", 0.012, extra='opacity="0.8"'))
    return sp


# ============================================================================================ road
def city_back(w=40.0, h=10.0, seed=41):
    cv = Canvas(w, h, 40, lwk=1.3)
    strip_sky(cv, "day", seed=seed)
    rnd = random.Random(seed)
    x = 0.0
    while x < w:
        bw, bh = rnd.uniform(2.4, 4.0), rnd.uniform(h * 0.45, h * 0.9)
        col = rnd.choice(("#F2D3A8", "#E9C4C9", "#CFE3D4", "#F6E6B8", "#D6D9F0", "#F0C8A0"))
        cv.add(R(x, h - bh, bw, bh, col, 0.03))
        for i in range(int(bw / 0.8)):
            for j in range(int(bh / 1.0)):
                if rnd.random() < 0.7:
                    cv.add(R(x + 0.3 + i * 0.8, h - bh + 0.4 + j * 1.0, 0.4, 0.55, "#8FD3FF" if rnd.random() < 0.5 else "#3B4A5A", 0.012))
        x += bw
    return cv


def road_floor(w=30.0, d=30.0, lanes=True, kerb=6.0):
    cv = Canvas(w, d, 30, lwk=1.2)
    cv.add(R(0, 0, w, d, "#B8A68E", 0))
    cv.add(R(0, kerb, w, d - kerb, "#4B5260", 0))
    if lanes:
        for k in range(int(w / 2)):
            cv.add(R(k * 2 + 0.2, kerb + (d - kerb) * 0.45, 1.0, 0.15, "#FFFFFF", 0))
    cv.add(R(0, kerb - 0.2, w, 0.25, "#E9ECF1", 0.02))
    return cv


def bus_shelter(h=2.8):
    sp = Sprite(3.6, h, 130, lwk=1.2)
    sp.add(R(0.0, 0.1, 3.6, 0.25, "#E63946", LW2, 0.03) + T(1.8, 0.29, "BUS STOP", 0.18, "#FFFFFF"))
    for x in (0.2, 3.4):
        sp.add(R(x - 0.05, 0.35, 0.1, h - 0.35, "#6B7280", 0.012))
    sp.add(R(0.3, 0.45, 3.0, h - 1.2, "#BFE6F2", 0.012, extra='opacity="0.5"'))
    sp.add(R(0.4, h - 0.75, 2.8, 0.12, "#8A5A34", 0.012) + R(0.6, h - 0.63, 0.08, 0.63, "#6B7280", 0.01) + R(2.9, h - 0.63, 0.08, 0.63, "#6B7280", 0.01))
    return sp


def city_bus(h=3.1):
    sp = Sprite(8.0, h, 90, lwk=1.2)
    sp.add(R(0.1, 0.15, 7.8, h - 0.65, "#FFB238", LW2, 0.25))
    sp.add(R(0.1, h - 1.2, 7.8, 0.3, "#E63946", 0.012))
    for k in range(6):
        sp.add(R(0.5 + k * 1.15, 0.45, 0.95, 0.9, "#8FD3FF", 0.015, 0.06))
    sp.add(R(7.0, 0.45, 0.7, 1.9, "#8FD3FF", 0.015, 0.06))
    sp.add(R(0.35, 0.22, 2.0, 0.18, "#1E1B1E", 0.01) + T(1.35, 0.37, "ROUTE 21", 0.14, "#FFE066"))
    for x in (1.6, 6.3):
        sp.add(C(x, h - 0.45, 0.42, "#1E1B1E", LW2) + C(x, h - 0.45, 0.16, "#C9CED8", 0.012))
    return sp


def car(h=1.45, col="#E63946"):
    sp = Sprite(4.2, h, 120, lwk=1.2)
    sp.add(P("M 0.15 %.2f L 0.2 0.75 Q 0.4 0.62 0.9 0.6 L 1.4 0.12 Q 1.6 0.05 2.6 0.05 Q 3.0 0.06 3.3 0.55 L 3.9 0.65 Q 4.1 0.7 4.1 %.2f Z" % (h - 0.35, h - 0.35), col, LW2))
    sp.add(P("M 1.55 0.18 L 2.35 0.18 L 2.35 0.58 L 1.15 0.58 Z", "#8FD3FF", 0.012) + P("M 2.5 0.18 Q 2.9 0.18 3.1 0.56 L 2.5 0.58 Z", "#8FD3FF", 0.012))
    sp.add(R(3.85, 0.75, 0.22, 0.14, "#FFF3B0", 0.01, 0.03) + R(0.18, 0.78, 0.16, 0.14, "#E63946", 0.01, 0.03))
    for x in (1.0, 3.25):
        sp.add(C(x, h - 0.35, 0.33, "#1E1B1E", LW2) + C(x, h - 0.35, 0.14, "#C9CED8", 0.012))
    return sp


def sports_bike(h=1.25):
    sp = Sprite(2.2, h, 160, lwk=1.2)
    for x in (0.42, 1.78):
        sp.add(C(x, h - 0.38, 0.36, "#1E1B1E", LW2) + C(x, h - 0.38, 0.2, "#C9CED8", 0.012))
    sp.add(P("M 0.5 0.75 L 0.9 0.35 L 1.55 0.3 Q 1.85 0.32 1.95 0.55 L 1.7 0.8 L 1.0 0.85 Z", ORANGE, LW2))
    sp.add(P("M 0.4 0.55 L 0.95 0.42 L 0.9 0.32 L 0.35 0.45 Z", "#1E1B1E", 0.012))
    sp.add(L(1.78, h - 0.38, 1.7, 0.55, "#6B7280", 0.03) + L(1.7, 0.4, 1.95, 0.3, "#3a3540", 0.03))
    sp.add(R(1.85, 0.4, 0.14, 0.1, "#FFF3B0", 0.008, 0.02))
    return sp


def hills_back(w=80.0, h=16.0, snow=True, seed=51, ground="#5F8E5A", caps=1.0):
    """far ranges with snow caps (caps > 1: big snowy peaks - barf wale pahaad), a near band in `ground` (green hills,
    or snow for the glacier)"""
    cv = Canvas(w, h, 24, lwk=1.4)
    strip_sky(cv, "day", seed=seed)
    rnd = random.Random(seed)
    for layer, (col, top, snow_k) in enumerate((("#9FB4D6", 0.25, 1.0 * caps), ("#7C9AC4", 0.4, 0.7 * caps), (ground, 0.62, 0.0))):
        x, pts = -2.0, []
        while x < w + 4:
            pts.append((x, h * top + rnd.uniform(-1.5, 1.5) if layer < 2 else h * top + rnd.uniform(-0.6, 0.6)))
            x += rnd.uniform(3.0, 7.0) if layer < 2 else rnd.uniform(2.0, 4.0)
        d = "M -2 %.2f " % h + " ".join("L %.2f %.2f" % p for p in pts) + " L %.2f %.2f Z" % (w + 4, h)
        cv.add(P(d, col, 0.04))
        if snow and snow_k:
            for i in range(1, len(pts) - 1):
                (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
                if y1 < y0 and y1 < y2:
                    s = min(0.75, 0.35 * snow_k)
                    cv.add(P("M %.2f %.2f L %.2f %.2f L %.2f %.2f L %.2f %.2f L %.2f %.2f Z" % (
                        x1 + (x0 - x1) * s, y1 + (y0 - y1) * s, x1, y1, x1 + (x2 - x1) * s, y1 + (y2 - y1) * s,
                        x1 + (x2 - x1) * s * 0.4, y1 + (y2 - y1) * s * 0.8, x1 + (x0 - x1) * s * 0.4, y1 + (y0 - y1) * s * 0.7), "#FFFFFF", 0.03))
    return cv


def milestone(h=1.1):
    sp = Sprite(0.7, h, 260)
    sp.add(P("M 0.08 %.2f L 0.08 0.35 Q 0.08 0.05 0.35 0.05 Q 0.62 0.05 0.62 0.35 L 0.62 %.2f Z" % (h, h), "#FFFFFF", 0.015))
    sp.add(P("M 0.08 0.35 Q 0.08 0.05 0.35 0.05 Q 0.62 0.05 0.62 0.35 Z", "#FFB238", 0.012))
    sp.add(T(0.35, 0.6, "MANZIL", 0.09, INK) + T(0.35, 0.8, "12 KM", 0.11, INK))
    return sp


def dhaba_board(h=2.4):
    sp = Sprite(2.4, h, 160)
    sp.add(R(0.1, 0.1, 2.2, 0.9, "#FFC93C", LW2, 0.04) + T(1.2, 0.5, "DHABA", 0.32, "#B0261E") + T(1.2, 0.85, "garam paratha", 0.16, "#3a3540"))
    for x in (0.35, 2.05):
        sp.add(R(x - 0.05, 1.0, 0.1, h - 1.0, "#8A5A34", 0.012))
    return sp


# ============================================================================================ mountains
def pine(h=4.0, seed=1, snow=False):
    sp = Sprite(2.4, h, 110, lwk=1.2)
    sp.add(R(1.12, h - 0.6, 0.16, 0.6, "#6B4A2E", 0.012))
    for k in range(4):
        y0 = 0.2 + k * (h - 0.9) / 4
        y1 = y0 + (h - 0.6) / 2.6
        hw = 0.35 + k * 0.25
        sp.add(P(poly([(1.2, y0), (1.2 + hw, y1), (1.2 - hw, y1)]), ("#2F6B4F", "#3E7F5C", "#2F6B4F", "#3E7F5C")[k], LW2))
        if snow:
            sp.add(P(poly([(1.2, y0), (1.2 + hw * 0.4, y0 + (y1 - y0) * 0.4), (1.2 - hw * 0.4, y0 + (y1 - y0) * 0.4)]), "#FFFFFF", 0.01))
    return sp


def prayer_flags(w=7.0, h=1.4):
    sp = Sprite(w, h, 120)
    cols = ("#2B59C3", "#FFFFFF", "#E63946", "#1E7A46", "#FFC93C")
    n = int(w / 0.35)
    sp.add('<path d="M 0 0.1 Q %.2f %.2f %.2f 0.1" stroke="%s" stroke-width="0.02" fill="none"/>' % (w / 2, h * 0.5, w, INK))
    for k in range(n):
        t = (k + 0.5) / n
        x = t * w
        y = 0.1 + 4 * (h * 0.5 - 0.1) * t * (1 - t) * 0.8
        sp.add(R(x - 0.11, y, 0.22, 0.3, cols[k % 5], 0.01))
    return sp


def signpost(h=2.0, words=("BASE CAMP 3 KM", "VIEWPOINT 1 KM")):
    sp = Sprite(1.8, h, 180)
    sp.add(R(0.85, 0.2, 0.1, h - 0.2, "#8A5A34", 0.012))
    for k, wd in enumerate(words):
        y = 0.25 + k * 0.42
        sp.add(P(poly([(0.2, y), (1.45, y), (1.65, y + 0.16), (1.45, y + 0.32), (0.2, y + 0.32)]) if k % 2 == 0 else
                 poly([(0.15, y + 0.16), (0.35, y), (1.6, y), (1.6, y + 0.32), (0.35, y + 0.32)]), "#C98B5A", 0.012))
        sp.add(T(0.9, y + 0.22, wd, 0.12, "#FFF6EA"))
    return sp


def rest_rock(h=0.7):
    sp = Sprite(1.6, h, 200)
    sp.add(P("M 0.05 %.2f Q 0.1 0.2 0.6 0.1 Q 1.3 0.05 1.55 %.2f Z" % (h, h), "#9AA0AA", LW2))
    sp.add(P("M 0.4 0.3 Q 0.7 0.2 0.9 0.32", "none", 0.012, ink="#7F8C99"))
    return sp


def trail_floor(w=30.0, d=30.0, snow=False):
    cv = Canvas(w, d, 30, lwk=1.2)
    cv.add(R(0, 0, w, d, "#FFFFFF" if snow else "#86B06A", 0))
    rnd = random.Random(9)
    if not snow:
        for i in range(300):
            x, y = rnd.uniform(0, w), rnd.uniform(0, d)
            cv.add(L(x, y, x + rnd.uniform(-0.05, 0.05), y - 0.12, rnd.choice(("#6E9A55", "#9AC27A")), 0.02))
    else:
        for i in range(120):
            cv.add(E(rnd.uniform(0, w), rnd.uniform(0, d), rnd.uniform(0.3, 1.0), 0.08, "#E6F0F8", 0))
    cv.add(P("M %.2f 0 L %.2f 0 L %.2f %.2f L %.2f %.2f Z" % (w / 2 - 1.3, w / 2 + 1.3, w / 2 + 2.6, d, w / 2 - 2.6, d),
             "#E6F0F8" if snow else "#B79A6B", 0.03))
    for i in range(30):
        cv.add(C(rnd.uniform(w / 2 - 2.5, w / 2 + 2.5), rnd.uniform(0, d), rnd.uniform(0.06, 0.16), "#9AA0AA" if not snow else "#C9D6E2", 0.01))
    return cv


def tent(h=1.8, col=ORANGE):
    sp = Sprite(2.6, h, 160)
    sp.add(P(poly([(0.1, h), (1.3, 0.1), (2.5, h)]), col, LW2))
    sp.add(P(poly([(1.0, h), (1.3, 0.5), (1.6, h)]), darker(col, 0.3), 0.012))
    sp.add(L(1.3, 0.1, 1.3, 0.0, "#6B7280", 0.02))
    return sp


def snowman(h=1.6):
    sp = Sprite(1.2, h, 200)
    sp.add(C(0.6, h - 0.42, 0.4, "#FFFFFF", LW2) + C(0.6, h - 1.0, 0.28, "#FFFFFF", LW2) + C(0.6, 0.38, 0.22, "#FFFFFF", LW2))
    sp.add(C(0.53, 0.34, 0.025, INK, 0) + C(0.67, 0.34, 0.025, INK, 0) + P(poly([(0.6, 0.4), (0.82, 0.43), (0.6, 0.45)]), ORANGE, 0.008))
    sp.add(R(0.38, 0.52, 0.44, 0.1, "#E63946", 0.01, 0.03) + R(0.68, 0.55, 0.1, 0.3, "#E63946", 0.01, 0.02))
    sp.add(R(0.45, 0.02, 0.3, 0.18, "#1E1B1E", 0.01) + R(0.38, 0.17, 0.44, 0.05, "#1E1B1E", 0.01))
    return sp


def ice_blocks(h=1.2):
    sp = Sprite(2.4, h, 160)
    for x, w, hh in ((0.1, 0.8, 0.9), (0.85, 0.7, 1.15), (1.5, 0.8, 0.7)):
        sp.add(P(poly([(x, h), (x + 0.05, h - hh), (x + w * 0.6, h - hh - 0.05), (x + w, h - hh + 0.1), (x + w, h)]), "#CFEFFC", LW2))
        sp.add(L(x + 0.15, h - hh + 0.15, x + 0.3, h - 0.2, "#FFFFFF", 0.02))
    return sp


# ============================================================================================ the sets
def cricket_ground(S, tex, prop, VA, PR):
    S.back(tex(stands_back, "w_stands_day", 60.0, 12.0, "day", 7), -30, 30, 26, 0, 12)
    S.floor(tex(grass_turf, "w_turf_cricket"), -20, 20, -10, 26)
    S.floor(tex(pitch_strip, "w_pitch"), -1.5, 1.5, -2.0, 18.0, z=0.004, order=-1.5, strips=1)
    S.sp(prop(stumps, "w_stumps"), 0.0, 1.4)
    S.sp(prop(stumps, "w_stumps"), 0.0, 16.0)
    S.sp(prop(sightscreen, "w_sightscreen"), 0.0, 22.0)
    S.sp(prop(scoreboard, "w_scoreboard"), -8.5, 20.0)
    S.sp(prop(boundary_boards, "w_boundary_boards"), 7.5, 19.0)
    S.sp(prop(boundary_boards, "w_boundary_boards_2", words=("GO TEAM", "SIX", "FOUR", "OUT!")), -7.0, 21.0)
    S.sp(prop(small_stand, "w_small_stand"), 11.0, 15.0)
    S.zone(-9, -4, 8, 18)
    S.zone(4, 9, 8, 18)


def football_ground(S, tex, prop, VA, PR):
    S.back(tex(stands_back, "w_stands_day_2", 60.0, 12.0, "day", 9, board="GOAL!"), -30, 30, 28, 0, 12)
    S.floor(tex(grass_turf, "w_turf_football", lines=True), -20, 20, -10, 28)
    S.sp(prop(goalpost, "w_goalpost"), 0.0, 6.0)
    S.sp(prop(corner_flag, "w_corner_flag"), -7.0, 4.0)
    S.sp(prop(corner_flag, "w_corner_flag"), 7.0, 4.0)
    S.sp(prop(small_stand, "w_small_stand"), -10.0, 14.0)
    S.sp(prop(boundary_boards, "w_boards_fb", words=("GOAL!", "PLAY FAIR", "GO TEAM", "KICK OFF")), 6.5, 16.0)
    S.zone(-9, -4, 9, 18)
    S.zone(4, 9, 9, 18)


def stadium_stands(S, tex, prop, VA, PR):
    S.back(tex(stadium_field, "w_stadium_field"), -40, 40, 40, -12, 22)
    S.back(tex(railing_back, "w_railing_blue", 20.0, 1.1, BLUE), -10, 10, 1.6, 0, 1.1)
    S.floor(tex(seats_floor, "w_seats"), -10, 10, -6, 1.6)
    S.zone(-8, -2.0, -3.5, 1.2)                     # (the floodlights glow in the texture - no big white discs)
    S.zone(2.0, 8, -3.5, 1.2)


def beach(S, tex, prop, VA, PR, tod="day"):
    S.back(tex(sea_back, "w_sea_back" + ("" if tod == "day" else "_" + tod), tod=tod), -45, 45, 30, -6, 16)
    S.floor(tex(sand_floor, "w_sand"), -20, 20, -10, 30)
    S.sp(prop(palm_tree, "w_palm_a"), -5.5, 5.0)
    S.sp(prop(palm_tree, "w_palm_b", lean=-1, seed=3), 6.0, 6.5)
    S.sp(prop(palm_tree, "w_palm_a"), -9.0, 11.0)
    S.sp(prop(beach_umbrella, "w_umbrella"), 3.2, 2.4)
    S.sp(prop(deck_chair, "w_deck_chair"), 3.6, 2.0)
    S.sp(prop(deck_chair, "w_deck_chair_2", col="#FFC93C"), 2.4, 2.6)
    S.sp(prop(beach_shack, "w_beach_shack"), -4.0, 9.0)
    S.zone(-9, -4.5, 8, 16)
    S.zone(4.5, 9, 9, 16)


def cruise_deck(S, tex, prop, VA, PR):
    S.back(tex(sea_back, "w_sea_back_ship", ship=True), -45, 45, 30, -8, 16)
    S.back(tex(railing_back, "w_railing_white", 24.0, 1.2, "#FFFFFF"), -12, 12, 7.0, 0, 1.2)
    S.lwall(tex(railing_back, "w_railing_white_l", 20.0, 1.2, "#FFFFFF"), -8, -10, 7.0, 0, 1.2)
    S.rwall(tex(railing_back, "w_railing_white_r", 20.0, 1.2, "#FFFFFF"), 8, -10, 7.0, 0, 1.2)
    S.floor(tex(deck_floor, "w_deck_floor"), -12, 12, -10, 7.0)
    S.floor(tex(pool, "w_pool"), 2.0, 6.0, 2.5, 5.5, z=0.004, order=-1.5, strips=1)
    S.sp(prop(deck_chair, "w_deck_chair"), -3.4, 2.2)
    S.sp(prop(deck_chair, "w_deck_chair_2", col="#FFC93C"), -2.2, 2.8)
    S.sp(prop(lifebuoy, "w_lifebuoy"), -6.0, 6.8, z=0.4)
    S.sp(prop(lifebuoy, "w_lifebuoy"), 6.5, 6.8, z=0.4)
    S.sp(prop(ship_funnel, "w_funnel"), -6.5, 12.0)
    S.zone(-7.5, -4.2, 3, 6.5)
    S.zone(6.4, 7.6, 3, 6.5)


def bus_stop(S, tex, prop, VA, PR):
    S.back(tex(city_back, "w_city_back"), -20, 20, 14, 0, 10)
    S.floor(tex(road_floor, "w_road_city"), -15, 15, -10, 14)
    S.sp(prop(bus_shelter, "w_bus_shelter"), -2.6, 2.2)
    S.sp(prop(city_bus, "w_city_bus"), 3.5, 8.0)
    lp = prop(PR.lamp_post, "lamp_post_day", "day")
    S.sp(lp, 4.6, 2.0)
    S.zone(-8, -4.5, 2, 5)
    S.zone(4.8, 8, 1.5, 4)


def road_trip(S, tex, prop, VA, PR):
    S.back(tex(hills_back, "w_hills"), -45, 45, 34, -8, 16)
    S.floor(tex(road_floor, "w_road_highway", kerb=7.0), -20, 20, -10, 34)
    S.sp(prop(car, "w_car_red"), 2.3, 3.8)
    S.sp(prop(sports_bike, "w_sports_bike"), -1.45, 2.3)
    S.sp(prop(milestone, "w_milestone"), -2.6, 1.4)
    S.sp(prop(dhaba_board, "w_dhaba_board"), -6.0, 6.0)
    S.sp(prop(pine, "w_pine_road", seed=2), -8.5, 9.0)
    S.sp(prop(pine, "w_pine_road", seed=2), 9.0, 10.0)
    S.zone(-9, -4.5, 5, 9)


def mountain_trail(S, tex, prop, VA, PR):
    S.back(tex(hills_back, "w_himalaya", 80.0, 18.0, True, 57, caps=1.7), -45, 45, 36, -6, 18)
    S.floor(tex(trail_floor, "w_trail"), -20, 20, -10, 36)
    for i, (x, y) in enumerate(((-4.5, 3.0), (5.0, 4.0), (-7.0, 8.0), (7.5, 10.0), (-10, 14), (10, 16))):
        S.sp(prop(pine, "w_pine_%d" % (i % 2), seed=i % 2, h=(4.0, 4.8)[i % 2]), x, y)
    S.sp(prop(prayer_flags, "w_prayer_flags"), 0.0, 6.0, z=1.6, shadow=False)
    S.sp(prop(signpost, "w_signpost"), 2.4, 1.8)
    S.sp(prop(rest_rock, "w_rest_rock"), -2.6, 1.6)
    S.sp(prop(tent, "w_tent_blue", col="#2B9EB3"), 1.9, 4.6)
    S.zone(-9, -5, 8, 16)


def glacier(S, tex, prop, VA, PR):
    S.back(tex(hills_back, "w_glacier_peaks", 80.0, 18.0, True, 63, ground="#DCE9F5", caps=2.0), -45, 45, 34, -2, 18)
    S.floor(tex(trail_floor, "w_snowfield", snow=True), -20, 20, -10, 34)
    S.sp(prop(tent, "w_tent"), -2.0, 4.4)
    S.sp(prop(snowman, "w_snowman"), 1.45, 2.4)
    S.sp(prop(ice_blocks, "w_ice_blocks"), -5.0, 5.5)
    for i, (x, y) in enumerate(((-7.0, 9.0), (7.5, 11.0))):
        S.sp(prop(pine, "w_pine_snow", seed=4, snow=True), x, y)
    S.zone(-9, -5, 8, 14)
