"""Faces and hair, copied from the owner's character sheet (reference/couple.png, 26 Dec 2026). Faces are written on the 5x
close-up of the sheet (Body.face), hair is traced from it (kit.TRACED), hats / earrings / beards use head units (the face
is ~160 wide, centred on 0,0; Body.head).

Face layers are identity (base/): head, eyes_*, brows_*, mouth_*, blush. Hair and earrings change per outfit
(hair_front / hair_back / jewellery_head), the face never does.
"""
import math

from kit import INK, P, EYES, MOUTHS, TRACED, circ, d_, ell, heart, ink_of, line, mix, nid, part, poly, flower, lighter, darker, traced, warp


# ================================================================== faces (written on the 5x close-up of the sheet, Body.face)
# his: face, ears, nose; hers likewise. The whole face is a few degrees tilted on the sheet and stays so.
A_FACE = "M236 600 L236 770 Q240 900 262 1010 Q285 1130 350 1200 Q440 1290 520 1312 Q585 1328 650 1306 Q720 1280 790 1212 Q850 1130 868 1020 Q882 900 884 760 L872 560 Q860 430 700 420 L400 420 Q240 440 236 600 Z"
A_EAR_L = "M238 830 Q200 800 160 832 Q124 870 132 940 Q146 1020 196 1068 Q236 1098 276 1084 L262 900 Z"
A_EAR_R = "M880 1052 Q925 1060 958 1008 Q996 930 994 862 Q988 800 950 782 Q910 776 890 830 L872 960 Z"
V_FACE = "M303 700 Q318 840 360 950 Q410 1050 500 1105 Q590 1165 650 1176 Q710 1168 780 1110 Q870 1040 912 940 Q940 830 940 690 Q936 540 850 430 L760 330 L560 330 L420 400 Q300 480 303 700 Z"
V_EAR_L = "M262 775 Q236 840 252 892 Q272 950 345 975 L352 930 L305 780 Z"
V_EAR_R = "M948 730 Q970 690 1006 690 Q1046 706 1042 762 Q1034 850 990 890 Q960 916 934 918 L926 880 Z"

GEO = {   # tilt, centre between the eyes, eye half distance, brow drops, mouth centre, cheeks
    True: {"tilt": -4.6, "mid": (568, 852), "dx": 158, "mouth": (584, 1116), "cheek": ((365, 1015), (795, 985)), "ms": 1.12},
    False: {"tilt": -6.8, "mid": (633, 772), "dx": 170, "mouth": (651, 1008), "cheek": ((445, 908), (830, 866)), "ms": 1.0}}


def _p(pts):
    return " ".join("%.1f %.1f" % q for q in pts)


