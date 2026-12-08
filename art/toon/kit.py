"""New-look kit (style A, approved by the owner on 8 Dec 2026): Indian 2D cartoon, natural ~7-heads-tall bodies,
ink outline around every shape, one cel-shade crescent on the side away from the light, thin inner lines.

Everything is drawn by code as SVG and exported as the rig's layers: full 2048 x 4096 canvas, front view, relaxed
A-pose, one PNG per part (tools/prep_assets.py crops them and writes rig.json). abhishek.py / vidhi.py hold the
characters and their wardrobe, crowd.py the guests. Never mirror the art.

Drawing units: the floor is y = 0 under the pelvis (x = 0), up is -y, T = height to the top of the hair (Abhishek
1000, Vidhi 910 - 1.78 m and 1.62 m at the same scale), u = T / 100. The canvas maps a unit to S pixels.
"""
import io
import math
import os

import cairosvg
from PIL import Image

W, H, CX, FY, S = 2048, 4096, 1024, 3990, 3.4
INK = "#3a241d"
OW = 6.0
_id = [0]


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


def darker(h, k=0.15):
    return "#%02x%02x%02x" % tuple(max(0, int(c * (1 - k))) for c in hexrgb(h))


def lighter(h, k=0.25):
    return "#%02x%02x%02x" % tuple(min(255, int(c + (255 - c) * k)) for c in hexrgb(h))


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


def part(shapes, fill, shade=None, ow=OW, cs=11, light=(-0.7, -0.7), outline=None, opacity=1.0, shade_shapes=None):
    """ink outline around the union (or only around `outline`), colour on top, then a cel-shade crescent on the side
    away from the light. outline = the shapes that get ink (an open joint cap flows into the part above it);
    shade_shapes = where the crescent may fall (default: all)."""
    s = "".join(shapes)
    o = s if outline is None else "".join(outline)
    out = ('<g fill="%s" stroke="%s" stroke-width="%.1f" stroke-linejoin="round">%s</g><g fill="%s">%s</g>'
           % (INK, INK, ow * 2, o, fill, s))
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


