"""Everyday art for the date-life episodes (Dec 2026): the things they talk about in their hands, and two more
backgrounds. Same chibi style, original designs only: no brands, no logos, no real places, no animals (no birds in the
park, no street dogs).

Sets (casual kind, variant C, tools/stage3d.py, built by build_sets.py):
  chai_tapri  dusk  - a street corner: a chai stall (kettle on the stove, glass jars, a "GARAM CHAI" board), a chaat
                      cart with a glass box of puris, plastic stools, string lights, shops with shutters behind
  park        day   - a city park: trees, a paved path, flower beds, a fountain, a kulfi / ice-cream cart, benches,
                      lamp posts, the city far behind
Hand props (data/props.json; held in the inner hand): chai_cup (kulhad), popcorn_tub, samosa_plate, bill_folder,
mehendi_cone, jalebi_plate, gulab_jamun_bowl, shopping_bag, menu_card, mic, movie_tickets, book, ice_cream, puchka_plate.
"""
import math
import random

from setkit import (INK, C, Canvas, E, L, P, R, Sprite, T, bulbs, darker, leaf, lighter, mix, poly, sky)
from valentine import bench

LW2 = 0.02


def steam(sp, x, y, h, n=3):
    for k in range(n):
        x0 = x + (k - (n - 1) / 2) * 0.025
        sp.add('<path d="M %.4f %.4f q -0.018 %.4f 0 %.4f q 0.018 %.4f 0 %.4f" stroke="#FFFFFF" stroke-width="0.008" fill="none" '
               'stroke-linecap="round" opacity="0.8"/>' % (x0, y, -h / 4, -h / 2, -h / 4, -h / 2))


def plate(sp, cx, cy, w, col="#D9DDE3"):
    sp.add(E(cx, cy, w / 2, w * 0.12, darker(col, 0.15), 0.006) + E(cx, cy - 0.005, w / 2 - 0.01, w * 0.1, col, 0.004))


# ============================================================================================ hand props
def hp_chai_cup():
    """a kulhad (clay cup) of hot chai"""
    sp = Sprite(0.11, 0.2, 1600)
    sp.add(P("M 0.012 0.085 L 0.098 0.085 L 0.086 0.195 L 0.024 0.195 Z", "#B5652E", 0.006))
    sp.add(E(0.055, 0.085, 0.043, 0.012, "#C98B5A", 0.006) + E(0.055, 0.087, 0.036, 0.008, "#D9A066", 0))
    sp.add(L(0.03, 0.12, 0.035, 0.18, "#D98A4E", 0.006, extra='opacity="0.6"'))
    steam(sp, 0.055, 0.07, 0.06)
    return sp


def hp_popcorn_tub():
    sp = Sprite(0.2, 0.26, 1300)
    sp.add(P("M 0.02 0.09 L 0.18 0.09 L 0.16 0.255 L 0.04 0.255 Z", "#FFFFFF", 0.007))
    for k in range(4):
        x0 = 0.035 + k * 0.04
        sp.add(P("M %.3f 0.09 L %.3f 0.09 L %.3f 0.255 L %.3f 0.255 Z" % (x0, x0 + 0.02, x0 + 0.017, x0 - 0.002), "#E63946", 0))
    sp.add(P("M 0.02 0.09 L 0.18 0.09 L 0.16 0.255 L 0.04 0.255 Z", "none", 0.007))
    rnd = random.Random(3)
    for i in range(22):
        x, y = rnd.uniform(0.03, 0.17), rnd.uniform(0.03, 0.095)
        sp.add(C(x, y, rnd.uniform(0.014, 0.02), "#FFF6DA", 0.004) + C(x + 0.004, y - 0.004, 0.006, "#FFE19A", 0))
    return sp


def hp_samosa_plate():
    sp = Sprite(0.32, 0.18, 1300)
    plate(sp, 0.16, 0.14, 0.3)
    for x, y, rot in ((0.1, 0.11, -12), (0.17, 0.1, 6), (0.235, 0.115, 18)):
        sp.add(P(poly([(x - 0.045, y + 0.03), (x + 0.045, y + 0.03), (x, y - 0.05)]), "#D99A45", 0.006,
                 extra='transform="rotate(%d %.3f %.3f)"' % (rot, x, y)))
        sp.add(L(x - 0.02, y + 0.005, x + 0.02, y + 0.005, "#B87A30", 0.004, extra='transform="rotate(%d %.3f %.3f)"' % (rot, x, y)))
    sp.add(E(0.06, 0.135, 0.028, 0.012, "#3E8E41", 0.004))                             # green chutney
    return sp


