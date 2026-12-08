"""Garments for the new look, cut into the rig's parts: thigh / shin / foot, pelvis, skirt, torso, dupatta,
jewellery_neck, upper_arm / forearm, hands. Each outfit is a spec dict (see abhishek.py / vidhi.py LOOKS)."""
import math

from kit import (INK, P, band, circ, clipped, d_, darker, ell, flower, heart, hand, lerp, lighter, limb, line, nid, part, path_of,
                 pattern, poly, seg, seg_part, stripes_h, wedge, zigzag, HAND_SHAPES)

ARC_L, ARC_R = (-70, 40), (140, 250)          # the inked outer half of a shoulder cap (her/his left arm = viewer right)


def _arc(side):
    return ARC_L if side == "l" else ARC_R


def _sx(side):
    return 1 if side == "l" else -1


# ================================================================== legs
def legs(b, kind, col, sh, extra=None):
    """thigh_* / shin_* (+ pelvis) for trousers of `kind`; skin legs for kind == 'skin'"""
    j, u = b.j, b.u
    ex = extra or {}
    L = {}
    m = b.male
    R = {  # (hip, knee, knee-shin, ankle) radii in u
        "skin": (2.6, 1.8, 1.8, 1.15),
        "pants": (3.7, 2.7, 2.7, 2.3) if m else (3.1, 2.25, 2.25, 1.8),
        "jeans": (3.6, 2.6, 2.6, 2.2) if m else (3.1, 2.2, 2.2, 1.75),
        "joggers": (3.8, 2.8, 2.8, 2.0) if m else (3.2, 2.35, 2.35, 1.6),
        "churidar": (3.5, 2.3, 2.3, 1.9) if m else (2.9, 2.0, 2.0, 1.35),
        "jodhpurs": (4.6, 2.5, 2.5, 2.0),
        "pyjama": (3.9, 3.1, 3.1, 2.9) if m else (3.4, 2.9, 2.9, 2.7),
        "cargo": (3.9, 2.9, 2.9, 2.5) if m else (3.3, 2.5, 2.5, 2.1),
        "flared": (3.6, 2.6, 2.6, 3.4),
        "wide": (3.6, 3.3, 3.3, 4.6) if m else (3.4, 3.2, 3.2, 4.5),
    }[kind]
    R = tuple(r * u for r in R)
    skin = kind == "skin"
    if skin:
        col, sh = b.skin, b.skin_sh
    for k in ("l", "r"):
        hip, kn, an = j["hip_" + k], j["kn_" + k], j["an_" + k]
        end = (an[0], an[1] + (0.0 if skin else 1.0 * u))
        th = seg_part(hip, kn, R[0], R[1], col, sh, "closed", cs=0.9 * u)
        if kind in ("wide", "pyjama", "flared"):          # a straight hem, not a rounded one
            sp, ca, _ = seg(kn, end, R[2], R[3])
            hem = path_of([("M", [(end[0] - R[3], end[1] - 0.5 * u)]), ("Q", [(end[0], end[1] + 0.6 * u), (end[0] + R[3], end[1] - 0.5 * u)]),
                           ("L", [(end[0] + R[3], end[1] - 2 * u)]), ("L", [(end[0] - R[3], end[1] - 2 * u)])])
            shn = part([ca, sp, hem], col, sh, cs=0.8 * u, outline=[sp, hem], shade_shapes=[sp, hem])
        else:
            shn = seg_part(kn, end, R[2], R[3], col, sh, "open", cs=0.8 * u)
        if not skin:
            sx = _sx(k)
            th += line("M %s Q %s %s" % (P(*lerp(kn, hip, 0.25)), P(kn[0] + sx * 0.3 * u, kn[1] - 0.6 * u), P(kn[0] + sx * 0.2 * u, kn[1] + 0.4 * u)), sh, 3)
            shn += line("M %s Q %s %s" % (P(kn[0] + sx * 0.2 * u, kn[1] + 0.6 * u), P(kn[0] + sx * 0.5 * u, kn[1] + 3 * u), P(*lerp(kn, end, 0.35))), sh, 3)
            if ex.get("stripe"):
                c, w = ex["stripe"], 0.55 * u
                th += line("M %s L %s" % (P(hip[0] + sx * (R[0] - 0.4 * u), hip[1]), P(kn[0] + sx * (R[1] - 0.35 * u), kn[1])), c, w)
                shn += line("M %s L %s" % (P(kn[0] + sx * (R[2] - 0.35 * u), kn[1]), P(end[0] + sx * (R[3] - 0.3 * u), end[1])), c, w)
                if ex.get("stripe2"):
                    th += line("M %s L %s" % (P(hip[0] + sx * (R[0] - 1.3 * u), hip[1]), P(kn[0] + sx * (R[1] - 1.1 * u), kn[1])), ex["stripe2"], w * 0.7)
                    shn += line("M %s L %s" % (P(kn[0] + sx * (R[2] - 1.1 * u), kn[1]), P(end[0] + sx * (R[3] - 1.0 * u), end[1])), ex["stripe2"], w * 0.7)
            if kind == "joggers":
                shn += part(band(lerp(kn, end, 0.86), end, R[3] + 0.15 * u), darker(col, 0.12), None, 3.5)
            if kind == "churidar":
                for t in (0.55, 0.65, 0.75, 0.85):
                    p = lerp(kn, end, t)
                    shn += line("M %s q %s %s" % (P(p[0] - R[3] * 1.05, p[1]), P(R[3] * 1.05, 0.7 * u), P(R[3] * 2.1, 0)), sh, 2.5)
            if kind == "cargo":
                p = lerp(hip, kn, 0.55)
                th += part([poly([(p[0] + sx * 1.0 * u, p[1] - 2.2 * u), (p[0] + sx * 3.6 * u, p[1] - 2.2 * u), (p[0] + sx * 3.5 * u, p[1] + 2.2 * u),
                                  (p[0] + sx * 1.1 * u, p[1] + 2.2 * u)])], col, sh, 3, 0.3 * u)
                th += line("M %s L %s" % (P(p[0] + sx * 1.0 * u, p[1] - 1.2 * u), P(p[0] + sx * 3.6 * u, p[1] - 1.2 * u)), sh, 2.5)
            if ex.get("cuffs"):
                shn += part(band(lerp(kn, end, 0.86), lerp(kn, end, 0.97), R[3] + 0.1 * u), sh, None, 3.5)
            if ex.get("print"):
                th += pattern(limb(hip, kn, R[0], R[1]), ex["print"], 4.2 * u, _box(hip, kn, 5 * u), ex["print_cols"], 11 if k == "l" else 12)
                shn += pattern(limb(kn, end, R[2], R[3]), ex["print"], 4.2 * u, _box(kn, end, 5 * u), ex["print_cols"], 13 if k == "l" else 14)
        L["thigh_" + k], L["shin_" + k] = th, shn
    L["pelvis"] = pelvis(b, col, sh, R[0], ex.get("belt"))
    return L


