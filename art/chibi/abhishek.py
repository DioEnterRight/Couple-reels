"""Abhishek in the chibi doll style (kit.py) - a fictional character: 172 cm, warm tan skin, round face, clean-shaven,
short textured quiff (black), rounded rectangular glasses, a fabric-strap watch on his left wrist, easy closed smile.
Hair styling per outfit preset (no safa: they are guests); face and body never change.

  python3 art/chibi/abhishek.py      # -> assets/characters/abhishek/{joints.json, base/, outfits/E1..E5, C1, C2, V1, V2/}
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
from kit import CX, INK, flower, scatter, sequins  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(REPO, "assets", "characters", "abhishek")
B = K.Body("m", ("#C99070", "#AA7457", "#DDA889"), "#16110F", iris="#3B2618", lips=("#a8665f", "#8d5049"), cheek="#e48f86")
BEARD, WHITE, KALAVA = "#3A302C", "#FBFAF6", "#C8102E"


GLASS = "#2A2630"


def marks():
    return []


def glasses():
    """rounded rectangular frames - drawn into every eyes_* layer (identity: in every look, over the eyes, under the brows)"""
    out = []
    for sx in (-1, 1):
        x, y = CX + sx * B.eye_dx, B.eye_y + 4
        out.append('<rect x="%d" y="%d" width="232" height="190" rx="70" fill="#ffffff" fill-opacity="0.10" stroke="%s" '
                   'stroke-width="13"/>' % (x - 116, y - 96, GLASS))
        out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="12" stroke-linecap="round"/>'
                   % (x + sx * 116, y - 50, CX + sx * (B.R - 6), y - 64, GLASS))
        out.append('<path d="M %d %d L %d %d" stroke="#ffffff" stroke-width="8" stroke-linecap="round" opacity="0.55"/>'
                   % (x - 70, y - 60, x - 30, y - 74))
    out.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="12" fill="none"/>'
               % (CX - B.eye_dx + 116, B.eye_y - 30, CX - 30, B.eye_y - 62, CX + 30, B.eye_y - 62, CX + B.eye_dx - 116, B.eye_y - 30, GLASS))
    return "".join(out)


def with_moustache(lay):                          # (name kept for the outfit code) - clean-shaven, no moustache
    return lay


def base():
    L = {"head": K.head_layer(B, marks())}
    for k in ["open", "half", "closed", "happy", "wide", "look_l", "look_r", "wink"]:
        e, d = K.eyes_layer(B, k)
        L["eyes_" + k] = (e + glasses(), d)
    for k in K.BROWS:
        L["brows_" + k] = K.brows_layer(B, k)
    for k in ["X", "A", "B", "C", "D", "E", "F", "G", "H", "smile", "grin", "laugh", "o", "pout", "smirk"]:
        L["mouth_" + k] = K.mouth_layer(B, k)
    L["blush"] = K.blush_layer(B)
    L["hand_l"] = K.hand_layer(B, "l", bangles=[("#3a3540", 52, 16)])          # watch strap (fabric)
    L["hand_r"] = K.hand_layer(B, "r")
    L.update(K.hair_short_m(B, "short"))
    return L


def limb_box(a, b, pad=120):
    return (min(a[0], b[0]) - pad, min(a[1], b[1]) - pad, max(a[0], b[0]) + pad, max(a[1], b[1]) + pad)


def suit_arms(fill, cuff=WHITE, pattern_fn=None):
    return K.arm_layers(B, fill, fill, sleeve_to=1.0, fore_to=0.92, fore_cuff=cuff, pattern_fn=pattern_fn)


def E1():
    navy, navy_dk, lil, wht = "#2C3E75", "#22315E", "#B7A3D9", "#F7F7FA"
    nb, hem = B.nb, B.waist_y + 30
    body = ('<path d="M %d %d L %d %d" stroke="#d9d9e0" stroke-width="9"/>'
            '<rect x="%d" y="%d" width="30" height="46" rx="7" fill="#d9d9e0" stroke="%s" stroke-width="3"/>'
            '<path d="M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="6"/>'
            '<path d="M 600 %d L 1450 %d" stroke="%s" stroke-width="30"/><path d="M 600 %d L 1450 %d" stroke="%s" stroke-width="12"/>'
            '<rect x="%d" y="%d" width="%d" height="80" fill="%s" stroke="%s" stroke-width="5"/>') % (
        CX, nb + 60, CX, hem, CX - 15, nb + 110, INK,
        CX - 96, nb - 30, CX - 80, nb + 50, CX + 80, nb + 50, CX + 96, nb - 30, CX + 128, nb + 20, CX + 96, nb + 110, CX - 96, nb + 110, CX - 128, nb + 20, navy, INK,
        nb + 230, nb + 230, lil, nb + 270, nb + 270, wht, CX - B.waist_x - 40, hem - 80, 2 * B.waist_x + 80, navy_dk, INK)
    L = {"torso": K.top_layer(B, navy, hem=hem, neck="none", over=body, clip_over=True)}
    stripe = lambda a, b, s: ('<path d="M %d %d L %d %d" stroke="%s" stroke-width="26"/><path d="M %d %d L %d %d" stroke="%s" stroke-width="10"/>'
                              % (a[0] + (1 if s == "l" else -1) * 60, a[1] - 60, b[0] + (1 if s == "l" else -1) * 46, b[1] + 40, lil,
                                 a[0] + (1 if s == "l" else -1) * 34, a[1] - 60, b[0] + (1 if s == "l" else -1) * 22, b[1] + 40, wht))
    L.update(K.arm_layers(B, navy, navy, sleeve_to=1.0, fore_to=1.0, fore_cuff=navy_dk, pattern_fn=stripe))
    L["pelvis"] = K.pelvis_layer(B, navy, fly=False, extra='<path d="M %d %d l -10 80 M %d %d l 10 80" stroke="%s" stroke-width="8" stroke-linecap="round"/>' % (CX - 20, hem + 10, CX + 20, hem + 10, wht))
    L.update(K.leg_layers(B, navy, stripe=lil, cuff=navy_dk))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", lil))
    L.update(with_moustache(K.hair_short_m(B, "short")))
    return L, []


def E2():
    pink = "#F4C4D0"
    cols = ["#E8467C", "#FFC93C", "#FF7A3D", "#2BB3A5", "#7B5CFF"]
    fl = lambda box, n, seed, r0=30, r1=52: scatter(box, n, lambda x, y, r: flower(x, y, r.uniform(r0, r1), r.choice(cols), r.choice(["#FFC93C", "#ffffff", "#E8467C"]), 5, r.uniform(0, 6)), seed)
    L = {"torso": K.jacket_layer(B, pink, pattern=fl((CX - 420, B.nb - 60, CX + 420, B.waist_y + 300), 60, 91), pocket_sq="#FFC93C", buttons=2, button_col="#ffffff")}
    L.update(suit_arms(pink, pattern_fn=lambda a, b, s: fl(limb_box(a, b), 14, 92 if s == "l" else 93, 22, 38)))
    L["pelvis"] = K.pelvis_layer(B, pink)
    L.update(K.leg_layers(B, pink, crease=True))
    L.update(K.shoe_layers(B, "loafer", "#FBF2E2"))
    L.update(with_moustache(K.hair_short_m(B, "short")))
    return L, []


def E3():
    champ, blk, gold = "#E6D3A3", "#1E1B1E", "#D9B65C"
    L = {"torso": K.jacket_layer(B, champ, lapel=blk, lapel_kind="wide", neckwear="bow", pocket_sq=gold, buttons=1, button_col=blk,
                                 pattern=sequins((CX - 420, B.nb - 60, CX + 420, B.waist_y + 300), 140, ["#FFF7DC", "#CDB77F"], 101, 2, 4, 0.7))}
    L.update(suit_arms(champ))
    L["pelvis"] = K.pelvis_layer(B, blk)
    L.update(K.leg_layers(B, blk, flare=1.45, crease=True))                 # retro flared trousers
    L.update(K.shoe_layers(B, "oxford", "#141214"))
    L["jewellery_neck"] = ('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="7" fill="none" stroke-dasharray="10 7"/>'
                           % (CX + 200, B.nb + 330, CX + 230, B.nb + 400, CX + 250, B.nb + 440, CX + 270, B.nb + 480, gold), "")
    L.update(with_moustache(K.hair_short_m(B, "pomp")))
    return L, []


def E4():
    pis, ivory, gold = "#BFD7EE", "#F7F9FC", "#B9C3CF"            # powder blue + silver (E4 colour, both matching)
    butti = lambda box, n, seed: scatter(box, n, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="11" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y, ivory, "#9AA6B4"), seed)
    L = {"torso": K.bandhgala_layer(B, pis, gold, gold, pattern=butti((CX - 420, B.nb - 60, CX + 420, B.waist_y + 340), 80, 111))}
    L.update(K.arm_layers(B, pis, pis, sleeve_to=1.0, fore_to=1.0, fore_cuff=gold, pattern_fn=lambda a, b, s: butti(limb_box(a, b), 16, 112 if s == "l" else 113)))
    L["pelvis"] = K.pelvis_layer(B, ivory)
    L.update(K.leg_layers(B, ivory, r_th=(178, 140), r_sh=(116, 84)))     # jodhpurs: full thigh, slim calf
    L.update(K.shoe_layers(B, (ivory, gold)))
    L["jewellery_neck"] = K.necklace(B, "mala", sc=1.1)
    L.update(with_moustache(K.hair_short_m(B, "neat")))          # a GUEST at the day wedding: no safa (that reads as the groom)
    return L, []


def E5():
    blk, satin, red = "#141214", "#2E2A30", "#A8132B"
    L = {"torso": K.jacket_layer(B, blk, lapel=satin, lapel_kind="peak", neckwear="bow", pocket_sq=red, buttons=1, button_col=satin)}
    L.update(suit_arms(blk))
    L["pelvis"] = K.pelvis_layer(B, blk)
    stripe = lambda a, b, s: '<path d="M %d %d L %d %d" stroke="%s" stroke-width="18"/>' % (a[0] + (1 if s == "l" else -1) * 90, a[1] - 60, b[0] + (1 if s == "l" else -1) * 70, b[1] + 60, satin)
    L.update(K.leg_layers(B, blk, pattern_fn=stripe))
    L.update(K.shoe_layers(B, "oxford", "#0E0D0F"))
    L.update(with_moustache(K.hair_short_m(B, "neat")))
    return L, []


def shirt_over(col, collar=True, pocket=True, placket=True, buttons_col="#ffffff", tucked=True, hem=None):
    """casual shirt details drawn over the torso: spread collar, button placket, chest pocket"""
    nb = B.nb
    hem = hem or (B.waist_y + 10 if tucked else B.waist_y + 140)
    dk = K.darker(col, 0.18)
    out = ['<path d="M %d %d L %d %d L %d %d Z" fill="%s"/>' % (CX - 70, nb - 10, CX, nb + 120, CX + 70, nb - 10, B.skin)]
    if collar:
        out.append('<path d="M %d %d L %d %d L %d %d L %d %d Z M %d %d L %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="6" stroke-linejoin="round"/>'
                   % (CX - 96, nb - 30, CX - 128, nb + 70, CX - 40, nb + 90, CX - 8, nb + 30,
                      CX + 96, nb - 30, CX + 128, nb + 70, CX + 40, nb + 90, CX + 8, nb + 30, K.lighter(col, 0.12), INK))
    if placket:
        out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="6"/>' % (CX + 6, nb + 110, CX + 6, hem, INK))
        for i in range(5):
            y = nb + 150 + i * 120
            if y < hem - 20:
                out.append('<circle cx="%d" cy="%d" r="11" fill="%s" stroke="%s" stroke-width="3"/>' % (CX - 14, y, buttons_col, INK))
    if pocket:
        out.append('<path d="M %d %d L %d %d L %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>'
                   % (CX + 110, nb + 200, CX + 240, nb + 200, CX + 240, nb + 330, CX + 175, nb + 350, CX + 110, nb + 330, col, INK))
    out.append('<path d="M %d %d Q %d %d %d %d M %d %d Q %d %d %d %d" stroke="%s" stroke-width="6" fill="none" opacity="0.5"/>'
               % (CX - 300, nb + 420, CX - 220, nb + 470, CX - 120, nb + 440, CX + 300, nb + 420, CX + 220, nb + 470, CX + 120, nb + 440, dk))
    return "".join(out)


def C1():
    """casual 1: sky-blue oxford shirt, sleeves rolled to the elbow, beige chinos, white canvas sneakers"""
    blue, chino = "#9CC7EA", "#D9C3A0"
    L = {"torso": K.top_layer(B, blue, hem=B.waist_y + 30, neck="none", over=shirt_over(blue))}
    roll = lambda el, wr, s, defs: ""
    L.update(K.arm_layers(B, blue, None, sleeve_to=1.0, cuff=K.darker(blue, 0.1)))
    L["pelvis"] = K.pelvis_layer(B, chino, '<rect x="%d" y="%d" width="%d" height="56" fill="#6B4E2E" stroke="%s" stroke-width="5"/>'
                                 '<rect x="%d" y="%d" width="44" height="40" rx="6" fill="#C9CED8" stroke="%s" stroke-width="4"/>'
                                 % (CX - B.waist_x - 12, B.waist_y - 20, 2 * B.waist_x + 24, INK, CX - 22, B.waist_y - 12, INK))
    L.update(K.leg_layers(B, chino, crease=True))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", "#2C3E75"))
    L.update(with_moustache(K.hair_short_m(B, "short")))
    L["hand_l"] = K.hand_layer(B, "l", bangles=[("#3a3540", 52, 16)])          # watch strap (fabric)
    return L, []


def C2():
    """casual 2: rust-maroon half-sleeve casual shirt (untucked), dark denim, tan vegan-suede loafers"""
    rust, denim = "#A23B3B", "#2F4A7A"
    hem = B.waist_y + 150
    L = {"torso": K.top_layer(B, rust, hem=hem, neck="none", over=shirt_over(rust, pocket=True, tucked=False, hem=hem, buttons_col="#F2E6D8"))}
    L.update(K.arm_layers(B, rust, None, sleeve_to=0.62, cuff=K.darker(rust, 0.15)))
    L["pelvis"] = K.pelvis_layer(B, denim)
    stitch = lambda a, b, s: '<path d="M %d %d L %d %d" stroke="#C9A25A" stroke-width="5" stroke-dasharray="14 10"/>' % (
        a[0] + (1 if s == "l" else -1) * 70, a[1] - 40, b[0] + (1 if s == "l" else -1) * 52, b[1] + 40)
    L.update(K.leg_layers(B, denim, pattern_fn=stitch))
    L.update(K.shoe_layers(B, "loafer", "#B07A4A"))
    L.update(with_moustache(K.hair_short_m(B, "short")))
    L["hand_l"] = K.hand_layer(B, "l", bangles=[("#3a3540", 52, 16)])
    return L, []


def boutonniere():
    """a small red rose on his left lapel (viewer right)"""
    x, y = CX + 100, B.nb + 175
    return ('<path d="M %d %d q 30 40 10 90" stroke="#3F7A3A" stroke-width="10" fill="none" stroke-linecap="round"/>'
            '<path d="M %d %d q 46 -10 52 30 q -40 8 -52 -30 Z" fill="#5FA35A" stroke="%s" stroke-width="4"/>'
            '<circle cx="%d" cy="%d" r="36" fill="#C8102E" stroke="%s" stroke-width="5"/>'
            '<path d="M %d %d q 18 -24 34 -2 q 6 22 -20 26 q -26 -2 -22 -30 q 6 -20 30 -22" stroke="#7E0A1D" stroke-width="5" fill="none"/>'
            % (x, y + 20, x + 8, y + 60, INK, x, y, INK, x - 16, y + 4))


def V1():
    """Valentine date night: wine-red blazer with a rose boutonniere over a black crew tee, black trousers, white
    sneakers with red accents, neat side part"""
    wine, blk = "#7A1028", "#1E1B1E"
    nb = B.nb
    tee = ('<path d="M %d %d L %d %d L %d %d Z" fill="%s"/>' % (CX - 70, nb + 60, CX, nb + 140, CX + 70, nb + 60, blk)
           + '<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="10" fill="none"/>' % (CX - 80, nb - 8, CX - 50, nb + 50, CX + 50, nb + 50, CX + 80, nb - 8, "#3a3540"))
    jk, d = K.jacket_layer(B, wine, lapel=K.darker(wine, 0.12), shirt=blk, buttons=1, button_col="#E8B64C")
    L = {"torso": (jk + tee + boutonniere(), d)}
    L.update(K.arm_layers(B, wine, wine, sleeve_to=1.0, fore_to=0.93, fore_cuff=K.darker(wine, 0.15)))
    L["pelvis"] = K.pelvis_layer(B, blk)
    L.update(K.leg_layers(B, blk, crease=True))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", "#C8102E"))
    L.update(with_moustache(K.hair_short_m(B, "neat")))
    L["hand_l"] = K.hand_layer(B, "l", bangles=[("#3a3540", 52, 16)])
    return L, []


def V2():
    """Valentine day look, matching hers: blush-pink crew sweatshirt with a red heart, cream chinos, white sneakers
    with pink accents"""
    pink, pink_dk, cream, red = "#F6B3C8", "#E48DA8", "#EFE6D8", "#E0284F"
    hem = B.waist_y + 130
    band = '<rect x="%d" y="%d" width="%d" height="70" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - B.waist_x - 60, hem - 70, 2 * B.waist_x + 120, pink_dk, INK)
    rib = "".join('<path d="M %d %d L %d %d" stroke="%s" stroke-width="4" opacity="0.5"/>' % (x, hem - 66, x, hem - 4, K.darker(pink_dk, 0.2))
                  for x in range(CX - B.waist_x - 50, CX + B.waist_x + 60, 26))
    L = {"torso": K.top_layer(B, pink, hem=hem, neck="round", neck_trim=pink_dk, over=K.heart(CX, B.nb + 330, 110, red, 6) + band + rib)}
    L.update(K.arm_layers(B, pink, pink, sleeve_to=1.0, fore_to=0.92, fore_cuff=pink_dk))
    L["pelvis"] = K.pelvis_layer(B, cream)
    L.update(K.leg_layers(B, cream, crease=True))
    L.update(K.shoe_layers(B, "sneaker", "#FFFFFF", "#F28DB2"))
    L.update(with_moustache(K.hair_short_m(B, "short")))
    L["hand_l"] = K.hand_layer(B, "l", bangles=[("#3a3540", 52, 16)])
    return L, []


EVENTS = (("E1", E1), ("E2", E2), ("E3", E3), ("E4", E4), ("E5", E5), ("C1", C1), ("C2", C2), ("V1", V1), ("V2", V2))


def main(only=None):
    if not only:
        for sub in ("base", "outfits", "build"):
            shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "joints.json"), "w") as f:
            json.dump(dict(B.joints_json(), source="art/chibi/abhishek.py"), f, indent=2)
        K.save(base(), os.path.join(OUT, "base"))
        print("abhishek base")
    for name, fn in EVENTS:
        if only and name not in only:
            continue
        layers, hide = fn()
        folder = os.path.join(OUT, "outfits", name)
        shutil.rmtree(folder, ignore_errors=True)
        K.save(layers, folder)
        with open(os.path.join(folder, "outfit.json"), "w") as f:
            json.dump({"outfit": name, "hide": hide}, f, indent=2)
        print("abhishek", name, len(layers), "layers")


if __name__ == "__main__":
    main(sys.argv[1:])
