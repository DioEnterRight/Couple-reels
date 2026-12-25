"""Garments for the new look, cut into the rig's parts: thigh / shin / foot, pelvis, skirt, torso, dupatta,
jewellery_neck, upper_arm / forearm, hands. Each outfit is a spec dict (see abhishek.py / vidhi.py LOOKS)."""
import math

from kit import (INK, P, flow, ink_of, mix, sleeve as sleeve_tube, traced, tube, warp, band, circ, clipped, d_, darker, ell, flower, heart, hand, lerp, lighter, limb, line, nid, part, path_of,
                 pattern, poly, seg, seg_part, stripes_h, wedge, zigzag, HAND_SHAPES)

def _sx(side):
    return 1 if side == "l" else -1


# ================================================================== legs
def legs(b, kind, col, sh, extra=None):
    """thigh_* / shin_* (+ pelvis) for trousers of `kind`; skin legs for kind == 'skin'"""
    j, u = b.j, b.u
    ex = extra or {}
    L = {}
    m = b.male
    R = {  # (hip, knee, below the knee, hem) half widths in sheet pixels
        "skin": (54, 34, 35, 20),
        "pants": (61, 39.5, 40.5, 35) if m else (57, 36, 36.5, 31),
        "jeans": (61, 39.5, 40.5, 35) if m else (57, 36, 36.5, 31),
        "joggers": (62, 44, 45, 32) if m else (58, 39, 40, 28),
        "churidar": (57, 36, 35, 27) if m else (54, 33, 32, 22),
        "jodhpurs": (72, 40, 38, 29),
        "pyjama": (62, 47, 47, 45) if m else (58, 47, 47, 46),
        "cargo": (62, 45, 46, 39) if m else (59, 42, 43, 36),
        "flared": (61, 40, 41, 53),
        "wide": (60, 52, 54, 71) if m else (58, 50, 53, 70),
    }[kind]
    R = tuple((r - 2.2) * b.px for r in R)
    skin = kind == "skin"
    if skin:
        col, sh = b.skin, b.skin_sh
    slim = kind in ("pants", "jeans", "churidar", "cargo", "joggers", "jodhpurs")
    for k in ("l", "r"):
        hip, kn, an = j["hip_" + k], j["kn_" + k], j["an_" + k]
        mir = k == "l"
        end = (an[0], an[1] + (0.4 * u if skin else -11 * b.px))
        th_s = tube(hip, kn, [(0, R[0], R[0]), *[(t, w[1], w[0]) if mir else (t, w[0], w[1]) for t, w in ((0.3, (R[0] * 0.90, R[0] * (1.02 if m else 0.97))), (0.62, (R[1] + (R[0] - R[1]) * 0.34, R[1] + (R[0] - R[1]) * 0.50)))],
                              (1, R[1], R[1])], True, False)
        th = part([th_s, circ(kn, R[1])], col, None)
        sp = tube(kn, end, [(0, R[1], R[1]), (0.12, R[2] * 0.99, R[1] * 0.985), (0.4, R[2] + (R[3] - R[2]) * (0.10 if slim or skin else 0.4), R[2] + (R[3] - R[2]) * 0.42),
                            (1, R[3], R[3])] if mir is False else
                  [(0, R[1], R[1]), (0.12, R[1] * 0.985, R[2] * 0.99), (0.4, R[2] + (R[3] - R[2]) * 0.42, R[2] + (R[3] - R[2]) * (0.10 if slim or skin else 0.4)), (1, R[3], R[3])], False, False)
        cap = circ(kn, R[1] * 0.995)
        side = []
        for sx in (-1, 1):                                    # ink on both sides and the hem, none across the knee
            w0 = R[1]
            w1 = R[2] * 0.99 if (sx < 0) != mir else R[1] * 0.985
            w2 = R[2] + (R[3] - R[2]) * ((0.10 if slim or skin else 0.4) if (sx < 0) != mir else 0.42)
            pts = [(lerp(kn, end, t)[0] + sx * w, lerp(kn, end, t)[1]) for t, w in ((0, w0), (0.12, w1), (0.4, w2), (1, R[3]))]
            side.append(d_(flow(pts)))
        side.append(poly([(end[0] - R[3], end[1] - 2), (end[0] + R[3], end[1] - 2), (end[0] + R[3], end[1]), (end[0] - R[3], end[1])]))
        shn = part([cap, sp], col, None, outline=side)
        fo_t, fo_s = "", ""
        F = b.fold
        if skin:
            fo_t = clipped([th_s], F("M752 800 L735 1100 L700 1100 Q738 960 742 800 Z" if not m else "M275 800 L236 1108 L215 1108 Q250 960 262 800 Z", sh, mir, 0.8))
            fo_s = clipped([sp], F("M728 1095 L704 1440 L690 1440 Q712 1250 712 1110 Z" if not m else "M236 1108 L214 1430 L200 1430 Q220 1250 215 1108 Z", sh, mir, 0.8))
        elif m:
            if k == "r":
                fo_t = F("M276 822 L221 853 L254 848 L226 1030 L211 1078 L236 1052 L240 1020 L278 835 Z", sh)
                fo_s = F("M215 1104 Q200 1140 174 1144 Q190 1110 215 1104 Z M223 1220 L204 1360 L163 1344 Q176 1366 201 1376 Q176 1384 162 1396 Q186 1396 199 1390 L197 1424 L218 1424 Z", sh)
            else:
                fo_t = F("M274 822 L307 854 L286 846 L274 838 Z M299 1018 L333 1102 L301 1082 Z", sh)
                fo_s = F("M382 1106 Q354 1190 359 1310 L375 1257 L384 1340 L376 1373 Q350 1360 328 1348 Q346 1376 378 1388 L388 1424 L396 1200 Z", sh)
            if slim:
                fo_t, fo_s = clipped([th_s], fo_t), clipped([sp], fo_s)
            else:
                fo_t, fo_s = clipped([th_s], fo_t), clipped([sp], F("M196 1130 Q206 1260 196 1424 L206 1424 Q216 1260 196 1130 Z M160 1240 Q156 1340 160 1424 L168 1424 Q168 1330 160 1240 Z", sh, mir))
        else:
            fo_t = clipped([th_s], F("M752 790 Q752 900 726 1098 L735 1098 L764 800 Z M684 1034 Q672 1056 660 1080 L664 1100 Q676 1070 684 1034 Z", sh, mir))
            fo_s = clipped([sp], F("M731 1088 Q716 1110 695 1147 Q716 1138 728 1118 Z M716 1370 Q702 1396 673 1404 Q694 1406 706 1399 L707 1426 L720 1426 Z" if slim else
                                   "M694 1120 Q704 1260 692 1424 L704 1424 Q718 1260 694 1120 Z M660 1200 Q650 1320 652 1424 L662 1424 Q668 1320 660 1200 Z", sh, mir))
        th += fo_t
        shn += fo_s
        if not skin:
            sx = _sx(k)
            if ex.get("stripe"):
                c, w = ex["stripe"], 0.5 * u
                th += clipped([th_s], line("M %s L %s" % (P(hip[0] + sx * (R[0] - 0.6 * u), hip[1]), P(kn[0] + sx * (R[1] - 0.5 * u), kn[1])), c, w))
                shn += clipped([cap, sp], line("M %s L %s" % (P(kn[0] + sx * (R[2] - 0.5 * u), kn[1] - R[1]), P(end[0] + sx * (R[3] - 0.45 * u), end[1])), c, w))
                if ex.get("stripe2"):
                    th += clipped([th_s], line("M %s L %s" % (P(hip[0] + sx * (R[0] - 1.5 * u), hip[1]), P(kn[0] + sx * (R[1] - 1.25 * u), kn[1])), ex["stripe2"], w * 0.7))
                    shn += clipped([cap, sp], line("M %s L %s" % (P(kn[0] + sx * (R[2] - 1.25 * u), kn[1] - R[1]), P(end[0] + sx * (R[3] - 1.15 * u), end[1])), ex["stripe2"], w * 0.7))
            if kind == "joggers":
                shn += part(band(lerp(kn, end, 0.9), end, R[3] + 0.1 * u), darker(col, 0.12), None, 3.5, ink=ink_of(col))
            if kind == "churidar":
                for t in (0.62, 0.7, 0.78, 0.86, 0.94):
                    p = lerp(kn, end, t)
                    shn += clipped([sp], line("M %s q %s %s" % (P(p[0] - R[3] * 1.2, p[1]), P(R[3] * 1.2, 0.8 * u), P(R[3] * 2.4, 0)), sh, 3))
            if kind == "cargo":
                p = lerp(hip, kn, 0.62)
                th += part([poly([(p[0] + sx * 0.9 * u, p[1] - 2.2 * u), (p[0] + sx * 3.3 * u, p[1] - 2.2 * u), (p[0] + sx * 3.1 * u, p[1] + 2.2 * u),
                                  (p[0] + sx * 0.9 * u, p[1] + 2.2 * u)])], col, sh, 3, 0.3 * u)
                th += line("M %s L %s" % (P(p[0] + sx * 0.9 * u, p[1] - 1.1 * u), P(p[0] + sx * 3.25 * u, p[1] - 1.1 * u)), ink_of(col), 1.8)
            if ex.get("cuffs"):
                shn += part(band(lerp(kn, end, 0.94), end, R[3] + 0.1 * u), sh, None, 3.5, ink=ink_of(col))
            if ex.get("print"):
                th += pattern([th_s], ex["print"], 4.2 * u, _box(hip, kn, 5 * u), ex["print_cols"], 11 if k == "l" else 12)
                shn += pattern([sp], ex["print"], 4.2 * u, _box(kn, end, 5 * u), ex["print_cols"], 13 if k == "l" else 14)
        L["thigh_" + k], L["shin_" + k] = th, shn
    L["pelvis"] = pelvis(b, col, sh, R[0], ex.get("belt"), detail=None if skin else kind)
    return L


