"""Post pass that turns raw renders into the finished LOOK (runs between the renderer and finish.py).

  python3 tools/fx.py out/<id>/plan.json out/<id>/frames out/<id>/fxframes [--first N --last M]

Per frame: foreground decor with parallax (garlands, fairy lights, bunting, retro marquee bulbs, light beams,
chandelier bokeh) -> ambient particles (petals, sparkles, bokeh, confetti drift) -> per-beat cues (confetti,
fireworks, petal_shower, sparkle_burst, light_sweep) -> glow -> colour grade -> vignette -> camera roll / handheld
shake -> transitions (whip / flash / zoom). The look per event lives in data/look.json.
Both languages share these frames (run once, then finish.py twice). Deterministic: frame N always looks the same,
so chunks can render in parallel. No animals in any effect.
"""
import argparse
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera  # noqa: E402
from common import load, read_json  # noqa: E402

W, H = 1080, 1920
PAD = 120          # decor sprites are larger than the frame so the camera parallax can slide them


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def catenary(x0, y0, x1, y1, sag, n):
    return [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]


def glow_of(layer, r=10, k=1.0):
    g = layer.filter(ImageFilter.GaussianBlur(r))
    if k != 1.0:
        g.putalpha(g.getchannel("A").point(lambda v: min(255, int(v * k))))
    return g