def hp_bill_folder():
    sp = Sprite(0.18, 0.26, 1300)
    sp.add(R(0.03, 0.0, 0.1, 0.12, "#FFFFFF", 0.005))
    for k in range(4):
        sp.add(L(0.045, 0.025 + k * 0.022, 0.115, 0.025 + k * 0.022, "#9AA0AA", 0.004))
    sp.add(R(0.01, 0.06, 0.16, 0.2, "#2A2A30", 0.007, 0.01))
    sp.add(T(0.09, 0.17, "BILL", 0.03, "#E3B94F"))
    return sp


def hp_mehendi_cone():
    sp = Sprite(0.06, 0.22, 1600)
    sp.add(P(poly([(0.008, 0.02), (0.052, 0.02), (0.03, 0.2)]), "#E8DCC0", 0.005))
    sp.add(P(poly([(0.02, 0.15), (0.04, 0.15), (0.03, 0.2)]), "#6B3E1E", 0.004))
    sp.add(R(0.006, 0.0, 0.048, 0.025, "#C0392B", 0.005, 0.005))
    return sp


def hp_jalebi_plate():
    sp = Sprite(0.32, 0.18, 1300)
    plate(sp, 0.16, 0.14, 0.3)
    for x, y in ((0.1, 0.11), (0.17, 0.1), (0.235, 0.11), (0.135, 0.07), (0.205, 0.072)):
        d = "M %.3f %.3f " % (x, y) + " ".join("L %.4f %.4f" % (x + math.cos(a) * 0.006 * a, y + math.sin(a) * 0.004 * a)
                                               for a in [i * 0.35 for i in range(1, 22)])
        sp.add('<path d="%s" stroke="%s" stroke-width="0.017" fill="none" stroke-linecap="round"/>' % (d, INK))
        sp.add('<path d="%s" stroke="#F28C28" stroke-width="0.011" fill="none" stroke-linecap="round"/>' % d)
    return sp


def hp_gulab_jamun_bowl():
    sp = Sprite(0.24, 0.17, 1400)
    sp.add(P("M 0.02 0.07 Q 0.12 0.2 0.22 0.07 Z", "#E9ECF1", 0.007))
    sp.add(E(0.12, 0.07, 0.1, 0.022, "#E8A33D", 0.006))
    for x in (0.08, 0.12, 0.16):
        sp.add(C(x, 0.06, 0.026, "#7A3B1E", 0.005) + C(x - 0.008, 0.052, 0.007, "#B5652E", 0))
    return sp


def hp_shopping_bag(col="#F28DB2"):
    sp = Sprite(0.3, 0.42, 1100)
    sp.add('<path d="M 0.09 0.13 Q 0.09 0.02 0.15 0.02 Q 0.21 0.02 0.21 0.13" stroke="%s" stroke-width="0.022" fill="none"/>' % INK)
    sp.add('<path d="M 0.09 0.13 Q 0.09 0.02 0.15 0.02 Q 0.21 0.02 0.21 0.13" stroke="#FFFFFF" stroke-width="0.012" fill="none"/>')
    sp.add(R(0.02, 0.12, 0.26, 0.29, col, 0.008, 0.01))
    sp.add(R(0.02, 0.12, 0.26, 0.04, darker(col, 0.12), 0.006))
    sp.add(C(0.15, 0.27, 0.035, "#FFFFFF", 0.005) + C(0.15, 0.27, 0.015, col, 0))
    return sp


def hp_menu_card():
    sp = Sprite(0.2, 0.28, 1300)
    sp.add(R(0.01, 0.0, 0.18, 0.27, "#7A2E2E", 0.007, 0.012))
    sp.add(R(0.025, 0.02, 0.15, 0.23, "#FFF3DC", 0.004, 0.008))
    sp.add(T(0.1, 0.075, "MENU", 0.034, "#7A2E2E"))
    for k in range(5):
        sp.add(L(0.04, 0.11 + k * 0.026, 0.12, 0.11 + k * 0.026, "#B8A88A", 0.004) + L(0.135, 0.11 + k * 0.026, 0.16, 0.11 + k * 0.026, "#B8A88A", 0.004))
    return sp