def _box(a, b_, pad):
    return (min(a[0], b_[0]) - pad, min(a[1], b_[1]) - pad, max(a[0], b_[0]) + pad, max(a[1], b_[1]) + pad)


def pelvis(b, col, sh, r_hip, belt=None, top=None, detail=None):
    """the hips of the trousers: covers the thigh tops; inked on the top and the sides only (it flows into the legs)"""
    j, u = b.j, b.u
    rx, ry = j["root"]
    m = b.male
    hw = abs(j["hip_l"][0]) + r_hip
    wy = top if top is not None else ry - (8 if m else b.wz) * u
    ink = ink_of(col)
    if m and belt is None:
        wy = ry - 4.4 * u                                      # hidden under the shirt, also when the hips swing
    T = b.py(wy)
    H = hw / b.px                                             # half width at the hips, sheet pixels
    hp, kp, r_ = b.g["hip"], b.g["kn"], r_hip / b.px

    def leg(y):                                                 # the outer edge of the thigh below: no step where they meet
        t = (y - hp[1]) / float(kp[1] - hp[1])
        return hp[0] + (kp[0] - hp[0]) * t - r_ * (1 - 0.10 * min(1.0, t / 0.3))
    if m:
        side = [(274 - (88 if belt else 100), T)] + ([(274 - 102, 712)] if belt else []) + [(leg(770) + 3, 760), (leg(800), 800), (leg(822), 822)]
        crotch = "Q%.1f 852 275 838" % (274 - H * 0.35)
    else:
        side = [(760 - 66, T), (760 - 70, T + 18), (760 - 92, T + 62), (760 - 108, T + 112), (leg(795), 795), (leg(818), 818)]
        crotch = "Q%.1f 846 760 798" % (760 - H * 0.35)
    c = b.g["cx"]
    L_ = flow(side)
    right = [(2 * c - x, y) for x, y in side]
    fill = b.conv(L_) + b.conv(crotch) + b.conv("Q%.1f %.1f %.1f %.1f" % (c + H * 0.35, 850 if m else 846, right[-1][0], right[-1][1])) + b.conv(flow(right[::-1], False)) + " Z"
    e_ = side[:-1] + [(side[-1][0], side[-1][1] - 14)]                     # the line stops above the fill: the thigh carries it on
    edge = [b.path(flow(e_)), b.path(flow([(2 * c - x, y) for x, y in e_])), b.path("M%.1f %.1f L%.1f %.1f" % (side[0][0], T, right[0][0], T))]
    shape = d_(fill)
    out = part([shape], col, None, outline=edge)
    if m:
        if belt is None:                                       # the shadow of the shirt's tail
            out += clipped([shape], b.fold("M150 730 L156 768 Q210 815 275 815 Q340 815 394 768 L400 730 Z", sh))
        out += b.ln("M275 780 L275 826", ink, 2.6) + clipped([shape], b.fold("M275 818 L221 853 L254 848 L275 836 L307 854 Z", sh))
    elif detail:
        out += clipped([shape], b.fold("M721 787 L758 784 L799 767 Q776 786 768 804 L766 850 L749 850 L749 804 Z", sh))
        out += b.ln("M757 %.1f L758 800" % (T + 4), ink, 3.4)
        if detail in ("jeans", "pants", "cargo"):
            e = T - 636
            q = lambda y: y + e
            out += b.ln("M692 %.1f Q760 %.1f 828 %.1f" % (q(657), q(679), q(657)), ink, 3) + b.ln("M722 %.1f L721 %.1f M794 %.1f L797 %.1f" % (q(645), q(665), q(645), q(665)), ink, 2.6)
            out += b.ln("M721 %.1f Q712 %.1f 670 %.1f M799 %.1f Q808 %.1f 850 %.1f" % (q(668), q(706), q(702), q(668), q(706), q(702)), ink, 3)
            out += b.ln("M774 %.1f L774 %.1f Q774 %.1f 760 %.1f" % (q(670), q(735), q(750), q(751)), ink, 2.6)
            x, y = b.q(765.5, q(657))
            out += '<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#f3cf86" stroke="%s" stroke-width="%.2f"/>' % (x, y, 5.2 * b.px, ink, 2.4 * b.px)
        else:
            out += b.ln("M690 %.1f Q760 %.1f 830 %.1f" % (T + 14, T + 30, T + 14), ink, 2.6)
    if belt:
        ww = 108 * b.px if m else 67 * b.px
        out += part([poly([(-ww - 0.1 * u, wy), (ww + 0.1 * u, wy), (ww + 0.25 * u, wy + 1.4 * u), (-ww - 0.25 * u, wy + 1.4 * u)])], belt, None, 3)
        out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="#d9b45a" stroke="%s" stroke-width="2"/>' % (-1 * u, wy - 0.1 * u, 2 * u, 1.6 * u, INK)
    return out


