"""Vidhi in the chibi doll style (kit.py) - a fictional character: 160 cm, fair-warm skin, round face, big light-brown
eyes, a glossy chin-length BOB with bangs, small hoops. Hair styling changes per outfit preset; face and body never do.

  python3 art/chibi/vidhi.py      # -> assets/characters/vidhi/{joints.json, base/, outfits/E1..E5, C1, C2, V1, V2, X1, N1, F1, R1, H1, D1/}
"""
import json
import math
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
from kit import CX, INK, path, outlined, clip, flower, scatter, sequins, lerp, limb  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "assets", "characters", "vidhi")
B = K.Body("f", ("#EDBD9C", "#D09D7E", "#F7D3B9"), "#2A1B16", iris="#6A4426", lips=("#cf6f7c", "#b0525f"), cheek="#f2949a")
RAINBOW = ["#FF4D8D", "#FF7A3D", "#FFC93C", "#2BB3A5", "#7B5CFF"]


def marks():
    return []


def bob(accent=""):
    """her signature chin-length bob with bangs; `accent` = svg drawn over the front hair (headband, clip, flower)"""
    lay = K.hair_bob(B)
    hf, d = lay["hair_front"]
    T, R = B.T, B.R
    shine = ('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="26" fill="none" stroke-linecap="round" opacity="0.55"/>'
             % (CX - 250, T + 60, CX - 120, T - 50, CX + 120, T - 50, CX + 250, T + 60, B.hair_hi))
    strands = "".join('<path d="M %d %d Q %d %d %d %d" stroke="%s" stroke-width="8" fill="none" stroke-linecap="round" opacity="0.75"/>'
                      % (CX + x, 500, CX + x + 14, 545, CX + x + 6, 586, K.darker(B.hair, 0.3))
                      for x in (-190, -70, 50, 170))
    side = "".join('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="10" fill="none" stroke-linecap="round" opacity="0.7"/>'
                   % (CX + sx * (R + 20), B.Yw - 160, CX + sx * (R + 46), B.Yw + 60, CX + sx * (R + 40), 1040, CX + sx * (R + 10), 1180, B.hair_hi)
                   for sx in (-1, 1))
    lay["hair_front"] = (hf + strands + shine + side + accent, d)
    return lay


def headband(col):
    return ('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="46" fill="none" stroke-linecap="round"/>'
            '<path d="M %d %d C %d %d %d %d %d %d" stroke="#ffffff" stroke-width="10" fill="none" opacity="0.5"/>'
            % (CX - B.R - 30, B.T + 230, CX - 200, B.T - 120, CX + 200, B.T - 120, CX + B.R + 30, B.T + 230, col,
               CX - B.R + 10, B.T + 200, CX - 180, B.T - 100, CX + 40, B.T - 110, CX + 160, B.T - 80))


def side_clip(col):
    return ('<rect x="%d" y="%d" width="120" height="34" rx="14" fill="%s" stroke="%s" stroke-width="5" transform="rotate(-24 %d %d)"/>'
            % (CX + 190, B.T + 190, col, INK, CX + 250, B.T + 207))


def base():
    L = {"head": K.head_layer(B, marks())}
    for k in ["open", "half", "closed", "happy", "wide", "look_l", "look_r", "wink"]:
        L["eyes_" + k] = K.eyes_layer(B, k)
    for k in K.BROWS:
        L["brows_" + k] = K.brows_layer(B, k)
    for k in ["X", "A", "B", "C", "D", "E", "F", "G", "H", "smile", "grin", "laugh", "o", "pout", "smirk"]:
        L["mouth_" + k] = K.mouth_layer(B, k)
    L["blush"] = K.blush_layer(B)
    L["hand_l"] = K.hand_layer(B, "l")
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#D8B45A", 50, 8)])
    L["jewellery_head"] = (K.earrings(B, "hoop"), "")
    L.update(bob())
    return L


def florals(box, n, seed, cols, r0=34, r1=58):
    return scatter(box, n, lambda x, y, r: flower(x, y, r.uniform(r0, r1), r.choice(cols), r.choice(["#FFC93C", "#E8467C", "#ffffff"]), 5, r.uniform(0, 6)), seed)


def limb_box(a, b, pad=110):
    return (min(a[0], b[0]) - pad, min(a[1], b[1]) - pad, max(a[0], b[0]) + pad, max(a[1], b[1]) + pad)


BLOUSE_HEM = B.waist_y - 110          # cropped blouse: a little midriff shows above the lehenga
SKIN_TO = B.waist_y - 30


def E1():
    lil, lil_dk, wht = "#B7A3D9", "#9A85C2", "#F7F7FA"
    nb = B.nb
    tee = '<path d="M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>' % (
        CX - 76, nb - 22, CX - 60, nb + 40, CX + 60, nb + 40, CX + 76, nb - 22, CX + 90, nb + 6, CX + 70, nb + 90, CX - 70, nb + 90, CX - 90, nb + 6, wht, INK)
    collar = '<path d="M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="6"/>' % (
        CX - 96, nb - 24, CX - 80, nb + 60, CX + 80, nb + 60, CX + 96, nb - 24, CX + 130, nb + 20, CX + 100, nb + 120, CX - 100, nb + 120, CX - 130, nb + 20, lil, INK)
    zipl = ('<path d="M %d %d L %d %d" stroke="%s" stroke-width="10"/><path d="M %d %d L %d %d" stroke="#d9d9e0" stroke-width="4" stroke-dasharray="6 6"/>'
            '<rect x="%d" y="%d" width="30" height="46" rx="7" fill="#d9d9e0" stroke="%s" stroke-width="3"/>') % (
        CX, nb + 110, CX, B.waist_y + 10, INK, CX, nb + 110, CX, B.waist_y + 10, CX - 15, nb + 150, INK)
    hemb = '<rect x="%d" y="%d" width="%d" height="70" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - B.waist_x - 20, B.waist_y - 60, 2 * B.waist_x + 40, lil_dk, INK)
    L = {"torso": K.top_layer(B, lil, neck="none", over=collar + tee + zipl + hemb)}
    stripe = lambda a, b, s: '<path d="M %d %d L %d %d" stroke="%s" stroke-width="24"/>' % (a[0] + (1 if s == "l" else -1) * 62, a[1] - 60, b[0] + (1 if s == "l" else -1) * 52, b[1] + 40, wht)
    L.update(K.arm_layers(B, lil, lil, sleeve_to=1.0, fore_to=1.0, fore_cuff=lil_dk, pattern_fn=stripe))
    L["pelvis"] = K.pelvis_layer(B, lil, fly=False, extra='<rect x="%d" y="%d" width="%d" height="60" fill="%s" stroke="%s" stroke-width="5"/>'
                                 '<path d="M %d %d l -10 90 M %d %d l 10 90" stroke="%s" stroke-width="8" stroke-linecap="round"/>'
                                 % (CX - B.waist_x - 8, B.waist_y - 40, 2 * B.waist_x + 16, lil_dk, INK, CX - 20, B.waist_y + 20, CX + 20, B.waist_y + 20, wht))
    L.update(K.leg_layers(B, lil, stripe=wht, cuff=lil_dk))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", lil))
    L["jewellery_head"] = (K.earrings(B, "hoop"), "")
    L["jewellery_neck"] = K.necklace(B, "chain")
    L.update(bob(headband(lil)))
    return L, []


