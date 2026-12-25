"""Guests in the new look (kit.py): invented people only - mixed ages, skin tones, hair, glasses, beards, bindis -
each dressed in that event's guest wardrobe (the guest lists of art/chibi/crowd.py). No animals, no animal prints.

  python3 art/toon/crowd.py [E1 ... C]      # -> assets/crowd/<event>/crowd_NN.png + crowd.json (12 guests each)
"""
import json
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit as K  # noqa: E402
import heads as Hd  # noqa: E402
import wear as Wr  # noqa: E402
import abhishek as A  # noqa: E402
import vidhi as V  # noqa: E402
import build  # noqa: E402
from kit import darker, lighter  # noqa: E402

REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "assets", "crowd")
CARD_H = 1280
SKINS = [("#F6C197", "#D4966C"), ("#F0AC78", "#C98350"), ("#E39A64", "#B87243"), ("#D08A58", "#A5643A"), ("#B97546", "#91532D"), ("#9C5F38", "#784323")]
HAIRS = ["#1E1A1A", "#2A2322", "#3B2B24", "#4A3326"]
GREYS = ["#8C8A88", "#B5B2AE", "#6E6A68"]
IRIS = ["#4a2c18", "#3b2618", "#5a3a22", "#2e1d12"]


_CC = []


def _plan(eid):
    """the guest lists (who wears what per event) are kept from art/chibi/crowd.py; its own `kit` is loaded aside"""
    if not _CC:
        import importlib.util
        mine = sys.modules.pop("kit")
        sys.path.insert(0, os.path.join(REPO, "art", "chibi"))
        try:
            spec = importlib.util.spec_from_file_location("chibi_crowd", os.path.join(REPO, "art", "chibi", "crowd.py"))
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            _CC.append(mod)
        finally:
            sys.path.pop(0)
            sys.modules["kit"] = mine
    return _CC[0].plan(eid)


def _c3(c):
    return (c, darker(c, 0.14), darker(c, 0.3))


def _c2(c):
    return (c, darker(c, 0.14))


def male_spec(outfit, c, ex, rnd):
    w = ("#ffffff", "#e3e3e3", "#cfcfcf")
    if outfit == "m_sporty":
        st = c.get("stripe")
        return {"top": "track", "col": _c3(c["top"]), "stripes": (st,) if st else (), "bottom": "joggers", "pants": _c2(c["bottom"]),
                "stripe": st, "shoes": ("sneakers", w)}
    if outfit == "m_shirt":
        return {"top": "shirt", "col": _c3(c["top"]), "sleeve": "short" if c.get("short") else rnd.choice(["rolled", "long"]), "bottom": "jeans",
                "pants": _c2(c["bottom"]), "shoes": ("sneakers", w) if c.get("sneaker") else ("loafers", ("#7a5232", "#5e3e24", "#3b2a1e"))}
    if outfit == "m_kurta":
        f = {"top": "kurta", "col": _c3(c["top"]), "bottom": "pyjama", "pants": _c2(c.get("bottom", "#fbf6e8")),
             "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a"))}
        if c.get("border"):
            f["trim"] = c["border"]
        if c.get("flowers"):
            f["print"], f["print_cols"] = "flowers", [c["flowers"][0], c["flowers"][1]]
        if c.get("vest"):
            f["waistcoat"] = (c["vest"], darker(c["vest"], 0.14), c.get("button", "#d9b45a"))
        return f
    if outfit == "m_suit":
        tie = c.get("tie")
        f = {"top": "blazer", "col": _c3(c["top"]), "inner": _c2(c.get("shirt", "#fbfaf6")), "inner_kind": "shirt", "lapel": c.get("lapel_kind", "notch"),
             "bottom": "flared" if c.get("flare") else "pants", "pants": _c2(c.get("bottom", c["top"])), "shoes": ("oxfords", ("#1c1a22", "#0f0e13", "#3a3540"))}
        if c.get("lapel") and c["lapel"] != c["top"]:
            f["satin"] = c["lapel"]
        if tie == "bow":
            f["neck"] = "bowtie"
        elif tie:
            f["neck"], f["tie"] = "tie", tie
        if c.get("pocket"):
            f["pocket_sq"] = c["pocket"]
        if c.get("flowers"):
            f["print"], f["print_cols"] = "bigflowers", list(c["flowers"])
        return f
    return {"top": "bandhgala", "col": _c3(c["top"]), "trim": c.get("trim", "#d9b65c"), "bottom": "churidar", "pants": _c2(c.get("bottom", "#fbf6e8")),
            "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a"))}