def _box(a, b_, pad):
    return (min(a[0], b_[0]) - pad, min(a[1], b_[1]) - pad, max(a[0], b_[0]) + pad, max(a[1], b_[1]) + pad)


def pelvis(b, col, sh, r_hip, belt=None, top=None):
    """the hips of the trousers: covers the thigh tops; inked on the top and the sides only (it flows into the legs)"""
    j, u = b.j, b.u
    rx, ry = j["root"]
    hw = (abs(j["hip_l"][0]) + r_hip + 0.15 * u) * (1.0 if b.male else 0.93)
    wy = top if top is not None else ry - (8 if b.male else 13) * u
    ww = (6.8 if b.male else 4.9) * u
    side = [(hw * 0.98, ry + 4 * u), (hw, ry + 1 * u)]
    fill = path_of([("M", [(-ww, wy)]), ("L", [(ww, wy)]), ("Q", [(hw * 0.97, ry - 4 * u), side[1]]), ("L", [side[0]]),
                    ("Q", [(4 * u, ry + 6 * u), (0, ry + 5 * u)]), ("Q", [(-4 * u, ry + 6 * u), (-side[0][0], side[0][1])]),
                    ("L", [(-side[1][0], side[1][1])]), ("Q", [(-hw * 0.97, ry - 4 * u), (-ww, wy)])])
    outline = path_of([("M", [(-side[0][0], side[0][1])]), ("L", [(-side[1][0], side[1][1])]), ("Q", [(-hw * 0.97, ry - 4 * u), (-ww, wy)]),
                       ("L", [(ww, wy)]), ("Q", [(hw * 0.97, ry - 4 * u), side[1]]), ("L", [side[0]])], close=False)
    out = part([fill], col, sh, cs=0.8 * u, outline=[outline])
    out += line("M %s Q %s %s" % (P(0.3 * u, wy + 2 * u), P(0.6 * u, ry), P(0, ry + 4.4 * u)), sh, 3)
    if belt:
        out += part([poly([(-ww - 0.2 * u, wy), (ww + 0.2 * u, wy), (ww + 0.35 * u, wy + 1.3 * u), (-ww - 0.35 * u, wy + 1.3 * u)])], belt, None, 3)
        out += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="#d9b45a" stroke="%s" stroke-width="2.5"/>' % (-1 * u, wy - 0.1 * u, 2 * u, 1.5 * u, INK)
    return out


