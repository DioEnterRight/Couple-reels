"""Set kit: the backgrounds and props, drawn by code in the SAME chibi style as the characters
(warm dark-brown ink outline, flat colours, one shade tone, soft highlights, rounded cute shapes).

Everything is drawn in METRES (an SVG viewBox in metres), so line widths and sizes stay true to the 3D stage
(tools/stage3d.py). Textures = flat surfaces (walls, floors, sky); sprites = cut-out props that face the camera.
Original designs only: no logos, no real brands, no animals or animal motifs anywhere.
"""
import io
import math
import os
import random
import re

import cairosvg
from PIL import Image

INK = "#3b2620"
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(REPO, "assets", "sets")
LW = 0.022            # default outline (m) for architecture
LWS = 0.012           # outline for props
_uid = [0]


def uid(p="s"):
    _uid[0] += 1
    return "%s%d" % (p, _uid[0])


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, k):
    ra, rb = hexrgb(a), hexrgb(b)
    return "#%02x%02x%02x" % tuple(int(ra[i] + (rb[i] - ra[i]) * k) for i in range(3))


def darker(h, k=0.15):
    return mix(h, "#000000", k)


def lighter(h, k=0.25):
    return mix(h, "#ffffff", k)


class Canvas:
    """SVG in metres: (0, 0) top-left, x right, y DOWN (texture space). ppm = output pixels per metre."""

    def __init__(self, w, h, ppm, lwk=1.0):
        self.w, self.h, self.ppm, self.lwk = w, h, ppm, lwk       # lwk scales every outline (stroke-width)
        self.defs, self.body = [], []

    def add(self, s):
        self.body.append(s)
        return self

    def d(self, s):
        self.defs.append(s)

    def lin(self, stops, x1=0, y1=0, x2=0, y2=1):
        i = uid("g")
        self.d('<linearGradient id="%s" x1="%s" y1="%s" x2="%s" y2="%s">%s</linearGradient>' % (
            i, x1, y1, x2, y2, "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (o, c, a) for o, c, a in stops)))
        return "url(#%s)" % i

    def rad(self, stops, cx=0.5, cy=0.5, r=0.5):
        i = uid("r")
        self.d('<radialGradient id="%s" cx="%s" cy="%s" r="%s">%s</radialGradient>' % (
            i, cx, cy, r, "".join('<stop offset="%s" stop-color="%s" stop-opacity="%s"/>' % (o, c, a) for o, c, a in stops)))
        return "url(#%s)" % i

    def clip(self, shape):
        i = uid("c")
        self.d('<clipPath id="%s">%s</clipPath>' % (i, shape))
        return 'clip-path="url(#%s)"' % i

    def svg(self):
        W, H = int(round(self.w * self.ppm)), int(round(self.h * self.ppm))
        body = "".join(self.body)
        if self.lwk != 1.0:
            body = re.sub(r'stroke-width="([0-9.]+)"', lambda m: 'stroke-width="%.4f"' % (float(m.group(1)) * self.lwk), body)
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %s %s"><defs>%s</defs>%s</svg>'
                % (W, H, self.w, self.h, "".join(self.defs), body))

    def image(self):
        png = cairosvg.svg2png(bytestring=self.svg().encode())
        return Image.open(io.BytesIO(png)).convert("RGBA")

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im = self.image()
        im.save(path, optimize=True)
        return im


# ---------------------------------------------------------------------------------------------- primitives
def P(d, fill, lw=LW, ink=INK, extra=""):
    """filled, outlined path"""
    st = ' stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"' % (ink, lw) if lw else ""
    return '<path d="%s" fill="%s"%s %s/>' % (d, fill, st, extra)


def R(x, y, w, h, fill, lw=LW, rx=0, ink=INK, extra=""):
    st = ' stroke="%s" stroke-width="%s" stroke-linejoin="round"' % (ink, lw) if lw else ""
    return '<rect x="%.4f" y="%.4f" width="%.4f" height="%.4f" rx="%.4f" fill="%s"%s %s/>' % (x, y, w, h, rx, fill, st, extra)


def E(cx, cy, rx, ry, fill, lw=LW, ink=INK, extra=""):
    st = ' stroke="%s" stroke-width="%s"' % (ink, lw) if lw else ""
    return '<ellipse cx="%.4f" cy="%.4f" rx="%.4f" ry="%.4f" fill="%s"%s %s/>' % (cx, cy, rx, ry, fill, st, extra)


def C(cx, cy, r, fill, lw=LW, ink=INK, extra=""):
    return E(cx, cy, r, r, fill, lw, ink, extra)


def L(x0, y0, x1, y1, col=INK, lw=LW, extra=""):
    return '<path d="M %.4f %.4f L %.4f %.4f" stroke="%s" stroke-width="%s" stroke-linecap="round" fill="none" %s/>' % (x0, y0, x1, y1, col, lw, extra)


def poly(pts):
    return "M " + " L ".join("%.4f %.4f" % p for p in pts) + " Z"


def G(inner, extra=""):
    return "<g %s>%s</g>" % (extra, inner)


def T(x, y, text, size, fill, weight="800", family="Poppins", anchor="middle", stroke=None, lw=0, extra=""):
    st = ' stroke="%s" stroke-width="%s" paint-order="stroke" stroke-linejoin="round"' % (stroke, lw) if stroke else ""
    return ('<text x="%.4f" y="%.4f" font-family="%s" font-weight="%s" font-size="%.4f" fill="%s" text-anchor="%s"%s %s>%s</text>'
            % (x, y, family, weight, size, fill, anchor, st, extra, text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")))


def catenary(x0, y0, x1, y1, sag, n=24):
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def smooth(pts):
    d = "M %.4f %.4f" % pts[0]
    for p in pts[1:]:
        d += " L %.4f %.4f" % p
    return d


# ---------------------------------------------------------------------------------------------- flowers & decor
def flower(x, y, r, petal, centre="#FFC93C", n=5, rot=0.0, lw=None):
    lw = r * 0.16 if lw is None else lw
    s = []
    for i in range(n):
        a = rot + i * 2 * math.pi / n
        px, py = x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55
        s.append('<ellipse cx="%.4f" cy="%.4f" rx="%.4f" ry="%.4f" transform="rotate(%.2f %.4f %.4f)" fill="%s" stroke="%s" stroke-width="%.4f"/>'
                 % (px, py, r * 0.5, r * 0.34, math.degrees(a), px, py, petal, INK, lw))
    s.append(C(x, y, r * 0.3, centre, lw))
    return "".join(s)


def rose(x, y, r, col):
    """round layered bloom (rose / peony) - reads well small"""
    return (C(x, y, r, col, r * 0.14) + P("M %.4f %.4f q %.4f %.4f %.4f 0" % (x - r * 0.6, y + r * 0.1, r * 0.6, -r * 0.7, r * 1.2), "none", r * 0.12, darker(col, 0.3))
            + P("M %.4f %.4f q %.4f %.4f %.4f 0" % (x - r * 0.45, y + r * 0.45, r * 0.45, r * 0.4, r * 0.9), "none", r * 0.1, darker(col, 0.25))
            + C(x - r * 0.3, y - r * 0.35, r * 0.18, lighter(col, 0.45), 0))


def marigold(x, y, r, col="#F39C1F"):
    return C(x, y, r, col, r * 0.22) + C(x, y, r * 0.55, darker(col, 0.12), 0) + C(x - r * 0.3, y - r * 0.3, r * 0.22, lighter(col, 0.4), 0)


def leaf(x, y, l, ang, col="#5FA35A"):
    a = math.radians(ang)
    x1, y1 = x + math.cos(a) * l, y + math.sin(a) * l
    nx, ny = -math.sin(a) * l * 0.32, math.cos(a) * l * 0.32
    mx, my = (x + x1) / 2, (y + y1) / 2
    return P("M %.4f %.4f Q %.4f %.4f %.4f %.4f Q %.4f %.4f %.4f %.4f Z" % (x, y, mx + nx, my + ny, x1, y1, mx - nx, my - ny, x, y), col, l * 0.06)


def garland(x0, y0, x1, y1, sag, r=0.045, cols=("#F39C1F", "#FFC93C"), tassel=0.0, rose_col=None, seed=1):
    """marigold string (catenary) + optional hanging tassels every ~0.6 m"""
    L_ = math.hypot(x1 - x0, y1 - y0)
    n = max(4, int(L_ / (r * 1.6)))
    pts = catenary(x0, y0, x1, y1, sag, n)
    s = []
    for i, (x, y) in enumerate(pts):
        s.append(marigold(x, y, r, cols[i % len(cols)]) if not (rose_col and i % 5 == 2) else rose(x, y, r * 1.15, rose_col))
    if tassel > 0:
        k = max(1, int(L_ / 0.6))
        for j in range(1, k):
            x, y = pts[int(j * n / k)]
            for q in range(int(tassel / (r * 1.6))):
                s.append(marigold(x, y + r * 1.7 * (q + 1), r * 0.85, cols[(q + j) % len(cols)]))
            s.append(rose(x, y + r * 1.7 * (int(tassel / (r * 1.6)) + 1), r, rose_col or "#E8467C"))
    return "".join(s)


def bulbs(x0, y0, x1, y1, sag, n, col="#FFE29A", wire="#4a3a30", r=0.035):
    pts = catenary(x0, y0, x1, y1, sag, n)
    s = ['<path d="%s" stroke="%s" stroke-width="%.4f" fill="none"/>' % (smooth(pts), wire, r * 0.3)]
    for x, y in pts[1:-1]:
        s.append(E(x, y + r * 0.9, r * 0.7, r, col, r * 0.25))
    return "".join(s)


def bunting(x0, y0, x1, y1, sag, n, cols, size=0.32):
    pts = catenary(x0, y0, x1, y1, sag, n * 2)
    s = ['<path d="%s" stroke="%s" stroke-width="%.4f" fill="none"/>' % (smooth(pts), INK, size * 0.06)]
    for i in range(n):
        a, b = pts[2 * i], pts[2 * i + 1]
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        tip = (mx, my + size * 1.1)
        s.append(P(poly([a, b, tip]), cols[i % len(cols)], size * 0.07))
        s.append(P(poly([(a[0] + (b[0] - a[0]) * 0.25, a[1] + 0.04), (b[0] - (b[0] - a[0]) * 0.25, b[1] + 0.04), (mx, my + size * 0.45)]),
                   lighter(cols[i % len(cols)], 0.35), 0))
    return "".join(s)


def drape(x0, x1, y, sag, col, lw=LWS * 2, folds=4):
    """fabric swag hanging between two points (opens downward)"""
    mid = (x0 + x1) / 2
    d = "M %.4f %.4f Q %.4f %.4f %.4f %.4f Q %.4f %.4f %.4f %.4f Q %.4f %.4f %.4f %.4f Z" % (
        x0, y, mid, y + sag * 2.0, x1, y, mid, y + sag * 1.25, x0 + 0.02, y + 0.02, mid, y + sag * 0.9, x0, y)
    s = [P("M %.4f %.4f Q %.4f %.4f %.4f %.4f Q %.4f %.4f %.4f %.4f Z" % (x0, y, mid, y + sag * 2.0, x1, y, mid, y + sag * 0.7, x0, y), col, lw)]
    for i in range(1, folds):
        k = i / folds
        s.append('<path d="M %.4f %.4f Q %.4f %.4f %.4f %.4f" stroke="%s" stroke-width="%.4f" fill="none" opacity="0.5"/>' % (
            x0 + (x1 - x0) * 0.08, y + 0.02, mid, y + sag * (0.7 + 1.3 * k), x1 - (x1 - x0) * 0.08, y + 0.02, darker(col, 0.25), lw * 0.7))
    return "".join(s)


# ---------------------------------------------------------------------------------------------- palace architecture
SAND = {"day": ("#F6D49B", "#EDBD7A", "#D59A57", "#B67A42", "#FFF2D8"),        # face, mid, shade, recess, marble trim
        "night": ("#C98B5A", "#B4764B", "#93603C", "#5A3423", "#E6C79C")}      # moonlit sandstone; windows + lamps glow


def cusped_arch_d(x, base, w, h, k=0.34):
    """Mughal multi-foil arch opening: straight sides, cusped top, point at the apex. y down."""
    sp = base - h + w * 0.55                    # springing line
    r = w / 2
    left, right = x - r, x + r
    top = base - h
    pts = ["M %.4f %.4f" % (left, base), "L %.4f %.4f" % (left, sp)]
    # 3 lobes each side, ending at the apex
    lobes = [(left, sp), (x - r * 0.82, sp - r * 0.55), (x - r * 0.42, sp - r * 0.88), (x, top)]
    for (ax, ay), (bx, by) in zip(lobes[:-1], lobes[1:]):
        cx, cy = (ax + bx) / 2 - (by - ay) * k, (ay + by) / 2 + (bx - ax) * k * -1
        pts.append("Q %.4f %.4f %.4f %.4f" % (cx - (bx - ax) * 0.1, cy, bx, by))
    rl = [(x, top), (x + r * 0.42, sp - r * 0.88), (x + r * 0.82, sp - r * 0.55), (right, sp)]
    for (ax, ay), (bx, by) in zip(rl[:-1], rl[1:]):
        cx, cy = (ax + bx) / 2 + (by - ay) * k * -1, (ay + by) / 2 - (bx - ax) * k
        pts.append("Q %.4f %.4f %.4f %.4f" % (cx + (bx - ax) * 0.1, cy, bx, by))
    pts.append("L %.4f %.4f Z" % (right, base))
    return " ".join(pts)


def arch_opening(x, base, w, h, tod, inner=None, trim=True, glow=False, lw=LW):
    face, mid, shade, rec, mar = SAND[tod]
    d = cusped_arch_d(x, base, w, h)
    s = []
    if trim:
        s.append(P(cusped_arch_d(x, base, w + 0.24, h + 0.16), mar, lw))
    fill = inner or (("#FFCB6B" if glow else rec) if tod == "night" else rec)
    s.append(P(d, fill, lw))
    if not inner:
        s.append(P(cusped_arch_d(x, base, w * 0.78, h * 0.86), darker(fill, 0.12) if not glow else "#FFE3A0", 0))
    return "".join(s)


def dome(x, base, w, h, col, finial="#E8B64C", lw=LW):
    r = w / 2
    d = ("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f Z" % (
        x - r, base, x - r * 1.18, base - h * 0.55, x - r * 0.3, base - h * 0.75, x, base - h,
        x + r * 0.3, base - h * 0.75, x + r * 1.18, base - h * 0.55, x + r, base))
    s = [P(d, col, lw), P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f" % (x + r * 0.15, base - h * 0.95, x + r * 0.7, base - h * 0.6, x + r * 0.8, base - h * 0.3, x + r * 0.55, base), "none", lw * 0.8, darker(col, 0.2))]
    s.append(R(x - r * 1.08, base - 0.02, w * 1.08, h * 0.12, darker(col, 0.08), lw))
    s.append(L(x, base - h, x, base - h - h * 0.35, INK, lw))
    s.append(C(x, base - h - h * 0.12, h * 0.07, finial, lw * 0.8))
    s.append(C(x, base - h - h * 0.26, h * 0.05, finial, lw * 0.8))
    s.append(P("M %.4f %.4f C %.4f %.4f %.4f %.4f %.4f %.4f" % (x - r * 0.55, base - h * 0.25, x - r * 0.65, base - h * 0.55, x - r * 0.35, base - h * 0.75, x - r * 0.1, base - h * 0.85),
               "none", lw * 1.6, lighter(col, 0.35)))
    return "".join(s)


def chhatri(x, base, w, tod, lw=LW):
    """little domed pavilion: plinth, 4 slim pillars with cusped openings, chhajja, dome"""
    face, mid, shade, rec, mar = SAND[tod]
    h = w * 0.85
    s = [R(x - w / 2, base - h * 0.12, w, h * 0.12, mid, lw)]
    s.append(R(x - w / 2 + w * 0.06, base - h * 0.75, w * 0.88, h * 0.63, face, lw))
    for k in (-1, 1):
        s.append(arch_opening(x + k * w * 0.2, base - h * 0.12, w * 0.3, h * 0.52, tod, trim=False, lw=lw * 0.8, glow=tod == "night"))
    s.append(P(poly([(x - w * 0.62, base - h * 0.75), (x + w * 0.62, base - h * 0.75), (x + w * 0.5, base - h * 0.85), (x - w * 0.5, base - h * 0.85)]), mar, lw))
    s.append(dome(x, base - h * 0.85, w * 0.82, h * 0.7, mid, lw=lw))
    return "".join(s)


def jharokha(x, base, w, h, tod, glow=False, lw=LW):
    """projecting balcony window: brackets, cusped window, curved bangaldar roof"""
    face, mid, shade, rec, mar = SAND[tod]
    s = []
    for k in (-1, 1):                                                   # brackets
        s.append(P(poly([(x + k * w * 0.42, base), (x + k * w * 0.3, base + h * 0.22), (x + k * w * 0.22, base)]), shade, lw))
    s.append(R(x - w * 0.55, base - h * 0.06, w * 1.1, h * 0.1, mid, lw))
    s.append(R(x - w * 0.48, base - h * 0.78, w * 0.96, h * 0.74, face, lw))
    s.append(arch_opening(x, base - h * 0.06, w * 0.62, h * 0.62, tod, trim=False, glow=glow, lw=lw * 0.8))
    s.append(P("M %.4f %.4f Q %.4f %.4f %.4f %.4f L %.4f %.4f Q %.4f %.4f %.4f %.4f Z" % (
        x - w * 0.62, base - h * 0.74, x, base - h * 1.12, x + w * 0.62, base - h * 0.74, x + w * 0.56, base - h * 0.84, x, base - h * 1.2, x - w * 0.56, base - h * 0.84), mid, lw))
    s.append(C(x, base - h * 1.2, h * 0.05, "#E8B64C", lw * 0.7))
    return "".join(s)


def cornice(x0, x1, y, h, tod, lw=LW, dentil=True):
    face, mid, shade, rec, mar = SAND[tod]
    s = [R(x0, y, x1 - x0, h, mar, lw)]
    if dentil:
        n = int((x1 - x0) / (h * 1.4))
        for i in range(n):
            s.append(R(x0 + i * (x1 - x0) / n + h * 0.25, y + h, h * 0.5, h * 0.55, shade, lw * 0.6))
    return "".join(s)


def merlons(x0, x1, y, h, col, lw=LW):
    n = int((x1 - x0) / (h * 1.2))
    s = []
    for i in range(n):
        cx = x0 + (i + 0.5) * (x1 - x0) / n
        s.append(P("M %.4f %.4f L %.4f %.4f Q %.4f %.4f %.4f %.4f L %.4f %.4f Z" % (cx - h * 0.35, y, cx - h * 0.35, y - h * 0.6, cx, y - h * 1.15, cx + h * 0.35, y - h * 0.6, cx + h * 0.35, y), col, lw * 0.7))
    return "".join(s)


def lit_windows_glow(cv, pts, r=0.9, col="#FFC861", op=0.5):
    g = cv.rad([(0, col, op), (1, col, 0)])
    return "".join(E(x, y, r, r * 0.8, g, 0) for x, y in pts)


# ---------------------------------------------------------------------------------------------- skies
def sky(cv, tod, horizon=1.0, seed=3, clouds=True, moon=True):
    """fills the whole canvas; horizon = fraction of height where the sky meets the ground (y down)"""
    w, h = cv.w, cv.h
    rnd = random.Random(seed)
    if tod == "sunset":                                  # golden hour: warm bands, a big low sun, pink clouds
        cv.add(R(0, 0, w, h, cv.lin([(0, "#3B2E6E", 1), (0.35, "#8E4D8C", 1), (0.62, "#F2786A", 1), (0.85, "#FFB45E", 1),
                                     (1, "#FFE0A3", 1)]), 0))
        sx, sy, sr = w * 0.5, h * horizon * 0.6, h * 0.085        # half set into the sea line (sea_back: 0.62 h)
        cv.add(C(sx, sy, sr * 3.2, cv.rad([(0, "#FFE7A8", 0.75), (0.45, "#FFB45E", 0.35), (1, "#FF9A5E", 0)]), 0))
        cv.add(C(sx, sy, sr, "#FFE9A6", 0) + C(sx, sy, sr * 0.82, "#FFF4CF", 0))
        if clouds:
            for i in range(7):
                cx, cy, s = rnd.uniform(0, w), rnd.uniform(h * 0.12, h * 0.5), rnd.uniform(h * 0.04, h * 0.07)
                cv.add(cloud(cx, cy, s, col="#F7B6C2"))
    elif tod == "day":
        cv.add(R(0, 0, w, h, cv.lin([(0, "#7EC3F0", 1), (0.65, "#BFE4F7", 1), (1, "#FCEBD2", 1)]), 0))
        cv.add(C(w * 0.78, h * 0.18, h * 0.06, cv.rad([(0, "#FFF6D6", 1), (0.5, "#FFF0B8", 0.9), (1, "#FFF0B8", 0)]), 0))
        if clouds:
            for i in range(9):
                cx, cy, s = rnd.uniform(0, w), rnd.uniform(h * 0.06, h * 0.5), rnd.uniform(h * 0.05, h * 0.09)
                cv.add(cloud(cx, cy, s))
    else:
        cv.add(R(0, 0, w, h, cv.lin([(0, "#0E1033", 1), (0.55, "#2A2A63", 1), (0.85, "#5B3E73", 1), (1, "#C47A6A", 1)]), 0))
        for i in range(int(w * h / 3)):
            x, y = rnd.uniform(0, w), rnd.uniform(0, h * 0.8)
            r = rnd.choice([0.03, 0.05, 0.08]) * h / 40
            cv.add(C(x, y, r, "#FFF6D6", 0, extra='opacity="%.2f"' % rnd.uniform(0.4, 1)))
        for i in range(10):
            x, y, r = rnd.uniform(0, w), rnd.uniform(0, h * 0.6), h * 0.008
            cv.add(P("M %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f Z" % (x, y - r * 2.5, x + r * 0.6, y, x, y + r * 2.5, x - r * 0.6, y), "#FFF6D6", 0)
                   + P("M %.4f %.4f L %.4f %.4f L %.4f %.4f L %.4f %.4f Z" % (x - r * 2.5, y, x, y + r * 0.6, x + r * 2.5, y, x, y - r * 0.6), "#FFF6D6", 0))
        if moon:
            mx, my, mr = w * 0.76, h * 0.16, h * 0.045
            cv.add(C(mx, my, mr * 3, cv.rad([(0, "#FFF3C4", 0.35), (1, "#FFF3C4", 0)]), 0))
            i = uid("m")
            cv.d('<mask id="%s"><rect x="0" y="0" width="%s" height="%s" fill="white"/><circle cx="%.4f" cy="%.4f" r="%.4f" fill="black"/></mask>' % (i, w, h, mx + mr * 0.45, my - mr * 0.25, mr * 0.9))
            cv.add('<circle cx="%.4f" cy="%.4f" r="%.4f" fill="#FFF0B8" stroke="%s" stroke-width="%.4f" mask="url(#%s)"/>' % (mx, my, mr, INK, mr * 0.06, i))


def cloud(cx, cy, s, col="#FFFFFF"):
    parts = [(-1.0, 0.25, 0.55), (-0.45, -0.1, 0.75), (0.25, -0.25, 0.85), (0.95, 0.15, 0.6), (0.3, 0.3, 0.6), (-0.5, 0.35, 0.5)]
    d = "".join(C(cx + dx * s, cy + dy * s, r * s, col, s * 0.06) for dx, dy, r in parts)
    inner = "".join(C(cx + dx * s, cy + dy * s, r * s - s * 0.06, col, 0) for dx, dy, r in parts)
    shade = E(cx, cy + s * 0.45, s * 1.4, s * 0.25, "#D9ECF7", 0)
    return d + inner + shade


# ---------------------------------------------------------------------------------------------- props (sprites)
class Sprite(Canvas):
    """a cut-out prop: canvas in metres, transparent background; `h` metres tall, base at the bottom edge"""

    def __init__(self, w, h, ppm=260, lwk=1.0):
        super().__init__(w, h, ppm, lwk)


def save_sprite(sp, name, tod=None):
    path = os.path.join(OUT, "props", "%s%s.png" % (name, "_" + tod if tod else ""))
    im = sp.save(path)
    return os.path.relpath(path, REPO), sp.w, sp.h, im
