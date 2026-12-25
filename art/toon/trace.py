"""Vector tracing of the owner's character sheet (reference/couple.png, 26 Dec 2026) -> traced.json.

The hair, the sneakers and the relaxed hands are too detailed to write by hand, so they are traced: the sheet is scaled
up 8x, cut into tone levels and every level becomes smooth closed curves. heads.py / wear.py / kit.py colour them (any
hair or shoe colour) and draw them at any size, so a close-up stays sharp. Everything is in sheet pixels.

  python3 art/toon/trace.py        # only needed when the reference sheet changes
"""
import json
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
UP = 8


def load():
    im = cv2.imread(os.path.join(HERE, "reference", "couple.png"), cv2.IMREAD_UNCHANGED)
    a = im[..., 3:4].astype(np.float32) / 255.0
    rgb = im[..., :3][..., ::-1].astype(np.float32) * a + 255.0 * (1 - a)
    return rgb.astype(np.uint8), im[..., 3]


def smooth(pts, n):
    """circular moving average, then thinned: takes the pixel stairs out of a contour"""
    p = np.asarray(pts, np.float64)
    if len(p) > 3 * n:
        k = np.hanning(n + 2)[1:-1]
        k /= k.sum()
        ext = np.vstack([p[-n:], p, p[:n]])
        p = np.stack([np.convolve(ext[:, i], k, "same")[n:-n] for i in (0, 1)], 1)
    return p


def to_path(p, x0, y0, eps):
    q = cv2.approxPolyDP(p.astype(np.float32).reshape(-1, 1, 2), eps, True).reshape(-1, 2) / UP + (x0, y0)
    if len(q) < 4:
        return ""
    n = len(q)
    d = ["M%.2f %.2f" % tuple(q[0])]
    for i in range(n):                                   # Catmull-Rom -> cubic; sharp corners stay sharp
        a, b, c, e = q[i - 1], q[i], q[(i + 1) % n], q[(i + 2) % n]

        def tangent(u, v, w):
            s, t = v - u, w - v
            ls, lt = np.hypot(*s) + 1e-6, np.hypot(*t) + 1e-6
            if np.dot(s, t) / (ls * lt) < 0.2:
                return None, 0, 0
            m = (s / ls + t / lt) / 2
            return m, ls, lt
        L = np.hypot(*(c - b))
        m1, m2 = tangent(a, b, c)[0], tangent(b, c, e)[0]
        c1 = b + (m1 * L / 3 if m1 is not None else (c - b) / 3)
        c2 = c - (m2 * L / 3 if m2 is not None else (c - b) / 3)
        d.append("C%.2f %.2f %.2f %.2f %.2f %.2f" % (*c1, *c2, *c))
    return "".join(d) + "Z"


def paths(mask, x0, y0, blur=2.2, amin=6.0, eps=0.9, sm=9):
    """soft mask (0..1, already 8x) -> one even-odd path string"""
    m = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), blur) if blur else mask
    cs, _ = cv2.findContours((m > 0.5).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    for c in cs:
        if cv2.contourArea(c) < amin * UP * UP:
            continue
        out.append(to_path(smooth(c.reshape(-1, 2), sm), x0, y0, eps))
    return "".join(out)


def poly_mask(shape, pts, x0, y0):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round((np.asarray(pts, np.float64) - (x0, y0)) * UP).astype(np.int32)], 1)
    return m


def crop(rgb, alpha, box):
    x0, y0, x1, y1 = box
    s = ((x1 - x0) * UP, (y1 - y0) * UP)
    c = cv2.resize(rgb[y0:y1, x0:x1], s, interpolation=cv2.INTER_CUBIC)
    a = cv2.resize(alpha[y0:y1, x0:x1], s, interpolation=cv2.INTER_CUBIC)
    c = cv2.bilateralFilter(c, 9, 22, 7)
    return c, a.astype(np.float32) / 255, cv2.cvtColor(c, cv2.COLOR_RGB2GRAY).astype(np.float32)


def biggest(m):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)
    return lab == 1 + int(np.argmax(st[1:, 4])) if n > 1 else m


def fill_holes(m, below):
    """fill enclosed holes smaller than `below` sheet px^2"""
    n, lab, st, _ = cv2.connectedComponentsWithStats((~m).astype(np.uint8), connectivity=4)
    for i in range(1, n):
        if st[i, 4] < below * UP * UP:
            m = m | (lab == i)
    return m