# ------------------------------------------------------------------ decor sprites
def decor_sprite(name, t):
    """RGBA (W+2PAD, H+2PAD) for this decor at time t (some decor animates: beams sweep, bulbs chase)"""
    im = Image.new("RGBA", (W + 2 * PAD, H + 2 * PAD), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rnd = random.Random(name)
    if name == "marigold_garlands":
        for (x0, x1, sag, y0) in ((-40, 560, 170, 60), (640, 1340, 150, 50)):
            for i, (x, y) in enumerate(catenary(x0, y0, x1, y0 + 10, sag, 46)):
                col = (247, 160, 30) if i % 3 else (255, 205, 60)
                d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=col + (255,), outline=(190, 105, 20, 255), width=3)
        for x in range(0, W + 2 * PAD, 150):                   # toran strings along the top edge
            L = 160 + 70 * math.sin(x * 0.7)
            for j in range(int(L // 26)):
                y = 40 + j * 26
                col = (247, 160, 30) if j % 2 else (255, 236, 200)
                d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=col + (255,), outline=(190, 105, 20, 255), width=2)
            d.ellipse([x - 9, 40 + L - 6, x + 9, 40 + L + 26], fill=(214, 66, 72, 255))
    elif name == "rose_strings":
        for x in (40, 150, 1150, 1260):
            L = 620 if x in (40, 1260) else 460
            for j in range(int(L // 30)):
                y = j * 30
                col = (246, 190, 200) if j % 2 else (255, 250, 244)
                d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col + (255,), outline=(200, 120, 140, 255), width=2)
    elif name in ("fairy_lights", "marquee_bulbs"):
        rows = [(-20, 80, 1340, 100, 120), (-20, 190, 1340, 210, 90)] if name == "fairy_lights" else [(-20, 100, 1340, 100, 0)]
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for (x0, y0, x1, y1, sag) in rows:
            pts = catenary(x0, y0, x1, y1, sag, 60)
            ld.line(pts, fill=(60, 40, 30, 200), width=3)
            for i, (x, y) in enumerate(pts[::2]):
                if name == "marquee_bulbs":
                    on = 0.55 + 0.45 * math.sin(t * 6 - i * 0.9)          # chasing lights
                    r, col = 14, (255, int(214 + 30 * on), int(150 + 60 * on), int(150 + 105 * on))
                else:
                    on = 0.7 + 0.3 * math.sin(t * 2.3 + i * 1.7)
                    r, col = 7, (255, 226, 160, int(180 + 75 * on))
                ld.ellipse([x - r, y - r, x + r, y + r], fill=col)
        if name == "marquee_bulbs":                                 # bulbs down both sides too (retro stage frame)
            for side in (PAD + 30, W + PAD - 30):
                for j in range(15):
                    y = 180 + j * 64
                    on = 0.55 + 0.45 * math.sin(t * 6 - j * 0.9)
                    ld.ellipse([side - 13, y - 13, side + 13, y + 13], fill=(255, 220, 160, int(150 + 105 * on)))
        im.alpha_composite(glow_of(lay, 14, 1.6))
        im.alpha_composite(lay)
    elif name in ("bunting", "bunting_color"):
        cols = ([(44, 62, 117), (183, 163, 217), (255, 255, 255), (255, 122, 61)] if name == "bunting"
                else [(232, 70, 124), (255, 201, 60), (43, 179, 165), (255, 122, 61), (123, 92, 255), (189, 230, 207)])
        for (x0, y0, x1, y1, sag) in ((-30, 60, 700, 110, 150), (560, 100, 1360, 50, 140)):
            pts = catenary(x0, y0, x1, y1, sag, 22)
            d.line(pts, fill=(90, 70, 60, 230), width=3)
            for i in range(len(pts) - 1):
                (ax, ay), (bx, by) = pts[i], pts[i + 1]
                d.polygon([(ax, ay), (bx, by), ((ax + bx) / 2, (ay + by) / 2 + 52)], fill=cols[i % len(cols)] + (245,), outline=(70, 50, 40, 200))
    elif name == "tassels":
        cols = [(232, 70, 124), (255, 201, 60), (43, 179, 165), (255, 122, 61), (123, 92, 255)]
        for k, x in enumerate(range(60, W + 2 * PAD, 170)):
            L = 150 + 60 * ((k * 7) % 3)
            c = cols[k % len(cols)]
            d.line([(x, 0), (x, L)], fill=(90, 70, 60, 220), width=2)
            d.ellipse([x - 16, L, x + 16, L + 32], fill=c + (255,))
            d.polygon([(x - 12, L + 28), (x + 12, L + 28), (x + 18, L + 90), (x - 18, L + 90)], fill=c + (235,))
    elif name == "spot_beams":
        lay = Image.new("RGBA", ((W + 2 * PAD) // 4, (H + 2 * PAD) // 4), (0, 0, 0, 0))   # drawn small, blurred, upscaled
        ld = ImageDraw.Draw(lay)
        for (ox, ph) in ((80, 0.0), (W + 2 * PAD - 80, 1.9)):
            a = math.radians(90 + (1 if ox < 600 else -1) * (20 + 14 * math.sin(t * 0.8 + ph)))
            L = 2300
            for wdeg, al in ((9, 26), (5, 34)):
                w = math.radians(wdeg)
                p1 = (ox + L * math.cos(a - w), L * math.sin(a - w))
                p2 = (ox + L * math.cos(a + w), L * math.sin(a + w))
                ld.polygon([(ox / 4, -3), (p1[0] / 4, p1[1] / 4), (p2[0] / 4, p2[1] / 4)], fill=(255, 240, 210, al))
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)).resize(im.size, Image.BILINEAR))
    elif name == "chandelier_bokeh":
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        for i in range(16):
            x = rnd.uniform(0, W + 2 * PAD)
            y = rnd.uniform(0, 460) if i % 3 else rnd.uniform(0, 300)
            r = rnd.uniform(26, 70)
            a = int(60 + 50 * (0.5 + 0.5 * math.sin(t * 1.3 + i)))
            ld.ellipse([x - r, y - r, x + r, y + r], fill=(255, 214, 150, a), outline=(255, 236, 190, a + 30), width=3)
        im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(5)))
    return im


STATIC = {"marigold_garlands", "rose_strings", "bunting", "bunting_color", "tassels"}
_SPR = {}


def decor(name, t):
    key = (name, 0.0 if name in STATIC else round(t * 15) / 15)          # animated decor: 15 updates a second
    if key not in _SPR:
        if len(_SPR) > 12:
            for k in [k for k in _SPR if k[0] not in STATIC]:
                del _SPR[k]
        _SPR[key] = decor_sprite(name, key[1])
    return _SPR[key]