def hp_mic():
    sp = Sprite(0.07, 0.26, 1600)
    sp.add(R(0.024, 0.07, 0.022, 0.18, "#2A2A30", 0.005, 0.008))
    sp.add(C(0.035, 0.045, 0.032, "#C9CED8", 0.006))
    for k in range(5):
        sp.add(L(0.01 + k * 0.012, 0.02, 0.01 + k * 0.012, 0.07, "#8A909A", 0.003))
    sp.add(R(0.02, 0.07, 0.03, 0.02, "#E3B94F", 0.004))
    return sp


def hp_movie_tickets():
    sp = Sprite(0.16, 0.12, 1500)
    for k, (dx, rot, col) in enumerate(((0.0, -8, "#FFC93C"), (0.02, 6, "#FF8FB7"))):
        g = 'transform="rotate(%d 0.08 0.06)"' % rot
        sp.add(R(0.02 + dx, 0.025, 0.11, 0.065, col, 0.005, 0.006, extra=g))
        sp.add(L(0.1 + dx, 0.03, 0.1 + dx, 0.085, INK, 0.003, extra=g + ' stroke-dasharray="0.006 0.005"'))
        sp.add(T(0.06 + dx, 0.068, "ADMIT 1", 0.016, INK, extra=g))
    return sp


def hp_book():
    sp = Sprite(0.18, 0.24, 1300)
    sp.add(R(0.02, 0.01, 0.14, 0.22, "#2E6B8A", 0.007, 0.01))
    sp.add(R(0.02, 0.01, 0.025, 0.22, darker("#2E6B8A", 0.2), 0.005))
    sp.add(R(0.06, 0.06, 0.08, 0.04, "#FFF3DC", 0.004))
    sp.add(L(0.06, 0.15, 0.14, 0.15, "#FFF3DC", 0.005))
    return sp


def hp_ice_cream():
    sp = Sprite(0.09, 0.2, 1600)
    sp.add(P(poly([(0.012, 0.085), (0.078, 0.085), (0.045, 0.195)]), "#D9A066", 0.005))
    for k in range(4):
        sp.add(L(0.02 + k * 0.016, 0.09, 0.045 + k * 0.004, 0.18, "#B5652E", 0.003))
    sp.add(C(0.045, 0.065, 0.036, "#FFB3C7", 0.006) + C(0.033, 0.05, 0.01, "#FFFFFF", 0, extra='opacity="0.7"'))
    sp.add(C(0.06, 0.035, 0.008, "#E63946", 0.004))
    return sp


def hp_puchka_plate():
    sp = Sprite(0.3, 0.17, 1300)
    plate(sp, 0.15, 0.13, 0.28, "#C9CED8")
    for x, y in ((0.09, 0.1), (0.15, 0.095), (0.21, 0.1), (0.12, 0.065), (0.18, 0.065)):
        sp.add(C(x, y, 0.03, "#E8B65A", 0.005) + C(x, y - 0.008, 0.012, "#7A4A1E", 0))
    return sp


HAND_PROPS = {"chai_cup": (hp_chai_cup, {}), "popcorn_tub": (hp_popcorn_tub, {}), "samosa_plate": (hp_samosa_plate, {}),
              "bill_folder": (hp_bill_folder, {}), "mehendi_cone": (hp_mehendi_cone, {}),
              "jalebi_plate": (hp_jalebi_plate, {}), "gulab_jamun_bowl": (hp_gulab_jamun_bowl, {}),
              "shopping_bag": (hp_shopping_bag, {}), "menu_card": (hp_menu_card, {}), "mic": (hp_mic, {}),
              "movie_tickets": (hp_movie_tickets, {}), "book": (hp_book, {}), "ice_cream": (hp_ice_cream, {}),
              "puchka_plate": (hp_puchka_plate, {})}