def eye(girl, iris, mood, side, ink="#0f0b0a"):
    """one eye on a level face, centred on 0,0, its outer corner on +x (side -1 is mirrored by the caller)
    look_l = the character looks to the own left (the viewer's right)"""
    skin_line = "#a8623a"
    if girl:
        inner, outer, top, bot, wing = (-93, 40), (86, -8), -57, 62, (137, -52)
    else:
        inner, outer, top, bot, wing = (-91, 34), (96, -4), -57, 60, None
    if mood == "happy":                                   # laughing: closed into an upward arc
        o = '<path d="M%s Q%s %s Q%s %s Z" fill="%s"/>' % (_p([(inner[0], 30)]), _p([(0, -92 if girl else -82)]), _p([(outer[0] + 6, 20)]), _p([(0, -48 if girl else -46)]),
                                                         _p([(inner[0], 30)]), ink)
        if girl:
            o += '<path d="M84 14 Q112 4 132 -26 Q128 14 92 30 Z M66 -14 Q88 -26 100 -48 Q100 -18 80 0 Z" fill="%s"/>' % ink
        return o
    if mood == "closed":
        o = '<path d="M%s Q%s %s Q%s %s Z" fill="%s"/>' % (_p([(inner[0], 20)]), _p([(0, 84)]), _p([(outer[0] + 5, 12)]), _p([(0, 50)]), _p([(inner[0], 20)]), ink)
        if girl:
            o += '<path d="M84 18 Q112 22 136 4 Q124 40 88 34 Z M52 44 Q74 58 94 58 Q74 70 44 56 Z" fill="%s"/>' % ink
        o += '<path d="M-60 -18 Q0 -44 62 -24" stroke="%s" stroke-width="6" fill="none" opacity="0.5" stroke-linecap="round"/>' % skin_line
        return o
    a = {"half": 0.30, "wide": 1.24, "down": 0.62, "soft": 0.92, "sparkle": 1.06}.get(mood, 1.0)      # upper lid height
    lo = {"soft": 0.52, "wide": 1.14, "down": 0.82}.get(mood, 1.0)                                  # lower lid
    top *= a
    bot *= lo
    if mood == "half":
        top = 4
    ix, iy, r = -14, 0, 51
    if mood in ("look_l", "look_r"):
        ix = {"look_l": 30, "look_r": -44}[mood] * 1.0 if side > 0 else {"look_l": -44, "look_r": 30}[mood] * 1.0
    if mood == "down":
        iy = 22
    if mood == "soft":
        iy = -8
    if mood == "wide":
        r = 46
    if mood in ("sparkle", "teary"):
        r = 56
    if mood == "half":
        iy = 20
    white = "M%s C%s C%s Z" % (_p([inner]), _p([(-80, top * 1.10), (40, top * 1.36), outer]), _p([(66, bot * 1.02), (-34, bot * 1.32), inner]))
    cid = nid("ey")
    s = side                                             # catchlights stay on the viewer's left on both eyes
    o = ['<clipPath id="%s"><path d="%s"/></clipPath><path d="%s" fill="#fffefb"/><g clip-path="url(#%s)">' % (cid, white, white, cid)]
    o.append('<circle cx="%d" cy="%d" r="%d" fill="#2b150c"/><circle cx="%d" cy="%d" r="%.1f" fill="%s"/>' % (ix, iy, r, ix, iy, r - 4.5, iris))
    o.append('<path d="M%.1f %.1f A%.1f %.1f 0 0 0 %.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" opacity="0.8"/>' % (
        ix - r * 0.78, iy + r * 0.28, r * 0.84, r * 0.84, ix + r * 0.78, iy + r * 0.28, ix, iy + r * 0.72, ix - r * 0.78, iy + r * 0.28, mix(iris, "#d08a4e", 0.45)))
    o.append('<circle cx="%d" cy="%d" r="%.1f" fill="#0c0706"/>' % (ix, iy - 2, r * 0.52))
    o.append('<path d="%s" fill="none" stroke="#6b4a3c" stroke-width="24" opacity="0.15" transform="translate(0,-4)"/>' % ("M%s C%s" % (_p([inner]), _p([(-80, top * 1.10), (40, top * 1.36), outer]))))
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff"/>' % (ix - s * r * 0.34, iy - r * 0.42 + (8 if mood == "half" else 0), r * 0.27))
    if mood == "sparkle":
        x, y = ix + s * r * 0.36, iy + r * 0.30
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % (x, y, r * 0.17))
        x, y = ix - s * r * 0.30, iy - r * 0.40
        o.append('<path d="M%.1f %.1f l7 17 l17 7 l-17 7 l-7 17 l-7 -17 l-17 -7 l17 -7 z" fill="#fff"/>' % (x, y - 24))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" opacity="0.9"/>' % (ix - s * r * 0.5, iy + r * 0.42, r * 0.1))
    if mood == "teary":
        o.append('<path d="M-90 %.1f Q0 %.1f 92 %.1f L92 90 L-90 90 Z" fill="#cdeaff" opacity="0.8"/>' % (bot * 0.72, bot * 0.60, bot * 0.62))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % (ix + r * 0.4, iy + r * 0.45, r * 0.15, ix - r * 0.45, iy + r * 0.55, r * 0.1))
    o.append("</g>")
    # lower lid: a fine line, bolder when the eye smiles
    o.append('<path d="M%s C%s" stroke="%s" stroke-width="%s" fill="none" stroke-linecap="round"/>' % (_p([(outer[0] - 6, outer[1] + 12)]), _p([(62, bot * 1.02), (-34, bot * 1.32), inner]), ink,
                                                                                               "9" if mood == "soft" else "5.5"))
    if mood == "soft":
        o.append('<path d="M-52 %.1f Q0 %.1f 56 %.1f" stroke="%s" stroke-width="5" fill="none" opacity="0.55" stroke-linecap="round"/>' % (bot + 24, bot + 34, bot + 16, skin_line))
    # upper lid: a tapered lash line, thick over the iris
    th = 32 if girl else 25
    if mood == "half":
        o.append('<path d="M%s C%s L%s C%s Z" fill="%s"/>' % (_p([(inner[0] - 2, inner[1])]), _p([(-60, -6), (40, -10), (outer[0] + 6, outer[1])]), _p([(outer[0], outer[1] + 8)]),
                                                         _p([(44, 14), (-56, 18), inner]), ink))
        o.append('<path d="M-70 -30 Q0 -72 80 -36" stroke="%s" stroke-width="6" fill="none" opacity="0.6" stroke-linecap="round"/>' % skin_line)
    else:
        o.append('<path d="M%s C%s C%s C%s Z" fill="%s"/>' % (_p([(inner[0] - 5, inner[1] + 6)]), _p([(-88, top * 1.10 - th * 0.75), (46, top * 1.36 - th * 1.25), (outer[0] + (20 if girl else 15), outer[1] - 6)]),
                                                        _p([(outer[0] - 2, outer[1] + 14), (outer[0] - 8, outer[1] - 4), (outer[0] - 8, outer[1] - 4)]), _p([(36, top * 1.36 + 3), (-76, top * 1.10 + 3), (inner[0] + 4, inner[1] - 2)]), ink))
        if girl:
            o.append('<path d="M-56 %.1f Q4 %.1f 70 %.1f" stroke="%s" stroke-width="6" fill="none" opacity="0.55" stroke-linecap="round"/>' % (top - 34, top - 58, top * 0.92 - 28, skin_line))
    if girl:                                             # the lash line runs out into a wing, with two small lashes on it
        k = 0.42 if mood == "half" else max(0.55, min(1.12, top / -57.0))

        def q(d):
            return " ".join("%.1f %.1f" % (x, 6 + (y - 6) * k) for x, y in d)
        o.append('<path d="M%s C%s C%s C%s Z" fill="%s"/>' % (q([(24, -84)]), q([(66, -82), (96, -50), (138, -54)]), q([(124, -34), (112, -10), (92, 6)]), q([(88, -20), (60, -50), (24, -62)]), ink))
        if mood != "half":
            o.append('<path d="M%s Q%s Q%s Z" fill="%s"/>' % (q([(58, -72)]), q([(82, -70), (102, -82)]), q([(100, -66), (104, -50)]), ink))
    else:
        o.append('<path d="M%s Q%s %s Q%s %s Z" fill="%s"/>' % (_p([(outer[0] - 10, outer[1] - 14)]), _p([(outer[0] + 6, outer[1] - 8)]), _p([(outer[0] + 13, outer[1] - 3)]),
                                                              _p([(outer[0] + 2, outer[1] + 4)]), _p([(outer[0] - 5, outer[1] + 14)]), ink))
    if mood == "teary":
        o.append('<path d="M%.1f %.1f q-17 28 0 38 q17 -10 0 -38 z" fill="#a9dcff" stroke="#4a86b5" stroke-width="4"/>' % (outer[0] - 22, bot * 0.72))
    return "".join(o)


BROW = {True: ("M272 760 Q280 694 370 674 Q430 664 476 672 Q490 688 476 708 Q410 704 345 720 Q298 733 272 760 Z",
               "M628 662 Q640 654 700 655 Q790 655 825 688 Q845 710 846 730 Q800 702 740 700 Q690 698 640 702 Q628 690 628 662 Z"),
        False: ("M325 688 Q335 625 405 606 Q468 594 512 611 Q522 622 512 630 Q450 626 400 636 Q352 648 325 688 Z",
                "M694 609 Q690 592 730 576 Q790 556 840 576 Q880 595 896 623 Q850 600 800 594 Q745 592 706 611 Q698 614 694 609 Z")}