# ------------------------------------------------------------------ particles (analytic: position = f(t), no state)
def petal(d, x, y, s, ang, col):
    c, sn = math.cos(ang), math.sin(ang)
    pts = [(0, -s), (s * 0.55, 0), (0, s * 0.9), (-s * 0.55, 0)]
    d.polygon([(x + px * c - py * sn, y + px * sn + py * c) for px, py in pts], fill=col)


def star(d, x, y, r, col):
    d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22),
               (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=col)


def heart_shape(d, x, y, r, col):
    """a filled heart centred at (x, y), r = half width"""
    d.ellipse([x - r, y - r * 0.9, x + r * 0.05, y + r * 0.15], fill=col)
    d.ellipse([x - r * 0.05, y - r * 0.9, x + r, y + r * 0.15], fill=col)
    d.polygon([(x - r * 0.97, y - r * 0.25), (x + r * 0.97, y - r * 0.25), (x, y + r * 1.05)], fill=col)


def lips(d, x, y, s, col, a):
    """a little kiss mark (two lips, cute) at (x, y), size s"""
    c = col + (a,)
    d.chord([x - s, y - s * 0.55, x, y + s * 0.15], 180, 360, fill=c)
    d.chord([x, y - s * 0.55, x + s, y + s * 0.15], 180, 360, fill=c)
    d.polygon([(x - s, y - s * 0.2), (x + s, y - s * 0.2), (x + s * 0.6, y), (x - s * 0.6, y)], fill=c)
    d.chord([x - s * 0.95, y - s * 0.45, x + s * 0.95, y + s * 0.75], 0, 180, fill=c)
    d.line([(x - s * 0.8, y - s * 0.02), (x + s * 0.8, y - s * 0.02)], fill=(120, 10, 40, a), width=max(2, int(s * 0.08)))


def particles(layer, kind, n, t, palette):
    d = ImageDraw.Draw(layer)
    rnd = random.Random(kind)
    for i in range(n):
        x0, y0 = rnd.uniform(0, W), rnd.uniform(0, H)
        sp, ph, sz = rnd.uniform(0.6, 1.4), rnd.uniform(0, 6.28), rnd.uniform(0.6, 1.4)
        if kind.startswith("petals"):
            cols = ([(246, 160, 180), (255, 236, 240), (240, 120, 150)] if kind == "petals_rose"
                    else [hexrgb(c) for c in palette] + [(255, 255, 255)])
            y = (y0 + t * 120 * sp) % (H + 60) - 30
            x = x0 + 40 * math.sin(t * 1.2 * sp + ph)
            petal(d, x, y, 11 * sz, t * 2 * sp + ph, cols[i % len(cols)] + (230,))
        elif kind.startswith("sparkles"):
            tw = max(0.0, math.sin(t * 3.1 * sp + ph))
            if tw > 0.15:
                col = (255, 226, 140) if kind == "sparkles_gold" else (255, 255, 255)
                star(d, x0, y0 * 0.75, 9 * sz * tw, col + (int(255 * tw),))
        elif kind.startswith("bokeh"):
            y = (y0 - t * 18 * sp) % H
            a = int(70 + 60 * math.sin(t * 1.5 * sp + ph))
            r = 18 * sz + 10
            d.ellipse([x0 - r, y - r, x0 + r, y + r], fill=(255, 210, 140, max(0, a)))
        elif kind == "hearts_float":                            # small hearts rising slowly (Valentine sets)
            y = (y0 - t * 60 * sp) % (H + 80) - 40
            x = x0 + 24 * math.sin(t * 1.1 * sp + ph)
            a = int(110 + 70 * math.sin(t * 1.7 * sp + ph))
            r = 9 + 8 * sz
            heart_shape(d, x, y, r, [(255, 92, 140), (255, 170, 196), (255, 255, 255)][i % 3] + (max(0, a),))
        elif kind == "snow":                                    # soft snowflakes falling (Christmas)
            y = (y0 + t * 70 * sp) % (H + 40) - 20
            x = x0 + 30 * math.sin(t * 0.9 * sp + ph)
            r = 3 + 4 * sz
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 200))
        elif kind == "kites":                                   # little kites drifting across the top of the sky
            x = (x0 + t * 22 * sp) % (W + 120) - 60
            y = y0 * 0.3 + 14 * math.sin(t * 1.3 * sp + ph)
            s_ = 16 + 10 * sz
            col = [(255, 62, 138), (255, 210, 63), (46, 196, 182), (58, 134, 255), (255, 153, 51), (19, 136, 8)][i % 6]
            a_ = math.radians(10 * math.sin(t * 1.7 * sp + ph))
            pts = [(0, -s_), (s_ * 0.8, 0), (0, s_), (-s_ * 0.8, 0)]
            d.polygon([(x + px * math.cos(a_) - py * math.sin(a_), y + px * math.sin(a_) + py * math.cos(a_)) for px, py in pts], fill=col + (220,))
            d.line([(x, y + s_), (x + 30 * math.sin(ph), y + s_ + 140)], fill=(240, 180, 200, 120), width=2)
        elif kind == "confetti_drift":
            cols = [hexrgb(c) for c in palette]
            y = (y0 + t * 90 * sp) % (H + 40) - 20
            x = x0 + 30 * math.sin(t * 1.6 * sp + ph)
            a = t * 4 * sp + ph
            w, h = 10 * sz, 5 * sz
            c, s = math.cos(a), math.sin(a) * abs(math.cos(t * 3 + ph))
            d.polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in ((-w, -h), (w, -h), (w, h), (-w, h))],
                      fill=cols[i % len(cols)] + (235,))


