"""Character kit, built to the owner's character sheet of 26 Dec 2026 (reference/couple.png, "replicate same to same"):
Indian 2D cartoon, ~6 heads tall, thin outlines tinted by the colour they surround (navy on blue, brown on skin),
sharp cel-shade folds. Everything that is hard to write by hand (hair, sneakers, relaxed hands) is traced from the sheet
(trace.py -> traced.json); the rest is drawn in SHEET PIXELS (Body.q / Body.sheet) so it can be laid over the sheet.

Everything is drawn by code as SVG and exported as the rig's layers: full 2048 x 4096 canvas, front view, relaxed
A-pose, one PNG per part (tools/prep_assets.py crops them and writes rig.json). abhishek.py / vidhi.py hold the
characters and their wardrobe, crowd.py the guests. Never mirror the art.

Drawing units: x = 0 under the pelvis, up is -y, the top of the hair is y = -T (Abhishek 1000, Vidhi 910 - 1.78 m and
1.62 m at the same scale), u = T / 100. The canvas maps a unit to S pixels.
"""
import io
import json
import math
import os
import re

import cairosvg
from PIL import Image

W, H, CX, FY, S = 2048, 4096, 1024, 3990, 3.4
INK = "#3a241d"
OW = 6.0
OK_ = 0.46                   # outline scale: the sheet's thin line (OW and every width passed to part() are old units)
_id = [0]
TRACED = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "traced.json")))


# ------------------------------------------------------------------ svg primitives
def nid(p="i"):
    _id[0] += 1
    return "%s%d" % (p, _id[0])


def P(x, y):
    return "%.1f,%.1f" % (x, y)


def circ(c, r):
    return '<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (c[0], c[1], r)


def ell(c, rx, ry, rot=0):
    return '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%.1f %.1f %.1f)"/>' % (c[0], c[1], rx, ry, rot, c[0], c[1])


def poly(pts):
    return '<path d="M %s Z"/>' % " L ".join(P(*p) for p in pts)


def d_(d):
    return '<path d="%s"/>' % d


def path_of(cmds, close=True):
    return d_(" ".join(c + " " + " ".join(P(*q) for q in pts) for c, pts in cmds) + (" Z" if close else ""))


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def fk(o, ang, ln):
    a = math.radians(ang)
    return (o[0] + math.sin(a) * ln, o[1] + math.cos(a) * ln)


def rot(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * k) for x, y in zip(hexrgb(a), hexrgb(b)))


def darker(h, k=0.15):
    return "#%02x%02x%02x" % tuple(max(0, int(c * (1 - k))) for c in hexrgb(h))


def lighter(h, k=0.25):
    return "#%02x%02x%02x" % tuple(min(255, int(c + (255 - c) * k)) for c in hexrgb(h))


def ink_of(fill):
    """the outline colour for a fill, as on the sheet: light blue -> navy, skin -> dark brown, white -> warm brown"""
    if not fill or not fill.startswith("#"):
        return INK
    c = hexrgb(fill)
    mx, mn = max(c), min(c)
    if mx < 70:
        return darker(fill, 0.6)
    if mx - mn < 26:                                      # white / grey
        return "#43352a" if mx > 170 else darker(fill, 0.62)
    top = 74 if c[0] == mx else 60
    top *= 0.55 + 0.45 * mx / 255
    return "#%02x%02x%02x" % tuple(int(top * (v / mx) ** 1.2) for v in c)