# ------------------------------------------------------------------ face parts (head units: face ~160 wide)
def eye(x, y, w, h, iris, mood="open", girl=False, side=1):
    look = {"look_l": (8, 1), "look_r": (-8, 1)}.get(mood, (0, 0))
    if mood == "happy":
        o = line("M %s Q %s %s" % (P(x - w / 2, y + 6), P(x, y - h * 0.95), P(x + w / 2, y + 6)), INK, 8.5 if girl else 7.5)
        if girl:
            o += line("M %s q %s %s" % (P(x + side * w / 2, y + 6), P(side * 6, 0), P(side * 11, -9)), INK, 4.5)
        return o
    if mood == "closed":
        o = line("M %s Q %s %s" % (P(x - w / 2, y + 2), P(x, y + h * 0.42), P(x + w / 2, y + 2)), INK, 8 if girl else 7)
        if girl:
            o += "".join(line("M %s l %s" % (P(x + t * w, y + 2 + h * 0.42 * (1 - 4 * t * t)), P(t * 10, 9)), INK, 3.5) for t in (-0.25, 0, 0.25))
            o += line("M %s q %s %s" % (P(x + side * w / 2, y + 2), P(side * 7, 2), P(side * 12, -7)), INK, 4.5)
        return o
    m = {"look_l": "open", "look_r": "open"}.get(mood, mood)
    extra = m if m in ("soft", "down", "sparkle", "teary") else None       # open-eye variants (Dec 2026 expression set)
    if extra:
        m = "open"
    top = h * {"half": 0.52, "wide": 1.12}.get(m, 0.92) * (0.74 if extra == "down" else 1.0)
    bot = h * (0.74 if m == "wide" else 0.64) * (0.42 if extra == "soft" else 1.0)
    if extra == "down":
        look = (0, 7)
    ix, iy = x + look[0], y + look[1] + (6 if m == "half" else 1) - (4 if extra == "soft" else 0)
    cid = nid("e")
    shape = "M %s C %s %s %s C %s %s %s Z" % (
        P(x - w / 2, y + 2), P(x - w * 0.26, y - top), P(x + w * 0.3, y - top), P(x + w / 2, y + 1),
        P(x + w * 0.28, y + bot), P(x - w * 0.26, y + bot), P(x - w / 2, y + 2))
    ir = h * (0.44 if m == "wide" else 0.5) * (1.1 if extra in ("sparkle", "teary") else 1.0)
    gid = nid("g")
    o = ['<radialGradient id="%s" cx="50%%" cy="70%%" r="60%%"><stop offset="0" stop-color="%s"/><stop offset="0.55" stop-color="%s"/>'
         '<stop offset="1" stop-color="#2b170d"/></radialGradient>' % (gid, lighter(iris, 0.45), iris),
         '<clipPath id="%s"><path d="%s"/></clipPath><path d="%s" fill="#fffdf8"/>' % (cid, shape, shape),
         '<g clip-path="url(#%s)">' % cid,
         '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#%s)"/>' % (ix, iy, ir, gid),
         '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#120a07"/>' % (ix, iy, ir * 0.46),
         '<path d="%s" fill="none" stroke="#5a3a2a" stroke-opacity="0.25" stroke-width="%.1f" transform="translate(0,-%.1f)"/>' % (shape, h * 0.3, h * 0.06),
         '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#fff"/>' % (ix + ir * 0.32, iy - ir * 0.36, ir * 0.3, ir * 0.26),
         '<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" fill-opacity="0.85"/>' % (ix - ir * 0.34, iy + ir * 0.4, ir * 0.12),
         ]
    if extra == "sparkle":
        o.append('<path d="M %.1f %.1f l 2.6 6 l 6 2.6 l -6 2.6 l -2.6 6 l -2.6 -6 l -6 -2.6 l 6 -2.6 z" fill="#fff"/>' % (ix - ir * 0.3, iy - ir * 0.55))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff" fill-opacity="0.9"/>' % (ix + ir * 0.45, iy + ir * 0.35, ir * 0.16))
    if extra == "teary":
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#cfeaff" fill-opacity="0.85"/>' % (x, y + bot * 0.78, w * 0.4, bot * 0.3))
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#fff"/>' % (ix - ir * 0.2, iy + ir * 0.5, ir * 0.2))
    o.append('</g>')
    if extra == "soft":
        o.append(line("M %s Q %s %s" % (P(x - w * 0.36, y + bot + 2), P(x, y + bot - 5), P(x + w * 0.36, y + bot + 2)), INK, 4.5))
    if extra == "teary":
        tx = x + side * w * 0.42
        o.append('<path d="M %.1f %.1f q -6 10 0 14 q 6 -4 0 -14 z" fill="#9fd3ff" stroke="%s" stroke-width="2.5"/>' % (tx, y + bot + 1, INK))
    upper = "M %s C %s %s %s" % (P(x - w / 2 - 2, y + 4), P(x - w * 0.26, y - top - 1), P(x + w * 0.3, y - top - 1), P(x + w / 2 + 3, y + 2))
    o.append(line(upper, INK, 8.5 if girl else 6.5))
    if m == "half":
        o.append(line("M %s Q %s %s" % (P(x - w / 2, y - top + 8), P(x, y - top - 6), P(x + w / 2, y - top + 6)), "#8a5a46", 3, 'opacity="0.5"'))
    if girl:
        ox, oy = x + side * (w / 2 + 1), y + 1
        o.append(line("M %s Q %s %s" % (P(ox, oy), P(ox + side * 8, oy - 2), P(ox + side * 13, oy - 10)), INK, 4.5))
        o.append(line("M %s Q %s %s" % (P(ox - side * 7, oy - top * 0.45), P(ox + side * 1, oy - top * 0.6), P(ox + side * 5, oy - top * 0.85)), INK, 4))
    return "".join(o)


