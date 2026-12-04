"""The 3D stage: a real perspective camera moving through a chibi-style set (no photos, no Blender).

A set (assets/sets/<set>/<variant>.json, drawn by art/sets/) is
  planes   - textured flat surfaces in 3D (floor, back wall, side walls, ceiling, far sky). Each is drawn with an exact
             perspective warp (a homography), so dolly / truck / crane / orbit moves show true parallax.
  sprites  - cut-out props standing on the floor (or hanging from the ceiling) that always face the camera:
             tables, chairs, chandeliers, seat rows, flower stands. Guests and the couple are sprites too.
  glows    - warm light points (lamps, candles, screen) added on top, blurred.
World axes: x right, y away from the default camera, z up, metres. The couple stands on y = 0.

Depth of field is real: a depth map is built with the planes and every pixel / sprite is blurred by its circle of
confusion around the focus distance (rack focus = animate the focus).

  python3 tools/stage3d.py <set.json> out.png [--x 0 --dist 4.2 --h 1.3 --lens 26]     # still preview of a set
"""
import argparse
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import REPO, read_json  # noqa: E402

SENSOR_H = 24.0
NEAR = 0.12


def rp(p):
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def v3(a):
    return np.asarray(a, dtype=np.float64)


class Cam:
    """pinhole camera at `pos` looking along yaw (deg, + = turn right) and pitch (deg, + = look up)"""

    def __init__(self, pos, yaw, pitch, lens, W, H):
        self.C = v3(pos)
        y, p = math.radians(yaw), math.radians(pitch)
        self.F = v3([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
        self.R = v3([math.cos(y), -math.sin(y), 0.0])
        self.U = np.cross(self.R, self.F)
        self.W, self.H = W, H
        self.f = (H / 2) / math.tan(math.atan((SENSOR_H / 2) / lens))
        self.lens = lens

    @staticmethod
    def look(pos, target, lens, W, H):
        d = v3(target) - v3(pos)
        yaw = math.degrees(math.atan2(d[0], d[1]))
        pitch = math.degrees(math.atan2(d[2], math.hypot(d[0], d[1])))
        return Cam(pos, yaw, pitch, lens, W, H)

    def cam(self, P):
        q = v3(P) - self.C
        return float(q @ self.R), float(q @ self.F), float(q @ self.U)

    def project(self, P):
        x, d, z = self.cam(P)
        d = max(d, 1e-6)
        return self.W / 2 + self.f * x / d, self.H / 2 - self.f * z / d, d

    def rows(self):
        """homogeneous projection rows: screen_h = [rx, ry, rw] . (P - C)"""
        return (self.f * self.R + self.W / 2 * self.F, -self.f * self.U + self.H / 2 * self.F, self.F)


# ---------------------------------------------------------------------------------------------------------- images
_IM = {}


def image(path):
    if path not in _IM:
        im = Image.open(rp(path)).convert("RGBA")
        mips = [im]
        while min(mips[-1].size) > 64 and len(mips) < 6:
            m = mips[-1]
            mips.append(m.resize((max(1, m.width // 2), max(1, m.height // 2)), Image.BOX))
        _IM[path] = mips
    return _IM[path]


def clip_poly(pts_cam):
    """Sutherland-Hodgman against the near plane, points in camera coords (x, d, z)"""
    out = []
    n = len(pts_cam)
    for i in range(n):
        a, b = pts_cam[i], pts_cam[(i + 1) % n]
        ina, inb = a[1] > NEAR, b[1] > NEAR
        if ina:
            out.append(a)
        if ina != inb:
            t = (NEAR - a[1]) / (b[1] - a[1])
            out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(3)))
    return out


def draw_plane(cam, frame, depth, pl, strips=1):
    """textured parallelogram P00 (texture top-left) / P10 (top-right) / P01 (bottom-left), split into depth strips
    along its v axis so far parts use a smaller mip level (no shimmering tiles)"""
    mips = image(pl["img"])
    P00, P10, P01 = v3(pl["p00"]), v3(pl["p10"]), v3(pl["p01"])
    eu, ev = P10 - P00, P01 - P00
    n = np.cross(eu, ev)
    nn = np.linalg.norm(n)
    if nn < 1e-9:
        return
    n = n / nn
    rx, ry, rw = cam.rows()
    W, H = cam.W, cam.H
    strips = max(1, int(pl.get("strips", strips)))
    for si in range(strips):
        t0, t1 = si / strips, (si + 1) / strips
        corners = [P00 + ev * t0, P00 + eu + ev * t0, P00 + eu + ev * t1, P00 + ev * t1]
        cp = clip_poly([cam.cam(c) for c in corners])
        if len(cp) < 3:
            continue
        scr = [(W / 2 + cam.f * x / d, H / 2 - cam.f * z / d) for x, d, z in cp]
        x0, y0 = max(0, int(math.floor(min(p[0] for p in scr)))), max(0, int(math.floor(min(p[1] for p in scr))))
        x1, y1 = min(W, int(math.ceil(max(p[0] for p in scr)))), min(H, int(math.ceil(max(p[1] for p in scr))))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        # texels per screen pixel at this strip's nearest point -> mip level
        tw, th = mips[0].size
        dmin = max(NEAR, min(c[1] for c in cp))
        world_per_px = dmin / cam.f
        tex_per_m = max(tw / max(1e-6, np.linalg.norm(eu)), th / max(1e-6, np.linalg.norm(ev)))
        ratio = tex_per_m * world_per_px
        lvl = int(max(0, min(len(mips) - 1, math.floor(math.log2(max(1.0, ratio))))))
        tex = mips[lvl]
        sw, sh = tex.size
        # homography texture(s, t) -> screen; invert for PIL (screen -> texture), shifted to the strip's bbox
        Cq = P00 - cam.C
        M = np.array([[rx @ (eu / sw), rx @ (ev / sh), rx @ Cq],
                      [ry @ (eu / sw), ry @ (ev / sh), ry @ Cq],
                      [rw @ (eu / sw), rw @ (ev / sh), rw @ Cq]])
        Tb = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1.0]])
        Mi = np.linalg.inv(M) @ Tb
        if abs(Mi[2, 2]) < 1e-12:
            continue
        Mi = Mi / Mi[2, 2]
        coeffs = (Mi[0, 0], Mi[0, 1], Mi[0, 2], Mi[1, 0], Mi[1, 1], Mi[1, 2], Mi[2, 0], Mi[2, 1])
        bw, bh = x1 - x0, y1 - y0
        warped = tex.transform((bw, bh), Image.PERSPECTIVE, coeffs, Image.BILINEAR)
        mask = Image.new("L", (bw, bh), 0)
        ImageDraw.Draw(mask).polygon([(p[0] - x0, p[1] - y0) for p in scr], fill=255)
        a = np.minimum(np.asarray(warped.getchannel("A"), dtype=np.uint16), np.asarray(mask, dtype=np.uint16)).astype(np.uint8)
        warped.putalpha(Image.fromarray(a))
        if pl.get("tint"):
            pass
        frame.alpha_composite(warped, (x0, y0))
        if depth is not None:                                     # analytic depth of the plane under every pixel
            xs = (np.arange(x0, x1) - W / 2) / cam.f
            ys = (np.arange(y0, y1) - H / 2) / cam.f
            nR, nF, nU = float(n @ cam.R), float(n @ cam.F), float(n @ cam.U)
            den = nR * xs[None, :] + nF - nU * ys[:, None]
            num = float(n @ (P00 - cam.C))
            with np.errstate(divide="ignore", invalid="ignore"):
                dd = num / den
            sel = a > 127
            sub = depth[y0:y1, x0:x1]
            sub[sel] = np.where(np.isfinite(dd[sel]) & (dd[sel] > 0), dd[sel], sub[sel])


# ---------------------------------------------------------------------------------------------------------- sprites
def coc(cam, d, focus, fstop):
    """circle of confusion radius in px for depth d with the lens focused at `focus`"""
    if fstop <= 0:
        return 0.0
    aperture = (cam.lens / 1000.0) / fstop                        # metres
    return 0.5 * cam.f * aperture * abs(1.0 / max(d, NEAR) - 1.0 / max(focus, NEAR)) * 0.9


def soft(im, r):
    """gaussian blur of an RGBA image (premultiplied); big radii are blurred at half size - same look, 4x faster"""
    if r < 0.45:
        return im
    if r > 5 and min(im.size) > 64:
        small = im.convert("RGBa").reduce(2).filter(ImageFilter.GaussianBlur(r / 2))
        return small.resize(im.size, Image.BILINEAR).convert("RGBA")
    return im.convert("RGBa").filter(ImageFilter.GaussianBlur(r)).convert("RGBA")


def blurred(im, r, cap=16):
    if r < 0.45:
        return im, 0
    r = min(cap, r)
    pad = int(r * 3) + 2
    big = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    big.paste(im, (pad, pad))
    return soft(big, r), pad


def sprite_img(sp, ppm, view=None):
    """scaled sprite image for `ppm` pixels per metre: smallest mip level still >= the target size, then resize.
    view = (x0, y0, x1, y1) in target pixels: only that part is resized (props right in front of the lens stay cheap)"""
    mips = image(sp["img"])
    hpx = max(2, int(round(sp["h"] * ppm)))
    src = mips[0]
    for m in mips:
        if m.height >= hpx:
            src = m
    w = max(1, int(round(src.width * hpx / src.height)))
    rs = Image.BILINEAR if src.height < hpx * 1.5 else Image.BOX
    if view is None:
        return src.resize((w, hpx), rs), (0, 0)
    x0, y0, x1, y1 = max(0, int(view[0])), max(0, int(view[1])), min(w, int(view[2])), min(hpx, int(view[3]))
    if x1 - x0 < 1 or y1 - y0 < 1:
        return None, (0, 0)
    kx, ky = src.width / w, src.height / hpx
    return src.resize((x1 - x0, y1 - y0), rs, box=(x0 * kx, y0 * ky, x1 * kx, y1 * ky)), (x0, y0)


def place_sprite(cam, frame, sp, focus, fstop, shadows=None):
    """sp: img, x, y, h (m), z (base height, m), anchor bottom|top, flip"""
    z = sp.get("z", 0.0)
    if sp.get("anchor") == "top":
        z = sp["z"] - sp["h"]
    u, v, d = cam.project((sp["x"], sp["y"], z))
    if d <= NEAR * 2:
        return
    ppm = cam.f / d
    if sp["h"] * ppm > cam.H * 6:
        return
    mips = image(sp["img"])
    hpx = max(2, int(round(sp["h"] * ppm)))
    w = max(1, int(round(mips[0].width * hpx / mips[0].height)))
    r = min(16, coc(cam, d, focus, fstop))
    pad = int(r * 3) + 2 if r >= 0.45 else 0
    x = u - w / 2 + sp.get("dx_px", 0)
    y = v - hpx
    if x > cam.W + pad or y > cam.H + pad or x + w < -pad or y + hpx < -pad:
        return
    view = (-x - pad, -y - pad, cam.W - x + pad, cam.H - y + pad)
    if sp.get("flip"):
        view = (w - view[2], view[1], w - view[0], view[3])
    im, (ox, oy) = sprite_img(sp, ppm, view)
    if im is None:
        return
    if sp.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
        ox = w - (ox + im.width)
    if sp.get("dim"):
        k = sp["dim"]
        rgb = im.convert("RGB").point(lambda c: int(c * k))
        rgb.putalpha(im.getchannel("A"))
        im = rgb
    if shadows is not None and sp.get("shadow", sp.get("anchor", "bottom") == "bottom" and z <= 0.01):
        sw = sp.get("shadow_w", w / ppm * 0.42) * ppm
        shadows.ellipse([u - sw, v - 0.05 * ppm, u + sw, v + 0.05 * ppm], fill=(0, 0, 0, int(110 * sp.get("shadow_k", 1.0))))
    im, p2 = blurred(im, r)
    frame.alpha_composite(im, (int(round(x + ox - p2)), int(round(y + oy - p2))))


def glow_layer(cam, glows, t=0.0):
    lay = Image.new("RGB", (cam.W, cam.H), (0, 0, 0))
    d_ = ImageDraw.Draw(lay)
    for g in glows:
        u, v, d = cam.project(g["p"])
        if d <= NEAR * 2:
            continue
        r = max(1.5, g.get("r", 0.25) * cam.f / d)
        fl = 1.0 + g.get("flicker", 0.0) * math.sin(t * 9.0 + g["p"][0] * 7 + g["p"][1] * 3) * 0.5
        col = tuple(int(c * g.get("k", 1.0) * fl) for c in hex3(g.get("color", "#FFD27A")))
        d_.ellipse([u - r, v - r, u + r, v + r], fill=col)
    return lay


def hex3(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def add_glow(frame_rgb, lay, radius):
    if lay.getbbox() is None:
        return frame_rgb
    g = lay.filter(ImageFilter.GaussianBlur(radius))
    a = np.asarray(frame_rgb, dtype=np.int16) + np.asarray(g, dtype=np.int16) * 0.9
    a = a + np.asarray(lay.filter(ImageFilter.GaussianBlur(max(1, radius / 6))), dtype=np.int16) * 0.5
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def dof_background(img, depth, cam, focus, fstop):
    """per-pixel blur of the set by its depth (blend of pre-blurred copies, done at half resolution)"""
    if fstop <= 0:
        return img
    with np.errstate(divide="ignore"):
        inv = 1.0 / np.maximum(depth, NEAR)
    aperture = (cam.lens / 1000.0) / fstop
    r = np.clip(0.5 * cam.f * aperture * np.abs(inv - 1.0 / focus) * 0.9, 0, 14).astype(np.float32)
    if r.max() < 0.6:
        return img
    small = img.reduce(2)
    rs = r[::2, ::2][: small.height, : small.width] / 2.0
    levels = [0.0, 1.0, 2.5, 5.0, 7.0]
    stack = [np.asarray(small, dtype=np.float32)] + [np.asarray(small.filter(ImageFilter.GaussianBlur(L)), dtype=np.float32) for L in levels[1:]]
    idx = np.clip(np.searchsorted(levels, rs, side="right") - 1, 0, len(levels) - 2)
    lo, hi = np.take(levels, idx), np.take(levels, idx + 1)
    w = ((rs - lo) / (hi - lo))[..., None]
    out = np.zeros_like(stack[0])
    for i in range(len(levels) - 1):
        m = (idx == i)[..., None]
        out = np.where(m, stack[i] * (1 - w) + stack[i + 1] * w, out)
    up = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), img.mode).resize(img.size, Image.BILINEAR)
    a = np.clip(r / 1.2, 0, 1)[..., None]
    res = np.asarray(img, dtype=np.float32) * (1 - a) + np.asarray(up, dtype=np.float32) * a
    return Image.fromarray(np.clip(res, 0, 255).astype(np.uint8), img.mode)