# ================================================================== shoes
def shoes(b, kind, c=("#ffffff", "#e3e3e3", "#cfcfcf"), accent=None):
    j, u = b.j, b.u
    L = {}
    for k in ("l", "r"):
        ax, ay = j["an_" + k]
        # the ankle between the hem and the shoe
        o = [part([poly([(ax - 21 * b.px, ay - 10 * b.px), (ax + 21 * b.px, ay - 10 * b.px), (ax + 20 * b.px, ay + 14 * b.px), (ax - 20 * b.px, ay + 14 * b.px)])], b.skin_sh, None, 4,
                  ink=ink_of(b.skin))]
        if kind == "sneakers":                                   # traced off the sheet
            who = "boy_shoe" if b.male else "girl_shoe"
            white = min(int(c[0][i:i + 2], 16) for i in (1, 3, 5)) > 225
            roles = [("shape", "#2c2a2a" if white else ink_of(c[0])), ("line", "#8d8683" if white else darker(c[0], 0.38)), ("shade", "#dccfc9" if white else c[1]),
                     ("base", "#f6eeea" if white else c[0])]
            art = traced(who, roles)
            if accent and accent.lower() not in ("#ffffff", c[0].lower()):
                art += ('<path d="M%s" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % ("186 1452 Q196 1466 209 1456" if b.male else "686 1456 Q694 1468 704 1459", accent))
            elif accent and not white:
                art += '<path d="M%s" fill="none" stroke="#ffffff" stroke-width="5" stroke-linecap="round"/>' % ("186 1452 Q196 1466 209 1456" if b.male else "686 1456 Q694 1468 704 1459")
            dx = b.g["an"][0] - (180 if b.male else 685)            # the traced shoe sits under the sheet's ankle
            art = '<g transform="translate(%.1f,0)">%s</g>' % (dx, art)
            if k == "l":
                art = '<g transform="translate(%.1f,0) scale(-1,1)">%s</g>' % (2 * b.g["cx"], art)
            o.append(b.sheet(art))
            L["foot_" + k] = "".join(o)
            continue
        who = "boy_shoe" if b.male else "girl_shoe"
        ink = ink_of(c[0])
        # the sneaker's footprint on the sheet: (heel x, toe x, top y); the sole is on the floor at 1501
        x1, x0, yt = (212, 108, 1424) if b.male else (713, 634, 1428)
        w_, h_ = x1 - x0, 1500 - yt

        def g(d):                                                # 0..1 across (toe -> heel) and down
            return warp(d, lambda x, y: (x0 + x * w_, yt + y * h_))

        def pt(d, fill, w=4.4, ow_=None):
            return '<path d="%s" fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round"/>' % (g(d), fill, ow_ or ink, w)

        def l_(d, col, w=2.4):
            return '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round"/>' % (g(d), col, w)
        sk, ssk, skink = b.skin, b.skin_sh, ink_of(b.skin)
        instep = pt("M0.98 -0.1 L0.98 0.5 Q0.7 0.85 0.3 0.72 Q0.34 0.4 0.5 0.12 L0.52 -0.1 Z", sk, 4, skink)
        sole = "M0.02 0.80 Q0.0 0.99 0.1 0.99 L0.66 1.0 Q0.8 0.97 0.86 0.88 L0.99 0.84 L1.0 0.70 Z"
        if kind == "loafers" or kind == "flats":
            lo = 0.30 if kind == "loafers" else 0.52
            art = instep + pt("M0.98 %.2f Q1.02 0.6 0.99 0.84 L0.86 0.88 Q0.8 0.98 0.66 0.99 L0.12 0.99 Q-0.02 0.98 0.01 0.8 Q0.06 0.52 0.34 %.2f Q0.52 0.72 0.76 0.58 Q0.9 0.46 0.98 %.2f Z" % (lo, lo + 0.08, lo), c[0])
            art += '<path d="%s" fill="%s"/>' % (g("M0.98 0.6 L0.98 0.82 L0.86 0.86 Q0.78 0.94 0.66 0.96 L0.5 0.96 Q0.8 0.86 0.98 0.6 Z"), c[1])
            art += l_("M0.03 0.86 Q0.4 0.93 0.7 0.9 Q0.84 0.82 0.98 0.76", c[2], 2.6)
            if kind == "loafers":
                art += l_("M0.22 0.56 Q0.42 0.84 0.8 0.66", c[2], 2.6) + pt("M0.3 0.55 Q0.46 0.74 0.72 0.63 L0.74 0.72 Q0.46 0.86 0.25 0.65 Z", c[1], 2)
        elif kind == "oxfords":
            art = pt("M0.44 0.02 Q0.7 -0.06 0.94 0.06 L0.99 0.84 L0.86 0.88 Q0.8 0.98 0.66 0.99 L0.12 0.99 Q-0.02 0.98 0.01 0.8 Q0.08 0.5 0.3 0.3 Z", c[0])
            art += l_("M0.03 0.84 Q0.4 0.93 0.7 0.89 Q0.84 0.8 0.98 0.74", c[2], 2.6) + l_("M0.14 0.56 Q0.4 0.56 0.52 0.8", c[2], 2)
            art += "".join(l_("M%.2f %.2f L%.2f %.2f" % (x, y, x + 0.26, y + 0.06), c[2], 2.6) for x, y in ((0.44, 0.14), (0.38, 0.26), (0.32, 0.38)))
            art += l_("M0.1 0.74 Q0.14 0.62 0.24 0.6", "#ffffff", 2.2).replace("/>", ' opacity="0.4"/>')
        elif kind == "hiking":
            art = pt("M0.42 -0.16 Q0.7 -0.24 1.0 -0.14 L1.02 0.84 L0.86 0.9 Q0.8 0.99 0.66 1.0 L0.12 1.0 Q-0.04 0.99 -0.01 0.76 Q0.06 0.46 0.34 0.32 Z", c[0])
            art += pt("M-0.01 0.80 Q0.4 0.92 0.7 0.86 Q0.84 0.78 1.02 0.72 L1.02 0.86 L0.86 0.92 Q0.8 1.0 0.66 1.01 L0.12 1.01 Q-0.03 1.0 -0.01 0.80 Z", c[2], 3.4)
            art += "".join(l_("M%.2f %.2f L%.2f %.2f" % (x, y, x + 0.3, y + 0.05), accent or "#e8d7b8", 3) for x, y in ((0.46, -0.02), (0.44, 0.12), (0.4, 0.25), (0.33, 0.38)))
            art += l_("M0.44 -0.06 Q0.7 -0.14 0.98 -0.04", c[1], 4)
        elif kind == "heels":
            art = pt("M0.96 -0.1 L0.98 0.42 Q0.8 0.66 0.62 0.86 L0.2 0.86 Q0.28 0.5 0.46 0.2 L0.5 -0.1 Z", sk, 4, skink)
            art += pt("M0.84 0.5 L1.0 0.36 L0.98 0.62 L0.93 1.0 L0.86 1.0 L0.84 0.72 Z", c[1], 3.4)
            art += pt("M1.0 0.3 Q1.02 0.5 0.92 0.62 Q0.76 0.78 0.66 0.97 L0.2 0.99 Q0.04 0.98 0.1 0.84 Q0.18 0.66 0.34 0.6 Q0.4 0.82 0.56 0.78 Q0.8 0.62 1.0 0.3 Z", c[0])
        elif kind == "sandals":
            art = pt(sole, c[0], 3.6) + pt("M0.98 -0.1 L0.96 0.72 Q0.84 0.86 0.7 0.9 L0.14 0.9 Q0.02 0.86 0.08 0.74 Q0.2 0.52 0.42 0.3 L0.52 -0.1 Z", sk, 4, skink)
            art += "".join(l_("M%.2f 0.86 Q%.2f 0.78 %.2f 0.74" % (x, x, x + 0.03), ssk, 2) for x in (0.18, 0.28, 0.38, 0.48))
            art += pt("M0.16 0.66 Q0.36 0.52 0.62 0.86 L0.48 0.9 Q0.32 0.66 0.10 0.76 Z", c[1], 2.6) + pt("M0.4 0.32 Q0.66 0.4 0.97 0.24 L0.97 0.38 Q0.66 0.54 0.34 0.44 Z", c[1], 2.6)
        else:                                                    # juttis / mojaris: a pointed toe that curls up a little
            art = instep + pt("M0.99 0.36 Q1.02 0.6 0.98 0.86 L0.84 0.92 Q0.76 0.99 0.62 0.99 L0.2 0.99 Q0.02 0.97 -0.06 0.78 Q-0.1 0.66 -0.03 0.56 Q0.02 0.7 0.12 0.66 Q0.24 0.54 0.36 0.50 Q0.54 0.76 0.76 0.6 Q0.9 0.5 0.99 0.36 Z", c[0])
            art += '<path d="%s" fill="%s"/>' % (g("M0.96 0.62 L0.95 0.83 L0.82 0.89 Q0.74 0.95 0.62 0.96 L0.46 0.96 Q0.78 0.86 0.96 0.62 Z"), c[1])
            art += "".join('<circle cx="%.1f" cy="%.1f" r="2.7" fill="%s" stroke="%s" stroke-width="0.9"/>' % (x0 + x * w_, yt + y * h_, c[2], ink) for x, y in ((0.2, 0.76), (0.34, 0.8), (0.5, 0.84), (0.66, 0.8)))
            art += l_("M0.36 0.54 Q0.54 0.8 0.76 0.65 Q0.9 0.55 0.98 0.42", c[2], 2)
        dx = b.g["an"][0] - (180 if b.male else 685)
        art = '<g transform="translate(%.1f,0)">%s</g>' % (dx, art)
        if k == "l":
            art = '<g transform="translate(%.1f,0) scale(-1,1)">%s</g>' % (2 * b.g["cx"], art)
        o.append(b.sheet(art))
        L["foot_" + k] = "".join(o)
    return L


# ================================================================== torsos
def neck(b):
    """the neck and the skin of the upper chest (whatever the neckline leaves open)"""
    ink = ink_of(b.skin)
    if b.male:
        d = "M237 250 L239 292 Q236 306 214 314 L190 322 L200 400 L352 400 L362 322 L338 314 Q316 306 314 292 L316 250 Z"
        e = "M237 250 L239 292 Q236 306 214 314 M316 250 L314 292 Q316 306 338 314"
        shade = "M238 262 L240 276 Q262 293 280 293 Q298 292 314 276 L316 256 Z"
    else:
        d = "M736 360 L737 390 Q737 412 708 425 L682 430 L686 490 L834 490 L838 430 L812 425 Q783 412 783 390 L784 360 Z"
        e = "M736 360 L737 390 Q737 412 708 425 L684 429 M784 360 L783 390 Q783 412 812 425 L836 429"
        shade = "M737 368 L738 386 Q750 398 764 397 Q776 394 784 382 L784 366 Z"
    return part([b.path(d)], b.skin, None, outline=[b.ln(e, ink, 0.1)]) + b.ln(e, ink, 4.6) + b.fold(shade, b.skin_sh)


def _hip_line(prof, y):
    """half width of a contour [(y, half width)] at row y"""
    for (y0, w0), (y1, w1) in zip(prof, prof[1:]):
        if y <= y1:
            return w0 + (w1 - w0) * max(0.0, (y - y0) / (y1 - y0))
    return prof[-1][1]


M_SIDE = [(452, 117), (500, 112), (545, 105), (592, 99), (635, 101), (700, 112), (750, 121), (800, 125), (860, 126)]
F_SIDE = [(478, 71), (505, 81), (520, 83), (548, 79), (592, 66), (612, 63.5), (640, 67), (660, 74), (700, 93), (750, 109), (795, 114), (840, 114)]


def m_body(b, hem_off, flare=0.0, puff=0.0, waist_in=0.0, tail=0.0):
    """a man's top from the collar to the hem (root + hem_off u); flare widens the hem, puff the whole garment, tail =
    how many sheet pixels the hem curves up at the sides (the shirt of the sheet: 48)"""
    u = b.u
    hem = b.j["root"][1] + hem_off * u
    hy = b.py(hem)
    pf = puff * 13
    ys = hy - (tail or 5)
    pts = [(232, 303), (176, 322 - pf * 0.3), (146, 333.5 - pf * 0.4), (130, 342), (114, 350), (103 - pf * 0.4, 364), (107 - pf * 0.4, 386), (124 - pf * 0.5, 418)]
    for y, w in M_SIDE:
        if y < ys - 14:
            pts.append((274 - w - pf, y))
    pts.append((274 - _hip_line(M_SIDE, ys) - pf - flare * 13, ys))
    return _mirror_body(b, pts, "Q275 332 %s", hy, 200 if tail else 225), hem


def _mirror_body(b, pts, neckline, hy, bx):
    c = b.g["cx"]
    right = [(2 * c - x, y) for x, y in pts]
    d = flow(pts) + "Q%.1f %.1f %.1f %.1f" % (bx if c < 500 else c - 40, hy, c, hy) + "Q%.1f %.1f %.1f %.1f" % (2 * c - (bx if c < 500 else c - 40), hy, *right[-1]) + flow(right[::-1], False)[0:]
    d += neckline % ("%.1f %.1f" % pts[0])
    return b.path(d + "Z")


def f_body(b, neck_kind="sweetheart", hem=None, flare=0.0, puff=0.0, bare=False):
    """a woman's top; hem = absolute y (default: the natural waist). Below the waist it follows the hips (kurti)."""
    u = b.u
    wy = b.j["root"][1] - b.wz * u
    bottom = wy + 0.3 * u if hem is None else hem
    hy = b.py(bottom)
    pf = puff * 11
    nl = {"round": ((708, 425), "Q760 456 %s"), "crew": ((724, 416), "Q760 440 %s"), "v": ((714, 422), "L760 482 L%s"),
          "sweetheart": ((700, 426), "Q812 460 795 470 Q776 482 760 468 Q744 482 725 470 Q708 460 %s")}[neck_kind]
    pts = [nl[0], (684, 428 - pf * 0.3), (668, 430.6 - pf * 0.4), (655, 432.8 - pf * 0.4), (643, 440), (640, 456), (664 - pf * 0.5, 477)]
    if bare:                                               # sleeveless: a wide strap, the shoulder stays bare
        pts[1:] = [(688, 427), (682, 436), (680, 456), (682, 476)]
    for y, w in F_SIDE:
        if 478 < y < hy - 10:
            pts.append((760 - w - pf, y))
    pts.append((760 - _hip_line(F_SIDE, hy) - pf - flare * 13 * (1.0 if hy > 790 else 0.5), hy - 6))
    return _mirror_body(b, pts, nl[1], hy + 7, 0), bottom


def body_folds(b, shape, sh, soft=False):
    """the sheet's cel folds on a fitted top (sharp blades at the armpit and the waist)"""
    if b.male:
        d = "M157 396 Q158 430 164 452 Q192 520 194 586 Q193 620 187 642 L211 625 Q196 668 158 730 L150 640 L150 470 Z M392 414 Q388 440 384 470 L398 470 Z"
    else:
        d = "M676 505 Q684 536 700 548 Q710 562 707 575 Q704 592 700 604 L690 610 L668 540 Z M844 505 Q836 536 820 548 Q810 562 813 575 Q816 592 818 604 L830 610 L852 540 Z"
    return clipped([shape], b.fold(d, sh, op=0.6 if soft else 1.0))


def lapels(b, col, kind="notch", bottom=None, satin=None, inner=None, inner_sh=None, collar_shirt=False, gap=1.6):
    """a jacket front: the inner layer in the V, then two lapels"""
    j, u = b.j, b.u
    nx, ny = j["neck"]
    w = u * (1.35 if b.male else 1.2)
    rx, ry = j["root"]
    vy = bottom if bottom is not None else ry - 7 * u
    o = []
    if inner:
        o.append(part([path_of([("M", [(nx - 2.2 * w, ny - 0.6 * u)]), ("L", [(nx + 2.2 * w, ny - 0.6 * u)]), ("L", [(rx + gap * u, vy)]),
                                ("L", [(rx - gap * u, vy)])])], inner, inner_sh, 3.5, 0.4 * u))
    if collar_shirt:
        o.append(part([poly([(nx - 2.3 * w, ny - 1 * u), (nx - 0.3 * u, ny + 2 * u), (nx - 0.1 * u, ny + 0.2 * u)]),
                       poly([(nx + 2.3 * w, ny - 1 * u), (nx + 0.3 * u, ny + 2 * u), (nx + 0.1 * u, ny + 0.2 * u)])], inner or "#fbfaf6", inner_sh, 3.5, 3))
    lc = satin or col
    for sx in (-1, 1):
        if kind == "peak":
            pts = [(nx + sx * 2.4 * w, ny - 0.8 * u), (nx + sx * 4.6 * w, ny + 1.0 * u), (nx + sx * 3.8 * w, ny + 2.8 * u), (nx + sx * 6.0 * w, ny + 2.6 * u),
                   (nx + sx * 4.6 * w, ny + 5.4 * u), (rx + sx * gap * u, vy)]
        elif kind == "wide":
            pts = [(nx + sx * 2.4 * w, ny - 0.8 * u), (nx + sx * 5.6 * w, ny + 1.2 * u), (nx + sx * 4.4 * w, ny + 3.8 * u), (nx + sx * 6.4 * w, ny + 5.2 * u),
                   (rx + sx * gap * u, vy)]
        elif kind == "shawl":
            pts = [(nx + sx * 2.4 * w, ny - 0.8 * u), (nx + sx * 4.6 * w, ny + 2.0 * u), (nx + sx * 4.8 * w, ny + 7.0 * u), (rx + sx * gap * u, vy)]
        else:
            pts = [(nx + sx * 2.4 * w, ny - 0.8 * u), (nx + sx * 4.4 * w, ny + 1.2 * u), (nx + sx * 3.2 * w, ny + 3.6 * u), (nx + sx * 4.6 * w, ny + 4.6 * u),
                   (rx + sx * gap * u, vy)]
        o.append(part([poly(pts)], lc, None, 3.5))
        if satin:
            o.append('<path d="M %s L %s" stroke="#ffffff" stroke-width="%.1f" opacity="0.25"/>' % (P(*pts[1]), P(*pts[-1]), 0.4 * u))
    return "".join(o)


def buttons(pts, r, col="#2b2420"):
    return "".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1.5"/>' % (p[0], p[1], r, col, INK) for p in pts)


def neckwear(b, kind, col="#15131a"):
    j, u = b.j, b.u
    nx, ny = j["neck"]
    if kind == "bowtie":
        return part([poly([(nx, ny + 2 * u), (nx - 2 * u, ny + 0.8 * u), (nx - 2 * u, ny + 3.2 * u)]),
                     poly([(nx, ny + 2 * u), (nx + 2 * u, ny + 0.8 * u), (nx + 2 * u, ny + 3.2 * u)]), circ((nx, ny + 2 * u), 0.6 * u)], col, None, 3)
    if kind == "tie":
        return part([poly([(nx - 0.8 * u, ny + 1.4 * u), (nx + 0.8 * u, ny + 1.4 * u), (nx + 0.5 * u, ny + 2.6 * u), (nx - 0.5 * u, ny + 2.6 * u)]),
                     poly([(nx - 0.5 * u, ny + 2.6 * u), (nx + 0.5 * u, ny + 2.6 * u), (nx + 1.3 * u, ny + 17 * u), (nx, ny + 18.5 * u), (nx - 1.3 * u, ny + 17 * u)])],
                    col, darker(col, 0.25), 3, 0.3 * u)
    return ""


def shirt_collar(b, col, sh, closed=False):
    """the open band collar of the sheet: skin in the V, the two halves of the band, the first folds. closed (with a tie)"""
    ink = ink_of(col)
    if closed:
        halves = [b.path("M233 286 Q226 290 224 305 Q240 332 268 346 L276 322 Q250 312 238 294 Z", m) for m in (False, True)]
        return part(halves, col, None, 5)
    o = part([b.path("M238 290 Q250 306 266 316 L268 336 L276 363 L288 336 L289 316 Q304 308 316 292 Z")], b.skin, None, 0.1, ink=b.skin)
    for d in ("M238 292 Q235 286 230 290 L223 305 Q240 328 266 338 L276 364 L268 334 L268 318 Q266 314 260 313 Q246 306 238 292 Z",
              "M314 292 Q317 286 322 290 L330 305 Q314 328 291 337 L277 364 L286 334 L287 318 Q288 314 294 312 Q308 306 314 292 Z"):
        o += part([b.path(d)], col, None, 5.6)
    return o + b.fold("M254 334 L262 338 L275 366 Z M306 334 L300 336 L292 367 Z M296 340 L286 346 L290 340 Z", sh)


def mandarin(b, col, trim=None):
    """a closed stand collar"""
    o = part([b.path("M236 284 Q230 284 227 290 L223 306 Q250 336 275 338 Q300 336 329 306 L325 290 Q322 284 316 284 Q300 312 276 314 Q252 312 236 284 Z")], col, None, 5)
    o += b.ln("M276 315 L275 338", ink_of(col), 3)
    if trim:
        o += b.ln("M226 304 Q250 332 275 334 Q300 332 327 304", trim, 4)
    return o


def knit_rib(shapes, box, y, h, col):
    x0, _, x1, _ = box
    o = '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x0, y, x1 - x0, h, col)
    xx = x0
    while xx < x1:
        o += '<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="1.6" opacity="0.5"/>' % (xx, y, xx, y + h, darker(col, 0.25))
        xx += 0.7 * h
    return clipped(shapes, o)


def quilt(shapes, box, step, col):
    x0, y0, x1, y1 = box
    o, y = "", y0 + step
    while y < y1:
        o += '<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" stroke="%s" stroke-width="3" fill="none"/>' % (x0, y, (x0 + x1) / 2, y + step * 0.18, x1, y, col)
        y += step
    return clipped(shapes, o)


# ================================================================== arms
ARM_SKIN = {True: ([(0, 27, 27), (0.5, 27, 27), (1, 30, 30)], [(0, 30, 30), (0.3, 32, 31), (0.62, 25.5, 25), (0.86, 20.5, 19.5), (1, 19.5, 19)]),
            False: ([(0, 23.5, 23.5), (0.35, 24, 24), (0.7, 22, 23), (1, 20, 20)], [(0, 20, 20), (0.3, 25, 24), (0.6, 19.5, 19), (0.85, 15, 15), (1, 14, 14)])}
ARM_CLOTH = {True: ([(0, 35.5, 35.5), (0.25, 33, 32), (0.5, 31, 39), (0.8, 32, 41), (1, 35, 37)], [(0, 35, 36), (0.3, 35, 34), (0.6, 30, 29), (1, 25, 25)]),
             False: ([(0, 27, 27), (0.35, 27, 27), (0.7, 25, 25.5), (1, 23.5, 23.5)], [(0, 23.5, 23.5), (0.3, 27, 26), (0.6, 22.5, 22), (1, 19, 19)])}


INK_PX = 3.6                    # the widths above were measured outside the ink


def _upto(prof, t, k):
    """the profile cut at t (then re-spread over 0..1), widths in drawing units"""
    out = []
    for a_, b_ in zip(prof, prof[1:]):
        if a_[0] < t:
            out.append(a_)
        if a_[0] < t <= b_[0]:
            f = (t - a_[0]) / (b_[0] - a_[0])
            out.append((t, a_[1] + (b_[1] - a_[1]) * f, a_[2] + (b_[2] - a_[2]) * f))
    return [(p[0] / t, (p[1] - INK_PX) * k, (p[2] - INK_PX) * k) for p in out]


def _fore(a, b_, prof, side):
    """(closed forearm piece, its inked sides): nothing across the elbow, nothing across the wrist"""
    sx = _sx(side)
    full = [(t, i_ if sx > 0 else o_, o_ if sx > 0 else i_) for t, o_, i_ in prof]
    edges = []
    for s_ in (-1, 1):
        edges.append(d_(flow([(lerp(a, b_, t)[0] + s_ * (l if s_ < 0 else r), lerp(a, b_, t)[1]) for t, l, r in ((min(t, 0.975), l, r) for t, l, r in full)])))
    return tube(a, b_, full, False, False), edges


def arms(b, sleeve, col=None, sh=None, cuff=None, stripe=None, print_=None, print_cols=None, sheer=False, watch=False, band_col=None, puffy=False):
    """upper_arm_* / forearm_* with a sleeve: none | cap | puff | short | elbow | threeq | rolled | long"""
    j, u = b.j, b.u
    L = {}
    m = b.male
    px = b.px
    sk_u, sk_f = ARM_SKIN[m]
    cl_u, cl_f = ARM_CLOTH[m]
    sink = ink_of(b.skin)
    ink = ink_of(col) if col else INK
    if puffy:
        cl_u, cl_f = ([(t, o * 1.2, i * 1.2) for t, o, i in q] for q in (cl_u, cl_f))
    for k in ("l", "r"):
        shp, el, wr = j["sh_" + k], j["el_" + k], j["wr_" + k]
        mir = k == "l"
        sx = _sx(k)
        ua, fa = "", ""
        if sleeve in ("none", "cap", "puff", "short"):
            s_, e_ = sleeve_tube(shp, el, _upto(sk_u, 1, px), k)
            ce = circ(el, (sk_u[-1][1] - INK_PX) * px)
            ua += part([s_, ce], b.skin, None, outline=(e_ if sleeve == "none" else [s_]) + [ce])
            ua += clipped([s_], b.fold("M684 480 L672 640 L660 640 Q672 560 670 480 Z" if not m else "M160 400 L150 600 L136 600 Q150 500 146 400 Z", b.skin_sh, mir, 0.75))
        if sleeve != "long":
            s_, e_ = _fore(el, wr, _upto(sk_f, 1, px), k)
            fa += part([circ(el, (sk_f[0][1] - INK_PX) * px), s_, circ(wr, (sk_f[-1][1] - INK_PX) * px)], b.skin, None, outline=e_)
        if watch and k == "l" and sleeve != "long":             # the watch of the sheet, on his left wrist
            fa += b.sheet('<path d="M418 760 Q417 756 422 755 Q438 751 456 754 L456 774 Q438 774 424 778 Q418 778 418 773 Z" fill="%s" stroke="#1f1410" stroke-width="3"/>'
                          '<ellipse cx="460" cy="765.5" rx="9.4" ry="14.6" fill="#4a3026" stroke="#1f1410" stroke-width="2.6"/><ellipse cx="460.6" cy="765.5" rx="6" ry="11" fill="#fff6ea" stroke="#8a6a50" stroke-width="1.2"/>'
                          '<path d="M460.6 766 L460.6 759 M460.6 766 L464 769" stroke="#8a4a2a" stroke-width="1.3" stroke-linecap="round"/>' % (watch if isinstance(watch, str) else "#3d2720"))
        g = '<g opacity="0.62">%s</g>' if sheer else "%s"
        if sleeve == "cap" and not m:                           # the little cap sleeve of the sheet
            c = b.path("M683 427 C660 415 638 428 629 446 C622 462 624 472 632 478 C648 484 664 491 679 499 C685 488 691 474 691 460 C691 446 688 436 683 427 Z", mir)
            e = b.path("M683 427 C660 415 638 428 629 446 C622 462 624 472 632 478 C648 484 664 491 679 499", mir)
            ua += b.fold("M634 476 L680 498 L675 524 Q662 496 634 486 Z", b.skin_sh, mir)
            ua += part([c], col, None, outline=[e]) + clipped([c], b.fold("M650 482 Q678 488 691 464 L680 502 Z", sh, mir)) + b.ln("M684 429 Q694 448 689 474", mix(sh, "#5a4030", 0.42), 2.6, mir)
        elif sleeve == "cap":
            ua += part([ell(lerp(shp, el, 0.06), 2.5 * u, 2.1 * u, 0)], col, sh, cs=0.5 * u)
        elif sleeve == "puff":
            c = b.path("M686 426 C660 404 630 418 619 446 C612 470 618 490 628 498 C646 508 664 510 682 506 C692 490 696 470 695 456 C695 442 692 432 686 426 Z", mir)
            e = b.path("M686 426 C660 404 630 418 619 446 C612 470 618 490 628 498 C646 508 664 510 682 506", mir)
            ua += part([c], col, None, outline=[e]) + clipped([c], b.fold("M628 484 Q668 494 694 462 L684 510 L624 504 Z M640 430 Q636 460 642 486 L647 486 Q643 458 646 428 Z M664 422 Q664 456 666 488 L671 488 Q670 456 670 424 Z", sh, mir))
            ua += part([b.path("M627 496 Q654 508 683 504 L682 516 Q654 520 628 508 Z", mir)], cuff or darker(col, 0.2), None, 4)
        elif sleeve != "none":
            pu = _upto(cl_u, 1, px)
            if sleeve == "short":
                t_ = 0.56 if m else 0.42
                end = lerp(shp, el, t_)
                s_, e_ = sleeve_tube(shp, end, [(t, o * 1.03, i * 1.05) for t, o, i in _upto(cl_u, t_, px)], k, 0.6)
                r = _upto(cl_u, t_, px)[-1]
                ua += clipped([tube(shp, el, _upto(sk_u, 1, px))], part([ell((end[0], end[1] + 0.2 * u), r[1], 1.1 * u)], b.skin_sh, None, 0.1))
                hem = poly([(end[0] - r[1] * 1.04, end[1] - 1.1 * u), (end[0] + r[1] * 1.04, end[1] - 1.1 * u), (end[0] + r[1] * 1.04, end[1]), (end[0] - r[1] * 1.04, end[1])])
                ua += part([s_], col, None, outline=e_)
                ua += clipped([s_], b.fold("M684 440 L676 520 L664 520 Q672 480 670 440 Z" if not m else "M160 400 L156 520 L142 520 Q150 460 146 400 Z", sh, mir))
                ua += part([hem], cuff or col, None, 4.5, ink=ink)
                if print_:
                    ua += pattern([s_], print_, 4.2 * u, _box(shp, end, 4 * u), print_cols, 21 if k == "l" else 22)
            else:
                s_, e_ = sleeve_tube(shp, el, pu, k)
                ce = circ(el, (cl_u[-1][1] - INK_PX) * px)                 # the elbow is inked: it shows when the arm bends
                art = part([s_, ce], col, None, outline=e_ + [ce])
                if m:
                    art += clipped([s_], b.fold("M149 420 Q150 490 140 590 L156 600 L168 500 L158 440 Z M114 554 Q126 570 142 573 L150 604 Q128 582 114 554 Z M80 566 L95 550 Q92 562 80 576 Z", sh, mir))
                else:
                    art += clipped([s_], b.fold("M680 490 Q678 560 664 640 L676 640 L692 500 Z M640 600 Q650 614 664 614 L664 630 Q650 622 640 600 Z", sh, mir))
                ua += g % art
                ua += clipped([s_], b.ln("M122 349 Q136 388 153 428" if m else "M684 430 Q694 450 688 480", darker(sh, 0.28) if not sheer else darker(col, 0.3), 2.6, mir))   # never past the sleeve: it moves with the arm
                t = {"elbow": 0.12, "threeq": 0.55, "rolled": 0.20, "long": 0.95}[sleeve]
                end = lerp(el, wr, t)
                pf = _upto(cl_f, t, px)
                if sleeve != "elbow":
                    s2, e2 = _fore(el, end, pf, k)
                    if sleeve == "rolled" and m:                   # pushed up: a bulge over the turned cuff (sheet)
                        s2 = b.path("M85 582 Q76 586 77 594 L81 620 L146 626 L154 606 L149 592 L148 582 Z", mir)
                        e2 = [b.path("M85 582 Q76 586 77 594 L81 620", mir), b.path("M146 626 L154 606 L149 592 L148 584", mir)]
                    art = part([circ(el, (cl_f[0][1] - INK_PX) * px), s2], col, None, outline=e2)
                    if sleeve == "rolled" and m:
                        art += clipped([s2], b.fold("M85 590 Q116 584 141 604 L152 596 L148 630 Q112 602 85 590 Z M78 598 Q86 608 98 612 L78 622 Z", sh, mir))
                    elif m:
                        art += clipped([s2], b.fold("M150 600 Q138 680 122 776 L140 776 L160 600 Z M90 618 Q112 612 132 624 Q112 626 90 618 Z", sh, mir))
                    else:
                        art += clipped([s2], b.fold("M668 640 Q660 700 632 780 L648 780 L684 640 Z", sh, mir))
                    fa += g % art
                if sleeve == "rolled" and m:
                    fa = fa.replace("@", "")
                    c = b.path("M74 621 C92 610 130 612 155 630 L150 660 C147 666 143 665 139 659 C124 649 96 647 81 654 C74 656 72 652 72 645 Z", mir)
                    fa += b.fold("M80 652 Q112 644 141 656 L140 676 Q112 652 80 664 Z", b.skin_sh, mir)
                    fa += part([c], col, None, 5.6) + clipped([c], b.fold("M155 626 Q142 640 142 662 L156 664 Z", sh, mir))
                elif sleeve == "rolled":
                    fa += part(band(lerp(el, wr, 0.12), lerp(el, wr, 0.26), 27 * px), col, sh, 5, 0.2 * u)
                if cuff and sleeve in ("long", "threeq"):
                    r = pf[-1][1] + 0.12 * u
                    fa += part(band(lerp(el, wr, t - 0.09), end, r), cuff, None, 4.5, ink=ink_of(cuff))
                elif sleeve in ("long", "threeq"):
                    fa += part(band(lerp(el, wr, t - 0.015), end, pf[-1][1]), sh, None, 4, ink=ink)
                if sleeve == "elbow":
                    fa = fa
                    ua += part(band(lerp(shp, el, 0.92), el, pu[-1][1] * 1.02), cuff or col, None, 4, ink=ink)
                if stripe:
                    for i, sc in enumerate(stripe):
                        off = sx * (cl_u[0][1] * px - (0.7 + 0.9 * i) * u)
                        ua += clipped([s_], line("M %s L %s" % (P(shp[0] + off, shp[1] - 2 * u), P(el[0] + off, el[1] + u)), sc, 0.5 * u))
                        if sleeve != "elbow":
                            fa += clipped([s2], line("M %s L %s" % (P(el[0] + off, el[1]), P(end[0] + off * 0.72, end[1] - 1.6 * u)), sc, 0.5 * u))
                if print_:
                    ua += pattern([s_], print_, 4.2 * u, _box(shp, el, 4 * u), print_cols, 31 if k == "l" else 32)
                    if sleeve != "elbow":
                        fa += pattern([s2], print_, 4.2 * u, _box(el, end, 4 * u), print_cols, 33 if k == "l" else 34)
                if puffy:
                    for lyr, a_, b_, r in ((0, shp, el, cl_u[1][1] * px), (1, el, end, cl_f[1][1] * px)):
                        q = "".join(line("M %s q %s %s" % (P(lerp(a_, b_, t_)[0] - r, lerp(a_, b_, t_)[1]), P(r, 0.8 * u), P(2 * r, 0)), ink, 2.2) for t_ in (0.3, 0.62))
                        if lyr:
                            fa += clipped([s2], q)
                        else:
                            ua += clipped([s_], q)
            if band_col and sleeve in ("long", "threeq"):         # the shirt's cuff peeping out of a jacket
                fa = part(band(lerp(el, wr, 0.93), lerp(el, wr, 0.995), 22.5 * px), band_col, None, 4) + fa
        L["upper_arm_" + k], L["forearm_" + k] = ua, fa
    return L


def hands(b, prefix="hand", **kw):
    """hand_l / hand_r in every shape (open + relax, palm, point, fist, aim, namaste)"""
    j = b.j
    L = {}
    for k in ("l", "r"):
        w, ang = j["wr_" + k], j["fa_" + k]
        kk = dict(kw)
        if k == "r" and "bangles_r" in kk:
            kk["bangles"] = kk["bangles_r"]
        kk.pop("bangles_r", None)
        if k == "l" and "bangles_l" in kk:
            kk["bangles"] = kk["bangles_l"]
        kk.pop("bangles_l", None)
        L["%s_%s" % (prefix, k)] = hand(w, ang, b.hk, b.skin, b.skin_sh, "open", k, **kk)
        for s in HAND_SHAPES:
            L["%s_%s_%s" % (prefix, k, s)] = hand(w, ang, b.hk, b.skin, b.skin_sh, s, k, **kk)
    return L


# ================================================================== skirts, dupattas, necklaces
def skirt(b, kind, col, sh, border=None, print_=None, print_cols=None, sequins=None, pleats=False, gota=False, top=None, hem_t=0.32):
    """skirt layer (hips bone): midi | lehenga | saree | anarkali"""
    j, u = b.j, b.u
    rx, ry = j["root"]
    wy = top if top is not None else ry - b.wz * u
    hy = ry - 4 * u
    o = []
    if kind == "midi":
        hl, hr = lerp(j["kn_l"], j["an_l"], hem_t), lerp(j["kn_r"], j["an_r"], hem_t)
        hem = max(hl[1], hr[1])
        sk = path_of([("M", [(rx - 4.8 * u, wy)]), ("L", [(rx + 4.8 * u, wy)]), ("Q", [(rx + 9 * u, hy), (hl[0] + 6.5 * u, hem)]),
                      ("Q", [(rx + 3 * u, hem + 2 * u), (rx, hem + 0.6 * u)]), ("Q", [(rx - 3 * u, hem + 2 * u), (hr[0] - 6.5 * u, hem)]),
                      ("Q", [(rx - 9 * u, hy), (rx - 4.8 * u, wy)])])
        box = (rx - 15 * u, wy, rx + 15 * u, hem + 3 * u)
        o.append(part([sk], col, sh, cs=1.0 * u, light=(-0.7, -0.6)))
        for dx in ((-4, -2.5, -1, 1, 2.5, 4) if pleats else (-4, -1.5, 1.5, 4)):
            o.append(line("M %s Q %s %s" % (P(rx + dx * 0.6 * u, wy + 2 * u), P(rx + dx * 1.1 * u, (wy + hem) / 2), P(rx + dx * 1.5 * u, hem - 0.2 * u)), sh, 3,
                          'opacity="0.75"'))
    elif kind in ("lehenga", "anarkali", "saree"):
        hem = max(j["an_l"][1], j["an_r"][1]) + (3.0 if kind != "saree" else 3.4) * u
        wide = {"lehenga": 17, "anarkali": 15, "saree": 9.5}[kind]
        sk = path_of([("M", [(rx - 4.8 * u, wy)]), ("L", [(rx + 4.8 * u, wy)]),
                      ("C", [(rx + 9 * u, hy), (rx + wide * 0.88 * u, hem - 12 * u), (rx + wide * u, hem - 1 * u)]),
                      ("Q", [(rx + wide * 0.7 * u, hem + 1.4 * u), (rx + 6 * u, hem)]), ("Q", [(rx, hem + 1.6 * u), (rx - 6 * u, hem)]),
                      ("Q", [(rx - wide * 0.7 * u, hem + 1.4 * u), (rx - wide * u, hem - 1 * u)]),
                      ("C", [(rx - wide * 0.88 * u, hem - 12 * u), (rx - 9 * u, hy), (rx - 4.8 * u, wy)])])
        box = (rx - 20 * u, wy, rx + 20 * u, hem + 3 * u)
        o.append(part([sk], col, sh, cs=1.2 * u, light=(-0.7, -0.6)))
        if kind == "saree":         # front pleats fanning out of the waist
            for dx in (-1.5, -0.5, 0.5, 1.5, 2.5):
                o.append(line("M %s L %s" % (P(rx + 1.0 * u + dx * 0.3 * u, wy + 4 * u), P(rx + 1.0 * u + dx * 1.3 * u, hem - 0.6 * u)), sh, 3))
            o.append(line("M %s Q %s %s" % (P(rx - 4.6 * u, wy + 1 * u), P(rx + 2 * u, wy + 6 * u), P(rx + 8.5 * u, wy + 12 * u)), border or sh, 0.9 * u))
        else:
            for dx in (-10, -5, 0, 5, 10):
                o.append(line("M %s Q %s %s" % (P(rx + dx * 0.25 * u, wy + 2 * u), P(rx + dx * 0.8 * u, (wy + hem) / 2), P(rx + dx * 1.4 * u, hem - 1.2 * u)), sh, 3.5,
                              'opacity="0.8"'))
    if print_:
        o.append(pattern([sk], print_, 4.2 * u, box, print_cols, 7))
    if sequins:
        o.append(pattern([sk], "sequins", 2.2 * u, box, sequins, 8))
    if border:
        hem_y = box[3] - 3 * u
        bw = (3.2 if kind != "midi" else 1.4) * u
        o.append(clipped([sk], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (box[0], hem_y - bw, box[2] - box[0], bw + 3 * u, border)))
        if gota:
            o.append(clipped([sk], "".join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (
                box[0] + i * 1.6 * u, hem_y - bw, 0.8 * u, 1.2 * u, c) for i, c in enumerate(["#ff5c7a", "#ffd166", "#4cc9f0", "#90be6d", "#c77dff"] * 6))))
        o.append(clipped([sk], line("M %.1f %.1f L %.1f %.1f" % (box[0], hem_y - bw, box[2], hem_y - bw), INK, 2.5, 'opacity="0.6"')))
    return "".join(o), wy


