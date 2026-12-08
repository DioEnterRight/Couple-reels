"""Fast 2D preview of a rig (no Blender): model sheet, expression sheet, motion GIF.

  python3 tools/preview2d.py sheet  vidhi E3 out/vidhi_E3_sheet.png       # A-pose + every expression
  python3 tools/preview2d.py motion vidhi E3 thumka out/thumka.gif --bpm 124 --seconds 4
  python3 tools/preview2d.py motions abhishek E1 out/abhishek_E1_motions.png      # one frame of every motion
  python3 tools/preview2d.py joints vidhi E3 out/vidhi_joints.png          # A-pose with joints.json marked

Uses the same rig.json and motions.py as render_blender.py, so what you see here is what the render moves.
Run tools/prep_assets.py first.
"""
import argparse
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motions  # noqa: E402
from common import build_dir, load, read_json  # noqa: E402


def rot(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def fore_scale(pose, bone):
    """forearm length on screen (1 = side-on, ~0.45 = pointing at the camera): pose keys fs_l / fs_r"""
    if bone in ("forearm_l", "forearm_r"):
        return max(0.35, min(1.0, pose.get("fs_" + bone[-1], 1.0)))
    if bone in ("upper_arm_l", "upper_arm_r"):        # us_l / us_r: the elbow comes forward (a hand up to the own face)
        return max(0.45, min(1.0, pose.get("us_" + bone[-1], 1.0)))
    return 1.0


def hand_scale(pose, bone):
    """a hand closer to the camera reads a little bigger: pose keys hs_l / hs_r"""
    if bone in ("hand_l", "hand_r"):
        return max(0.8, min(1.3, pose.get("hs_" + bone[-1], 1.0)))
    return 1.0


HAND_VARIANTS = ("fist", "point", "namaste", "relax", "palm", "aim")


def hands_drawn(rig, pose):
    """the hand part per side this pose shows: pose['shape'] = {"l": "palm", "r": "relax"} ("open" = the plain hand);
    a shape the rig does not have falls back to the plain hand"""
    names = {p["name"] for p in rig["parts"]}
    out = set()
    for sd in "lr":
        shp = (pose.get("shape") or {}).get(sd, "relax")
        nm = "hand_%s_%s" % (sd, shp) if shp != "open" else "hand_" + sd
        out.add(nm if nm in names else "hand_" + sd)
    return out


def part_shown(p, face, hands):
    if p["slot"] and p["name"] != "%s_%s" % (p["slot"], face[p["slot"]]):
        return False
    if p["name"] == "blush" and not face.get("blush"):
        return False
    if p["name"].startswith("hand_"):
        return p["name"] in hands
    return True


def part_xform(rig, pose, wb, p):
    """part centre (metres), angle and its (sx, sy) stretch: forearms foreshorten along their length, hands scale"""
    bx, bz, ba = wb[p["bone"]]
    piv = rig["bones"][p["bone"]]["pivot"]
    fs, hs = fore_scale(pose, p["bone"]), hand_scale(pose, p["bone"])
    m = fs * hs
    off = rot(((p["cx"] - piv[0]) * m, (p["cz"] - piv[1]) * m), ba)
    return bx + off[0], bz + off[1], ba, hs, fs * hs


def world_bones(rig, pose):
    """bone -> (pivot x, pivot z, world angle) in character space (metres, pelvis at its rest height)"""
    B = rig["bones"]
    out = {}

    def solve(b):
        if b in out:
            return out[b]
        par = B[b]["parent"]
        if par is None:
            out[b] = (pose["root_dx"], rig["pelvis_height_m"] + pose["root_dz"], pose["root_rot"])
            return out[b]
        px, pz, pa = solve(par)
        off = (B[b]["pivot"][0] - B[par]["pivot"][0], B[b]["pivot"][1] - B[par]["pivot"][1])
        fs = fore_scale(pose, par)                    # a forearm pointing at the camera looks shorter (foreshortened)
        o = rot((off[0] * fs, off[1] * fs), pa)
        out[b] = (px + o[0], pz + o[1], pa + pose.get(b, 0.0))
        return out[b]

    for b in B:
        solve(b)
    return out


def face_choice(expr_name, mouth_override=None, blink=False):
    ex = load("expressions")["expressions"].get(expr_name or "neutral", {})
    eyes = "closed" if blink else ex.get("eyes", "open")
    return {"eyes": eyes, "brows": ex.get("brows", "neutral"), "mouth": mouth_override or ex.get("mouth", "X"),
            "blush": bool(ex.get("blush"))}


_IMG = {}


def _img(path):
    if path not in _IMG:
        _IMG[path] = Image.open(path).convert("RGBA")
    return _IMG[path]


def compose(rig, pose, face, ppm=380, size=(900, 1000)):
    """draw one pose; returns RGBA image (feet on the bottom margin, character centred)"""
    W, H = size
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ground = H - 40
    wb = world_bones(rig, pose)
    folder = build_dir(rig["who"], rig["outfit"])
    hands = hands_drawn(rig, pose)
    for p in rig["parts"]:
        if not part_shown(p, face, hands):
            continue
        cx, cz, ba, sx, sy = part_xform(rig, pose, wb, p)
        im = _img(os.path.join(folder, p["file"]))
        k = ppm * rig["metres_per_px"]
        im = im.resize((max(1, int(im.width * k * sx)), max(1, int(im.height * k * sy))), Image.LANCZOS)
        im = im.rotate(ba, resample=Image.BICUBIC, expand=True)
        X = W / 2 + cx * ppm
        Y = ground - cz * ppm
        canvas.alpha_composite(im, (int(round(X - im.width / 2)), int(round(Y - im.height / 2))))
    f = pose.get("flip", 1.0)
    if abs(f - 1.0) > 1e-3:
        w = max(1, int(abs(f) * W))
        sq = canvas.resize((w, H), Image.LANCZOS)
        if f < 0:
            sq = sq.transpose(Image.FLIP_LEFT_RIGHT)
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(sq, ((W - w) // 2, 0))
    return canvas


def on_bg(img, bg=(236, 232, 226)):
    out = Image.new("RGBA", img.size, bg + (255,))
    out.alpha_composite(img)
    return out.convert("RGB")


def label(img, text):
    d = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("DejaVuSans-Bold.ttf", 28)
    except OSError:
        f = ImageFont.load_default()
    d.text((14, 10), text, fill=(30, 30, 30), font=f)
    return img


def grid(cells, cols):
    w, h = cells[0].size
    rows = (len(cells) + cols - 1) // cols
    g = Image.new("RGB", (w * cols, h * rows), (255, 255, 255))
    for i, c in enumerate(cells):
        g.paste(c, ((i % cols) * w, (i // cols) * h))
    return g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sheet", "motion", "motions", "joints", "duet"])
    ap.add_argument("who")
    ap.add_argument("event")
    ap.add_argument("rest", nargs="+")
    ap.add_argument("--bpm", type=float, default=0)
    ap.add_argument("--seconds", type=float, default=4)
    ap.add_argument("--fps", type=int, default=15)
    a = ap.parse_args()
    bpm = a.bpm or load("looks")["looks"].get(a.event, {}).get("bpm", 100)
    out = a.rest[-1]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if a.mode == "duet":                         # both dancing together:  preview2d.py duet couple E3 twirl out/twirl.gif
        rigs = {w: read_json(os.path.join(build_dir(w, a.event), "rig.json")) for w in ("abhishek", "vidhi")}
        rests = {w: motions.rest_angles(r) for w, r in rigs.items()}
        ppm, frames = 300, []
        for i in range(int(a.seconds * a.fps)):
            t = i / a.fps
            img = Image.new("RGBA", (760, 680), (236, 232, 226, 255))
            for who, x in (("abhishek", -0.42), ("vidhi", 0.42)):
                pose = motions.pose_at([{"start": 0, "motion": "duet_%s@%s" % (a.rest[0], who)}], t, bpm,
                                       0.4 if who == "abhishek" else 1.3, rest=rests[who])
                c = compose(rigs[who], pose, face_choice("happy"), ppm=ppm, size=(700, 680))
                img.alpha_composite(c, (int(30 + x * ppm), 0))
            frames.append(img.convert("RGB"))
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(1000 / a.fps), loop=0)
        print("wrote", out)
        return
    rig = read_json(os.path.join(build_dir(a.who, a.event), "rig.json"))
    rest = motions.rest_angles(rig)
    if a.mode == "joints":                       # A-pose with every joint marked: check joints.json by eye
        ppm = 380
        img = on_bg(compose(rig, motions.zero(), face_choice("neutral"), ppm=ppm))
        d = ImageDraw.Draw(img)
        W, H = img.size
        for name, (x, z) in rig["joints"].items():
            X, Y = W / 2 + x * ppm, (H - 40) - (z + rig["pelvis_height_m"]) * ppm
            d.ellipse([X - 6, Y - 6, X + 6, Y + 6], fill=(220, 30, 40))
            d.text((X + 8, Y - 8), name, fill=(220, 30, 40))
        img.save(out)
    elif a.mode == "sheet":
        cells = [label(on_bg(compose(rig, motions.zero(), face_choice("neutral"))), "A-pose (as drawn)")]
        for e in load("expressions")["expressions"]:
            cells.append(label(on_bg(compose(rig, motions.resolve(motions.m_idle(0.0, bpm, 0), rest), face_choice(e))), e))
        grid(cells, 4).save(out)
    elif a.mode == "motions":
        cells = []
        for name in motions.names():
            p = motions.resolve(motions.motion_pose(name, 0.6, bpm), rest)
            cells.append(label(on_bg(compose(rig, p, face_choice("smile"), size=(700, 1000), ppm=330)), name))
        grid(cells, 6).save(out)
    else:
        name = a.rest[0]
        frames = []
        n = int(a.seconds * a.fps)
        for i in range(n):
            t = i / a.fps
            p = motions.pose_at([{"start": 0, "motion": name}], t, bpm, rest=rest)
            frames.append(on_bg(compose(rig, p, face_choice("happy"), size=(700, 1000), ppm=330)))
        frames[0].save(out, save_all=True, append_images=frames[1:], duration=int(1000 / a.fps), loop=0)
    print("wrote", out)


if __name__ == "__main__":
    main()