def traced(name, roles):
    """a traced drawing (sheet pixels): roles = [(level, colour)] back to front"""
    return "".join('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (TRACED[name][r], c) for r, c in roles if TRACED[name].get(r))


_XY = re.compile(r"(-?\d+\.?\d*) (-?\d+\.?\d*)")


def warp(d, f):
    """move every point of a traced path through f(x, y)"""
    return _XY.sub(lambda m: "%.2f %.2f" % f(float(m.group(1)), float(m.group(2))), d)


def flow(pts, start=True):
    """a smooth open curve through the points (sheet-pixel text)"""
    o = ["M%.2f %.2f" % pts[0]] if start else ["L%.2f %.2f" % pts[0]]
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        o.append("C%.2f %.2f %.2f %.2f %.2f %.2f" % (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2))
    return "".join(o)


def sleeve(a, b, prof, side, t_in=0.30):
    """(closed limb, its inked edge): the outer edge from the top of the shoulder cap and the inner edge below the armpit
    (t_in) - the rest of the cap flows into the body without a line. prof = [(t, outer half width, inner half width)]"""
    sx = 1 if side == "l" else -1
    full = [(t, i_ if sx > 0 else o_, o_ if sx > 0 else i_) for t, o_, i_ in prof]
    out, inn = [], []
    r = prof[0][1]
    for k in range(12, 80, 11):                              # the shoulder cap, from its top outward
        out.append((a[0] + sx * r * math.sin(math.radians(k)), a[1] - r * math.cos(math.radians(k))))
    for t, o_, i_ in prof:
        x, y = lerp(a, b, t)
        if t > 0:
            out.append((x + sx * o_, y))
        if t >= t_in:
            inn.append((x - sx * i_, y))
    return tube(a, b, full), [d_(flow(out)), d_(flow(inn))] if len(inn) > 1 else [d_(flow(out))]


def tube(a, b, prof, cap_a=True, cap_b=False):
    """a limb with a real contour: prof = [(t, half width toward -x, half width toward +x)] along a -> b"""
    L = []
    R = []
    for t, wl, wr in prof:
        x, y = lerp(a, b, t)
        L.append((x - wl, y))
        R.append((x + wr, y))

    def run(p):
        o = []
        for i in range(len(p) - 1):
            p0, p1, p2, p3 = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
            o.append("C %s %s %s" % (P(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6),
                                     P(p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6), P(*p2)))
        return " ".join(o)

    def cap(p, q, up):
        r = abs(q[0] - p[0]) / 2
        return "A %.1f %.1f 0 0 1 %s" % (r, r, P(*q)) if up else "L %s" % P(*q)
    return d_("M %s %s %s %s %s Z" % (P(*L[0]), cap(L[0], R[0], cap_a), run(R), cap(R[-1], L[-1], cap_b), run(L[::-1])))


def seg(a, b, r1, r2):
    """a capsule a -> b as (side polygon, cap at a, cap at b)"""
    ax, ay = a
    bx, by = b
    L = math.hypot(bx - ax, by - ay) or 1
    nx, ny = -(by - ay) / L, (bx - ax) / L
    return (poly([(ax + nx * r1, ay + ny * r1), (bx + nx * r2, by + ny * r2), (bx - nx * r2, by - ny * r2), (ax - nx * r1, ay - ny * r1)]),
            circ(a, r1), circ(b, r2))


def limb(a, b, r1, r2):
    s, ca, cb = seg(a, b, r1, r2)
    return [ca, cb, s]


def band(a, b, r):
    return [seg(a, b, r, r)[0]]


def wedge(c, r, a0, a1):
    """pie slice of the circle (c, r) from angle a0 to a1 (degrees, screen: 0 = right, 90 = down), clockwise"""
    p0 = (c[0] + r * math.cos(math.radians(a0)), c[1] + r * math.sin(math.radians(a0)))
    p1 = (c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1)))
    return '<path d="M %s L %s A %.1f %.1f 0 %d 1 %s Z"/>' % (P(*c), P(*p0), r, r, 1 if (a1 - a0) % 360 > 180 else 0, P(*p1))


def part(shapes, fill, shade=None, ow=OW, cs=11, light=(-0.7, -0.7), outline=None, opacity=1.0, shade_shapes=None, ink=None):
    """ink outline around the union (or only around `outline`), colour on top, then a cel-shade crescent on the side
    away from the light. outline = the shapes that get ink (an open joint cap flows into the part above it);
    shade_shapes = where the crescent may fall (default: all)."""
    ink = ink or ink_of(fill)
    ow = ow * OK_
    cs = cs * 0.55
    s = "".join(shapes)
    o = s if outline is None else "".join(outline)
    out = ('<g fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round" stroke-linecap="round">%s</g><g fill="%s">%s</g>'
           % (ink if outline is None else "none", ink, ow * 2, o, fill, s))
    if shade:
        ss = s if shade_shapes is None else "".join(shade_shapes)
        cid = nid("cp")
        out += ('<clipPath id="%s">%s</clipPath><g clip-path="url(#%s)"><rect x="-3000" y="-3000" width="6000" height="6000" fill="%s"/>'
                '<g fill="%s" transform="translate(%.1f,%.1f)">%s</g></g>' % (cid, ss, cid, shade, fill, light[0] * cs, light[1] * cs, ss))
    if opacity < 1:
        out = '<g opacity="%.2f">%s</g>' % (opacity, out)
    return out


def line(d, color=INK, w=3.5, extra=""):
    return '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round" %s/>' % (d, color, w, extra)


def clipped(shapes, inner):
    cid = nid("cl")
    return '<clipPath id="%s">%s</clipPath><g clip-path="url(#%s)">%s</g>' % (cid, "".join(shapes), cid, inner)


def seg_part(a, b, r1, r2, fill, shade=None, cap="closed", cs=None, ow=OW, arc=None):
    """one rig segment. cap = closed | open (no ink around the cap at a: the joint flows out of the part above) |
    arc (open, but the OUTER half of the cap is inked - a shoulder silhouette; arc = (a0, a1) degrees)"""
    s, ca, cb = seg(a, b, r1, r2)
    shapes = [ca, cb, s]
    if cap == "closed":
        return part(shapes, fill, shade, ow, cs if cs is not None else r1 * 0.35)
    outline = [s, cb] + ([wedge(a, r1, arc[0], arc[1])] if arc else [])
    # the open cap gets no shade crescent: it lies over the part above and must not show a ring
    return part(shapes, fill, shade, ow, cs if cs is not None else r1 * 0.35, outline=outline, shade_shapes=[s, cb])


