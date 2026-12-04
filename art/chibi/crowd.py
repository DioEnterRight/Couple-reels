"""Wedding guests in the same chibi doll style as the couple (kit.py).

  python3 art/chibi/crowd.py      # -> assets/crowd/E1..E5/crowd_NN.png + crowd.json (12 guests per event)

Invented people only (never real guests, never copies of the couple's outfits): mixed ages, skin tones, hair,
glasses, beards, bindis; each dressed in that event's guest wardrobe. No animals, animal prints or feathers.
"""
import json
import os
import random
import shutil
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
from kit import CX, INK, flower, scatter, sequins  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "assets", "crowd")
CARD_H = 1280
SKINS = [("#EBC6AB", "#CFA68B", "#F4D6C0"), ("#D6A387", "#B9866C", "#E6BAA0"), ("#C48D6E", "#A87257", "#D7A486"),
         ("#B98063", "#9C674C", "#CE9878"), ("#A26C4F", "#86553B", "#B98466"), ("#8C5B40", "#71462F", "#A27056")]
HAIRS = ["#1E1A1A", "#2A2322", "#3B2B24", "#4A3326"]
GREYS = ["#8C8A88", "#B5B2AE", "#6E6A68"]
P_FLOW = ["#E8467C", "#FFC93C", "#FF7A3D", "#2BB3A5", "#7B5CFF", "#4FA3E0"]
SPARK = ["#FFF1B8", "#FFFFFF", "#F6D77A"]
SILVER = ["#FFFFFF", "#DADDE3", "#B9C0CC"]
LEGS = ["thigh_l", "thigh_r", "shin_l", "shin_r"]


def box_of(a, b, pad=110):
    return (min(a[0], b[0]) - pad, min(a[1], b[1]) - pad, max(a[0], b[0]) + pad, max(a[1], b[1]) + pad)


def fl(box, n, seed, cols, r0=24, r1=42):
    return scatter(box, n, lambda x, y, r: flower(x, y, r.uniform(r0, r1), r.choice(cols), "#FFC93C", 5, r.uniform(0, 6)), seed)