def hair(rgb, alpha, box, zone, levels, clip=None, holes=60.0):
    """silhouette + tone levels of a head of hair; zone = polygon (sheet px) that contains hair and nothing else dark"""
    c, a, g = crop(rgb, alpha, box)
    x0, y0 = box[:2]
    skin = (c[..., 0].astype(int) - c[..., 2] > 62) & (g > 92)
    m = (a > 0.5) & ~skin & (poly_mask(g.shape, zone, x0, y0) > 0)
    if clip is not None:
        m = m | (poly_mask(g.shape, clip, x0, y0) > 0)
        inside = poly_mask(g.shape, clip, x0, y0) > 0
        g = g.copy()
        g[inside] = np.median(g[(~inside) & m])
    else:
        m = m & (g < 125)
    m = fill_holes(biggest(m), holes)
    out = {"shape": paths(m, x0, y0, 3.0, 20)}
    for i, t in enumerate(levels):
        out["l%d" % i] = paths(((cv2.GaussianBlur(g, (0, 0), 4.5) > t) & (cv2.erode(m.astype(np.uint8), np.ones((9, 9))) > 0)), x0, y0, 4.0, 9.0)
    return out


def main():
    rgb, al = load()
    T = {}

    def b(x, y):
        return 160 + x / 5, 10 + y / 5

    def g(x, y):
        return 630 + x / 5, 145 + y / 5
    # his hair: above the face line; the sideburns end under the glasses' arms (heads.py finishes them)
    T["boy_hair"] = hair(rgb, al, (160, 10, 380, 200), [b(*p) for p in (
        (0, 0), (1100, 0), (1100, 560), (985, 740), (905, 800), (880, 740), (852, 640), (850, 560), (800, 480), (600, 520), (280, 505), (250, 560), (262, 640), (232, 745),
        (215, 790), (195, 830), (165, 820), (0, 560))], (34, 40, 47, 55, 63))
    T["girl_hair"] = hair(rgb, al, (630, 145, 880, 415), [g(*p) for p in (
        (0, 0), (1240, 0), (1240, 1330), (795, 1330), (790, 1120), (925, 960), (1005, 1000), (1060, 800), (1010, 670), (955, 690), (930, 600), (860, 520), (675, 372),
        (450, 510), (300, 640), (305, 790), (262, 770), (232, 860), (290, 960), (300, 1060), (390, 1060), (530, 1150), (540, 1330), (0, 1330))],
        (31, 40, 48, 56, 65), clip=[g(*p) for p in ((770, 270), (800, 262), (985, 360), (985, 440), (950, 445), (770, 345))])
    # one sneaker (viewer's left) of each of them, and his / her relaxed hand
    for who, box, y_hem, xs in (("boy", (95, 1410, 225, 1512), 1420.5, (95, 225)), ("girl", (620, 1415, 725, 1512), 1425.5, (620, 725))):
        c, a, gr = crop(rgb, al, box)
        x0, y0 = box[:2]
        sat = c.max(2).astype(int) - c.min(2)
        yy = np.arange(gr.shape[0])[:, None] / UP + y0
        cloth = (sat > 48) & (gr > 60)
        m = (a > 0.5) & ~cloth & (yy > y_hem)
        m = fill_holes(biggest(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9))) > 0), 40)
        k = cv2.erode(m.astype(np.uint8), np.ones((5, 5))) > 0
        gb = cv2.GaussianBlur(gr, (0, 0), 1.6)
        T[who + "_shoe"] = {"shape": paths(m, x0, y0, 2.6, 20), "line": paths((gb > 95) & k, x0, y0, 1.6, 1.0), "shade": paths((gb > 168) & k, x0, y0, 1.8, 1.0),
                            "base": paths((gb > 212) & k, x0, y0, 2.2, 1.0)}
    for who, box, cut in (("boy", (66, 770, 152, 930), 780), ("girl", (578, 780, 648, 940), 790)):
        c, a, gr = crop(rgb, al, box)
        x0, y0 = box[:2]
        yy = np.arange(gr.shape[0])[:, None] / UP + y0
        xx = np.arange(gr.shape[1])[None, :] / UP + x0
        m = biggest((a > 0.5) & (yy > cut) & (xx < (147 if who == "boy" else 644)))
        k = cv2.erode(m.astype(np.uint8), np.ones((3, 3))) > 0
        gb = cv2.GaussianBlur(gr, (0, 0), 1.4)
        T[who + "_hand"] = {"shape": paths(m, x0, y0, 2.4, 20), "shade": paths((gb > 112) & k, x0, y0, 1.6, 0.8), "base": paths((gb > 142) & k, x0, y0, 1.8, 0.8)}
    json.dump(T, open(os.path.join(HERE, "traced.json"), "w"), indent=0)
    print({k: {q: len(v) for q, v in d.items()} for k, d in T.items()})


if __name__ == "__main__":
    main()