# ============================================================================================ chai tapri
def tapri_stall(h=2.6):
    """the chai stall: a tin roof, a counter, a kettle steaming on the stove, glass jars, a board"""
    sp = Sprite(2.4, h, 200, lwk=1.1)
    sp.add(P(poly([(0.0, 0.42), (2.4, 0.42), (2.25, 0.12), (0.15, 0.12)]), "#7F8C99", LW2))       # tin roof
    for k in range(10):
        x = 0.25 + k * 0.21
        sp.add(L(x, 0.14, x - 0.03, 0.41, darker("#7F8C99", 0.2), 0.01))
    for x in (0.12, 2.28):
        sp.add(R(x - 0.04, 0.42, 0.08, h - 0.42, "#6B4A2E", 0.012))
    sp.add(R(0.3, 0.48, 1.8, 0.36, "#FFC93C", LW2, 0.04))                                           # the board
    sp.add(T(1.2, 0.74, "GARAM CHAI", 0.22, "#B0261E"))
    sp.add(R(0.1, 1.55, 2.2, h - 1.55, "#8A5A34", LW2, 0.03))                                       # counter
    for k in range(3):
        sp.add(L(0.15, 1.75 + k * 0.28, 2.25, 1.75 + k * 0.28, darker("#8A5A34", 0.2), 0.012))
    sp.add(R(1.35, 1.38, 0.55, 0.17, "#3a3540", 0.012, 0.02))                                       # stove + kettle
    sp.add(P("M 1.42 1.38 Q 1.4 1.1 1.62 1.08 Q 1.84 1.1 1.82 1.38 Z", "#C9CED8", 0.014))
    sp.add(P("M 1.82 1.24 Q 1.96 1.2 1.98 1.12", "none", 0.02))
    sp.add(E(1.62, 1.06, 0.08, 0.025, "#9AA0AA", 0.01))
    for k in range(4):
        x0 = 1.5 + k * 0.08
        sp.add('<path d="M %.3f 1.0 q -0.04 -0.12 0 -0.24 q 0.04 -0.12 0 -0.24" stroke="#FFFFFF" stroke-width="0.03" fill="none" '
               'stroke-linecap="round" opacity="0.55"/>' % x0)
    for k, col in enumerate(("#F5D58A", "#E8B65A", "#F7E6B8")):                                    # biscuit jars
        x = 0.35 + k * 0.3
        sp.add(R(x, 1.2, 0.24, 0.35, "#DDEFF7", 0.012, 0.03) + R(x + 0.02, 1.3, 0.2, 0.23, col, 0) + R(x - 0.01, 1.15, 0.26, 0.07, "#E63946", 0.01, 0.02))
    for k in range(6):                                                                              # cups on the counter
        sp.add(P("M %.3f 1.47 L %.3f 1.47 L %.3f 1.55 L %.3f 1.55 Z" % (0.35 + k * 0.12, 0.43 + k * 0.12, 0.42 + k * 0.12, 0.36 + k * 0.12), "#B5652E", 0.008))
    for k, col in enumerate(("#FFC93C", "#2EC4B6", "#FF8FB7", "#3A86FF", "#FFC93C", "#FB5607")):     # snack packets
        x = 0.3 + k * 0.3
        sp.add(L(x + 0.08, 0.42, x + 0.08, 0.95, "#4a3a30", 0.008))
        sp.add(R(x, 0.95, 0.16, 0.22, col, 0.01, 0.02))
    return sp


def chaat_cart(h=2.1):
    """a chaat / puchka cart: wheels, a glass box of puris, steel pots, a little sign"""
    sp = Sprite(2.0, h, 200, lwk=1.1)
    sp.add(R(0.1, 1.05, 1.8, 0.55, "#2E6B8A", LW2, 0.04))
    for x in (0.4, 1.6):
        sp.add(C(x, 1.82, 0.26, "#3a3540", LW2) + C(x, 1.82, 0.08, "#C9CED8", 0.012))
    sp.add(R(0.25, 0.55, 0.9, 0.5, "#DDEFF7", 0.014, 0.03, extra='opacity="0.9"'))
    rnd = random.Random(5)
    for i in range(30):
        sp.add(C(0.32 + rnd.uniform(0, 0.76), 0.7 + rnd.uniform(0, 0.3), 0.05, "#E8B65A", 0.006))
    for k, x in enumerate((1.3, 1.6)):
        sp.add(P("M %.2f 1.05 L %.2f 0.75 Q %.2f 0.7 %.2f 0.75 L %.2f 1.05 Z" % (x - 0.13, x - 0.12, x, x + 0.12, x + 0.13), "#C9CED8", 0.012))
    sp.add(R(0.5, 0.18, 1.0, 0.3, "#FFF6EA", 0.014, 0.03))
    sp.add(T(1.0, 0.39, "CHAAT", 0.17, "#B0261E"))
    for x in (0.55, 1.45):
        sp.add(L(x, 0.48, x, 0.55, "#4a3a30", 0.02))
    return sp


