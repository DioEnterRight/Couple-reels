"""Faces and hair for the new look (head units: the face is ~160 wide, centred on 0,0; kit.Body.head() places them).

Face layers are identity (base/): head, eyes_*, brows_*, mouth_*, blush. Hair and earrings change per outfit
(hair_front / hair_back / jewellery_head), the face never does.
"""
import math

from kit import INK, P, BROWS, EYES, MOUTHS, circ, d_, ell, eye, brow, heart, line, mouth, nid, part, poly, flower, lighter, darker


# ================================================================== Vidhi
V_FACE = "M -78,-40 C -82,-108 -42,-134 0,-134 C 42,-134 82,-108 78,-40 C 76,8 58,58 28,84 C 14,95 -14,95 -28,84 C -58,58 -76,8 -78,-40 Z"
A_FACE = "M -82,-46 C -84,-116 -46,-146 0,-146 C 46,-146 84,-116 82,-46 C 82,0 78,44 60,74 C 44,98 -44,98 -60,74 C -78,44 -82,0 -82,-46 Z"


def face_layers(b, girl, specs=None):
    """head, eyes_*, brows_*, mouth_*, blush for one character (b = kit.Body); specs = glasses for him (default: his
    own rounded rectangular pair), None / "round" / "rect" for guests"""
    L = {}
    o = []
    if girl:
        o.append(part([ell((-80, 6), 14, 20), ell((80, 6), 14, 20)], b.skin, b.skin_sh, 4.5, 4))
        o.append(part([d_(V_FACE)], b.skin, b.skin_sh, cs=8, light=(-1.0, 0.1)))
        o.append('<ellipse cx="-48" cy="40" rx="20" ry="11" fill="#f2847c" opacity="0.32"/><ellipse cx="48" cy="40" rx="20" ry="11" fill="#f2847c" opacity="0.32"/>')
        o.append(line("M 4,32 Q 10,44 1,48", "#b0745a", 3.8))
        o.append('<ellipse cx="-3" cy="47" rx="4" ry="2.5" fill="#c08066" opacity="0.6"/>')
        ex, ey, ew, eh, by, bw, bt, ba, mx, my = 39, 8, 50, 42, -36, 42, 7.5, 9, 2, 66
    else:
        o.append(part([ell((-84, -2), 15, 23), ell((84, -2), 15, 23)], b.skin, b.skin_sh, 4.5, 4))
        o.append(line("M -88,-12 Q -80,-2 -86,10", "#9a6148", 3) + line("M 88,-12 Q 80,-2 86,10", "#9a6148", 3))
        o.append(part([d_(A_FACE)], b.skin, b.skin_sh, cs=9, light=(-1.0, 0.1)))
        o.append(line("M 4,20 Q 15,36 2,42", "#8f5a43", 4))
        o.append('<ellipse cx="-3" cy="41" rx="5" ry="3" fill="#9a6148" opacity="0.5"/>')
        ex, ey, ew, eh, by, bw, bt, ba, mx, my = 38, 0, 48, 34, -44, 50, 11, 6, 2, 62
    L["head"] = b.head("".join(o))
    for k in EYES:
        if k == "wink":
            e = eye(-ex, ey, ew, eh, b.iris, "open", girl, -1) + eye(ex, ey, ew, eh, b.iris, "happy", girl, 1)
        else:
            e = eye(-ex, ey, ew, eh, b.iris, k, girl, -1) + eye(ex, ey, ew, eh, b.iris, k, girl, 1)
        if (specs if specs is not None else ("own" if not girl else None)):
            e += glasses() if (specs or "own") in ("own", "rect") else round_glasses()
        L["eyes_" + k] = b.head(e)
    for k, (t1, l1, t2, l2) in BROWS.items():
        L["brows_" + k] = b.head(brow(-ex, by + l1, bw, t1, bt, b.hair, -1, ba) + brow(ex, by + l2, bw, t2, bt, b.hair, 1, ba))
    for k in MOUTHS:
        L["mouth_" + k] = b.head(mouth(mx, my, k, b.lip))
    cx, cy = (48, 40) if girl else (50, 34)
    L["blush"] = b.head("".join('<ellipse cx="%d" cy="%d" rx="24" ry="13" fill="#f26b72" opacity="0.5"/>' % (sx * cx, cy) +
                                "".join(line("M %s l -6 10" % P(sx * cx + dx, cy - 5), "#e0505c", 3, 'opacity="0.8"') for dx in (-10, 0, 10))
                                for sx in (-1, 1)))
    return L


