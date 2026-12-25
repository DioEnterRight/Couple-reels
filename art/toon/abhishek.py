"""Abhishek, copied from the owner's character sheet (reference/couple.png, 26 Dec 2026): fictional, 1.78 m, warm-brown
skin, dark rounded rectangular glasses, big swept wavy quiff, easy closed smile, a leather-strap watch on his left
wrist. C1 is the sheet's outfit; hair styling and clothes change per look, face and body never do.

  python3 art/toon/abhishek.py [LOOK ...]     # -> assets/characters/abhishek/{joints.json, base/, outfits/<look>/}
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
import heads as Hd  # noqa: E402
import wear as Wr  # noqa: E402
from kit import INK, P, circ, d_, darker, flower, heart, line, part, pattern, poly, lerp  # noqa: E402

B = K.Body(True, 1000.0, "#e79961", "#b86c3e", "#1b191a", "#0d0b0c", "#443d3f", "#6b3d22")

# top: shirt | tee | sweatshirt | sweater | jersey | blazer | kurta | bandhgala | puffer | track     (colours: fill, shade, dark)
LOOKS = {
    "C1": {"top": "shirt", "col": ("#a1cbf0", "#769fca", "#537292"), "sleeve": "rolled", "bottom": "pants", "pants": ("#e9bd87", "#bb935f"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"))},
    "C2": {"top": "shirt", "col": ("#933330", "#74231f", "#5e1b18"), "sleeve": "short", "bottom": "jeans", "pants": ("#33446a", "#26334f"),
           "shoes": ("loafers", ("#b88a5e", "#946a44", "#7a5434"))},
    # new casual looks (owner, 12 Dec 2026: "add new outfits") - the date-life reels rotate C1-C7
    "C3": {"top": "shirt", "col": ("#5f86bd", "#4a6fa3", "#3a5882"), "sleeve": "rolled", "bottom": "jeans", "pants": ("#26252b", "#1a191e"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#5f86bd")},
    "C4": {"top": "kurta", "col": ("#7d8a4e", "#66723e", "#4f5a2f"), "bottom": "jeans", "pants": ("#3b4f78", "#2c3c5d"),
           "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a")), "hair": "side_part"},
    "C5": {"top": "shirt", "col": ("#1f1d22", "#141316", "#3a3740"), "sleeve": "long", "bottom": "pants", "pants": ("#8a8d94", "#72757c"),
           "shoes": ("loafers", ("#1c1a22", "#0f0e13", "#3a3540")), "hair": "side_part"},
    "C6": {"top": "sweater", "col": ("#8e9299", "#767a81", "#5e6269"), "bottom": "jeans", "pants": ("#2c3a5c", "#1f2a44"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#7a2236")},
    "C7": {"top": "tee", "col": ("#a8e0c8", "#8ccab0", "#6fb094"), "bottom": "pants", "pants": ("#f4f1ea", "#dedad0"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#a8e0c8")},
    "V1": {"top": "blazer", "col": ("#7c1d2f", "#5e1222", "#4a0d1a"), "inner": ("#1f1c22", "#121014"), "inner_kind": "tee", "lapel": "notch",
           "boutonniere": True, "bottom": "pants", "pants": ("#222027", "#15131a"), "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#d42a44"),
           "hair": "side_part"},
    "V2": {"top": "sweatshirt", "col": ("#f4b6c2", "#e098a8", "#c97f92"), "motif": "heart", "bottom": "pants", "pants": ("#efe4cf", "#d8cab0"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#f08aa4")},
    "X1": {"top": "sweater", "col": ("#2f7d4f", "#23623d", "#184a2d"), "motif": "tree", "bottom": "jeans", "pants": ("#2c3a5c", "#1f2a44"),
           "shoes": ("sneakers", ("#d42a44", "#b01c34", "#ffffff"), "#ffffff"), "hat": "santa"},
    "N1": {"top": "blazer", "col": ("#1c1a22", "#0f0e13", "#08070a"), "inner": ("#fbfaf6", "#e4e0d8"), "inner_kind": "shirt", "neck": "bowtie",
           "lapel": "peak", "satin": "#34313c", "velvet": True, "bottom": "pants", "pants": ("#1c1a22", "#0f0e13"),
           "shoes": ("oxfords", ("#1c1a22", "#0f0e13", "#3a3540"))},
    "F1": {"top": "kurta", "col": ("#f6b21b", "#dd9a0f", "#b87c06"), "trim": "#f26b1d", "bottom": "churidar", "pants": ("#f7f4ee", "#e0dbd0"),
           "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a"))},
    "R1": {"top": "kurta", "col": ("#f7f5f0", "#e2ddd3", "#c9c2b4"), "bottom": "pyjama", "pants": ("#f7f5f0", "#e2ddd3"),
           "stole": ("#ff9933", "#ffffff", "#138808"), "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a"))},
    "H1": {"top": "kurta", "col": ("#f9f8f4", "#e4e0d6", "#c9c2b4"), "splats": True, "bottom": "pyjama", "pants": ("#f9f8f4", "#e4e0d6"),
           "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a")), "gulal": True},
    "D1": {"top": "kurta", "col": ("#f3eee2", "#dcd5c4", "#c2b9a6"), "pathani": True, "waistcoat": ("#a8dcc5", "#86c3a8", "#d9b45a"), "bottom": "pyjama",
           "pants": ("#f9f7f2", "#e4e0d6"), "shoes": ("juttis", ("#c99a6a", "#a37c4a", "#e0b64a"))},
    "W1": {"top": "puffer", "col": ("#24345e", "#1a2748", "#121c36"), "zip": "#ff7a1a", "bottom": "cargo", "pants": ("#6b7340", "#545a30"),
           "shoes": ("hiking", ("#7a5232", "#5e3e24", "#3b2a1e"), "#e8d7b8"), "hat": "#e0a526"},
    "B1": {"top": "shirt", "col": ("#2ec4c6", "#1fa6a8", "#178486"), "print": "hibiscus", "sleeve": "short", "bottom": "pants", "pants": ("#eadcc3", "#d4c3a5"),
           "shoes": ("sandals", ("#b88a5e", "#946a44", "#7a5434"))},
    "O1": {"top": "shirt", "col": ("#cfe3f7", "#aecbe8", "#8db0d6"), "sleeve": "long", "tucked": True, "neck": "tie", "tie": "#1f2f5c", "bottom": "pants",
           "pants": ("#3a3d44", "#2b2d33"), "belt": "#1c1a1e", "shoes": ("oxfords", ("#1c1a22", "#0f0e13", "#3a3540")), "lanyard": "#2e6b8a"},
    "S1": {"top": "jersey", "col": ("#2756c5", "#1c43a0", "#143383"), "panel": "#ff8a2a", "number": "10", "bottom": "joggers", "pants": ("#1f2c55", "#16203f"),
           "stripe": "#ffffff", "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#ff8a2a")},
    "E1": {"top": "track", "col": ("#24345e", "#1a2748", "#121c36"), "stripes": ("#b7a3d9", "#ffffff"), "bottom": "joggers", "pants": ("#24345e", "#1a2748"),
           "stripe": "#b7a3d9", "stripe2": "#ffffff", "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#b7a3d9")},
    "E2": {"top": "blazer", "col": ("#f6b8c8", "#e29aae", "#c97f95"), "print": "bigflowers", "print_cols": ["#ff7aa2", "#ffd166", "#2bb3a5", "#ff9f1c", "#ffffff"],
           "inner": ("#fbfaf6", "#e4e0d8"), "inner_kind": "open", "lapel": "notch", "pocket_sq": "#ffd23f", "bottom": "pants", "pants": ("#f6b8c8", "#e29aae"),
           "shoes": ("loafers", ("#efe2c6", "#d6c6a2", "#b8a47c"))},
    "E3": {"top": "blazer", "col": ("#e3cf9a", "#c9b27a", "#a8925c"), "inner": ("#fbfaf6", "#e4e0d8"), "inner_kind": "shirt", "neck": "bowtie", "lapel": "wide",
           "satin": "#1a181c", "pocket_sq": "#e0b64a", "chain": True, "bottom": "flared", "pants": ("#1c1a22", "#0f0e13"),
           "shoes": ("oxfords", ("#1c1a22", "#0f0e13", "#3a3540")), "hair": "pompadour"},
    "E4": {"top": "bandhgala", "col": ("#a9c8e8", "#8db0d6", "#6f93bb"), "trim": "#c9ced8", "buttis": "#fbf6ea", "bottom": "jodhpurs", "pants": ("#f3eee2", "#dcd5c4"),
           "shoes": ("mojaris", ("#f3eee2", "#d8d2c4", "#b8bcc6")), "mala": True, "hair": "safa", "hat": "#a9c8e8"},
    "E5": {"top": "blazer", "col": ("#1a181d", "#0e0d10", "#08070a"), "inner": ("#fbfaf6", "#e4e0d8"), "inner_kind": "shirt", "neck": "bowtie", "lapel": "peak",
           "satin": "#2e2b33", "pocket_sq": "#d42a44", "bottom": "pants", "pants": ("#1a181d", "#0e0d10"), "stripe": "#2e2b33",
           "shoes": ("oxfords", ("#1c1a22", "#0f0e13", "#3a3540")), "hair": "side_part"},
}


def torso(f, b=None):
    b = b or B
    j, u = b.j, b.u
    w = u * 1.38                                  # widths at the collar
    nx, ny = j["neck"]
    rx, ry = j["root"]
    col, sh, dk = f["col"]
    ink = K.ink_of(col)
    kind = f["top"]
    o = [Wr.neck(b)]
    box = (rx - 14 * u, ny - 3 * u, rx + 14 * u, ry + 20 * u)
    if kind in ("shirt", "tee", "sweatshirt", "sweater", "jersey", "track"):
        hem_off = {"shirt": 1.9, "tee": 2.2, "sweatshirt": 2.0, "sweater": 2.0, "jersey": 2.0, "track": 1.6}[kind]
        if f.get("tucked"):
            hem_off = -7.4
        body, hem = Wr.m_body(b, hem_off, puff=0.25 if kind in ("sweater", "sweatshirt", "track") else 0.0,
                               tail=48 if kind == "shirt" and not f.get("tucked") else 0)
        o.append(part([body], col, None) + Wr.body_folds(b, body, sh, kind in ("sweater", "sweatshirt")))
        if f.get("print"):
            o.append(pattern([body], f["print"], 5.2 * u, box, f.get("print_cols", ["#ffffff", "#ffd166"]), 3))
        if kind == "shirt":
            bot = b.py(hem)
            o.append(Wr.shirt_collar(b, col, sh, closed=f.get("neck") == "tie"))
            o.append(b.ln("M276 %d Q273 372 273.5 390 L275 %.1f" % (346 if f.get("neck") == "tie" else 362, bot - 1), ink, 4))
            ys = [y for y in (380, 464, 548, 631, 714) if y < bot - 20]
            for y in ys:
                x_, y_ = b.q(286.5, y)
                o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#fbfaf8" stroke="%s" stroke-width="%.2f"/>' % (x_, y_, 5 * b.px, ink, 2.6 * b.px))
            if f.get("neck") == "tie":
                o.append(Wr.neckwear(b, "tie", f["tie"]))
        elif kind == "tee":
            o.append(line("M %s Q %s %s" % (P(nx - 1.9 * w, ny - 0.5 * u), P(nx, ny + 1.4 * u), P(nx + 1.9 * w, ny - 0.5 * u)), dk, 0.5 * u))
        elif kind in ("sweatshirt", "sweater"):
            o.append(Wr.knit_rib([body], box, hem - 2.2 * u, 2.6 * u, dk if kind == "sweater" else sh))
            o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 2.1 * w, ny - 0.8 * u), P(nx, ny + 1.0 * u), P(nx + 2.1 * w, ny - 0.8 * u),
                                                             P(nx + 2.3 * w, ny + 0.4 * u), P(nx, ny + 2.4 * u), P(nx - 2.3 * w, ny + 0.4 * u)))], dk if kind == "sweater" else sh, None, 3))
            if f.get("motif") == "heart":
                o.append(heart(rx + 0.2 * u, ny + 10 * u, 3.4 * u, "#d42a44", 3.5))
            elif f.get("motif") == "tree":
                o.append(Wr.stripes_h([body], box, [ny + 4.6 * u, ny + 6.8 * u], ["#d42a44", "#d42a44"], 1.0 * u))
                o.append(Wr.zigzag([body], box, ny + 5.4 * u, 0.9 * u, "#ffffff", 18, 0.35 * u))
                o.append(part([poly([(rx, ny + 9.6 * u), (rx + 3 * u, ny + 15 * u), (rx - 3 * u, ny + 15 * u)])], "#d42a44", None, 3))
                o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#7a4a2a" stroke="%s" stroke-width="2.5"/>' % (rx - 0.5 * u, ny + 15 * u, u, 1.3 * u, INK))
                o.append('<path d="M %.1f %.1f l 0.6 1.4 l 1.5 0.1 l -1.2 1 l 0.4 1.5 l -1.3 -0.8 l -1.3 0.8 l 0.4 -1.5 l -1.2 -1 l 1.5 -0.1 z" fill="#ffd23f" '
                         'transform="translate(%.1f %.1f) scale(%.2f) translate(%.1f %.1f)"/>' % (0, 0, rx, ny + 8.8 * u, u * 0.7, 0, -1.4))
        elif kind == "jersey":
            o.append(K.clipped([body], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (
                rx + 4.6 * u, ny, 4 * u, 40 * u, f["panel"], rx - 8.6 * u, ny, 4 * u, 40 * u, f["panel"])))
            o.append(part([d_("M %s Q %s %s Q %s %s Z" % (P(nx - 2.2 * w, ny - 0.8 * u), P(nx, ny + 2.6 * u), P(nx + 2.2 * w, ny - 0.8 * u),
                                                       P(nx, ny + 1.2 * u), P(nx - 2.2 * w, ny - 0.8 * u)))], f["panel"], None, 3))
            o.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-family="Poppins, sans-serif" font-weight="bold" font-size="%.1f" fill="#ffffff" '
                     'stroke="%s" stroke-width="2">%s</text>' % (nx, ny + 11 * u, 6 * u, f["panel"], f["number"]))
        elif kind == "track":
            o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 2.4 * w, ny - 1.3 * u), P(nx, ny - 0.3 * u), P(nx + 2.4 * w, ny - 1.3 * u),
                                                             P(nx + 2.6 * w, ny + 0.6 * u), P(nx, ny + 1.4 * u), P(nx - 2.6 * w, ny + 0.6 * u)))], col, sh, 3, 0.2 * u))
            o.append(line("M %s L %s" % (P(nx, ny + 1.2 * u), P(rx, hem + 0.4 * u)), "#d8d8e0", 0.35 * u) + line("M %s L %s" % (P(nx, ny + 1.2 * u), P(rx, hem + 0.4 * u)), INK, 1.6))
            o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="#d8d8e0" stroke="%s" stroke-width="2"/>' % (nx - 0.4 * u, ny + 1.6 * u, 0.8 * u, 1.5 * u, INK))
            o.append(Wr.knit_rib([body], box, hem - 1.6 * u, 2.2 * u, dk))
    elif kind == "blazer":
        body, hem = Wr.m_body(b, 1.6)
        o.append(part([body], col, None) + Wr.body_folds(b, body, sh))
        if f.get("velvet"):
            o.append(K.clipped([body], '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#ffffff" opacity="0.07"/>' % (rx - 3 * u, ny + 8 * u, 4 * u, 8 * u)))
        if f.get("print"):
            o.append(pattern([body], f["print"], 5.6 * u, box, f["print_cols"], 4))
        inner, inner_sh = f["inner"]
        ik = f.get("inner_kind")
        o.append(Wr.lapels(b, darker(col, 0.06), f.get("lapel", "notch"), satin=f.get("satin"), inner=inner, inner_sh=inner_sh,
                           collar_shirt=ik in ("shirt", "open")))
        if ik == "open":
            o.append('<path d="M %s L %s L %s Z" fill="%s"/>' % (P(nx - 1.45 * w, ny - 0.75 * u), P(nx + 1.45 * w, ny - 0.75 * u), P(nx, ny + 1.5 * u), b.skin))
        elif ik == "tee":
            o.append(line("M %s Q %s %s" % (P(nx - 1.9 * w, ny - 0.4 * u), P(nx, ny + 1.3 * u), P(nx + 1.9 * w, ny - 0.4 * u)), darker(inner, 0.4) if inner != "#1f1c22" else "#3a3540", 0.4 * u))
        if f.get("neck"):
            o.append(Wr.neckwear(b, f["neck"], f.get("tie", "#15131a")))
        o.append(Wr.buttons([(rx - 2.0 * u, ry - 6 * u), (rx - 2.0 * u, ry - 3 * u)], 0.42 * u, "#2b2420" if col != "#1c1a22" else "#34313c"))
        o.append(line("M %s L %s" % (P(rx + 3 * u, ry - 3 * u), P(rx + 6 * u, ry - 3 * u)), dk, 3.5))
        o.append(line("M %s L %s" % (P(rx - 7.6 * u, ny + 7.4 * u), P(rx - 4.4 * u, ny + 7.2 * u)), dk, 3))
        if f.get("pocket_sq"):
            o.append(part([poly([(rx - 7.2 * u, ny + 7.3 * u), (rx - 6.4 * u, ny + 6.0 * u), (rx - 5.6 * u, ny + 6.6 * u), (rx - 4.8 * u, ny + 5.9 * u), (rx - 4.6 * u, ny + 7.2 * u)])],
                          f["pocket_sq"], None, 2.5))
        if f.get("boutonniere"):
            o.append(flower(nx + 5 * u, ny + 4.4 * u, 1.1 * u, "#d42a44", "#8e1424", 5, 0.3, 1.2))
        if f.get("chain"):
            o.append(line("M %s Q %s %s" % (P(rx - 2.0 * u, ry - 3 * u), P(rx - 4 * u, ry - 0.4 * u), P(rx - 6.4 * u, ry - 3.2 * u)), "#e0b64a", 0.3 * u))
    elif kind in ("kurta", "bandhgala"):
        long_ = 17.0 if kind == "kurta" else 10.5
        body, hem = Wr.m_body(b, long_, flare=1.4 if kind == "kurta" else 0.6)
        o.append(part([body], col, None) + Wr.body_folds(b, body, sh))
        if f.get("splats"):
            o.append(pattern([body], "splats", 4.4 * u, box, ["#ff3e8a", "#ffd23f", "#2ec4b6", "#3a86ff", "#8338ec", "#fb5607"], 9))
        if f.get("buttis"):
            o.append(pattern([body], "buttis", 3.2 * u, box, [f["buttis"]], 2))
        if f.get("print"):
            o.append(pattern([body], f["print"], 4.4 * u, box, f["print_cols"], 5))
        if kind == "kurta":
            pl = f.get("trim", dk)
            if f.get("pathani"):
                o.append(Wr.mandarin(b, col))
            o.append(part([poly([(nx - 0.8 * u, ny + 0.4 * u), (nx + 0.8 * u, ny + 0.4 * u), (nx + 0.8 * u, ny + 9 * u), (nx - 0.8 * u, ny + 9 * u)])],
                          pl if f.get("trim") else col, None, 2.5))
            o.append(Wr.buttons([(nx, ny + (2 + 2.2 * i) * u) for i in range(4)], 0.3 * u, "#f4efe6" if not f.get("trim") else "#fff3c4"))
            if f.get("trim"):
                o.append(K.clipped([body], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (rx - 12 * u, hem - 1.6 * u, 24 * u, 3 * u, f["trim"])))
            for sx in (-1, 1):
                o.append(line("M %s L %s" % (P(rx + sx * 8.6 * u, hem - 0.8 * u), P(rx + sx * 8.2 * u, hem - 6 * u)), dk, 3))
        else:
            o.append(Wr.mandarin(b, col, f.get("trim")))
            o.append(line("M %s L %s" % (P(nx, ny + 1 * u), P(rx, hem)), dk, 3))
            o.append(Wr.buttons([(nx + 0.8 * u, ny + (1.8 + 2.4 * i) * u) for i in range(7)], 0.34 * u, f.get("trim", "#ddd")))
            o.append(K.clipped([body], line("M %s L %s" % (P(rx - 12 * u, hem - 1 * u), P(rx + 12 * u, hem - 1 * u)), f.get("trim", dk), 0.4 * u)))
        if f.get("waistcoat"):
            wc, wsh, wt = f["waistcoat"]
            wb, wh = Wr.m_body(b, 1.0)
            vee = K.path_of([("M", [(nx - 2.1 * w, ny - 0.4 * u)]), ("L", [(nx, ny + 7 * u)]), ("L", [(nx + 2.1 * w, ny - 0.4 * u)]), ("L", [(nx + 9 * u, ny - 2 * u)]),
                             ("L", [(nx + 9 * u, wh + 4 * u)]), ("L", [(nx - 9 * u, wh + 4 * u)]), ("L", [(nx - 9 * u, ny - 2 * u)])])
            wbody = K.clipped([vee], part([wb], wc, wsh, cs=1.0 * u))
            o.append(wbody + K.clipped([vee], K.clipped([wb], pattern([wb], "buttis", 2.8 * u, box, [wt], 4))))
            o.append(line("M %s L %s L %s" % (P(nx - 2.1 * w, ny - 0.4 * u), P(nx, ny + 7 * u), P(nx + 2.1 * w, ny - 0.4 * u)), INK, 3))
            o.append(line("M %s L %s" % (P(nx, ny + 7 * u), P(rx, wh)), wsh, 3) + Wr.buttons([(nx + 0.6 * u, ny + (8.4 + 2.3 * i) * u) for i in range(4)], 0.3 * u, wt))
            o.append(Wr.mandarin(b, f["col"][0]))
    elif kind == "puffer":
        body, hem = Wr.m_body(b, 3.0, puff=1.0)
        o.append(part([body], col, None) + Wr.body_folds(b, body, sh))
        o.append(Wr.quilt([body], box, 3.4 * u, dk))
        o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 2.8 * w, ny - 1.7 * u), P(nx, ny - 0.8 * u), P(nx + 2.8 * w, ny - 1.7 * u),
                                                         P(nx + 3.2 * w, ny + 0.8 * u), P(nx, ny + 1.8 * u), P(nx - 3.2 * w, ny + 0.8 * u)))], col, sh, 3.5, 0.3 * u))
        o.append(line("M %s L %s" % (P(nx, ny - 0.8 * u), P(rx, hem + 0.4 * u)), f["zip"], 0.45 * u) + line("M %s L %s" % (P(nx, ny - 0.8 * u), P(rx, hem + 0.4 * u)), INK, 1.5))
    if f.get("lanyard"):
        o.append(Wr.necklace(b, "lanyard", f["lanyard"]))
    return "".join(o)


def outfit(look):
    return dress(LOOKS[look], B)


def dress(f, b):
    """every outfit layer for spec f on body b (also used for the guests, crowd.py)"""
    u = b.u
    L = {}
    pants, psh = f["pants"]
    L.update(Wr.legs(b, f["bottom"], pants, psh, {"stripe": f.get("stripe"), "stripe2": f.get("stripe2"), "cuffs": f.get("cuffs"),
                                                  "belt": f.get("belt"), "print": "splats" if f.get("splats") else None,
                                                  "print_cols": ["#ff3e8a", "#ffd23f", "#2ec4b6", "#8338ec", "#fb5607"]}))
    kind, cols = f["shoes"][0], f["shoes"][1]
    L.update(Wr.shoes(b, kind, cols, f["shoes"][2] if len(f["shoes"]) > 2 else None))
    L["torso"] = torso(f, b)
    col, sh, dk = f["col"]
    sleeve = f.get("sleeve") or {"tee": "short", "jersey": "short"}.get(f["top"], "long")
    cuff = {"jersey": f.get("panel"), "sweater": dk, "sweatshirt": sh, "track": dk, "puffer": dk}.get(f["top"])
    if f["top"] == "shirt" and sleeve == "long":
        cuff = col
    if f["top"] in ("blazer",):
        cuff = None
    L.update(Wr.arms(b, sleeve, col, sh, cuff=cuff, stripe=f.get("stripes"), print_=f.get("print") if f["top"] in ("shirt",) else None,
                     print_cols=f.get("print_cols", ["#ffffff", "#ffd166"]), watch=True, puffy=f["top"] == "puffer",
                     band_col=f["inner"][0] if f["top"] == "blazer" else None))
    if f["top"] == "blazer" and f.get("print"):
        for k in ("l", "r"):
            j = b.j
            L["upper_arm_" + k] += pattern([Wr.sleeve_shape(b, k)], f["print"], 5.6 * u,
                                           Wr._box(j["sh_" + k], j["el_" + k], 4 * u), f["print_cols"], 41 if k == "l" else 42)
            L["forearm_" + k] += pattern([Wr.fore_shape(b, k)], f["print"], 5.6 * u, Wr._box(j["el_" + k], j["wr_" + k], 4 * u), f["print_cols"], 43 if k == "l" else 44)
    if f.get("splats"):
        for k in ("l", "r"):
            j = b.j
            L["upper_arm_" + k] += pattern([Wr.sleeve_shape(b, k)], "splats", 4.4 * u, Wr._box(j["sh_" + k], j["el_" + k], 4 * u),
                                           ["#ff3e8a", "#ffd23f", "#2ec4b6", "#3a86ff"], 51 if k == "l" else 52)
    if f.get("stole"):
        L["dupatta"] = Wr.dupatta(b, "stole", f["stole"][0], f["stole"][2], cols3=f["stole"])
    if f.get("mala"):
        L["jewellery_neck"] = Wr.necklace(b, "mala")
    back, front = Hd.a_hair(b, f.get("hair", "quiff"), f.get("hat"))
    L["hair_back"], L["hair_front"] = back, front
    if f.get("gulal"):
        L["jewellery_head"] = b.head(gulal())
    return L, []


def gulal():
    return "".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.75"/>' % (x, y, r, c) for x, y, r, c in (
        (-54, 30, 16, "#ff3e8a"), (-44, 42, 9, "#ff3e8a"), (56, 34, 15, "#ffd23f"), (46, 24, 8, "#2ec4b6"), (8, -80, 12, "#ff3e8a"), (-20, -70, 7, "#3a86ff")))


def base():
    L = Hd.face_layers(B, False)
    back, front = Hd.a_hair(B, "quiff")
    L["hair_back"], L["hair_front"] = back, front
    L.update(Wr.hands(B))
    return L


if __name__ == "__main__":
    import build
    build.main("abhishek", sys.modules[__name__], sys.argv[1:])