def E2():
    mint, fuch = "#BDE6CF", "#E8467C"
    cols = ["#FFC93C", "#FF7A3D", "#2BB3A5", "#FFFFFF", "#7B5CFF"]
    L = {"torso": K.top_layer(B, fuch, hem=BLOUSE_HEM, neck="round", pattern=florals(B.torso_box, 40, 3, cols, 28, 48), skin_to=SKIN_TO)}
    pat = lambda a, b, s: florals(limb_box(a, b), 12, 11 if s == "l" else 12, cols, 22, 36)
    L.update(K.arm_layers(B, fuch, None, sleeve_to=0.45, cuff="#FFC93C", pattern_fn=pat, puff=fuch))

    def border(hy):
        s = "".join(K.hem_line(hy, 40 * i - 20, c, 40) for i, c in enumerate(RAINBOW))
        return s + K.hem_line(hy, 260, "#FFC93C", 16, "20 14") + K.hem_line(hy, 900, "#FF4D8D", 22) + K.hem_line(hy, 870, "#FFC93C", 10, "16 12")
    motif = lambda box: scatter(box, 90, lambda x, y, r: flower(x, y, 24, r.choice(RAINBOW), "#FFC93C", 5, r.uniform(0, 6)), 21)
    L["skirt"] = K.skirt_layer(B, mint, border, motif, kalis=12, hem_half=600, waistband="#FFC93C")
    L["pelvis"] = K.pelvis_layer(B, mint)
    L["dupatta"] = K.dupatta_layer(B, "#EAF7EF", "#FF4D8D", op=0.8, tassels=RAINBOW)
    L.update(K.shoe_layers(B, ("#E8467C", "#FFC93C")))
    L["hand_l"] = K.hand_layer(B, "l", bangles=[("#FF4D8D", 54, 12), ("#FFC93C", 54, 12), ("#2BB3A5", 54, 12), ("#7B5CFF", 54, 12)])
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#2BB3A5", 54, 12), ("#FF7A3D", 54, 12), ("#FFC93C", 54, 12), ("#FF4D8D", 54, 12)])
    L["jewellery_head"] = (K.earrings(B, "tassel"), "")
    L["jewellery_neck"] = K.necklace(B, "beads")
    L.update(bob(flower(CX + 250, B.T + 200, 58, "#FF4D8D", "#FFC93C", 5, 0.3) + flower(CX + 330, B.T + 290, 40, "#FFC93C", "#E8467C", 5, 1.1)))
    return L, ["thigh_l", "thigh_r", "shin_l", "shin_r"]


def E3():
    champ, blk, gold, spark = "#D8B65A", "#1E1B1E", "#E6C35C", ["#FFF1B8", "#FFFFFF", "#F6D77A"]
    L = {"torso": K.top_layer(B, blk, hem=BLOUSE_HEM, neck="sweetheart", pattern=sequins(B.torso_box, 420, spark, 31, 3, 6),
                              skin_to=SKIN_TO, neck_trim=gold)}
    pat = lambda a, b, s: sequins(limb_box(a, b), 130, spark, 41 if s == "l" else 42, 3, 6)
    L.update(K.arm_layers(B, blk, blk, sleeve_to=1.0, fore_to=0.45, fore_cuff=gold, pattern_fn=pat))

    def border(hy):
        s = K.hem_band(hy, 330, blk) + K.hem_line(hy, 300, gold, 14) + K.hem_line(hy, 30, gold, 14)
        for k in range(16):
            x = CX - 700 + k * 92
            s += '<path d="M %d %d q 46 -84 92 0" stroke="%s" stroke-width="8" fill="none"/><circle cx="%d" cy="%d" r="10" fill="%s"/>' % (x, hy - 110, gold, x + 46, hy - 168, gold)
        return s
    motif = lambda box: sequins(box, 1300, spark, 51, 3, 7) + scatter(box, 26, lambda x, y, r: '<path d="M %.1f %.1f l 14 -30 l 14 30 l -14 30 Z" fill="#F6D77A" stroke="%s" stroke-width="2"/>' % (x, y, INK), 52)
    L["skirt"] = K.skirt_layer(B, champ, border, motif, kalis=14, hem_half=620, waistband=blk)
    L["pelvis"] = K.pelvis_layer(B, champ)
    L["dupatta"] = K.dupatta_layer(B, "#E9D08A", gold, op=0.55, sparkle=spark)
    L.update(K.shoe_layers(B, ("#E6C35C", "#FFF1B8")))
    bang = [(gold, 54, 12), (blk, 54, 10), (gold, 54, 12)]
    L["hand_l"] = K.hand_layer(B, "l", bangles=bang, ring=True)
    L["hand_r"] = K.hand_layer(B, "r", bangles=bang)
    L["jewellery_head"] = (K.earrings(B, "chandbali", gold), "")
    L["jewellery_neck"] = K.necklace(B, "pearl_choker")
    L.update(K.hair_bouffant(B, flower_col="#F6F1E7"))
    return L, ["thigh_l", "thigh_r", "shin_l", "shin_r"]


