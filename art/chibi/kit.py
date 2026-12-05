"""Chibi doll kit: ONE drawing style for Vidhi, Abhishek and every guest.

Style (original; in the spirit of flat "cute doll in costume" illustrations): about 4 heads tall, big round head,
big glossy eyes set low in the face, rosy cheeks, short neck, soft rounded torso, THICK tapered limbs (no sticks),
mitten hands, small rounded shoes, garments as bold solid silhouettes, warm dark-brown outline, one shadow tone.

Everything is drawn by code as SVG on the rig's 2048 x 4096 canvas (front view, relaxed A-pose, arms ~20 deg out),
one PNG per rig part. Characters: vidhi.py, abhishek.py; guests: crowd.py. Never mirror the art.
"""
import io
import math
import os
import random

import cairosvg
from PIL import Image

W, H, CX = 2048, 4096, 1024
INK, LW = "#3b2620", 9
_uid = [0]


# ------------------------------------------------------------------ svg helpers
def uid(p="c"):
    _uid[0] += 1
    return "%s%d" % (p, _uid[0])


def svg(body, defs=""):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d"><defs>%s</defs>%s</svg>'
            % (W, H, W, H, defs, body))


def render(body, defs=""):
    png = cairosvg.svg2png(bytestring=svg(body, defs).encode(), output_width=W, output_height=H)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def save(layers, folder):
    os.makedirs(folder, exist_ok=True)
    layers = dict(layers)
    for side in "lr":                     # every hand also in its other shapes (relax / palm / point / fist)
        h = layers.get("hand_" + side)
        if h and h[0] in _HAND_ARGS:
            for shp in HAND_SHAPES:
                layers.setdefault("hand_%s_%s" % (side, shp), hand_layer(shape=shp, **_HAND_ARGS[h[0]]))
    for name, (body, defs) in layers.items():
        render(body, defs).save(os.path.join(folder, name + ".png"), compress_level=6)


def circ(p, r):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (p[0], p[1], r)


def ell(x, y, rx, ry):
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f"/>' % (x, y, rx, ry)


def poly(pts):
    return '<polygon points="%s"/>' % " ".join("%.1f,%.1f" % p for p in pts)


def path(d):
    return '<path d="%s"/>' % d


def outlined(shapes, fill, lw=LW, ink=INK, opacity=1.0):
    s = "".join(shapes)
    op = ' opacity="%.2f"' % opacity if opacity < 1 else ""
    return ('<g%s><g fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round">%s</g>'
            '<g fill="%s" stroke="none">%s</g></g>' % (op, ink, ink, lw * 2, s, fill, s))


def clip(shapes, inner, defs):
    i = uid()
    defs.append('<clipPath id="%s">%s</clipPath>' % (i, "".join(shapes)))
    return '<g clip-path="url(#%s)">%s</g>' % (i, inner)


def limb(a, b, ra, rb, bulge=0.0, at=0.3):
    """rounded limb from joint a to joint b; bulge > 0 swells the sides (muscle) at fraction `at`, so limbs taper
    naturally instead of looking like pipes"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    # cairosvg merges clipPath children into ONE path (nonzero rule): every piece must wind the same way as its
    # circles (clockwise on screen) or the overlaps cancel and leave unclipped discs at the joints
    pts = [(a[0] + nx * ra, a[1] + ny * ra), (b[0] + nx * rb, b[1] + ny * rb),
           (b[0] - nx * rb, b[1] - ny * rb), (a[0] - nx * ra, a[1] - ny * ra)]
    cw = sum(pts[i][0] * pts[(i + 1) % 4][1] - pts[(i + 1) % 4][0] * pts[i][1] for i in range(4)) > 0
    if bulge <= 0:
        return [circ(a, ra), circ(b, rb), poly(pts if cw else pts[::-1])]
    rm = (ra + (rb - ra) * at) * (1 + bulge)

    def side(s):
        p0 = (a[0] + s * nx * ra, a[1] + s * ny * ra)
        c1 = (a[0] + ux * L * at * 0.7 + s * nx * rm, a[1] + uy * L * at * 0.7 + s * ny * rm)
        c2 = (a[0] + ux * L * (at + 0.35) + s * nx * (rm + rb) * 0.5, a[1] + uy * L * (at + 0.35) + s * ny * (rm + rb) * 0.5)
        p1 = (b[0] + s * nx * rb, b[1] + s * ny * rb)
        return p0, c1, c2, p1
    A0, A1, A2, A3 = side(1 if cw else -1)
    B0, B1, B2, B3 = side(-1 if cw else 1)
    d = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f L %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
         % (A0[0], A0[1], A1[0], A1[1], A2[0], A2[1], A3[0], A3[1], B3[0], B3[1], B2[0], B2[1], B1[0], B1[1], B0[0], B0[1]))
    return [circ(a, ra), circ(b, rb), path(d)]


def limb_out(a, b, ra, rb, fill, opacity=1.0, bulge=0.0, at=0.3, cap_arc=None):
    """limb whose joint cap at `a` has no full outline ring, so it flows out of the part above (no ball joints).
    cap_arc = +1 / -1 also outlines the OUTER half of the cap (a shoulder's silhouette); +1 = outer side is viewer right"""
    sh = limb(a, b, ra, rb, bulge, at)
    op = ' opacity="%.2f"' % opacity if opacity < 1 else ""
    out = ('<g%s><g fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round">%s</g><g fill="%s">%s</g>'
           % (op, INK, INK, LW * 2, sh[1] + sh[2], fill, "".join(sh)))
    if cap_arc:
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        on = (dy / L * cap_arc, -dx / L * cap_arc) if cap_arc > 0 else (dy / L * cap_arc, -dx / L * cap_arc)
        if on[0] * cap_arc < 0:
            on = (-on[0], -on[1])
        a_top, a_out = -math.pi / 2, math.atan2(on[1], on[0])
        r = ra
        sx, sy = a[0] + r * math.cos(a_top), a[1] + r * math.sin(a_top)
        ex, ey = a[0] + r * math.cos(a_out), a[1] + r * math.sin(a_out)
        sweep = 1 if cap_arc > 0 else 0
        if cap_arc < 0:
            sx, sy, ex, ey = ex, ey, sx, sy
            sweep = 1
        out += ('<path d="M %.1f %.1f A %.1f %.1f 0 0 %d %.1f %.1f" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>'
                % (sx, sy, r, r, sweep, ex, ey, INK, LW))
    return out + "</g>"


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def band(a, b, ra, rb, t0, t1, fill, defs, lw=5, bulge=0.0, at=0.3):
    """a cuff / stripe across a limb between fractions t0..t1 (clipped to the limb)"""
    pa, pb = lerp(a, b, t0), lerp(a, b, t1)
    r0, r1 = (ra + (rb - ra) * t0) * 1.4, (ra + (rb - ra) * t1) * 1.4
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    pts = [(pa[0] + nx * r0, pa[1] + ny * r0), (pb[0] + nx * r1, pb[1] + ny * r1),
           (pb[0] - nx * r1, pb[1] - ny * r1), (pa[0] - nx * r0, pa[1] - ny * r0)]
    return clip(limb(a, b, ra, rb, bulge, at), '<g fill="%s" stroke="%s" stroke-width="%d">%s</g>' % (fill, INK, lw, poly(pts)), defs)


def shade_side(a, b, ra, rb, side, color, defs, op=0.3, bulge=0.0, at=0.3):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L * side, dx / L * side
    ux, uy = dx / L, dy / L                                   # extend through both joints so caps shade the same
    oa = (a[0] + nx * ra * 0.62 - ux * ra, a[1] + ny * ra * 0.62 - uy * ra)
    ob = (b[0] + nx * rb * 0.62 + ux * rb, b[1] + ny * rb * 0.62 + uy * rb)
    inner = '<g fill="%s" opacity="%.2f">%s</g>' % (color, op, "".join(limb(oa, ob, ra * 0.7, rb * 0.7)))
    return clip(limb(a, b, ra, rb, bulge, at), inner, defs)



def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def darker(h, k=0.15):
    return "#%02x%02x%02x" % tuple(int(c * (1 - k)) for c in hexrgb(h))


def lighter(h, k=0.25):
    return "#%02x%02x%02x" % tuple(int(c + (255 - c) * k) for c in hexrgb(h))


def flower(x, y, r, petal, centre, n=5, rot=0.0):
    s = []
    for k in range(n):
        a = rot + 2 * math.pi * k / n
        px, py = x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="3" '
                 'transform="rotate(%.1f %.1f %.1f)"/>' % (px, py, r * 0.5, r * 0.32, petal, INK, math.degrees(a), px, py))
    s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="3"/>' % (x, y, r * 0.24, centre, INK))
    return "".join(s)


def heart_d(x, y, r):
    """heart path centred at (x, y), r = half width"""
    return ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f "
            "C %.1f %.1f %.1f %.1f %.1f %.1f Z"
            % (x, y + r * 0.95, x - r * 0.55, y + r * 0.55, x - r * 1.05, y + r * 0.15, x - r * 1.0, y - r * 0.35,
               x - r * 0.95, y - r * 0.95, x - r * 0.15, y - r * 1.0, x, y - r * 0.45,
               x + r * 0.15, y - r * 1.0, x + r * 0.95, y - r * 0.95, x + r * 1.0, y - r * 0.35,
               x + r * 1.05, y + r * 0.15, x + r * 0.55, y + r * 0.55, x, y + r * 0.95))


def heart(x, y, r, fill, lw=5, shine=True):
    out = '<path d="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (heart_d(x, y, r), fill, INK, lw)
    if shine:
        out += '<path d="M %.1f %.1f q %.1f %.1f %.1f %.1f" stroke="#ffffff" stroke-width="%.1f" fill="none" stroke-linecap="round" opacity="0.6"/>' % (
            x - r * 0.62, y - r * 0.2, r * 0.05, -r * 0.4, r * 0.35, -r * 0.5, max(2.0, r * 0.12))
    return out


def scatter(box, n, fn, seed):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    return "".join(fn(rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd) for _ in range(n))


def sequins(box, n, colors, seed, rmin=3, rmax=7, op=0.9):
    return scatter(box, n, lambda x, y, r: '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>'
                   % (x, y, r.uniform(rmin, rmax), r.choice(colors), op), seed)


def sym_path(top, segs):
    """closed symmetric path: segs = [(c1, c2, p)] as (dx, y) for the RIGHT half, from (CX, top) to the bottom centre"""
    d = "M %.1f %.1f" % (CX, top)
    prev, ab = (0, top), []
    for c1, c2, p in segs:
        ab.append((prev, c1, c2, p))
        prev = p
        d += " C %.1f %.1f %.1f %.1f %.1f %.1f" % (CX + c1[0], c1[1], CX + c2[0], c2[1], CX + p[0], p[1])
    for p0, c1, c2, p1 in reversed(ab):
        d += " C %.1f %.1f %.1f %.1f %.1f %.1f" % (CX - c2[0], c2[1], CX - c1[0], c1[1], CX - p0[0], p0[1])
    return d + " Z"


def side_path(sx, pts):
    """open-then-closed path for one side: pts = ['M', (dx, y)] / ('C', (dx,y),(dx,y),(dx,y)) / ('L', (dx,y)); x mirrored by sx"""
    out = []
    for p in pts:
        cmd, vals = p[0], p[1:]
        out.append(cmd + " " + " ".join("%.1f %.1f" % (CX + sx * v[0], v[1]) for v in vals))
    return " ".join(out) + " Z"


# ------------------------------------------------------------------ the body
class Body:
    """proportions + colours of one character (sex 'f' or 'm'); all geometry hangs off these numbers"""

    def __init__(self, sex, skin, hair, iris="#3a2216", lips=None, lashes=None, brow=None, cheek="#ef8a8f"):
        f = sex == "f"
        self.sex = sex
        self.skin, self.skin_sh, self.skin_hi = skin
        self.hair, self.hair_hi = hair, lighter(hair, 0.22)
        self.iris = iris
        self.lip, self.lip_dk = lips or (("#c2737a", "#a75a62") if f else ("#b87a72", "#9c625b"))
        self.lashes = f if lashes is None else lashes
        self.brow = brow or darker(hair, 0.0)
        self.cheek = cheek
        L = ({"shoulder": (1236, 1365), "elbow": (1322, 1690), "wrist": (1380, 1985), "hip": (1128, 1990),
              "knee": (1140, 2640), "ankle": (1148, 3260), "toe": (1190, 3410)} if f else
             {"shoulder": (1252, 1380), "elbow": (1350, 1710), "wrist": (1414, 2010), "hip": (1136, 1995),
              "knee": (1148, 2645), "ankle": (1156, 3265), "toe": (1204, 3415)})
        self.J = {"head_top": [CX, 300 if f else 290], "neck": [CX, 1230 if f else 1240], "pelvis": [CX, 1900 if f else 1910]}
        for k, (x, y) in L.items():
            self.J[k + "_l"] = [x, y]
            self.J[k + "_r"] = [2 * CX - x, y]
        self.T, self.R, self.C, self.Yw = (340, 385, 1190, 780) if f else (330, 398, 1205, 790)
        self.eye_dx, self.eye_y, self.eye_rx, self.eye_ry = (180, 872, 92, 98) if f else (182, 880, 84, 88)
        self.brow_y, self.mouth_y, self.nose_y, self.ear_y = (704, 1080, 1000, 870) if f else (716, 1092, 1008, 878)
        self.neck_w, self.nb = (62, 1245) if f else (76, 1258)
        self.sh_y, self.sh_out, self.pit_y, self.pit_x = (1300, 296, 1470, 258) if f else (1308, 332, 1482, 292)
        self.waist_y, self.waist_x = (1860, 196) if f else (1880, 234)
        self.R_UP, self.R_FORE = ((84, 56), (58, 40)) if f else ((96, 66), (68, 47))
        self.R_TH, self.R_SH = ((150, 104), (102, 64)) if f else ((160, 112), (110, 74))
        self.hand_k = 1.05 if f else 1.2
        self.sole_y = 3455 if f else 3460

    # ---- shapes
    def torso_d(self, hem=None, flare=0):
        nb, n = self.nb - 25, self.neck_w + 10
        so, sy, px, py = self.sh_out, self.sh_y, self.pit_x, self.pit_y
        wx, wy = self.waist_x + flare, hem or (self.waist_y + 10)

        def pt(sx, x, y):
            return "%.1f %.1f" % (CX + sx * x, y)
        d = "M " + pt(-1, n, nb)
        d += " C %s %s %s" % (pt(-1, n + 70, nb + 12), pt(-1, so - 50, sy - 52), pt(-1, so, sy))
        d += " C %s %s %s" % (pt(-1, so + 28, sy + 52), pt(-1, px + 40, py - 60), pt(-1, px, py))
        d += " C %s %s %s" % (pt(-1, px - 10, py + 140), pt(-1, wx + 6, wy - 170), pt(-1, wx, wy))
        d += " L " + pt(1, wx, wy)
        d += " C %s %s %s" % (pt(1, wx + 6, wy - 170), pt(1, px - 10, py + 140), pt(1, px, py))
        d += " C %s %s %s" % (pt(1, px + 40, py - 60), pt(1, so + 28, sy + 52), pt(1, so, sy))
        d += " C %s %s %s Z" % (pt(1, so - 50, sy - 52), pt(1, n + 70, nb + 12), pt(1, n, nb))
        return d

    def pelvis_d(self):
        wx, wy = self.waist_x + 4, self.waist_y - 40
        hx = self.J["hip_l"][0] - CX + self.R_TH[0] - 6
        hy = self.J["hip_l"][1]
        return ("M %d %d L %d %d C %d %d %d %d %d %d L %d %d L %d %d L %d %d C %d %d %d %d %d %d Z"
                % (CX - wx, wy, CX + wx, wy, CX + wx + 20, wy + 70, CX + hx, hy - 60, CX + hx, hy + 70,
                   CX + 30, hy + 210, CX - 30, hy + 210, CX - hx, hy + 70, CX - hx, hy - 60, CX - wx - 20, wy + 70, CX - wx, wy))

    def face_d(self):
        T, R, C, Y = self.T, self.R, self.C, self.Yw
        jx, jc = (0.64, 0.86) if self.sex == "f" else (0.74, 0.93)
        return sym_path(T, [((R * 0.6, T), (R, T + 0.38 * (Y - T)), (R, Y)),
                            ((R, Y + 0.45 * (C - Y)), (R * jc, C - 0.22 * (C - Y)), (R * jx, C - 0.08 * (C - Y))),
                            ((R * (jx - 0.18), C + 0.01 * (C - Y)), (R * 0.24, C), (0, C))])

    @property
    def torso_box(self):
        return (CX - self.sh_out - 20, self.nb - 40, CX + self.sh_out + 20, self.waist_y + 20)

    def arm(self, s):
        return self.J["shoulder_" + s], self.J["elbow_" + s], self.J["wrist_" + s]

    def leg(self, s):
        return self.J["hip_" + s], self.J["knee_" + s], self.J["ankle_" + s], self.J["toe_" + s]

    def joints_json(self):
        return {"canvas": [W, H], "joints": self.J, "style": "chibi-4-heads"}