def dupatta(b, kind, col, edge, op=0.85, tassels=None, print_=None, print_cols=None, cols3=None):
    """dupatta layer (torso bone): sash (over her left shoulder) | both (around the neck, both ends down) |
    pallu (saree: over her left shoulder, spread across the front) | stole (his: around the neck)"""
    j, u = b.j, b.u
    rx, ry = j["root"]
    nx, ny = j["neck"]
    sl, sr = j["sh_l"], j["sh_r"]
    wy = ry - b.wz * u
    o = []
    if kind == "sash":
        sash = path_of([("M", [(sl[0] - 1.6 * u, sl[1] - 1.6 * u)]), ("L", [(sl[0] + 2.4 * u, sl[1] + 0.6 * u)]), ("L", [(rx - 3 * u, wy + 4 * u)]),
                        ("L", [(rx - 7.4 * u, wy + 1.6 * u)])])
        tail = path_of([("M", [(sl[0] + 1.2 * u, sl[1])]), ("L", [(sl[0] + 3.8 * u, sl[1] + 1 * u)]), ("L", [(sl[0] + 4.6 * u, wy + 14 * u)]),
                        ("L", [(sl[0] + 1.6 * u, wy + 15 * u)])])
        o.append(part([sash], col, None, 3.5, opacity=op))
        o.append(line("M %s L %s" % (P(sl[0] + 2.4 * u, sl[1] + 0.6 * u), P(rx - 3 * u, wy + 4 * u)), edge, 0.6 * u))
        o.append(part([tail], col, None, 3.5, opacity=op))
        o.append(line("M %s L %s" % (P(sl[0] + 4.6 * u, wy + 14 * u), P(sl[0] + 1.6 * u, wy + 15 * u)), edge, 0.6 * u))
        ends = [((sl[0] + 4.6 * u, wy + 14 * u), (sl[0] + 1.6 * u, wy + 15 * u))]
    elif kind == "both":
        o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(sr[0] + 0.5 * u, sr[1] - 1.4 * u), P(nx, ny + 6 * u), P(sl[0] - 0.5 * u, sl[1] - 1.4 * u),
                                                         P(sl[0] + 0.6 * u, sl[1] + 1.4 * u), P(nx, ny + 9 * u), P(sr[0] - 0.6 * u, sr[1] + 1.4 * u)))],
                      col, None, 3.5, opacity=op))
        ends = []
        for sx, s_ in ((1, sl), (-1, sr)):
            tail = path_of([("M", [(s_[0] - sx * 0.6 * u, s_[1] - 0.6 * u)]), ("L", [(s_[0] + sx * 2.6 * u, s_[1] + 0.6 * u)]), ("L", [(s_[0] + sx * 3.2 * u, wy + 16 * u)]),
                            ("L", [(s_[0] + sx * 0.2 * u, wy + 16.6 * u)])])
            o.append(part([tail], col, None, 3.5, opacity=op))
            ends.append(((s_[0] + sx * 3.2 * u, wy + 16 * u), (s_[0] + sx * 0.2 * u, wy + 16.6 * u)))
            o.append(line("M %s L %s" % (P(*ends[-1][0]), P(*ends[-1][1])), edge, 0.6 * u))
        o.append(line("M %s Q %s %s" % (P(sr[0] - 0.6 * u, sr[1] + 1.4 * u), P(nx, ny + 9 * u), P(sl[0] + 0.6 * u, sl[1] + 1.4 * u)), edge, 0.5 * u))
    elif kind == "pallu":
        # from the right hip (viewer left) up across the chest, over her LEFT shoulder (viewer right), hanging down the back
        sheet = path_of([("M", [(rx - 5.4 * u, wy + 2.4 * u)]), ("L", [(rx - 1.0 * u, wy + 4.0 * u)]), ("L", [(sl[0] + 2.6 * u, sl[1] + 0.8 * u)]),
                         ("L", [(sl[0] - 1.4 * u, sl[1] - 1.4 * u)]), ("Q", [(nx + 0.5 * u, ny + 4 * u), (rx - 5.4 * u, wy + 2.4 * u)])])
        back = path_of([("M", [(sl[0] + 0.4 * u, sl[1] - 0.4 * u)]), ("L", [(sl[0] + 3.4 * u, sl[1] + 0.8 * u)]), ("L", [(sl[0] + 4.4 * u, ry + 2 * u)]),
                        ("L", [(sl[0] + 1.0 * u, ry + 3 * u)])])
        o.append(part([back], darker(col, 0.12), None, 3.5))
        o.append(part([sheet], col, darker(col, 0.15), 3.5, 0.6 * u))
        if print_:
            o.append(pattern([sheet, back], print_, 3.4 * u, (rx - 12 * u, ny - 2 * u, sl[0] + 6 * u, ry + 4 * u), print_cols, 5))
        o.append(line("M %s L %s" % (P(rx - 1.0 * u, wy + 4.0 * u), P(sl[0] + 2.6 * u, sl[1] + 0.8 * u)), edge, 1.2 * u))
        o.append(line("M %s Q %s %s" % (P(sl[0] - 1.4 * u, sl[1] - 1.4 * u), P(nx + 0.5 * u, ny + 4 * u), P(rx - 5.4 * u, wy + 2.4 * u)), edge, 0.6 * u))
        o.append(line("M %s L %s" % (P(sl[0] + 4.4 * u, ry + 2 * u), P(sl[0] + 1.0 * u, ry + 3 * u)), edge, 1.2 * u))
        ends = []
    elif kind == "stole":            # his scarf: around the neck, both ends down the front
        cs = cols3 or [col]
        w = u * 1.35
        ends = []
        for i, (sx, s_) in enumerate(((1, sl), (-1, sr))):
            x0 = nx + sx * 2.2 * w
            tail = poly([(x0 - 1.2 * u, ny - 0.6 * u), (x0 + 1.4 * u, ny - 0.6 * u), (x0 + 1.6 * u + sx * 0.6 * u, ry - 2 * u), (x0 - 1.4 * u + sx * 0.6 * u, ry - 1.6 * u)])
            if len(cs) == 3:
                inner = "".join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x0 - 3 * u, ny - u + t * (ry - ny) / 3, 6 * u, (ry - ny) / 3 + 1, c)
                                for t, c in enumerate(cs))
                o.append(part([tail], cs[1], None, 3.5) + clipped([tail], inner))
            else:
                o.append(part([tail], col, darker(col, 0.15), 3.5, 0.3 * u))
        o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 3.4 * w, ny - 1.6 * u), P(nx, ny + 0.6 * u), P(nx + 3.4 * w, ny - 1.6 * u),
                                                         P(nx + 3.2 * w, ny + 0.6 * u), P(nx, ny + 2.4 * u), P(nx - 3.2 * w, ny + 0.6 * u)))], cs[0], None, 3.5))
    if tassels:
        for a_, b_ in ends:
            for t, c in zip((0.15, 0.5, 0.85), tassels if isinstance(tassels, (list, tuple)) else [tassels] * 3):
                p = lerp(a_, b_, t)
                o.append(line("M %s l 0 %.1f" % (P(*p), 1.2 * u), INK, 2) + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="2"/>' % (
                    p[0], p[1] + 1.6 * u, 0.6 * u, c, INK))
    return "".join(o)