BROW_C = {True: ((375, 700), (735, 685)), False: ((420, 632), (795, 593))}
# mood -> for the viewer-left / viewer-right brow: (up, inner end up) in close-up pixels
BROWS = {"neutral": ((0, 0), (0, 0)), "up": ((40, 4), (40, 4)), "sad": ((16, 46), (16, 46)), "angry": ((-22, -52), (-22, -52)), "playful": ((-4, -16), (48, 6)),
         "frown": ((-14, -30), (-14, -30)), "soft": ((20, 24), (20, 24))}


def _brows(girl, mood, col):
    out = []
    for i, sx in enumerate((-1, 1)):
        up, inn = BROWS[mood][i]
        cx, cy = BROW_C[not girl][i]
        a = math.degrees(math.atan2(inn, 105)) * (1 if sx > 0 else -1)            # inner end up: the brow turns outward-down
        up = up * (0.8 if not girl and up < 0 else 1.0)
        out.append('<path d="%s" fill="%s" transform="translate(0,%.1f) rotate(%.2f %.1f %.1f)"/>' % (BROW[not girl][i], col, -up, a, cx, cy))
    return "".join(out)


def _open(w, top, bot, corner=0.0, teeth=True, tongue=0.55, lip=None, ink="#3b1a10"):
    """an open mouth around 0,0: w = width, top / bot = how far the lips go up / down, corner = how much the corners rise"""
    x = w / 2
    d = "M%.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f C%.1f %.1f %.1f %.1f %.1f %.1f Z" % (-x, -corner, -x * 0.5, -top, x * 0.5, -top, x, -corner, x * 0.82, bot * 1.3, -x * 0.82, bot * 1.3, -x, -corner)
    cid = nid("mo")
    o = []
    if lip:                                              # her lips follow the opening
        o.append('<path d="%s" fill="%s" stroke="%s" stroke-width="19" stroke-linejoin="round"/>' % (d, lip, lip))
        o.append('<path d="M%.1f %.1f Q0 %.1f %.1f %.1f" stroke="%s" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.8"/>' % (
            -x * 0.36, bot + 12, bot + 18, x * 0.36, bot + 12, lighter(lip, 0.45)))
    o.append('<clipPath id="%s"><path d="%s"/></clipPath><path d="%s" fill="#5a1d17"/><g clip-path="url(#%s)">' % (cid, d, d, cid))
    if tongue:
        o.append('<ellipse cx="0" cy="%.1f" rx="%.1f" ry="%.1f" fill="#d8655f"/>' % (bot * (1.42 - tongue), x * 0.66, bot * 0.56))
    if teeth:
        h = min(26.0, (top * 0.5 + bot) * 0.36)
        o.append('<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f Q0 %.1f %.1f %.1f Z" fill="#fffdf8"/>' % (-x, -top - 9, x, -top - 9, x, -corner * 0.5 + h * 0.2, -top * 0.72 + h * 1.5 + 4, -x, -corner * 0.5 + h * 0.2))
    o.append("</g>")
    o.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round"/>' % (d, ink, 8 if lip else 10))
    return "".join(o)