def brow(x, y, w, tilt, thick, color, side=1, arch=8):
    inner = (x - side * w / 2, y + tilt)
    outer = (x + side * w / 2, y - tilt * 0.3 + 5)
    mid = (x - side * w * 0.05, y - arch)
    return '<path d="M %s Q %s %s Q %s %s Z" fill="%s"/>' % (P(*inner), P(*mid), P(*outer), P(mid[0], mid[1] + thick), P(*inner), color)


BROWS = {"neutral": (-3, 0, -3, 0), "up": (-6, -12, -6, -12), "sad": (-13, -4, -13, -4), "angry": (12, 4, 12, 4), "playful": (-2, 0, -7, -11),
         "frown": (6, 3, 6, 3), "soft": (-8, -7, -8, -7)}
# per kind: (tilt, lift) for the viewer-left brow, then the viewer-right brow


def _open_mouth(x, y, w, top, bot, teeth=True, tongue=True, smile=0.0, tongue_up=False, lip=None):
    """open mouth: upper edge from corner to corner (smile lifts the corners), round lower edge"""
    cy = y - smile
    d = "M %s C %s %s %s C %s %s %s Z" % (P(x - w / 2, cy), P(x - w / 4, y - top), P(x + w / 4, y - top), P(x + w / 2, cy),
                                         P(x + w * 0.36, y + bot * 1.32), P(x - w * 0.36, y + bot * 1.32), P(x - w / 2, cy))
    inner = ""
    if teeth:
        inner += '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#fffaf2"/>' % (x - w / 2, y - top - 4, w, min(9.0, top + bot * 0.4) + 4)
    if tongue:
        ty = y + bot * (0.55 if tongue_up else 0.95)
        inner += '<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#e0817c"/>' % (x, ty, w * 0.3, max(5.0, bot * 0.42))
    cid = nid("m")
    o = '<path d="%s" fill="#6b2622"/><clipPath id="%s"><path d="%s"/></clipPath><g clip-path="url(#%s)">%s</g>' % (d, cid, d, cid, inner)
    o += '<path d="%s" fill="none" stroke="%s" stroke-width="4.5" stroke-linejoin="round"/>' % (d, INK)
    if lip:
        o += line("M %s Q %s %s" % (P(x - w * 0.3, y + bot * 1.0 + 4), P(x, y + bot * 1.0 + 9), P(x + w * 0.3, y + bot * 1.0 + 4)), lip, 4.5, 'opacity="0.8"')
    return o