# ================================================================== FACE (base layers)
def head_layer(b, marks=()):
    defs, s = [], []
    nw = b.neck_w
    neck = path("M %d %d L %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d L %d %d Z" % (
        CX - nw, b.C - 140, CX - nw, b.nb, CX - nw + 10, b.nb + 30, CX - 30, b.nb + 36, CX, b.nb + 36,
        CX + 30, b.nb + 36, CX + nw - 10, b.nb + 30, CX + nw, b.nb, CX + nw, b.C - 140))
    s.append(outlined([neck], b.skin))
    s.append(clip([neck], ell(CX, b.C + 10, nw + 40, 70).replace("/>", ' fill="%s" opacity="0.55"/>' % b.skin_sh), defs))
    ex = b.R + 4
    ears = [ell(CX - ex, b.ear_y, 40, 62), ell(CX + ex, b.ear_y, 40, 62)]
    s.append(outlined(ears, b.skin))
    s.append('<g fill="none" stroke="%s" stroke-width="6" opacity="0.55" stroke-linecap="round">'
             '<path d="M %d %d q -14 22 2 50"/><path d="M %d %d q 14 22 -2 50"/></g>' % (b.skin_sh, CX - ex + 4, b.ear_y - 26, CX + ex - 4, b.ear_y - 26))
    F = [path(b.face_d())]
    s.append(outlined(F, b.skin))
    g = uid("g")
    defs.append('<radialGradient id="%s"><stop offset="0" stop-color="%s" stop-opacity="0.55"/>'
                '<stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (g, b.cheek, b.cheek))
    s.append(clip(F, (
        '<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="%s" opacity="0.28"/>'          # jaw shade
        '<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="%s" opacity="0.45"/>'          # forehead light
        '<ellipse cx="%d" cy="%d" rx="70" ry="44" fill="url(#%s)"/><ellipse cx="%d" cy="%d" rx="70" ry="44" fill="url(#%s)"/>')
        % (CX, b.C + 40, b.R, 120, b.skin_sh, CX - 60, b.T + 200, 230, 130, b.skin_hi,
           CX - b.eye_dx - 40, b.eye_y + 148, g, CX + b.eye_dx + 40, b.eye_y + 148, g), defs))
    ny = b.nose_y
    s.append('<path d="M %d %d Q %d %d %d %d" fill="none" stroke="%s" stroke-width="7" stroke-linecap="round" opacity="0.75"/>'
             % (CX - 16, ny, CX, ny + 16, CX + 16, ny - 2, darker(b.skin_sh, 0.25)))
    s.append('<ellipse cx="%d" cy="%d" rx="12" ry="8" fill="%s" opacity="0.7"/>' % (CX - 4, ny - 18, b.skin_hi))
    for m in marks:
        s.append(m)
    return "".join(s), "".join(defs)


def _eye_white(x, y, rx, ry, sx):
    """almond-round eye: flatter upper lid, rounder lower lid, outer corner lifted a little"""
    lo, ro = (y + ry * 0.02 - (8 if sx < 0 else 0), y + ry * 0.02 - (8 if sx > 0 else 0))
    return ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
            % (x - rx, lo, x - rx * 0.86, y - ry * 1.02, x + rx * 0.86, y - ry * 1.02, x + rx, ro,
               x + rx * 0.94, y + ry * 0.92, x - rx * 0.94, y + ry * 0.92, x - rx, lo))


def eyes_layer(b, kind):
    defs, s = [], []
    f = b.lashes
    lw = 14 if f else 11
    crease_col = darker(b.skin_sh, 0.1)
    g = uid("ir")
    defs.append('<radialGradient id="%s" cx="0.5" cy="0.62" r="0.6"><stop offset="0" stop-color="%s"/>'
                '<stop offset="0.65" stop-color="%s"/><stop offset="1" stop-color="%s"/></radialGradient>'
                % (g, lighter(b.iris, 0.45), b.iris, darker(b.iris, 0.35)))
    for sx in (-1, 1):
        x, y = CX + sx * b.eye_dx, b.eye_y
        k = kind
        if kind == "wink":
            k = "open" if sx < 0 else "happy"            # her right eye (viewer left) stays open, her left eye winks
        rx, ry = b.eye_rx, b.eye_ry
        if k in ("open", "wide", "look_l", "look_r", "half"):
            if k == "wide":
                rx, ry = rx * 1.06, ry * 1.16
            wd = _eye_white(x, y, rx, ry, sx)
            s.append('<path d="%s" fill="#fffaf3"/>' % wd)
            off = {"look_l": 0.28, "look_r": -0.28}.get(k, 0.0) * rx          # look_l = towards HER left = viewer right
            ir = rx * (0.80 if k != "wide" else 0.62)
            ix, iy = x + off, y + ry * (0.14 if k != "wide" else 0.06)
            inner = ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="0.22"/>'               # lid shadow
                     '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%s)" stroke="%s" stroke-width="5"/>'
                     '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#120a07"/>'
                     '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#ffffff"/>'
                     '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" opacity="0.9"/>'
                     '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#ffffff" opacity="0.7"/>') % (
                x - rx, y - ry * 1.1, 2 * rx, ry * 0.42, b.skin_sh,
                ix, iy, ir, g, darker(b.iris, 0.5), ix, iy + ir * 0.04, ir * 0.46,
                ix + ir * 0.36, iy - ir * 0.4, ir * 0.3, ir * 0.24, ix - ir * 0.4, iy + ir * 0.42, ir * 0.12,
                ix + ir * 0.5, iy + ir * 0.18, ir * 0.07)
            s.append(clip([path(wd)], inner, defs))
            if k == "half":                                   # heavy lid: sleepy / shy / dreamy
                s.append(clip([path(wd)], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x - rx - 5, y - ry * 1.2, 2 * rx + 10, ry * 1.12, b.skin), defs))
                s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>'
                         % (x - rx - 4, y - ry * 0.04, x - rx * 0.4, y - ry * 0.16, x + rx * 0.4, y - ry * 0.16, x + rx + 4, y - ry * 0.04, INK, lw))
            else:
                up = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f"
                      % (x - rx - 3, y + ry * 0.02 - (8 if sx < 0 else 0), x - rx * 0.86, y - ry * 1.04, x + rx * 0.86, y - ry * 1.04, x + rx + 3, y + ry * 0.02 - (8 if sx > 0 else 0)))
                s.append('<path d="%s" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>' % (up, INK, lw))
                s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="4" opacity="0.55"/>'
                         % (x - rx * 0.9, y + ry * 0.4, x - rx * 0.6, y + ry * 0.95, x + rx * 0.6, y + ry * 0.95, x + rx * 0.9, y + ry * 0.4, INK))
                s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="5" opacity="0.7" stroke-linecap="round"/>'
                         % (x - rx * 0.8, y - ry * 1.12, x - rx * 0.4, y - ry * 1.4, x + rx * 0.4, y - ry * 1.4, x + rx * 0.85, y - ry * 1.12, crease_col))
                if f:                                          # thick lash line that ends in a small wing + two short flicks
                    ox, oy = x + sx * (rx + 3), y + ry * 0.02 - 8
                    s.append('<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f L %.1f %.1f Q %.1f %.1f %.1f %.1f Z" fill="%s" stroke="%s" stroke-width="3" stroke-linejoin="round"/>'
                             % (x + sx * rx * 0.25, y - ry * 0.98, x + sx * rx * 0.85, y - ry * 0.9, ox + sx * 26, oy - 26,
                                ox + sx * 4, oy + 4, x + sx * rx * 0.8, y - ry * 0.7, x + sx * rx * 0.25, y - ry * 0.98, INK, INK))
                    for t, ln in ((0.55, 18), (0.78, 22)):
                        px = x + sx * rx * t
                        py = y - ry * (1.0 - 0.55 * t * t)
                        s.append('<path d="M %.1f %.1f q %.1f -8 %.1f -%d" stroke="%s" stroke-width="6" fill="none" stroke-linecap="round"/>'
                                 % (px, py - 4, sx * 6, sx * 14, ln, INK))
        elif k == "closed":                                    # blink / calm: soft downward lid, lashes down
            s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>'
                     % (x - rx, y + 8, x - rx * 0.45, y + ry * 0.62, x + rx * 0.45, y + ry * 0.62, x + rx, y + 8, INK, lw))
            s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="5" opacity="0.6"/>'
                     % (x - rx * 0.8, y - ry * 0.55, x - rx * 0.4, y - ry * 0.8, x + rx * 0.4, y - ry * 0.8, x + rx * 0.85, y - ry * 0.55, crease_col))
            if f:
                for t in (0.25, 0.5, 0.75):
                    px = x - rx + 2 * rx * t
                    py = y + 8 + ry * 0.62 * 1.5 * t * (1 - t) * 2
                    s.append('<path d="M %.1f %.1f l %.1f 20" stroke="%s" stroke-width="6" stroke-linecap="round"/>' % (px, py, (t - 0.5) * 16, INK))
                s.append('<path d="M %.1f %.1f q %.1f 4 %.1f -14" stroke="%s" stroke-width="8" fill="none" stroke-linecap="round"/>' % (x + sx * rx, y + 8, sx * 16, sx * 30, INK))
        elif k == "happy":                                     # smiling eyes: ^ ^ with a cheek push underneath
            s.append('<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>'
                     % (x - rx, y + 26, x - rx * 0.5, y - ry * 0.7, x + rx * 0.5, y - ry * 0.7, x + rx, y + 26, INK, lw + 2))
            s.append('<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="5" opacity="0.55" stroke-linecap="round"/>'
                     % (x - rx * 0.6, y + ry * 0.62, x, y + ry * 0.82, x + rx * 0.6, y + ry * 0.62, crease_col))
            if f:
                s.append('<path d="M %.1f %.1f q %.1f -2 %.1f -24" stroke="%s" stroke-width="8" fill="none" stroke-linecap="round"/>' % (x + sx * rx, y + 26, sx * 18, sx * 30, INK))
    return "".join(s), "".join(defs)


BROWS = {"neutral": (0, 0, 0), "up": (-28, -32, -22), "sad": (-26, -6, 14), "angry": (20, -2, -14), "playful": (0, 0, 0)}