def E4():
    pis, pis_dk, ivory, gold = "#BFD7EE", "#9FBFDF", "#F7F9FC", "#B9C3CF"   # powder blue + silver (E4 colour, both matching)
    butti = lambda box, n, seed, r0=11: scatter(box, n, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="%d" fill="%s" stroke="%s" stroke-width="2"/><circle cx="%.1f" cy="%.1f" r="4" fill="%s"/>'
                                             % (x, y, r0, ivory, gold, x, y, gold), seed)
    L = {"torso": K.top_layer(B, pis, hem=BLOUSE_HEM, neck="deep_round", pattern=butti(B.torso_box, 44, 61), skin_to=SKIN_TO, neck_trim=ivory)}
    L.update(K.arm_layers(B, pis, None, sleeve_to=1.0, pattern_fn=lambda a, b, s: butti(limb_box(a, b), 14, 62 if s == "l" else 63), sheer=(ivory, 0.45)))

    def border(hy):
        s = K.hem_band(hy, 300, ivory)
        for k in range(17):
            x = CX - 760 + k * 92
            s += '<path d="M %d %d q 46 70 92 0" stroke="%s" stroke-width="7" fill="none"/><circle cx="%d" cy="%d" r="8" fill="%s"/>' % (x, hy - 250, gold, x + 46, hy - 196, gold)
        return s + K.hem_line(hy, 90, gold, 9, "4 12")
    L["skirt"] = K.skirt_layer(B, pis, border, lambda box: butti(box, 100, 64, 13), kalis=16, hem_half=640, waistband=ivory, dark=pis_dk)
    L["pelvis"] = K.pelvis_layer(B, pis)
    L["dupatta"] = K.dupatta_layer(B, "#EEF4FB", gold, op=0.7)
    L.update(K.shoe_layers(B, (ivory, gold)))
    bang = [("#F4F7FB", 54, 11), (gold, 54, 9), ("#BFD7EE", 54, 11), (gold, 54, 9), ("#F4F7FB", 54, 11)]
    L["hand_l"] = K.hand_layer(B, "l", bangles=bang, mehendi=True)
    L["hand_r"] = K.hand_layer(B, "r", bangles=bang, mehendi=True)
    L["jewellery_head"] = (K.earrings(B, "jhumka", "#C9CED6") + K.maang_tikka(B, "#C9CED6", "#F6F1E7"), "")
    L["jewellery_neck"] = K.necklace(B, "polki")
    L.update(K.hair_bun(B, gajra=True))
    return L, ["thigh_l", "thigh_r", "shin_l", "shin_r"]


def E5():
    red, red_dk, gold, gold_lt = "#A8132B", "#7E0D20", "#D8A93B", "#F1CE6A"
    buttis = lambda box, n, seed, r0=12: scatter(box, n, lambda x, y, r: '<path d="M %.1f %.1f l %d %d l %d %d l %d %d Z" fill="%s" stroke="%s" stroke-width="2"/>'
                                              % (x, y - r0, r0, r0, -r0, r0, -r0, -r0, gold_lt, red_dk), seed)
    L = {"torso": K.top_layer(B, red, hem=BLOUSE_HEM, neck="round", pattern=buttis(B.torso_box, 60, 71), skin_to=SKIN_TO, neck_trim=gold)}
    L.update(K.arm_layers(B, red, red, sleeve_to=1.0, fore_to=0.3, fore_cuff=gold, pattern_fn=lambda a, b, s: buttis(limb_box(a, b), 20, 72 if s == "l" else 73)))

    def border(hy):
        s = K.hem_band(hy, 220, gold) + K.hem_line(hy, 160, red_dk, 10)
        s += "".join('<path d="M %d %d q 25 -56 50 0" stroke="%s" stroke-width="6" fill="none"/>' % (CX - 460 + k * 50, hy - 40, red_dk) for k in range(19))
        return s
    L["skirt"] = K.skirt_layer(B, red, border, lambda box: buttis(box, 140, 74), kalis=9, hem_half=430, dark=red_dk,
                               extra='<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="20" fill="none"/>'
                                     % (CX + 40, B.waist_y + 300, CX + 80, B.waist_y + 900, CX + 110, B.sole_y - 600, CX + 140, B.sole_y - 70, gold))
    L["pelvis"] = K.pelvis_layer(B, red)
    # seedha pallu: over HER right shoulder (viewer left), across the front to her left hip, falling to the knee
    nb, wy, kn = B.nb, B.waist_y, B.J["knee_l"][1]
    pd = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z"
          % (CX - 300, nb + 70, CX - 230, nb - 10, CX - 140, nb - 30, CX - 70, nb - 10,
             CX + 110, nb + 260, CX + 240, wy - 220, CX + 280, wy + 40,
             CX + 300, kn - 300, CX + 310, kn - 60, CX + 290, kn + 40,
             CX - 150, kn + 40, CX - 200, wy + 300, CX - 260, wy - 200, CX - 300, nb + 70))
    defs = []
    p = [outlined([path(pd)], red, opacity=0.96)]
    p.append(clip([path(pd)], buttis((CX - 320, nb - 40, CX + 330, kn + 60), 160, 75, 14)
                  + "".join('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="%d" fill="none" opacity="0.35"/>'
                            % (CX - 240 + k * 60, nb + 160, CX - 210 + k * 62, wy, CX - 180 + k * 64, kn - 300, CX - 150 + k * 58, kn + 40, red_dk, 14 if k % 2 else 6) for k in range(8))
                  + '<path d="M %d %d L %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - 330, kn - 280, CX + 340, kn - 280, CX + 340, kn + 80, CX - 330, kn + 80, gold, INK)
                  + "".join(flower(CX - 270 + k * 92, kn - 110, 36, gold_lt, red, 6) for k in range(7))
                  + '<path d="M %d %d L %d %d M %d %d L %d %d" stroke="%s" stroke-width="9"/>' % (CX - 330, kn - 230, CX + 340, kn - 230, CX - 330, kn + 10, CX + 340, kn + 10, red_dk), defs))
    edge = "M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d" % (CX - 70, nb - 10, CX + 110, nb + 260, CX + 240, wy - 220, CX + 280, wy + 40, CX + 300, kn - 300, CX + 310, kn - 60, CX + 290, kn + 40)
    p.append('<path d="%s" stroke="%s" stroke-width="36" fill="none"/><path d="%s" stroke="%s" stroke-width="6" fill="none" stroke-dasharray="6 12"/>' % (edge, gold, edge, red_dk))
    for k in range(9):
        x = CX - 130 + k * 50
        p.append('<path d="M %d %d l 0 40" stroke="%s" stroke-width="4"/><circle cx="%d" cy="%d" r="12" fill="%s" stroke="%s" stroke-width="3"/>' % (x, kn + 42, INK, x, kn + 94, gold, INK))
    L["dupatta"] = ("".join(p), "".join(defs))
    L.update(K.shoe_layers(B, (gold, red)))
    bang = [(red, 56, 12), (gold, 56, 10), (red, 56, 12), (gold, 56, 10), (red, 56, 12), (gold, 56, 10)]
    L["hand_l"] = K.hand_layer(B, "l", bangles=bang, mehendi=True)
    L["hand_r"] = K.hand_layer(B, "r", bangles=bang, mehendi=True)
    L["jewellery_head"] = (K.earrings(B, "kundan", gold) + K.matha_patti(B, gold, "#C0172F", top=410), "")
    L["jewellery_neck"] = K.necklace(B, "kundan")
    L.update(K.hair_bun(B, gajra=True, bridal=True, tendrils=False))
    return L, ["thigh_l", "thigh_r", "shin_l", "shin_r"]