def mouth(x, y, kind, lip=None):
    o = []
    if kind == "smile":
        o.append(line("M %s Q %s %s" % (P(x - 22, y - 3), P(x, y + 13), P(x + 22, y - 3)), INK, 4.5))
        if lip:
            o.append('<path d="M %s Q %s %s Q %s %s Z" fill="%s"/>' % (P(x - 12, y + 9), P(x, y + 20), P(x + 12, y + 9), P(x, y + 12), P(x - 12, y + 9), lip))
    elif kind == "small":            # a tiny held-in smile (shy)
        o.append(line("M %s Q %s %s" % (P(x - 11, y + 3), P(x, y + 11), P(x + 11, y + 3)), INK, 4.5))
    elif kind == "wavy":             # lips pressed, trembling (moved, about to cry-smile)
        o.append(line("M %s q 6 -7 12 0 q 6 7 12 0 q 6 -7 12 0" % P(x - 18, y + 6), INK, 4.5))
    elif kind == "X":
        o.append(line("M %s Q %s %s" % (P(x - 16, y + 2), P(x, y + 8), P(x + 16, y + 2)), INK, 4.5))
        if lip:
            o.append('<path d="M %s Q %s %s Q %s %s Z" fill="%s"/>' % (P(x - 10, y + 8), P(x, y + 17), P(x + 10, y + 8), P(x, y + 10), P(x - 10, y + 8), lip))
    elif kind == "A":
        o.append(line("M %s Q %s %s" % (P(x - 17, y + 4), P(x, y + 6), P(x + 17, y + 4)), INK, 5.5))
        if lip:
            o.append('<path d="M %s Q %s %s Q %s %s Z" fill="%s"/>' % (P(x - 11, y + 8), P(x, y + 16), P(x + 11, y + 8), P(x, y + 10), P(x - 11, y + 8), lip))
    elif kind == "B":
        o.append(_open_mouth(x, y + 4, 38, 2, 9, True, False, 1, lip=lip))
    elif kind == "C":
        o.append(_open_mouth(x, y + 2, 38, 5, 18, True, True, 0, lip=lip))
    elif kind == "D":
        o.append(_open_mouth(x, y, 44, 8, 30, True, True, 0, lip=lip))
    elif kind == "E":
        o.append(_open_mouth(x, y + 2, 30, 9, 22, False, True, -3, lip=lip))
    elif kind == "F":
        o.append(_open_mouth(x, y + 6, 18, 6, 9, False, False, -4))
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="15" ry="13" fill="none" stroke="%s" stroke-width="4" opacity="0.8"/>' % (x, y + 8, lip or "#9a5a50"))
    elif kind == "G":
        o.append(_open_mouth(x, y + 4, 36, 3, 6, True, False, 0))
        o.append(line("M %s Q %s %s" % (P(x - 14, y + 12), P(x, y + 16), P(x + 14, y + 12)), lip or "#9a5a50", 4.5))
    elif kind == "H":
        o.append(_open_mouth(x, y + 2, 36, 6, 20, True, True, 0, tongue_up=True, lip=lip))
    elif kind == "laugh":
        o.append(_open_mouth(x, y - 4, 56, 0, 36, True, True, 8))
    elif kind == "smirk":
        o.append(line("M %s Q %s %s" % (P(x - 18, y + 4), P(x + 6, y + 10), P(x + 24, y - 6)), INK, 4.5))
        o.append(line("M %s Q %s %s" % (P(x + 21, y - 10), P(x + 27, y - 6), P(x + 27, y)), INK, 3))
        if lip:
            o.append('<path d="M %s Q %s %s Q %s %s Z" fill="%s"/>' % (P(x - 8, y + 12), P(x + 4, y + 20), P(x + 14, y + 10), P(x + 4, y + 14), P(x - 8, y + 12), lip))
    elif kind == "grin":
        o.append('<path d="M %s Q %s %s Q %s %s Z" fill="#6b2622" stroke="%s" stroke-width="4.5" stroke-linejoin="round"/>' % (
            P(x - 30, y - 6), P(x, y - 1), P(x + 30, y - 6), P(x, y + 38), P(x - 30, y - 6), INK))
        o.append('<path d="M %s Q %s %s L %s Q %s %s Z" fill="#fff"/>' % (P(x - 24, y - 4), P(x, y), P(x + 24, y - 4), P(x + 19, y + 7), P(x, y + 10), P(x - 19, y + 7)))
        o.append('<path d="M %s Q %s %s Q %s %s Z" fill="#e0817c"/>' % (P(x - 13, y + 28), P(x, y + 17), P(x + 13, y + 28), P(x, y + 33), P(x - 13, y + 28)))
    elif kind == "o":
        o.append('<ellipse cx="%.1f" cy="%.1f" rx="12" ry="17" fill="#6b2622" stroke="%s" stroke-width="4.5"/>' % (x, y + 8, INK))
    elif kind == "pout":
        o.append(line("M %s Q %s %s" % (P(x - 15, y + 10), P(x, y - 3), P(x + 15, y + 10)), INK, 4.5))
        if lip:
            o.append('<path d="M %s Q %s %s Q %s %s Z" fill="%s"/>' % (P(x - 9, y + 13), P(x, y + 21), P(x + 9, y + 13), P(x, y + 15), P(x - 9, y + 13), lip))
    return "".join(o)


EYES = ["open", "half", "closed", "happy", "wide", "look_l", "look_r", "wink", "soft", "down", "sparkle", "teary"]
MOUTHS = ["X", "A", "B", "C", "D", "E", "F", "G", "H", "smile", "grin", "laugh", "o", "pout", "smirk", "small", "wavy"]