def brows_layer(b, kind):
    """tapered brows: a rounded inner head, a soft arch, a fine pointed tail (sampled along a curve, width tapers)"""
    s = []
    f = b.sex == "f"
    th = 30 if f else 38
    for sx in (-1, 1):
        di, dp_, do = BROWS[kind]
        if kind == "playful" and sx > 0:
            di, dp_, do = -24, -34, -20
        p0 = (CX + sx * 92, b.brow_y + 12 + di)
        p1 = (CX + sx * (178 if f else 168), b.brow_y - (26 if f else 12) + dp_)
        p2 = (CX + sx * (262 if f else 252), b.brow_y + (16 if f else 8) + do)
        n = 18
        pts = []
        for i in range(n + 1):
            t = i / n
            x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
            y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
            pts.append((x, y))
        top, bot = [], []
        for i, (x, y) in enumerate(pts):
            t = i / n
            w = th * (0.78 + 0.22 * math.sin(min(1, t / 0.3) * math.pi / 2)) * (1 - t) ** 0.85 + 2.5   # full head, fine tail
            q = pts[min(n, i + 1)] if i < n else pts[i]
            p_ = pts[max(0, i - 1)]
            dx, dy = q[0] - p_[0], q[1] - p_[1]
            L = math.hypot(dx, dy) or 1
            nx_, ny_ = -dy / L, dx / L
            if ny_ > 0:
                nx_, ny_ = -nx_, -ny_                      # normal pointing up
            top.append((x + nx_ * w * 0.55, y + ny_ * w * 0.55))
            bot.append((x - nx_ * w * 0.45, y - ny_ * w * 0.45))
        r0 = th * 0.5
        d = "M %.1f %.1f " % top[0] + " ".join("L %.1f %.1f" % p for p in top[1:]) + " " + " ".join("L %.1f %.1f" % p for p in reversed(bot))
        d += " A %.1f %.1f 0 0 %d %.1f %.1f Z" % (r0, r0, 1 if sx > 0 else 0, top[0][0], top[0][1])
        s.append('<path d="%s" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (d, b.brow, b.brow))
        hx, hy = pts[2]
        s.append('<path d="M %.1f %.1f l %.1f -14 M %.1f %.1f l %.1f -16" stroke="%s" stroke-width="3" stroke-linecap="round" opacity="0.5"/>'
                 % (hx - sx * 6, hy + 4, sx * 4, hx + sx * 8, hy + 2, sx * 6, lighter(b.brow, 0.25)))
    return "".join(s), ""


def mouth_layer(b, kind):
    """real lips: cupid's bow upper lip, fuller lower lip, mouth line; open shapes show teeth and tongue.
    lip-sync X A B C D E F G H + expressions smile grin laugh o pout smirk"""
    f = b.sex == "f"
    x, y = CX, b.mouth_y
    defs, s = [], []
    LIP, LIP_DK, IN, TEETH, TONGUE = b.lip, b.lip_dk, "#4a1820", "#fdf8f2", "#e07a84"
    ut, lt = (13, 19) if f else (8, 12)                  # lip thickness: upper, lower
    olw = 4 if f else 3
    MW = 1.32 if f else 1.22                             # chibi faces are big: mouths need width to read on a phone

    def closed(w=52, up=6, skew=0, press=False):
        """closed lips; up = corners lifted (smile)"""
        w *= MW
        lx, rxx = x - w, x + w
        ly, ry_ = y - up + skew, y - up - skew
        u_t, l_t = (ut * 0.55, lt * 0.55) if press else (ut, lt)
        mid = y + (up * 0.5 if up > 0 else 2)
        line = "M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" % (lx, ly, x - w * 0.45, mid + 3, x + w * 0.45, mid + 3, rxx, ry_)
        upper = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                 % (lx, ly, lx + w * 0.3, y - u_t - 2, x - w * 0.32, y - u_t - 6, x, y - u_t + 4,
                    x + w * 0.32, y - u_t - 6, rxx - w * 0.3, y - u_t - 2, rxx, ry_,
                    x + w * 0.45, mid + 3, x - w * 0.45, mid + 3, lx, ly))
        lower = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                 % (lx, ly, x - w * 0.45, mid + 3, x + w * 0.45, mid + 3, rxx, ry_,
                    rxx - w * 0.25, mid + l_t + 6, lx + w * 0.25, mid + l_t + 6, lx, ly))
        s.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (lower, LIP, darker(LIP, 0.3), olw))
        s.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (upper, LIP_DK, darker(LIP_DK, 0.3), olw))
        s.append('<path d="%s" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round"/>' % (line, INK))
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#ffffff" opacity="0.32"/>' % (x + w * 0.15, mid + l_t * 0.55, w * 0.22, l_t * 0.22))
        if up > 8:                                      # smile dimples
            for sx in (-1, 1):
                s.append('<path d="M %.1f %.1f q %.1f 6 %.1f 14" stroke="%s" stroke-width="4" fill="none" stroke-linecap="round" opacity="0.35"/>'
                         % (x + sx * (w + 6), y - up - 4, sx * 8, sx * 4, darker(b.skin_sh, 0.15)))

    def opened(w=50, top=10, bot=30, up=0, teeth_top=True, teeth_bot=False, tongue=False, rnd=False):
        w *= MW
        lx, rxx = x - w, x + w
        cy = y - up
        if rnd:
            hole = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                    % (lx, y, lx, y - top, rxx, y - top, rxx, y, rxx, y + bot, lx, y + bot, lx, y))
            outer = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                     % (lx - ut * 0.7, y, lx - ut * 0.7, y - top - ut, rxx + ut * 0.7, y - top - ut, rxx + ut * 0.7, y,
                        rxx + lt * 0.7, y + bot + lt, lx - lt * 0.7, y + bot + lt, lx - ut * 0.7, y))
        else:
            hole = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                    % (lx, cy, lx + w * 0.3, y - top, rxx - w * 0.3, y - top, rxx, cy,
                       rxx - w * 0.25, y + bot, lx + w * 0.25, y + bot, lx, cy))
            outer = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f "
                     "C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                     % (lx - 6, cy, lx + w * 0.25, y - top - ut, x - w * 0.3, y - top - ut - 6, x, y - top - ut + 5,
                        x + w * 0.3, y - top - ut - 6, rxx - w * 0.25, y - top - ut, rxx + 6, cy,
                        rxx - w * 0.2, y + bot + lt, x + w * 0.2, y + bot + lt + 4, x, y + bot + lt + 4,
                        x - w * 0.2, y + bot + lt + 4, lx + w * 0.2, y + bot + lt, lx - 6, cy))
        s.append('<path d="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (outer, LIP, darker(LIP, 0.3), olw))
        s.append(clip([path(outer)], '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (lx - 30, y - top - ut - 20, 2 * w + 60, top + ut + 20 - (0 if rnd else up * 0.5), LIP_DK), defs))
        s.append('<path d="%s" fill="%s"/>' % (hole, IN))
        inn = []
        if tongue:
            inn.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/>' % (x, y + bot, w * 0.62, bot * 0.55, TONGUE))
        if teeth_top:
            inn.append('<path d="M %.1f %.1f L %.1f %.1f L %.1f %.1f Q %.1f %.1f %.1f %.1f Z" fill="%s"/>'
                       % (lx, y - top - 20, rxx, y - top - 20, rxx, y - top + min(22, 6 + bot * 0.35), x, y - top + min(28, 10 + bot * 0.4), lx, y - top + min(22, 6 + bot * 0.35), TEETH))
        if teeth_bot:
            inn.append('<rect x="%.1f" y="%.1f" width="%.1f" height="20" fill="%s"/>' % (lx, y + bot - 12, 2 * w, TEETH))
        s.append(clip([path(hole)], "".join(inn), defs))
        s.append('<path d="%s" fill="none" stroke="%s" stroke-width="6" stroke-linejoin="round"/>' % (hole, INK))
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#ffffff" opacity="0.3"/>' % (x + w * 0.15, y + bot + lt * 0.55, w * 0.22, lt * 0.2))

    k = kind
    if k == "X":
        closed(w=50, up=5)
    elif k == "A":
        closed(w=48, up=2, press=True)
    elif k == "B":
        opened(w=50, top=6, bot=10, teeth_top=True, teeth_bot=True)
    elif k == "C":
        opened(w=56, top=8, bot=20, up=6)
    elif k == "D":
        opened(w=48, top=12, bot=46, tongue=True)
    elif k == "E":
        opened(w=32, top=16, bot=36, teeth_top=False, rnd=True, tongue=True)
    elif k == "F":
        opened(w=20, top=8, bot=16, teeth_top=False, rnd=True)
    elif k == "G":
        opened(w=46, top=6, bot=12)
        s.append('<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>' % (x - 38, y + 16, x, y + 28, x + 38, y + 16, LIP, lt))
    elif k == "H":
        opened(w=46, top=10, bot=30, tongue=True)
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="18" ry="11" fill="%s"/>' % (x, y - 2, TONGUE))
    elif k == "smile":
        if getattr(b, "toothy", False):
            opened(w=64, top=2, bot=20, up=18, teeth_top=True)
        else:
            closed(w=58, up=24)
    elif k == "grin":
        opened(w=62, top=4, bot=30, up=18, teeth_top=True, tongue=True)
    elif k == "laugh":
        opened(w=62, top=8, bot=50, up=18, teeth_top=True, tongue=True)
    elif k == "o":
        opened(w=26, top=24, bot=34, teeth_top=False, rnd=True)
    elif k == "pout":
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="30" ry="%d" fill="%s" stroke="%s" stroke-width="%d"/>' % (x, y + 10, lt + 2, LIP, darker(LIP, 0.3), olw))
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="28" ry="%d" fill="%s" stroke="%s" stroke-width="%d"/>' % (x, y - 6, ut, LIP_DK, darker(LIP_DK, 0.3), olw))
        s.append('<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" stroke="%s" stroke-width="5" fill="none" stroke-linecap="round"/>' % (x - 18, y + 4, x, y + 8, x + 18, y + 4, INK))
    elif k == "smirk":
        closed(w=52, up=6, skew=-12)
    return "".join(s), "".join(defs)


def blush_layer(b):
    g = uid("bl")
    defs = ('<radialGradient id="%s"><stop offset="0" stop-color="#e2626e" stop-opacity="0.6"/>'
            '<stop offset="1" stop-color="#e2626e" stop-opacity="0"/></radialGradient>' % g)
    s = "".join('<ellipse cx="%d" cy="%d" rx="95" ry="56" fill="url(#%s)"/>' % (CX + sx * (b.eye_dx + 50), b.eye_y + 125, g) for sx in (-1, 1))
    s += "".join('<path d="M %d %d l -14 26 M %d %d l -14 26 M %d %d l -14 26" stroke="#d2545f" stroke-width="5" stroke-linecap="round" opacity="0.6"/>'
                 % (cx - 30, b.eye_y + 100, cx, b.eye_y + 100, cx + 30, b.eye_y + 100) for cx in (CX - b.eye_dx - 50, CX + b.eye_dx + 50))
    return s, defs


HAND_SHAPES = ("relax", "palm", "point", "fist", "aim")      # + the plain open hand ("hand_l" / "hand_r")
_HAND_ARGS = {}                                       # layer svg -> its hand_layer() arguments (save() adds the shapes)


def _hand_geometry(shape, rf):
    """per hand shape, in the hand's own frame (wrist at 0,0, the hand hanging down +y, thumb on -x):
    palm outline, fingers [(knuckle, tip, r_knuckle, r_tip)], thumb segments, extra ink marks.
    References (Dec 2026 research): a resting hand is never flat - the fingers curl gently, grouped (middle, ring and
    little together, the index floating a little); gesturing hands show the palm (palm up = open, casual); a fist
    and a point read by their knuckles."""
    if shape == "relax":            # relaxed: gentle curl, fingers grouped, shorter in view, the thumb resting along
        palm = "M -40 -8 C -46 30 -50 74 -46 108 C -28 122 26 122 46 106 C 50 72 48 30 42 -8 Z"
        fingers = [((-31, 104), (-36, 162), 12.5 * rf, 11 * rf), ((-10, 112), (-12, 176), 13 * rf, 11.5 * rf),
                   ((11, 110), (10, 170), 12.5 * rf, 11 * rf), ((30, 100), (30, 152), 11 * rf, 10 * rf)]
        thumb = [((-36, 34), (-56, 84), 16 * rf, 14 * rf), ((-56, 84), (-46, 120), 14 * rf, 12 * rf)]
        marks = ["M -26 132 q 12 7 24 0", "M -2 140 q 12 7 24 0", "M 20 132 q 10 6 20 0"]          # curl creases
        return palm, fingers, thumb, marks
    if shape == "palm":             # palm up, open, fingers toward the camera (foreshortened): the explaining hand
        palm = "M -42 -6 C -56 30 -60 70 -52 100 C -30 120 32 120 54 98 C 62 66 56 28 44 -6 Z"
        fingers = [((-36, 98), (-48, 140), 13 * rf, 12 * rf), ((-12, 108), (-16, 156), 13.5 * rf, 12.5 * rf),
                   ((12, 108), (14, 152), 13 * rf, 12 * rf), ((34, 96), (44, 134), 11.5 * rf, 10.5 * rf)]
        thumb = [((40, 30), (72, 70), 16 * rf, 14 * rf), ((72, 70), (78, 104), 14 * rf, 12 * rf)]   # turned out
        marks = ["M -40 70 C -10 58 20 58 44 66", "M -38 50 C -14 40 10 42 30 50", "M 30 20 C 8 40 4 70 10 96"]
        return palm, fingers, thumb, marks
    if shape == "point":            # index straight out, the other three curled into the palm, thumb over them
        palm = "M -40 -8 C -46 26 -48 64 -44 94 C -26 108 26 108 44 92 C 48 62 48 26 42 -8 Z"
        fingers = [((-30, 92), (-34, 200), 12.5 * rf, 10.5 * rf), ((-6, 100), (-6, 120), 13 * rf, 13 * rf),
                   ((14, 98), (14, 116), 12.5 * rf, 12.5 * rf), ((32, 90), (32, 106), 11 * rf, 11 * rf)]
        thumb = [((-36, 34), (-30, 80), 16 * rf, 14 * rf), ((-30, 80), (0, 96), 14 * rf, 12 * rf)]
        marks = ["M -18 116 L 40 112"]
        return palm, fingers, thumb, marks
    if shape == "aim":              # pointing AT the camera: the fist from the front, the index fingertip toward us
        palm = "M -42 -8 C -48 26 -50 66 -46 96 C -28 112 28 112 46 94 C 50 62 48 26 42 -8 Z"
        fingers = [((-12, 96), (-14, 128), 18 * rf, 20 * rf), ((10, 100), (10, 120), 13.5 * rf, 13.5 * rf),
                   ((28, 96), (28, 114), 12 * rf, 12 * rf), ((-34, 90), (-34, 106), 11 * rf, 11 * rf)]
        thumb = [((-40, 36), (-40, 80), 16 * rf, 14 * rf), ((-40, 80), (-30, 104), 14 * rf, 12.5 * rf)]
        marks = ["M -2 108 L 40 104", "M -14 140 m -9 0 a 9 7 0 1 0 18 0 a 9 7 0 1 0 -18 0"]
        return palm, fingers, thumb, marks
    if shape == "fist":             # a soft fist: four knuckles in a row, thumb across the front
        palm = "M -42 -8 C -48 26 -50 66 -46 96 C -28 112 28 112 46 94 C 50 62 48 26 42 -8 Z"
        fingers = [((-30, 96), (-30, 118), 13 * rf, 13 * rf), ((-9, 102), (-9, 124), 13.5 * rf, 13.5 * rf),
                   ((12, 100), (12, 122), 13 * rf, 13 * rf), ((31, 92), (31, 112), 11.5 * rf, 11.5 * rf)]
        thumb = [((-38, 36), (-34, 84), 16 * rf, 14 * rf), ((-34, 84), (4, 100), 14 * rf, 12.5 * rf)]
        marks = ["M -40 108 L 40 104", "M -20 96 l 0 22", "M 2 100 l 0 22", "M 22 98 l 0 20"]
        return palm, fingers, thumb, marks
    palm = "M -40 -8 C -46 30 -52 76 -50 116 C -30 128 30 128 52 112 C 54 74 50 30 42 -8 Z"      # open (the original)
    fingers = [((-34, 112), (-38, 196), 12.5 * rf, 10 * rf), ((-11, 120), (-11, 222), 13 * rf, 10.5 * rf),
               ((12, 118), (15, 210), 12.5 * rf, 10 * rf), ((33, 108), (40, 180), 11 * rf, 9 * rf)]
    thumb = [((-36, 34), (-62, 92), 16 * rf, 14 * rf), ((-62, 92), (-54, 134), 14 * rf, 11.5 * rf)]
    return palm, fingers, thumb, []


def hand_layer(b, side, bangles=(), mehendi=False, ring=False, kalava=False, nails=None, shape="open"):
    """a real (cartoon) hand: palm, fingers with knuckle creases and nails, a bent thumb. Drawn pointing down from the
    wrist, turned along the forearm. Thumb sits on the body side (never mirrored art: the right hand is the left
    hand's mirror only in its own local frame). shape: open (default), relax, palm, point, fist - save() writes all
    of them next to every hand (hand_l_relax.png ...) and the renderer picks one per motion."""
    w = b.J["wrist_" + side]
    e = b.J["elbow_" + side]
    ang = -math.degrees(math.atan2(w[0] - e[0], w[1] - e[1]))
    k = b.hand_k
    sx = k if side == "l" else -k
    f = b.sex == "f"
    rf = 1.0 if f else 1.12                                   # finger thickness
    palm_d, fingers, thumb_seg, marks = _hand_geometry(shape, rf)
    thumb = []
    for a_, b_, ra, rb in thumb_seg:
        thumb += limb(a_, b_, ra, rb)
    shapes = [path(palm_d)] + thumb
    for a_, b_, ra, rb in fingers:
        shapes += limb(a_, b_, ra, rb)
    s = [outlined(shapes, b.skin)]
    sh = darker(b.skin_sh, 0.15)
    nail_op = 0.75 if nails else 0.4
    if shape == "open":
        for (a_, b_, ra, rb), (a2, b2, _, _) in zip(fingers[:-1], fingers[1:]):     # gaps between fingers
            mx0, my0 = (a_[0] + a2[0]) / 2, max(a_[1], a2[1]) + 18
            mx1, my1 = (b_[0] + b2[0]) / 2, min(b_[1], b2[1]) - 6
            s.append('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="5" stroke-linecap="round"/>' % (mx0, my0, mx1, my1, INK))
    elif shape in ("relax", "palm"):
        for (a_, b_, ra, rb), (a2, b2, _, _) in zip(fingers[:-1], fingers[1:]):     # fingers touching (grouped)
            mx0, my0 = (a_[0] + a2[0]) / 2, max(a_[1], a2[1]) + 14
            mx1, my1 = (b_[0] + b2[0]) / 2, min(b_[1], b2[1]) - 2
            s.append('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="4.5" stroke-linecap="round"/>' % (mx0, my0, mx1, my1, INK))
    if shape == "palm":                                                          # the palm side: lighter, finger pads
        s.append('<path d="%s" fill="%s" opacity="0.35"/>' % (palm_d, b.skin_hi))
        for a_, b_, ra, rb in fingers:
            s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.45"/>' % (b_[0], b_[1] - rb * 0.2, rb * 0.7, rb * 0.6, b.skin_hi))
    elif shape in ("open", "relax", "point"):
        for i, (a_, b_, ra, rb) in enumerate(fingers):                              # knuckle creases + nails
            if shape == "point" and i:
                continue
            kx, ky = lerp(a_, b_, 0.48)
            s.append('<path d="M %.1f %.1f q %.1f 5 %.1f 0" stroke="%s" stroke-width="3.5" fill="none" opacity="0.6"/>' % (kx - ra * 0.6, ky, ra * 0.6, ra * 1.2, sh))
            nx_, ny_ = lerp(a_, b_, 0.9)
            s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%.2f"/>' % (nx_, ny_, rb * 0.62, rb * 0.82, nails or "#ffffff", nail_op))
    for m_ in marks:
        s.append('<path d="%s" stroke="%s" stroke-width="4.5" fill="none" stroke-linecap="round" opacity="%s"/>' % (
            m_, INK if shape in ("fist", "point", "aim") else sh, "0.9" if shape in ("fist", "point", "aim") else "0.7"))
    if shape == "open":
        s.append('<path d="M -24 70 C -28 96 -36 116 -45 128" stroke="%s" stroke-width="5" fill="none" stroke-linecap="round"/>' % INK)     # thumb / index split
        s.append('<path d="M -36 40 C -22 64 -10 84 -6 104" stroke="%s" stroke-width="4" fill="none" opacity="0.45"/>' % sh)                 # thumb-pad crease
        s.append('<ellipse cx="-58" cy="128" rx="7" ry="9" fill="%s" opacity="%.2f" transform="rotate(20 -58 128)"/>' % (nails or "#ffffff", nail_op))
    elif shape == "relax":
        s.append('<path d="M -26 66 C -30 88 -36 104 -42 114" stroke="%s" stroke-width="4.5" fill="none" stroke-linecap="round"/>' % INK)
    s.append('<ellipse cx="14" cy="56" rx="22" ry="30" fill="%s" opacity="0.25"/>' % b.skin_hi)
    if mehendi:
        m = "#8a3a1c"
        s.append('<g fill="none" stroke="%s" stroke-width="4"><circle cx="2" cy="56" r="24"/><circle cx="2" cy="56" r="10" fill="%s"/>'
                 '<path d="M -36 14 C -12 24 14 24 38 12"/></g>' % (m, m)
                 + "".join('<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (2 + math.cos(a) * 38, 56 + math.sin(a) * 38, m) for a in [i * math.pi / 4 for i in range(8)])
                 + ("".join('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="4"/><circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>'
                            % (a_[0], a_[1] + 16, lerp(a_, b_, 0.7)[0], lerp(a_, b_, 0.7)[1], m, b_[0], b_[1] - 4, m) for a_, b_, _, _ in fingers)
                    if shape in ("open", "relax") else ""))
    if ring:
        rx_, ry_ = lerp(fingers[2][0], fingers[2][1], 0.32 if shape in ("open", "relax", "palm") else 0.0)
        s.append('<rect x="%.1f" y="%.1f" width="30" height="10" rx="5" fill="#d8b45a" stroke="%s" stroke-width="3"/>' % (rx_ - 15, ry_ - 5, INK))
    for i, (col, rx, h) in enumerate(bangles):
        s.append('<ellipse cx="0" cy="%d" rx="%d" ry="%d" fill="%s" stroke="%s" stroke-width="3"/>' % (-14 + i * 13, rx * 0.84, h, col, INK))
    if kalava:
        s.append('<ellipse cx="0" cy="-10" rx="48" ry="8" fill="#c8102e" stroke="%s" stroke-width="3"/><ellipse cx="0" cy="3" rx="47" ry="5" fill="#e2a400"/>' % INK)
    out = ('<g transform="translate(%d %d) rotate(%.2f) scale(%.3f %.3f)">%s</g>' % (w[0], w[1], ang, sx, k, "".join(s)), "")
    if shape == "open":
        _HAND_ARGS[out[0]] = dict(b=b, side=side, bangles=tuple(bangles), mehendi=mehendi, ring=ring, kalava=kalava, nails=nails)
    return out




# ================================================================== GARMENTS
def neckline(b, kind):
    nb = b.nb
    return {"round": "M %d %d C %d %d %d %d %d %d Z" % (CX - 100, nb - 20, CX - 80, nb + 100, CX + 80, nb + 100, CX + 100, nb - 20),
            "deep_round": "M %d %d C %d %d %d %d %d %d Z" % (CX - 118, nb - 18, CX - 100, nb + 170, CX + 100, nb + 170, CX + 118, nb - 18),
            "v": "M %d %d L %d %d L %d %d Z" % (CX - 96, nb - 22, CX, nb + 170, CX + 96, nb - 22),
            "boat": "M %d %d C %d %d %d %d %d %d Z" % (CX - 190, nb + 6, CX - 100, nb + 76, CX + 100, nb + 76, CX + 190, nb + 6),
            "sweetheart": ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z"
                           % (CX - 170, nb + 10, CX - 150, nb + 80, CX - 110, nb + 140, CX - 60, nb + 150, CX - 30, nb + 152, CX - 10, nb + 130, CX, nb + 112,
                              CX + 10, nb + 130, CX + 30, nb + 152, CX + 60, nb + 150, CX + 110, nb + 140, CX + 150, nb + 80, CX + 170, nb + 10)),
            "none": ""}[kind]


def top_layer(b, fill, hem=None, neck="round", pattern="", over="", skin_to=None, flare=0, neck_trim=None, clip_over=False):
    """blouse / tee / kurta top on the torso; hem = y where the garment ends (skin shows below until the waist)"""
    defs = []
    T = [path(b.torso_d(max(hem or 0, b.waist_y + 10), flare))]
    out = [outlined([path(b.torso_d())], b.skin)]
    garment = outlined(T, fill) + clip(T, pattern, defs)
    out.append(clip(['<rect x="0" y="0" width="%d" height="%d"/>' % (W, hem or H)], garment, defs))
    if hem and hem < b.waist_y:
        out.append(clip([path(b.torso_d())], '<path d="M 0 %d L %d %d" stroke="%s" stroke-width="%d"/>' % (hem, W, hem, INK, LW), defs))
    d = neckline(b, neck)
    if d:
        out.append(clip(T, '<path d="%s" fill="%s"/>' % (d, b.skin), defs))
        out.append(clip(T, '<path d="%s" fill="none" stroke="%s" stroke-width="%d"/>' % (d, neck_trim or INK, LW if not neck_trim else 14), defs))
        out.append('<path d="M %d %d q -40 10 -80 6 M %d %d q 40 10 80 6" stroke="%s" stroke-width="5" fill="none" opacity="0.35"/>'
                   % (CX - 60, b.nb + 40, CX + 60, b.nb + 40, b.skin_sh))
    out.append(clip(T, over, defs) if clip_over else over)
    body = "".join(out)
    if skin_to:                        # lehenga / saree: the skirt takes over at the waist
        body = clip(['<rect x="0" y="0" width="%d" height="%d"/>' % (W, skin_to)], body, defs) + \
            '<path d="M %d %d L %d %d" stroke="%s" stroke-width="4"/>' % (CX - b.waist_x - 20, skin_to - 3, CX + b.waist_x + 20, skin_to - 3, INK)
    return body, "".join(defs)


ARM_UP, ARM_FORE = (0.12, 0.22), (0.16, 0.2)        # (bulge, at): shoulder/deltoid, forearm muscle near the elbow
LEG_TH, LEG_SH = (0.05, 0.3), (0.16, 0.3)          # thigh, calf


def arm_layers(b, upper=None, fore=None, sleeve_to=1.0, fore_to=0.0, cuff=None, fore_cuff=None, pattern_fn=None,
               puff=None, fore_extra=None, sheer=None):
    """upper: sleeve colour (None = bare arm); sleeve_to = fraction of the upper arm covered; fore: forearm sleeve colour,
    fore_to = fraction of the forearm covered from the elbow; puff = colour of a puffed shoulder cap; sheer = (colour, to)"""
    out = {}
    for s in "lr":
        sh, el, wr = b.arm(s)
        side = 1 if s == "l" else -1
        defs = []
        ru, rf = b.R_UP, b.R_FORE
        bb = [limb_out(sh, el, ru[0], ru[1], b.skin, bulge=ARM_UP[0], at=ARM_UP[1], cap_arc=side),
              shade_side(sh, el, *ru, -side, b.skin_sh, defs, 0.28, *ARM_UP)]
        if upper:
            end = lerp(sh, el, sleeve_to) if sleeve_to < 1 else el
            r1 = ru[0] + (ru[1] - ru[0]) * min(1, sleeve_to)
            sl = limb(sh, end, ru[0] + 10, r1 + 12, ARM_UP[0], ARM_UP[1])
            if sleeve_to < 1:
                sl = sl[:1] + sl[2:]                          # flat cut at the sleeve end
            bb.append(limb_out(sh, end, ru[0] + 10, r1 + 12, upper, bulge=ARM_UP[0], at=ARM_UP[1], cap_arc=side) if sleeve_to >= 1 else
                      '<g fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round">%s</g><g fill="%s">%s</g>' % (INK, INK, LW * 2, sl[1], upper, "".join(sl))
                      + '<path d="M %.1f %.1f A %.1f %.1f 0 0 %d %.1f %.1f" fill="none" stroke="%s" stroke-width="%d"/>' % (
                          sh[0], sh[1] - ru[0] - 10, ru[0] + 10, ru[0] + 10, 1 if side > 0 else 0, sh[0] + side * (ru[0] + 10), sh[1], INK, LW))
            if pattern_fn:
                bb.append(clip(sl, pattern_fn(sh, el, s), defs))
            bb.append(shade_side(sh, end, ru[0] + 10, r1 + 12, -side, "#000000", defs, 0.1, *ARM_UP))
            if cuff:
                bb.append(band(sh, end, ru[0] + 10, r1 + 12, 0.82, 1.0, cuff, defs, 5, *ARM_UP))
        if puff:
            px, py = lerp(sh, el, 0.2)
            pf = [ell(px, py, ru[0] + 44, ru[0] + 34)]
            bb.append(outlined(pf, puff))
            if pattern_fn:
                bb.append(clip(pf, pattern_fn(sh, el, s), defs))
            bb.append('<path d="M %.1f %.1f q 0 30 0 60 M %.1f %.1f q 10 30 6 56" stroke="%s" stroke-width="4" opacity="0.5" fill="none"/>' % (px - 30, py - 10, px + 26, py - 8, INK))
        out["upper_arm_" + s] = ("".join(bb), "".join(defs))
        defs = []
        bb = [limb_out(el, wr, rf[0], rf[1], b.skin, bulge=ARM_FORE[0], at=ARM_FORE[1]), shade_side(el, wr, *rf, -side, b.skin_sh, defs, 0.28, *ARM_FORE)]
        if fore and fore_to > 0:
            end = lerp(el, wr, fore_to)
            r1 = rf[0] + (rf[1] - rf[0]) * fore_to
            sl = limb(el, end, rf[0] + 10, r1 + 12, ARM_FORE[0], ARM_FORE[1])
            if fore_to < 1:
                sl = sl[:1] + sl[2:]
            bb.append('<g fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round">%s</g><g fill="%s">%s</g>' % (INK, INK, LW * 2, "".join(sl[1:]), fore, "".join(sl)))
            if pattern_fn:
                bb.append(clip(sl, pattern_fn(el, wr, s), defs))
            bb.append(shade_side(el, end, rf[0] + 10, r1 + 12, -side, "#000000", defs, 0.1, *ARM_FORE))
            if fore_cuff:
                bb.append(band(el, end, rf[0] + 10, r1 + 12, 0.8, 1.0, fore_cuff, defs, 5, *ARM_FORE))
        if sheer:
            col, to = sheer
            end = lerp(el, wr, to)
            bb.append(outlined(limb(el, end, rf[0] + 16, rf[1] + 18, ARM_FORE[0], ARM_FORE[1])[:1] + limb(el, end, rf[0] + 16, rf[1] + 18, ARM_FORE[0], ARM_FORE[1])[2:], col, opacity=0.55))
        if fore_extra:
            bb.append(fore_extra(el, wr, s, defs))
        out["forearm_" + s] = ("".join(bb), "".join(defs))
    return out


def leg_layers(b, fill=None, stripe=None, cuff=None, flare=1.0, r_th=None, r_sh=None, pattern_fn=None, crease=False):
    out = {}
    bare = fill is None
    fill = fill or b.skin
    rt, rs = r_th or b.R_TH, r_sh or b.R_SH
    tb, sb = (LEG_TH, LEG_SH) if bare else ((0.02, 0.3), (0.03, 0.3))   # cloth hangs straighter than bare legs
    for s in "lr":
        hp, kn, an, _ = b.leg(s)
        side = 1 if s == "l" else -1
        defs = []
        th = limb(hp, kn, *rt, *tb)
        bb = [limb_out(hp, kn, rt[0], rt[1], fill, bulge=tb[0], at=tb[1]), shade_side(hp, kn, rt[0], rt[1], -side, "#000000", defs, 0.1, *tb)]
        if pattern_fn:
            bb.append(clip(th, pattern_fn(hp, kn, s), defs))
        if stripe:
            bb.append(clip(th, '<path d="M %d %d L %d %d" stroke="%s" stroke-width="22"/>' % (hp[0] + side * (rt[0] - 26), hp[1] - 40, kn[0] + side * (rt[1] - 22), kn[1], stripe), defs))
        if crease:
            bb.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="4" opacity="0.3"/>' % (hp[0], hp[1] + 80, kn[0], kn[1], INK))
        out["thigh_" + s] = ("".join(bb), "".join(defs))
        defs = []
        rb = rs[1] * flare if not bare else rs[1]
        if not bare and flare == 1.0:
            rb = max(rb, rs[0] * 0.8)                         # trousers: no skinny ankle
        an2 = (an[0], an[1] + 30)
        shp = limb(kn, an2, rs[0], rb, *sb)
        bb = [limb_out(kn, an2, rs[0], rb, fill, bulge=sb[0], at=sb[1]), shade_side(kn, an2, rs[0], rb, -side, "#000000", defs, 0.1, *sb)]
        if pattern_fn:
            bb.append(clip(shp, pattern_fn(kn, an2, s), defs))
        if stripe:
            bb.append(clip(shp, '<path d="M %d %d L %d %d" stroke="%s" stroke-width="20"/>' % (kn[0] + side * (rs[0] - 22), kn[1] - rs[0], an[0] + side * (rb - 18), an[1] + 30, stripe), defs))
        if crease:
            bb.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="4" opacity="0.3"/>' % (kn[0], kn[1], an[0], an[1] + 30, INK))
        if cuff:
            bb.append(band(kn, an2, rs[0], rb, 0.86, 1.0, cuff, defs, 5, *sb))
        out["shin_" + s] = ("".join(bb), "".join(defs))
    return out


def shoe_layers(b, kind="sneaker", col="#ffffff", accent="#B7A3D9"):
    out = {}
    for s in "lr":
        an, to = b.J["ankle_" + s], b.J["toe_" + s]
        side = 1 if s == "l" else -1
        sy = b.sole_y
        ax, tx = an[0], to[0]
        big = 1.12 if b.sex == "m" else 1.0
        w = 76 * big

        def X(dx):
            return ax + side * dx
        ay = an[1]
        tdx = (tx - ax) * side
        shoe = ("M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f Z"
                % (X(-w * 0.9), ay - 10, X(-w - 14), sy - 80, X(-w + 6), sy, X(-20), sy,
                   X(60), sy + 4, X(tdx + 92 * big), sy + 4, X(tdx + 98 * big), sy - 56,
                   X(tdx + 100 * big), sy - 130, X(w + 24), ay + 70, X(w), ay - 10))
        bb, defs = [], []
        if kind == "sneaker":
            bb.append(outlined([path(shoe)], col))
            bb.append(clip([path(shoe)], '<path d="M %.1f %.1f L %.1f %.1f" stroke="#d9d9e0" stroke-width="36"/>' % (X(-w - 30), sy - 10, X(tdx + 120), sy - 10), defs))
            bb.append(clip([path(shoe)], '<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="14"/>'                # accent band over the sole
                           '<path d="M %.1f %.1f C %.1f %.1f %.1f %.1f %.1f %.1f" stroke="%s" stroke-width="16" fill="none"/>'      # side stripe rising to the heel
                           '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.07"/>'                         # toe-cap shade
                           % (X(-w - 30), sy - 36, X(tdx + 120), sy - 36, accent,
                              X(-w - 10), an[1] + 70, X(-20), sy - 70, X(tdx), sy - 80, X(tdx + 100), sy - 60, accent,
                              X(tdx + 40), sy - 50, 70 * big, 34, INK), defs))
            bb.append('<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" stroke="%s" stroke-width="12" fill="none" stroke-linecap="round"/>'     # collar
                      % (X(-w * 0.85), ay + 4, ax, ay + 24, X(w * 0.95), ay + 4, accent))
            for i in range(3):
                bb.append('<path d="M %.1f %.1f l %.1f 4" stroke="#b9b9c4" stroke-width="7" stroke-linecap="round"/>' % (X(-4), an[1] + 46 + i * 26, side * 40))
        elif kind in ("oxford", "loafer"):
            bb.append(outlined([path(shoe)], col))
            bb.append('<ellipse cx="%.1f" cy="%.1f" rx="34" ry="12" fill="#ffffff" opacity="0.35"/>' % (tx - side * 4, sy - 64))
            bb.append(clip([path(shoe)], '<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="24"/>' % (X(-w - 30), sy - 6, X(tdx + 120), sy - 6, darker(col, 0.45)), defs))
        else:                                                         # jutti / mojari / heels under a skirt: (base, embroidery)
            base, emb = kind
            bb.append(outlined([path(shoe)], base))
            bb.append(clip([path(shoe)], sequins((ax - 110, an[1] + 20, tx + 110, sy + 10), 30, [emb, "#ffffff"], ord(s), 3, 6)
                           + '<path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" stroke="%s" stroke-width="10" fill="none"/>'
                           % (ax - 60, an[1] + 90, ax, an[1] + 130, ax + 60, an[1] + 90, emb), defs))
        out["foot_" + s] = ("".join(bb), "".join(defs))
    return out


def pelvis_layer(b, fill, extra="", fly=True):
    """trouser seat: filled hip-to-crotch piece that MERGES into the legs - outline only on the outer hips (no
    brief / nappy V-line across the thighs), a centre fly seam, soft crotch folds"""
    wx, wy = b.waist_x + 4, b.waist_y - 40
    hx = b.J["hip_l"][0] - CX + b.R_TH[0] - 6
    hy = b.J["hip_l"][1]
    d = path(b.pelvis_d())
    out = ['<g fill="%s" stroke="none">%s</g>' % (fill, d)]
    sdefs = []
    shade = "".join('<path d="M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z" fill="#000000" opacity="0.1"/>'
                    % (CX + sx * wx, wy - 10, CX + sx * (wx + 20), wy + 70, CX + sx * hx, hy - 60, CX + sx * hx, hy + 220,
                       CX + sx * (hx - b.R_TH[0] * 0.62), hy + 220, CX + sx * (hx - b.R_TH[0] * 0.62), hy - 40,
                       CX + sx * (wx - 60), wy + 60, CX + sx * (wx - 70), wy - 10) for sx in (-1, 1))
    out.append(clip([d], shade, sdefs))
    for sx in (-1, 1):                                                                    # outer hip silhouette only
        out.append('<path d="M %d %d C %d %d %d %d %d %d" fill="none" stroke="%s" stroke-width="%d" stroke-linecap="round"/>'
                   % (CX + sx * wx, wy, CX + sx * (wx + 20), wy + 70, CX + sx * hx, hy - 60, CX + sx * hx, hy + 90, INK, LW))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="%d"/>' % (CX - wx, wy, CX + wx, wy, INK, LW))
    dk = darker(fill, 0.22)
    if fly:
        out.append('<path d="M %d %d L %d %d Q %d %d %d %d" fill="none" stroke="%s" stroke-width="6" stroke-linecap="round"/>'
                   % (CX + 4, wy + 30, CX + 4, hy + 120, CX + 4, hy + 150, CX - 10, hy + 165, dk))
        out.append('<path d="M %d %d Q %d %d %d %d" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round" opacity="0.7"/>'
                   % (CX + 4, wy + 60, CX + 50, wy + 70, CX + 50, hy + 60, dk))
    out.append('<path d="M %d %d Q %d %d %d %d M %d %d Q %d %d %d %d" fill="none" stroke="%s" stroke-width="5" stroke-linecap="round" opacity="0.55"/>'
               % (CX - 20, hy + 175, CX - 70, hy + 150, CX - 120, hy + 165, CX + 20, hy + 175, CX + 70, hy + 150, CX + 120, hy + 165, dk))
    out.append('<path d="M %d %d C %d %d %d %d %d %d" fill="none" stroke="%s" stroke-width="5" opacity="0.5"/>'
               % (CX - hx + 40, wy + 60, CX - hx + 70, hy - 40, CX - 80, hy, CX - 40, hy + 40, dk))           # pocket line
    return "".join(out) + extra, "".join(sdefs)


def skirt_d(b, hem_half=560, hem_y=None, top_half=None, waist_y=None):
    wy = waist_y or b.waist_y - 40
    th = top_half or b.waist_x + 16
    hy = hem_y or b.sole_y - 70
    return ("M %d %d C %d %d %d %d %d %d Q %d %d %d %d C %d %d %d %d %d %d Z"
            % (CX - th, wy, CX - th - 40, wy + 260, CX - hem_half + 40, hy - 1100, CX - hem_half, hy - 20,
               CX, hy + 60, CX + hem_half, hy - 20, CX + hem_half - 40, hy - 1100, CX + th + 40, wy + 260, CX + th, wy))


def skirt_layer(b, fill, border_fn=None, motif_fn=None, kalis=12, hem_half=560, waistband=None, dark=None, extra=""):
    """bell skirt (lehenga / gown): border_fn(hem_y) and motif_fn(box) return svg drawn clipped inside"""
    defs = []
    hy = b.sole_y - 70
    wy = b.waist_y - 40
    d = skirt_d(b, hem_half)
    sk = [path(d)]
    dark = dark or darker(fill, 0.12)
    out = [outlined(sk, fill)]
    th = b.waist_x + 16
    folds = []
    for k in range(1, kalis):
        t = k / kalis
        xt, xb = CX - th + 2 * th * t, CX - hem_half + 2 * hem_half * t
        folds.append('<path d="M %.1f %d C %.1f %d %.1f %d %.1f %d" stroke="%s" stroke-width="%d" fill="none" opacity="%.2f"/>'
                     % (xt, wy + 30, xt + (xb - xt) * 0.25, wy + 700, xt + (xb - xt) * 0.7, hy - 600, xb, hy + 60, dark, 18 if k % 2 else 7, 0.5 if k % 2 else 0.35))
    out.append(clip(sk, "".join(folds), defs))
    if motif_fn:
        out.append(clip(sk, motif_fn((CX - hem_half, wy + 60, CX + hem_half, hy - 120)), defs))
    if border_fn:
        out.append(clip(sk, border_fn(hy), defs))
    out.append(clip(sk, '<path d="M %d %d C %d %d %d %d %d %d L %d %d L %d %d Z" fill="#000" opacity="0.07"/>'
                    % (CX - hem_half, hy - 360, CX - 200, hy - 260, CX + 200, hy - 260, CX + hem_half, hy - 360, CX + hem_half + 100, hy + 100, CX - hem_half - 100, hy + 100), defs))
    if waistband:
        out.append(clip(sk, '<rect x="%d" y="%d" width="%d" height="60" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - th - 60, wy - 6, 2 * th + 120, waistband, INK), defs))
    out.append('<path d="%s" fill="none" stroke="%s" stroke-width="%d"/>' % (d, INK, LW))
    out.append(extra)
    return "".join(out), "".join(defs)


def hem_band(hy, h, fill, stroke=INK):
    """a band following the skirt hem curve: from hy-h (top edge) down past the hem"""
    return ('<path d="M %d %d Q %d %d %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>'
            % (CX - 900, hy - h - 30, CX, hy - h + 80, CX + 900, hy - h - 30, CX + 900, hy + 200, CX - 900, hy + 200, fill, stroke))


def hem_line(hy, off, col, w, dash=None):
    da = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<path d="M %d %d Q %d %d %d %d" stroke="%s" stroke-width="%d" fill="none"%s/>' % (CX - 900, hy - off - 30, CX, hy - off + 80, CX + 900, hy - off - 30, col, w, da)


def dupatta_layer(b, fill, border, op=0.8, length=None, tassels=None, sparkle=None):
    """drape over HER left shoulder (viewer right), falling down the front"""
    defs = []
    sx, sy = b.J["shoulder_l"]
    L = length or b.sole_y - 700
    x0, x1 = sx - 40, sx + 150
    d = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z"
         % (sx - 70, sy - 80, sx + 20, sy - 120, sx + 120, sy - 90, sx + 150, sy - 10,
            sx + 160, sy + 300, sx + 170, L - 600, x1 + 20, L, x0, L + 30, x0 + 10, L - 600, sx - 40, sy + 300, sx - 70, sy - 80))
    out = [outlined([path(d)], fill, opacity=op)]
    out.append(clip([path(d)], '<path d="M %d %d C %d %d %d %d %d %d" stroke="#000" stroke-width="34" opacity="0.06" fill="none"/>'
                    % (sx + 60, sy, sx + 70, sy + 400, sx + 80, L - 400, sx + 80, L), defs))
    if sparkle:
        out.append(clip([path(d)], sequins((x0 - 40, sy - 120, x1 + 60, L + 40), 220, sparkle, 7, 3, 6, 0.85), defs))
    out.append('<path d="M %d %d C %d %d %d %d %d %d" fill="none" stroke="%s" stroke-width="22"/>' % (sx + 150, sy - 10, sx + 160, sy + 300, sx + 170, L - 600, x1 + 20, L, border))
    out.append('<path d="M %d %d C %d %d %d %d %d %d" fill="none" stroke="%s" stroke-width="22"/>' % (x0, L + 30, x0 + 10, L - 600, sx - 40, sy + 300, sx - 70, sy - 80, border))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="30"/>' % (x0 + 4, L + 26, x1 + 16, L + 2, border))
    if tassels:
        for k in range(6):
            x = x0 + 14 + (x1 + 6 - x0 - 14) * k / 5
            y = L + 28 - k * 5
            col = tassels[k % len(tassels)]
            out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="4"/><circle cx="%d" cy="%d" r="18" fill="%s" stroke="%s" stroke-width="4"/>'
                       '<path d="M %d %d l -12 38 l 24 0 Z" fill="%s" stroke="%s" stroke-width="3"/>' % (x, y, x, y + 44, INK, x, y + 60, col, INK, x, y + 74, col, INK))
    return "".join(out), "".join(defs)


# ------------------------------------------------------------------ jewellery (anchored to the chibi head / neck)
def _earring(kind, ex, y, col, extra):
    b = []
    if kind == "hoop":
        b.append('<circle cx="%d" cy="%d" r="26" fill="none" stroke="%s" stroke-width="10"/>' % (ex, y + 20, col))
    elif kind == "stud":
        b.append('<circle cx="%d" cy="%d" r="11" fill="%s" stroke="%s" stroke-width="3"/>' % (ex, y, col, INK))
    elif kind == "tassel":
        cols = ["#FF4D8D", "#FFC93C", "#2BB3A5", "#FF7A3D", "#7B5CFF"]
        b.append('<circle cx="%d" cy="%d" r="12" fill="%s" stroke="%s" stroke-width="3"/>' % (ex, y + 4, col, INK))
        b.append('<path d="M %d %d C %d %d %d %d %d %d Z" fill="#FF4D8D" stroke="%s" stroke-width="4"/>' % (ex - 34, y + 60, ex - 30, y + 20, ex + 30, y + 20, ex + 34, y + 60, INK))
        for i, c in enumerate(cols):
            b.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="9" stroke-linecap="round"/>' % (ex - 30 + i * 15, y + 62, ex - 30 + i * 15, y + 140, c))
    elif kind == "chandbali":
        b.append('<circle cx="%d" cy="%d" r="11" fill="%s" stroke="%s" stroke-width="3"/>' % (ex, y + 4, col, INK))
        b.append('<path d="M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="4"/>'
                 % (ex - 50, y + 40, ex - 50, y + 130, ex + 50, y + 130, ex + 50, y + 40, ex + 30, y + 90, ex - 30, y + 90, ex - 50, y + 40, col, INK))
        for k in range(7):
            a = math.pi * (0.1 + 0.8 * k / 6)
            b.append('<circle cx="%.1f" cy="%.1f" r="8" fill="%s" stroke="%s" stroke-width="2"/>' % (ex - math.cos(a) * 50, y + 40 + math.sin(a) * 92, extra, INK))
    elif kind == "jhumka":
        b.append('<circle cx="%d" cy="%d" r="13" fill="%s" stroke="%s" stroke-width="3"/>' % (ex, y + 4, extra, INK))
        b.append('<path d="M %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="4"/>' % (ex - 36, y + 90, ex - 32, y + 30, ex + 32, y + 30, ex + 36, y + 90, col, INK))
        for k in range(7):
            b.append('<circle cx="%d" cy="%d" r="7" fill="%s" stroke="%s" stroke-width="2"/>' % (ex - 33 + k * 11, y + 100, extra, INK))
    elif kind == "kundan":
        b.append('<circle cx="%d" cy="%d" r="18" fill="%s" stroke="%s" stroke-width="4"/><circle cx="%d" cy="%d" r="9" fill="#C0172F"/>' % (ex, y + 6, col, INK, ex, y + 6))
        b.append('<path d="M %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="4"/>' % (ex - 46, y + 120, ex - 42, y + 40, ex + 42, y + 40, ex + 46, y + 120, col, INK))
        b.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="#C0172F" stroke-width="8" fill="none"/>' % (ex - 30, y + 80, ex - 10, y + 60, ex + 10, y + 60, ex + 30, y + 80))
        for k in range(8):
            b.append('<circle cx="%d" cy="%d" r="7" fill="%s" stroke="%s" stroke-width="2"/>' % (ex - 42 + k * 12, y + 130, extra, INK))
    return "".join(b)


def earrings(b, kind, col="#D8B45A", extra="#F6F1E7", sc=1.25, only=None):
    out = []
    for sx in (-1, 1):
        if only and sx != only:
            continue
        ex, y = CX + sx * (b.R + 6), b.ear_y + 52
        out.append('<g transform="translate(%d %d) scale(%.2f) translate(%d %d)">%s</g>' % (ex, y, sc, -ex, -y, _earring(kind, ex, y, col, extra)))
    return "".join(out)


def necklace(b, kind, sc=1.15):
    """old-style necklaces drawn around a neck base at (1024, 905), placed on this body's neck base"""
    s = []
    if kind == "chain":
        s.append('<path d="M 950 930 C 970 1030 1078 1030 1098 930" stroke="#D8B45A" stroke-width="5" fill="none"/>')
    elif kind == "beads":
        cols = ["#FF4D8D", "#FFC93C", "#2BB3A5", "#FF7A3D", "#7B5CFF"]
        for k in range(15):
            t = k / 14
            s.append('<circle cx="%.1f" cy="%.1f" r="13" fill="%s" stroke="%s" stroke-width="3"/>' % (930 + 188 * t, 925 + math.sin(math.pi * t) * 100, cols[k % 5], INK))
    elif kind == "pearl_choker":
        for dy, n in ((0, 13), (26, 15)):
            for k in range(n):
                t = k / (n - 1)
                s.append('<circle cx="%.1f" cy="%.1f" r="11" fill="#F6F1E7" stroke="%s" stroke-width="2"/>' % (948 + 152 * t, 905 + dy + math.sin(math.pi * t) * 46, INK))
        s.append('<circle cx="1024" cy="995" r="22" fill="#D8B45A" stroke="%s" stroke-width="4"/><circle cx="1024" cy="995" r="10" fill="#1E1B1E"/>' % INK)
    elif kind == "polki":
        s.append('<path d="M 944 905 C 960 990 1088 990 1104 905 L 1112 935 C 1090 1040 958 1040 936 935 Z" fill="#E9D9A6" stroke="%s" stroke-width="4"/>' % INK)
        for k in range(9):
            t = k / 8
            x, y = 946 + 156 * t, 940 + math.sin(math.pi * t) * 62
            s.append('<circle cx="%.1f" cy="%.1f" r="12" fill="#FBF7EE" stroke="%s" stroke-width="2"/><circle cx="%.1f" cy="%.1f" r="7" fill="#F6F1E7" stroke="%s" stroke-width="2"/>' % (x, y, INK, x, y + 26, INK))
        for k in range(21):
            t = k / 20
            s.append('<circle cx="%.1f" cy="%.1f" r="7" fill="#F6F1E7" stroke="%s" stroke-width="1.5"/>' % (900 + 248 * t, 985 + math.sin(math.pi * t) * 170, INK))
    elif kind == "kundan":
        s.append('<path d="M 930 905 C 950 1010 1098 1010 1118 905 L 1130 945 C 1100 1080 948 1080 918 945 Z" fill="#D8A93B" stroke="%s" stroke-width="5"/>' % INK)
        for k in range(9):
            t = k / 8
            x, y = 932 + 184 * t, 950 + math.sin(math.pi * t) * 75
            s.append('<circle cx="%.1f" cy="%.1f" r="13" fill="%s" stroke="%s" stroke-width="2"/><circle cx="%.1f" cy="%.1f" r="7" fill="#F6F1E7" stroke="%s" stroke-width="2"/>'
                     % (x, y, "#C0172F" if k % 2 else "#2E8B57", INK, x, y + 30, INK))
        s.append('<path d="M 880 965 C 870 1220 960 1400 1024 1420 C 1088 1400 1178 1220 1168 965" stroke="#D8A93B" stroke-width="14" fill="none"/>')
        s.append('<path d="M 1024 1410 l -46 40 l 46 90 l 46 -90 Z" fill="#D8A93B" stroke="%s" stroke-width="5"/><circle cx="1024" cy="1465" r="20" fill="#C0172F" stroke="%s" stroke-width="3"/>' % (INK, INK))
    elif kind == "mala":                                  # groom's pearl kanthi mala
        for dy, n in ((0, 25), (50, 29), (100, 33)):
            for i in range(n):
                t = i / (n - 1)
                s.append('<circle cx="%.1f" cy="%.1f" r="10" fill="#F6F1E7" stroke="%s" stroke-width="2"/>' % (905 + 238 * t, 930 + dy + math.sin(math.pi * t) * (250 + dy), INK))
        s.append('<circle cx="1024" cy="1310" r="26" fill="#2E8B57" stroke="%s" stroke-width="4"/><circle cx="1024" cy="1310" r="34" fill="none" stroke="#D9B65C" stroke-width="8"/>' % INK)
    return '<g transform="translate(%d %d) scale(%.2f) translate(-1024 -905)">%s</g>' % (CX, b.nb - 5, sc, "".join(s)), ""


def maang_tikka(b, col="#D8B45A", gem="#F6F1E7", top=420, big=False):
    r = 30 if big else 22
    y1 = b.brow_y - 150
    return ('<path d="M %d %d L %d %d" stroke="%s" stroke-width="6"/>' % (CX, top, CX, y1, col)
            + "".join('<circle cx="%d" cy="%d" r="5" fill="%s"/>' % (CX, y, gem) for y in range(top + 10, y1, 20))
            + '<circle cx="%d" cy="%d" r="%d" fill="%s" stroke="%s" stroke-width="5"/><circle cx="%d" cy="%d" r="%d" fill="%s"/>'
            % (CX, y1 + r, r, col, INK, CX, y1 + r, r // 2, gem)
            + '<circle cx="%d" cy="%d" r="9" fill="%s" stroke="%s" stroke-width="2"/>' % (CX, y1 + 2 * r + 12, gem, INK))


def matha_patti(b, col="#D8B45A", gem="#C0172F", top=420):
    s = []
    for sx in (-1, 1):
        s.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="8" fill="none"/>' % (CX, top + 30, CX + sx * 150, top + 30, CX + sx * 260, top + 80, CX + sx * 300, top + 190, col))
        s.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="6" fill="none"/>' % (CX, top + 56, CX + sx * 140, top + 62, CX + sx * 245, top + 120, CX + sx * 282, top + 236, col))
        for t in (0.35, 0.65, 0.95):
            s.append('<circle cx="%.1f" cy="%.1f" r="10" fill="%s" stroke="%s" stroke-width="2"/>' % (CX + sx * (150 * t + 150 * t * t), top + 30 + 160 * t * t, gem, INK))
    return "".join(s) + maang_tikka(b, col, gem, top, big=True)


# ================================================================== HAIR
def _hair(b, back, fronts, back_extra="", front_extra="", defs=""):
    hl = '<g fill="none" stroke="%s" stroke-width="10" stroke-linecap="round" opacity="0.65">%s</g>'
    hb = outlined([path(back)], b.hair) + (hl % (b.hair_hi, back_extra) if back_extra else "")
    hf = outlined([path(d) for d in fronts], b.hair) + front_extra
    return {"hair_back": (hb, defs), "hair_front": (hf, defs)}


def _fringe(b, sx, tip_y=1170, tuck=False):
    """one half of a centre-parted fringe framing the face; tip_y = where the side lock ends"""
    T, R = b.T, b.R
    inner = R - 34 if not tuck else R - 20
    return side_path(sx, [("M", (6, T - 58)),
                          ("C", (200, T - 60), (R + 42, T + 40), (R + 58, b.Yw - 140)),
                          ("C", (R + 70, b.Yw + 20), (R + 44, tip_y - 120), (R - 6, tip_y)),
                          ("C", (inner + 2, tip_y - 80), (inner - 8, b.Yw + 120), (inner, b.Yw - 20)),
                          ("C", (R - 70, 620), (270, 540), (130, 505)),
                          ("C", (70, 486), (24, 458), (6, 432))])


def hair_long(b):
    back = sym_path(b.T - 102, [((280, b.T - 102), (b.R + 72, b.T + 20), (b.R + 80, b.Yw - 140)),
                                ((b.R + 92, 1000), (b.R + 96, 1300), (b.R + 86, 1580)),
                                ((b.R + 84, 1720), (b.R + 40, 1790), (b.R - 20, 1772)),
                                ((b.R - 70, 1758), (b.R - 110, 1712), (b.R - 160, 1745)),
                                ((b.R - 210, 1778), (b.R - 270, 1720), (b.R - 320, 1742)),
                                ((200, 1760), (60, 1720), (0, 1716))])
    fronts = [_fringe(b, -1), _fringe(b, 1)]
    shine = "".join('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="12" fill="none" stroke-linecap="round" opacity="0.55"/>'
                    % (CX + sx * 60, b.T - 20, CX + sx * 220, b.T - 10, CX + sx * 320, b.T + 80, CX + sx * 352, b.T + 200, b.hair_hi) for sx in (-1, 1))
    return _hair(b, back, fronts, back_extra='<path d="M %d 1100 C %d 1350 %d 1500 %d 1700"/><path d="M %d 1100 C %d 1350 %d 1500 %d 1700"/>'
                 % (CX - b.R - 50, CX - b.R - 56, CX - b.R - 40, CX - b.R - 60, CX + b.R + 50, CX + b.R + 56, CX + b.R + 40, CX + b.R + 60),
                 front_extra=shine)


def hair_pony(b, band_col="#B7A3D9"):
    back = sym_path(b.T - 80, [((260, b.T - 80), (b.R + 60, b.T + 20), (b.R + 62, b.Yw - 120)),
                               ((b.R + 66, b.Yw + 60), (b.R - 40, b.Yw + 160), (0, b.Yw + 170))])
    tail = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z"
            % (CX + 60, b.T - 70, CX + 300, b.T - 120, CX + b.R + 140, b.T + 40, CX + b.R + 150, b.Yw,
               CX + b.R + 170, b.Yw + 300, CX + b.R + 120, 1300, CX + b.R + 40, 1480,
               CX + b.R + 30, 1300, CX + b.R + 40, b.Yw + 260, CX + b.R - 10, b.Yw - 20,
               CX + b.R - 30, b.T + 150, CX + 200, b.T - 20, CX + 60, b.T - 70))
    fronts = [_fringe(b, -1, tip_y=900, tuck=True), _fringe(b, 1, tip_y=900, tuck=True)]
    band = ('<ellipse cx="%d" cy="%d" rx="78" ry="40" fill="%s" stroke="%s" stroke-width="6" transform="rotate(22 %d %d)"/>'
            '<path d="M %d %d q 18 -18 36 0 q 18 -18 36 0 q 18 -18 36 0" stroke="%s" stroke-width="4" fill="none" transform="rotate(22 %d %d)"/>'
            % (CX + 90, b.T - 70, band_col, INK, CX + 90, b.T - 70, CX + 36, b.T - 70, INK, CX + 90, b.T - 70))
    lay = _hair(b, back, fronts, front_extra=band)
    hb, d = lay["hair_back"]
    lay["hair_back"] = (outlined([path(tail)], b.hair) + '<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="10" fill="none" opacity="0.6"/>'
                        % (CX + b.R + 60, b.Yw - 100, CX + b.R + 100, b.Yw + 200, CX + b.R + 80, 1200, CX + b.R + 50, 1400, b.hair_hi) + hb, d)
    return lay


def hair_crown_braid(b, flower_cols=("#FF4D8D", "#FFC93C", "#2BB3A5", "#FFFFFF", "#FF7A3D")):
    lay = hair_long(b)
    braid = []
    for k in range(17):
        t = k / 16
        a = math.pi * (1 - t)
        x, y = CX + math.cos(a) * (b.R + 10), b.T + 150 - math.sin(a) * 210
        braid.append('<ellipse cx="%.1f" cy="%.1f" rx="38" ry="25" fill="%s" stroke="%s" stroke-width="5" transform="rotate(%.1f %.1f %.1f)"/>'
                     % (x, y, b.hair, b.hair_hi, 90 - math.degrees(a) + (25 if k % 2 else -25), x, y))
        if k % 2 == 0 and 0 < k < 16:
            braid.append(flower(x, y - 8, 34, flower_cols[(k // 2) % len(flower_cols)], "#FFC93C"))
    hf, d = lay["hair_front"]
    lay["hair_front"] = (hf + "".join(braid), d)
    return lay


def hair_bouffant(b, flower_col=None):
    dome = sym_path(b.T - 220, [((260, b.T - 220), (b.R + 70, b.T - 120), (b.R + 70, b.T + 120)),
                                ((b.R + 70, b.T + 220), (b.R + 20, b.T + 240), (b.R - 30, b.T + 220)),
                                ((200, b.T + 140), (90, b.T + 150), (0, b.T + 170))])
    fronts = [dome]
    for sx in (-1, 1):
        fronts.append(side_path(sx, [("M", (b.R - 40, b.T + 160)), ("C", (b.R + 60, b.T + 220), (b.R + 70, b.Yw + 100), (b.R + 40, 1130)),
                                     ("C", (b.R + 90, 1200), (b.R + 170, 1210), (b.R + 200, 1160)),
                                     ("C", (b.R + 150, 1290), (b.R + 30, 1300), (b.R - 30, 1220)),
                                     ("C", (b.R - 20, 1050), (b.R - 30, b.Yw), (b.R - 40, b.T + 260))]))
    sweep = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z" % (CX - b.R + 30, b.T + 250, CX - 200, b.T + 90, CX + 120, b.T + 60, CX + b.R - 20, b.T + 190,
                                                                    CX + 160, b.T + 160, CX - 120, b.T + 190, CX - b.R + 30, b.T + 250))
    back = sym_path(b.T - 200, [((300, b.T - 200), (b.R + 90, b.T - 60), (b.R + 90, b.Yw)),
                                ((b.R + 100, 1100), (b.R + 120, 1250), (b.R + 60, 1260)),
                                ((200, 1270), (80, 1240), (0, 1240))])
    shine = '<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="14" fill="none" stroke-linecap="round" opacity="0.6"/>' % (
        CX - 220, b.T - 60, CX - 100, b.T - 180, CX + 120, b.T - 180, CX + 240, b.T - 70, b.hair_hi)
    lay = _hair(b, back, fronts, front_extra=outlined([path(sweep)], b.hair) + shine)
    if flower_col:
        hf, d = lay["hair_front"]
        lay["hair_front"] = (hf + flower(CX + 260, b.T + 40, 70, flower_col, "#D8B65A", 6), d)
    return lay


def _gajra(cx, cy, rx, ry, n, a0, a1, r=17):
    s = []
    for k in range(n):
        a = math.radians(a0 + (a1 - a0) * k / max(1, n - 1))
        x, y = cx + math.cos(a) * rx, cy + math.sin(a) * ry
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="#FFFDF6" stroke="%s" stroke-width="3"/><circle cx="%.1f" cy="%.1f" r="6" fill="#E9F2D8"/>' % (x, y, r, INK, x, y))
    return "".join(s)


def hair_bun(b, gajra=True, bridal=False, tendrils=True, pins="#D8A93B"):
    fronts = [_fringe(b, -1, tip_y=880, tuck=True), _fringe(b, 1, tip_y=880, tuck=True)]
    rx, ry = (360, 200) if bridal else (310, 170)
    by = b.C - 50
    back = sym_path(b.T - 70, [((250, b.T - 70), (b.R + 50, b.T + 30), (b.R + 52, b.Yw - 60)),
                               ((b.R + 56, b.Yw + 120), (b.R - 20, b.C - 180), (rx - 40, by - ry + 40)),
                               ((rx + 30, by - ry + 80), (rx + 30, by + ry - 40), (rx - 60, by + ry - 10)),
                               ((rx - 140, by + ry + 20), (120, by + ry + 30), (0, by + ry + 30))])
    extra = ""
    if tendrils:
        for sx in (-1, 1):
            extra += '<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="12" fill="none" stroke-linecap="round"/>' % (
                CX + sx * (b.R - 20), b.Yw - 160, CX + sx * (b.R + 10), b.Yw, CX + sx * (b.R - 16), b.Yw + 140, CX + sx * (b.R + 8), b.Yw + 260, b.hair)
    lay = _hair(b, back, fronts, back_extra='<path d="M %d %d C %d %d %d %d %d %d"/>' % (CX - rx + 60, by + 40, CX - 100, by + ry, CX + 100, by + ry, CX + rx - 60, by + 40),
                front_extra=extra)
    hb, d = lay["hair_back"]
    if gajra:
        hb += _gajra(CX, by, rx - 10, ry - 10, 21, 150, 390)
        if bridal:
            hb += _gajra(CX, by, rx - 50, ry - 40, 17, 160, 380)
        hb += _gajra(CX + rx - 40, by + 260, 22, 260, 8, 70, 110, r=15)            # string down one side
    if bridal:
        hb += "".join('<circle cx="%d" cy="%d" r="12" fill="%s" stroke="%s" stroke-width="3"/>' % (CX + sx * (rx - 30), by - 60 + k * 70, pins, INK) for sx in (-1, 1) for k in range(2))
    lay["hair_back"] = (hb, d)
    return lay


def hair_bob(b):
    back = sym_path(b.T - 90, [((270, b.T - 90), (b.R + 70, b.T + 20), (b.R + 76, b.Yw - 100)),
                               ((b.R + 84, 1000), (b.R + 70, 1180), (b.R + 30, 1220)),
                               ((250, 1240), (100, 1230), (0, 1230))])
    bangs = sym_path(b.T - 70, [((240, b.T - 70), (b.R + 46, b.T + 10), (b.R + 56, b.Yw - 140)),
                                ((b.R + 66, b.Yw + 80), (b.R + 50, 1120), (b.R + 6, 1200)),
                                ((b.R - 30, 1100), (b.R - 30, b.Yw), (b.R - 60, 600)),
                                ((200, 580), (80, 600), (0, 590))])
    return _hair(b, back, [bangs])


def hair_short_m(b, style="short"):
    """men: short textured quiff (short), golden-era pompadour (pomp), polished side part (neat)"""
    R, T = b.R, b.T
    lift = {"short": 0, "pomp": -110, "neat": 30}[style]
    front = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d L %d %d "
             "C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z"
             % (CX - R - 12, 790, CX - R - 34, 540, CX - R + 10, T - 30 + lift * 0.3, CX - 200, T - 80 + lift * 0.6,
                CX - 40, T - 150 + lift, CX + 180, T - 150 + lift, CX + 300, T - 60 + lift * 0.7,
                CX + R + 30, T + 10, CX + R + 34, 540, CX + R + 12, 790,
                CX + R - 16, 790,
                CX + R - 20, 640, CX + R - 40, 560, CX + R - 110, 530,
                CX + 220, 540, CX + 130, 480 + (30 if style == "neat" else 0), CX + 40, 500,
                CX - 60, 510, CX - 160, 520, CX - R + 100, 525,
                CX - R + 40, 550, CX - R + 20, 640, CX - R + 16, 790))
    back = sym_path(T - 90 + lift * 0.4, [((280, T - 90 + lift * 0.4), (R + 50, T + 10), (R + 44, b.Yw)),
                                          ((R + 40, b.Yw + 140), (R - 60, b.ear_y + 120), (0, b.ear_y + 110))])
    strokes = {"short": "M %d %d C %d %d %d %d %d %d M %d %d C %d %d %d %d %d %d" % (CX - 220, T + 40, CX - 100, T - 80, CX + 80, T - 100, CX + 230, T - 20,
                                                                                  CX - 160, T + 110, CX - 40, T + 10, CX + 120, T, CX + 260, T + 60),
               "pomp": "M %d %d C %d %d %d %d %d %d M %d %d C %d %d %d %d %d %d" % (CX - 240, T - 20, CX - 120, T - 200, CX + 100, T - 230, CX + 260, T - 120,
                                                                                 CX - 180, T + 60, CX - 60, T - 100, CX + 120, T - 120, CX + 280, T - 30),
               "neat": "M %d %d L %d %d M %d %d C %d %d %d %d %d %d" % (CX - 150, T - 20, CX - 130, T + 130, CX - 110, T - 10, CX, T - 40, CX + 160, T - 20, CX + 290, T + 60)}[style]
    shine = ('<path d="%s" stroke="%s" stroke-width="12" fill="none" stroke-linecap="round" opacity="0.6"/>' % (strokes, b.hair_hi))
    return _hair(b, back, [front], front_extra=shine)


def moustache(b, col):
    y = b.mouth_y - 46
    return ('<path d="M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z" fill="%s" opacity="0.92"/>'
            % (CX - 78, y + 18, CX - 50, y - 10, CX - 16, y - 8, CX, y + 2, CX + 16, y - 8, CX + 50, y - 10, CX + 78, y + 18,
               CX + 44, y + 6, CX + 16, y + 10, CX, y + 14, CX - 16, y + 10, CX - 44, y + 6, CX - 78, y + 18, col))


def beard(b, col, full=False):
    """trimmed beard: a band along the jaw that thickens into the chin, a small soul patch, light stubble"""
    R, C, Y, my = b.R, b.C, b.Yw, b.mouth_y
    d = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d "
         "L %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z"
         % (CX - R - 4, Y + 110, CX - R + 6, C - 60, CX - 230, C + 30, CX, C + 32,
            CX + 230, C + 30, CX + R - 6, C - 60, CX + R + 4, Y + 110,
            CX + R - 44, Y + 130,
            CX + R - 54, C - 130, CX + 220, C - 40, CX + 90, C - 46,
            CX + 60, my + 70, CX + 30, my + 56, CX, my + 58,
            CX - 30, my + 56, CX - 60, my + 70, CX - 90, C - 46,
            CX - 220, C - 40, CX - R + 54, C - 130, CX - R + 44, Y + 130))
    defs = []
    dots = clip([path(d)], sequins((CX - R, Y + 100, CX + R, C + 40), 260, [darker(col, 0.25)], 9, 2, 3.5, 0.5), defs)
    soul = '<path d="M %d %d L %d %d L %d %d Z" fill="%s" opacity="0.85"/>' % (CX - 14, my + 30, CX + 14, my + 30, CX, my + 56, col)
    return ('<defs>%s</defs><path d="%s" fill="%s" opacity="%.2f"/>' % ("".join(defs), d, col, 0.9 if full else 0.72)) + dots + soul


def hair_wavy_m(b, style="wavy"):
    """men: thick, wavy, voluminous hair swept up and to his left (viewer right), short full sides,
    open forehead, a couple of loose flicks. style: wavy (everyday), retro (taller E3 quiff), groom (smoothed E5)"""
    R, T = b.R, b.T
    up = {"wavy": 0, "retro": -60, "groom": 30}[style]
    top = T - 175 + up
    # outer silhouette: left sideburn -> left side -> scalloped wavy top (lobes) -> flicks on the right -> right sideburn,
    # then the hairline back across the forehead
    front = ("M %d %d C %d %d %d %d %d %d "                          # left side up
             "C %d %d %d %d %d %d C %d %d %d %d %d %d "              # lobe 1, lobe 2
             "C %d %d %d %d %d %d "                                  # lobe 3 (crest)
             "C %d %d %d %d %d %d "                                  # flick out on the right
             "C %d %d %d %d %d %d L %d %d "                          # right side down
             "C %d %d %d %d %d %d C %d %d %d %d %d %d "              # right temple -> swept forelock
             "C %d %d %d %d %d %d C %d %d %d %d %d %d Z"             # hairline -> left temple -> sideburn
             % (CX - R - 8, 800, CX - R - 40, 640, CX - R - 30, T + 60, CX - R + 40, T - 20,
                CX - R + 60, top + 60, CX - 260, top - 10, CX - 170, top + 30,
                CX - 130, top - 40, CX - 20, top - 50, CX + 20, top + 20,
                CX + 60, top - 40, CX + 190, top - 30, CX + 210, top + 40,
                CX + 280, top + 10, CX + 380, top + 70, CX + R + 70, T + 40,
                CX + R + 30, T + 90, CX + R + 40, 600, CX + R + 6, 800,
                CX + R - 22, 800,
                CX + R - 26, 680, CX + R - 46, 590, CX + R - 90, 560,
                CX + 230, 600, CX + 150, 470 + up * 0.3, CX + 40, 500,
                CX - 80, 470 + up * 0.3, CX - 220, 520, CX - R + 70, 545,
                CX - R + 30, 570, CX - R + 18, 660, CX - R + 14, 800))
    back = sym_path(top + 40, [((290, top + 40), (R + 60, T + 10), (R + 46, b.Yw)),
                               ((R + 42, b.Yw + 140), (R - 60, b.ear_y + 120), (0, b.ear_y + 110))])
    hi, dk = b.hair_hi, darker(b.hair, 0.35)
    waves = ("M %d %d C %d %d %d %d %d %d "                         # sweeping wave strands (left part -> right)
             "M %d %d C %d %d %d %d %d %d "
             "M %d %d C %d %d %d %d %d %d "
             "M %d %d C %d %d %d %d %d %d"
             % (CX - 250, T + 60, CX - 190, top + 40, CX - 60, top + 20, CX + 10, top + 90,
                CX - 120, T + 90, CX - 40, top + 70, CX + 110, top + 30, CX + 190, top + 100,
                CX + 30, T + 110, CX + 100, top + 120, CX + 240, top + 70, CX + 320, T + 20,
                CX - 300, T + 150, CX - 230, T + 30, CX - 150, T + 10, CX - 90, T + 120))
    dark = ("M %d %d C %d %d %d %d %d %d M %d %d C %d %d %d %d %d %d M %d %d Q %d %d %d %d"
            % (CX - 200, T + 130, CX - 120, T + 20, CX - 20, T + 10, CX + 60, T + 120,
               CX + 80, T + 140, CX + 160, T + 60, CX + 260, T + 60, CX + 330, T + 140,
               CX - R + 40, 560, CX - R + 10, 700, CX - R + 22, 790))
    flicks = ('<path d="M %d %d q 40 -26 76 -8 q -36 2 -56 28 Z" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>'
              '<path d="M %d %d q 40 50 10 110 q 0 -50 -40 -80 Z" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>'
              % (CX + 250, top + 40, b.hair, INK, LW - 2, CX + 150, 480 + up * 0.3, b.hair, INK, LW - 2))
    extra = (flicks + '<path d="%s" stroke="%s" stroke-width="11" fill="none" stroke-linecap="round" opacity="0.55"/>' % (waves, hi)
             + '<path d="%s" stroke="%s" stroke-width="8" fill="none" stroke-linecap="round" opacity="0.6"/>' % (dark, dk))
    return _hair(b, back, [front], front_extra=extra)


def beard_full(b, col):
    """short full beard: dense on the jaw and chin, joining the moustache at the mouth corners,
    stubble fading up the cheeks"""
    R, C, Y, my = b.R, b.C, b.Yw, b.mouth_y
    d = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d "
         "L %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z"
         % (CX - R - 4, Y + 40, CX - R + 8, C - 40, CX - 230, C + 36, CX, C + 38,
            CX + 230, C + 36, CX + R - 8, C - 40, CX + R + 4, Y + 40,
            CX + R - 40, Y + 70,
            CX + R - 80, my + 30, CX + 170, my + 40, CX + 92, my + 30,
            CX + 64, my + 64, CX + 30, my + 50, CX, my + 52,
            CX - 30, my + 50, CX - 64, my + 64, CX - 92, my + 30,
            CX - 170, my + 40, CX - R + 80, my + 30, CX - R + 40, Y + 70))
    defs = []
    dots = clip([path(d)], sequins((CX - R, Y, CX + R, C + 40), 420, [darker(col, 0.3), lighter(col, 0.1)], 11, 2, 4, 0.55), defs)
    stub = clip(['<path d="%s"/>' % b.face_d()], sequins((CX - R + 20, Y - 10, CX + R - 20, my + 60), 220, [col], 12, 1.5, 3, 0.22), defs)   # cheek stubble
    soul = '<path d="M %d %d Q %d %d %d %d Q %d %d %d %d Z" fill="%s" opacity="0.9"/>' % (CX - 22, my + 30, CX, my + 24, CX + 22, my + 30, CX + 6, my + 62, CX - 6, my + 62, col)
    grad = uid("bg")
    defs.append('<linearGradient id="%s" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s" stop-opacity="0.25"/>'
                '<stop offset="0.5" stop-color="%s" stop-opacity="0.5"/><stop offset="1" stop-color="%s" stop-opacity="0.66"/></linearGradient>' % (grad, col, col, col))
    return ('<defs>%s</defs>%s<path d="%s" fill="url(#%s)"/>' % ("".join(defs), stub, d, grad)) + dots + soul


def safa(b, main, border, accent):
    """baraat safa (turban) with a jewelled brooch - no feather"""
    R, T = b.R, b.T
    defs = []
    dome = sym_path(T - 210, [((300, T - 210), (R + 70, T - 120), (R + 64, T + 110)),
                              ((R + 58, T + 200), (R + 30, 540), (R + 10, 560)),
                              ((250, 500), (120, 486), (0, 486))])
    folds = "".join('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="12" fill="none" opacity="0.6"/>'
                    % (CX - R - 20, 520 - k * 60, CX - 200, 380 - k * 70, CX + 160, 300 - k * 70, CX + R + 40, 400 - k * 64, accent) for k in range(6))
    front = (outlined([path(dome)], main)
             + clip([path(dome)], folds + '<path d="M %d 540 C %d 470 %d 470 %d 540" stroke="%s" stroke-width="40" fill="none"/>' % (CX - R - 40, CX - 200, CX + 200, CX + R + 40, border)
                    + sequins((CX - R - 60, T - 220, CX + R + 60, 560), 200, [border, "#ffffff"], 81, 3, 7, 0.8), defs)
             + '<g transform="translate(%d %d)"><path d="M 0 -76 L 28 0 L 0 64 L -28 0 Z" fill="%s" stroke="%s" stroke-width="5"/>'
               '<circle cx="0" cy="0" r="26" fill="#F6F1E7" stroke="%s" stroke-width="5"/><circle cx="0" cy="0" r="12" fill="#2E8B57"/>'
               '%s</g>' % (CX - 120, T + 40, border, INK, INK, "".join('<circle cx="%d" cy="%d" r="9" fill="#F6F1E7" stroke="%s" stroke-width="2"/>' % (x, 84 + i * 20, INK) for i, x in enumerate((-10, 8, -5)))))
    side = "".join(outlined([path(side_path(sx, [("M", (R - 4, 520)), ("C", (R + 20, 600), (R + 10, 700), (R + 6, 790)), ("L", (R - 16, 790)), ("C", (R - 20, 700), (R - 24, 600), (R - 30, 540))]))], "#3d3431", lw=4) for sx in (-1, 1))
    tail = "M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z" % (CX + 200, T, CX + R + 140, T + 200, CX + R + 170, 1100, CX + R + 150, 1700,
                                                                          CX + R + 10, 1720, CX + R + 30, 1100, CX + R - 20, T + 300, CX + 120, T + 40)
    back = sym_path(T - 100, [((280, T - 100), (R + 50, T + 10), (R + 44, b.Yw)), ((R + 40, b.Yw + 140), (R - 60, b.ear_y + 120), (0, b.ear_y + 110))])
    hb = outlined([path(tail)], main) + '<path d="M %d %d L %d %d" stroke="%s" stroke-width="34"/>' % (CX + R + 10, 1690, CX + R + 150, 1680, border) + outlined([path(back)], b.hair)
    return {"hair_front": (side + front, "".join(defs)), "hair_back": (hb, "")}


# ================================================================== men's tailoring
def jacket_layer(b, fill, hem=None, lapel=None, lapel_kind="notch", shirt="#FBFAF6", neckwear=None, pattern="", pocket_sq=None,
                 buttons=2, button_col=None):
    defs = []
    hem = hem or b.waist_y + 260
    Jp = [path(b.torso_d(hem, flare=34))]
    nb = b.nb
    out = [outlined([path(b.torso_d())], b.skin)]
    out.append(outlined(Jp, fill) + (clip(Jp, pattern, defs) if pattern else ""))
    vb = nb + 330                                                    # where the lapels meet (button)
    out.append(clip(Jp, '<path d="M %d %d L %d %d M %d %d L %d %d" stroke="#000" stroke-width="34" opacity="0.07"/>' % (CX - 20, vb, CX - 40, hem, CX + 20, vb, CX + 40, hem), defs))
    out.append('<path d="M %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="6"/>' % (CX - 82, nb - 10, CX, vb, CX + 82, nb - 10, shirt, INK))
    out.append('<path d="M %d %d L %d %d M %d %d L %d %d" stroke="%s" stroke-width="7"/>' % (CX, vb, CX - 26, hem, CX, vb, CX + 26, hem, INK))
    out.append('<path d="M %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - 26, hem, CX + 26, hem, CX, vb + 140, fill, INK))
    out.append('<path d="M %d %d L %d %d L %d %d Z M %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>'
               % (CX - 80, nb - 14, CX - 34, nb + 70, CX - 4, nb + 14, CX + 80, nb - 14, CX + 34, nb + 70, CX + 4, nb + 14, shirt, INK))
    lap = lapel or fill
    w = {"notch": (70, 130, 40), "peak": (90, 120, 60), "wide": (120, 170, 40)}[lapel_kind]
    for sx in (-1, 1):
        L = ("M %d %d L %d %d L %d %d L %d %d L %d %d L %d %d L %d %d Z"
             % (CX + sx * 84, nb - 12, CX + sx * (84 + w[0]), nb + 50, CX + sx * (84 + w[0] - 4), nb + w[1], CX + sx * (84 + w[0] + w[2] - 30), nb + w[1] + 20,
                CX + sx * 18, vb, CX + sx * 4, vb, CX + sx * 60, nb + 80))
        out.append('<path d="%s" fill="%s" stroke="%s" stroke-width="6" stroke-linejoin="round"/>' % (L, lap, INK))
    if neckwear == "bow":
        out.append('<path d="M %d %d L %d %d L %d %d Z M %d %d L %d %d L %d %d Z" fill="#141214" stroke="%s" stroke-width="5"/>'
                   '<rect x="%d" y="%d" width="28" height="30" rx="7" fill="#141214" stroke="%s" stroke-width="4"/>'
                   % (CX, nb + 40, CX - 64, nb + 10, CX - 64, nb + 74, CX, nb + 40, CX + 64, nb + 10, CX + 64, nb + 74, INK, CX - 14, nb + 25, INK))
        out.append("".join('<circle cx="%d" cy="%d" r="8" fill="#141214"/>' % (CX, y) for y in (nb + 150, nb + 230)))
    elif neckwear and neckwear.startswith("#"):
        out.append('<path d="M %d %d L %d %d L %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="5"/>'
                   % (CX - 22, nb + 30, CX + 22, nb + 30, CX + 36, vb - 20, CX, vb + 30, CX - 36, vb - 20, neckwear, INK))
    else:
        out.append('<path d="M %d %d L %d %d L %d %d" fill="%s"/>' % (CX - 34, nb + 70, CX, nb + 130, CX + 34, nb + 70, b.skin))
    for i in range(buttons):
        out.append('<circle cx="%d" cy="%d" r="13" fill="%s" stroke="%s" stroke-width="3"/>' % (CX + 26, vb + 40 + i * 120, button_col or "#2a2324", INK))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="7"/>' % (CX + 120, nb + 230, CX + 230, nb + 220, INK))
    if pocket_sq:
        out.append('<path d="M %d %d L %d %d L %d %d L %d %d L %d %d Z" fill="%s" stroke="%s" stroke-width="4"/>'
                   % (CX + 136, nb + 230, CX + 154, nb + 184, CX + 176, nb + 214, CX + 198, nb + 180, CX + 216, nb + 226, pocket_sq, INK))
    out.append('<path d="M %d %d L %d %d M %d %d L %d %d" stroke="%s" stroke-width="7"/>' % (CX - 250, hem - 160, CX - 110, hem - 154, CX + 110, hem - 154, CX + 250, hem - 160, INK))
    return "".join(out), "".join(defs)


def bandhgala_layer(b, fill, trim, buttons_col, hem=None, pattern=""):
    defs = []
    hem = hem or b.waist_y + 300
    Jp = [path(b.torso_d(hem, flare=40))]
    nb = b.nb
    out = [outlined([path(b.torso_d())], b.skin), outlined(Jp, fill), clip(Jp, pattern, defs) if pattern else ""]
    out.append('<path d="M %d %d L %d %d L %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="6"/>'
               % (CX - 86, nb - 60, CX + 86, nb - 60, CX + 92, nb + 20, CX + 40, nb + 34, CX - 40, nb + 34, CX - 92, nb + 20, fill, INK))
    out.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="10" fill="none"/>' % (CX - 92, nb + 20, CX - 40, nb + 34, CX + 40, nb + 34, CX + 92, nb + 20, trim))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="7"/>' % (CX + 20, nb + 30, CX + 20, hem, INK))
    for i in range(6):
        y = nb + 90 + i * 120
        out.append('<circle cx="%d" cy="%d" r="15" fill="%s" stroke="%s" stroke-width="3"/><circle cx="%d" cy="%d" r="5" fill="#fff" opacity="0.7"/>' % (CX + 20, y, buttons_col, INK, CX + 16, y - 5))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="7"/>' % (CX + 120, nb + 240, CX + 230, nb + 230, trim))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="14"/>' % (CX - b.waist_x - 60, hem - 12, CX + b.waist_x + 60, hem - 12, trim))
    return "".join(out), "".join(defs)


def kurta_hem(b, fill, length=780, flowers=None, border=None, seed=1):
    """long kurta / anarkali skirt part (drawn in the 'skirt' slot, hangs from the waist)"""
    defs = []
    wy = b.waist_y - 40
    th = b.waist_x + 26
    d = "M %d %d C %d %d %d %d %d %d Q %d %d %d %d C %d %d %d %d %d %d Z" % (
        CX - th, wy, CX - th - 30, wy + 200, CX - th - 110, wy + length - 200, CX - th - 140, wy + length,
        CX, wy + length + 40, CX + th + 140, wy + length, CX + th + 110, wy + length - 200, CX + th + 30, wy + 200, CX + th, wy)
    out = [outlined([path(d)], fill)]
    if flowers:
        out.append(clip([path(d)], scatter((CX - th - 150, wy, CX + th + 150, wy + length + 40), 26,
                                           lambda x, y, r: flower(x, y, r.uniform(26, 42), r.choice(flowers), "#FFC93C", 5, r.uniform(0, 6)), seed), defs))
    if border:
        out.append(clip([path(d)], '<rect x="%d" y="%d" width="%d" height="120" fill="%s" stroke="%s" stroke-width="5"/>' % (CX - th - 200, wy + length - 60, 2 * th + 400, border, INK), defs))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="4" opacity="0.35"/>' % (CX, wy + 300, CX, wy + length + 30, INK))
    return "".join(out), "".join(defs)


def santa_hat(b, lean=1):
    """a red Santa hat with a white fur band and a pompom, the tip flopping to one side (festive looks only)"""
    T, R = b.T, b.R
    sx = lean
    cone = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d L %d %d Z"
            % (CX - R * 0.92, T + 150, CX - R * 0.6, T - 300, CX + sx * R * 0.2, T - 360, CX + sx * R * 0.9, T - 190,
               CX + sx * R * 1.15, T - 90, CX + sx * R * 1.12, T + 40, CX + sx * R * 1.05, T + 70, CX + R * 0.92, T + 150))
    out = ['<path d="%s" fill="#D7263D" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (cone, INK, LW),
           '<path d="M %d %d C %d %d %d %d %d %d" stroke="#A81B2E" stroke-width="22" fill="none" opacity="0.6"/>'
           % (CX - R * 0.3, T + 60, CX - R * 0.1, T - 200, CX + sx * R * 0.4, T - 260, CX + sx * R * 0.85, T - 160)]
    bumps = "".join('<circle cx="%.1f" cy="%.1f" r="%d" fill="#FFFFFF" stroke="%s" stroke-width="5"/>'
                    % (CX + (i - 7) * R * 0.135, T + 150 + 14 * math.sin(i * 1.9), 66 if i % 2 else 60, INK) for i in range(15))
    out.append(bumps)
    out.append('<path d="M %d %d C %d %d %d %d %d %d" stroke="#FFFFFF" stroke-width="110" fill="none" stroke-linecap="round"/>'
               % (CX - R * 0.9, T + 150, CX - R * 0.3, T + 120, CX + R * 0.3, T + 120, CX + R * 0.9, T + 150))
    px, py = CX + sx * R * 1.08, T + 70
    out.append('<circle cx="%d" cy="%d" r="72" fill="#FFFFFF" stroke="%s" stroke-width="6"/>' % (px, py, INK))
    out.append('<circle cx="%d" cy="%d" r="22" fill="#EEF2F7"/>' % (px - 20, py - 18))
    return "".join(out)