# ================================================================== shoes
def shoes(b, kind, c=("#ffffff", "#e3e3e3", "#cfcfcf"), accent=None):
    j, u = b.j, b.u
    L = {}
    for k in ("l", "r"):
        ax, ay = j["an_" + k]
        t = _sx(k)
        s = u * (1.0 if b.male else 0.82)

        def q(x, y):
            return P(ax + t * x * s, ay + y * s)
        o = []
        if kind in ("sneakers", "loafers", "oxfords", "hiking", "flats"):
            top = {"hiking": -1.6, "sneakers": 0.4, "loafers": 0.9, "oxfords": 0.7, "flats": 1.4}[kind]
            d = "M %s C %s %s %s C %s %s %s C %s %s %s Z" % (q(-2.5, top), q(-3.3, 2.4), q(-2.3, 3.8), q(0, 3.8), q(3.0, 3.9), q(4.7, 3.1), q(4.3, 1.8),
                                                           q(4.0, 0.6), q(2.2, top), q(-2.5, top))
            o.append(part([d_(d)], c[0], c[1], 4.5, 0.25 * u))
            o.append(line("M %s L %s" % (q(-2.8, 3.0), q(4.4, 3.0)), c[2], 0.35 * u if kind in ("sneakers", "hiking") else 0.2 * u))
            if kind == "sneakers":
                o.append(line("M %s Q %s %s" % (q(0.2, 1.0), q(1.4, 1.8), q(2.6, 1.6)), accent or c[2], 3.5))
                o.append(line("M %s L %s M %s L %s" % (q(-0.6, 0.6), q(0.6, 1.2), q(0.2, 0.2), q(1.2, 0.8)), "#bdbdbd", 2.5))
            elif kind == "loafers":
                o.append(line("M %s Q %s %s" % (q(-0.6, 1.4), q(1.2, 2.0), q(2.8, 1.4)), c[2], 3))
            elif kind == "oxfords":
                o.append(line("M %s L %s M %s L %s" % (q(-0.4, 1.0), q(1.0, 1.4), q(-0.2, 1.8), q(1.2, 2.1)), c[2], 2.5))
                o.append('<path d="M %s Q %s %s" stroke="#ffffff" stroke-width="2.5" fill="none" opacity="0.35"/>' % (q(1.8, 2.0), q(3.0, 2.2), q(3.6, 2.8)))
            elif kind == "hiking":
                o.append("".join(line("M %s L %s" % (q(-1.4, y), q(1.0, y + 0.4)), accent or "#e8d7b8", 2.5) for y in (-1.0, 0.0, 1.0)))
        elif kind == "heels":
            o.append(part([d_("M %s C %s %s %s L %s Z" % (q(-1.8, -0.6), q(-2.2, 2.6), q(2.4, 3.0), q(2.6, 1.2), q(1.8, -0.6))),
                           poly([(ax - t * 1.6 * s, ay + 1.2 * s), (ax - t * 0.6 * s, ay + 1.2 * s), (ax - t * 0.8 * s, ay + 3.6 * s), (ax - t * 1.6 * s, ay + 3.6 * s)])],
                          c[0], c[1], 4, 0.2 * u))
        elif kind in ("sandals", "juttis", "mojaris"):
            if kind == "sandals":
                o.append(part([d_("M %s C %s %s %s C %s %s %s Z" % (q(-1.6, -0.4), q(-2.2, 2.6), q(3.2, 3.6), q(3.4, 1.8), q(3.0, 0.4), q(1.2, -0.6), q(-1.6, -0.4)))],
                              b.skin, b.skin_sh, 4, 0.2 * u))
                o.append(part([ell((ax + t * 0.8 * s, ay + 3.0 * s), 3.0 * s, 0.7 * s)], c[0], None, 3))
                o.append(line("M %s L %s M %s L %s" % (q(-1.2, 0.6), q(2.2, 2.2), q(2.0, 0.4), q(-0.6, 2.2)), c[1], 0.45 * u))
            else:
                d = "M %s C %s %s %s C %s %s %s C %s %s %s Z" % (q(-2.4, 0.6), q(-3.0, 2.6), q(-1.8, 3.6), q(0.6, 3.6), q(3.2, 3.6), q(5.0, 2.8), q(5.6, 0.8),
                                                               q(4.2, 1.4), q(2.4, 0.8), q(-2.4, 0.6))
                o.append(part([d_(d)], c[0], c[1], 4, 0.2 * u))
                o.append("".join('<circle cx="%s" cy="%s" r="%.1f" fill="%s"/>' % (*q(x, 2.2).split(","), 0.28 * u, c[2]) for x in (0.0, 1.2, 2.4)))
        L["foot_" + k] = "".join(o)
    return L