def stools(h=0.5):
    sp = Sprite(1.1, h, 220)
    for x, col in ((0.25, "#E63946"), (0.8, "#2EC4B6")):
        sp.add(R(x - 0.2, 0.05, 0.4, 0.07, col, LW2, 0.03))
        for dx in (-0.16, 0.12):
            sp.add(R(x + dx, 0.12, 0.05, h - 0.12, darker(col, 0.15), 0.01))
    return sp


def street_back(w=30.0, h=10.0):
    """dusk street: shop fronts with shutters and boards, balconies, string lights, a warm sky"""
    cv = Canvas(w, h, 50, lwk=1.3)
    cv.add(R(0, 0, w, h, cv.lin([(0, "#3C3F7A", 1), (0.5, "#C46A6A", 1), (0.8, "#F2A65A", 1), (1, "#F2C38A", 1)]), 0))
    rnd = random.Random(21)
    names = ("KIRANA STORE", "SWEETS", "TAILOR", "XEROX", "GENERAL STORE", "TEA & SNACKS", "FLOWERS", "BOOKS")
    x = 0.0
    while x < w:
        bw = rnd.uniform(3.0, 4.2)
        col = rnd.choice(("#F2D3A8", "#E9C4C9", "#CFE3D4", "#F6E6B8", "#D6D9F0", "#F0C8A0"))
        top = rnd.uniform(0.4, 2.0)
        cv.add(R(x, top, bw, h - top, col, 0.03))
        cv.add(R(x + 0.2, h - 2.9, bw - 0.4, 0.55, rnd.choice(("#1E7A46", "#B0261E", "#2E6B8A", "#6B3E2E")), 0.025, 0.04))
        cv.add(T(x + bw / 2, h - 2.5, rnd.choice(names), 0.3, "#FFF6EA"))
        shut = h - 2.3
        cv.add(R(x + 0.3, shut, bw - 0.6, 2.3, "#FFE7B0" if rnd.random() < 0.6 else "#9AA0AA", 0.025))
        if rnd.random() < 0.6:
            cv.add(R(x + 0.3, shut, bw - 0.6, 2.3, cv.lin([(0, "#FFF3C4", 0.6), (1, "#FFC861", 0.2)]), 0))
        else:
            for k in range(int(2.3 / 0.12)):
                cv.add(L(x + 0.3, shut + k * 0.12, x + bw - 0.3, shut + k * 0.12, "#7F8C99", 0.012))
        for wy in (top + 0.6,):
            for k in (-1, 1):
                wx = x + bw / 2 + k * bw * 0.25
                cv.add(R(wx - 0.35, wy, 0.7, 0.9, "#FFD98A" if rnd.random() < 0.6 else "#3B4A5A", 0.02, 0.02))
        x += bw
    for (x0, x1, y0) in ((0.0, w * 0.5, 1.0), (w * 0.4, w, 0.8)):
        cv.add(bulbs(x0, y0, x1, y0, 0.9, int((x1 - x0) / 0.5), "#FFE29A"))
    return cv


def chai_tapri(S, tex, prop, FE, PR):
    S.back(tex(street_back, "ev_street_back"), -15, 15, 10, 0, 10)
    S.lwall(tex(street_back, "ev_street_side_l", 22.0, 10.0), -6, -10, 10, 0, 10)
    S.rwall(tex(street_back, "ev_street_side_r", 22.0, 10.0), 6, -10, 10, 0, 10)
    S.floor(tex(FE.lane_floor, "ev_lane_floor", holi=False), -6, 6, -10, 10)
    S.sp(prop(tapri_stall, "ev_tapri_stall"), 2.9, 3.2)
    S.glow(2.9, 3.2, 1.6, 1.6, "#FFC861", 0.5, 0.4)
    S.sp(prop(chaat_cart, "ev_chaat_cart"), -3.1, 3.6)
    S.sp(prop(stools, "ev_stools"), -1.7, 1.4)
    S.sp(prop(stools, "ev_stools"), 1.9, 1.2)
    lp = prop(PR.lamp_post, "lamp_post_night", "night")
    for x, y in ((-5.0, 6.0), (5.0, 6.5)):
        S.sp(lp, x, y)
        S.glow(x, y, 3.0, 0.4, "#FFD27A", 0.6, 0.3)
    S.zone(-5.5, -1.2, 5.0, 9)
    S.zone(1.2, 5.5, 5.5, 9)


