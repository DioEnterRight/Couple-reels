"""Turn exported full-canvas layers into a render-ready rig.

  python3 tools/prep_assets.py                 # every character x every event
  python3 tools/prep_assets.py vidhi E3       # one

Reads  assets/characters/<who>/joints.json, base/*.png, outfits/<event>/*.png (+ outfit.json)
Writes assets/characters/<who>/build/<event>/<part>.png (cropped to its pixels) + rig.json:
  joints in metres (x right, z up, origin = pelvis), every bone's pivot, every part's centre/size/bone/z-order,
  and the face variants. The renderers (render_blender.py, preview2d.py) only read rig.json.
Identity parts come from base/; an outfit may override hand_l / hand_r (bangles, mehendi) and hair_front / hair_back
(that event's hairstyle). Nothing else crosses over.
"""
import os
import sys
import re  # noqa: E402
HAND_SUFFIX = re.compile(r"_(fist|point|namaste|relax|palm|aim)$")      # hand shapes share the hand bone and z

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import build_dir, char_dir, load, outfit_dir, read_json, write_json  # noqa: E402

FACE_SLOTS = ("eyes", "brows", "mouth")


class AssetError(Exception):
    pass


def _open(path, canvas):
    im = Image.open(path)
    if im.mode != "RGBA":
        raise AssetError("%s: must be RGBA PNG with transparency (is %s)" % (path, im.mode))
    if list(im.size) != list(canvas):
        raise AssetError("%s: is %sx%s, every layer must be the full canvas %sx%s (export layers at canvas size)"
                         % (path, im.size[0], im.size[1], canvas[0], canvas[1]))
    return im


def prep(who, outfit):
    chars = load("characters")
    spec, rig = chars["parts"], chars["rig"]
    meta = chars["characters"][who]
    jfile = read_json(os.path.join(char_dir(who), "joints.json"))
    canvas, J = jfile["canvas"], jfile["joints"]
    missing = [k for k in chars["joints"]["required"] if k not in J]
    if missing:
        raise AssetError("%s joints.json lacks: %s" % (who, ", ".join(missing)))
    ground = max(J["toe_l"][1], J["toe_r"][1], J["ankle_l"][1], J["ankle_r"][1])
    body_px = ground - J["head_top"][1]
    s = meta["height_m"] / body_px
    px0, py0 = J["pelvis"]

    def m(p):
        return [round((p[0] - px0) * s, 5), round((py0 - p[1]) * s, 5)]

    odir = outfit_dir(who, outfit)
    if not os.path.isdir(odir):
        raise AssetError("no outfit folder %s" % odir)
    ojson = os.path.join(odir, "outfit.json")
    hide = read_json(ojson).get("hide", []) if os.path.exists(ojson) else []
    bdir = os.path.join(char_dir(who), "base")
    sources = {}
    for name in spec["base_required"] + spec["base_optional"]:
        f = os.path.join(bdir, name + ".png")
        if os.path.exists(f):
            sources[name] = f
    for slot, variants in spec["face_slots"].items():
        for v in variants:
            f = os.path.join(bdir, "%s_%s.png" % (slot, v))
            if os.path.exists(f):
                sources["%s_%s" % (slot, v)] = f
    for name in spec["outfit_required"] + spec["outfit_optional"]:
        f = os.path.join(odir, name + ".png")
        if os.path.exists(f):
            sources[name] = f                     # outfit hands / hair override base for this event only
    need = [p for p in spec["base_required"] if p not in sources]
    need += [p for p in spec["outfit_required"] if p not in sources and p not in hide]
    need += ["%s_%s" % (sl, v) for sl, vs in spec["face_slots"].items() for v in vs if "%s_%s" % (sl, v) not in sources]
    if need:
        raise AssetError("%s %s missing layers: %s" % (who, outfit, ", ".join(need)))

    out = build_dir(who, outfit)
    os.makedirs(out, exist_ok=True)
    z_order = rig["z_order"]
    parts = []
    for name, f in sorted(sources.items()):
        if name in hide or name in ("back_view", "three_quarter"):
            continue
        im = _open(f, canvas)
        box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
        if box is None:
            continue
        pad = 2
        box = (max(0, box[0] - pad), max(0, box[1] - pad), min(canvas[0], box[2] + pad), min(canvas[1], box[3] + pad))
        im.crop(box).save(os.path.join(out, name + ".png"), optimize=True)
        slot = name.split("_")[0] if name.split("_")[0] in FACE_SLOTS else None
        bone = "head" if slot else rig["part_bone"].get(HAND_SUFFIX.sub("", name), "torso")
        zkey = slot or HAND_SUFFIX.sub("", name)
        z = z_order.index(zkey) if zkey in z_order else z_order.index("torso")
        c = m(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2))
        parts.append({"name": name, "file": name + ".png", "bone": bone, "slot": slot, "z": z,
                      "cx": c[0], "cz": c[1], "w": round((box[2] - box[0]) * s, 5), "h": round((box[3] - box[1]) * s, 5)})
    bones = {b: {"parent": v["parent"], "pivot": m(J[v["pivot"]])} for b, v in rig["bones"].items()}
    face = {sl: sorted(p["name"][len(sl) + 1:] for p in parts if p["slot"] == sl) for sl in FACE_SLOTS}
    rigj = {"who": who, "outfit": outfit, "height_m": meta["height_m"], "metres_per_px": s,
            "pelvis_height_m": round((ground - py0) * s, 5), "joints": {k: m(v) for k, v in J.items()},
            "bones": bones, "parts": sorted(parts, key=lambda p: (p["z"], p["name"])), "face": face, "hide": hide,
            "placeholder": bool(jfile.get("placeholder"))}
    write_json(os.path.join(out, "rig.json"), rigj)
    return rigj


def main(argv):
    ev = list(load("looks")["looks"]) + list(load("sets")["looks"])       # event outfits + casual looks
    whos = list(load("characters")["characters"])
    targets = [(argv[0], argv[1])] if len(argv) >= 2 else [(w, e) for w in whos for e in ev]
    bad = 0
    for w, e in targets:
        try:
            r = prep(w, e)
            print("OK   %-7s %s  %d parts" % (w, e, len(r["parts"])))
        except (AssetError, FileNotFoundError) as x:
            bad += 1
            print("FAIL %-7s %s  %s" % (w, e, x))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
