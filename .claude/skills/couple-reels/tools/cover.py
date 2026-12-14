"""Reel cover (1080x1920) for Instagram: one rendered frame of the reel + a big Hinglish title.
Everything that matters sits inside the centre 1080x1440 (what the profile grid shows).

  python3 tools/cover.py out/work/<day>/<reel>/hi/plan.json 1.2 "Har shaadi mein|woh EK aunty…" out/covers/x.png [top|bottom]
      (time in seconds into the reel; "|" = line break; a word in CAPS is drawn in yellow; title at the top or bottom)
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFilter, ImageFont

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import ASSETS, REPO, load, read_json  # noqa: E402

INK = (24, 16, 22)
YEL = (255, 214, 63)


def frame(plan, t):
    p = read_json(plan)
    f = max(1, int(round(t * p["render"]["fps"])))
    with tempfile.TemporaryDirectory() as d:
        p["no_blink"] = True                                   # a cover never catches a blink
        plan = os.path.join(d, "plan.json")
        with open(plan, "w", encoding="utf-8") as fh:
            json.dump(p, fh, ensure_ascii=False)
        lst = os.path.join(d, "only.txt")
        open(lst, "w").write(str(f))
        for tool, args in (("animatic.py", [plan, os.path.join(d, "raw"), "--scale", "1.0"]),
                           ("fx.py", [plan, os.path.join(d, "raw"), os.path.join(d, "fx")])):
            subprocess.run([sys.executable, os.path.join(T, tool)] + args + ["--first", str(f), "--last", str(f), "--only", lst],
                           cwd=REPO, check=True, capture_output=True)
        return Image.open(os.path.join(d, "fx", "f_%04d.png" % f)).convert("RGB")


def cover(plan, t, title, out, where="top"):
    im = frame(plan, t).resize((1080, 1920))
    W, H = im.size
    # darken the top band softly so the title reads on any set
    shade = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(shade)
    n = len(title.split("|"))
    y0 = 300 if where == "top" else 1480 - 132 * n               # the title block, inside the centre 1080x1440
    for y in range(H):
        dist = abs(y - (y0 + 66 * n)) / (260 + 66 * n)
        if dist < 1:
            sd.line([(0, y), (W, y)], fill=int(165 * (1 - dist) ** 1.2))
    im = Image.composite(Image.new("RGB", (W, H), (12, 6, 14)), im, shade)
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(os.path.join(ASSETS, "fonts", "Poppins-ExtraBold.ttf"), 112)
    small = ImageFont.truetype(os.path.join(ASSETS, "fonts", "Poppins-Bold.ttf"), 46)
    lines = []
    for seg in title.split("|"):                                # wrap anything wider than the frame
        cur = ""
        for w in seg.split():
            nxt = (cur + " " + w).strip()
            if cur and d.textlength(nxt, font=big) > W - 110:
                lines.append(cur)
                cur = w
            else:
                cur = nxt
        lines.append(cur)
    if where != "top":
        y0 = 1480 - 132 * len(lines)
    y = y0
    for line in lines:
        words = line.split()
        widths = [d.textlength(w + " ", font=big) for w in words]
        x = (W - sum(widths) + d.textlength(" ", font=big)) / 2
        for w, ww in zip(words, widths):
            col = YEL if (w.isupper() and len(w) > 1) or w.endswith("?!") else (255, 255, 255)
            d.text((x, y), w, font=big, fill=col, stroke_width=12, stroke_fill=INK)
            x += ww
        y += 132
    brand = load("brand")
    nm = read_json(plan).get("names")          # this reel's names (a new pair every reel from 15 Dec 2026)
    couple = "%s & %s" % (nm["abhishek"][0], nm["vidhi"][0]) if nm else brand["couple"]
    tag = "%s  ·  %s" % (couple, brand["page"])
    tw = d.textlength(tag, font=small)
    pad = 26
    ty = 1560 if where == "top" else 300
    box = [(W - tw) / 2 - pad, ty - pad, (W + tw) / 2 + pad, ty + 58 + pad]
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle(box, 40, fill=(255, 214, 63, 240), outline=(255, 255, 255, 255), width=5)
    im = Image.alpha_composite(im.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(0.6))).convert("RGB")
    d = ImageDraw.Draw(im)
    d.text(((W - tw) / 2, ty), tag, font=small, fill=INK)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    im.save(out)
    print("cover -> %s" % out)


def auto(plan, out):
    """the hook card's text as the title, a frame near the end of the first beat (faces reacting), title at the bottom"""
    p = read_json(plan)
    hook = next((o["text"] for o in p["overlays"] if o["kind"] in ("hook", "question")), p["overlays"][0].get("text", ""))
    words = hook.split()
    title = " ".join(words[:(len(words) + 1) // 2]) + "|" + " ".join(words[(len(words) + 1) // 2:]) if len(words) > 2 else hook
    cover(plan, round(p["beats"][0][1] * 0.8, 2), title, out, "bottom")


if __name__ == "__main__":
    if sys.argv[1] == "--auto":                    # python3 tools/cover.py --auto plan.json out.png
        auto(sys.argv[2], sys.argv[3])
    else:
        cover(sys.argv[1], float(sys.argv[2]), sys.argv[3], sys.argv[4], *(sys.argv[5:6] or ["top"]))