def mouth(kind, lip=None, ink="#4a2212"):
    """every mouth, around 0,0 on a level face (close-up pixels). lip = her lip colour (None for him)"""
    def ln(d, w=10, col=ink, op=1.0):
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"/>' % (d, col, w, op)

    def lips(w, up=13.0, dn=34.0, sag=14.0):
        """closed lips: the upper one darker with a cupid's bow, the lower one fuller with a light"""
        if not lip:
            return ln("M-30 %.1f Q0 %.1f 30 %.1f" % (sag + 42, sag + 50, sag + 42), 7, "#b8683f", 0.5)
        x = w / 2
        return ('<path d="M%.1f 0 Q%.1f %.1f %.1f %.1f Q0 %.1f %.1f %.1f Q%.1f %.1f %.1f 0 Q0 %.1f %.1f 0 Z" fill="%s"/>' % (
                    -x, -x * 0.5, -up * 0.6, -14, -up + sag * 0.4, -up + sag * 0.9, 14, -up + sag * 0.4, x * 0.5, -up * 0.6, x, sag * 2 + 2, -x, darker(lip, 0.13)) +
                '<path d="M%.1f 5 Q0 %.1f %.1f 5 Q%.1f %.1f 0 %.1f Q%.1f %.1f %.1f 5 Z" fill="%s"/>' % (-x * 0.82, sag * 2 + 4, x * 0.82, x * 0.5, dn + 10, dn + 10, -x * 0.5, dn + 10, -x * 0.82, lip) +
                '<path d="M-14 %.1f Q6 %.1f 26 %.1f" stroke="%s" stroke-width="6" fill="none" stroke-linecap="round" opacity="0.8"/>' % (dn - 2, dn + 2, dn - 6, lighter(lip, 0.5)))
    if kind == "smile":
        if lip:
            return lips(176, 13, 34, 15) + ln("M-106 -14 Q-58 22 0 22 Q58 22 106 -14", 7)
        return ln("M-134 -10 Q-70 24 0 25 Q70 24 134 -10", 10) + ln("M-134 -10 l0 1", 14) + ln("M134 -10 l0 1", 14) + ln("M-28 68 Q0 76 28 68", 7, "#b8683f", 0.45)
    if kind == "small":
        return (lips(108, 12, 30, 10) + ln("M-62 -6 Q0 24 62 -6", 7)) if lip else ln("M-66 0 Q0 32 66 0", 10) + ln("M-20 62 Q0 68 20 62", 6, "#b8683f", 0.4)
    if kind == "X":
        return (lips(150, 12, 32, 9) + ln("M-84 -2 Q0 20 84 -2", 7)) if lip else ln("M-92 4 Q0 26 92 4", 10) + ln("M-26 58 Q0 65 26 58", 7, "#b8683f", 0.45)
    if kind == "A":
        return (lips(136, 9, 26, 5) + ln("M-76 4 Q0 14 76 4", 8)) if lip else ln("M-78 10 Q0 17 78 10", 12) + ln("M-26 50 Q0 56 26 50", 7, "#b8683f", 0.45)
    if kind == "B":
        return _open(150, 6, 30, 4, True, 0, lip)
    if kind == "C":
        return _open(148, 16, 58, 2, True, 0.6, lip)
    if kind == "D":
        return _open(166, 26, 96, 4, True, 0.6, lip)
    if kind == "E":
        return _open(116, 30, 70, -10, False, 0.5, lip)
    if kind == "F":
        return _open(66, 22, 36, -8, False, 0, lip or "#c97a52")
    if kind == "G":
        return _open(140, 10, 18, 0, True, 0, lip) + ln("M-52 24 Q0 34 52 24", 14, lip or "#c97a52")
    if kind == "H":
        return _open(142, 20, 64, 2, True, 0.95, lip)
    if kind == "laugh":
        return _open(232, 4, 112, 34, True, 0.5, lip) + ln("M-126 -30 Q-122 -46 -110 -48", 8) + ln("M126 -30 Q122 -46 110 -48", 8)
    if kind == "grin":
        return _open(226, -8, 66, 28, True, 0.42, lip) + ln("M-124 -24 Q-120 -40 -108 -42", 8) + ln("M124 -24 Q120 -40 108 -42", 8)
    if kind == "smirk":
        b = '<g transform="rotate(-7) translate(10,4)">%s</g>' % lips(140, 12, 30, 8) if lip else ln("M-10 56 Q18 60 44 48", 7, "#b8683f", 0.45)
        return b + ln("M-84 14 Q10 36 98 -24", 8 if lip else 10) + ln("M92 -40 Q112 -28 108 -8", 7)
    if kind == "o":
        return ('<ellipse cx="0" cy="26" rx="52" ry="66" fill="%s"/>' % lip if lip else "") + '<ellipse cx="0" cy="26" rx="40" ry="54" fill="#5a1d17" stroke="#3b1a10" stroke-width="9"/>' \
            '<ellipse cx="0" cy="58" rx="25" ry="17" fill="#d8655f"/>'
    if kind == "pout":
        if lip:
            return '<path d="M-58 24 Q-30 -10 -10 2 Q0 8 10 2 Q30 -10 58 24 Q0 6 -58 24 Z" fill="%s"/><path d="M-46 24 Q0 10 46 24 Q34 58 0 58 Q-34 58 -46 24 Z" fill="%s"/>' % (darker(lip, 0.13), lip) + \
                ln("M-64 28 Q0 -2 64 28", 7) + ln("M-14 46 Q6 50 20 42", 6, lighter(lip, 0.5), 0.8)
        return ln("M-70 34 Q0 -18 70 34", 10) + ln("M-34 58 Q0 46 34 58", 7, "#b8683f", 0.6)
    if kind == "wavy":
        return (lips(140, 10, 30, 6) if lip else "") + ln("M-86 10 q22 -26 43 0 q21 26 43 0 q21 -26 43 0 q21 24 43 0", 9)
    return ""