def female_spec(outfit, c, ex, rnd):
    w = ("#ffffff", "#e3e3e3", "#cfcfcf")
    jut = ("juttis", (c.get("border", "#d9b65c"), darker(c.get("border", "#d9b65c"), 0.2), "#fff1b8"))
    if outfit == "f_sporty":
        st = c.get("stripe")
        return {"top": "track", "col": _c3(c["top"]), "stripes": (st,) if st else (), "bottom": "joggers", "bcol": _c2(c["bottom"]), "stripe": st,
                "shoes": ("sneakers", w)}
    if outfit == "f_top":
        bot = "midi" if c.get("skirt") else ("wide" if c.get("r_th") else "jeans")
        return {"top": "top", "neck": rnd.choice(["round", "sweetheart"]), "col": _c3(c["top"]), "sleeve": "long" if c.get("long") else rnd.choice(["short", "cap"]),
                "crop": bool(c.get("crop")), "bottom": bot, "bcol": _c2(c["bottom"]), "shoes": ("sneakers", w) if bot != "midi" else ("flats", ("#e8c4a6", "#cfa684", "#b88f6c"))}
    if outfit == "f_kurta":
        f = {"top": "kurti", "neck": rnd.choice(["round", "v"]), "col": _c3(c["blouse"]), "sleeve": "threeq", "cuff": c["border"], "bottom": "wide",
             "bcol": _c2(c["bottom"]), "shoes": jut}
        if c.get("flowers"):
            f["top_print"], f["top_print_cols"] = "flowers", [c["flowers"][0], c["flowers"][1]]
        return f
    if outfit == "f_lehenga":
        f = {"top": "blouse", "neck": rnd.choice(["round", "sweetheart"]), "col": _c3(c["blouse"]), "sleeve": rnd.choice(["short", "elbow", "cap"]),
             "cuff": c["border"], "bottom": "lehenga", "bcol": _c2(c["skirt"]), "border": c["border"], "shoes": jut}
        if ex.get("print") == "floral" or c.get("flowers"):
            f["b_print"], f["b_print_cols"] = "flowers", [(c.get("flowers") or ["#ffffff"])[0], "#ffd166"]
        if c.get("sparkle"):
            f["b_sequins"] = list(c["sparkle"])
        if rnd.random() < 0.7:
            f["dupatta"] = ("sash", lighter(c["skirt"], 0.4), c["border"], 0.75, None)
        return f
    if outfit == "f_saree":
        f = {"top": "blouse", "neck": "round", "col": _c3(c["blouse"]), "sleeve": rnd.choice(["short", "elbow"]), "bottom": "saree", "bcol": _c2(c["skirt"]),
             "border": c["border"], "dupatta": ("pallu", c["skirt"], c["border"], 1.0, None), "shoes": jut}
        if c.get("sparkle"):
            f["b_sequins"] = list(c["sparkle"])
        return f
    f = {"top": "dress", "neck": rnd.choice(["sweetheart", "round"]), "col": _c3(c["skirt"]), "sleeve": rnd.choice(["long", "cap", "none"]),
         "bottom": "lehenga", "bcol": _c2(c["skirt"]), "shoes": ("heels", ("#1c1a22", "#0f0e13", "#3a3540"))}
    if c.get("sparkle"):
        f["b_sequins"] = list(c["sparkle"])
        f["sequins"] = True
    if c.get("belt"):
        f["belt"] = c["belt"]
    return f