def beanie(b, col="#2E6B8A", band="#F4F1EC", pom="#F4F1EC"):
    """a knitted winter beanie over the hair: ribbed band, knit lines, a pompom (winter / trek looks)"""
    T, R = b.T, b.R
    cap = ("M %d %d C %d %d %d %d %d %d C %d %d %d %d %d %d Z"
           % (CX - R * 0.98, T + 210, CX - R * 1.0, T - 170, CX - R * 0.3, T - 250, CX, T - 250,
              CX + R * 0.3, T - 250, CX + R * 1.0, T - 170, CX + R * 0.98, T + 210))
    out = ['<path d="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>' % (cap, col, INK, LW)]
    for k in range(-5, 6):
        x = CX + k * R * 0.17
        if abs(k) > 3:
            continue
        out.append('<path d="M %.1f %d Q %.1f %d %.1f %d" stroke="%s" stroke-width="10" fill="none" opacity="0.5"/>'
                   % (x, T + 120, x * 0.98 + CX * 0.02, T - 40, x * 0.92 + CX * 0.08, T - 150, darker(col, 0.25)))
    out.append('<path d="M %d %d C %d %d %d %d %d %d L %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="%d"/>'
               % (CX - R * 1.02, T + 120, CX - R * 0.4, T + 80, CX + R * 0.4, T + 80, CX + R * 1.02, T + 120,
                  CX + R * 1.0, T + 250, CX + R * 0.4, T + 215, CX - R * 0.4, T + 215, CX - R * 1.0, T + 250, band, INK, LW))
    for k in range(-9, 10):
        x = CX + k * R * 0.105
        out.append('<path d="M %.1f %d L %.1f %d" stroke="%s" stroke-width="8" opacity="0.35"/>' % (x, T + 120, x, T + 225, darker(band, 0.3)))
    out.append('<circle cx="%d" cy="%d" r="95" fill="%s" stroke="%s" stroke-width="7"/>' % (CX, T - 290, pom, INK))
    return "".join(out)