# ================================================================== torsos
def neck(b):
    j, u = b.j, b.u
    nx, ny = j["neck"]
    if b.male:
        return (part(limb((nx, ny - 4.2 * u), (nx, ny + 1.2 * u), 1.75 * u, 1.95 * u), b.skin) +
                '<path d="M %s Q %s %s Z" fill="%s"/>' % (P(nx - 1.75 * u, ny - 2.8 * u), P(nx, ny - 0.6 * u), P(nx + 1.75 * u, ny - 2.8 * u), b.skin_sh))
    return (part(limb((nx, ny - 3.6 * u), (nx, ny + 1.8 * u), 1.45 * u, 1.65 * u), b.skin) +
            '<path d="M %s Q %s %s Z" fill="%s"/>' % (P(nx - 1.4 * u, ny - 3 * u), P(nx, ny - 0.8 * u), P(nx + 1.4 * u, ny - 3 * u), b.skin_sh))


def m_body(b, hem_off, flare=0.0, puff=0.0, waist_in=0.0):
    """a man's top from the collar to the hem (root + hem_off u); flare widens the hem, puff the whole garment"""
    j, u = b.j, b.u
    nx, ny = j["neck"]
    rx, ry = j["root"]
    sl, sr = j["sh_l"], j["sh_r"]
    waist = ry - 9 * u
    hem = ry + hem_off * u
    pf = puff * u
    wx = (6.4 - waist_in) * u + pf
    hx = 7.0 * u + pf + flare * u
    cmds = [("M", [(nx - 1.9 * u, ny - 0.5 * u)]), ("Q", [(nx, ny + 0.6 * u), (nx + 1.9 * u, ny - 0.5 * u)]),
            ("Q", [(sl[0] - 3 * u, sl[1] - 2.5 * u - pf * 0.5), (sl[0] + 0.6 * u + pf * 0.4, sl[1] - 2.0 * u - pf * 0.3)]),
            ("Q", [(sl[0] + 2.9 * u + pf, sl[1] - 1.0 * u), (sl[0] + 1.2 * u + pf, sl[1] + 4.2 * u)]),
            ("C", [(sl[0] - 1.6 * u + pf, sl[1] + 11 * u), (rx + wx + 0.2 * u, waist - 6 * u), (rx + wx, waist)])]
    if hem_off > 6:
        cmds += [("Q", [(rx + 7.6 * u + pf, ry - 2 * u), (rx + 7.4 * u + pf + flare * u * 0.3, ry + 2 * u)]),
                 ("L", [(rx + hx, hem - 0.8 * u)]), ("Q", [(rx + hx * 0.5, hem + 0.6 * u), (rx, hem + 0.4 * u)]),
                 ("Q", [(rx - hx * 0.5, hem + 0.6 * u), (rx - hx, hem - 0.8 * u)]),
                 ("L", [(rx - 7.4 * u - pf - flare * u * 0.3, ry + 2 * u)]), ("Q", [(rx - 7.6 * u - pf, ry - 2 * u), (rx - wx, waist)])]
    else:
        cmds += [("Q", [(rx + hx - 0.2 * u, hem - 4 * u), (rx + hx, hem - 1 * u)]),
                 ("Q", [(rx + hx - 0.2 * u, hem + 0.5 * u), (rx + 4.6 * u, hem)]), ("Q", [(rx, hem + 1.4 * u), (rx - 4.6 * u, hem)]),
                 ("Q", [(rx - hx + 0.2 * u, hem + 0.5 * u), (rx - hx, hem - 1 * u)]), ("Q", [(rx - hx + 0.2 * u, hem - 4 * u), (rx - wx, waist)])]
    cmds += [("C", [(rx - wx - 0.2 * u, waist - 6 * u), (sr[0] + 1.6 * u - pf, sr[1] + 11 * u), (sr[0] - 1.2 * u - pf, sr[1] + 4.2 * u)]),
             ("Q", [(sr[0] - 2.9 * u - pf, sr[1] - 1.0 * u), (sr[0] - 0.6 * u - pf * 0.4, sr[1] - 2.0 * u - pf * 0.3)]),
             ("Q", [(sr[0] + 3 * u, sr[1] - 2.5 * u - pf * 0.5), (nx - 1.9 * u, ny - 0.5 * u)])]
    return path_of(cmds), hem


