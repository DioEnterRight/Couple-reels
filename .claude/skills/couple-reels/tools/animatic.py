"""The renderer: plan.json -> raw frames. A real 3D camera moves through the chibi-style set (tools/stage3d.py);
Vidhi, Abhishek and the guests stand in it as cut-outs that face the camera, with contact shadows, floor reflections,
depth of field, light glows and lip-sync. Minutes, not hours; no Blender.

  python3 tools/animatic.py out/<id>/plan.json out/<id>/raw [--scale 0.5] [--first N --last M] [--only frames.txt]
  python3 tools/fx.py       out/<id>/plan.json out/<id>/raw out/<id>/fx
  python3 tools/finish.py   out/<id>/plan.json out/<id>/fx  out/<id>/final.mp4
"""
import argparse
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera  # noqa: E402
import motions  # noqa: E402
import stage3d as S3  # noqa: E402
from common import REPO, build_dir, read_json  # noqa: E402
from preview2d import face_choice, hands_drawn, part_shown, part_xform, rot, world_bones  # noqa: E402

_PART = {}
_PART_BYTES = [0]
ROT = Image.BILINEAR                 # like HAMMING above: bicubic overshoot drew pale rings where two parts overlap
PART_BUDGET = 900 * 1024 * 1024        # scaled-part cache budget (close-ups make big parts; never run out of memory)


def rp(p):
    return p if os.path.isabs(p) else os.path.join(REPO, p)


def part_img(path, k, sx=1.0, sy=1.0):
    """part image scaled by k (cached per 1 % step); sx / sy stretch it (foreshortened forearm, nearer hand)"""
    if abs(sx - 1.0) > 1e-3 or abs(sy - 1.0) > 1e-3:
        sx, sy = round(sx * 50) / 50, round(sy * 50) / 50            # 2 % steps keep the cache small
        key = (path, round(k, 3), sx, sy)
        if key not in _PART:
            im = part_img(path, k)
            _PART[key] = im.resize((max(1, int(im.width * sx)), max(1, int(im.height * sy))), Image.BICUBIC)
            _PART_BYTES[0] += _PART[key].width * _PART[key].height * 4
        return _PART[key]
    kk = round(k, 3)
    key = (path, kk)
    if key not in _PART:
        if _PART_BYTES[0] > PART_BUDGET:
            for k in [k for k in _PART if k[1] is not None]:
                del _PART[k]
            _PART_BYTES[0] = sum(v.width * v.height * 4 for v in _PART.values())
        if (path, None) not in _PART:
            _PART[(path, None)] = Image.open(path).convert("RGBA")
            _PART_BYTES[0] += _PART[(path, None)].width * _PART[(path, None)].height * 4
        im = _PART[(path, None)]
        _PART[key] = im.resize((max(1, int(im.width * kk)), max(1, int(im.height * kk))), Image.HAMMING if kk < 1 else Image.BICUBIC)   # no Lanczos: its ringing drew pale rings at the joints
        _PART_BYTES[0] += _PART[key].width * _PART[key].height * 4
    return _PART[key]


_PROP_H = {}


def prop_px_height(path):
    if path not in _PROP_H:
        with Image.open(path) as im:
            _PROP_H[path] = im.height
    return _PROP_H[path]