class Stage:
    """one loaded set; render(cam, extra_sprites, focus, fstop) -> (RGBA frame, shadows drawn)"""

    def __init__(self, set_json):
        self.path = set_json
        self.s = read_json(rp(set_json))
        self.bg = tuple(hex3(self.s.get("clear", "#000000")))

    def render_background(self, cam, focus, fstop, dof=True):
        frame = Image.new("RGBA", (cam.W, cam.H), self.bg + (255,))
        depth = np.full((cam.H, cam.W), 1e4, dtype=np.float32)
        for pl in sorted(self.s["planes"], key=lambda p: -p.get("order", 0)):
            draw_plane(cam, frame, depth, pl)
        rgb = frame.convert("RGB")
        if dof:
            rgb = dof_background(rgb, depth, cam, focus, fstop)
        return rgb.convert("RGBA"), depth

    def sprites(self):
        return [dict(sp) for sp in self.s.get("sprites", [])]


def preview(set_json, out, x=0.0, dist=4.2, h=1.3, lens=26.0, tx=0.0, tz=0.95, W=540, H=960):
    st = Stage(set_json)
    cam = Cam.look((x, -dist, h), (tx, 0.0, tz), lens, W, H)
    frame, depth = st.render_background(cam, dist, 4.0)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sps = st.sprites()
    sps.sort(key=lambda sp: -cam.cam((sp["x"], sp["y"], sp.get("z", 0)))[1])
    for sp in sps:
        place_sprite(cam, frame, sp, dist, 4.0, sd)
    frame.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
    rgb = add_glow(frame.convert("RGB"), glow_layer(cam, st.s.get("glows", [])), 10)
    rgb.save(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("set_json")
    ap.add_argument("out")
    ap.add_argument("--x", type=float, default=0.0)
    ap.add_argument("--dist", type=float, default=4.2)
    ap.add_argument("--h", type=float, default=1.3)
    ap.add_argument("--lens", type=float, default=26.0)
    a = ap.parse_args()
    preview(a.set_json, a.out, a.x, a.dist, a.h, a.lens)