def f_body(b, neck_kind="sweetheart", hem=None, flare=0.0, puff=0.0):
    """a woman's top; hem = absolute y (default: the natural waist). Below the waist it follows the hips (kurti)."""
    j, u = b.j, b.u
    nx, ny = j["neck"]
    rx, ry = j["root"]
    sl, sr = j["sh_l"], j["sh_r"]
    wy = ry - 13 * u
    bottom = wy + 0.3 * u if hem is None else hem
    bust = ny + 8 * u
    pf = puff * u
    nl = {"sweetheart": [("Q", [(nx - 2.6 * u, ny - 0.2 * u), (nx - 2.0 * u, ny + 1.6 * u)]), ("Q", [(nx - 1.1 * u, ny + 3.0 * u), (nx, ny + 2.3 * u)]),
                         ("Q", [(nx + 1.1 * u, ny + 3.0 * u), (nx + 2.0 * u, ny + 1.6 * u)]), ("Q", [(nx + 2.6 * u, ny - 0.2 * u), (sl[0] - 0.8 * u, sl[1] - 1 * u)])],
          "round": [("Q", [(nx, ny + 2.6 * u), (sl[0] - 0.8 * u, sl[1] - 1 * u)])],
          "crew": [("Q", [(nx - 1.8 * u, ny - 1.4 * u), (nx - 1.4 * u, ny + 0.2 * u)]), ("Q", [(nx, ny + 1.2 * u), (nx + 1.4 * u, ny + 0.2 * u)]),
                   ("Q", [(nx + 1.8 * u, ny - 1.4 * u), (sl[0] - 0.8 * u, sl[1] - 1.2 * u)])],
          "v": [("L", [(nx, ny + 4.5 * u)]), ("L", [(nx + 1.9 * u, ny - 1.0 * u)]), ("Q", [(nx + 3 * u, ny - 0.6 * u), (sl[0] - 0.8 * u, sl[1] - 1.2 * u)])],
          }[neck_kind]
    start = (sr[0] + 0.8 * u, sr[1] - 1 * u) if neck_kind != "v" else (nx - 1.9 * u, ny - 1.0 * u)
    pre = [] if neck_kind != "v" else [("Q", [(nx - 3 * u, ny - 0.6 * u), (nx - 1.9 * u, ny - 1.0 * u)])]
    cmds = [("M", [start])] + nl + [
        ("Q", [(sl[0] + 1.9 * u + pf, sl[1] - 1.1 * u), (sl[0] + 0.4 * u + pf, sl[1] + 3.2 * u)]),
        ("C", [(sl[0] - 0.2 * u + pf, bust), (rx + 4.4 * u + pf, wy - 6 * u), (rx + 4.6 * u + pf, min(bottom, wy + 0.3 * u))])]
    if bottom > ry + 1 * u:
        cmds += [("Q", [(rx + 7.6 * u + pf, ry - 4 * u), (rx + 7.4 * u + pf + flare * u * 0.3, ry)]), ("L", [(rx + 7.6 * u + pf + flare * u, bottom)]),
                 ("Q", [(rx, bottom + 0.8 * u), (rx - 7.6 * u - pf - flare * u, bottom)]), ("L", [(rx - 7.4 * u - pf - flare * u * 0.3, ry)]),
                 ("Q", [(rx - 7.6 * u - pf, ry - 4 * u), (rx - 4.6 * u - pf, wy + 0.3 * u)])]
    elif bottom > wy + 1 * u:                       # to the hips (sweater, jacket): follows the hip curve
        t = (bottom - wy) / (ry - wy)
        hx = (4.6 + 2.8 * t) * u + pf + flare * u * t
        cmds += [("Q", [(rx + hx + 0.2 * u, (wy + bottom) / 2), (rx + hx, bottom)]), ("Q", [(rx, bottom + 0.8 * u), (rx - hx, bottom)]),
                 ("Q", [(rx - hx - 0.2 * u, (wy + bottom) / 2), (rx - 4.6 * u - pf, wy + 0.3 * u)])]
    else:
        cmds += [("L", [(rx - 4.6 * u - pf, bottom)])]
    cmds += [("C", [(rx - 4.4 * u - pf, wy - 6 * u), (sr[0] + 0.2 * u - pf, bust), (sr[0] - 0.4 * u - pf, sr[1] + 3.2 * u)]),
             ("Q", [(sr[0] - 1.9 * u - pf, sr[1] - 1.1 * u), start if neck_kind != "v" else (sr[0] + 0.8 * u, sr[1] - 1.2 * u)])] + pre
    return path_of(cmds), bottom