def sun_hat(b, col="#E8CFA0", ribbon="#E8467C"):
    """a wide-brim straw sun hat with a ribbon (beach look)"""
    T, R = b.T, b.R
    out = ['<ellipse cx="%d" cy="%d" rx="%d" ry="%d" fill="%s" stroke="%s" stroke-width="%d"/>' % (CX, T + 40, R * 1.65, 150, col, INK, LW),
           '<path d="M %d %d C %d %d %d %d %d %d Z" fill="%s" stroke="%s" stroke-width="%d"/>'
           % (CX - R * 0.85, T + 40, CX - R * 0.8, T - 330, CX + R * 0.8, T - 330, CX + R * 0.85, T + 40, col, INK, LW),
           '<path d="M %d %d C %d %d %d %d %d %d" stroke="%s" stroke-width="70" fill="none"/>'
           % (CX - R * 0.84, T - 20, CX - R * 0.3, T - 70, CX + R * 0.3, T - 70, CX + R * 0.84, T - 20, ribbon)]
    for k in range(10):
        a = k * math.pi / 5
        out.append('<path d="M %.1f %.1f L %.1f %.1f" stroke="%s" stroke-width="6" opacity="0.35"/>'
                   % (CX + math.cos(a) * R * 0.95, T + 40 + math.sin(a) * 90, CX + math.cos(a) * R * 1.55, T + 40 + math.sin(a) * 140, darker(col, 0.3)))
    return "".join(out)