def C1():
    """casual 1: white crop top, high-waist blue jeans, white canvas sneakers, bob with a pink clip"""
    wht, denim = "#FBFAF6", "#5C86C4"
    L = {"torso": K.top_layer(B, wht, hem=B.waist_y - 70, neck="round", skin_to=None,
                              over='<path d="M %d %d q 40 30 80 0" stroke="#E8467C" stroke-width="10" fill="none"/>' % (CX + 60, B.nb + 260))}
    L.update(K.arm_layers(B, wht, None, sleeve_to=0.42, cuff="#E9E6DF"))
    L["pelvis"] = K.pelvis_layer(B, denim, '<rect x="%d" y="%d" width="%d" height="60" fill="%s" stroke="%s" stroke-width="5"/>'
                                 '<circle cx="%d" cy="%d" r="14" fill="#D8B45A" stroke="%s" stroke-width="3"/>'
                                 % (CX - B.waist_x - 6, B.waist_y - 70, 2 * B.waist_x + 12, K.darker(denim, 0.08), INK, CX, B.waist_y - 40, INK))
    stitch = lambda a, b, s: '<path d="M %d %d L %d %d" stroke="#E2B45A" stroke-width="5" stroke-dasharray="14 10"/>' % (
        a[0] + (1 if s == "l" else -1) * 64, a[1] - 40, b[0] + (1 if s == "l" else -1) * 46, b[1] + 40)
    L.update(K.leg_layers(B, denim, pattern_fn=stitch))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", "#F28DB2"))
    L["jewellery_head"] = (K.earrings(B, "hoop"), "")
    L["jewellery_neck"] = K.necklace(B, "chain")
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#F28DB2", 50, 8)])
    L.update(bob(side_clip("#F28DB2")))
    return L, []


def C2():
    """casual 2: coral sweetheart-neck top, white wide-leg trousers, nude vegan flats, sleek bob.
    Coral, not pale peach: a top the colour of her skin (#EDBD9C) reads as no top at all on a phone screen"""
    peach, wht = "#EE8466", "#FBF7F0"
    L = {"torso": K.top_layer(B, peach, hem=B.waist_y - 40, neck="sweetheart",
                              over='<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="8" fill="none" opacity="0.6"/>' % (
                                  CX - 260, B.nb + 60, CX - 100, B.nb + 130, CX + 100, B.nb + 130, CX + 260, B.nb + 60, K.darker(peach, 0.2)))}
    L.update(K.arm_layers(B, peach, None, sleeve_to=0.48, cuff="#FBD5C8"))
    L["pelvis"] = K.pelvis_layer(B, wht, '<rect x="%d" y="%d" width="%d" height="54" fill="%s" stroke="%s" stroke-width="5"/>' % (
        CX - B.waist_x - 6, B.waist_y - 60, 2 * B.waist_x + 12, "#EFE6D8", INK))
    L.update(K.leg_layers(B, wht, r_th=(160, 150), r_sh=(150, 168), crease=True))
    L.update(K.shoe_layers(B, ("#E9C9A8", "#D8B45A")))
    L["jewellery_head"] = (K.earrings(B, "stud", "#F6F1E7"), "")
    L["jewellery_neck"] = K.necklace(B, "chain")
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#D8B45A", 50, 8)])
    L.update(bob())
    return L, []


def bow_clip(col):
    """a satin hair bow on her right side (viewer left of the parting)"""
    x, y = CX + 230, B.T + 170
    dk = K.darker(col, 0.25)
    return ('<g transform="translate(%d %d) scale(1.5) translate(%d %d)"><g transform="rotate(-18 %d %d)">'
            '<path d="M %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="6" stroke-linejoin="round"/>'
            '<path d="M %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="6" stroke-linejoin="round"/>'
            '<path d="M %d %d l -40 110 l 34 -14 Z M %d %d l 40 110 l -34 -14 Z" fill="%s" stroke="%s" stroke-width="5"/>'
            '<ellipse cx="%d" cy="%d" rx="30" ry="34" fill="%s" stroke="%s" stroke-width="6"/>'
            '<path d="M %d %d q 30 -30 70 -20 M %d %d q -30 -30 -70 -20" stroke="#ffffff" stroke-width="8" fill="none" opacity="0.5"/></g></g>'
            % (x, y, -x, -y, x, y, x - 10, y, x - 120, y - 90, x - 150, y + 70, x - 10, y + 10, col, INK,
               x + 10, y, x + 120, y - 90, x + 150, y + 70, x + 10, y + 10, col, INK,
               x - 12, y + 20, x + 12, y + 20, dk, INK, x, y + 4, dk, INK, x - 100, y - 20, x + 100, y - 20))


def heart_band(col, heart_col):
    """headband with three little hearts"""
    hb = headband(col)
    hs = "".join(K.heart(CX + dx, B.T + dy, 34, heart_col, 4) for dx, dy in ((-150, -10), (0, -62), (150, -10)))
    return hb + hs


