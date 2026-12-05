"""Frames + plan -> final 9:16 MP4: title / info cards / captions / end card, voice + music, loudness, checks.

  python3 tools/finish.py out/<id>/plan.json out/<id>/frames out/<id>/final.mp4 [--draft]

- Text is drawn with Pillow + libraqm, so Devanagari (matras, conjuncts) shapes correctly; Blender cannot do that.
  Fonts: assets/fonts (Poppins for English / Roman, Hind for Devanagari; both SIL OFL).
- Every overlay stays inside the safe zone (data/render.json) - the bottom 20 % belongs to the Reels/Shorts UI.
- Audio: music is ducked under the voice (sidechain), then the mix is normalised to -14 LUFS. No voice and no music
  -> a silent track (platforms expect one). Use only original or licensed music.
- One picture, two languages: plans built with make_plan.py --fixed-timing share the frames; this tool checks the
  frame count against the plan, so a mismatched pair fails instead of drifting.
- Output is checked with ffprobe: 1080x1920, 30 fps, 25-45 s. Exit 2 on any failure.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ASSETS, REPO, load, read_json  # noqa: E402

GOLD = (233, 196, 106)
INK = (24, 16, 22)


def font(plan, size, bold=True):
    dev = plan["lang"] == "hi" and plan.get("screen_script") == "devanagari"
    name = ("Hind-Bold.ttf" if bold else "Hind-SemiBold.ttf") if dev else ("Poppins-ExtraBold.ttf" if bold else "Poppins-Bold.ttf")
    path = os.path.join(ASSETS, "fonts", name)
    try:
        return ImageFont.truetype(path, size, layout_engine=ImageFont.Layout.RAQM)
    except (OSError, KeyError):
        return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        nxt = (cur + " " + w).strip()
        if draw.textlength(nxt, font=fnt) <= max_w or not cur:
            cur = nxt
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(img, lines_fonts, cx, top, max_w, fill=(255, 255, 255), stroke=6, gap=14, panel=None):
    """lines_fonts = [(text, font)], centred at cx from y=top; optional rounded panel behind; returns bottom y"""
    d = ImageDraw.Draw(img)
    rows = []
    for text, fnt in lines_fonts:
        for ln in wrap(d, text, fnt, max_w):
            box = d.textbbox((0, 0), ln, font=fnt, stroke_width=stroke)
            rows.append((ln, fnt, box[2] - box[0], box[3] - box[1], box))
    h = sum(r[3] for r in rows) + gap * (len(rows) - 1)
    if panel:
        w = max(r[2] for r in rows)
        pad = 34
        d.rounded_rectangle([cx - w / 2 - pad, top - pad, cx + w / 2 + pad, top + h + pad], 36, fill=panel[0], outline=panel[1],
                            width=5 if panel[1] else 0)
    y = top
    for ln, fnt, w, hh, box in rows:
        d.text((cx - w / 2 - box[0], y - box[1]), ln, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=INK)
        y += hh + gap
    return y


def draw_overlay(plan, o, W, H):
    sz = load("render")["safe_zone"]
    x0, x1 = sz["x"][0] * W, sz["x"][1] * W
    y0, y1 = sz["y"][0] * H, sz["y"][1] * H
    max_w = (x1 - x0) - 80
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = W / 2
    k = o["kind"]
    if k == "title":
        text_block(img, [(o["text"], font(plan, 74))], cx, y0 + 30, max_w, stroke=8)
    elif k == "caption":                     # subtitle of the spoken line: bottom-anchored, 1-3 lines, soft panel
        fnt = font(plan, 54, False)
        d = ImageDraw.Draw(img)
        n = len(wrap(d, o["text"], fnt, max_w - 60))
        hh = d.textbbox((0, 0), "Hg", font=fnt, stroke_width=6)
        top = y1 - 70 - n * (hh[3] - hh[1]) - 12 * (n - 1)
        text_block(img, [(o["text"], fnt)], cx, top, max_w - 60, stroke=6, gap=12, panel=((12, 8, 14, 120), None))
    elif k == "end_card":
        f1, f2 = font(plan, 60), font(plan, 40, False)
        text_block(img, [(o["lines"][0], f1)] + [(t, f2) for t in o["lines"][1:]], cx, y0 + 10, max_w,
                   fill=(255, 255, 255), stroke=5, gap=16, panel=((20, 12, 18, 170), GOLD + (255,)))
    elif k in ("hook", "question"):          # the scroll-stopper: big, bold, at the very top of the safe zone (above the heads)
        text_block(img, [(o["text"], font(plan, 90))], cx, y0 + 10, max_w, fill=(255, 214, 63) if k == "hook" else (255, 255, 255), stroke=10, gap=8)
    elif k == "reveal":
        text_block(img, [(o["text"], font(plan, 64))], cx, y0 + 60, max_w, fill=(255, 255, 255), stroke=7,
                   panel=((180, 20, 60, 200), (255, 214, 63, 255)))
    elif k == "cta":                         # bottom-anchored ABOVE the (up to 3-line) subtitle, never on top of it
        fnt = font(plan, 60)
        d = ImageDraw.Draw(img)
        n = len(wrap(d, o["text"], fnt, max_w))
        hh = d.textbbox((0, 0), "Hg", font=fnt)
        top = y1 - 420 - n * (hh[3] - hh[1]) - 14 * (n - 1)
        text_block(img, [(o["text"], fnt)], cx, top, max_w, fill=(24, 16, 22), stroke=0,
                   panel=((255, 214, 63, 235), (255, 255, 255, 255)))
    elif k == "countdown":
        d = ImageDraw.Draw(img)
        fnum, flab = font(plan, 300), font(plan, 64)
        num = str(o["number"])
        bb = d.textbbox((0, 0), num, font=fnum, stroke_width=12)
        d.text((cx - (bb[2] - bb[0]) / 2 - bb[0], y0 + 60 - bb[1]), num, font=fnum, fill=(255, 214, 63), stroke_width=12, stroke_fill=INK)
        yb = text_block(img, [(o["label"], flab)], cx, y0 + 60 + (bb[3] - bb[1]) + 20, max_w, stroke=7)
        text_block(img, [(o["text"], font(plan, 44, False))], cx, yb + 10, max_w, stroke=5)
    elif k == "palette":                     # dress planner card: colours + wear / skip
        d = ImageDraw.Draw(img)
        top, pw = y0 + 40, max_w + 40
        fl, ft = font(plan, 40), font(plan, 40, False)
        lw = max(d.textlength(o["wear_label"] + "  ", font=fl), d.textlength(o["avoid_label"] + "  ", font=fl))
        n_lines = sum(len(wrap(d, it, ft, pw - 120 - lw)) for it in o["wear"] + o["avoid"])
        rows_h = 150 + 2 * 46 + 60 + 66 * n_lines + 10 * (len(o["wear"]) + len(o["avoid"])) + 30
        d.rounded_rectangle([cx - pw / 2, top, cx + pw / 2, top + rows_h], 40, fill=(18, 12, 18, 210), outline=GOLD + (255,), width=5)
        yb = text_block(img, [(o["title"], font(plan, 54))], cx, top + 34, max_w - 40, fill=GOLD, stroke=0)
        n, r = len(o["colors"]), 46
        gap = (pw - 120) / max(1, n)
        for j, (nm, hx) in enumerate(o["colors"]):
            x = cx - pw / 2 + 60 + gap * (j + 0.5)
            col = tuple(int(hx.lstrip("#")[q:q + 2], 16) for q in (0, 2, 4))
            d.ellipse([x - r, yb + 24, x + r, yb + 24 + 2 * r], fill=col + (255,), outline=(255, 255, 255, 255), width=4)
        y = yb + 24 + 2 * r + 34
        for label, items, colr in ((o["wear_label"], o["wear"], (140, 230, 160)), (o["avoid_label"], o["avoid"], (255, 140, 140))):
            for it in items:
                d.text((cx - pw / 2 + 50, y), label, font=fl, fill=colr)
                for ln in wrap(d, it, ft, pw - 120 - lw):
                    d.text((cx - pw / 2 + 50 + lw, y), ln, font=ft, fill=(255, 255, 255))
                    y += 66
                y += 10
    elif k == "schedule":
        text_block(img, [(ln, font(plan, 40, False)) for ln in o["lines"]], cx, y0 + 60, max_w,
                   fill=(255, 255, 255), stroke=0, gap=26, panel=((18, 12, 18, 210), GOLD + (255,)))
    else:                                    # date / venue / dress_code / sub_events info cards
        text_block(img, [(o["text"], font(plan, 50))], cx, y0 + 30, max_w, fill=GOLD, stroke=6,
                   panel=((20, 12, 18, 150), GOLD + (255,)))
    bb = img.getchannel("A").getbbox()
    if bb and (bb[0] < x0 - 40 or bb[2] > x1 + 40 or bb[1] < y0 - 40 or bb[3] > y1 + 40):
        raise SystemExit("overlay %s leaves the safe zone: %s" % (k, bb))
    return img


def _path(p):
    return None if not p else (p if os.path.isabs(p) else os.path.join(REPO, p))


def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate:format=duration", "-of", "json", path],
                         capture_output=True, text=True, check=True).stdout
    j = json.loads(out)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(num) / float(den), float(j["format"]["duration"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("frames")
    ap.add_argument("out")
    ap.add_argument("--draft", action="store_true", help="frames may be smaller (animatic); they are scaled up")
    a = ap.parse_args()
    plan = read_json(a.plan)
    spec = load("render")
    W, H, fps = spec["width"], spec["height"], spec["fps"]
    files = sorted(glob.glob(os.path.join(a.frames, "f_*.png")))
    want = int(round(plan["seconds"] * fps))
    if len(files) != want:
        print("ERROR %d frames in %s, plan needs %d (%.2f s): render all chunks / use the plan these frames were made from"
              % (len(files), a.frames, want, plan["seconds"]))
        return 2
    fw, fh = Image.open(files[0]).size
    if (fw, fh) != (W, H) and not a.draft:
        print("ERROR frames are %dx%d, final must be %dx%d (pass --draft for an animatic)" % (fw, fh, W, H))
        return 2
    tmp = tempfile.mkdtemp(prefix="finish_")
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-start_number", "1", "-i", os.path.join(a.frames, "f_%04d.png")]
    filt = ["[0:v]scale=%d:%d:flags=lanczos,format=rgba[v0]" % (W, H)]
    last = "v0"
    n_in = 1
    for i, o in enumerate(plan["overlays"]):
        png = os.path.join(tmp, "ov_%02d.png" % i)
        draw_overlay(plan, o, W, H).save(png)
        dur = max(0.3, o["end"] - o["start"])
        cmd += ["-loop", "1", "-t", "%.3f" % dur, "-framerate", str(fps), "-i", png]
        fd = min(0.25, dur / 3)
        filt.append("[%d:v]format=rgba,fade=in:st=0:d=%.2f:alpha=1,fade=out:st=%.3f:d=%.2f:alpha=1,setpts=PTS+%.3f/TB[o%d]"
                    % (n_in, fd, dur - fd, fd, o["start"], i))
        filt.append("[%s][o%d]overlay=0:0:enable='between(t,%.3f,%.3f)':eof_action=pass[v%d]" % (last, i, o["start"], o["end"], i + 1))
        last = "v%d" % (i + 1)
        n_in += 1
    filt.append("[%s]format=yuv420p[vout]" % last)
    au = plan.get("audio") or {}
    voice, music = _path(au.get("voice")), _path(au.get("music"))
    dur = plan["seconds"]
    if voice:
        cmd += ["-i", voice]
        vi = n_in
        n_in += 1
    if music:
        cmd += ["-stream_loop", "-1", "-i", music]
        mi = n_in
        n_in += 1
    lufs = au.get("lufs", -14)
    if voice and music:
        filt.append("[%d:a]aresample=48000,apad,atrim=0:%.3f,asplit=2[va][vs]" % (vi, dur))
        filt.append("[%d:a]aresample=48000,atrim=0:%.3f,volume=-%sdB,afade=out:st=%.3f:d=1.5[mu]" % (mi, dur, au.get("duck_db", 18) - 10, dur - 1.5))
        filt.append("[mu][vs]sidechaincompress=threshold=0.02:ratio=10:attack=15:release=350[md]")
        filt.append("[va][md]amix=inputs=2:normalize=0,loudnorm=I=%s:TP=-1.5:LRA=11[aout]" % lufs)
    elif voice or music:
        src = vi if voice else mi
        filt.append("[%d:a]aresample=48000,apad,atrim=0:%.3f,afade=out:st=%.3f:d=1.0,loudnorm=I=%s:TP=-1.5:LRA=11[aout]" % (src, dur, dur - 1.0, lufs))
    else:
        cmd += ["-f", "lavfi", "-t", "%.3f" % dur, "-i", "anullsrc=r=48000:cl=stereo"]
        filt.append("[%d:a]anull[aout]" % n_in)
    cmd += ["-filter_complex", ";".join(filt), "-map", "[vout]", "-map", "[aout]", "-r", str(fps), "-t", "%.3f" % dur,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            "-ar", "48000", "-movflags", "+faststart", a.out]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    subprocess.run(cmd, check=True)
    w, h, r, d = probe(a.out)
    ok = (w, h) == (W, H) and abs(r - fps) < 0.01 and spec["min_seconds"] <= d <= spec["max_seconds"] + 0.1
    print("%s %s: %dx%d @ %.2f fps, %.2f s" % ("PASS" if ok else "FAIL", a.out, w, h, r, d))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