def lanyard(b, col="#2E6B8A"):
    """an office ID card on a lanyard"""
    nb = b.nb
    return ('<path d="M %d %d L %d %d L %d %d" stroke="%s" stroke-width="22" fill="none" stroke-linejoin="round"/>'
            % (CX - 150, nb + 20, CX, nb + 420, CX + 150, nb + 20, col)
            + '<rect x="%d" y="%d" width="170" height="230" rx="18" fill="#FFFFFF" stroke="%s" stroke-width="7"/>' % (CX - 85, nb + 400, INK)
            + '<rect x="%d" y="%d" width="120" height="70" rx="10" fill="%s"/>' % (CX - 60, nb + 430, col)
            + '<path d="M %d %d L %d %d M %d %d L %d %d" stroke="#9AA0AA" stroke-width="10"/>' % (CX - 60, nb + 540, CX + 60, nb + 540, CX - 60, nb + 575, CX + 30, nb + 575))


def santa_hat_mirrored(b):
    """the same hat with the tip flopping to the other side (the art is mirrored, the face is not touched)"""
    return '<g transform="translate(%d 0) scale(-1 1)">%s</g>' % (2 * CX, santa_hat(b, lean=1))


def splats(box, n, seed, cols=("#FF3E8A", "#FFD23F", "#2EC4B6", "#3A86FF", "#8338EC", "#FB5607"), rmin=20, rmax=70, op=0.85):
    """Holi colour: soft powder splats (a blob + droplets) scattered in a box"""
    import random as _r
    rnd = _r.Random(seed)
    x0, y0, x1, y1 = box
    out = []
    for i in range(n):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(rmin, rmax)
        c = rnd.choice(cols)
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, r, c, op))
        for k in range(4):
            a = rnd.uniform(0, 6.28)
            d = r * rnd.uniform(1.1, 1.8)
            out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>' % (x + math.cos(a) * d, y + math.sin(a) * d, r * rnd.uniform(0.15, 0.35), c, op))
    return "".join(out)