def heart(x, y, r, fill, lw=3):
    return ('<path d="M %.1f,%.1f c %.1f,%.1f %.1f,%.1f %.1f,%.1f l %.1f,%.1f l %.1f,%.1f c %.1f,%.1f %.1f,%.1f %.1f,%.1f z" fill="%s" stroke="%s" '
            'stroke-width="%.1f" stroke-linejoin="round"/>' % (x, y - 0.3 * r, -0.5 * r, -0.8 * r, -1.6 * r, -0.3 * r, -1.0 * r, 0.5 * r,
                                                                 1.0 * r, 0.9 * r, 1.0 * r, -0.9 * r, 0.6 * r, -0.8 * r, -0.5 * r, -1.3 * r, -1.0 * r, -0.5 * r,
                                                                 fill, INK, lw))


def flower(x, y, r, petal, centre, n=5, a0=0.0, lw=2.0):
    ps = "".join('<circle cx="%.1f" cy="%.1f" r="%.1f"/>' % (x + math.cos(a0 + 2 * math.pi * i / n) * r * 0.62,
                                                            y + math.sin(a0 + 2 * math.pi * i / n) * r * 0.62, r * 0.48) for i in range(n))
    return ('<g fill="%s" stroke="%s" stroke-width="%.1f">%s</g><g fill="%s">%s</g><circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>'
            % (INK, INK, lw * 2, ps, petal, ps, x, y, r * 0.3, centre))


def pattern(shapes, kind, step, box, cols, seed=1):
    """a print clipped to a garment: hibiscus | flowers | dots | sequins | splats | bandhani | chikan | buttis | snow | stars"""
    import random
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    out = []
    r_ = 0
    y = y0
    while y < y1 + step:
        x = x0 + (step / 2 if r_ % 2 else 0)
        while x < x1 + step:
            c = cols[rnd.randrange(len(cols))] if len(cols) > 2 else cols[0]
            if kind == "hibiscus":
                out.append("".join('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.92" transform="rotate(%d %.1f %.1f)"/>'
                                   % (x + math.cos(math.radians(a)) * 0.17 * step, y + math.sin(math.radians(a)) * 0.17 * step, 0.16 * step, 0.1 * step, cols[0], a,
                                      x + math.cos(math.radians(a)) * 0.17 * step, y + math.sin(math.radians(a)) * 0.17 * step) for a in range(0, 360, 72))
                           + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, 0.06 * step, cols[1]))
            elif kind == "flowers":
                out.append("".join('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x + dx * step * 0.1, y + dy * step * 0.1, 0.08 * step, c)
                                   for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0))) + '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, 0.06 * step, cols[1]))
            elif kind == "bigflowers":
                out.append(flower(x + rnd.uniform(-0.2, 0.2) * step, y + rnd.uniform(-0.2, 0.2) * step, 0.3 * step, c, cols[-1] if len(cols) > 2 else "#ffd166",
                                  5, rnd.uniform(0, 6), 1.2))
            elif kind == "dots":
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, 0.14 * step, c))
            elif kind == "sequins":
                for _ in range(3):
                    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.85"/>' % (
                        x + rnd.uniform(-0.5, 0.5) * step, y + rnd.uniform(-0.5, 0.5) * step, rnd.uniform(0.05, 0.11) * step, cols[rnd.randrange(len(cols))]))
            elif kind == "splats":
                if rnd.random() < 0.45:
                    cx_, cy_, rr = x + rnd.uniform(-0.4, 0.4) * step, y + rnd.uniform(-0.4, 0.4) * step, rnd.uniform(0.18, 0.4) * step
                    col = cols[rnd.randrange(len(cols))]
                    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.85"/>' % (cx_, cy_, rr, col))
                    for _ in range(4):
                        a = rnd.uniform(0, 6.3)
                        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="0.85"/>' % (
                            cx_ + math.cos(a) * rr * 1.5, cy_ + math.sin(a) * rr * 1.5, rr * rnd.uniform(0.15, 0.35), col))
            elif kind == "bandhani":
                for dx, dy in ((0, 0), (0.18, 0.12), (-0.18, 0.12), (0, 0.24)):
                    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (
                        x + dx * step, y + dy * step, 0.06 * step, cols[0], cols[1], 0.03 * step))
            elif kind == "chikan":
                out.append('<g fill="none" stroke="%s" stroke-width="%.1f" opacity="0.8">%s<path d="M %.1f %.1f q %.1f %.1f 0 %.1f"/></g>' % (
                    cols[0], 0.035 * step, "".join('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" transform="rotate(%d %.1f %.1f)"/>' % (
                        x + math.cos(math.radians(a)) * 0.12 * step, y + math.sin(math.radians(a)) * 0.12 * step, 0.09 * step, 0.05 * step, a,
                        x + math.cos(math.radians(a)) * 0.12 * step, y + math.sin(math.radians(a)) * 0.12 * step) for a in (-90, 30, 150)),
                    x, y + 0.2 * step, 0.12 * step, 0.12 * step, 0.3 * step))
            elif kind == "buttis":
                out.append('<path d="M %.1f %.1f l %.1f %.1f l %.1f %.1f l %.1f %.1f z" fill="%s"/>' % (
                    x, y - 0.12 * step, 0.08 * step, 0.12 * step, -0.08 * step, 0.12 * step, -0.08 * step, -0.12 * step, c))
            elif kind == "snow":
                g = 0.13 * step
                out.append('<g stroke="%s" stroke-width="%.1f" stroke-linecap="round">%s</g>' % (
                    cols[0], 0.035 * step, "".join('<path d="M %.1f %.1f L %.1f %.1f"/>' % (x - math.cos(a) * g, y - math.sin(a) * g, x + math.cos(a) * g, y + math.sin(a) * g)
                                                  for a in (0, 1.047, 2.094))))
            elif kind == "stars":
                out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (x, y, 0.05 * step, c))
            elif kind == "quilt":
                pass
            x += step
        y += step * 0.8
        r_ += 1
    return clipped(shapes, "".join(out))