def compose_at(rig, pose, face, ppm, W, H, fx, fy, held=None):
    """draw one character straight into a frame-sized layer, feet at (fx, fy) px; parts off-screen are skipped.
    held = (prop meta from data/props.json, inner hand "l"/"r"): drawn at that hand (or hugged at the chest)"""
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wb = world_bones(rig, pose)
    folder = build_dir(rig["who"], rig["outfit"])
    flip = pose.get("flip", 1.0)
    k = ppm * rig["metres_per_px"]

    shown_hands = hands_drawn(rig, pose)

    def centre(p):
        x, z, _, _, _ = part_xform(rig, pose, wb, p)
        return x, z

    hold_at, hold_xy, hold_ang = None, None, None
    if held:
        meta, inner = held
        hands = {p["name"][:6]: p for p in rig["parts"] if p["name"] in shown_hands}
        if meta.get("mode") == "chest" and len(hands) == 2:
            (ax, az), (bx_, bz_) = centre(hands["hand_l"]), centre(hands["hand_r"])
            hold_xy, hold_at = ((ax + bx_) / 2, (az + bz_) / 2), "upper_arm_r"
        elif "hand_" + inner in hands:
            hold_xy, hold_at = centre(hands["hand_" + inner]), "hand_" + inner
            hold_ang = part_xform(rig, pose, wb, hands["hand_" + inner])[2]

    def draw_prop():
        meta = held[0]
        path = os.path.join(REPO, meta["img"])
        kk = ppm * meta["h_m"] / prop_px_height(path)
        im = part_img(path, kk)
        X = fx + hold_xy[0] * ppm * flip
        Y = fy - hold_xy[1] * ppm
        gx, gy = meta.get("grip", (0.5, 0.8))
        if meta.get("points") and held[1] == "r":      # drawn pointing at the partner on the right: she points it left
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
            gx = 1.0 - gx
        if meta.get("rotate") and hold_ang is not None:   # a bat / ladle / pole turns with the hand around the grip
            a = (hold_ang + meta.get("rot0", 0.0)) * (1 if flip > 0 else -1)
            dx, dy = (gx - 0.5) * im.width, (gy - 0.5) * im.height
            im = im.rotate(a, resample=Image.BICUBIC, expand=True)
            c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
            px, py = im.width / 2 + dx * c + dy * s_, im.height / 2 - dx * s_ + dy * c
            layer.alpha_composite(im, (int(round(X - px)), int(round(Y - py))))
            return
        layer.alpha_composite(im, (int(round(X - gx * im.width)), int(round(Y - gy * im.height))))

    for p in rig["parts"]:
        if hold_at and (p["name"] == hold_at or p["name"].startswith(hold_at + "_")):
            draw_prop()
            hold_at = None
        if not part_shown(p, face, shown_hands):
            continue
        cx, cz, ba, sx, sy = part_xform(rig, pose, wb, p)
        X = fx + cx * ppm * flip
        Y = fy - cz * ppm
        r = max(p["w"], p["h"]) * ppm
        if X + r < 0 or X - r > W or Y + r < 0 or Y - r > H:
            continue
        im = part_img(os.path.join(folder, p["file"]), k, sx, sy)
        if abs(flip - 1.0) > 1e-3:
            im = im.resize((max(1, int(im.width * abs(flip))), im.height), Image.BILINEAR)
            if flip < 0:
                im = im.transpose(Image.FLIP_LEFT_RIGHT)
            im = im.rotate(ba * (1 if flip > 0 else -1), resample=ROT, expand=True)
        else:
            im = im.rotate(ba, resample=ROT, expand=True)
        layer.alpha_composite(im, (int(round(X - im.width / 2)), int(round(Y - im.height / 2))))
    if hold_at:                                     # the hand part was not drawn (off-screen): the prop still is
        draw_prop()
    return layer


def held_at(c, t):
    """the prop this character holds at time t (None = empty hands)"""
    cur = None
    for t0, meta in c.get("hold", []):
        if t0 <= t + 1e-6:
            cur = meta
    return cur


def shot_at(plan, t):
    sh = plan["shots"][0]
    for s in plan["shots"]:
        if s["start"] <= t:
            sh = s
    return sh


def mouth_at(c, frame_no):
    """lip-sync shape at this frame (None when the character is not talking)"""
    shape = None
    for f, s in c.get("visemes", []):
        if f <= frame_no:
            shape = s
        else:
            break
    return shape


def expr_at(c, t):
    ex = "neutral"
    for s in c["expr"]:
        if s["start"] <= t:
            ex = s["expr"]
    return ex


def expr_since(c, t):
    """seconds since the current expression started"""
    st = 0.0
    for s in c["expr"]:
        if s["start"] <= t:
            st = s["start"]
    return t - st