def lapels(b, col, kind="notch", bottom=None, satin=None, inner=None, inner_sh=None, collar_shirt=False, gap=1.6):
    """a jacket front: the inner layer in the V, then two lapels"""
    j, u = b.j, b.u
    nx, ny = j["neck"]
    rx, ry = j["root"]
    vy = bottom if bottom is not None else ry - 7 * u
    o = []
    if inner:
        o.append(part([path_of([("M", [(nx - 2.2 * u, ny - 0.6 * u)]), ("L", [(nx + 2.2 * u, ny - 0.6 * u)]), ("L", [(rx + gap * u, vy)]),
                                ("L", [(rx - gap * u, vy)])])], inner, inner_sh, 3.5, 0.4 * u))
    if collar_shirt:
        o.append(part([poly([(nx - 2.3 * u, ny - 1 * u), (nx - 0.3 * u, ny + 2 * u), (nx - 0.1 * u, ny + 0.2 * u)]),
                       poly([(nx + 2.3 * u, ny - 1 * u), (nx + 0.3 * u, ny + 2 * u), (nx + 0.1 * u, ny + 0.2 * u)])], inner or "#fbfaf6", inner_sh, 3.5, 3))
    lc = satin or col
    for sx in (-1, 1):
        if kind == "peak":
            pts = [(nx + sx * 2.4 * u, ny - 0.8 * u), (nx + sx * 4.6 * u, ny + 1.0 * u), (nx + sx * 3.8 * u, ny + 2.8 * u), (nx + sx * 6.0 * u, ny + 2.6 * u),
                   (nx + sx * 4.6 * u, ny + 5.4 * u), (rx + sx * gap * u, vy)]
        elif kind == "wide":
            pts = [(nx + sx * 2.4 * u, ny - 0.8 * u), (nx + sx * 5.6 * u, ny + 1.2 * u), (nx + sx * 4.4 * u, ny + 3.8 * u), (nx + sx * 6.4 * u, ny + 5.2 * u),
                   (rx + sx * gap * u, vy)]
        elif kind == "shawl":
            pts = [(nx + sx * 2.4 * u, ny - 0.8 * u), (nx + sx * 4.6 * u, ny + 2.0 * u), (nx + sx * 4.8 * u, ny + 7.0 * u), (rx + sx * gap * u, vy)]
        else:
            pts = [(nx + sx * 2.4 * u, ny - 0.8 * u), (nx + sx * 4.4 * u, ny + 1.2 * u), (nx + sx * 3.2 * u, ny + 3.6 * u), (nx + sx * 4.6 * u, ny + 4.6 * u),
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


def shirt_collar(b, col, sh):
    j, u = b.j, b.u
    nx, ny = j["neck"]
    return part([poly([(nx - 2.5 * u, ny - 1.2 * u), (nx - 0.3 * u, ny + 2.7 * u), (nx - 0.15 * u, ny + 0.4 * u)]),
                 poly([(nx + 2.5 * u, ny - 1.2 * u), (nx + 0.3 * u, ny + 2.7 * u), (nx + 0.15 * u, ny + 0.4 * u)])], col, sh, 4, 4)


def mandarin(b, col, trim=None):
    j, u = b.j, b.u
    nx, ny = j["neck"]
    o = part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 2.1 * u, ny - 1.6 * u), P(nx, ny - 0.6 * u), P(nx + 2.1 * u, ny - 1.6 * u), P(nx + 2.2 * u, ny + 0.2 * u),
                                                    P(nx, ny + 1.2 * u), P(nx - 2.2 * u, ny + 0.2 * u)))], col, darker(col, 0.15), 3.5, 0.2 * u)
    if trim:
        o += line("M %s Q %s %s" % (P(nx - 2.2 * u, ny + 0.1 * u), P(nx, ny + 1.1 * u), P(nx + 2.2 * u, ny + 0.1 * u)), trim, 0.3 * u)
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
def arms(b, sleeve, col=None, sh=None, cuff=None, stripe=None, print_=None, print_cols=None, sheer=False, watch=False, band_col=None, puffy=False):
    """upper_arm_* / forearm_* with a sleeve: none | cap | puff | short | elbow | threeq | rolled | long"""
    j, u = b.j, b.u
    L = {}
    r0, r1, r2 = b.R_ARM
    m = b.male
    for k in ("l", "r"):
        shp, el, wr = j["sh_" + k], j["el_" + k], j["wr_" + k]
        sx = _sx(k)
        ua = ""
        fa = ""
        skin_up = sleeve in ("none", "cap", "puff", "short")
        if skin_up:
            ua += seg_part(lerp(shp, el, 0.08 if sleeve != "none" else 0.0), el, r0, r1, b.skin, b.skin_sh, "arc" if sleeve == "none" else "closed",
                           cs=0.35 * r0, arc=_arc(k))
        skin_fore = sleeve not in ("long",)
        if skin_fore:
            fa += seg_part(el, wr, r1, r2, b.skin, b.skin_sh, "open", cs=0.35 * r1)
        if watch and k == "l" and sleeve not in ("long",):
            a = math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0]))
            wp = lerp(el, wr, 0.86)
            fa += ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" stroke="%s" stroke-width="3" transform="rotate(%.1f %.1f %.1f)"/>'
                   % (wp[0] - 0.75 * u, wp[1] - 1.45 * u, 1.5 * u, 2.9 * u, watch if isinstance(watch, str) else "#3a3540", INK, a, wp[0], wp[1]))
            fa += '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#f4efe6" stroke="%s" stroke-width="2"/>' % (wp[0], wp[1], 0.5 * u, INK)
        if sleeve == "none":
            pass
        elif sleeve == "cap":
            ua += part([ell(lerp(shp, el, 0.06), (2.0 if not m else 2.6) * u, (1.55 if not m else 2.0) * u, 0)], col, sh, cs=0.5 * u)
        elif sleeve == "puff":
            c = lerp(shp, el, 0.16)
            ang = math.degrees(math.atan2(el[1] - shp[1], el[0] - shp[0]))
            ua += part([ell(c, 2.5 * u, 2.05 * u, ang)], col, sh, cs=0.6 * u)
            ua += part(band(lerp(shp, el, 0.33), lerp(shp, el, 0.37), r0 * 0.96), cuff or darker(col, 0.2), None, 3)
        else:
            rs0 = (2.55 if m else 2.0) * u * (1.18 if puffy else 1.0)
            rs1 = (2.25 if m else 1.7) * u * (1.18 if puffy else 1.0)
            rs2 = (1.85 if m else 1.35) * u * (1.15 if puffy else 1.0)
            if sleeve == "short":
                end = lerp(shp, el, 0.5 if m else 0.42)
                ua += seg_part(shp, end, rs0, rs0 * 0.9, col, sh, "arc", cs=0.3 * rs0, arc=_arc(k))
                ua += part(band(lerp(shp, el, 0.42 if m else 0.36), end, rs0 * 0.9), cuff or darker(col, 0.15), None, 3.5)
                if print_:
                    ua += pattern(limb(shp, end, rs0, rs0 * 0.9), print_, 4.2 * u, _box(shp, end, 4 * u), print_cols, 21 if k == "l" else 22)
            else:
                g = '<g opacity="0.62">%s</g>' if sheer else "%s"
                ua += g % seg_part(shp, el, rs0, rs1, col, sh, "arc", cs=0.3 * rs0, arc=_arc(k))
                t = {"elbow": 0.12, "threeq": 0.55, "rolled": 0.34, "long": 0.93}[sleeve]
                end = lerp(el, wr, t)
                if sleeve != "elbow":
                    fa += g % seg_part(el, end, rs1, rs1 + (rs2 - rs1) * t, col, sh, "open", cs=0.3 * rs1)
                if sleeve == "rolled":
                    fa += part(band(lerp(el, wr, 0.22), end, rs1 * 1.02), darker(col, 0.08), sh, 3.5, 0.2 * u)
                    fa += line("M %s L %s" % (P(*lerp(lerp(el, wr, 0.27), (end[0] + sx * 2 * u, end[1]), 0.0)), P(*lerp(el, wr, 0.27))), sh, 2)
                if cuff and sleeve in ("long", "threeq"):
                    fa += part(band(lerp(el, wr, t - 0.07), end, rs1 + (rs2 - rs1) * t + 0.1 * u), cuff, None, 3.5)
                if sleeve == "elbow" and cuff:
                    ua += part(band(lerp(shp, el, 0.92), el, rs1 * 1.02), cuff, None, 3)
                if stripe:
                    for i, sc in enumerate(stripe):
                        off = (rs0 - (0.5 + 0.9 * i) * u) * sx
                        ua += line("M %s L %s" % (P(shp[0] + off, shp[1] + 1.5 * u), P(el[0] + off * 0.88, el[1])), sc, 0.5 * u)
                        if sleeve != "elbow":
                            fa += line("M %s L %s" % (P(el[0] + off * 0.88, el[1]), P(end[0] + off * 0.75, end[1] - 0.6 * u)), sc, 0.5 * u)
                if print_:
                    ua += pattern(limb(shp, el, rs0, rs1), print_, 4.2 * u, _box(shp, el, 4 * u), print_cols, 31 if k == "l" else 32)
                    if sleeve != "elbow":
                        fa += pattern(limb(el, end, rs1, rs1), print_, 4.2 * u, _box(el, end, 4 * u), print_cols, 33 if k == "l" else 34)
                if puffy:
                    ua += "".join(line("M %s q %s %s" % (P(*(lerp(shp, el, t_)[0] - rs1, lerp(shp, el, t_)[1])), P(rs1, 0.8 * u), P(2 * rs1, 0)), sh, 3)
                                  for t_ in (0.35, 0.7))
                    fa += "".join(line("M %s q %s %s" % (P(*(lerp(el, end, t_)[0] - rs1, lerp(el, end, t_)[1])), P(rs1, 0.8 * u), P(2 * rs1, 0)), sh, 3)
                                  for t_ in (0.35, 0.7))
            if band_col and sleeve in ("long", "threeq"):
                fa += part(band(lerp(el, wr, 0.84), lerp(el, wr, 0.93), rs2 * 1.02), band_col, None, 3)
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
    wy = top if top is not None else ry - 13 * u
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
    wy = ry - 13 * u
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
        ends = []
        for i, (sx, s_) in enumerate(((1, sl), (-1, sr))):
            x0 = nx + sx * 2.2 * u
            tail = poly([(x0 - 1.2 * u, ny - 0.6 * u), (x0 + 1.4 * u, ny - 0.6 * u), (x0 + 1.6 * u + sx * 0.6 * u, ry - 2 * u), (x0 - 1.4 * u + sx * 0.6 * u, ry - 1.6 * u)])
            if len(cs) == 3:
                inner = "".join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x0 - 3 * u, ny - u + t * (ry - ny) / 3, 6 * u, (ry - ny) / 3 + 1, c)
                                for t, c in enumerate(cs))
                o.append(part([tail], cs[1], None, 3.5) + clipped([tail], inner))
            else:
                o.append(part([tail], col, darker(col, 0.15), 3.5, 0.3 * u))
        o.append(part([d_("M %s Q %s %s L %s Q %s %s Z" % (P(nx - 3.4 * u, ny - 1.6 * u), P(nx, ny + 0.6 * u), P(nx + 3.4 * u, ny - 1.6 * u),
                                                         P(nx + 3.2 * u, ny + 0.6 * u), P(nx, ny + 2.4 * u), P(nx - 3.2 * u, ny + 0.6 * u)))], cs[0], None, 3.5))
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
    o = []
    if kind == "pendant":
        o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="2.5" fill="none"/>' % (P(nx - 1.6 * u, ny - 0.8 * u), P(nx, ny + 2.4 * u), P(nx + 1.6 * u, ny - 0.8 * u), col))
        o.append(heart(nx, ny + 2.9 * u, 0.7 * u, gem, 2))
    elif kind == "chain":
        o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="2.5" fill="none"/>' % (P(nx - 1.7 * u, ny - 0.8 * u), P(nx, ny + 2.0 * u), P(nx + 1.7 * u, ny - 0.8 * u), col))
    elif kind in ("beads", "pearls", "mala"):
        n, r, dy, w = {"beads": (11, 0.32, 2.4, 2.0), "pearls": (13, 0.3, 1.2, 1.7), "mala": (17, 0.34, 7.5, 2.6)}[kind]
        cols = (["#ff4d8d", "#ffc93c", "#2bb3a5", "#7b5cff"] if kind == "beads" else ["#fffaf0"])
        for i in range(n):
            t = i / (n - 1)
            x = nx - w * u + 2 * w * u * t
            y = ny - 0.8 * u + dy * u * (1 - (2 * t - 1) ** 2)
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="1.5"/>' % (x, y, r * u, cols[i % len(cols)], INK))
    elif kind in ("choker", "polki", "kundan"):
        o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="%.1f" fill="none"/>' % (P(nx - 1.8 * u, ny - 1.0 * u), P(nx, ny + 1.0 * u), P(nx + 1.8 * u, ny - 1.0 * u),
                                                                                     col, 0.9 * u))
        for i in range(7):
            t = i / 6
            x = nx - 1.6 * u + 3.2 * u * t
            y = ny - 0.8 * u + 1.6 * u * (1 - (2 * t - 1) ** 2) + 0.6 * u
            o.append('<path d="M %.1f %.1f l %.1f %.1f l %.1f %.1f z" fill="%s" stroke="%s" stroke-width="1.5"/>' % (
                x - 0.3 * u, y, 0.3 * u, 0.8 * u, 0.3 * u, -0.8 * u, gem if kind != "polki" else "#f4f4f4", INK))
        if kind == "kundan":         # + a long rani haar
            o.append('<path d="M %s Q %s %s" stroke="%s" stroke-width="%.1f" fill="none"/>' % (P(nx - 2.2 * u, ny - 0.4 * u), P(nx, ny + 12 * u), P(nx + 2.2 * u, ny - 0.4 * u),
                                                                                         col, 0.45 * u))
            o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="2"/>' % (nx, ny + 6.8 * u, 0.9 * u, gem, INK))
    elif kind == "lanyard":
        o.append('<path d="M %s L %s L %s" stroke="%s" stroke-width="%.1f" fill="none" stroke-linejoin="round"/>' % (
            P(nx - 1.8 * u, ny - 0.6 * u), P(nx, ny + 9 * u), P(nx + 1.8 * u, ny - 0.6 * u), col, 0.45 * u))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="#ffffff" stroke="%s" stroke-width="2.5"/>' % (nx - 1.5 * u, ny + 9 * u, 3 * u, 4 * u, INK))
        o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#9fc3e6"/>' % (nx - 1.1 * u, ny + 9.5 * u, 1.2 * u, 1.4 * u))
        o.append(line("M %s L %s M %s L %s" % (P(nx - 1.1 * u, ny + 11.6 * u), P(nx + 1.1 * u, ny + 11.6 * u), P(nx - 1.1 * u, ny + 12.4 * u), P(nx + 0.6 * u, ny + 12.4 * u)),
                      "#8a8a8a", 2))
    return "".join(o)