def stripes_h(shapes, box, ys, cols, w):
    """horizontal bands (knit zigzag, hem border) at absolute ys, clipped to the garment"""
    x0, _, x1, _ = box
    return clipped(shapes, "".join('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s"/>' % (x0, y, x1 - x0, w, c) for y, c in zip(ys, cols)))


def zigzag(shapes, box, y, h, col, n=14, w=3.0):
    x0, _, x1, _ = box
    pts = []
    for i in range(n + 1):
        pts.append((x0 + (x1 - x0) * i / n, y + (h if i % 2 else 0)))
    return clipped(shapes, line("M " + " L ".join(P(*p) for p in pts), col, w))


EYES = ["open", "half", "closed", "happy", "wide", "look_l", "look_r", "wink", "soft", "down", "sparkle", "teary"]
MOUTHS = ["X", "A", "B", "C", "D", "E", "F", "G", "H", "smile", "grin", "laugh", "o", "pout", "smirk", "small", "wavy"]


# ------------------------------------------------------------------ hands (hand units: hanging down +y from the wrist, thumb on -x)
PALM = "M -25 -12 C -27 10 -39 32 -41 60 C -42 82 -40 96 -34 106 C -14 116 18 114 36 102 C 41 86 41 60 37 40 C 33 20 26 8 25 -12 Z"


def _hand_geometry(shape):
    """(palm path, fingers [(root, tip, r root, r tip)], thumb segments, ink creases, thumb lies on top of the fingers).
    Slim fingers that taper, a narrow wrist - the build of the sheet's hand. The thumb is on -x."""
    if shape == "palm":            # the open palm, turned up to the listener: index finger and thumb on +x
        return ("M -25 -2 C -28 16 -40 36 -42 62 C -43 84 -40 96 -34 104 C -14 114 16 114 36 104 C 42 90 42 70 38 44 C 34 22 26 10 25 -2 C 24 -13 14 -17 0 -17 C -14 -17 -24 -13 -25 -2 Z",
                [((-31, 94), (-47, 146), 9.5, 7.5), ((-12, 103), (-20, 168), 10.8, 8.4), ((9, 104), (11, 172), 11, 8.6), ((28, 98), (40, 156), 10.8, 8.4)],
                [((28, 34), (62, 66), 14, 11.5), ((62, 66), (76, 102), 11.5, 8.5)], [], False)
    if shape == "point":
        return (PALM, [((-25, 94), (-30, 192), 11.5, 8.2), ((-4, 102), (-3, 119), 11.5, 11), ((14, 100), (15, 116), 11.2, 10.8), ((30, 93), (31, 107), 9.8, 9.5)],
                [((-27, 36), (-38, 74), 14, 12), ((-38, 74), (-8, 100), 12, 9.5)], [], True)
    if shape in ("fist", "aim"):
        return (PALM, [((-27, 94), (-27, 113), 11.5, 11.5), ((-7, 101), (-7, 120), 11.8, 11.5), ((13, 100), (13, 118), 11.4, 11.2), ((30, 93), (31, 109), 10, 9.8)],
                [((-27, 38), (-39, 78), 14, 12.5), ((-39, 78), (0, 104), 12.5, 10)], [], True)
    if shape == "namaste":            # flat hand from the side, fingers together
        return ("M -21 -12 C -24 16 -31 44 -31 76 C -31 94 -30 104 -28 112 C -14 120 12 120 26 110 C 29 92 28 60 26 40 C 24 20 21 6 21 -12 Z",
                [((-16, 108), (-14, 192), 12, 8.8), ((4, 110), (3, 200), 12.5, 9), ((16, 106), (14, 186), 10.5, 8.5)], [((-24, 40), (-34, 78), 12, 10.5), ((-34, 78), (-30, 112), 10.5, 8.5)], [], False)
    return (PALM, [((-27, 98), (-42, 172), 11.2, 8.2), ((-8, 105), (-12, 190), 11.6, 8.6), ((12, 104), (17, 182), 11.2, 8.4), ((30, 95), (44, 156), 9.8, 7.6)],
            [((-26, 34), (-58, 68), 14, 12), ((-58, 68), (-74, 106), 12, 8.8)], [], False)