def cue_layer(layer, kind, dt, palette, seed):
    """one-off effects, dt = seconds since the cue"""
    d = ImageDraw.Draw(layer)
    rnd = random.Random(seed)
    if kind == "confetti":
        cols = [hexrgb(c) for c in palette] + [(255, 255, 255), (255, 214, 90)]
        for i in range(160):
            ang, v = rnd.uniform(-2.6, -0.5), rnd.uniform(900, 1700)
            if dt > 3.2:
                break
            ox = W * (0.25 if i % 2 else 0.75)
            x = ox + math.cos(ang) * v * dt * (1 if i % 2 else -1) * 0.6
            y = H * 0.95 + math.sin(ang) * v * dt + 900 * dt * dt
            if y > H + 40:
                continue
            a = dt * 9 + i
            c, s = math.cos(a), math.sin(a)
            d.polygon([(x + px * c - py * s, y + px * s + py * c) for px, py in ((-11, -6), (11, -6), (11, 6), (-11, 6))],
                      fill=cols[i % len(cols)] + (255,))
    elif kind == "fireworks":
        for b in range(3):
            u = dt - b * 0.45
            if u < 0 or u > 1.6:
                continue
            cx, cy = W * (0.25 + 0.25 * b), H * (0.12 + 0.06 * (b % 2))
            col = [(255, 214, 120), (255, 140, 170), (170, 220, 255)][b % 3]
            fade = max(0.0, 1 - u / 1.6)
            R = 260 * (1 - (1 - min(1.0, u / 0.9)) ** 3)
            for k in range(36):
                ang = 2 * math.pi * k / 36
                x, y = cx + math.cos(ang) * R, cy + math.sin(ang) * R + 60 * u * u
                d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=col + (int(255 * fade),))
                x2, y2 = cx + math.cos(ang) * R * 0.82, cy + math.sin(ang) * R * 0.82 + 60 * u * u
                d.line([(x2, y2), (x, y)], fill=col + (int(160 * fade),), width=3)
    elif kind == "petal_shower":
        for i in range(90):
            x0, sp, off = rnd.uniform(0, W), rnd.uniform(0.8, 1.5), rnd.uniform(-300, 0)
            y = -60 + dt * 520 * sp + off
            if dt > 4 or y < -40 or y > H:
                continue
            petal(d, x0 + 50 * math.sin(dt * 2 + i), y, 10 + 7 * ((i * 37) % 10) / 10, dt * 3 + i,
                  [(246, 160, 180), (255, 236, 240), (247, 160, 30), (214, 66, 72)][i % 4] + (240,))
    elif kind == "sparkle_burst":
        fade = max(0.0, 1 - dt / 1.2)
        for i in range(70):
            ang, v = rnd.uniform(0, 6.28), rnd.uniform(200, 700)
            if fade > 0:
                star(d, W / 2 + math.cos(ang) * v * dt, H * 0.45 + math.sin(ang) * v * dt, 14 * fade + 4, (255, 230, 150, int(255 * fade)))
    elif kind == "hearts":
        for i in range(26):
            x0, sp, off = rnd.uniform(W * 0.1, W * 0.9), rnd.uniform(0.7, 1.3), rnd.uniform(0, 500)
            y = H * 0.85 - dt * 420 * sp - off * 0.2 + rnd.uniform(0, 200)
            if dt > 3.0 or y < -60:
                continue
            fade = max(0.0, min(1.0, 3.0 - dt)) * max(0.0, min(1.0, (y - H * 0.40) / (H * 0.15)))   # gone before
            if fade <= 0:                                                                          # the faces
                continue
            r = 18 + 14 * ((i * 37) % 10) / 10
            x = x0 + 40 * math.sin(dt * 3 + i)
            col = [(255, 92, 140), (255, 160, 190), (232, 70, 124), (255, 255, 255)][i % 4] + (int(235 * fade),)
            d.ellipse([x - r, y - r, x, y], fill=col)
            d.ellipse([x, y - r, x + r, y], fill=col)
            d.polygon([(x - r, y - r * 0.45), (x + r, y - r * 0.45), (x, y + r * 0.9)], fill=col)
    elif kind == "heart_burst" and dt < 1.6:                   # hearts burst out of the middle and float off
        fade = max(0.0, 1 - max(0.0, dt - 0.8) / 0.8)
        for i in range(34):
            ang, v = rnd.uniform(0, 6.283), rnd.uniform(420, 1150)
            e = 1 - (1 - min(1.0, dt / 0.9)) ** 3
            x = W / 2 + math.cos(ang) * v * e * 0.75
            y = H * 0.42 + math.sin(ang) * v * e * 0.75 - 120 * dt
            r = (16 + 22 * ((i * 37) % 10) / 10) * (0.4 + 0.6 * min(1.0, dt / 0.25))
            col = [(255, 60, 110), (255, 150, 185), (232, 40, 90), (255, 255, 255)][i % 4]
            heart_shape(d, x, y, r, col + (int(240 * fade),))
        if dt < 0.5:                                           # one big heart pops in the centre first
            k = math.sin(math.pi * dt / 0.5)
            heart_shape(d, W / 2, H * 0.42, 60 + 160 * k, (255, 70, 120, int(200 * k)))
    elif kind == "rose_rain":                                   # red and pink rose petals falling (4 s)
        for i in range(140):
            x0, sp, off = rnd.uniform(0, W), rnd.uniform(0.7, 1.4), rnd.uniform(-500, 0)
            y = -60 + dt * 430 * sp + off
            if dt > 4.5 or y < -40 or y > H:
                continue
            col = [(200, 16, 46), (224, 40, 79), (242, 141, 178), (176, 13, 40)][i % 4]
            petal(d, x0 + 60 * math.sin(dt * 1.6 + i), y, 11 + 8 * ((i * 37) % 10) / 10, dt * 2.4 + i, col + (240,))
    elif kind == "kiss_pop" and dt < 2.0:                       # little kiss marks pop around the top of the frame
        for i in range(7):
            t0 = i * 0.12
            u = dt - t0
            if u < 0:
                continue
            x, y = W * (0.12 + 0.76 * ((i * 0.37) % 1)), H * (0.12 + 0.2 * ((i * 0.61) % 1))
            sc = min(1.0, u / 0.18) * (1.0 + 0.15 * math.sin(min(1.0, u / 0.18) * math.pi))
            a = int(235 * max(0.0, min(1.0, (2.0 - dt) / 0.6)))
            lips(d, x, y, 46 * sc, (214, 20, 70), a)
    elif kind == "love_frame" and dt < 3.0:                     # pink glow round the edges + hearts along the border
        a = max(0.0, min(1.0, dt / 0.3)) * max(0.0, min(1.0, (3.0 - dt) / 0.6))
        fr = Image.new("RGBA", (W // 8, H // 8), (0, 0, 0, 0))
        ImageDraw.Draw(fr).rectangle([0, 0, W // 8 - 1, H // 8 - 1], outline=(255, 105, 160, int(150 * a)), width=9)
        layer.alpha_composite(fr.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR))
        n = 22
        for i in range(n):
            u = (i / n + dt * 0.05) % 1.0
            if u < 0.25:
                x, y = W * u * 4, 40
            elif u < 0.5:
                x, y = W - 40, H * (u - 0.25) * 4
            elif u < 0.75:
                x, y = W * (1 - (u - 0.5) * 4), H - 40
            else:
                x, y = 40, H * (1 - (u - 0.75) * 4)
            heart_shape(d, x, y, 20 + 6 * math.sin(dt * 5 + i), (255, 80, 140, int(230 * a)) if i % 2 else (255, 255, 255, int(220 * a)))
    elif kind == "gulal" and dt < 2.2:                          # Holi: clouds of colour powder burst from the edges
        fade = max(0.0, min(1.0, (2.2 - dt) / 1.0))                # and the bottom - never over the faces (they talk)
        cl = Image.new("RGBA", (W // 6, H // 6), (0, 0, 0, 0))
        cd = ImageDraw.Draw(cl)
        cols = [(255, 62, 138), (255, 210, 63), (46, 196, 182), (58, 134, 255), (131, 56, 236), (251, 86, 7)]
        e = 1 - (1 - min(1.0, dt / 0.7)) ** 2
        for i in range(14):
            side = -1 if i % 2 else 1
            ox = W * (0.5 + side * rnd.uniform(0.32, 0.55))         # left / right edge
            oy = H * rnd.uniform(0.62, 1.0) if i % 3 else H * rnd.uniform(0.15, 0.6)
            if i % 3 == 0:
                ox = W * (0.5 + side * rnd.uniform(0.42, 0.58))     # the high puffs stay at the very edge
            x, y = ox + side * 120 * e, oy - 70 * dt
            r = (70 + 110 * e) * rnd.uniform(0.7, 1.15)
            cd.ellipse([(x - r) / 6, (y - r) / 6, (x + r) / 6, (y + r) / 6], fill=cols[i % 6] + (int(120 * fade),))
        layer.alpha_composite(cl.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR))
    elif kind == "tiranga" and dt < 3.2:                        # Republic Day: saffron, white and green confetti
        cols = [(255, 153, 51), (255, 255, 255), (19, 136, 8)]
        for i in range(150):
            ang, v = rnd.uniform(-2.6, -0.5), rnd.uniform(900, 1700)
            ox = W * (0.25 if i % 2 else 0.75)
            x = ox + math.cos(ang) * v * dt * (1 if i % 2 else -1) * 0.6
            y = H * 0.95 + math.sin(ang) * v * dt + 900 * dt * dt
            if y > H + 40:
                continue
            a = dt * 9 + i
            c, s_ = math.cos(a), math.sin(a)
            d.polygon([(x + px * c - py * s_, y + px * s_ + py * c) for px, py in ((-11, -6), (11, -6), (11, 6), (-11, 6))], fill=cols[i % 3] + (255,))
    elif kind == "snow_burst" and dt < 3.0:                     # a flurry of snowflakes (Christmas morning)
        fade = max(0.0, min(1.0, (3.0 - dt) / 0.8))
        for i in range(120):
            x0, sp_, off = rnd.uniform(0, W), rnd.uniform(0.7, 1.4), rnd.uniform(-400, 0)
            y = -40 + dt * 380 * sp_ + off
            if y < -20 or y > H:
                continue
            x = x0 + 40 * math.sin(dt * 2 + i)
            r = 4 + 6 * ((i * 37) % 10) / 10
            d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(230 * fade)))
    elif kind == "speed_lines" and dt < 0.7:
        fade = 1 - dt / 0.7
        cx, cy = W / 2, H * 0.42
        for i in range(70):
            ang = rnd.uniform(0, 6.283)
            r0 = rnd.uniform(0.42, 0.55) * H
            r1 = r0 + rnd.uniform(0.25, 0.5) * H
            w = rnd.randint(3, 9)
            d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0), (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
                   fill=(255, 255, 255, int(200 * fade)), width=w)
    elif kind == "light_sweep" and dt < 1.0:
        x = -400 + dt * (W + 800)
        sw = Image.new("RGBA", (W // 4, H // 4), (0, 0, 0, 0))
        ImageDraw.Draw(sw).polygon([(x / 4, 0), ((x + 220) / 4, 0), ((x - 200) / 4, H / 4), ((x - 420) / 4, H / 4)], fill=(255, 245, 225, 70))
        layer.alpha_composite(sw.filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR))


# ------------------------------------------------------------------ grade / glow / vignette / transitions
_VIG = {}


def vignette_mask(k):
    if k not in _VIG:
        y, x = np.ogrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        _VIG[k] = np.clip(1 - k * np.clip(r - 0.55, 0, None) ** 1.6, 0, 1)[..., None].astype(np.float32)
    return _VIG[k]


def grade(img, g, glow, vig):
    if glow > 0:
        small = img.resize((W // 4, H // 4), Image.BILINEAR)
        bright = small.point(lambda v: max(0, v - 170) * 3)
        bl = bright.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
        img = ImageChops.screen(img, bl.point(lambda v: int(v * glow)))
    a = np.asarray(img).astype(np.float32)
    lift = g.get("lift", 0)
    a = a * (1 - lift / 255.0) + lift
    m = a.mean(axis=2, keepdims=True)
    a = m + (a - m) * g.get("saturation", 1.0)
    a = (a - 128) * g.get("contrast", 1.0) + 128
    w = g.get("warmth", 0.0)
    a[..., 0] *= 1 + w
    a[..., 2] *= 1 - w
    a += np.array(g.get("shadow_tint", [0, 0, 0]), dtype=np.float32) * np.clip((128 - m) / 128, 0, 1)
    if vig > 0:
        a *= vignette_mask(round(vig, 2))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def roll_shake(img, roll, shake):
    if abs(roll) < 0.05 and abs(shake[0]) < 1e-4 and abs(shake[1]) < 1e-4:
        return img
    r = math.radians(abs(roll))
    s = math.cos(r) + math.sin(r) * H / W + 0.01 + 2 * max(abs(shake[0]), abs(shake[1]))   # cover the corners (portrait)
    big = img.resize((int(W * s), int(H * s)), Image.BICUBIC).rotate(roll, resample=Image.BICUBIC)
    cx, cy = big.width / 2 + shake[0] * W, big.height / 2 + shake[1] * H
    x0, y0 = int(cx - W / 2), int(cy - H / 2)
    return big.crop((x0, y0, x0 + W, y0 + H))


def transition(img, kind, k, direction):
    if kind == "whip":
        n = max(1, int(1 + 40 * k))
        sm = img.resize((max(8, W // n), H), Image.BILINEAR).resize((W, H), Image.BILINEAR)
        sm = ImageChops.offset(sm, int(direction * 120 * k), 0)
        return Image.blend(img, sm, min(1.0, 0.35 + 0.65 * k))
    if kind == "flash":
        return Image.blend(img, Image.new("RGB", (W, H), (255, 250, 240)), 0.85 * k)
    if kind == "spin":
        out = img
        for k2, a2 in ((0.5, 4), (0.35, 9), (0.25, 15)):
            a = a2 * k
            sc = math.cos(math.radians(a)) + math.sin(math.radians(a)) * H / W + 0.01
            big = img.resize((int(W * sc), int(H * sc)), Image.BILINEAR).rotate(direction * a, resample=Image.BILINEAR)
            x0, y0 = (big.width - W) // 2, (big.height - H) // 2
            out = Image.blend(out, big.crop((x0, y0, x0 + W, y0 + H)), k2 * k)
        return out
    if kind == "blur":
        return Image.blend(img.filter(ImageFilter.GaussianBlur(18 * k)), Image.new("RGB", (W, H), (255, 246, 236)), 0.25 * k)
    if kind == "zoom":
        out = img
        for z in (1.04, 1.09, 1.15):
            zz = 1 + (z - 1) * k
            big = img.resize((int(W * zz), int(H * zz)), Image.BILINEAR)
            x0, y0 = (big.width - W) // 2, (big.height - H) // 2
            out = Image.blend(out, big.crop((x0, y0, x0 + W, y0 + H)), 0.35 * k)
        return out
    return img


def shot_at(plan, t):
    sh = plan["shots"][0]
    for s in plan["shots"]:
        if s["start"] <= t:
            sh = s
    return sh


def look_for(plan, sh, looks):
    """event look on the palace sets, the set's own look on the casual sets"""
    st = plan.get("sets", {}).get(sh.get("set", ""), {})
    if st.get("kind") == "casual":
        return looks["sets"].get(sh["set"].split("/")[0], looks["outfits"][plan["outfit"]])
    return looks["outfits"][plan["outfit"]]


def frame(plan, looks, src, t):
    sh = shot_at(plan, t)
    look = look_for(plan, sh, looks)
    pal = look.get("palette", ["#ffffff"])
    cam = camera.camera_at(sh, t)
    img = src.convert("RGBA")
    zoom = cam["lens"] / sh["lens"] if sh.get("lens") else 1.0
    px, py = -cam["pan"] * 26, cam["tilt"] * 20                 # decor slides more than the plate: parallax
    if sh.get("name", "").startswith("close") or sh.get("name") == "medium":
        py -= 60                                                 # tighter shots: decor rides higher, off the faces
    for name in look.get("decor", []):
        spr = decor(name, t)
        sc = 1.0 + 0.25 * (zoom - 1.0)
        if abs(sc - 1.0) > 0.01:
            spr = spr.resize((int(spr.width * sc), int(spr.height * sc)), Image.BILINEAR)
        ox = int(min(spr.width - W, max(0, (spr.width - W) / 2 - px)))
        oy = int(min(spr.height - H, max(0, PAD * sc - py)))
        img.alpha_composite(spr, (0, 0), (ox, oy, ox + W, oy + H))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for kind, n in look.get("particles", []):
        particles(lay, kind, n, t, pal)
    for c in plan.get("fx_cues", []):
        if c["start"] <= t:
            cue_layer(lay, c["kind"], t - c["start"], pal, int(c["start"] * 100))
    img.alpha_composite(lay)
    img = grade(img.convert("RGB"), look.get("grade", {}), look.get("glow", 0.0), look.get("vignette", 0.0))
    img = roll_shake(img, cam["roll"], cam["shake"])
    kind, k, dirn = camera.transition_at(plan["shots"], t)
    return transition(img, kind, k, dirn) if kind else img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--first", type=int, default=1)
    ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--only", help="text file with the frame numbers to process")
    a = ap.parse_args()
    plan = read_json(a.plan)
    looks = load("look")
    fps = plan["render"]["fps"]
    total = int(round(plan["seconds"] * fps))
    os.makedirs(a.out, exist_ok=True)
    frames = range(max(1, a.first), (a.last or total) + 1)
    if a.only:
        want = {int(x) for x in open(a.only).read().split()}
        frames = [f for f in frames if f in want]
    for f in frames:
        src = Image.open(os.path.join(a.frames, "f_%04d.png" % f)).convert("RGB")
        if src.size != (W, H):
            src = src.resize((W, H), Image.LANCZOS)
        frame(plan, looks, src, (f - 1) / fps).save(os.path.join(a.out, "f_%04d.png" % f), compress_level=1)
    print("fx: frames %d-%d -> %s" % (max(1, a.first), a.last or total, a.out))


if __name__ == "__main__":
    main()