def necklace(b, kind, col="#d9a431", gem="#d42a44"):
    j, u = b.j, b.u
    nx, ny = j["neck"]
    w = u * (1.35 if b.male else 1.2)
    o = []
    if kind == "pendant":
        o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="2.5" fill="none"/>' % (P(nx - 1.6 * w, ny - 0.8 * u), P(nx, ny + 2.4 * u), P(nx + 1.6 * w, ny - 0.8 * u), col))
        o.append(heart(nx, ny + 2.9 * u, 0.7 * u, gem, 2))
    elif kind == "chain":
        o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="2.5" fill="none"/>' % (P(nx - 1.7 * w, ny - 0.8 * u), P(nx, ny + 2.0 * u), P(nx + 1.7 * w, ny - 0.8 * u), col))
    elif kind in ("beads", "pearls", "mala"):
        n, r, dy, w = {"beads": (11, 0.32, 2.4, 2.0), "pearls": (13, 0.3, 1.2, 1.7), "mala": (17, 0.34, 7.5, 2.6)}[kind]
        cols = (["#ff4d8d", "#ffc93c", "#2bb3a5", "#7b5cff"] if kind == "beads" else ["#fffaf0"])
        for i in range(n):
            t = i / (n - 1)
            x = nx - w * u + 2 * w * u * t
            y = ny - 0.8 * u + dy * u * (1 - (2 * t - 1) ** 2)
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1.5"/>' % (x, y, r * u, cols[i % len(cols)], INK))
    elif kind in ("choker", "polki", "kundan"):
        o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="%.1f" fill="none"/>' % (P(nx - 1.8 * w, ny - 1.0 * u), P(nx, ny + 1.0 * u), P(nx + 1.8 * w, ny - 1.0 * u),
                                                                                     col, 0.9 * u))
        for i in range(7):
            t = i / 6
            x = nx - 1.6 * w + 3.2 * u * t
            y = ny - 0.8 * u + 1.6 * u * (1 - (2 * t - 1) ** 2) + 0.6 * u
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1"/>' % (x, y + 0.45 * u, 0.42 * u, gem if kind != "polki" else "#f6f6f6", darker(col, 0.5)))
        if kind == "kundan":         # + a long rani haar
            o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="%.1f" fill="none"/>' % (P(nx - 2.2 * w, ny - 0.4 * u), P(nx, ny + 12 * u), P(nx + 2.2 * w, ny - 0.4 * u),
                                                                                         col, 0.45 * u))
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="2"/>' % (nx, ny + 6.8 * u, 0.9 * u, gem, INK))
    elif kind == "lanyard":
        o.append('<path d="M %s L %s L %s" stroke="%s" stroke-width="%.1f" fill="none" stroke-linejoin="round"/>' % (
            P(nx - 1.8 * w, ny - 0.6 * u), P(nx, ny + 9 * u), P(nx + 1.8 * w, ny - 0.6 * u), col, 0.45 * u))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="#ffffff" stroke="%s" stroke-width="2.5"/>' % (nx - 1.5 * w, ny + 9 * u, 3 * u, 4 * u, INK))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#9fc3e6"/>' % (nx - 1.1 * w, ny + 9.5 * u, 1.2 * u, 1.4 * u))
        o.append(line("M %s L %s M %s L %s" % (P(nx - 1.1 * w, ny + 11.6 * u), P(nx + 1.1 * w, ny + 11.6 * u), P(nx - 1.1 * w, ny + 12.4 * u), P(nx + 0.6 * u, ny + 12.4 * u)),
                      "#8a8a8a", 2))
    return "".join(o)


def sleeve_shape(b, k):
    """the long sleeve's upper arm (for prints that run over it)"""
    return sleeve_tube(b.j["sh_" + k], b.j["el_" + k], _upto(ARM_CLOTH[b.male][0], 1, b.px), k)[0]


def fore_shape(b, k):
    return _fore(b.j["el_" + k], lerp(b.j["el_" + k], b.j["wr_" + k], 0.93), _upto(ARM_CLOTH[b.male][1], 0.93, b.px), k)[0]