def relaxed_hand(w, ang, k, skin, shade, side, bangles=(), mehendi=False, kalava=False):
    """the hanging hand of the character sheet (traced): his when k is his size, hers otherwise"""
    male = k > 0.4
    name, (wx, wy), rest = ("boy_hand", (101, 785), 4.0) if male else ("girl_hand", (614.5, 795), 10.6)
    kk = k / (0.44 if male else 0.36) * (0.6547 if male else 0.6565)
    ink = ink_of(skin)
    s = traced(name, [("shape", ink), ("shade", shade), ("base", skin)])
    s += '<path d="M%.1f %.1f L%.1f %.1f L%.1f %.1f L%.1f %.1f Z" fill="%s"/>' % ((wx - 15.5, wy - 9, wx + 15, wy - 9, wx + 15.5, wy + 3, wx - 15.5, wy + 3, skin) if male else
                                                                                  (wx - 11.5, wy - 13, wx + 11.5, wy - 13, wx + 11, wy + 3, wx - 12, wy + 3, skin))      # no line across the wrist
    if mehendi:
        m = "#8a3414"
        s += '<g fill="none" stroke="%s" stroke-width="1.6"><circle cx="617" cy="846" r="8.5"/><path d="M 603 824 Q 617 832 632 822"/></g><circle cx="617" cy="846" r="3.6" fill="%s"/>' % (m, m)
        s += "".join('<circle cx="%.1f" cy="%.1f" r="1.7" fill="%s"/>' % (617 + math.cos(a) * 12, 846 + math.sin(a) * 12, m) for a in [i * math.pi / 4 for i in range(8)])
    for i, (col, rx, h) in enumerate(bangles):
        s += '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="1.2"/>' % (wx, wy - 9 + i * h * 0.55, rx * 0.40, h * 0.30, col, ink_of(col))
    if kalava:
        s += '<ellipse cx="%.1f" cy="%.1f" rx="19" ry="4" fill="#c8102e" stroke="%s" stroke-width="1.4"/>' % (wx, wy - 3, INK)
    # traced from the viewer's left hand (thumb toward +x); the other hand is its mirror image
    a = -(ang if side == "r" else -ang) - rest
    return '<g transform="translate(%.2f %.2f) scale(%.4f %.4f) rotate(%.2f) translate(%.2f %.2f)">%s</g>' % (
        w[0], w[1], kk * (1 if side == "r" else -1), kk, a, -wx, -wy, s)


HAND_SHAPES = ("relax", "palm", "point", "fist", "aim", "namaste")