def round_glasses():
    g = "#3a2f2a"
    return "".join('<circle cx="%d" cy="4" r="30" fill="#bfe3ff" fill-opacity="0.15" stroke="%s" stroke-width="5"/>' % (sx * 40, g) for sx in (-1, 1)) + \
        line("M -10,0 Q 0,-8 10,0", g, 5)


def glasses():
    g, o = "#2A2630", []
    for sx in (-1, 1):
        o.append('<rect x="%d" y="-28" width="70" height="54" rx="19" fill="#bfe3ff" fill-opacity="0.18" stroke="%s" stroke-width="6.5"/>' % (sx * 40 - 35, g))
        o.append(line("M %d,-18 L %d,-28" % (sx * 75, sx * 84), g, 6))
        o.append(line("M %d,-18 L %d,-24" % (sx * 40 - 18, sx * 40 - 6), "#fff", 5, 'opacity="0.65"'))
    o.append(line("M -5,-10 Q 0,-18 5,-10", g, 6.5))
    return "".join(o)


# ------------------------------------------------------------------ earrings (drawn under the hair locks)
def earrings(kind, col="#d9a431", gem="#ffffff"):
    o = []
    for sx in (-1, 1):
        x, y = sx * 81, 26
        if kind == "hoop":
            o.append('<circle cx="%d" cy="%d" r="9" fill="none" stroke="%s" stroke-width="5"/>' % (x, y + 6, col))
        elif kind == "stud_heart":
            o.append(heart(x, y + 2, 7, "#d42a44", 2))
        elif kind == "jhumka":          # dome + bead fringe
            o.append(line("M %d,%d L %d,%d" % (x, y - 4, x, y + 6), col, 3))
            o.append('<path d="M %d,%d Q %d,%d %d,%d Z" fill="%s" stroke="%s" stroke-width="2.5"/>' % (x - 11, y + 22, x, y - 2, x + 11, y + 22, col, INK))
            o.append("".join('<circle cx="%d" cy="%d" r="3" fill="%s"/>' % (x + dx, y + 26, gem) for dx in (-9, -3, 3, 9)))
        elif kind == "tassel":          # colourful beaded tassels (E2)
            cols = ["#ff4d8d", "#ffc93c", "#2bb3a5", "#7b5cff"]
            o.append('<circle cx="%d" cy="%d" r="6" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y + 4, col, INK))
            o.append("".join(line("M %d,%d L %d,%d" % (x + dx, y + 8, x + dx * 1.4, y + 36), c, 4) for dx, c in zip((-6, -2, 2, 6), cols)))
        elif kind == "chandbali":       # crescent with pearls (E3)
            o.append('<path d="M %d,%d A 16 16 0 0 0 %d,%d A 11 11 0 0 1 %d,%d Z" fill="%s" stroke="%s" stroke-width="2.5"/>' % (
                x - 16, y + 8, x + 16, y + 8, x - 16, y + 8, col, INK))
            o.append("".join('<circle cx="%.1f" cy="%.1f" r="3" fill="#fffaf0" stroke="%s" stroke-width="1"/>' % (
                x + 18 * math.cos(math.radians(a)), y + 8 + 18 * math.sin(math.radians(a)), INK) for a in range(20, 170, 30)))
        elif kind == "stud":
            o.append('<circle cx="%d" cy="%d" r="5" fill="%s" stroke="%s" stroke-width="2"/>' % (x, y + 2, col, INK))
    return "".join(o)


# ------------------------------------------------------------------ Vidhi's hairstyles: (hair_back, hair_front) in head units
BOB_BACK = ("M -96,-34 C -108,-136 -46,-170 2,-168 C 58,-166 108,-132 98,-34 C 98,14 100,46 100,66 "
            "C 100,86 86,96 70,92 C 60,90 56,82 54,74 L -54,74 C -56,82 -60,90 -70,92 C -86,96 -100,86 -100,66 C -100,46 -96,14 -96,-34 Z")
BANGS = ("M -94,-44 C -100,-128 -46,-158 6,-156 C 64,-154 104,-120 96,-46 C 90,-62 78,-66 66,-58 "
         "C 62,-78 46,-86 32,-74 C 26,-92 4,-98 -10,-80 C -20,-96 -44,-94 -52,-74 C -66,-80 -88,-70 -94,-44 Z")
LOCKS = ["M -94,-48 C -102,0 -98,40 -98,72 C -86,70 -84,36 -82,-6 Z", "M 96,-50 C 104,0 100,40 100,72 C 88,70 86,36 84,-6 Z"]


def v_hair(b, style="bob", acc=None, ear="hoop", ear_col="#d9a431"):
    hair, sh, hi = b.hair, b.hair_sh, b.hair_hi
    back, front = [], [earrings(ear, ear_col)] if ear else []
    if style == "bob":
        back.append(part([d_(BOB_BACK)], hair, sh, cs=10, light=(0.8, -0.6)))
        front.append(part([d_(BANGS)] + [d_(x) for x in LOCKS], hair, sh, cs=9, light=(0.6, -0.8)))
        front.append(line("M -60,-128 C -30,-146 22,-148 58,-132", hi, 10, 'opacity="0.85"'))
        front.append(line("M 70,-110 C 82,-92 88,-76 90,-62", hi, 4, 'opacity="0.6"'))
    elif style == "soft_bun":       # pulled back, side part, a soft bun on top-back, tendrils
        back.append(part([circ((34, -150), 46)], hair, sh, cs=8, light=(0.8, -0.6)))
        back.append(part([d_("M -92,-30 C -100,-130 -40,-164 4,-162 C 56,-160 100,-128 92,-30 C 92,10 80,40 70,52 L -70,52 C -80,40 -92,10 -92,-30 Z")],
                         hair, sh, cs=8, light=(0.8, -0.6)))
        front.append(part([d_("M -90,-40 C -96,-126 -44,-156 4,-154 C 60,-152 98,-118 90,-40 C 84,-80 60,-110 20,-116 "
                              "C -10,-110 -50,-96 -70,-60 C -78,-52 -86,-46 -90,-40 Z")], hair, sh, cs=8, light=(0.6, -0.8)))
        front.append(line("M -88,-36 C -92,0 -86,30 -80,46", hair, 6) + line("M 88,-36 C 92,0 86,30 80,46", hair, 6))
        front.append(line("M -50,-130 C -20,-146 30,-146 60,-128", hi, 8, 'opacity="0.8"') + line("M 24,-116 C 30,-130 40,-140 54,-146", sh, 3))
    elif style == "bouffant":       # E3: volume on top, flipped-out ends, black velvet band
        back.append(part([d_("M -104,-40 C -118,-160 -50,-200 4,-198 C 64,-196 120,-160 106,-40 C 106,20 112,56 132,74 C 120,96 92,92 80,74 "
                             "L -80,74 C -92,92 -120,96 -132,74 C -112,56 -104,20 -104,-40 Z")], hair, sh, cs=10, light=(0.8, -0.6)))
        front.append(part([d_("M -100,-46 C -108,-150 -48,-186 6,-184 C 66,-182 110,-146 100,-48 C 90,-86 60,-112 10,-112 "
                              "C -30,-108 -70,-90 -86,-56 C -92,-50 -98,-48 -100,-46 Z")] + [d_(x) for x in LOCKS], hair, sh, cs=9, light=(0.6, -0.8)))
        front.append('<path d="M -98,-104 C -60,-150 60,-150 98,-104" stroke="%s" stroke-width="16" fill="none"/>'
                     '<path d="M -98,-104 C -60,-150 60,-150 98,-104" stroke="#1d1a1f" stroke-width="10" fill="none"/>' % INK)
        front.append(line("M -64,-160 C -30,-178 26,-180 62,-162", hi, 10, 'opacity="0.85"'))
    elif style == "long":           # open long hair, side part (guests)
        back.append(part([d_("M -98,-34 C -108,-136 -46,-170 2,-168 C 58,-166 108,-132 100,-34 C 104,40 112,120 104,190 C 70,206 -70,206 -104,190 "
                             "C -112,120 -102,40 -98,-34 Z")], hair, sh, cs=10, light=(0.8, -0.6)))
        front.append(part([d_("M -94,-44 C -100,-128 -46,-158 6,-156 C 64,-154 104,-120 96,-46 C 80,-90 50,-116 20,-120 C -10,-110 -50,-96 -70,-60 "
                              "C -80,-52 -88,-48 -94,-44 Z")] + [d_(x) for x in LOCKS], hair, sh, cs=9, light=(0.6, -0.8)))
        front.append(line("M -56,-130 C -24,-146 26,-148 60,-130", hi, 9, 'opacity="0.8"'))
    elif style == "pony":           # pulled back, a high ponytail swinging behind
        back.append(part([d_("M 40,-150 C 110,-150 130,-60 112,40 C 100,80 80,90 70,70 C 90,10 90,-80 30,-120 Z")], hair, sh, cs=8))
        back.append(part([d_("M -92,-30 C -100,-130 -40,-164 4,-162 C 56,-160 100,-128 92,-30 L 70,40 L -70,40 Z")], hair, sh, cs=8))
        front.append(part([d_("M -90,-40 C -96,-126 -44,-156 4,-154 C 60,-152 98,-118 90,-40 C 84,-80 60,-110 20,-116 "
                              "C -10,-110 -50,-96 -70,-60 C -78,-52 -86,-46 -90,-40 Z")], hair, sh, cs=8, light=(0.6, -0.8)))
    elif style in ("low_bun", "bridal_bun"):     # E4 / E5: centre part, sleek, low bun with gajra
        back.append(part([d_("M -94,-30 C -100,-130 -44,-162 2,-160 C 50,-158 100,-130 94,-30 C 94,20 90,54 76,74 L -76,74 C -90,54 -94,20 -94,-30 Z")],
                         hair, sh, cs=8, light=(0.8, -0.6)))
        back.append(part([ell((0, 84), 70, 34)], hair, sh, cs=6))
        n = 9 if style == "low_bun" else 13
        for i in range(n):
            a = math.radians(200 + 140 * i / (n - 1))
            back.append('<circle cx="%.1f" cy="%.1f" r="8" fill="#fffdf6" stroke="%s" stroke-width="2.5"/>' % (82 * math.cos(a) * -1, 84 + 30 * math.sin(a) * -1, INK))
        if style == "bridal_bun":
            back.append("".join(flower(sx * 74, 70, 16, "#d81f3a", "#ffd166", 5, 0.4) for sx in (-1, 1)))
        front.append(part([d_("M -92,-40 C -98,-128 -46,-158 0,-150 C 46,-158 98,-128 92,-40 C 86,-2 84,30 80,52 C 70,30 66,-20 60,-60 "
                              "C 40,-100 14,-118 0,-124 C -14,-118 -40,-100 -60,-60 C -66,-20 -70,30 -80,52 C -84,30 -86,-2 -92,-40 Z")],
                          hair, sh, cs=8, light=(0.6, -0.8)))
        front.append(line("M 0,-150 L 0,-126", darker(hair, 0.4), 3))
        front.append(line("M -56,-136 C -36,-148 -14,-150 -4,-148", hi, 7, 'opacity="0.8"') + line("M 56,-136 C 36,-148 14,-150 4,-148", hi, 7, 'opacity="0.8"'))
    if acc:
        front.append(v_acc(acc))
    return b.head("".join(back)), b.head("".join(front))


def v_acc(acc):
    kind, col = (acc if isinstance(acc, tuple) else (acc, None))
    if kind == "clip":
        return part([poly([(48, -132), (84, -116), (80, -106), (44, -122)])], col or "#ff8fb1", darker(col or "#ff8fb1", 0.15), 3.5, 2)
    if kind == "bow":
        c = col or "#d81f3a"
        return ('<path d="M 60,-132 L 26,-156 L 28,-110 Z M 60,-132 L 96,-160 L 98,-112 Z" fill="%s" stroke="%s" stroke-width="4" stroke-linejoin="round"/>'
                '<circle cx="60" cy="-132" r="10" fill="%s" stroke="%s" stroke-width="4"/>' % (c, INK, darker(c, 0.2), INK))
    if kind == "headband":
        return ('<path d="M -96,-90 C -90,-170 90,-170 96,-90" stroke="%s" stroke-width="20" fill="none"/>'
                '<path d="M -96,-90 C -90,-170 90,-170 96,-90" stroke="%s" stroke-width="13" fill="none"/>' % (INK, col or "#b9a3e3"))
    if kind == "heart_band":
        return v_acc(("headband", col or "#ff8fb1")) + heart(46, -142, 16, "#e8467c", 3)
    if kind == "sweatband":
        return '<path d="M -98,-84 C -60,-104 60,-104 98,-84 L 98,-66 C 60,-86 -60,-86 -98,-66 Z" fill="%s" stroke="%s" stroke-width="4"/>' % (col or "#ff8a2a", INK)
    if kind == "flower":
        c = col or "#ffffff"
        return flower(76, -100, 22, c, "#ffd166", 5, 0.3, 2.5)
    if kind == "sparkle":
        return ('<path d="M 70,-128 l 6,14 l 14,6 l -14,6 l -6,14 l -6,-14 l -14,-6 l 14,-6 z" fill="#f2d16b" stroke="%s" stroke-width="3"/>'
                '<circle cx="50" cy="-112" r="5" fill="#fff6c8" stroke="%s" stroke-width="2"/>' % (INK, INK))
    if kind == "sun_hat":
        return ('<ellipse cx="0" cy="-118" rx="176" ry="38" fill="#e9c27a" stroke="%s" stroke-width="5"/>'
                '<path d="M -92,-122 C -90,-206 90,-206 92,-122 Z" fill="#e0b56a" stroke="%s" stroke-width="5"/>'
                '<path d="M -92,-138 C -40,-128 40,-128 92,-138 L 92,-122 C 40,-112 -40,-112 -92,-122 Z" fill="%s" stroke="%s" stroke-width="3"/>'
                '<path d="M -140,-112 C -80,-102 80,-102 140,-112" stroke="#c99a4e" stroke-width="3" fill="none"/>' % (INK, INK, col or "#ff8fb1", INK))
    if kind == "santa":
        return santa_hat(-1)
    if kind == "beanie":
        return beanie(col or "#7a2236", 1.0)
    return ""


def santa_hat(lean=1, wide=1.0):
    s = lean
    return ('<path d="M %d,-110 C %d,-190 %d,-236 %d,-222 C %d,-214 %d,-196 %d,-150 L %d,-110 Z" fill="#d81f3a" stroke="%s" stroke-width="5" stroke-linejoin="round"/>'
            '<circle cx="%d" cy="-218" r="18" fill="#fffdf6" stroke="%s" stroke-width="4"/>'
            '<path d="M %d,-126 C -40,-140 40,-140 %d,-126 L %d,-98 C 40,-112 -40,-112 %d,-98 Z" fill="#fffdf6" stroke="%s" stroke-width="5"/>'
            % (-96 * wide, -80 * wide, s * 20, s * 110, s * 120, s * 60, 60 * wide, 96 * wide, INK, s * 116, INK, -100 * wide, 100 * wide, 100 * wide, -100 * wide, INK))


def beanie(col, wide=1.0):
    return ('<path d="M %.0f,-96 C %.0f,-176 %.0f,-206 0,-206 C %.0f,-206 %.0f,-176 %.0f,-96 Z" fill="%s" stroke="%s" stroke-width="5"/>'
            '%s<path d="M %.0f,-112 L %.0f,-112 L %.0f,-84 L %.0f,-84 Z" fill="%s" stroke="%s" stroke-width="5" stroke-linejoin="round"/>'
            '<circle cx="0" cy="-214" r="22" fill="%s" stroke="%s" stroke-width="4"/>'
            % (-96 * wide, -94 * wide, -60 * wide, 60 * wide, 94 * wide, 96 * wide, col, INK,
               "".join(line("M %d,-120 L %d,-190" % (x, x * 0.8), darker(col, 0.2), 3) for x in (-60, -30, 0, 30, 60)),
               -100 * wide, 100 * wide, 100 * wide, -100 * wide, darker(col, 0.12), INK, lighter(col, 0.5), INK))


# ------------------------------------------------------------------ Abhishek's hairstyles
QUIFF = ("M -88,-46 C -96,-104 -78,-150 -40,-166 C -34,-184 -10,-190 4,-180 C 14,-200 46,-200 56,-180 C 76,-188 98,-170 92,-144 "
         "C 100,-120 96,-80 88,-48 C 82,-74 70,-92 50,-100 C 40,-90 24,-90 12,-98 C -4,-88 -26,-92 -36,-102 C -60,-96 -80,-76 -88,-46 Z")
BURNS = [[(-86, -50), (-84, -10), (-76, -10), (-76, -50)], [(86, -50), (84, -10), (76, -10), (76, -50)]]
NAPE = "M -86,-64 C -94,-10 -90,26 -74,48 L 74,48 C 90,26 94,-10 86,-64 Z"


def a_hair(b, style="quiff", hat=None):
    hair, sh, hi = b.hair, b.hair_sh, b.hair_hi
    back = [part([d_(NAPE)], hair, sh, cs=6)]
    front = []
    burns = [poly(p) for p in BURNS]
    if style == "quiff":
        front.append(part([d_(QUIFF)] + burns, hair, sh, cs=8, light=(0.6, -0.8)))
        for d in ("M -44,-150 C -24,-170 10,-176 40,-166", "M -20,-132 C 0,-150 30,-156 60,-146", "M 20,-176 C 34,-168 50,-160 66,-158",
                  "M -70,-110 C -60,-124 -48,-134 -30,-140"):
            front.append(line(d, hi, 4.5, 'opacity="0.9"'))
    elif style == "side_part":      # neat, combed to his left with a clean part
        front.append(part([d_("M -88,-46 C -96,-120 -60,-164 -2,-168 C 60,-170 100,-134 90,-50 C 86,-84 70,-112 40,-122 "
                              "C 10,-124 -20,-120 -40,-116 C -62,-110 -80,-86 -88,-46 Z")] + burns, hair, sh, cs=7, light=(0.6, -0.8)))
        front.append(line("M -40,-118 C -40,-140 -36,-156 -30,-166", darker(hair, 0.5), 3.5))
        for d in ("M -26,-146 C 0,-160 40,-156 70,-130", "M -20,-132 C 6,-142 40,-138 64,-116"):
            front.append(line(d, hi, 4.5, 'opacity="0.9"'))
    elif style == "pompadour":      # E3: tall glossy wave
        front.append(part([d_("M -88,-46 C -100,-120 -80,-176 -30,-198 C 10,-216 70,-210 94,-176 C 104,-150 100,-90 90,-50 "
                              "C 84,-86 68,-110 40,-120 C 0,-126 -40,-116 -60,-96 C -76,-80 -84,-62 -88,-46 Z")] + burns, hair, sh, cs=8, light=(0.6, -0.8)))
        for d in ("M -60,-170 C -20,-204 40,-206 80,-180", "M -40,-148 C 0,-176 50,-178 86,-150", "M -66,-120 C -40,-148 0,-152 40,-140"):
            front.append(line(d, hi, 5, 'opacity="0.9"'))
    elif style == "safa":           # E4: powder-blue turban with folds and a jewelled brooch (no feather)
        col = hat or "#a9c8e8"
        back.append(part([d_("M 70,-40 C 96,0 104,60 92,120 L 64,124 C 70,70 64,20 50,-20 Z")], col, darker(col, 0.15), 4, 3))
        front.append(part([poly(p) for p in BURNS], hair, sh, 4, 2))
        front.append(part([d_("M -98,-60 C -110,-150 -50,-210 4,-212 C 64,-214 116,-160 100,-60 C 70,-86 30,-96 0,-96 C -30,-96 -70,-86 -98,-60 Z")],
                          col, darker(col, 0.15), cs=8, light=(0.6, -0.8)))
        for i, d in enumerate(("M -96,-80 C -50,-120 40,-150 100,-118", "M -92,-110 C -40,-150 50,-176 94,-150", "M -76,-150 C -30,-186 40,-200 74,-184",
                               "M -100,-64 C -60,-90 40,-110 100,-80")):
            front.append(line(d, darker(col, 0.25), 4.5))
        front.append('<circle cx="-6" cy="-132" r="16" fill="#f4efe6" stroke="%s" stroke-width="4"/><circle cx="-6" cy="-132" r="7" fill="#7fb7e6"/>' % INK)
        front.append("".join('<circle cx="%.1f" cy="%.1f" r="4" fill="#fffaf0" stroke="%s" stroke-width="1.5"/>' % (
            -6 + 22 * math.cos(math.radians(a)), -132 + 22 * math.sin(math.radians(a)), INK) for a in range(0, 360, 45)))
    elif style == "crop":           # guests: a short crop, no quiff
        front.append(part([d_("M -88,-46 C -96,-120 -56,-160 0,-162 C 56,-160 96,-120 88,-46 C 80,-80 50,-104 0,-104 C -50,-104 -80,-80 -88,-46 Z")] + burns,
                          hair, sh, cs=6, light=(0.6, -0.8)))
        front.append(line("M -40,-148 C -10,-158 30,-156 60,-140", hi, 4, 'opacity="0.8"'))
    if style != "safa":
        if hat == "santa":
            front.append(santa_hat(1, 1.04))
        elif isinstance(hat, tuple) and hat[0] == "cap":
            front.append(cap(hat[1]))
        elif hat:
            front.append(beanie(hat, 1.04))
    return b.head("".join(back)), b.head("".join(front))


def cap(col):
    return ('<path d="M -92,-80 C -92,-170 92,-170 92,-80 Z" fill="%s" stroke="%s" stroke-width="5"/>'
            '<path d="M -96,-84 C -40,-100 60,-100 130,-76 C 110,-60 -40,-66 -96,-74 Z" fill="%s" stroke="%s" stroke-width="5"/>'
            '<circle cx="0" cy="-160" r="8" fill="%s" stroke="%s" stroke-width="3"/>' % (col, INK, darker(col, 0.2), INK, col, INK))


def facial_hair(kind, col):
    """beard / moustache for the guests (head units)"""
    if kind == "moustache":
        return '<path d="M -26,50 C -14,40 -4,44 0,48 C 4,44 14,40 26,50 C 14,58 4,54 0,52 C -4,54 -14,58 -26,50 Z" fill="%s"/>' % col
    if kind in ("short", "full"):
        r = 1.0 if kind == "short" else 1.25
        return ('<path d="M -80,-6 C -80,60 -50,%d 0,%d C 50,%d 80,60 80,-6 C 70,40 50,58 30,64 C 14,54 -14,54 -30,64 C -50,58 -70,40 -80,-6 Z" '
                'fill="%s" opacity="0.92"/>' % (100 * r, 112 * r, 100 * r, col) + facial_hair("moustache", col))
    return ""