# ============================================================================================ park
def tree(h=4.2, seed=1):
    sp = Sprite(3.0, h, 120, lwk=1.2)
    rnd = random.Random(seed)
    sp.add(P("M 1.35 %.2f L 1.42 1.6 L 1.58 1.6 L 1.65 %.2f Z" % (h, h), "#7A5235", LW2))
    greens = ("#5FA35A", "#6DBB63", "#4E8F4A", "#7FCB6E")
    for i in range(9):
        cx, cy, r = 1.5 + rnd.uniform(-0.9, 0.9), rnd.uniform(0.7, 1.8), rnd.uniform(0.55, 0.85)
        sp.add(C(cx, cy, r, greens[i % 4], LW2))
    for i in range(9):
        cx, cy, r = 1.5 + rnd.uniform(-0.8, 0.8), rnd.uniform(0.7, 1.7), rnd.uniform(0.45, 0.7)
        sp.add(C(cx, cy, r, greens[(i + 1) % 4], 0))
    for i in range(14):
        sp.add(C(1.5 + rnd.uniform(-1.0, 1.0), rnd.uniform(0.4, 1.9), 0.05, "#FFB3C7", 0.008))     # blossoms
    return sp


def flower_bed(w=2.4, h=0.55, seed=2):
    sp = Sprite(w, h, 200)
    rnd = random.Random(seed)
    sp.add(R(0.05, h - 0.2, w - 0.1, 0.18, "#B8A68E", LW2, 0.04))
    for i in range(int(w / 0.12)):
        x = 0.1 + i * 0.12
        sp.add(L(x, h - 0.2, x + rnd.uniform(-0.03, 0.03), h - 0.38, "#4E8F4A", 0.015))
        sp.add(C(x, h - 0.4, 0.06, rnd.choice(("#FF8FB7", "#FFC93C", "#FF5E5B", "#FFFFFF", "#B48CF2")), 0.01))
    return sp


def fountain(h=1.8):
    sp = Sprite(2.6, h, 160, lwk=1.1)
    sp.add(E(1.3, h - 0.25, 1.25, 0.25, "#D9DDE3", LW2) + E(1.3, h - 0.3, 1.1, 0.18, "#7EC3F0", 0.01))
    sp.add(R(1.2, h - 1.0, 0.2, 0.75, "#C9CED8", LW2))
    sp.add(E(1.3, h - 1.0, 0.45, 0.1, "#D9DDE3", LW2))
    for k in (-1, 1):
        sp.add('<path d="M 1.3 %.2f Q %.2f %.2f %.2f %.2f" stroke="#BFE4F7" stroke-width="0.05" fill="none" opacity="0.9"/>' % (
            h - 1.25, 1.3 + k * 0.5, h - 1.7, 1.3 + k * 0.85, h - 0.35))
    sp.add('<path d="M 1.3 %.2f L 1.3 %.2f" stroke="#BFE4F7" stroke-width="0.06" opacity="0.9"/>' % (h - 1.05, h - 1.7))
    return sp


def kulfi_cart(h=2.2):
    sp = Sprite(1.8, h, 200, lwk=1.1)
    sp.add(R(0.1, 1.0, 1.6, 0.75, "#FFFFFF", LW2, 0.05))
    sp.add(R(0.1, 1.0, 1.6, 0.2, "#FF8FB7", 0.014, 0.05))
    sp.add(T(0.9, 1.55, "KULFI", 0.2, "#E63946"))
    for x in (0.35, 1.45):
        sp.add(C(x, 1.95, 0.22, "#3a3540", LW2) + C(x, 1.95, 0.07, "#C9CED8", 0.012))
    sp.add(L(0.9, 1.0, 0.9, 0.35, "#4a3a30", 0.025))
    sp.add(P("M 0.2 0.4 Q 0.9 -0.1 1.6 0.4 Z", "#FFC93C", LW2))                                    # the umbrella
    for k in range(5):
        sp.add(L(0.9, 0.12, 0.2 + k * 0.35, 0.4, darker("#FFC93C", 0.2), 0.01))
    return sp