class Renderer:
    def __init__(self, plan, scale):
        self.plan = plan
        self.W, self.H = int(plan["render"]["width"] * scale), int(plan["render"]["height"] * scale)
        self.fps = plan["render"]["fps"]
        self.stages = {k: S3.Stage(v["json"]) for k, v in plan["sets"].items()}
        self.rigs = {}
        for c in plan["characters"]:
            for look, path in c["rigs"].items():
                self.rigs[(c["who"], look)] = read_json(rp(path))
        self.rests = {k: motions.rest_angles(r) for k, r in self.rigs.items()}
        self.blinks = {}

    def sprites_for(self, key, sh, t):
        st = self.stages[key]
        out = []
        for sp in st.sprites():
            if sp.get("fg") and sh.get("name") != "fg_frame":
                continue
            out.append(sp)
        for i, p in enumerate(self.plan["sets"][key].get("people", [])):
            d = {"img": p["file"], "x": p["x"], "y": p["y"], "h": p["height_m"], "z": p.get("z", 0.0), "flip": p.get("mirror", False),
                 "crowd": True, "phase": i * 1.7, "shadow": p.get("z", 0.0) >= -0.01}
            out.append(d)
        return out

    def frame(self, f):
        plan, W, H = self.plan, self.W, self.H
        t = (f - 1) / self.fps
        sh = shot_at(plan, t)
        key = sh["set"]
        st = self.stages[key]
        r = camera.rig_at(sh, t)
        cam = S3.Cam.look(r["pos"], r["look"], r["lens"], W, H)
        focus, fstop = r["focus"], r["fstop"]
        bg, depth = st.render_background(cam, focus, fstop)
        glows = st.s.get("glows", [])
        back_glow = [g for g in glows if g["p"][1] > 0.35]
        front_glow = [g for g in glows if g["p"][1] <= 0.35]
        rgb = S3.add_glow(bg.convert("RGB"), S3.glow_layer(cam, back_glow, t), max(4, 12 * W / 1080))
        frame = rgb.convert("RGBA")
        couple = st.s.get("couple", {})
        sprites = self.sprites_for(key, sh, t)
        chars = []
        if not couple.get("hidden"):
            look = sh.get("look") or plan["outfit"]
            for c in plan["characters"]:
                chars.append({"char": c, "x": c["x"], "y": 0.0, "z": couple.get("z", 0.0), "h": 1.7, "look": look})
        items = sprites + chars

        def depth_of(it):
            return cam.cam((it["x"], it["y"], it.get("z", 0.0)))[1]
        items.sort(key=lambda it: -depth_of(it))
        # contact shadows first (under everything standing on the floor)
        sh_l = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh_l)
        for it in items:
            grounded = it.get("anchor", "bottom") == "bottom" and abs(it.get("z", 0.0)) < 0.01 and it.get("shadow", True)
            if not grounded:
                continue
            u, v, d = cam.project((it["x"], it["y"], 0.0))
            if d <= 0.3:
                continue
            ppm = cam.f / d
            w = (0.3 if "char" in it else (0.26 if it.get("crowd") else 0.4)) * ppm
            if it.get("img") and not it.get("crowd"):
                im = S3.image(it["img"])[0]
                w = min(1.6, it["h"] * im.width / im.height * 0.42) * ppm
            sd.ellipse([u - w, v - 0.06 * ppm, u + w, v + 0.06 * ppm], fill=(0, 0, 0, 105 if "char" in it else 85))
        frame.alpha_composite(sh_l.filter(ImageFilter.GaussianBlur(max(2, 5 * W / 1080))))
        reflect = st.s.get("reflect", 0.0)
        for it in items:
            if "char" in it:
                self.draw_char(frame, cam, it, t, f, focus, fstop, reflect, couple)
            else:
                if it.get("crowd"):
                    it = dict(it)
                    it["dx_px"] = 0
                S3.place_sprite(cam, frame, it, focus, fstop, None)
        out = S3.add_glow(frame.convert("RGB"), S3.glow_layer(cam, front_glow, t), max(4, 12 * W / 1080))
        if st.s.get("screen_light"):                       # cinema: the screen's light flickers on the audience
            k = 0.05 + 0.04 * math.sin(t * 7.3) + 0.03 * math.sin(t * 2.1)
            out = Image.blend(out, Image.new("RGB", (W, H), (120, 150, 255)), max(0.0, k))
        return out

    def eyes_at(self, c, t, eyes):
        """living eyes: natural blinks + glances. Only touches open eyes (wide / half / happy / wink stay as acted)."""
        who = c["who"]
        if who not in self.blinks:
            rnd = random.Random("blink-" + who)
            bl, x = [], rnd.uniform(0.6, 2.0)
            while x < self.plan["seconds"] + 5:
                bl.append(x)
                x += rnd.uniform(2.2, 5.0) if rnd.random() > 0.15 else 0.35       # sometimes a quick double blink
            self.blinks[who] = bl
        for b0 in ([] if self.plan.get("no_blink") else self.blinks[who]):       # covers: never caught mid-blink
            d = t - b0
            if 0 <= d < 0.1:
                return "half" if eyes in ("open", "look_l", "look_r", "wide") else eyes
            if 0.1 <= d < 0.17:
                return "closed" if eyes in ("open", "look_l", "look_r", "wide", "half") else eyes
            if 0.17 <= d < 0.24:
                return "half" if eyes in ("open", "look_l", "look_r", "wide") else eyes
        if eyes != "open":
            return eyes
        toward = "look_r" if who == "vidhi" else "look_l"                       # eyes toward the partner
        other = [o for o in self.plan["characters"] if o["who"] != who]
        partner_talks = any(s <= t <= e for o in other for s, e in o.get("speaking", []))
        self_talks = any(s <= t <= e for s, e in c.get("speaking", []))
        ph = (t + (0.9 if who == "vidhi" else 0.0)) % 3.1
        if partner_talks:
            return toward if ph < 2.4 else "open"                                  # listens, glances back at us
        if self_talks:
            return toward if 1.6 < ph < 2.2 else "open"                            # talks to us, checks the partner
        return toward if 2.3 < ph < 2.8 else "open"                                # idle: an occasional look

    def draw_char(self, frame, cam, it, t, f, focus, fstop, reflect, couple):
        c = it["char"]
        rig = self.rigs.get((c["who"], it["look"])) or self.rigs[(c["who"], self.plan["outfit"])]
        rest = self.rests.get((c["who"], it["look"])) or self.rests[(c["who"], self.plan["outfit"])]
        tc = camera.warp(c.get("timewarp"), t)
        pose = motions.pose_at(c["track"], tc, self.plan.get("bpm", 110), c.get("seed", 0.0), rest=rest)
        ex = expr_at(c, t)
        mouth = mouth_at(c, f - 1)
        face = face_choice(ex, mouth_override=mouth)
        if face["eyes"] == "happy" and expr_since(c, t) > 1.1:      # a laugh closes the eyes only for its burst,
            face["eyes"] = "open"                                    # then the eyes open again (no long shut eyes)
        face["eyes"] = self.eyes_at(c, t, face["eyes"])
        u, v, d = cam.project((it["x"], it["y"], it["z"]))
        if d <= 0.3:
            return
        ppm = cam.f / d
        # draw at a quantised scale (3 % steps) so the scaled body parts are reused frame after frame during pushes
        # and zooms, then fit the whole layer once
        ppm_q = 2 ** (round(math.log2(ppm) * 24) / 24)
        sq = ppm_q / ppm
        hp = held_at(c, t)
        held = (hp, "l" if c["who"] == "abhishek" else "r") if hp else None
        if abs(sq - 1) < 1e-3:
            lay = compose_at(rig, pose, face, ppm, cam.W, cam.H, u, v, held)
        else:
            Wq, Hq = int(round(cam.W * sq)), int(round(cam.H * sq))
            lay = compose_at(rig, pose, face, ppm_q, Wq, Hq, u * sq, v * sq, held).resize((cam.W, cam.H), Image.BILINEAR)
        if couple.get("clip_y") is not None:                   # seated: the sunk legs are under the floor - hide them
            _, vc, _ = cam.project((it["x"], it["y"] + couple["clip_y"], 0.0))
            if vc < cam.H:
                lay.paste((0, 0, 0, 0), (0, int(vc), cam.W, cam.H))
        if reflect and it["z"] == 0.0:
            bb = lay.getbbox()
            if bb and v < cam.H:
                top = max(0, int(v) - (bb[3] - bb[1]))
                ref = lay.crop((0, top, cam.W, int(v))).transpose(Image.FLIP_TOP_BOTTOM)
                hgt = min(ref.height, cam.H - int(v))
                if hgt > 4:
                    ref = ref.crop((0, 0, cam.W, hgt))
                    fade = Image.linear_gradient("L").resize((cam.W, hgt)).point(lambda q: int((255 - q) * reflect))
                    ref.putalpha(ImageChops.multiply(ref.getchannel("A"), fade))
                    frame.alpha_composite(ref.filter(ImageFilter.GaussianBlur(2)), (0, int(v) - 1))
        r = S3.coc(cam, d, focus, fstop)
        if r > 0.6:
            bb = lay.getbbox()
            if bb:
                pad = int(min(12, r) * 3) + 2
                bb = (max(0, bb[0] - pad), max(0, bb[1] - pad), min(cam.W, bb[2] + pad), min(cam.H, bb[3] + pad))
                lay.paste(S3.soft(lay.crop(bb), min(12, r)), bb[:2])
        frame.alpha_composite(lay)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--every", type=int, default=1, help="draw every Nth frame and hold it (faster drafts)")
    ap.add_argument("--first", type=int, default=1)
    ap.add_argument("--last", type=int, default=0)
    ap.add_argument("--only", help="text file with the frame numbers to draw (one per line)")
    a = ap.parse_args()
    plan = read_json(a.plan)
    R = Renderer(plan, a.scale)
    os.makedirs(a.out, exist_ok=True)
    total = int(round(plan["seconds"] * R.fps))
    frames = range(max(1, a.first), (a.last or total) + 1)
    if a.only:
        want = {int(x) for x in open(a.only).read().split()}
        frames = [f for f in frames if f in want]
    last = None
    for f in frames:
        if a.every > 1 and (f - 1) % a.every and last is not None:
            last.save(os.path.join(a.out, "f_%04d.png" % f))
            continue
        last = R.frame(f)
        last.save(os.path.join(a.out, "f_%04d.png" % f), compress_level=1)
    print("animatic: %d frames %dx%d -> %s" % (len(frames), R.W, R.H, a.out))


if __name__ == "__main__":
    main()