# ------------------------------------------------------------------ hands (hand units: hanging down +y from the wrist, thumb on -x)
def _hand_geometry(shape):
    if shape == "relax":
        palm = "M -40 -8 C -46 30 -50 74 -46 108 C -28 122 26 122 46 106 C 50 72 48 30 42 -8 Z"
        fingers = [((-31, 104), (-36, 162), 12.5, 11), ((-10, 112), (-12, 176), 13, 11.5), ((11, 110), (10, 170), 12.5, 11), ((30, 100), (30, 152), 11, 10)]
        thumb = [((-36, 34), (-56, 84), 16, 14), ((-56, 84), (-46, 120), 14, 12)]
        return palm, fingers, thumb, ["M -26 132 q 12 7 24 0", "M -2 140 q 12 7 24 0", "M 20 132 q 10 6 20 0"]
    if shape == "palm":
        palm = "M -42 -6 C -56 30 -60 70 -52 100 C -30 120 32 120 54 98 C 62 66 56 28 44 -6 Z"
        fingers = [((-36, 98), (-48, 140), 13, 12), ((-12, 108), (-16, 156), 13.5, 12.5), ((12, 108), (14, 152), 13, 12), ((34, 96), (44, 134), 11.5, 10.5)]
        thumb = [((40, 30), (72, 70), 16, 14), ((72, 70), (78, 104), 14, 12)]
        return palm, fingers, thumb, ["M -40 70 C -10 58 20 58 44 66", "M -38 50 C -14 40 10 42 30 50", "M 30 20 C 8 40 4 70 10 96"]
    if shape == "point":
        palm = "M -40 -8 C -46 26 -48 64 -44 94 C -26 108 26 108 44 92 C 48 62 48 26 42 -8 Z"
        fingers = [((-30, 92), (-34, 200), 12.5, 10.5), ((-6, 100), (-6, 120), 13, 13), ((14, 98), (14, 116), 12.5, 12.5), ((32, 90), (32, 106), 11, 11)]
        thumb = [((-36, 34), (-30, 80), 16, 14), ((-30, 80), (0, 96), 14, 12)]
        return palm, fingers, thumb, ["M -18 116 L 40 112"]
    if shape == "aim":
        palm = "M -42 -8 C -48 26 -50 66 -46 96 C -28 112 28 112 46 94 C 50 62 48 26 42 -8 Z"
        fingers = [((-12, 96), (-14, 128), 18, 20), ((10, 100), (10, 120), 13.5, 13.5), ((28, 96), (28, 114), 12, 12), ((-34, 90), (-34, 106), 11, 11)]
        thumb = [((-40, 36), (-40, 80), 16, 14), ((-40, 80), (-30, 104), 14, 12.5)]
        return palm, fingers, thumb, ["M -2 108 L 40 104", "M -23 140 a 9 7 0 1 0 18 0 a 9 7 0 1 0 -18 0"]
    if shape == "fist":
        palm = "M -42 -8 C -48 26 -50 66 -46 96 C -28 112 28 112 46 94 C 50 62 48 26 42 -8 Z"
        fingers = [((-30, 96), (-30, 118), 13, 13), ((-9, 102), (-9, 124), 13.5, 13.5), ((12, 100), (12, 122), 13, 13), ((31, 92), (31, 112), 11.5, 11.5)]
        thumb = [((-38, 36), (-34, 84), 16, 14), ((-34, 84), (4, 100), 14, 12.5)]
        return palm, fingers, thumb, ["M -40 108 L 40 104", "M -20 96 l 0 22", "M 2 100 l 0 22", "M 22 98 l 0 20"]
    if shape == "namaste":            # flat hand from the side, fingers together
        palm = "M -30 -8 C -36 30 -38 80 -34 112 C -20 124 20 124 32 110 C 36 78 36 30 30 -8 Z"
        fingers = [((-16, 108), (-18, 200), 15, 12), ((10, 108), (8, 196), 15, 12)]
        thumb = [((-28, 30), (-40, 84), 14, 12)]
        return palm, fingers, thumb, ["M -4 120 L -5 196"]
    palm = "M -40 -8 C -46 30 -52 76 -50 116 C -30 128 30 128 52 112 C 54 74 50 30 42 -8 Z"
    fingers = [((-34, 112), (-38, 196), 12.5, 10), ((-11, 120), (-11, 222), 13, 10.5), ((12, 118), (15, 210), 12.5, 10), ((33, 108), (40, 180), 11, 9)]
    thumb = [((-36, 34), (-62, 92), 16, 14), ((-62, 92), (-54, 134), 14, 11.5)]
    return palm, fingers, thumb, []