def face_layers(b, girl, specs=None):
    """head, eyes_*, brows_*, mouth_*, blush for one character (b = kit.Body); specs = glasses for him (default: his
    own rounded rectangular pair), None / "round" / "rect" for guests"""
    L = {}
    G = GEO[not girl]
    sk, sh = b.skin, b.skin_sh
    ink = ink_of(sk)
    nose = darker(sk, 0.42)

    def shp(d, w=26):
        return '<path d="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (d, sk, ink, w)

    def ln(d, w, col, op=1.0):
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"/>' % (d, col, w, op)
    o = []
    if girl:
        for e in (V_EAR_L, V_EAR_R):
            o.append(shp(e, 20) + '<path d="%s" fill="%s"/>' % (e, sk))
        o.append('<path d="M268 822 Q262 860 278 892 Q300 922 338 926 Q318 900 310 868 Q292 838 268 822 Z M1008 716 Q980 740 962 780 L956 860 Q980 850 996 822 Q1000 800 985 780 Q1010 752 1008 716 Z" fill="%s" opacity="0.75"/>' % sh)
        o.append(ln("M268 812 Q300 850 306 880 Q316 910 338 928", 5, nose, 0.8) + ln("M1008 712 Q976 734 962 776 Q990 780 994 812 Q990 850 956 864", 5, nose, 0.8))
        o.append(shp(V_FACE, 24) + '<path d="%s" fill="%s"/>' % (V_FACE, sk))
        o.append(K_clip(V_FACE, '<path d="M300 560 Q340 560 420 520 Q560 470 676 380 L720 400 Q800 460 860 520 Q930 600 944 720 L960 400 L280 380 Z" fill="%s" opacity="0.30"/>' % sh))
        o.append('<g opacity="0.55"><path d="M392 928 Q440 880 494 908 Q470 930 392 928 Z M776 888 Q826 838 884 854 Q860 886 776 888 Z" fill="#ee8a68" opacity="0.55"/>%s</g>' % "".join(
            ln("M%d %d L%d %d" % (x, y, x + 26, y - 34), 8, "#e8795a", 0.8) for x, y in ((404, 924), (434, 924), (464, 922), (788, 884), (818, 882), (848, 878))))
        o.append(ln("M619 874 Q604 900 598 922", 6, nose, 0.55))
        o.append('<path d="M596 918 Q606 946 634 952 Q640 948 636 942 Q622 938 612 926 Q604 918 596 918 Z M652 942 Q660 928 680 928 Q672 942 652 942 Z" fill="%s"/>' % nose)
        o.append('<path d="M640 1062 Q656 1068 676 1060" stroke="%s" stroke-width="7" fill="none" stroke-linecap="round" opacity="0.6"/>' % sh)
    else:
        for e in (A_EAR_L, A_EAR_R):
            o.append(shp(e, 22) + '<path d="%s" fill="%s"/>' % (e, sk))
        o.append('<path d="M176 868 Q196 880 206 912 Q214 936 190 960 Q200 1000 246 1014 L244 940 Q226 880 196 866 Z M962 826 Q930 832 912 880 Q930 910 916 950 Q900 980 886 984 Q926 978 936 930 Q940 900 928 880 Q940 850 960 868 Z" fill="%s" opacity="0.85"/>' % sh)
        o.append(ln("M160 884 Q176 860 200 872 Q232 900 240 936", 7, nose, 0.8) + ln("M206 916 Q212 940 190 958 Q206 1004 250 1016", 7, nose, 0.8))
        o.append(ln("M962 826 Q920 838 904 884 Q924 912 912 950 Q900 978 886 986", 7, nose, 0.8))
        o.append(shp(A_FACE, 26) + '<path d="%s" fill="%s"/>' % (A_FACE, sk))
        o.append(K_clip(A_FACE, '<path d="M236 620 L244 596 Q300 520 440 486 L700 484 L800 470 L850 560 L870 400 L236 400 Z" fill="%s" opacity="0.8"/>' % sh))
        o.append('<path d="M404 726 Q470 712 486 706 Q506 730 514 768 Q480 752 420 754 Q440 746 404 726 Z M618 758 Q620 720 650 708 L716 712 Q690 730 700 744 Q660 742 618 758 Z" fill="%s" opacity="0.5"/>' % sh)
        o.append(ln("M534 880 Q524 930 526 968", 7, sh, 0.7) + '<path d="M612 898 Q640 960 636 1016 Q618 960 606 930 Z" fill="%s" opacity="0.75"/>' % nose)
        o.append('<path d="M514 1022 Q530 1050 556 1054 Q572 1076 590 1076 Q612 1070 622 1054 Q636 1046 630 1034 Q616 1040 604 1036 Q596 1050 584 1050 Q562 1030 540 1034 Q528 1036 514 1022 Z" fill="%s" opacity="0.6"/>' % sh)
        o.append('<path d="M530 1040 Q544 1028 562 1040 Q556 1052 540 1050 Z M600 1050 Q606 1034 630 1034 Q624 1050 600 1050 Z" fill="%s"/>' % nose)
        if specs is None or specs:
            o.append('<ellipse cx="365" cy="1022" rx="36" ry="13" fill="#e8795a" opacity="0.22"/><ellipse cx="795" cy="994" rx="34" ry="12" fill="#e8795a" opacity="0.22"/>')
    L["head"] = b.face("".join(o))
    mx, my = G["mid"]

    def level(inner, c, s=1.0):
        return '<g transform="translate(%.1f,%.1f) rotate(%.1f) scale(%.3f)">%s</g>' % (c[0], c[1], G["tilt"], s, inner)
    for k in EYES:
        e = ""
        for sx in (-1, 1):
            m = ("happy" if sx > 0 else "open") if k == "wink" else k
            e += '<g transform="translate(%d,0) scale(%d,1)">%s</g>' % (sx * G["dx"], sx, eye(girl, b.iris, m, sx))
        e = level(e, (mx, my))
        if (specs if specs is not None else ("own" if not girl else None)):
            e += glasses(girl) if (specs or "own") in ("own", "rect") else round_glasses(girl)
        L["eyes_" + k] = b.face(e)
    col = darker(b.hair, 0.1)
    for k in BROWS:
        L["brows_" + k] = b.face(_brows(girl, k, col))
    for k in MOUTHS:
        L["mouth_" + k] = b.face(level(mouth(k, b.lip), G["mouth"], G["ms"]))
    bl = ""
    for (cx, cy) in G["cheek"]:
        bl += '<ellipse cx="%d" cy="%d" rx="74" ry="40" fill="#ee5f55" opacity="0.42"/>' % (cx, cy)
        bl += "".join(ln("M%d %d l24 -40" % (cx + dx, cy + 20), 9, "#d9473f", 0.75) for dx in (-46, -14, 18))
    L["blush"] = b.face(bl)
    return L


def K_clip(d, inner):
    cid = nid("fc")
    return '<clipPath id="%s"><path d="%s"/></clipPath><g clip-path="url(#%s)">%s</g>' % (cid, d, cid, inner)


def round_glasses(girl=False):
    g = "#2b2523"
    dy, r = (-70, 108) if girl else (0, 122)
    xs = ((462, 795), (806, 755)) if girl else ((400, 876), (738, 850))
    o = "".join('<circle cx="%d" cy="%d" r="%d" fill="#dff1ff" fill-opacity="0.14" stroke="%s" stroke-width="15"/>' % (x, y, r, g) for x, y in xs)
    (x1, y1), (x2, y2) = xs
    return o + '<path d="M%d %d Q%d %d %d %d" stroke="%s" stroke-width="15" fill="none"/>' % (x1 + r, y1 - 12, (x1 + x2) / 2, min(y1, y2) - 40, x2 - r, y2 - 8, g)


def glasses(girl=False):
    """his glasses, off the sheet"""
    g, hi = "#1f1c1d", "#3f3a3b"
    lens = ("M262 806 Q262 782 292 777 Q400 758 494 778 Q526 786 524 822 L515 925 Q508 972 452 982 Q380 990 325 986 Q288 982 278 942 Z",
            "M606 818 Q606 772 650 763 Q750 746 846 752 Q872 754 870 792 L854 920 Q846 954 800 962 Q730 970 672 966 Q634 958 625 915 Z")
    o = ['<path d="%s" fill="#ffe9c9" fill-opacity="0.03" stroke="%s" stroke-width="22" stroke-linejoin="round"/>' % (d, g) for d in lens]
    o += ['<path d="%s" fill="none" stroke="%s" stroke-width="5" transform="translate(-2,-3)"/>' % (d, hi) for d in lens]
    o.append('<path d="M522 818 Q566 806 612 814 L612 838 Q566 832 522 840 Z" fill="%s"/>' % g)
    o.append('<path d="M272 778 L224 796 Q216 806 224 832 L262 838 Z M862 752 L900 760 Q912 768 904 790 L872 800 Z" fill="%s"/>' % g)
    s = "".join(o)
    return '<g transform="translate(75,-60) scale(0.985)">%s</g>' % s if girl else s