def kurta_piece(b, fill, length=760, pattern="", border=None, slit=True):
    """the kurta below the waist (skirt slot), with an optional clipped pattern (splats, butis) and a hem border"""
    defs = []
    wy = b.waist_y - 40
    th = b.waist_x + 26
    d = "M %d %d C %d %d %d %d %d %d Q %d %d %d %d C %d %d %d %d %d %d Z" % (
        CX - th, wy, CX - th - 30, wy + 200, CX - th - 110, wy + length - 200, CX - th - 140, wy + length,
        CX, wy + length + 40, CX + th + 140, wy + length, CX + th + 110, wy + length - 200, CX + th + 30, wy + 200, CX + th, wy)
    out = [outlined([path(d)], fill)]
    if pattern:
        out.append(clip([path(d)], pattern, defs))
    if border:
        out.append(clip([path(d)], '<rect x="%d" y="%d" width="%d" height="110" fill="%s" stroke="%s" stroke-width="5"/>'
                        % (CX - th - 200, wy + length - 60, 2 * th + 400, border, INK), defs))
    if slit:
        for sx in (-1, 1):
            out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="5" opacity="0.6"/>' % (CX + sx * (th + 120), wy + length - 260, CX + sx * (th + 138), wy + length - 10, INK))
    out.append('<path d="M %d %d L %d %d" stroke="%s" stroke-width="4" opacity="0.3"/>' % (CX, wy + 300, CX, wy + length + 30, INK))
    return "".join(out), "".join(defs)