HAND_SHAPES = ("relax", "palm", "point", "fist", "aim", "namaste")


def hand(w, ang, k, skin, shade, shape="open", side="l", bangles=(), mehendi=False, ring=None, nails=None, kalava=False, width=0.85):
    """a cartoon hand at wrist w pointing along ang (fk degrees, 0 = down), k = size; side l/r = whose hand (the thumb
    sits on the body side). bangles = [(colour, half-width, height)]"""
    palm, fingers, thumb, marks = _hand_geometry(shape)
    shapes = [d_(palm)]
    for a_, b_, ra, rb in thumb + fingers:
        shapes += limb(a_, b_, ra, rb)
    s = [part(shapes, skin, shade, 5.0 / k, 7, (0.6, -0.8))]
    ink = 3.2 / k
    if shape == "open":
        for (a_, b_, _, _), (a2, b2, _, _) in zip(fingers[:-1], fingers[1:]):
            s.append(line("M %s L %s" % (P((a_[0] + a2[0]) / 2, max(a_[1], a2[1]) + 18), P((b_[0] + b2[0]) / 2, min(b_[1], b2[1]) - 6)), INK, ink))
        s.append(line("M -24 70 C -28 96 -36 116 -45 128", INK, ink))
    elif shape in ("relax", "palm"):
        for (a_, b_, _, _), (a2, b2, _, _) in zip(fingers[:-1], fingers[1:]):
            s.append(line("M %s L %s" % (P((a_[0] + a2[0]) / 2, max(a_[1], a2[1]) + 14), P((b_[0] + b2[0]) / 2, min(b_[1], b2[1]) - 2)), INK, ink * 0.9))
        if shape == "relax":
            s.append(line("M -26 66 C -30 88 -36 104 -42 114", INK, ink))
    for m_ in marks:
        s.append(line(m_, INK if shape in ("fist", "point", "aim", "namaste") else shade, ink * (1.0 if shape in ("fist", "point", "aim") else 0.85),
                      'opacity="0.85"'))
    if shape in ("open", "relax", "point"):
        for i, (a_, b_, ra, rb) in enumerate(fingers):
            if shape == "point" and i:
                continue
            nx_, ny_ = lerp(a_, b_, 0.9)
            s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity="%.2f"/>' % (nx_, ny_, rb * 0.6, rb * 0.8, nails or "#ffffff", 0.8 if nails else 0.35))
    if shape == "palm":
        s.append('<path d="%s" fill="#ffffff" opacity="0.18"/>' % palm)
    if mehendi and shape in ("open", "palm", "relax", "namaste"):
        m = "#9a3f1a"
        s.append('<g fill="none" stroke="%s" stroke-width="%.1f"><circle cx="2" cy="58" r="24"/><path d="M -36 16 C -12 26 14 26 38 14"/></g><circle cx="2" cy="58" r="10" fill="%s"/>'
                 % (m, ink * 0.9, m) + "".join('<circle cx="%.1f" cy="%.1f" r="5" fill="%s"/>' % (2 + math.cos(a) * 36, 58 + math.sin(a) * 36, m)
                                               for a in [i * math.pi / 4 for i in range(8)])
                 + "".join('<circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (b_[0], b_[1] - 6, m) for _, b_, _, _ in fingers))
    if ring:
        rx_, ry_ = lerp(fingers[min(2, len(fingers) - 1)][0], fingers[min(2, len(fingers) - 1)][1], 0.3)
        s.append('<rect x="%.1f" y="%.1f" width="30" height="10" rx="5" fill="%s" stroke="%s" stroke-width="3"/>' % (rx_ - 15, ry_ - 5, ring, INK))
    for i, (col, rx, h) in enumerate(bangles):
        s.append('<ellipse cx="0" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" stroke="%s" stroke-width="%.1f"/>' % (-18 + i * h * 1.05, rx, h * 0.55, col, INK, 2.2 / k))
    if kalava:
        s.append('<ellipse cx="0" cy="-12" rx="46" ry="8" fill="#c8102e" stroke="%s" stroke-width="3"/>' % INK)
    a = -math.degrees(math.atan2(math.sin(math.radians(ang)), math.cos(math.radians(ang))))
    sx = k * width * (1 if side == "l" else -1)
    return '<g transform="translate(%.1f %.1f) rotate(%.2f) scale(%.3f %.3f)">%s</g>' % (w[0], w[1], a, sx, k, "".join(s))


# ------------------------------------------------------------------ skeleton (from the approved mockups, toon5.py)
A_POSE = {"ua_l": 12, "fa_l": 7, "ua_r": -12, "fa_r": -7, "th_l": 3, "sh_l": 0, "th_r": -3, "sh_r": 0}


def skeleton(T, male, pose=None):
    """joints of the standing A-pose, ~7 heads: head 0.14 T, shoulders at the neck + 0.017 T, wrists near the crotch"""
    pose = dict(A_POSE, **(pose or {}))
    top = -T
    r_y = top + (0.49 if male else 0.48) * T
    root = (0.0, r_y)
    neck = (0.0, top + (0.15 if male else 0.152) * T)
    j = {"root": root, "neck": neck, "T": T, "male": male, "top": (0.0, top)}
    sw = (0.095 if male else 0.08) * T
    dy = 0.017 * T
    j["sh_l"], j["sh_r"] = (neck[0] + sw, neck[1] + dy), (neck[0] - sw, neck[1] + dy)
    ua, fa = (0.16 * T, 0.14 * T) if male else (0.155 * T, 0.135 * T)
    for s in ("l", "r"):
        j["el_" + s] = fk(j["sh_" + s], pose["ua_" + s], ua)
        j["wr_" + s] = fk(j["el_" + s], pose["fa_" + s], fa)
        j["fa_" + s] = pose["fa_" + s]
    hw = (0.05 if male else 0.055) * T
    th, sh_ = (0.22 * T, 0.22 * T) if male else (0.235 * T, 0.225 * T)
    for s, sx in (("l", 1), ("r", -1)):
        j["hip_" + s] = (sx * hw, r_y)
        j["kn_" + s] = fk(j["hip_" + s], pose["th_" + s], th)
        j["an_" + s] = fk(j["kn_" + s], pose["sh_" + s], sh_)
    j["head_k"] = 0.14 * T / (300 if male else 266)
    j["head"] = fk(neck, 180, (0.028 if male else 0.013) * T + 100 * j["head_k"])
    return j


class Body:
    """one character: skeleton + colours. hk = hand size (hand units -> drawing units)"""

    def __init__(self, male, T, skin, skin_sh, hair, hair_sh, hair_hi, iris, lip=None, hk=None):
        self.male, self.T, self.u = male, T, T / 100
        self.skin, self.skin_sh = skin, skin_sh
        self.hair, self.hair_sh, self.hair_hi = hair, hair_sh, hair_hi
        self.iris, self.lip = iris, lip
        self.j = skeleton(T, male)
        u = self.u
        self.R_ARM = (1.9 * u, 1.55 * u, 1.15 * u) if male else (1.45 * u, 1.12 * u, 0.85 * u)
        self.R_LEG = (3.7 * u, 2.7 * u, 2.25 * u) if male else (2.6 * u, 1.8 * u, 1.15 * u)
        self.hk = hk or (0.46 if male else 0.37) * T / (1000 if male else 910)

    def head(self, inner, extra=""):
        hx, hy = self.j["head"]
        return '<g transform="translate(%.1f,%.1f) scale(%.4f)">%s</g>%s' % (hx, hy, self.j["head_k"], inner, extra)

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