# ------------------------------------------------------------------ outfits
def f_lehenga(b, c, rnd):
    pat = c.get("print")
    seed = rnd.randint(0, 999)
    tp = fl(b.torso_box, 30, seed, c.get("flowers", P_FLOW)) if pat == "floral" else (sequins(b.torso_box, 300, c["sparkle"], seed) if pat == "sequin" else "")
    L = {"torso": K.top_layer(b, c["blouse"], hem=b.waist_y - 110, neck=rnd.choice(["round", "deep_round", "sweetheart"]), pattern=tp, skin_to=b.waist_y - 30)}
    L.update(K.arm_layers(b, c["blouse"], None, sleeve_to=rnd.choice([0.5, 1.0]), cuff=c["border"], puff=c["blouse"] if rnd.random() < 0.3 else None))
    border = lambda hy: K.hem_band(hy, 240, c["border"]) + K.hem_line(hy, 200, c.get("trim", "#F1CE6A"), 10, "14 10")
    if pat == "floral":
        motif = lambda box: fl(box, 70, seed + 1, c.get("flowers", P_FLOW), 18, 24)
    elif pat == "sequin":
        motif = lambda box: sequins(box, 900, c["sparkle"], seed + 1)
    else:
        motif = lambda box: scatter(box, 60, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="9" fill="%s"/>' % (x, y, c.get("trim", "#F1CE6A")), seed + 1)
    L["skirt"] = K.skirt_layer(b, c["skirt"], border, motif, kalis=12, hem_half=rnd.choice([520, 570, 620]), waistband=c["border"])
    L["pelvis"] = K.pelvis_layer(b, c["skirt"])
    if rnd.random() < 0.7:
        L["dupatta"] = K.dupatta_layer(b, c.get("dupatta", K.lighter(c["skirt"], 0.4)), c["border"], op=0.75)
    L.update(K.shoe_layers(b, (c["border"], "#FFF1B8")))
    return L, LEGS


def f_saree(b, c, rnd):
    seed = rnd.randint(0, 999)
    sp = sequins(b.torso_box, 200, c["sparkle"], seed) if c.get("sparkle") else ""
    L = {"torso": K.top_layer(b, c["blouse"], hem=b.waist_y - 110, neck=rnd.choice(["round", "boat", "deep_round"]), pattern=sp, skin_to=b.waist_y - 30)}
    L.update(K.arm_layers(b, c["blouse"], None, sleeve_to=rnd.choice([0.45, 1.0])))
    border = lambda hy: K.hem_band(hy, 200, c["border"])
    motif = (lambda box: sequins(box, 500, c["sparkle"], seed + 1)) if c.get("sparkle") else None
    L["skirt"] = K.skirt_layer(b, c["skirt"], border, motif, kalis=8, hem_half=400)
    L["pelvis"] = K.pelvis_layer(b, c["skirt"])
    nb, wy = b.nb, b.waist_y
    pd = ("M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z"
          % (CX - b.waist_x, wy - 40, CX - 60, nb + 320, CX + 120, nb + 60, CX + b.sh_out - 40, b.sh_y - 70,
             CX + b.sh_out + 26, b.sh_y + 30, CX + 170, nb + 280, CX + 30, wy - 180, CX - b.waist_x + 110, wy - 30))
    defs = []
    pal = [K.outlined([K.path(pd)], c["skirt"])]
    if c.get("sparkle"):
        pal.append(K.clip([K.path(pd)], sequins((CX - 300, nb - 100, CX + 360, wy), 200, c["sparkle"], seed + 2), defs))
    pal.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="28" fill="none"/>' % (CX + b.sh_out + 26, b.sh_y + 30, CX + 170, nb + 280, CX + 30, wy - 180, CX - b.waist_x + 110, wy - 30, c["border"]))
    L["dupatta"] = ("".join(pal), "".join(defs))
    L.update(K.shoe_layers(b, (c["border"], "#FFF1B8")))
    return L, LEGS


def f_gown(b, c, rnd):
    seed = rnd.randint(0, 999)
    sp = sequins(b.torso_box, 260, c["sparkle"], seed) if c.get("sparkle") else ""
    L = {"torso": K.top_layer(b, c["skirt"], neck=rnd.choice(["boat", "sweetheart", "v"]), pattern=sp)}
    L.update(K.arm_layers(b, c["skirt"] if rnd.random() < 0.6 else None, None, sleeve_to=1.0))
    motif = (lambda box: sequins(box, 900, c["sparkle"], seed + 1)) if c.get("sparkle") else None
    L["skirt"] = K.skirt_layer(b, c["skirt"], None, motif, kalis=8, hem_half=rnd.choice([500, 560]), waistband=c.get("belt"))
    L["pelvis"] = K.pelvis_layer(b, c["skirt"])
    L.update(K.shoe_layers(b, (c.get("shoe", "#1E1B1E"), "#FFF1B8")))
    return L, LEGS


def f_kurta(b, c, rnd):
    seed = rnd.randint(0, 999)
    L = {"torso": K.top_layer(b, c["blouse"], neck=rnd.choice(["round", "v", "boat"]), pattern=fl(b.torso_box, 22, seed, c["flowers"]) if c.get("flowers") else "")}
    L.update(K.arm_layers(b, c["blouse"], c["blouse"], sleeve_to=1.0, fore_to=0.6, fore_cuff=c["border"]))
    L["skirt"] = K.kurta_hem(b, c["blouse"], 760, c.get("flowers"), c["border"], seed)
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    L.update(K.leg_layers(b, c["bottom"], r_th=(170, 165), r_sh=(165, 178)))          # palazzo / sharara
    L.update(K.shoe_layers(b, (c["border"], "#FFF1B8")))
    return L, []


def _sport_over(b, c, hem, zip_=True):
    nb = b.nb
    s = ""
    if zip_:
        s += '<path d="M %d %d L %d %d" stroke="%s" stroke-width="9"/>' % (CX, nb + 60, CX, hem, K.lighter(c["top"], 0.6))
    else:
        s += '<path d="M %d %d C %d %d %d %d %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="4"/>' % (
            CX - 140, hem - 300, CX - 60, hem - 270, CX + 60, hem - 270, CX + 140, hem - 300, CX + 150, hem - 120, CX - 150, hem - 120, K.darker(c["top"], 0.12), INK)
    s += '<rect x="%d" y="%d" width="%d" height="70" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - 400, hem - 70, 800, K.darker(c["top"], 0.15), INK)
    return s


def f_sporty(b, c, rnd, p):
    hem = b.waist_y + 10
    L = {"torso": K.top_layer(b, c["top"], hem=hem, neck="v" if p.get("zip", True) else "round", over=_sport_over(b, c, hem, p.get("zip", True)), clip_over=True)}
    stripe = (lambda a, bb, s: '<path d="M %d %d L %d %d" stroke="%s" stroke-width="22"/>' % (a[0] + (1 if s == "l" else -1) * 50, a[1] - 60, bb[0] + (1 if s == "l" else -1) * 40, bb[1] + 40, c["stripe"])) if c.get("stripe") else None
    L.update(K.arm_layers(b, c["top"], c["top"], sleeve_to=1.0, fore_to=1.0 if p.get("long", True) else 0.0, fore_cuff=K.darker(c["top"]), pattern_fn=stripe))
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    L.update(K.leg_layers(b, c["bottom"], stripe=c.get("stripe"), cuff=K.darker(c["bottom"])))
    L.update(K.shoe_layers(b, "sneaker", c.get("shoe", "#FFFFFF"), c.get("stripe", c["top"])))
    return L, []


m_sporty = f_sporty


def m_suit(b, c, rnd, p):
    seed = rnd.randint(0, 999)
    pat = fl((CX - 420, b.nb - 60, CX + 420, b.waist_y + 300), 40, seed, c["flowers"], 26, 44) if c.get("flowers") else ""
    L = {"torso": K.jacket_layer(b, c["top"], lapel=c.get("lapel"), lapel_kind=c.get("lapel_kind", "notch"), shirt=c.get("shirt", "#FBFAF6"),
                                 neckwear=c.get("tie"), pocket_sq=c.get("pocket"), buttons=c.get("buttons", 2), pattern=pat)}
    L.update(K.arm_layers(b, c["top"], c["top"], sleeve_to=1.0, fore_to=0.92, fore_cuff=c.get("shirt", "#FBFAF6")))
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    L.update(K.leg_layers(b, c["bottom"], flare=c.get("flare", 1.0), crease=True))
    L.update(K.shoe_layers(b, "oxford", c.get("shoe", "#2a1f1a")))
    return L, []


def m_kurta(b, c, rnd, p):
    seed = rnd.randint(0, 999)
    nb = b.nb
    over = ('<path d="M %d %d L %d %d L %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>' % (
        CX - 84, nb - 50, CX + 84, nb - 50, CX + 88, nb + 16, CX + 40, nb + 30, CX - 40, nb + 30, CX - 88, nb + 16, c["top"], INK)
        + '<path d="M %d %d L %d %d" stroke="%s" stroke-width="5"/>' % (CX, nb + 30, CX, nb + 340, INK)
        + "".join('<circle cx="%d" cy="%d" r="10" fill="%s" stroke="%s" stroke-width="2"/>' % (CX + 14, nb + 90 + k * 90, c.get("button", "#D9B65C"), INK) for k in range(3)))
    if c.get("vest"):
        for sx in (-1, 1):
            v = K.side_path(sx, [("M", (b.sh_out - 60, b.sh_y - 20)), ("C", (b.sh_out - 140, nb - 10), (130, nb - 40), (60, nb - 20)),
                                 ("L", (14, nb + 380)), ("L", (14, b.waist_y + 60)), ("L", (b.waist_x + 20, b.waist_y + 60)),
                                 ("C", (b.waist_x + 30, b.waist_y - 200), (b.pit_x - 6, b.pit_y + 60), (b.pit_x, b.pit_y))])
            over += K.outlined([K.path(v)], c["vest"])
        over += "".join('<circle cx="%d" cy="%d" r="11" fill="%s" stroke="%s" stroke-width="2"/>' % (CX, nb + 420 + k * 110, c.get("button", "#D9B65C"), INK) for k in range(3))
    pat = fl(b.torso_box, 22, seed, c["flowers"], 20, 34) if c.get("flowers") else ""
    L = {"torso": K.top_layer(b, c["top"], neck="none", pattern=pat, over=over, clip_over=True)}
    L.update(K.arm_layers(b, c["top"], c["top"], sleeve_to=1.0, fore_to=0.95, fore_cuff=K.darker(c["top"], 0.08)))
    L["skirt"] = K.kurta_hem(b, c["top"], 700, c.get("flowers"), c.get("border"), seed)
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    L.update(K.leg_layers(b, c["bottom"], r_th=(142, 116), r_sh=(108, 86)))
    L.update(K.shoe_layers(b, (c.get("shoe", "#C9A56A"), "#FFF1B8")))
    return L, []


def m_bandhgala(b, c, rnd, p):
    L = {"torso": K.bandhgala_layer(b, c["top"], c["trim"], c["trim"])}
    L.update(K.arm_layers(b, c["top"], c["top"], sleeve_to=1.0, fore_to=1.0, fore_cuff=c["trim"]))
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    L.update(K.leg_layers(b, c["bottom"], crease=True))
    L.update(K.shoe_layers(b, "oxford", c.get("shoe", "#141214")))
    return L, []


def m_shirt(b, c, rnd, p):
    """casual guest: shirt (tucked or not) + chinos / jeans"""
    hem = b.waist_y + (30 if c.get("tucked", True) else 150)
    nb = b.nb
    over = ('<path d="M %d %d L %d %d L %d %d Z" fill="%s"/>' % (CX - 70, nb - 10, CX, nb + 110, CX + 70, nb - 10, b.skin)
            + '<path d="M %d %d L %d %d L %d %d L %d %d Z M %d %d L %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="6"/>' % (
                CX - 96, nb - 30, CX - 128, nb + 70, CX - 40, nb + 90, CX - 8, nb + 30, CX + 96, nb - 30, CX + 128, nb + 70, CX + 40, nb + 90, CX + 8, nb + 30,
                K.lighter(c["top"], 0.12), INK)
            + '<path d="M %d %d L %d %d" stroke="%s" stroke-width="6"/>' % (CX + 6, nb + 100, CX + 6, hem, INK))
    L = {"torso": K.top_layer(b, c["top"], hem=hem, neck="none", over=over)}
    L.update(K.arm_layers(b, c["top"], None if c.get("short") else c["top"], sleeve_to=0.6 if c.get("short") else 1.0, fore_to=0.0 if c.get("short") else 0.9,
                          cuff=K.darker(c["top"], 0.12), fore_cuff=K.darker(c["top"], 0.12)))
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    L.update(K.leg_layers(b, c["bottom"], crease=True))
    L.update(K.shoe_layers(b, "sneaker" if c.get("sneaker") else "loafer", c.get("shoe", "#FFFFFF" if c.get("sneaker") else "#8a5a3a"), c.get("accent", "#2C3E75")))
    return L, []


def f_top(b, c, rnd, p):
    """casual guest: top + jeans / trousers / midi skirt"""
    hem = b.waist_y - (60 if c.get("crop") else -40)
    L = {"torso": K.top_layer(b, c["top"], hem=hem, neck=c.get("neck", "round"))}
    L.update(K.arm_layers(b, c["top"], c["top"] if c.get("long") else None, sleeve_to=1.0 if c.get("long") else 0.45,
                          fore_to=0.9 if c.get("long") else 0.0, cuff=K.darker(c["top"], 0.1), fore_cuff=K.darker(c["top"], 0.1)))
    L["pelvis"] = K.pelvis_layer(b, c["bottom"])
    if c.get("skirt"):
        L["skirt"] = K.skirt_layer(b, c["bottom"], kalis=8, hem_half=330, dark=K.darker(c["bottom"], 0.1))
        L.update(K.leg_layers(b))
        L.update(K.shoe_layers(b, (c.get("shoe", "#E9C9A8"), "#FFF1B8")))
        return L, []
    L.update(K.leg_layers(b, c["bottom"], r_th=c.get("r_th"), r_sh=c.get("r_sh")))
    L.update(K.shoe_layers(b, "sneaker", c.get("shoe", "#FFFFFF"), c.get("accent", c["top"])))
    return L, []


OUTFITS = {"m_shirt": m_shirt, "f_top": f_top, "f_lehenga": lambda b, c, r, p: f_lehenga(b, c, r), "f_saree": lambda b, c, r, p: f_saree(b, c, r),
           "f_gown": lambda b, c, r, p: f_gown(b, c, r), "f_kurta": lambda b, c, r, p: f_kurta(b, c, r),
           "f_sporty": f_sporty, "m_sporty": m_sporty, "m_suit": m_suit, "m_kurta": m_kurta, "m_bandhgala": m_bandhgala}


# ------------------------------------------------------------------ hair, faces, extras
def hair_for(b, p):
    st = p.get("hair", "open")
    if b.sex == "f":
        return {"open": lambda: K.hair_long(b), "bun": lambda: K.hair_bun(b, gajra=p.get("gajra", False), tendrils=False),
                "pony": lambda: K.hair_pony(b, p.get("accent", "#333333")), "bob": lambda: K.hair_bob(b),
                "braid": lambda: K.hair_crown_braid(b) if p.get("flowers") else K.hair_long(b)}[st]()
    if st == "safa":
        lay = K.safa(b, *p["safa"])
    else:
        lay = K.hair_short_m(b, {"base": "short", "retro": "pomp", "neat": "neat"}.get(st, "short"))
    return lay


def glasses(b, kind):
    s = []
    rx, ry = b.eye_rx + 22, b.eye_ry + 18
    for sx in (-1, 1):
        x = CX + sx * b.eye_dx
        if kind == "rect":
            s.append('<rect x="%d" y="%d" width="%d" height="%d" rx="34" fill="#ffffff" fill-opacity="0.12" stroke="%s" stroke-width="10"/>' % (x - rx, b.eye_y - ry, 2 * rx, 2 * ry, INK))
        else:
            s.append('<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="#ffffff" fill-opacity="0.12" stroke="%s" stroke-width="10"/>' % (x, b.eye_y, rx, ry, INK))
    s.append('<path d="M %d %d Q %d %d %d %d" stroke="%s" stroke-width="10" fill="none"/>' % (CX - b.eye_dx + rx, b.eye_y - 10, CX, b.eye_y - 36, CX + b.eye_dx - rx, b.eye_y - 10, INK))
    return "".join(s)


def cap(b, col):
    T, R = b.T, b.R
    return ('<path d="M %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="9"/>'
            '<path d="M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="8"/>'
            % (CX - R - 30, T + 190, CX - R, T - 260, CX + R, T - 260, CX + R + 30, T + 190, col, INK,
               CX - R - 30, T + 190, CX - 100, T + 150, CX + 200, T + 150, CX + R + 120, T + 230,
               CX + 200, T + 250, CX - 100, T + 240, CX - R - 30, T + 190, K.darker(col, 0.2), INK))


def guest(p, rnd):
    f = p["sex"] == "f"
    b = K.Body(p["sex"], p["skin"], p["hair_col"], iris=rnd.choice(["#3a2216", "#2b1c16", "#4a2e1c"]),
               lips=(rnd.choice(["#b8676c", "#c2737a", "#a85a62"]), "#94505a") if f else None)
    marks = []
    if not f and p.get("beard"):
        marks.append(K.beard(b, p["beard_col"], full=p["beard"] == "full"))
    if f and p.get("bindi"):
        marks.append('<circle cx="%d" cy="%d" r="14" fill="%s" stroke="%s" stroke-width="2"/>' % (CX, b.brow_y + 30, p["bindi"], INK))
    if p.get("age") == "old":
        marks.append('<path d="M %d %d q 60 -10 120 0 M %d %d q 50 -8 100 0" stroke="%s" stroke-width="5" fill="none" opacity="0.5"/>'
                     % (CX - 60, b.brow_y - 70, CX - 50, b.brow_y - 40, b.skin_sh))
    L, hide = OUTFITS[p["outfit"]](b, p["colors"], rnd, p)
    L = dict(L)
    L["head"] = K.head_layer(b, marks)
    L["eyes"] = K.eyes_layer(b, p["eyes"])
    L["brows"] = K.brows_layer(b, p.get("brows", "neutral"))
    L["mouth"] = K.mouth_layer(b, p["mouth"])
    lay = hair_for(b, p)
    if not f and (p.get("beard") or p.get("moustache")):
        hf, d = lay["hair_front"]
        lay["hair_front"] = (hf + K.moustache(b, p["beard_col"]), d)
    L.update(lay)
    if p.get("glasses"):
        hf, d = L["hair_front"]
        L["hair_front"] = (hf + glasses(b, p["glasses"]), d)
    bang = p.get("bangles", ())
    L["hand_l"] = K.hand_layer(b, "l", bangles=bang)
    L["hand_r"] = K.hand_layer(b, "r", bangles=bang)
    head = []
    if p.get("earrings"):
        head.append(K.earrings(b, p["earrings"], "#D8B45A", "#F6F1E7", sc=1.1))
    if p.get("cap"):
        head.append(cap(b, p["cap"]))
    if head:
        L["jewellery_head"] = ("".join(head), "")
    if p.get("necklace"):
        L["jewellery_neck"] = K.necklace(b, p["necklace"])
    im = K.compose(L, hide)
    bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop((bb[0] - 6, bb[1] - 6, bb[2] + 6, bb[3] + 6))
    body_px = b.J["toe_l"][1] - b.J["head_top"][1]
    card_m = p["height_m"] * im.height / body_px
    return im.resize((max(1, int(im.width * CARD_H / im.height)), CARD_H), Image.LANCZOS), round(card_m, 3)


# ------------------------------------------------------------------ the guest list per event (wardrobe from events.json)
def plan(eid):
    if eid == "C":     # casual everyday guests for the restaurant / cinema / boutique story reels
        return [("m", "m_shirt", dict(top="#F2F2EE", bottom="#2F4A7A", sneaker=True), dict(hair="base", beard="short")),
                ("f", "f_top", dict(top="#F28DB2", bottom="#5C86C4"), dict(hair="open", earrings="hoop")),
                ("m", "m_shirt", dict(top="#3E6B4F", bottom="#D9C3A0", short=True), dict(hair="neat", glasses="rect")),
                ("f", "f_top", dict(top="#FFE3A3", bottom="#E8467C", skirt=True), dict(hair="pony", accent="#FFFFFF")),
                ("m", "m_shirt", dict(top="#7FA7D9", bottom="#2B2B2E", tucked=False), dict(hair="base")),
                ("f", "f_top", dict(top="#2BB3A5", bottom="#FBF7F0", r_th=(150, 140), r_sh=(140, 150)), dict(hair="bun")),
                ("m", "m_shirt", dict(top="#C0392B", bottom="#2F4A7A", short=True, sneaker=True), dict(hair="base", cap="#1F1F22")),
                ("f", "f_top", dict(top="#9C8ADE", bottom="#2F4A7A", long=True), dict(hair="bob", glasses="round")),
                ("m", "m_shirt", dict(top="#E6D3A3", bottom="#3A3F58"), dict(hair="neat", age="old", grey=True, glasses="round")),
                ("f", "f_top", dict(top="#FFFFFF", bottom="#7FC8A9", skirt=True), dict(hair="open")),
                ("m", "m_shirt", dict(top="#1F1F22", bottom="#5C86C4", short=True, sneaker=True), dict(hair="base", beard="full")),
                ("f", "f_top", dict(top="#FF8A5B", bottom="#2B2B2E", crop=True), dict(hair="pony", accent="#FF8A5B"))]
    if eid == "E1":    # sporty casual: tracksuits, hoodies, tees, sneakers, caps
        return [("m", "m_sporty", dict(top="#C0392B", bottom="#2B2B2E", stripe="#FFFFFF"), dict(hair="base", cap="#1F1F22")),
                ("f", "f_sporty", dict(top="#2BB3A5", bottom="#2B2B2E", stripe="#FFFFFF"), dict(hair="pony", accent="#FFFFFF")),
                ("m", "m_sporty", dict(top="#F2C14E", bottom="#3A3F58"), dict(hair="base", zip=False, beard="short")),
                ("f", "f_sporty", dict(top="#F49AC1", bottom="#F49AC1", stripe="#FFFFFF"), dict(hair="open")),
                ("m", "m_sporty", dict(top="#5B8DEF", bottom="#5B8DEF", stripe="#FFFFFF"), dict(hair="neat", glasses="rect")),
                ("f", "f_sporty", dict(top="#FF8A5B", bottom="#2B2B2E"), dict(hair="bob", zip=False, cap="#FFFFFF")),
                ("m", "m_sporty", dict(top="#2E7D5B", bottom="#1F1F22", stripe="#F2C14E"), dict(hair="base", beard="full")),
                ("f", "f_sporty", dict(top="#9C8ADE", bottom="#E9E6F5"), dict(hair="bun", zip=False)),
                ("m", "m_sporty", dict(top="#8E9AAF", bottom="#2B2B2E"), dict(hair="neat", age="old", grey=True, glasses="round")),
                ("f", "f_sporty", dict(top="#FFFFFF", bottom="#3A3F58", stripe="#E8467C"), dict(hair="pony", accent="#E8467C")),
                ("m", "m_sporty", dict(top="#1F1F22", bottom="#1F1F22", stripe="#FF7A3D"), dict(hair="base", cap="#FF7A3D")),
                ("f", "f_sporty", dict(top="#7FC8A9", bottom="#FFFFFF"), dict(hair="open", glasses="round"))]
    if eid == "E2":    # global prints and pastels
        return [("f", "f_lehenga", dict(blouse="#FFE3A3", skirt="#CFE7F5", border="#FF7A3D", flowers=P_FLOW), dict(hair="braid", flowers=True, print="floral", earrings="jhumka", bindi="#E8467C")),
                ("m", "m_kurta", dict(top="#FDE2C8", bottom="#FBF6E8", flowers=P_FLOW, border="#FF7A3D"), dict(hair="base", beard="short")),
                ("f", "f_kurta", dict(blouse="#F7D6E6", bottom="#F7D6E6", border="#2BB3A5", flowers=P_FLOW), dict(hair="open", earrings="tassel")),
                ("m", "m_suit", dict(top="#CDE7F0", bottom="#CDE7F0", flowers=P_FLOW, pocket="#E8467C"), dict(hair="neat")),
                ("f", "f_lehenga", dict(blouse="#2BB3A5", skirt="#FFD7C2", border="#E8467C", flowers=P_FLOW), dict(hair="bun", print="floral", earrings="jhumka")),
                ("m", "m_kurta", dict(top="#E6E0F8", bottom="#FFFFFF", vest="#FFC93C", button="#FFFFFF"), dict(hair="base", glasses="rect")),
                ("f", "f_saree", dict(blouse="#FF7A3D", skirt="#FFF0B3", border="#FF7A3D"), dict(hair="bun", age="old", grey=True, bindi="#C0172F", earrings="jhumka")),
                ("m", "m_kurta", dict(top="#D8F0DA", bottom="#FBF6E8", flowers=P_FLOW), dict(hair="neat", age="old", grey=True, beard="short")),
                ("f", "f_kurta", dict(blouse="#FFF3B0", bottom="#FFF3B0", border="#7B5CFF", flowers=P_FLOW), dict(hair="pony", accent="#7B5CFF")),
                ("m", "m_suit", dict(top="#FFE3A3", bottom="#FBF6E8", pocket="#2BB3A5"), dict(hair="base", beard="full")),
                ("f", "f_lehenga", dict(blouse="#FFC93C", skirt="#E6E0F8", border="#2BB3A5", flowers=P_FLOW), dict(hair="open", print="floral", earrings="tassel", glasses="round")),
                ("m", "m_kurta", dict(top="#FFD7C2", bottom="#FFFFFF", vest="#2BB3A5"), dict(hair="base"))]
    if eid == "E3":    # retro glam
        return [("f", "f_saree", dict(blouse="#1E1B1E", skirt="#1E1B1E", border="#D9B65C", sparkle=SPARK), dict(hair="bun", earrings="chandbali", necklace="pearl_choker")),
                ("m", "m_suit", dict(top="#6B1F2A", bottom="#6B1F2A", lapel_kind="wide", tie="#D9B65C", flare=1.5, buttons=1), dict(hair="retro", moustache=True)),
                ("f", "f_saree", dict(blouse="#C0C6D0", skirt="#9AA3B0", border="#FFFFFF", sparkle=SILVER), dict(hair="open", earrings="chandbali")),
                ("m", "m_suit", dict(top="#B7862E", bottom="#3B2B24", lapel_kind="wide", shirt="#F3E3C3", tie="#6B1F2A", flare=1.5), dict(hair="retro", beard="short")),
                ("f", "f_gown", dict(skirt="#0F6B4F", sparkle=SPARK, belt="#D9B65C"), dict(hair="bob", earrings="hoop")),
                ("m", "m_suit", dict(top="#1E1B1E", bottom="#1E1B1E", lapel_kind="peak", tie="bow", pocket="#C0172F", buttons=1), dict(hair="neat", glasses="rect")),
                ("f", "f_saree", dict(blouse="#D9B65C", skirt="#8B1E3F", border="#D9B65C", sparkle=SPARK), dict(hair="bun", age="old", grey=True, bindi="#C0172F", earrings="jhumka", necklace="pearl_choker")),
                ("m", "m_suit", dict(top="#E9E1CF", bottom="#E9E1CF", lapel_kind="wide", shirt="#2B2B2E", tie="#B7862E", flare=1.4), dict(hair="retro", age="old", grey=True)),
                ("f", "f_gown", dict(skirt="#8B1E3F", sparkle=SPARK), dict(hair="open", earrings="chandbali")),
                ("m", "m_suit", dict(top="#2E3A59", bottom="#2E3A59", lapel_kind="wide", tie="#F2C14E", flare=1.5), dict(hair="base", moustache=True)),
                ("f", "f_lehenga", dict(blouse="#0F4C3A", skirt="#127A5A", border="#D9B65C", sparkle=SPARK), dict(hair="bob", print="sequin", earrings="hoop")),
                ("m", "m_suit", dict(top="#4A2C2A", bottom="#4A2C2A", lapel_kind="wide", shirt="#F3E3C3", tie="bow", flare=1.5), dict(hair="retro", beard="full"))]
    if eid == "E4":    # soft pastels with safas
        sf = [("#F7C6CE", "#D9B65C", "#EFA9B6"), ("#FFE7A8", "#C0172F", "#F7D27A"), ("#CDE7F0", "#D9B65C", "#A9D2E3"),
              ("#E6E0F8", "#D9B65C", "#CFC5F0"), ("#FFD7C2", "#D9B65C", "#F7B99C"), ("#D8F0DA", "#C0172F", "#B6DDB9")]
        return [("m", "m_kurta", dict(top="#FBF6E8", bottom="#FBF6E8", vest="#F7C6CE"), dict(hair="safa", safa=sf[0], moustache=True)),
                ("f", "f_lehenga", dict(blouse="#F7C6CE", skirt="#F9DDE2", border="#D9B65C"), dict(hair="bun", gajra=True, earrings="jhumka", necklace="polki")),
                ("m", "m_kurta", dict(top="#FFF3D6", bottom="#FBF6E8"), dict(hair="safa", safa=sf[1], beard="short")),
                ("f", "f_saree", dict(blouse="#CDE7F0", skirt="#DCEFF6", border="#D9B65C"), dict(hair="bun", earrings="jhumka", bindi="#C0172F")),
                ("m", "m_bandhgala", dict(top="#CDE7F0", bottom="#FBF6E8", trim="#D9B65C"), dict(hair="safa", safa=sf[2])),
                ("f", "f_lehenga", dict(blouse="#FFD7C2", skirt="#FFE6D8", border="#D9B65C"), dict(hair="open", earrings="jhumka")),
                ("m", "m_kurta", dict(top="#E6E0F8", bottom="#FBF6E8", vest="#FBF6E8"), dict(hair="safa", safa=sf[3], age="old", beard="full", beard_grey=True)),
                ("f", "f_saree", dict(blouse="#FFE7A8", skirt="#FFF3D1", border="#C0172F"), dict(hair="bun", gajra=True, age="old", grey=True, bindi="#C0172F", necklace="polki")),
                ("m", "m_kurta", dict(top="#FFE6D8", bottom="#FBF6E8"), dict(hair="safa", safa=sf[4], glasses="rect")),
                ("f", "f_kurta", dict(blouse="#E6E0F8", bottom="#E6E0F8", border="#D9B65C"), dict(hair="pony", accent="#D9B65C", earrings="jhumka")),
                ("m", "m_bandhgala", dict(top="#F7C6CE", bottom="#FBF6E8", trim="#D9B65C"), dict(hair="safa", safa=sf[5], moustache=True)),
                ("f", "f_lehenga", dict(blouse="#E6E0F8", skirt="#EFEAFB", border="#D9B65C"), dict(hair="open", earrings="jhumka"))]
    return [("m", "m_suit", dict(top="#F3EEE2", bottom="#141214", lapel="#F3EEE2", lapel_kind="peak", tie="bow", pocket="#141214", buttons=1), dict(hair="neat")),
            ("f", "f_lehenga", dict(blouse="#0F4C3A", skirt="#0F6B4F", border="#D9B65C", sparkle=SPARK), dict(hair="bun", print="sequin", earrings="kundan", necklace="kundan")),
            ("m", "m_bandhgala", dict(top="#1C2541", bottom="#1C2541", trim="#D9B65C"), dict(hair="base", beard="short")),
            ("f", "f_saree", dict(blouse="#1C2541", skirt="#1F3A93", border="#D9B65C", sparkle=SPARK), dict(hair="bun", earrings="jhumka", necklace="polki")),
            ("m", "m_suit", dict(top="#2B2B2E", bottom="#2B2B2E", lapel_kind="peak", tie="#6B1F2A", buttons=1), dict(hair="neat", glasses="rect", age="old", grey=True)),
            ("f", "f_gown", dict(skirt="#5B1A3A", sparkle=SPARK, belt="#D9B65C"), dict(hair="open", earrings="chandbali")),
            ("m", "m_bandhgala", dict(top="#141214", bottom="#141214", trim="#D9B65C"), dict(hair="neat", beard="full")),
            ("f", "f_saree", dict(blouse="#D9B65C", skirt="#0E5E63", border="#D9B65C", sparkle=SPARK), dict(hair="bun", age="old", grey=True, bindi="#C0172F", earrings="kundan", necklace="kundan")),
            ("m", "m_suit", dict(top="#1C2541", bottom="#1C2541", lapel_kind="peak", tie="bow", pocket="#D9B65C"), dict(hair="base", moustache=True)),
            ("f", "f_gown", dict(skirt="#1F3A93", sparkle=SILVER), dict(hair="bob", earrings="hoop")),
            ("m", "m_suit", dict(top="#141214", bottom="#141214", lapel_kind="notch", tie="#141214", pocket="#C0172F"), dict(hair="retro", beard="short")),
            ("f", "f_lehenga", dict(blouse="#D9B65C", skirt="#3B2B5C", border="#D9B65C", sparkle=SPARK), dict(hair="open", print="sequin", earrings="kundan", necklace="kundan"))]


def main():
    only = sys.argv[1:]
    for eid in ("E1", "E2", "E3", "E4", "E5", "C"):
        if only and eid not in only:
            continue
        folder = os.path.join(OUT, eid)
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        rnd = random.Random("crowd-" + eid)
        people = []
        for i, (sex, outfit, colors, extra) in enumerate(plan(eid), 1):
            old = extra.get("age") == "old"
            hc = rnd.choice(GREYS) if extra.get("grey") else rnd.choice(HAIRS)
            p = {"sex": sex, "outfit": outfit, "colors": colors, "skin": SKINS[(i * 7 + ord(eid[-1])) % len(SKINS)], "hair_col": hc,
                 "height_m": round((rnd.uniform(1.52, 1.66) if sex == "f" else rnd.uniform(1.66, 1.82)) - (0.03 if old else 0), 2),
                 "mouth": rnd.choice(["smile", "smile", "grin", "laugh", "X"]), "eyes": rnd.choice(["open", "open", "happy", "look_l", "look_r"]),
                 "beard_col": rnd.choice(GREYS) if extra.get("beard_grey") or extra.get("grey") else hc}
            p.update(extra)
            if sex == "f" and outfit not in ("f_sporty", "f_top"):
                col = colors.get("border", "#D9B65C")
                p["bangles"] = [(col, 52, 10), ("#D9B65C", 52, 8), (col, 52, 10)]
            im, card_m = guest(p, rnd)
            name = "crowd_%02d.png" % i
            im.save(os.path.join(folder, name), optimize=True)
            people.append({"file": name, "height_m": card_m, "tags": ["adult", "woman" if sex == "f" else "man"] + (["elder"] if old else []), "outfit": outfit})
        with open(os.path.join(folder, "crowd.json"), "w") as f:
            json.dump({"people": people, "no_animals_checked": True,
                       "_doc": "made by art/chibi/crowd.py; every card looked at: people only, no animals, no animal prints"}, f, indent=2)
        print(eid, len(people), "guests")


if __name__ == "__main__":
    main()