def face_colour(b, seed=3):
    """gulal smudges on the cheeks and forehead (Holi look; drawn in the jewellery_head slot, the face itself is untouched)"""
    import random as _r
    rnd = _r.Random(seed)
    out = []
    for (x, y, c) in ((CX - 220, b.mouth_y - 90, "#FF3E8A"), (CX + 230, b.mouth_y - 80, "#2EC4B6"), (CX - 90, b.T + 230, "#FFD23F")):
        for k in range(5):
            out.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.55"/>'
                       % (x + rnd.uniform(-30, 30), y + rnd.uniform(-20, 20), rnd.uniform(26, 50), rnd.uniform(14, 26), c))
    return "".join(out)


# ================================================================== compose (crowd / previews)
Z = ["hair_back", "thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l", "pelvis", "skirt", "torso", "jewellery_neck",
     "dupatta", "head", "eyes", "brows", "mouth", "blush", "hair_front", "jewellery_head", "upper_arm_r", "forearm_r", "hand_r",
     "upper_arm_l", "forearm_l", "hand_l"]


def compose(layers, hide=()):
    body, defs = [], []
    for z in Z:
        if z in layers and z not in hide:
            b_, d_ = layers[z]
            body.append(b_)
            defs.append(d_)
    return render("".join(body), "".join(defs))