# ------------------------------------------------------------------ earrings (sheet pixels: they hang from her ear lobes)
def earrings(b, kind, col="#d9a431", gem="#ffffff"):
    o = []
    ink = darker(col, 0.62)
    for x, y in ((698.0, 338.0), (823.0, 325.5)):
        if kind == "hoop":                                 # the little gold drops of the sheet
            o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s" stroke="%s" stroke-width="1.6"/><ellipse cx="%.1f" cy="%.1f" rx="5.6" ry="6" fill="%s" stroke="%s" stroke-width="2"/>'
                     '<ellipse cx="%.1f" cy="%.1f" rx="1.7" ry="2.3" fill="#ffe9a8"/>' % (x, y, col, ink, x, y + 8, col, ink, x - 1.8, y + 6))
        elif kind == "stud_heart":
            o.append(heart(x, y + 3, 5.4, "#d42a44", 1.4))
        elif kind == "jhumka":                             # dome + bead fringe
            o.append('<circle cx="%.1f" cy="%.1f" r="3" fill="%s" stroke="%s" stroke-width="1.4"/>' % (x, y, col, ink))
            o.append('<path d="M%.1f %.1f Q%.1f %.1f %.1f %.1f Z" fill="%s" stroke="%s" stroke-width="1.7"/>' % (x - 8.5, y + 16, x, y - 6, x + 8.5, y + 16, col, ink))
            o.append("".join('<circle cx="%.1f" cy="%.1f" r="2.1" fill="%s" stroke="%s" stroke-width="0.7"/>' % (x + dx, y + 19, gem, ink) for dx in (-6.6, -2.2, 2.2, 6.6)))
        elif kind == "tassel":                             # colourful beaded tassels (E2)
            cols = ["#ff4d8d", "#ffc93c", "#2bb3a5", "#7b5cff"]
            o.append("".join('<path d="M%.1f %.1f L%.1f %.1f" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % (x + dx, y + 4, x + dx * 1.5, y + 25, c) for dx, c in zip((-4.4, -1.5, 1.5, 4.4), cols)))
            o.append('<circle cx="%.1f" cy="%.1f" r="4.6" fill="%s" stroke="%s" stroke-width="1.5"/>' % (x, y + 1, col, ink))
        elif kind == "chandbali":                          # crescent with pearls (E3)
            o.append('<path d="M%.1f %.1f A12 12 0 0 0 %.1f %.1f A8.4 8.4 0 0 1 %.1f %.1f Z" fill="%s" stroke="%s" stroke-width="1.6"/>' % (x - 12, y + 6, x + 12, y + 6, x - 12, y + 6, col, ink))
            o.append("".join('<circle cx="%.1f" cy="%.1f" r="2.2" fill="#fffaf0" stroke="%s" stroke-width="0.7"/>' % (
                x + 13.6 * math.cos(math.radians(a)), y + 6 + 13.6 * math.sin(math.radians(a)), ink) for a in range(20, 170, 30)))
        elif kind == "stud":
            o.append('<circle cx="%.1f" cy="%.1f" r="3.9" fill="%s" stroke="%s" stroke-width="1.4"/><circle cx="%.1f" cy="%.1f" r="1.1" fill="#fff"/>' % (x, y + 1, col, ink, x - 1.2, y - 0.4))
    return b.sheet("".join(o))


# ------------------------------------------------------------------ traced hair
def ramp(b, girl):
    """six hair tones (outline, base, four lights) from the body's hair colour"""
    h = b.hair
    return [darker(h, 0.34 if girl else 0.2), h if girl else mix(h, b.hair_hi, 0.16)] + [mix(h, b.hair_hi, k) for k in ((0.28, 0.55, 0.85, 1.15) if girl else (0.38, 0.62, 0.88, 1.15))]


def strands(name, cols, f=None):
    """the traced light on the hair, optionally moved by f(x, y)"""
    out = []
    for i in range(5):
        d = TRACED[name].get("l%d" % i)
        if d:
            out.append('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (warp(d, f) if f else d, cols[min(i + 1, 5)]))
    return "".join(out)


def hair_shape(name, cols, f=None):
    d = TRACED[name]["shape"]
    return '<path d="%s" fill="%s" fill-rule="evenodd"/>' % (warp(d, f) if f else d, cols[0])


def styled(d, cols, inner="", w=5.2):
    """a hand-drawn hair mass (sheet pixels) with strands clipped into it"""
    cid = nid("hs")
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/><clipPath id="%s"><path d="%s"/></clipPath>'
            '<g clip-path="url(#%s)">%s</g><path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>'
            % (d, cols[1], cols[0], w, cid, d, cid, inner, d, cols[0], w * 0.55))


def locks(ds, col, w=2.2, op=0.9):
    return "".join('<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" opacity="%.2f"/>' % (d, col, w, op) for d in ds)


# ------------------------------------------------------------------ her hairstyles: (hair_back, hair_front)
# the crown with her side-swept parting, combed back over the ears (every tied style)
TIED = ("M681 306 C664 282 660 232 680 202 C700 172 738 160 768 166 C780 168 788 173 793 178 C822 184 840 214 842 246 C844 262 842 274 838 284 "
        "C828 278 822 268 817 256 C812 244 800 236 790 232 C780 229 770 226 765 221 C750 238 722 246 706 254 C694 262 690 274 690 288 C689 296 686 302 681 306 Z")
TIED_BACK = "M676 300 C656 250 670 180 752 170 C836 172 856 240 838 300 Q834 316 822 326 L692 336 Q680 320 676 300 Z"


def v_hair(b, style="bob", acc=None, ear="hoop", ear_col="#d9a431"):
    c = ramp(b, True)
    back, front = [], []
    over = ""
    fill = '<path d="M690 240 L826 240 L850 300 L853 372 L800 394 L720 396 L668 380 L664 300 Z" fill="%s"/>' % darker(b.hair, 0.22)
    if style in ("bob", "long", "bouffant"):
        f = None
        if style == "long":                               # the same head of hair, falling below the shoulders
            def f(x, y):
                t = max(0.0, y - 300) / 100.0
                return x + (x - 752) * -0.10 * min(1.0, t), y + 108 * t
            fill = '<path d="M690 250 L820 250 L842 300 L850 480 L668 480 L668 320 Z" fill="%s"/>' % darker(b.hair, 0.22)
        elif style == "bouffant":                         # volume on top, ends flipped out
            def f(x, y):
                up = max(0.0, 260 - y) / 100.0
                fl = max(0.0, y - 345) / 55.0
                return x + (x - 752) * (0.10 * up + 0.16 * fl * fl), y - 24 * up - 10 * fl * fl
        whole = hair_shape("girl_hair", c, f) + strands("girl_hair", c, f)
        back.append(b.sheet(fill + whole))
        # in front of the face and shoulders: everything but the lengths that hang behind the neck
        cid = nid("hf")
        lo = 700 if style == "long" else 420
        cut = "M600 60 L920 60 L920 %d L828 %d L826 352 L842 330 L838 280 L740 250 L676 300 L684 345 L692 368 L692 %d L600 %d Z" % (lo, lo, lo, lo)
        front.append(b.sheet('<clipPath id="%s"><path d="%s"/></clipPath><g clip-path="url(#%s)">%s</g>' % (cid, cut, cid, whole)))
        if style == "bouffant":
            over = ('<path d="M660 214 C690 158 812 158 846 210" stroke="%s" stroke-width="15" fill="none"/><path d="M660 214 C690 158 812 158 846 210" stroke="#1d1a1f" stroke-width="10" fill="none"/>'
                    '<path d="M684 188 C712 166 780 162 812 180" stroke="#5a525c" stroke-width="2.5" fill="none"/>' % INK)
    else:
        light = strands("girl_hair", c, lambda x, y: (752 + (x - 752) * (0.95 - 0.16 * max(0.0, min(1.0, (y - 190) / 110.0))), y + 6))
        sweep = locks(["M786 178 C770 196 742 204 712 212 C690 220 676 238 672 262", "M790 186 C776 210 748 220 722 228 C700 236 686 250 682 276", "M796 186 C818 196 830 220 834 250",
                       "M792 196 C808 210 820 228 826 250"], c[0], 1.8, 0.75)
        if style == "pony":
            back.append(b.sheet(styled("M790 170 C836 150 872 184 880 240 C888 300 884 350 860 392 C856 400 846 398 848 388 C842 396 832 394 836 382 C850 330 846 280 826 236 C816 214 800 196 786 190 Z", c,
                                       locks(["M812 176 C848 196 864 250 858 340", "M828 170 C866 200 878 260 868 352"], c[4], 5, 0.8) + locks(["M806 190 C840 226 852 290 846 372"], c[0], 2, 0.8))))
            over += '<path d="M786 170 Q800 160 812 172 L806 190 Q794 182 784 190 Z" fill="%s" stroke="%s" stroke-width="2.4"/>' % ("#ff8fb1", ink_of("#ff8fb1"))
        elif style == "soft_bun":
            back.append(b.sheet(styled("M742 170 C730 138 752 112 784 112 C818 112 838 140 824 172 C812 196 756 196 742 170 Z", c,
                                       locks(["M752 166 C748 140 770 122 794 126", "M764 172 C762 152 778 136 800 142"], c[4], 5, 0.8) +
                                       locks(["M750 160 C770 178 800 176 820 156", "M776 118 C800 124 816 140 818 160"], c[0], 2, 0.8))))
        back.append(b.sheet('<path d="%s" fill="%s" stroke="%s" stroke-width="5"/>' % (TIED_BACK, darker(b.hair, 0.2), c[0])))
        if style in ("low_bun", "bridal_bun"):
            back.append(b.sheet(styled("M690 372 C684 344 716 330 756 332 C800 330 838 342 834 370 C830 402 794 410 760 410 C724 410 694 400 690 372 Z", c, locks(["M704 362 C730 346 790 344 822 360"], c[4], 5, 0.8))))
            n = 9 if style == "low_bun" else 13
            for k in range(n):
                a = math.radians(200 - 220 * k / (n - 1))
                x, y = 762 + 72 * math.cos(a), 366 + 36 * math.sin(a)
                back.append(b.sheet(flower(x, y, 9, "#fffdf6", "#f2dfa0", 5, 0.3 * k, 1.1)))
            if style == "bridal_bun":
                back.append(b.sheet("".join(flower(x, 344, 12, "#d81f3a", "#ffd166", 5, 0.4, 1.4) for x in (686, 838))))
        front.append(b.sheet(styled(TIED, c, light + sweep)))
        if style in ("soft_bun", "pony"):                  # loose strands at the temples
            front.append(b.sheet('<path d="M684 290 C676 316 678 340 688 362 C684 336 686 314 692 292 Z M838 276 C846 300 846 326 838 350 C840 324 836 300 830 280 Z" fill="%s"/>' % c[1]))
    if ear:
        front.insert(0, earrings(b, ear, ear_col))
    if over:
        front.append(b.sheet(over))
    if acc:
        a = v_acc(acc)
        front.append(b.sheet(a[7:]) if a.startswith("@sheet:") else b.head(a))
    return "".join(back), "".join(front)


def v_acc(acc):
    kind, col = (acc if isinstance(acc, tuple) else (acc, None))
    if kind == "clip":
        c = col or "#f78da2"                                # off the sheet
        return ('@sheet:<path d="M789 201 Q806 202 823 215 Q826 218 824 224 L821 229 Q819 231 815 229 Q804 219 789 212 Q785 210 786 207 Q787 202 789 201 Z" fill="%s" stroke="%s" stroke-width="2.4" stroke-linejoin="round"/>'
                '<path d="M791 204 Q789 206 789 209 M796 204 Q808 207 819 216" fill="none" stroke="%s" stroke-width="1.6" stroke-linecap="round"/>' % (c, darker(c, 0.32), lighter(c, 0.45)))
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
        return '<g transform="translate(0,4)">%s</g>' % santa_hat(-1, 1.16)
    if kind == "beanie":
        return beanie(col or "#7a2236", 1.16)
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


# ------------------------------------------------------------------ his hairstyles
def a_hair(b, style="quiff", hat=None):
    c = ramp(b, False)
    girl = False
    f = {"quiff": None,
         # neat: combed flatter and closer to the head
         "side_part": lambda x, y: (271 + (x - 271) * (0.955 if y > 60 else 0.92), 104 - (104 - y) * 0.80 if y < 104 else y),
         # tall glossy wave
         "pompadour": lambda x, y: (271 + (x - 271) * (1.0 + 0.04 * max(0.0, (100 - y) / 80.0)), 104 - (104 - y) * 1.22 if y < 104 else y),
         # guests: a short crop
         "crop": lambda x, y: (271 + (x - 271) * 0.93, 104 - (104 - y) * 0.62 if y < 104 else y)}.get(style)
    capped = style == "safa" or hat
    if capped and style != "safa":
        f = lambda x, y: (271 + (x - 271) * 0.93, 104 - (104 - y) * 0.42 if y < 104 else y)          # pressed under the hat
    # the sideburns finish under the glasses' arms
    burns = '<path d="M193 148 L200 170 L206 174 L211 148 Z M333 146 L336 168 L342 170 L352 146 Z" fill="%s"/>' % c[1]
    back = b.sheet('<path d="M196 120 C190 170 204 205 222 226 L326 224 C344 200 356 166 348 120 Z" fill="%s"/>' % darker(b.hair, 0.15))
    whole = burns + hair_shape("boy_hair", c, f) + strands("boy_hair", c, f)
    if style == "side_part" and not capped:                # the parting
        whole += '<path d="M218 92 C222 72 232 56 248 44" stroke="%s" stroke-width="2.6" fill="none" stroke-linecap="round"/>' % c[0]
    front = []
    if style == "safa":            # E4: powder-blue turban with folds and a jewelled brooch (no feather)
        col = hat or "#a9c8e8"
        ink = ink_of(col)
        tail = part([d_("M 78,-40 C 112,0 122,70 108,150 L 72,154 C 80,80 72,20 56,-20 Z")], col, darker(col, 0.15), 6, 5)
        cid = nid("sb")
        front.append(b.sheet('<clipPath id="%s"><rect x="150" y="100" width="240" height="120"/></clipPath><g clip-path="url(#%s)">%s</g>' % (cid, cid, whole)))
        t = [part([d_("M -112,-52 C -134,-150 -60,-216 2,-218 C 72,-218 136,-160 114,-52 C 92,-84 46,-98 0,-98 C -46,-98 -92,-84 -112,-52 Z")], col, darker(col, 0.15), cs=14, light=(0.6, -0.8))]
        for d in ("M -112,-72 C -60,-118 46,-152 116,-112", "M -108,-108 C -48,-152 56,-180 108,-146", "M -88,-152 C -36,-192 46,-206 86,-186", "M -110,-56 C -66,-88 46,-108 112,-76"):
            t.append(line(d, ink, 3.6))
        t.append('<circle cx="-6" cy="-134" r="17" fill="#f4efe6" stroke="%s" stroke-width="3.5"/><circle cx="-6" cy="-134" r="8" fill="#7fb7e6"/>' % INK)
        t.append("".join('<circle cx="%.1f" cy="%.1f" r="4.2" fill="#fffaf0" stroke="%s" stroke-width="1.4"/>' % (
            -6 + 23 * math.cos(math.radians(a)), -134 + 23 * math.sin(math.radians(a)), INK) for a in range(0, 360, 45)))
        return back + b.head(tail), "".join(front) + b.head("".join(t))
    front.append(b.sheet(whole))
    if hat == "santa":
        front.append(b.head(santa_hat(1, 1.2)))
    elif isinstance(hat, tuple) and hat[0] == "cap":
        front.append(b.head('<g transform="translate(0,16) scale(1.24,1.12)">%s</g>' % cap(hat[1])))
    elif hat:
        front.append(b.head('<g transform="translate(0,6)">%s</g>' % beanie(hat, 1.2)))
    return back, "".join(front)


def cap(col):
    return ('<path d="M -92,-80 C -92,-170 92,-170 92,-80 Z" fill="%s" stroke="%s" stroke-width="5"/>'
            '<path d="M -96,-84 C -40,-100 60,-100 130,-76 C 110,-60 -40,-66 -96,-74 Z" fill="%s" stroke="%s" stroke-width="5"/>'
            '<circle cx="0" cy="-160" r="8" fill="%s" stroke="%s" stroke-width="3"/>' % (col, INK, darker(col, 0.2), INK, col, INK))


def facial_hair(kind, col):
    """beard / moustache for the guests (head units)"""
    if kind == "moustache":
        return '<path d="M -34,68 C -20,54 -6,56 1,60 C 8,56 22,52 36,64 C 24,70 10,68 1,65 C -8,69 -22,73 -34,68 Z" fill="%s" transform="rotate(-4)"/>' % col
    if kind in ("short", "full"):
        lo = 124 if kind == "short" else 146
        return ('<path d="M -82,-4 C -80,40 -66,76 -44,98 C -20,%d 24,%d 48,96 C 68,74 80,36 81,-8 C 74,24 62,46 46,56 C 24,50 -20,52 -44,60 C -62,48 -74,26 -82,-4 Z '
                'M -26,72 C -10,84 14,82 30,68 C 30,82 -22,88 -26,72 Z" fill="%s" fill-rule="evenodd" opacity="0.94"/>' % (lo, lo, col) + facial_hair("moustache", col))
    return ""