def pendant(col="#D8B45A", gem="#C8102E"):
    nb = B.nb
    return ('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="5" fill="none"/>' % (CX - 82, nb - 10, CX - 60, nb + 120, CX + 60, nb + 120, CX + 82, nb - 10, col)
            + K.heart(CX, nb + 128, 24, gem, 4)), ""


def heart_studs(col):
    out = []
    for sx in (-1, 1):
        out.append(K.heart(CX + sx * (B.R + 6), B.ear_y + 60, 22, col, 4, shine=False))
    return "".join(out)


def midi_skirt(fill, hem_y, hem_half, kalis=10, pleats=False, extra="", belt=None, pattern=""):
    """A-line midi skirt from the waist to below the knee (shins show under it)"""
    defs = []
    wy = B.waist_y - 40
    d = K.skirt_d(B, hem_half, hem_y=hem_y)
    sk = [K.path(d)]
    dark = K.darker(fill, 0.14)
    out = [K.outlined(sk, fill)]
    th = B.waist_x + 16
    folds = []
    for k in range(1, kalis):
        t = k / kalis
        xt, xb = CX - th + 2 * th * t, CX - hem_half + 2 * hem_half * t
        w, op = (10, 0.55) if pleats else ((16, 0.45) if k % 2 else (7, 0.3))
        folds.append('<path d="M %.1f %d L %.1f %d" stroke="%s" stroke-width="%d" fill="none" opacity="%.2f"/>' % (xt, wy + 40, xb, hem_y + 60, dark, w, op))
    out.append(K.clip(sk, "".join(folds), defs))
    if pattern:
        out.append(K.clip(sk, pattern, defs))
    out.append(K.clip(sk, '<path d="M %d %d C %d %d %d %d %d %d L %d %d L %d %d Z" fill="#000" opacity="0.07"/>'
                      % (CX - hem_half, hem_y - 200, CX - 200, hem_y - 140, CX + 200, hem_y - 140, CX + hem_half, hem_y - 200,
                         CX + hem_half + 100, hem_y + 100, CX - hem_half - 100, hem_y + 100), defs))
    if belt:
        col, buckle = belt
        out.append(K.clip(sk, '<rect x="%d" y="%d" width="%d" height="46" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - th - 60, wy - 4, 2 * th + 120, col, INK), defs))
        out.append(K.heart(CX, wy + 20, 30, buckle, 4))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%d"/>' % (d, INK, K.LW))
    out.append(extra)
    return "".join(out), "".join(defs)


def V1():
    """Valentine date night: red sweetheart midi dress with puff sleeves and a gold heart belt, red block heels,
    heart pendant + heart studs, bob with a red satin bow"""
    red, red_dk, gold = "#C8102E", "#9E0C24", "#E8B64C"
    sheen = ('<path d="M %d %d C %d %d %d %d %d %d" stroke="#ffffff" stroke-width="16" fill="none" opacity="0.18"/>'
             % (CX - 170, B.nb + 300, CX - 140, B.nb + 420, CX - 150, B.waist_y - 160, CX - 120, B.waist_y - 60))
    L = {"torso": K.top_layer(B, red, neck="sweetheart", over=sheen, skin_to=SKIN_TO)}
    L.update(K.arm_layers(B, red, None, sleeve_to=0.4, cuff=red_dk))
    L["pelvis"] = K.pelvis_layer(B, red, fly=False)
    hem = B.J["knee_l"][1] + 190
    L["skirt"] = midi_skirt(red, hem, 470, kalis=11, belt=(gold, gold),
                            )
    L.update(K.leg_layers(B, None))
    L.update(K.shoe_layers(B, (red, red_dk)))
    L["hand_l"] = K.hand_layer(B, "l", ring=True)
    L["hand_r"] = K.hand_layer(B, "r", bangles=[(gold, 50, 8)])
    L["jewellery_head"] = (heart_studs(gold), "")
    L["jewellery_neck"] = pendant(gold, gold)
    L.update(bob(bow_clip(red)))
    return L, ["thigh_l", "thigh_r"]


def V2():
    """Valentine day look, matching his: blush-pink knit sweater with a red heart, white pleated midi skirt, white
    sneakers with pink stripes, bob with a pink heart headband"""
    pink, pink_dk, wht, red = "#F6B3C8", "#E48DA8", "#FBF7F2", "#E0284F"
    rib = "".join('<path d="M %d %d L %d %d" stroke="%s" stroke-width="5" opacity="0.35"/>' % (x, B.nb - 40, x, B.waist_y + 40, pink_dk)
                  for x in range(CX - 400, CX + 420, 44))
    L = {"torso": K.top_layer(B, pink, neck="round", pattern=rib, skin_to=SKIN_TO, neck_trim=pink_dk,
                              over=K.heart(CX - 4, B.nb + 330, 96, red, 6))}
    L.update(K.arm_layers(B, pink, pink, sleeve_to=1.0, fore_to=0.94, fore_cuff=pink_dk,
                          pattern_fn=lambda a, b, s: "".join('<path d="M %d %d L %d %d" stroke="%s" stroke-width="5" opacity="0.3"/>'
                                                             % (a[0] + dx, a[1] - 60, b[0] + dx, b[1] + 60, pink_dk) for dx in range(-90, 100, 44))))
    L["pelvis"] = K.pelvis_layer(B, wht, fly=False)
    L["skirt"] = midi_skirt(wht, B.J["knee_l"][1] + 230, 440, kalis=16, pleats=True,
                            extra='<rect x="%d" y="%d" width="%d" height="44" fill="%s" stroke="%s" stroke-width="5"/>' % (
                                CX - B.waist_x - 76, B.waist_y - 44, 2 * B.waist_x + 152, pink, INK))
    L.update(K.leg_layers(B, None))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", "#F28DB2"))
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#F28DB2", 50, 8)])
    L["jewellery_head"] = (heart_studs("#F28DB2"), "")
    L.update(bob(heart_band("#F28DB2", red)))
    return L, ["thigh_l", "thigh_r"]


# ============================================================ festival looks (Dec 2026 - Apr 2027)
def snowflakes(box, n, seed, col="#FFFFFF"):
    return scatter(box, n, lambda x, y, r: "".join('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="7" stroke-linecap="round"/>'
                                                   % (x - 22 * math.cos(a), y - 22 * math.sin(a), x + 22 * math.cos(a), y + 22 * math.sin(a), col)
                                                   for a in (0, math.pi / 3, 2 * math.pi / 3)), seed)


def bow_hair(col):
    return bow_clip(col)


def X1():
    """Christmas: red knit sweater with white snowflakes and a green band, green pleated midi skirt, white sneakers,
    a Santa hat over the bob"""
    red, green, wht = "#C8102E", "#1E7A46", "#FFFFFF"
    band = '<rect x="%d" y="%d" width="%d" height="70" fill="%s"/>' % (CX - 500, B.nb + 380, 1000, green)
    band += "".join('<path d="M %d %d l 22 -30 l 22 30 Z" fill="%s"/>' % (x, B.nb + 432, wht) for x in range(CX - 480, CX + 500, 60))
    L = {"torso": K.top_layer(B, red, neck="round", neck_trim=green, skin_to=SKIN_TO,
                              pattern=snowflakes(B.torso_box, 22, 61) + band)}
    L.update(K.arm_layers(B, red, red, sleeve_to=1.0, fore_to=0.94, fore_cuff=green,
                          pattern_fn=lambda a, b, s: snowflakes(limb_box(a, b), 5, 62 if s == "l" else 63)))
    L["pelvis"] = K.pelvis_layer(B, green, fly=False)
    L["skirt"] = midi_skirt(green, B.J["knee_l"][1] + 210, 450, kalis=14, pleats=True,
                            extra='<rect x="%d" y="%d" width="%d" height="44" fill="%s" stroke="%s" stroke-width="5"/>' % (
                                CX - B.waist_x - 76, B.waist_y - 44, 2 * B.waist_x + 152, red, INK))
    L.update(K.leg_layers(B, None))
    L.update(K.shoe_layers(B, "sneaker", wht, red))
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#E8B64C", 50, 8)])
    L["jewellery_head"] = (K.earrings(B, "stud", "#E8B64C"), "")
    L.update(bob(K.santa_hat(B, lean=1)))
    return L, ["thigh_l", "thigh_r"]


def N1():
    """New Year party: gold sequinned midi dress (sweetheart, cap sleeves), black block heels, sparkly hair clip"""
    gold, gold_dk, blk = "#E3B94F", "#B98C2B", "#1E1B1E"
    spark = ["#FFF1B8", "#FFFFFF", "#F6D77A"]
    L = {"torso": K.top_layer(B, gold, neck="sweetheart", skin_to=SKIN_TO, pattern=sequins(B.torso_box, 380, spark, 81, 3, 6))}
    L.update(K.arm_layers(B, gold, None, sleeve_to=0.36, cuff=gold_dk,
                          pattern_fn=lambda a, b, s: sequins(limb_box(a, b), 60, spark, 82 if s == "l" else 83, 3, 6)))
    L["pelvis"] = K.pelvis_layer(B, gold, fly=False)
    hem = B.J["knee_l"][1] + 170
    L["skirt"] = midi_skirt(gold, hem, 430, kalis=10, pattern=sequins((CX - 470, B.waist_y - 20, CX + 470, hem + 60), 300, spark, 84, 3, 6))
    L.update(K.leg_layers(B, None))
    L.update(K.shoe_layers(B, (blk, "#3a3540")))
    L["hand_r"] = K.hand_layer(B, "r", bangles=[(gold, 50, 8), ("#FFFFFF", 50, 6)])
    L["jewellery_head"] = (K.earrings(B, "stud", "#FFF1B8"), "")
    L["jewellery_neck"] = K.necklace(B, "chain")
    L.update(bob(side_clip("#FFF1B8")))
    return L, ["thigh_l", "thigh_r"]


def F1():
    """festive kurta (Lohri, Uttarayan, Sankranti, Baisakhi, Gudi Padwa...): marigold-yellow bandhani kurti, white
    palazzo, a pink-and-orange dupatta, gold jhumkas, a flower in the bob"""
    yel, pink, orange, wht = "#FFC93C", "#E8467C", "#FF7A3D", "#FBF7F0"
    dots = scatter(B.torso_box, 140, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="7" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % (x, y, orange), 71)
    L = {"torso": K.top_layer(B, yel, neck="v", neck_trim=pink, pattern=dots, skin_to=SKIN_TO)}
    L.update(K.arm_layers(B, yel, yel, sleeve_to=1.0, fore_to=0.6, fore_cuff=pink,
                          pattern_fn=lambda a, b, s: scatter(limb_box(a, b), 20, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="6" fill="#FFFFFF"/>' % (x, y), 72 if s == "l" else 73)))
    L["skirt"] = K.kurta_piece(B, yel, 620, scatter((CX - 600, B.waist_y - 40, CX + 600, B.waist_y + 700), 90,
                                                   lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="7" fill="#FFFFFF" stroke="%s" stroke-width="2"/>' % (x, y, orange), 74), border=pink)
    L["pelvis"] = K.pelvis_layer(B, wht, fly=False)
    L.update(K.leg_layers(B, wht, flare=1.2, r_th=(150, 150), r_sh=(140, 150)))
    L.update(K.shoe_layers(B, ("#E8B64C", pink)))
    L["dupatta"] = K.dupatta_layer(B, pink, orange, op=0.85, tassels=[orange, yel, pink])
    bang = [(pink, 54, 10), ("#E8B64C", 54, 10), (orange, 54, 10)]
    L["hand_l"] = K.hand_layer(B, "l", bangles=bang)
    L["hand_r"] = K.hand_layer(B, "r", bangles=bang)
    L["jewellery_head"] = (K.earrings(B, "jhumka"), "")
    L.update(bob(flower(CX + 250, B.T + 200, 54, orange, "#FFC93C", 5, 0.3)))
    return L, ["thigh_l", "thigh_r"]


def R1():
    """Republic Day: white chikan kurti and palazzo, a dupatta in saffron, white and green, a small white flower"""
    wht, saffron, green, navy = "#FBFAF6", "#FF9933", "#138808", "#1F3A93"
    chikan = scatter(B.torso_box, 60, lambda x, y, r: flower(x, y, 20, "#F1EEE6", "#E4DED0", 5, r.uniform(0, 6)), 91)
    L = {"torso": K.top_layer(B, wht, neck="round", neck_trim="#E4DED0", pattern=chikan, skin_to=SKIN_TO)}
    L.update(K.arm_layers(B, wht, wht, sleeve_to=1.0, fore_to=0.6, fore_cuff="#E4DED0"))
    L["skirt"] = K.kurta_piece(B, wht, 640, scatter((CX - 600, B.waist_y - 40, CX + 600, B.waist_y + 700), 40,
                                                   lambda x, y, r: flower(x, y, 20, "#F1EEE6", "#E4DED0", 5, r.uniform(0, 6)), 92))
    L["pelvis"] = K.pelvis_layer(B, wht, fly=False)
    L.update(K.leg_layers(B, wht, flare=1.2, r_th=(150, 150), r_sh=(140, 150)))
    L.update(K.shoe_layers(B, ("#E9C9A8", "#D8B45A")))
    dup, dd = K.dupatta_layer(B, wht, green, op=0.95)
    L["dupatta"] = (dup + '<path d="M %d %d L %d %d" stroke="%s" stroke-width="40" opacity="0.95"/>' % (
        B.J["shoulder_l"][0] + 40, B.J["shoulder_l"][1] - 60, B.J["shoulder_l"][0] + 120, B.sole_y - 720, saffron), dd)
    L["hand_r"] = K.hand_layer(B, "r", bangles=[(saffron, 50, 8), ("#FFFFFF", 50, 8), (green, 50, 8)])
    L["jewellery_head"] = (K.earrings(B, "stud", "#F6F1E7"), "")
    L.update(bob(flower(CX + 250, B.T + 200, 46, "#FFFFFF", navy, 6, 0.3)))
    return L, ["thigh_l", "thigh_r"]


def H1():
    """Holi: white kurti and white churidar covered in gulal splats, gulal smudges on her cheeks"""
    wht = "#FBFAF6"
    L = {"torso": K.top_layer(B, wht, neck="round", pattern=K.splats(B.torso_box, 26, 101), skin_to=SKIN_TO)}
    L.update(K.arm_layers(B, wht, wht, sleeve_to=1.0, fore_to=0.55, fore_cuff="#EDE8DD",
                          pattern_fn=lambda a, b, s: K.splats(limb_box(a, b), 7, 102 if s == "l" else 103, rmin=16, rmax=40)))
    L["skirt"] = K.kurta_piece(B, wht, 640, K.splats((CX - 600, B.waist_y - 40, CX + 600, B.waist_y + 700), 30, 104))
    L["pelvis"] = K.pelvis_layer(B, wht, fly=False)
    L.update(K.leg_layers(B, wht, pattern_fn=lambda a, b, s: K.splats(limb_box(a, b), 6, 105 if s == "l" else 106, rmin=16, rmax=36)))
    L.update(K.shoe_layers(B, ("#F4E7D3", "#FF3E8A")))
    L["jewellery_head"] = (K.earrings(B, "stud", "#FFD23F") + K.face_colour(B, 7), "")
    L.update(bob(K.splats((CX - 300, B.T - 20, CX + 300, B.T + 260), 6, 107, rmin=18, rmax=34, op=0.7)))
    return L, ["thigh_l", "thigh_r"]


def D1():
    """Eid: mint anarkali with gold embroidery, a sheer gold-edged dupatta, gold jhumkas and bangles"""
    mint, mint_dk, gold, ivory = "#A8DCC8", "#7FC3AA", "#D8B45A", "#F6F1E7"
    emb = lambda box, n, seed: scatter(box, n, lambda x, y, r: '<path d="M %.1f %.1f l 12 -24 l 12 24 l -12 24 Z" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, gold, "#A8873A"), seed)
    neck = '<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="22" fill="none"/>' % (
        CX - 120, B.nb - 10, CX - 100, B.nb + 190, CX + 100, B.nb + 190, CX + 120, B.nb - 10, gold)
    L = {"torso": K.top_layer(B, mint, neck="round", pattern=emb(B.torso_box, 50, 121) + neck, skin_to=SKIN_TO)}
    L.update(K.arm_layers(B, mint, mint, sleeve_to=1.0, fore_to=0.9, fore_cuff=gold,
                          pattern_fn=lambda a, b, s: emb(limb_box(a, b), 8, 122 if s == "l" else 123)))

    def border(hy):
        return K.hem_band(hy, 170, gold) + K.hem_line(hy, 120, ivory, 10, "18 12") + K.hem_line(hy, 200, mint_dk, 14)
    L["skirt"] = K.skirt_layer(B, mint, border, lambda box: emb(box, 70, 124), kalis=16, hem_half=600, waistband=gold)
    L["pelvis"] = K.pelvis_layer(B, mint, fly=False)
    L["dupatta"] = K.dupatta_layer(B, "#E9F6F0", gold, op=0.6, sparkle=["#FFF1B8", "#FFFFFF"])
    L.update(K.shoe_layers(B, (gold, ivory)))
    bang = [(gold, 54, 12), (mint_dk, 54, 10), (gold, 54, 12)]
    L["hand_l"] = K.hand_layer(B, "l", bangles=bang, ring=True)
    L["hand_r"] = K.hand_layer(B, "r", bangles=bang)
    L["jewellery_head"] = (K.earrings(B, "jhumka", gold), "")
    L.update(bob(side_clip(gold)))
    return L, ["thigh_l", "thigh_r", "shin_l", "shin_r"]


# ============================================================ everyday-world looks (Dec 2026): trek, beach, office, stadium
def quilt(box, step=110, col="#000000", op=0.22):
    """puffer-jacket quilting: soft horizontal seams"""
    x0, y0, x1, y1 = box
    return "".join('<path d="M %d %d Q %d %d %d %d" stroke="%s" stroke-width="9" fill="none" opacity="%.2f"/>'
                   % (x0, y, (x0 + x1) / 2, y + 26, x1, y, col, op) for y in range(int(y0), int(y1), step))


def W1():
    """mountains / snow / trek: teal puffer jacket with quilted seams and a cream collar, charcoal trek pants, brown
    hiking shoes, a maroon knitted beanie with a pompom over the bob"""
    teal, cream, pants = "#2A9D8F", "#F4F1EC", "#3A3D46"
    L = {"torso": K.top_layer(B, teal, neck="round", neck_trim=cream, pattern=quilt(B.torso_box, 120), skin_to=None,
                              over='<path d="M %d %d L %d %d" stroke="%s" stroke-width="12"/>' % (CX, B.nb + 60, CX, B.waist_y + 60, K.darker(teal, 0.3)))}
    L.update(K.arm_layers(B, teal, teal, sleeve_to=1.0, fore_to=0.96, fore_cuff=K.darker(teal, 0.25),
                          pattern_fn=lambda a, b, s: quilt(limb_box(a, b), 100)))
    L["pelvis"] = K.pelvis_layer(B, pants)
    L.update(K.leg_layers(B, pants))
    L.update(K.shoe_layers(B, "sneaker", "#7A5235", "#FF7A3D"))
    L["jewellery_head"] = (K.earrings(B, "stud", "#F6F1E7"), "")
    L["hand_r"] = K.hand_layer(B, "r")
    L.update(bob(K.beanie(B, "#8B1E3F", cream, cream)))
    return L, []


def B1():
    """beach / cruise: a sunny yellow sleeveless sundress with white flowers, tan sandals, a wide-brim straw hat with
    a pink ribbon, shell-white earrings"""
    yel, wht = "#FFD166", "#FFFFFF"
    fl = lambda box, n, seed: scatter(box, n, lambda x, y, r: flower(x, y, 26, wht, "#FFB238", 5, r.uniform(0, 6)), seed)  # noqa: E731
    L = {"torso": K.top_layer(B, yel, neck="sweetheart", skin_to=SKIN_TO, pattern=fl(B.torso_box, 26, 171))}
    L.update(K.arm_layers(B, None, None))
    L["pelvis"] = K.pelvis_layer(B, yel, fly=False)
    hem = B.J["knee_l"][1] + 160
    L["skirt"] = midi_skirt(yel, hem, 450, kalis=12, pattern=fl((CX - 470, B.waist_y - 20, CX + 470, hem + 60), 60, 172))
    L.update(K.leg_layers(B, None))
    L.update(K.shoe_layers(B, ("#C98B5A", "#E8467C")))
    L["jewellery_head"] = (K.earrings(B, "stud", "#FFFFFF"), "")
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#E8467C", 50, 8), ("#FFFFFF", 50, 6)])
    L.update(bob(K.sun_hat(B)))
    return L, ["thigh_l", "thigh_r"]


def O1():
    """office: a navy blazer over a white blouse, grey formal trousers, black loafers, an ID card on a lanyard, a small
    silver clip in the bob"""
    navy, grey = "#24344F", "#6B7280"
    body, defs = K.jacket_layer(B, navy, lapel=K.darker(navy, 0.15), lapel_kind="notch", shirt="#FBFAF6", buttons=1, button_col="#C9CED8")
    L = {"torso": (body + K.lanyard(B, "#E8467C"), defs)}
    L.update(K.arm_layers(B, navy, navy, sleeve_to=1.0, fore_to=0.9, fore_cuff="#FBFAF6"))
    L["pelvis"] = K.pelvis_layer(B, grey)
    L.update(K.leg_layers(B, grey, crease=True))
    L.update(K.shoe_layers(B, "loafer", "#1E1B1E", "#3a3540"))
    L["jewellery_head"] = (K.earrings(B, "stud", "#E3E6EB"), "")
    L["jewellery_neck"] = K.necklace(B, "chain")
    L["hand_r"] = K.hand_layer(B, "r", bangles=[("#C9CED8", 50, 8)])
    L.update(bob(side_clip("#C9CED8")))
    return L, []


def S1():
    """stadium / match day: a royal-blue fan jersey with orange side panels and a big 7 (no team, no logo), white
    jeans, white sneakers with orange stripes, an orange sweatband over the bob, a painted heart on her cheek"""
    blue, orange, wht = "#2B59C3", "#FF7A3D", "#FBFAF6"
    panels = ('<rect x="%d" y="%d" width="120" height="1400" fill="%s"/><rect x="%d" y="%d" width="120" height="1400" fill="%s"/>'
              % (CX - 470, B.nb - 100, orange, CX + 350, B.nb - 100, orange))
    seven = '<text x="%d" y="%d" font-family="Poppins" font-weight="800" font-size="330" text-anchor="middle" fill="%s" stroke="%s" stroke-width="8">7</text>' % (
        CX, B.nb + 520, wht, INK)
    L = {"torso": K.top_layer(B, blue, hem=B.waist_y - 10, neck="v", neck_trim=orange, pattern=panels, over=seven)}
    L.update(K.arm_layers(B, blue, None, sleeve_to=0.45, cuff=orange))
    L["pelvis"] = K.pelvis_layer(B, wht)
    L.update(K.leg_layers(B, wht))
    L.update(K.shoe_layers(B, "sneaker", wht, orange))
    L["jewellery_head"] = (K.earrings(B, "stud", "#FFFFFF"), "")
    L["hand_r"] = K.hand_layer(B, "r", bangles=[(orange, 50, 10)])
    band = ('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="70" fill="none"/>'
            % (CX - B.R * 0.95, B.T + 150, CX - B.R * 0.4, B.T + 60, CX + B.R * 0.4, B.T + 60, CX + B.R * 0.95, B.T + 150, orange))
    L.update(bob(band))
    return L, []


EVENTS = (("E1", E1), ("E2", E2), ("E3", E3), ("E4", E4), ("E5", E5), ("C1", C1), ("C2", C2), ("V1", V1), ("V2", V2),
          ("X1", X1), ("N1", N1), ("F1", F1), ("R1", R1), ("H1", H1), ("D1", D1),
          ("W1", W1), ("B1", B1), ("O1", O1), ("S1", S1))


def main(only=None):
    if not only:
        for sub in ("base", "outfits", "build"):
            shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "joints.json"), "w") as f:
            json.dump(dict(B.joints_json(), source="art/chibi/vidhi.py"), f, indent=2)
        K.save(base(), os.path.join(OUT, "base"))
        print("vidhi base")
    for name, fn in EVENTS:
        if only and name not in only:
            continue
        layers, hide = fn()
        folder = os.path.join(OUT, "outfits", name)
        shutil.rmtree(folder, ignore_errors=True)
        K.save(layers, folder)
        with open(os.path.join(folder, "outfit.json"), "w") as f:
            json.dump({"outfit": name, "hide": hide}, f, indent=2)
        print("vidhi", name, len(layers), "layers")


if __name__ == "__main__":
    main(sys.argv[1:])