def hand(w, ang, k, skin, shade, shape="open", side="l", bangles=(), mehendi=False, ring=None, nails=None, kalava=False, width=0.85):
    """a cartoon hand at wrist w pointing along ang (fk degrees, 0 = down), k = size; side l/r = whose hand (the thumb
    sits on the body side). bangles = [(colour, half-width, height)]"""
    if shape == "relax":
        return relaxed_hand(w, ang, k, skin, shade, side, bangles, mehendi, kalava)
    palm, fingers, thumb, marks, over = _hand_geometry(shape)
    if shape == "palm" and side:
        skin_ = mix(skin, "#ffd9b0", 0.28)
    else:
        skin_ = skin
    hink = ink_of(skin)
    lw = 4.6                                            # hand units: the outline of the sheet at this size

    def solid(shapes):
        q = "".join(shapes)
        cid = nid("hd")
        return ('<g fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round">%s</g><g fill="%s">%s</g><clipPath id="%s">%s</clipPath><g clip-path="url(#%s)">'
                '<g fill="none" stroke="%s" stroke-width="9" transform="translate(4,-3)" opacity="0.0">%s</g></g>' % (hink, hink, lw * 2, q, skin_, q, cid, q, cid, shade, q))

    def cr(d, w=3.0, col=hink, op=1.0):
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%.1f" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"/>' % (d, col, w, op)
    th = []
    for a_, b_, ra, rb in thumb:
        th += limb(a_, b_, ra, rb)
    fg = []
    for a_, b_, ra, rb in fingers:
        fg += limb(a_, b_, ra, rb)
    s = [solid([d_(palm)] + fg + ([] if over else th))]
    # shade: under the knuckles' far side and along the little finger
    far = -1 if shape == "palm" else 1
    s.append(clipped([d_(palm)], '<path d="M %d -14 C %d 20 %d 60 %d 112 L %d 112 C %d 60 %d 20 %d -14 Z" fill="%s" opacity="0.75"/>' % (
        far * 21, far * 26, far * 34, far * 31, far * 46, far * 46, far * 44, far * 30, shade)))
    for (a_, b_, ra, _), (a2, b2, r2, _) in zip(fingers[:-1], fingers[1:]):       # a tapering line between two fingers
        x0, y0 = (a_[0] + ra + a2[0] - r2) / 2, max(a_[1], a2[1])
        if shape in ("open", "palm"):
            x1, y1 = x0, y0 + 13
            s.append(cr("M %.1f %.1f L %.1f %.1f" % (x0, y0 - 10, x1, y1), 3.0))
        else:
            y1 = min(b_[1], b2[1]) + (0 if shape == "namaste" else 6)
            s.append(cr("M %.1f %.1f L %.1f %.1f" % (x0, y0 - (6 if shape == "namaste" else 14), (b_[0] + b2[0]) / 2 + (1 if shape != "namaste" else 0), y1), 3.2))
    if shape in ("fist", "aim", "point"):
        s.append(cr("M %s Q 18 90 38 82" % ("-30 92 Q 0 98 2 96" if shape != "point" else "-8 95 Q 4 97 6 96"), 3, shade, 0.9))
    if shape == "open":
        s.append(cr("M -24 62 C -30 78 -40 86 -50 90", 3.2))
        s.append("".join('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="0.65" transform="rotate(%.1f %.1f %.1f)"/>' % (
            lerp(a_, b_, 0.94)[0], lerp(a_, b_, 0.94)[1], rb * 0.55, rb * 0.85, nails or mix(skin, "#ffffff", 0.5), math.degrees(math.atan2(a_[0] - b_[0], b_[1] - a_[1])),
            *lerp(a_, b_, 0.94)) for a_, b_, _, rb in fingers))
    if shape == "palm":
        s.append(cr("M 34 40 C 12 48 2 72 8 98", 3, shade) + cr("M -36 70 C -14 62 6 64 26 74", 2.8, shade) + cr("M -34 86 C -14 78 6 80 28 90", 2.8, shade))
        s.append(cr("M 30 58 C 36 70 44 78 54 84", 3.2))
        s.append("".join(cr("M %.1f %.1f q 5 3 10 0" % (lerp(a_, b_, 0.5)[0] - 5, lerp(a_, b_, 0.5)[1]), 2, shade) for a_, b_, _, _ in fingers))
    if shape == "namaste":
        s.append(cr("M -20 66 C -22 84 -24 98 -26 108", 3.2))
    if shape == "aim":                                    # the index finger comes straight at the camera
        s.append(solid([circ((-19, 116), 17)]) + '<circle cx="-19" cy="118" r="11.5" fill="%s" opacity="0.9"/>' % mix(skin, "#ffffff", 0.16) +
                 cr("M -27 108 Q -19 101 -11 108", 2.6, shade))
    if over:
        s.append(solid(th if shape != "aim" else limb(*thumb[0]) + limb(thumb[1][0], (-10, 90), 12.5, 10)))
        s.append(clipped([d_(palm)], '<path d="M -27 14 L -10 20 L -16 62 L -40 60 Z" fill="%s"/>' % skin))      # the thumb grows out of the palm
        s.append(cr("M -12 30 C -13 48 -20 62 -24 72" if shape != "aim" else "M -12 30 C -13 46 -20 58 -23 66", 3.0))
        if shape != "aim":
            x, y = thumb[1][1]
            s.append('<ellipse cx="%.1f" cy="%.1f" rx="7" ry="4.6" fill="%s" opacity="0.6" transform="rotate(32 %.1f %.1f)"/>' % (x - 1, y - 1, nails or mix(skin, "#ffffff", 0.5), x, y))
    if shape != "palm":                                   # (the palm is always bent at the wrist: its heel keeps the line)
        s.append('<rect x="%.1f" y="-19" width="%.1f" height="13" fill="%s"/>' % ((-19.5, 39, skin_) if shape == "namaste" else (-23.5, 47, skin_)))      # no line across the wrist
    ink = 3.2 / k * 0.6
    if mehendi and shape in ("open", "palm", "namaste"):
        m = "#8a3414"
        s.append('<g fill="none" stroke="%s" stroke-width="3"><circle cx="0" cy="58" r="17"/><path d="M -26 14 C -10 24 10 24 27 12"/></g><circle cx="0" cy="58" r="7" fill="%s"/>'
                 % (m, m) + "".join('<circle cx="%.1f" cy="%.1f" r="3.6" fill="%s"/>' % (math.cos(a) * 25, 58 + math.sin(a) * 25, m) for a in [i * math.pi / 4 for i in range(8)])
                 + "".join('<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (b_[0], b_[1] - 4, m) for _, b_, _, _ in fingers))
    if ring:
        rx_, ry_ = lerp(fingers[min(2, len(fingers) - 1)][0], fingers[min(2, len(fingers) - 1)][1], 0.3)
        s.append('<rect x="%.1f" y="%.1f" width="30" height="10" rx="5" fill="%s" stroke="%s" stroke-width="3"/>' % (rx_ - 15, ry_ - 5, ring, INK))
    for i, (col, rx, h) in enumerate(bangles):
        s.append('<ellipse cx="0" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (-16 + i * h * 1.0, rx * 0.68, h * 0.52, col, ink_of(col), 2.2))
    if kalava:
        s.append('<ellipse cx="0" cy="-12" rx="30" ry="7" fill="#c8102e" stroke="%s" stroke-width="2.4"/>' % INK)
    a = -math.degrees(math.atan2(math.sin(math.radians(ang)), math.cos(math.radians(ang))))
    sx = k * (0.96 if k > 0.4 else 0.88) * (1 if side == "l" else -1)
    return '<g transform="translate(%.1f %.1f) rotate(%.2f) scale(%.3f %.3f)">%s</g>' % (w[0], w[1], a, sx, k, "".join(s))


# ------------------------------------------------------------------ skeleton (measured on the character sheet)
SHEET = {  # sheet pixels: (centre x, floor y, px of the drawn height), joints for the character's RIGHT side (viewer's left)
    True: {"cx": 274.0, "floor": 1503.5, "k": 0.6547, "base": 31.0, "neck": (276, 302), "root_y": 770, "sh": (129, 377), "el": (116, 585), "wr": (101, 785),
           "hip": (212, 770), "kn": (198, 1108), "an": (183, 1430), "head": (271.2, 181.0), "hu": 0.7806, "tilt": 0.0, "wz": 14.0},
    False: {"cx": 760.0, "floor": 1503.5, "k": 0.6565, "base": 26.4, "neck": (761, 402), "root_y": 775, "sh": (657, 456), "el": (645, 632), "wr": (614.5, 795),
            "hip": (704, 775), "kn": (691, 1098), "an": (685, 1432), "head": (753.0, 300.2), "hu": 0.827, "tilt": -6.0, "wz": 9.74}}


def skeleton(T, male):
    """joints of the standing pose of the sheet, scaled to the height T"""
    g = SHEET[male]
    f = T / (1000.0 if male else 910.0)

    def q(x, y):
        return ((x - g["cx"]) * g["k"] * f, ((y - g["floor"]) * g["k"] - g["base"]) * f)
    j = {"root": q(g["cx"], g["root_y"]), "neck": q(*g["neck"]), "T": T, "male": male, "top": (0.0, -T)}
    for key in ("sh", "el", "wr", "hip", "kn", "an"):
        x, y = q(*g[key])
        j[key + "_r"], j[key + "_l"] = (x, y), (-x, y)
    for s, sx in (("l", 1), ("r", -1)):
        e, w = j["el_" + s], j["wr_" + s]
        j["fa_" + s] = math.degrees(math.atan2(w[0] - e[0], w[1] - e[1]))
    j["head"] = q(*g["head"])
    j["head_k"] = g["hu"] * g["k"] * f
    return j


class Body:
    """one character: skeleton + colours. hk = hand size (hand units -> drawing units)"""

    def __init__(self, male, T, skin, skin_sh, hair, hair_sh, hair_hi, iris, lip=None, hk=None):
        self.male, self.T, self.u = male, T, T / 100
        self.skin, self.skin_sh = skin, skin_sh
        self.hair, self.hair_sh, self.hair_hi = hair, hair_sh, hair_hi
        self.iris, self.lip = iris, lip
        self.g = SHEET[male]
        self.f = T / (1000.0 if male else 910.0)
        self.j = skeleton(T, male)
        self.wz = self.g["wz"]                                 # natural waist: u above the pelvis joint
        u = self.u
        self.px = self.g["k"] * self.f                         # one sheet pixel in drawing units
        self.R_ARM = (1.95 * u, 1.98 * u, 1.24 * u) if male else (1.72 * u, 1.42 * u, 1.03 * u)
        self.R_LEG = (3.8 * u, 2.65 * u, 2.3 * u) if male else (3.7 * u, 2.3 * u, 1.45 * u)
        self.hk = hk or (0.44 if male else 0.36) * self.f

    def q(self, x, y):
        """a point of the character sheet (pixels) in drawing units"""
        g = self.g
        return ((x - g["cx"]) * self.px, ((y - g["floor"]) * g["k"] - g["base"]) * self.f)

    def sheet(self, inner):
        """svg written in sheet pixels, placed on this body"""
        x, y = self.q(0, 0)
        return '<g transform="translate(%.3f,%.3f) scale(%.5f)">%s</g>' % (x, y, self.px, inner)

    def conv(self, d, m=False):
        """a path written in sheet pixels ("x y" pairs, absolute commands) in drawing units; m = mirrored to the other side"""
        c2 = 2 * self.g["cx"]
        return warp(d, lambda x, y: self.q(c2 - x if m else x, y))

    def path(self, d, m=False):
        return d_(self.conv(d, m))

    def ln(self, d, col, w, m=False, op=1.0):
        """a line in sheet pixels (path and width)"""
        return '<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round" opacity="%.2f"/>' % (self.conv(d, m), col, w * self.px, op)

    def fold(self, d, col, m=False, op=1.0):
        return '<path d="%s" fill="%s" opacity="%.2f"/>' % (self.conv(d, m), col, op)

    def py(self, y):
        """drawing units -> sheet pixel row"""
        g = self.g
        return (y / self.f + g["base"]) / g["k"] + g["floor"]

    def face(self, inner):
        """svg written on the 5x close-up of the face (x0 = 160, y0 = 10 for him; 630, 145 for her)"""
        x0, y0 = (160, 10) if self.male else (630, 145)
        return self.sheet('<g transform="translate(%d,%d) scale(0.2)">%s</g>' % (x0, y0, inner))

    def head(self, inner, extra=""):
        """hats, earrings, beards ... in head units (the face is ~160 wide, centred on 0,0)"""
        hx, hy = self.j["head"]
        return '<g transform="translate(%.1f,%.1f) scale(%.4f) rotate(%.1f)">%s</g>%s' % (hx, hy, self.j["head_k"], self.g["tilt"], inner, extra)

    def joints_px(self, sole_y):
        def c(p):
            return [round(CX + p[0] * S), round(FY + p[1] * S)]
        j = self.j
        out = {"pelvis": c(j["root"]), "neck": c(j["neck"]), "head_top": c(j["top"])}
        for s in ("l", "r"):
            out["shoulder_" + s] = c(j["sh_" + s])
            out["elbow_" + s] = c(j["el_" + s])
            out["wrist_" + s] = c(j["wr_" + s])
            out["hip_" + s] = c(j["hip_" + s])
            out["knee_" + s] = c(j["kn_" + s])
            out["ankle_" + s] = c(j["an_" + s])
            sx = 1 if s == "l" else -1
            out["toe_" + s] = c((j["an_" + s][0] + sx * 2.2 * self.u, sole_y))
        return out


# ------------------------------------------------------------------ output
def svg_doc(body, w=W, h=H):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<g transform="translate(%d,%d) scale(%.3f)">%s</g></svg>' % (w, h, W, H, CX, FY, S, body))


def render(body, scale=1.0):
    png = cairosvg.svg2png(bytestring=svg_doc(body).encode(), output_width=int(W * scale), output_height=int(H * scale))
    return Image.open(io.BytesIO(png)).convert("RGBA")


Z = ["hair_back", "thigh_r", "shin_r", "foot_r", "thigh_l", "shin_l", "foot_l", "pelvis", "skirt", "torso", "jewellery_neck", "dupatta",
     "head", "eyes", "brows", "mouth", "blush", "hair_front", "jewellery_head", "upper_arm_r", "forearm_r", "hand_r", "upper_arm_l", "forearm_l", "hand_l"]


def compose(layers, hide=(), eyes="open", brows="neutral", mouth_="smile", blush=False, hands=("relax", "relax")):
    """the whole character as one svg body (preview / guests)"""
    out = []
    for z in Z:
        name = {"eyes": "eyes_" + eyes, "brows": "brows_" + brows, "mouth": "mouth_" + mouth_}.get(z, z)
        if z == "hand_l" and hands[0] != "open":
            name = "hand_l_" + hands[0]
        if z == "hand_r" and hands[1] != "open":
            name = "hand_r_" + hands[1]
        if z == "blush" and not blush:
            continue
        if z in hide or name not in layers:
            continue
        out.append(layers[name])
    return "".join(out)


def save_layers(layers, folder, workers=2):
    """write every layer as a full-canvas RGBA PNG"""
    os.makedirs(folder, exist_ok=True)
    items = sorted(layers.items())
    if workers > 1 and len(items) > 4:
        from multiprocessing import Pool
        with Pool(workers) as p:
            p.map(_save_one, [(n, b, folder) for n, b in items])
    else:
        for n, b in items:
            _save_one((n, b, folder))


def _save_one(arg):
    name, body, folder = arg
    render(body).save(os.path.join(folder, name + ".png"), compress_level=6)