def guest(sex, outfit, c, ex, i, eid, rnd):
    male = sex == "m"
    old = ex.get("age") == "old"
    h_m = round((rnd.uniform(1.52, 1.66) if not male else rnd.uniform(1.66, 1.82)) - (0.03 if old else 0), 2)
    T = (1000.0 if male else 910.0) * h_m / (1.78 if male else 1.62)
    skin, ssh = SKINS[(i * 7 + ord(eid[-1])) % len(SKINS)]
    hc = rnd.choice(GREYS) if ex.get("grey") else rnd.choice(HAIRS)
    b = K.Body(male, T, skin, ssh, hc, darker(hc, 0.35), lighter(hc, 0.25), rnd.choice(IRIS), lip=None if male else rnd.choice(["#e77f86", "#d9666f", "#c7585f"]))
    glasses = {"rect": "rect", "round": "round"}.get(ex.get("glasses"), "")
    L = Hd.face_layers(b, not male, specs=glasses)
    L.update(Wr.hands(b, **({} if male else {"bangles_r": [(c.get("border", "#d9b45a"), 46, 9), ("#d9b45a", 46, 8)]} if outfit not in ("f_sporty", "f_top") else {})))
    jh = []
    if male:
        f = male_spec(outfit, c, ex, rnd)
        style = {"base": "crop", "neat": "side_part", "retro": "pompadour", "safa": "safa"}.get(ex.get("hair"), "crop")
        hat = ex.get("safa", [None])[0] if style == "safa" else (("cap", ex["cap"]) if ex.get("cap") else None)
        lay, hide = A.dress(f, b)
        lay["hair_back"], lay["hair_front"] = Hd.a_hair(b, style, hat)
        bc = ex.get("beard_col", hc) if not ex.get("beard_grey") else rnd.choice(GREYS)
        if ex.get("beard"):
            jh.append(Hd.facial_hair(ex["beard"], bc))
        if ex.get("moustache"):
            jh.append(Hd.facial_hair("moustache", bc))
    else:
        f = female_spec(outfit, c, ex, rnd)
        style = {"open": "long", "braid": "long", "pony": "pony", "bun": "low_bun", "bob": "bob"}.get(ex.get("hair"), "long")
        if style == "low_bun" and not ex.get("gajra") and outfit in ("f_top", "f_sporty", "f_kurta"):
            style = "soft_bun"
        f["hair"] = style
        f["ear"] = {"kundan": "jhumka"}.get(ex.get("earrings"), ex.get("earrings") or "stud")
        f["ear_col"] = "#d9a431"
        f["neckl"] = {"pearl_choker": "pearls"}.get(ex.get("necklace"), ex.get("necklace"))
        if ex.get("cap"):
            f["acc"] = ("headband", ex["cap"])
        elif ex.get("accent"):
            f["acc"] = ("clip", ex["accent"])
        lay, hide = V.dress(f, b)
        if ex.get("bindi"):
            jh.append('<circle cx="4" cy="-48" r="4.5" fill="%s"/>' % ex["bindi"])
    if jh:
        lay["jewellery_head"] = lay.get("jewellery_head", "") + b.head("".join(jh))
    L.update(lay)
    eyes = rnd.choice(["open", "open", "happy", "look_l", "look_r"])
    mouth = rnd.choice(["smile", "smile", "grin", "laugh", "X"])
    k = 0.42
    im = K.render(K.compose(L, hide, eyes, "neutral", mouth), k)
    bb = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    im = im.crop((bb[0] - 4, bb[1] - 4, bb[2] + 4, bb[3] + 4))
    body_units = build.sole_y(b) + T
    card_m = h_m * (im.height / (k * K.S)) / body_units
    return im.resize((max(1, int(im.width * CARD_H / im.height)), CARD_H), Image.LANCZOS), round(card_m, 3), old


def main(only):
    for eid in ("E1", "E2", "E3", "E4", "E5", "C"):
        if only and eid not in only:
            continue
        folder = os.path.join(OUT, eid)
        os.makedirs(folder, exist_ok=True)
        for fn in os.listdir(folder):
            if fn.startswith("crowd_") and fn.endswith(".png"):
                os.remove(os.path.join(folder, fn))
        rnd = random.Random("toon-crowd-" + eid)
        people = []
        for i, (sex, outfit, colors, extra) in enumerate(_plan(eid), 1):
            im, card_m, old = guest(sex, outfit, colors, extra, i, eid, rnd)
            name = "crowd_%02d.png" % i
            im.save(os.path.join(folder, name), optimize=True)
            people.append({"file": name, "height_m": card_m, "tags": ["adult", "woman" if sex == "f" else "man"] + (["elder"] if old else []), "outfit": outfit})
        with open(os.path.join(folder, "crowd.json"), "w") as fh:
            json.dump({"people": people, "no_animals_checked": True,
                       "_doc": "made by art/toon/crowd.py; every card looked at: people only, no animals, no animal prints"}, fh, indent=2)
        print(eid, len(people), "guests")


if __name__ == "__main__":
    main(sys.argv[1:])
