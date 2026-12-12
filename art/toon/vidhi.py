"""Vidhi in the new look (kit.py): fictional, 1.62 m, fair-warm skin, big light-brown eyes with lashes, a glossy
chin-length bob with side-swept bangs, small gold hoops. Hair styling changes per look; face and body never do.

  python3 art/toon/vidhi.py [LOOK ...]     # -> assets/characters/vidhi/{joints.json, base/, outfits/<look>/}
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K  # noqa: E402
import heads as Hd  # noqa: E402
import wear as Wr  # noqa: E402
from kit import INK, P, d_, darker, heart, line, part, pattern, poly, lerp  # noqa: E402

B = K.Body(False, 910.0, "#EDBD9C", "#D9A283", "#2A1B16", "#1c120e", "#6b4436", "#8f5a2e", lip="#e77f86")
GOLD = "#d9a431"
RAIN = ["#ff4d8d", "#ff7a3d", "#ffc93c", "#2bb3a5", "#7b5cff"]
SPLAT = ["#ff3e8a", "#ffd23f", "#2ec4b6", "#3a86ff", "#8338ec", "#fb5607"]

LOOKS = {
    "C1": {"top": "top", "neck": "round", "col": ("#ffffff", "#e9e6e1", "#cfcac2"), "sleeve": "cap", "crop": True, "bottom": "jeans",
           "bcol": ("#5b82c4", "#46699f"), "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf")), "acc": ("clip", "#ff8fb1")},
    "C2": {"top": "top", "neck": "sweetheart", "col": ("#ff7f6a", "#e9634f", "#c94c3a"), "sleeve": "short", "bottom": "wide", "bcol": ("#f7f4ee", "#e0dbd0"),
           "shoes": ("flats", ("#e8c4a6", "#cfa684", "#b88f6c")), "hair": "soft_bun"},
    # new casual looks (owner, 12 Dec 2026: "add new outfits") - the date-life reels rotate C1-C7
    "C3": {"top": "top", "neck": "round", "col": ("#f6c242", "#e2a92a", "#c48d16"), "sleeve": "short", "bottom": "midi", "bcol": ("#5f86bd", "#4a6fa3"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#f6c242"), "hair": "pony", "ear": "hoop"},
    "C4": {"top": "kurti", "neck": "round", "col": ("#c8643b", "#a94f2b", "#8a3d1f"), "top_print": "flowers", "top_print_cols": ["#fbe9d0", "#f6c242"],
           "sleeve": "threeq", "bottom": "wide", "bcol": ("#fbf6ea", "#e6e0d2"), "shoes": ("juttis", ("#e0b64a", "#c2962e", "#c8643b")),
           "ear": "jhumka", "acc": ("clip", "#f6c242")},
    "C5": {"top": "top", "neck": "sweetheart", "col": ("#1f8a6a", "#167055", "#0f5541"), "sleeve": "cap", "bottom": "wide", "bcol": ("#1f1d22", "#141316"),
           "shoes": ("heels", ("#1c1a22", "#0f0e13", "#3a3540")), "neckl": "chain", "ear": "stud", "ear_col": "#e0b64a"},
    "C6": {"top": "sweater", "col": ("#f3e9d8", "#dccfb8", "#c4b598"), "bottom": "midi", "pleats": True, "bcol": ("#7a2236", "#5e1828"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#7a2236"), "acc": ("headband", "#7a2236")},
    "C7": {"top": "dress", "neck": "round", "col": ("#c9b6ea", "#b29dd8", "#9883c2"), "sleeve": "short", "top_print": "flowers",
           "top_print_cols": ["#ffffff", "#ffd166"], "bottom": "midi", "bcol": ("#c9b6ea", "#b29dd8"), "b_print": "flowers",
           "b_print_cols": ["#ffffff", "#ffd166"], "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#c9b6ea"), "acc": ("bow", "#9883c2")},
    "V1": {"top": "dress", "neck": "sweetheart", "col": ("#d8233d", "#b5172f", "#8e1424"), "sleeve": "puff", "bottom": "midi", "bcol": ("#d8233d", "#b5172f"),
           "belt": "#e0b64a", "belt_heart": True, "shoes": ("heels", ("#c8102e", "#9e0c24", "#7a0a1c")), "acc": ("bow", "#d81f3a"), "neckl": "pendant",
           "ear": "stud_heart"},
    "V2": {"top": "sweater", "col": ("#f7c1cc", "#e6a3b1", "#cf8696"), "motif": "heart", "bottom": "midi", "pleats": True, "bcol": ("#fbfaf7", "#e5e1d8"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#f08aa4"), "acc": ("heart_band", "#ff8fb1")},
    "X1": {"top": "sweater", "col": ("#d42a3a", "#b01c2c", "#8c1422"), "motif": "snow", "bottom": "midi", "pleats": True, "bcol": ("#2f7d4f", "#23623d"),
           "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#2f7d4f"), "acc": "santa"},
    "N1": {"top": "dress", "neck": "sweetheart", "col": ("#e8c35a", "#c9a23c", "#a8842c"), "sleeve": "cap", "sequins": True, "bottom": "midi",
           "bcol": ("#e8c35a", "#c9a23c"), "shoes": ("heels", ("#1c1a22", "#0f0e13", "#3a3540")), "acc": "sparkle", "ear": "stud", "ear_col": "#f6e7b0"},
    "F1": {"top": "kurti", "neck": "round", "col": ("#f6b21b", "#dd9a0f", "#b87c06"), "top_print": "bandhani", "top_print_cols": ["#ffffff", "#d42a3a"],
           "sleeve": "threeq", "bottom": "wide", "bcol": ("#fbfaf6", "#e6e2d8"), "dupatta": ("sash", "#ff6fa0", "#ff7a1a", 0.88, None),
           "shoes": ("juttis", ("#e0b64a", "#c2962e", "#d42a3a")), "acc": ("flower", "#ff8a1a"), "ear": "jhumka"},
    "R1": {"top": "kurti", "neck": "round", "col": ("#fbfaf6", "#e6e2d8", "#cfc9bc"), "top_print": "chikan", "top_print_cols": ["#d8d2c4"], "sleeve": "threeq",
           "bottom": "wide", "bcol": ("#fbfaf6", "#e6e2d8"), "dupatta": ("tricolour", "#ff9933", "#138808", 0.95, None),
           "shoes": ("juttis", ("#f3eee2", "#d8d2c4", "#b8bcc6")), "acc": ("flower", "#ffffff"), "ear": "stud", "ear_col": "#f4f4f4"},
    "H1": {"top": "kurti", "neck": "round", "col": ("#f9f8f4", "#e4e0d6", "#c9c2b4"), "top_print": "splats", "top_print_cols": SPLAT, "sleeve": "threeq",
           "bottom": "churidar", "bcol": ("#f9f8f4", "#e4e0d6"), "b_print": "splats", "shoes": ("juttis", ("#f3eee2", "#d8d2c4", "#ff3e8a")), "gulal": True},
    "D1": {"top": "anarkali", "neck": "round", "col": ("#a8dcc5", "#86c3a8", "#6aa88c"), "top_print": "buttis", "top_print_cols": ["#e0b64a"], "sleeve": "threeq",
           "cuff": "#e0b64a", "bottom": "anarkali", "bcol": ("#a8dcc5", "#86c3a8"), "border": "#e0b64a", "b_print": "buttis", "b_print_cols": ["#e0b64a"],
           "dupatta": ("both", "#f6f1e2", "#e0b64a", 0.6, None), "shoes": ("juttis", ("#e0b64a", "#c2962e", "#ffffff")), "ear": "jhumka",
           "hands": {"bangles_r": [(GOLD, 46, 10), (GOLD, 46, 10)], "bangles_l": [(GOLD, 46, 10), (GOLD, 46, 10)]}},
    "W1": {"top": "puffer", "col": ("#1f8a8a", "#167070", "#0f5555"), "collar": "#f1e8d6", "bottom": "cargo", "bcol": ("#3c3f46", "#2c2e34"),
           "shoes": ("hiking", ("#7a5232", "#5e3e24", "#3b2a1e"), "#e8d7b8"), "acc": ("beanie", "#7a2236"), "ear": None},
    "B1": {"top": "dress", "neck": "round", "col": ("#ffd23f", "#f0b92a", "#d89e18"), "sleeve": "none", "top_print": "flowers",
           "top_print_cols": ["#ffffff", "#ff9f1c"], "bottom": "midi", "bcol": ("#ffd23f", "#f0b92a"), "b_print": "flowers", "b_print_cols": ["#ffffff", "#ff9f1c"],
           "shoes": ("sandals", ("#c99a6a", "#8a5f3c", "#7a5434")), "acc": ("sun_hat", "#ff8fb1")},
    "O1": {"top": "blazer", "col": ("#22325e", "#18244a", "#101a38"), "inner": ("#ffffff", "#e6e3dc"), "bottom": "pants", "bcol": ("#8a8d94", "#72757c"),
           "shoes": ("loafers", ("#1c1a22", "#0f0e13", "#3a3540")), "lanyard": "#2e6b8a", "ear": "stud"},
    "S1": {"top": "jersey", "col": ("#2756c5", "#1c43a0", "#143383"), "panel": "#ff8a2a", "number": "7", "sleeve": "short", "bottom": "jeans",
           "bcol": ("#f7f4ee", "#e0dbd0"), "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#ff8a2a"), "acc": ("sweatband", "#ff8a2a")},
    "E1": {"top": "track", "col": ("#b7a3d9", "#9a85c2", "#8470ad"), "stripes": ("#ffffff",), "bottom": "joggers", "bcol": ("#b7a3d9", "#9a85c2"),
           "stripe": "#ffffff", "shoes": ("sneakers", ("#ffffff", "#e3e3e3", "#cfcfcf"), "#b7a3d9"), "acc": ("headband", "#b7a3d9")},
    "E2": {"top": "blouse", "neck": "round", "col": ("#e0287a", "#bf1d64", "#9b1450"), "top_print": "bigflowers",
           "top_print_cols": ["#ffd166", "#ff9f1c", "#2bb3a5", "#ffffff"], "sleeve": "puff", "cuff": "#ffc93c", "bottom": "lehenga",
           "bcol": ("#a8e6cf", "#86cdb3"), "border": "#f0c75e", "gota": True, "dupatta": ("sash", "#ffd6e8", "#ffc93c", 0.8, RAIN[:3]),
           "shoes": ("juttis", ("#e0287a", "#bf1d64", "#ffc93c")), "acc": ("flower", "#ff4d8d"), "ear": "tassel", "neckl": "beads",
           "hands": {"mehendi": True, "bangles_r": [(c, 46, 9) for c in RAIN[:4]], "bangles_l": [(c, 46, 9) for c in RAIN[1:5]]}},
    "E3": {"top": "blouse", "neck": "sweetheart", "col": ("#1e1b1e", "#0f0d0f", "#000000"), "sequins": True, "sleeve": "threeq", "cuff": "#e0b64a",
           "bottom": "lehenga", "bcol": ("#d8b65a", "#b8963c"), "border": "#1e1b1e", "b_sequins": ["#fff1b8", "#ffffff", "#f6d77a"],
           "dupatta": ("sash", "#f3dc8c", "#e0b64a", 0.55, None), "shoes": ("heels", ("#e0b64a", "#c2962e", "#a8842c")), "hair": "bouffant",
           "ear": "chandbali", "neckl": "pearls"},
    "E4": {"top": "blouse", "neck": "round", "col": ("#b9d3ee", "#9bbbe0", "#7f9fc6"), "top_print": "buttis", "top_print_cols": ["#f4f4f4"], "sleeve": "elbow",
           "sheer": True, "cuff": "#c9ced8", "bottom": "lehenga", "bcol": ("#b9d3ee", "#9bbbe0"), "border": "#c9ced8", "b_print": "buttis",
           "b_print_cols": ["#fbf6ea", "#c9ced8"], "dupatta": ("sash", "#fbf6ea", "#c9ced8", 0.8, None), "shoes": ("juttis", ("#f3eee2", "#d8d2c4", "#b8bcc6")),
           "hair": "low_bun", "ear": "jhumka", "ear_col": "#c9ced8", "neckl": "polki", "jewel": "tikka",
           "hands": {"mehendi": True, "bangles_r": [("#c9ced8", 46, 9), ("#b9d3ee", 46, 9)], "bangles_l": [("#c9ced8", 46, 9), ("#b9d3ee", 46, 9)]}},
    "E5": {"top": "blouse", "neck": "round", "col": ("#b3122a", "#8e0c20", "#6e0818"), "top_print": "buttis", "top_print_cols": ["#e0b64a"], "sleeve": "elbow",
           "cuff": "#e0b64a", "bottom": "saree", "bcol": ("#b3122a", "#8e0c20"), "border": "#e0b64a", "b_print": "buttis", "b_print_cols": ["#e0b64a"],
           "dupatta": ("pallu", "#c0162f", "#e0b64a", 1.0, None), "shoes": ("juttis", ("#b3122a", "#8e0c20", "#e0b64a")), "hair": "bridal_bun",
           "ear": "jhumka", "ear_col": "#e0b64a", "neckl": "kundan", "jewel": "matha_patti",
           "hands": {"mehendi": True, "bangles_r": [("#c8102e", 46, 9), (GOLD, 46, 9), ("#c8102e", 46, 9), (GOLD, 46, 9)],
                     "bangles_l": [("#c8102e", 46, 9), (GOLD, 46, 9), ("#c8102e", 46, 9), (GOLD, 46, 9)]}},
}


def torso(f, b=None):
    b = b or B
    j, u = b.j, b.u
    nx, ny = j["neck"]
    rx, ry = j["root"]
    wy = ry - 13 * u
    col, sh, dk = f["col"]
    kind = f["top"]
    o = [Wr.neck(b)]
    box = (rx - 14 * u, ny - 3 * u, rx + 14 * u, ry + 24 * u)
    hem = None
    neck_kind = f.get("neck", "round")
    if kind == "blouse":
        hem = wy - 3 * u
    elif f.get("crop"):
        hem = wy - 1.4 * u
    elif kind == "sweater":
        hem = ry - 3 * u
    elif kind == "kurti":
        hem = ry + 19 * u
    elif kind == "anarkali":
        hem = wy - 1.5 * u
    elif kind in ("blazer",):
        hem = ry - 1 * u
    elif kind in ("puffer", "track"):
        hem = ry - 2 * u
        neck_kind = "crew"
    elif kind == "jersey":
        hem = wy + 1.6 * u
        neck_kind = "v"
    if kind in ("sweater",):
        neck_kind = "crew"
    if hem is not None and hem < wy:              # midriff (blouse / crop top)
        o.append(part([poly([(rx - 4.7 * u, hem - 1 * u), (rx + 4.7 * u, hem - 1 * u), (rx + 4.9 * u, wy - 0.5 * u), (rx - 4.9 * u, wy - 0.5 * u)])],
                      b.skin, b.skin_sh, 0.1, 0.3 * u, outline=[line("M %s L %s M %s L %s" % (P(rx - 4.7 * u, hem - 1 * u), P(rx - 4.9 * u, wy - 0.5 * u),
                                                                                                P(rx + 4.7 * u, hem - 1 * u), P(rx + 4.9 * u, wy - 0.5 * u)), INK, 6)]))
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.7"/>' % (rx, (hem + wy) / 2, 0.25 * u, 0.4 * u, b.skin_sh))
    puff = {"puffer": 0.9, "sweater": 0.25, "track": 0.3, "blazer": 0.3}.get(kind, 0.0)
    flare = {"kurti": 1.6, "sweater": 0.4, "blazer": 0.6, "puffer": 0.4, "track": 0.3}.get(kind, 0.0)
    body, bottom = Wr.f_body(b, neck_kind, hem, flare, puff)
    if kind == "blazer":                           # the blouse under it first
        ib, _ = Wr.f_body(b, "round", wy + 1 * u, 0, 0)
        o.append(part([ib], f["inner"][0], f["inner"][1], cs=0.8 * u))
    o.append(part([body], col, sh, cs=1.0 * u, light=(-0.8, -0.4)))
    if f.get("top_print"):
        o.append(pattern([body], f["top_print"], (3.4 if f["top_print"] != "bigflowers" else 4.4) * u, box, f["top_print_cols"], 3))
    if f.get("sequins"):
        o.append(pattern([body], "sequins", 1.6 * u, box, ["#fff3c4", "#f7dc7a", "#ffffff"], 6))
    if kind == "sweater":
        o.append(Wr.knit_rib([body], box, bottom - 2 * u, 2.4 * u, dk))
        o.append(line("M %s Q %s %s" % (P(nx - 1.4 * u, ny + 0.2 * u), P(nx, ny + 1.2 * u), P(nx + 1.4 * u, ny + 0.2 * u)), dk, 0.6 * u))
        if f.get("motif") == "heart":
            o.append(heart(rx, ny + 9 * u, 3.0 * u, "#d42a44", 3))
        elif f.get("motif") == "snow":
            o.append(Wr.stripes_h([body], box, [ny + 13 * u], ["#2f7d4f"], 2.2 * u))
            o.append(Wr.zigzag([body], box, ny + 13.5 * u, 1.0 * u, "#ffffff", 16, 0.3 * u))
            o.append(pattern([body], "snow", 4.4 * u, (rx - 12 * u, ny + 3 * u, rx + 12 * u, ny + 10 * u), ["#ffffff"], 2))
    elif kind == "jersey":
        o.append(K.clipped([body], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (
            rx + 3 * u, ny, 3 * u, 30 * u, f["panel"], rx - 6 * u, ny, 3 * u, 30 * u, f["panel"])))
        o.append(line("M %s L %s L %s" % (P(nx - 1.9 * u, ny - 1.0 * u), P(nx, ny + 4.5 * u), P(nx + 1.9 * u, ny - 1.0 * u)), f["panel"], 0.6 * u))
        o.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-family="Poppins, sans-serif" font-weight="bold" font-size="%.1f" fill="#ffffff" '
                 'stroke="%s" stroke-width="2">%s</text>' % (nx, ny + 12 * u, 5.2 * u, f["panel"], f["number"]))
    elif kind == "kurti":
        o.append(K.clipped([body], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (rx - 14 * u, bottom - 1.4 * u, 28 * u, 3 * u, dk)))
        for sx in (-1, 1):
            o.append(line("M %s L %s" % (P(rx + sx * 8.6 * u, bottom - 0.4 * u), P(rx + sx * 8.0 * u, bottom - 6 * u)), dk, 3))
        o.append(line("M %s L %s" % (P(nx, ny + 2.6 * u), P(nx, ny + 7 * u)), dk, 2.5))
    elif kind == "anarkali":
        o.append(K.clipped([body], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (rx - 14 * u, bottom - 1.2 * u, 28 * u, 1.6 * u, f["cuff"])))
        o.append(line("M %s Q %s %s" % (P(nx - 1.8 * u, ny + 0.4 * u), P(nx, ny + 3.2 * u), P(nx + 1.8 * u, ny + 0.4 * u)), f["cuff"], 0.5 * u))
    elif kind == "blazer":
        o.append(Wr.lapels(b, darker(col, 0.06), "notch", bottom=wy - 1 * u, inner=None, gap=1.2))
        o.append(Wr.buttons([(rx - 1.6 * u, wy + 1.5 * u)], 0.4 * u, "#c9ced8"))
    elif kind == "puffer":
        o.append(Wr.quilt([body], box, 3.0 * u, dk))
        o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 2.6 * u, ny - 2.6 * u), P(nx, ny - 2.0 * u), P(nx + 2.6 * u, ny - 2.6 * u),
                                                         P(nx + 3.0 * u, ny + 0.8 * u), P(nx, ny + 1.8 * u), P(nx - 3.0 * u, ny + 0.8 * u)))], f["collar"], darker(f["collar"], 0.1), 3.5, 0.3 * u))
        o.append(line("M %s L %s" % (P(nx, ny + 1.6 * u), P(rx, bottom + 0.4 * u)), "#d8d8e0", 0.35 * u) + line("M %s L %s" % (P(nx, ny + 1.6 * u), P(rx, bottom + 0.4 * u)), INK, 1.5))
    elif kind == "track":
        o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 2.2 * u, ny - 1.6 * u), P(nx, ny - 0.8 * u), P(nx + 2.2 * u, ny - 1.6 * u),
                                                         P(nx + 2.4 * u, ny + 0.6 * u), P(nx, ny + 1.4 * u), P(nx - 2.4 * u, ny + 0.6 * u)))], col, sh, 3, 0.2 * u))
        o.append('<path d="M %s Q %s %s Z" fill="#ffffff"/>' % (P(nx - 1.0 * u, ny + 0.9 * u), P(nx, ny + 3.0 * u), P(nx + 1.0 * u, ny + 0.9 * u)))
        o.append(line("M %s L %s" % (P(nx, ny + 2.6 * u), P(rx, bottom + 0.4 * u)), "#e6e6ee", 0.35 * u) + line("M %s L %s" % (P(nx, ny + 2.6 * u), P(rx, bottom + 0.4 * u)), INK, 1.5))
        o.append(Wr.knit_rib([body], box, bottom - 1.8 * u, 2.2 * u, dk))
    if f.get("belt"):
        o.append(part([poly([(rx - 4.9 * u, wy - 0.4 * u), (rx + 4.9 * u, wy - 0.4 * u), (rx + 5.1 * u, wy + 1.2 * u), (rx - 5.1 * u, wy + 1.2 * u)])], f["belt"], None, 3.5))
        if f.get("belt_heart"):
            o.append(heart(rx, wy + 0.6 * u, 1.1 * u, "#f2c14e", 3))
    return "".join(o)


def jewel_head(kind):
    if kind == "tikka":
        return ('<path d="M 0,-150 L 0,-112" stroke="#c9ced8" stroke-width="4"/><circle cx="0" cy="-104" r="9" fill="#f4f4f4" stroke="%s" stroke-width="3"/>'
                '<circle cx="0" cy="-92" r="4" fill="#9fc3e6" stroke="%s" stroke-width="1.5"/>' % (INK, INK))
    if kind == "matha_patti":
        return ('<path d="M -84,-96 C -50,-128 50,-128 84,-96" stroke="#e0b64a" stroke-width="5" fill="none"/><path d="M 0,-150 L 0,-112" stroke="#e0b64a" stroke-width="5"/>'
                '<circle cx="0" cy="-102" r="11" fill="#e0b64a" stroke="%s" stroke-width="3"/><circle cx="0" cy="-102" r="5" fill="#c8102e"/>' % INK +
                "".join('<circle cx="%d" cy="%d" r="4" fill="#c8102e" stroke="%s" stroke-width="1.5"/>' % (x, -104 - int(abs(x) * -0.18) + int(x * x / 300), INK)
                        for x in (-60, -30, 30, 60)))
    return ""


def outfit(look):
    return dress(LOOKS[look], B)


def dress(f, b):
    """every outfit layer for spec f on body b (also used for the guests, crowd.py)"""
    j, u = b.j, b.u
    rx, ry = j["root"]
    wy = ry - 13 * u
    L, hide = {}, []
    bot = f["bottom"]
    bc, bsh = f["bcol"]
    if bot in ("midi", "lehenga", "saree", "anarkali"):
        L.update(Wr.legs(b, "skin", None, None))
        top = wy - 1.5 * u if bot == "anarkali" else None
        L["pelvis"] = Wr.pelvis(b, bc, bsh, b.R_LEG[0], top=wy)
        L["skirt"], _ = Wr.skirt(b, bot, bc, bsh, border=f.get("border"), print_=f.get("b_print"), print_cols=f.get("b_print_cols"),
                                 sequins=f.get("b_sequins"), pleats=f.get("pleats"), gota=f.get("gota"), top=top)
        if bot != "midi":
            hide = ["thigh_l", "thigh_r", "shin_l", "shin_r"]
    else:
        L.update(Wr.legs(b, {"pants": "pants"}.get(bot, bot), bc, bsh, {"stripe": f.get("stripe"), "print": f.get("b_print"), "print_cols": SPLAT}))
        L["pelvis"] = Wr.pelvis(b, bc, bsh, {"jeans": 3.1, "wide": 3.4, "churidar": 2.9, "joggers": 3.2, "cargo": 3.3, "pants": 3.1}[bot] * u, top=wy)
    kind, cols = f["shoes"][0], f["shoes"][1]
    L.update(Wr.shoes(b, kind, cols, f["shoes"][2] if len(f["shoes"]) > 2 else None))
    L["torso"] = torso(f, b)
    col, sh, dk = f["col"]
    sleeve = f.get("sleeve") or "long"
    cuff = f.get("cuff") or {"sweater": dk, "track": dk, "puffer": dk, "jersey": f.get("panel")}.get(f["top"])
    L.update(Wr.arms(b, sleeve, col, sh, cuff=cuff, stripe=f.get("stripes"), sheer=f.get("sheer", False), puffy=f["top"] == "puffer",
                     print_=f.get("top_print") if f.get("top_print") in ("bigflowers", "buttis", "splats", "chikan", "bandhani") else None,
                     print_cols=f.get("top_print_cols")))
    if f.get("dupatta"):
        k_, c_, e_, op, tas = f["dupatta"]
        if k_ == "tricolour":
            L["dupatta"] = Wr.dupatta(b, "sash", "#ffffff", "#138808", 0.95) + Wr.dupatta(b, "sash", "#ff9933", "#ff9933", 0.0)
            L["dupatta"] = _tricolour()
        else:
            L["dupatta"] = Wr.dupatta(b, k_, c_, e_, op, tas, print_=f.get("b_print") if k_ == "pallu" else None, print_cols=f.get("b_print_cols"))
    neck = []
    if f.get("neckl"):
        neck.append(Wr.necklace(b, f["neckl"], "#c9ced8" if f["neckl"] == "polki" else "#d9a431"))
    if f.get("lanyard"):
        neck.append(Wr.necklace(b, "lanyard", f["lanyard"]))
    if neck:
        L["jewellery_neck"] = "".join(neck)
    if f.get("hands"):
        L.update(Wr.hands(b, **f["hands"]))
    back, front = Hd.v_hair(b, f.get("hair", "bob"), f.get("acc"), f.get("ear", "hoop"), f.get("ear_col", "#d9a431"))
    L["hair_back"], L["hair_front"] = back, front
    jh = []
    if f.get("jewel"):
        jh.append(jewel_head(f["jewel"]))
    if f.get("gulal"):
        import abhishek
        jh.append(abhishek.gulal())
    if jh:
        L["jewellery_head"] = b.head("".join(jh))
    return L, hide


def _tricolour():
    """R1: a dupatta in saffron, white and green, over her left shoulder"""
    b, j, u = B, B.j, B.u
    sl = j["sh_l"]
    rx, ry = j["root"]
    wy = ry - 13 * u
    sash = K.path_of([("M", [(sl[0] - 1.6 * u, sl[1] - 1.6 * u)]), ("L", [(sl[0] + 2.4 * u, sl[1] + 0.6 * u)]), ("L", [(rx - 3 * u, wy + 4 * u)]),
                      ("L", [(rx - 7.4 * u, wy + 1.6 * u)])])
    tail = K.path_of([("M", [(sl[0] + 1.2 * u, sl[1])]), ("L", [(sl[0] + 3.8 * u, sl[1] + 1 * u)]), ("L", [(sl[0] + 4.6 * u, wy + 14 * u)]),
                      ("L", [(sl[0] + 1.6 * u, wy + 15 * u)])])
    o = []
    for shape, a, bb in ((sash, (sl[0] - 1.6 * u, sl[1] - 1.6 * u), (sl[0] + 2.4 * u, sl[1] + 0.6 * u)), (tail, (sl[0] + 1.2 * u, sl[1]), (sl[0] + 3.8 * u, sl[1] + 1 * u))):
        o.append(part([shape], "#ffffff", None, 3.5))
        if shape is sash:
            ins = ('<path d="M %s L %s L %s L %s Z" fill="#ff9933"/>' % (P(sl[0] - 1.6 * u, sl[1] - 1.6 * u), P(sl[0] - 0.3 * u, sl[1] - 0.9 * u), P(rx - 5.9 * u, wy + 2.4 * u),
                                                                       P(rx - 7.4 * u, wy + 1.6 * u)) +
                   '<path d="M %s L %s L %s L %s Z" fill="#138808"/>' % (P(sl[0] + 1.1 * u, sl[1] - 0.1 * u), P(sl[0] + 2.4 * u, sl[1] + 0.6 * u), P(rx - 3 * u, wy + 4 * u),
                                                                       P(rx - 4.5 * u, wy + 3.2 * u)))
        else:
            ins = ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#ff9933"/>' % (sl[0] - 1 * u, sl[1] - 1 * u, 8 * u, (wy + 15 * u - sl[1]) / 3 + 1 * u) +
                   '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#138808"/>' % (sl[0] - 1 * u, sl[1] + 2 * (wy + 15 * u - sl[1]) / 3, 8 * u, 10 * u))
        o.append(K.clipped([shape], ins))
    return "".join(o)


def base():
    L = Hd.face_layers(B, True)
    back, front = Hd.v_hair(B, "bob")
    L["hair_back"], L["hair_front"] = back, front
    L.update(Wr.hands(B, bangles_r=[(GOLD, 46, 8)]))
    return L


if __name__ == "__main__":
    import build
    build.main("vidhi", sys.modules[__name__], sys.argv[1:])