def park_back(w=50.0, h=14.0):
    cv = Canvas(w, h, 30, lwk=1.4)
    sub = Canvas(w, h, 30)
    sky(sub, "day", seed=31)
    cv.body += sub.body
    cv.defs += sub.defs
    rnd = random.Random(33)
    x = -0.5
    while x < w:                                                                       # the city, far
        bw, bh = rnd.uniform(1.6, 3.2), rnd.uniform(h * 0.15, h * 0.35)
        col = rnd.choice(("#C9D6E8", "#D6DDEA", "#BFCBE0", "#DCE3EE"))
        cv.add(R(x, h - bh - 2.0, bw, bh + 2.0, col, 0.02))
        x += bw + rnd.uniform(0, 0.4)
    for i in range(int(w / 1.1)):                                                       # a long line of trees
        cx = i * 1.1 + rnd.uniform(-0.3, 0.3)
        r = rnd.uniform(0.9, 1.4)
        cv.add(C(cx, h - 1.6 - rnd.uniform(0, 0.6), r, rnd.choice(("#5FA35A", "#6DBB63", "#4E8F4A")), 0.03))
    cv.add(R(0, h - 1.4, w, 1.4, "#7FCB6E", 0.02))
    return cv


def grass_floor(w=24.0, d=24.0, seed=6):
    cv = Canvas(w, d, 40, lwk=1.2)
    rnd = random.Random(seed)
    cv.add(R(0, 0, w, d, "#86CB72", 0))
    for i in range(500):
        x, y = rnd.uniform(0, w), rnd.uniform(0, d)
        cv.add(L(x, y, x + rnd.uniform(-0.05, 0.05), y - 0.12, rnd.choice(("#6DBB63", "#5FA35A", "#9AD884")), 0.02))
    cv.add(P("M %.2f 0 L %.2f 0 L %.2f %.2f L %.2f %.2f Z" % (w / 2 - 1.6, w / 2 + 1.6, w / 2 + 2.4, d, w / 2 - 2.4, d), "#E3D3B5", 0.03))
    for j in range(int(d / 0.6)):
        cv.add(L(w / 2 - 1.6 - j * 0.033, j * 0.6, w / 2 + 1.6 + j * 0.033, j * 0.6, "#CDBB98", 0.012))
    return cv


def park(S, tex, prop, VA, PR):
    S.back(tex(park_back, "ev_park_back"), -50, 50, 30, -6, 14)
    S.floor(tex(grass_floor, "ev_grass"), -14, 14, -10, 30)
    S.lwall(tex(VA.hedge_side, "val_hedge_l"), -9, -10, 24, 0, 2.2)
    S.rwall(tex(VA.hedge_side, "val_hedge_r", seed=5), 9, -10, 24, 0, 2.2)
    for i, (x, y) in enumerate(((-5.5, 4.0), (5.8, 5.0), (-7.0, 10.0), (7.2, 12.0), (-4.5, 16.0), (4.8, 18.0))):
        S.sp(prop(tree, "ev_tree_%d" % (i % 3), seed=i % 3, h=(4.2, 4.8, 3.8)[i % 3]), x, y)
    S.sp(prop(fountain, "ev_fountain"), 0, 9.0)
    S.sp(prop(bench, "val_bench"), -3.0, 2.2)
    S.sp(prop(kulfi_cart, "ev_kulfi_cart"), 3.6, 3.0)
    for i, (x, y) in enumerate(((-2.6, 5.5), (2.7, 6.0), (-2.8, 12.5), (2.9, 13.0))):
        S.sp(prop(flower_bed, "ev_flower_bed_%d" % (i % 2), seed=i % 2), x, y)
    lp = prop(PR.lamp_post, "lamp_post_day", "day")
    for x, y in ((-3.4, 8.0), (3.4, 8.0), (-3.4, 15.0), (3.4, 15.0)):
        S.sp(lp, x, y)
    S.zone(-8, -3.6, 5, 16)
    S.zone(3.8, 8, 6, 16)
