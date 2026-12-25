"""Shared writer for abhishek.py / vidhi.py.

  python3 art/toon/<who>.py                 # every layer: joints.json, base/, outfits/<look>/ (+ outfit.json)
  python3 art/toon/<who>.py C1 V1           # those looks only (+ base)
  python3 art/toon/<who>.py --preview [..]  # a contact sheet of the looks (out/toon_<who>.png), nothing written
"""
import json
import os

from PIL import Image

import kit as K

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def sole_y(b):
    """the floor under the shoes (drawing units)"""
    return b.q(0, b.g["floor"])[1]


def _clear(folder):
    if os.path.isdir(folder):
        for f in os.listdir(folder):
            if f.endswith(".png") or f == "outfit.json":
                os.remove(os.path.join(folder, f))


def preview(mod, looks, path, scale=0.16, face=("open", "neutral", "smile")):
    base = mod.base()
    cells = []
    for lk in looks:
        L, hide = mod.outfit(lk)
        lay = dict(base, **L)
        im = K.render(K.compose(lay, hide, *face), scale)
        im = im.crop((int(150 * scale), int(250 * scale), int(1900 * scale), int(4050 * scale)))
        bg = Image.new("RGBA", im.size, (236, 232, 226, 255))
        bg.alpha_composite(im)
        cells.append(bg.convert("RGB"))
    w, h = cells[0].size
    cols = min(len(cells), 7)
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new("RGB", (w * cols, h * rows), "white")
    for i, c in enumerate(cells):
        sheet.paste(c, ((i % cols) * w, (i // cols) * h))
    sheet.save(path)
    return path


def main(who, mod, args):
    looks = [a for a in args if not a.startswith("-")] or list(mod.LOOKS)
    if "--preview" in args:
        print(preview(mod, looks, os.path.join(REPO, "out", "toon_%s.png" % who)))
        return
    out = os.path.join(REPO, "assets", "characters", who)
    b = mod.B
    jj = {"canvas": [K.W, K.H], "joints": b.joints_px(sole_y(b)), "style": "toon-sheet-2026-12-26", "source": "art/toon/%s.py" % who}
    with open(os.path.join(out, "joints.json"), "w") as fh:
        json.dump(jj, fh, indent=2)
    bdir = os.path.join(out, "base")
    _clear(bdir)
    K.save_layers(mod.base(), bdir)
    print("base", who)
    for lk in looks:
        L, hide = mod.outfit(lk)
        od = os.path.join(out, "outfits", lk)
        os.makedirs(od, exist_ok=True)
        _clear(od)
        K.save_layers({k: v for k, v in L.items() if k not in hide}, od)
        with open(os.path.join(od, "outfit.json"), "w") as fh:
            json.dump({"outfit": lk, "hide": hide}, fh, indent=2)
        print("outfit", who, lk)
