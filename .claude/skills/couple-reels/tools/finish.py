"""Frames + plan -> final 9:16 MP4: title / info cards / captions / end card, voice + music, loudness, checks.

  python3 tools/finish.py out/<id>/plan.json out/<id>/frames out/<id>/final.mp4 [--draft]

- Text is drawn with Pillow + libraqm, so Devanagari (matras, conjuncts) shapes correctly; Blender cannot do that.
  Fonts: assets/fonts (Poppins for English / Roman, Hind for Devanagari; both SIL OFL).
- Every overlay stays inside the safe zone (data/render.json): not in the top 11 %, the bottom 17 % or the side 14 %
  (Instagram's buttons). Screen template (owner, 15 Dec 2026): the subtitle in the middle band right under the faces
  (from 52 %), cards in the box above the heads (12-21 %) or below the subtitle (60-77 %), eyes on the upper third.
- Audio: music is ducked under the voice (sidechain), then the mix is normalised to -14 LUFS. No voice and no music
  -> a silent track (platforms expect one). Use only original or licensed music.
- One picture, two languages: plans built with make_plan.py --fixed-timing share the frames; this tool checks the
  frame count against the plan, so a mismatched pair fails instead of drifting.
- Output is checked with ffprobe: 1080x1920, 30 fps, 25-50 s (story + the spoken order pitch). Exit 2 on any failure.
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


def icon(kind, h):
    """small drawn icons for the end card (no emoji font needed on the render machine): a ring, an envelope"""
    s = 4                                                   # drawn big, scaled down: smooth edges
    H_ = h * s
    im = Image.new("RGBA", (int(H_ * 1.15), H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = im.width
    if kind == "ring":
        r = H_ * 0.30
        cx, cy = w / 2, H_ * 0.62
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK + (255,), width=int(H_ * 0.16))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD + (255,), width=int(H_ * 0.10))
        g = [(cx, H_ * 0.06), (cx + H_ * 0.17, H_ * 0.22), (cx, H_ * 0.40), (cx - H_ * 0.17, H_ * 0.22)]
        d.polygon(g, fill=(190, 235, 255, 255), outline=INK + (255,), width=int(H_ * 0.035))
        d.line([g[1], g[3]], fill=INK + (255,), width=int(H_ * 0.025))
    elif kind == "mail":
        x0, y0, x1, y1 = w * 0.06, H_ * 0.22, w * 0.94, H_ * 0.86
        d.rounded_rectangle([x0, y0, x1, y1], int(H_ * 0.08), fill=(255, 255, 255, 255), outline=INK + (255,), width=int(H_ * 0.06))
        d.line([(x0 + H_ * 0.05, y0 + H_ * 0.05), ((x0 + x1) / 2, (y0 + y1) / 2 + H_ * 0.04), (x1 - H_ * 0.05, y0 + H_ * 0.05)],
               fill=(230, 57, 70, 255), width=int(H_ * 0.07), joint="curve")
    return im.resize((max(1, w // s), max(1, h)), Image.LANCZOS)


COLORS = {"gold": (255, 214, 63), "soft": (236, 226, 238), "white": (255, 255, 255)}


def end_card_block(img, plan, lines, styles, cx, bottom, max_w):
    """the order pitch card: one row per line (size / colour / bold / an icon before or after), on a dark gold-edged
    panel at the BOTTOM of the safe zone - the faces stay free while one of them says the pitch (no subtitle then)"""
    d = ImageDraw.Draw(img)
    rows = []                                   # (text, font, fill, stroke, icon_before, icon_after)
    for i, text in enumerate(lines):
        st = styles[i] if i < len(styles) else {}
        size = st.get("size", 60 if i == 0 else 40)
        fnt = font(plan, size, st.get("bold", True))
        fill = COLORS.get(st.get("color", "white"), COLORS["white"])
        stroke = 5 if size >= 44 else 3
        pre, post = st.get("icon_before"), st.get("icon_after")
        room = max_w - (size * 1.25 if pre else 0) - (size * 1.25 if post else 0)
        parts = wrap(d, text, fnt, room)
        for j, ln in enumerate(parts):
            rows.append((ln, fnt, fill, stroke, pre if j == 0 else None, post if j == len(parts) - 1 else None, size))
    gap, pad = 14, 34
    meas = []
    for ln, fnt, fill, stroke, pre, post, size in rows:
        box = d.textbbox((0, 0), ln, font=fnt, stroke_width=stroke)
        ic = int(size * 1.0)
        tw = (box[2] - box[0]) + (ic * 1.15 + 12 if pre else 0) + (ic * 1.15 + 12 if post else 0)
        meas.append((box, tw, max(box[3] - box[1], ic if (pre or post) else 0), ic))
    h = sum(m[2] for m in meas) + gap * (len(rows) - 1)
    w = max(m[1] for m in meas)
    top = bottom - pad - h
    d.rounded_rectangle([cx - w / 2 - pad, top - pad, cx + w / 2 + pad, top + h + pad], 36, fill=(20, 12, 18, 190),
                        outline=GOLD + (255,), width=5)
    y = top
    for (ln, fnt, fill, stroke, pre, post, size), (box, tw, hh, ic) in zip(rows, meas):
        x = cx - tw / 2
        th = box[3] - box[1]
        if pre:
            im = icon(pre, ic)
            img.alpha_composite(im, (int(x), int(y + (hh - ic) / 2)))
            x += im.width + 12
        d.text((x - box[0], y + (hh - th) / 2 - box[1]), ln, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=INK)
        x += box[2] - box[0] + 12
        if post:
            img.alpha_composite(icon(post, ic), (int(x), int(y + (hh - ic) / 2)))
        y += hh + gap
    return y

CAP_STROKE, CAP_GAP, CAP_PAD = 6, 12, 34
CAP_SIZE = 62               # short pieces (make_plan.caption_chunks), one line: bigger than the old 54


def cap_font(plan, text, width):
    """the subtitle font: 62 px, a step smaller (down to 50) when a piece would not fit on one line"""
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    for size in (CAP_SIZE, 58, 54, 50):
        fnt = font(plan, size, False)
        if len(wrap(probe, text, fnt, width)) == 1:
            return fnt
    return fnt


def caption_states(plan, o, W, H):
    """Word-by-word subtitle (reel style): the same panel in the middle band as the plain caption, but the word being
    spoken is gold and the rest white. o["times"] = [[start, end]] per on-screen word (make_plan.caption_times).
    Returns ((x, y), [(RGBA crop, seconds)]): one crop per word state, every crop the same size, seconds add up to the
    overlay's length. Layout (font, wrap, panel, top anchor) matches the plain caption, so nothing jumps between states."""
    sz = load("render")["safe_zone"]
    x0, x1 = sz["x"][0] * W, sz["x"][1] * W
    cx = W / 2
    fnt = cap_font(plan, o["text"], (x1 - x0) - 80 - 60)
    probe = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    rows = []
    for ln in wrap(probe, o["text"], fnt, (x1 - x0) - 80 - 60):
        rows.append((ln.split(), probe.textbbox((0, 0), ln, font=fnt, stroke_width=CAP_STROKE)))
    h = sum(b[3] - b[1] for _, b in rows) + CAP_GAP * (len(rows) - 1)
    w = max(b[2] - b[0] for _, b in rows)
    top = load("render")["template"]["subtitle_top"] * H          # the middle band, under the faces (grows down)
    ox, oy = int(cx - w / 2 - CAP_PAD) - 4, int(top - CAP_PAD) - 4
    cw, ch = int(w + 2 * CAP_PAD) + 9, int(h + 2 * CAP_PAD) + 9
    n_words = sum(len(r[0]) for r in rows)
    times = o["times"]
    if len(times) != n_words:
        raise ValueError("caption %r: %d word times for %d words" % (o["text"], len(times), n_words))

    def draw(active):
        img = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle([cx - w / 2 - CAP_PAD - ox, top - CAP_PAD - oy, cx + w / 2 + CAP_PAD - ox, top + h + CAP_PAD - oy],
                            36, fill=(12, 8, 14, 120))
        y, idx = top, 0
        for words, box in rows:
            rw, rh = box[2] - box[0], box[3] - box[1]
            xl = cx - rw / 2 - box[0] - ox
            for j, wd in enumerate(words):
                off = probe.textlength(" ".join(words[:j]) + (" " if j else ""), font=fnt)
                d.text((xl + off, y - box[1] - oy), wd, font=fnt,
                       fill=COLORS["gold"] if idx == active else COLORS["white"], stroke_width=CAP_STROKE, stroke_fill=INK)
                idx += 1
            y += rh + CAP_GAP
        return img

    starts = [(0, o["start"])]                              # the first word is lit from the first frame
    for k in range(1, n_words):
        t = min(max(times[k][0], starts[-1][1]), o["end"])
        if t - starts[-1][1] >= 1.0 / 30:                   # a word shorter than one frame is skipped, not flickered
            starts.append((k, t))
    ends = [t for _, t in starts[1:]] + [max(o["end"], starts[-1][1] + 0.05)]
    return (ox, oy), [(draw(k), e - t) for (k, t), e in zip(starts, ends)]


def caption_track(plan, o, W, H, tmp, i):
    """writes the word states as PNGs + an ffconcat list; returns (list path, x, y)"""
    (ox, oy), states = caption_states(plan, o, W, H)
    lines = ["ffconcat version 1.0"]
    png = None
    for j, (im, sec) in enumerate(states):
        png = os.path.join(tmp, "cap_%02d_%03d.png" % (i, j))
        im.save(png)
        lines += ["file '%s'" % png, "duration %.4f" % sec]
    lines.append("file '%s'" % png)                          # concat ignores the last duration unless the file repeats
    lst = os.path.join(tmp, "cap_%02d.txt" % i)
    with open(lst, "w") as f:
        f.write("\n".join(lines) + "\n")
    return lst, ox, oy


# owner, 8 Dec 2026 ("Remove", circling "Naam dhoondo challenge"): no big title text at the top of the video - it
# covered the faces. The hook / question / title still give the opening "ding" (sfx.py) and the cover's title (cover.py).
HIDDEN = ("hook", "question", "title")


def draw_overlay(plan, o, W, H):
    sz = load("render")["safe_zone"]
    x0, x1 = sz["x"][0] * W, sz["x"][1] * W
    y0, y1 = sz["y"][0] * H, sz["y"][1] * H
    max_w = (x1 - x0) - 80
    tp = load("render")["template"]
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cx = W / 2
    k = o["kind"]
    if k == "title":
        text_block(img, [(o["text"], font(plan, 74))], cx, y0 + 30, max_w, stroke=8)
    elif k == "caption":                     # subtitle piece (1-3 words): the middle band under the faces
        fnt = cap_font(plan, o["text"], max_w - 60)
        top = tp["subtitle_top"] * H
        text_block(img, [(o["text"], fnt)], cx, top, max_w - 60, stroke=6, gap=12, panel=((12, 8, 14, 120), None))
    elif k == "end_card":
        if o.get("style"):                   # the order pitch card (data/brand.json end_card_style)
            end_card_block(img, plan, o["lines"], o["style"], cx, tp["text_low"][1] * H, max_w)     # the box below
        else:
            f1, f2 = font(plan, 60), font(plan, 40, False)
            text_block(img, [(o["lines"][0], f1)] + [(t, f2) for t in o["lines"][1:]], cx, y0 + 10, max_w,
                       fill=(255, 255, 255), stroke=5, gap=16, panel=((20, 12, 18, 170), GOLD + (255,)))
    elif k in ("hook", "question"):          # the scroll-stopper: big, bold, at the very top of the safe zone (above the heads)
        text_block(img, [(o["text"], font(plan, 90))], cx, y0 + 10, max_w, fill=(255, 214, 63) if k == "hook" else (255, 255, 255), stroke=10, gap=8)
    elif k == "reveal":
        text_block(img, [(o["text"], font(plan, 64))], cx, tp["text_high"][0] * H + 20, max_w, fill=(255, 255, 255), stroke=7,
                   panel=((180, 20, 60, 200), (255, 214, 63, 255)))      # the box above the heads
    elif k == "cta":                         # the box below the subtitle (60-77 %): bottom-anchored at 77 %
        fnt = font(plan, 60)
        d = ImageDraw.Draw(img)
        n = len(wrap(d, o["text"], fnt, max_w))
        hh = d.textbbox((0, 0), "Hg", font=fnt)
        top = tp["text_low"][1] * H - 40 - n * (hh[3] - hh[1]) - 14 * (n - 1)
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
        if o["kind"] in HIDDEN:                             # kept in the plan for the sounds and the cover, never drawn
            continue
        dur = max(0.3, o["end"] - o["start"])
        track = caption_track(plan, o, W, H, tmp, i) if o["kind"] == "caption" and o.get("times") else None
        if track:                                           # word-by-word subtitle: one small ffconcat input
            cmd += ["-f", "concat", "-safe", "0", "-i", track[0]]
            pre, pos = "fps=%d," % fps, "%d:%d" % (track[1], track[2])
        else:
            png = os.path.join(tmp, "ov_%02d.png" % i)
            draw_overlay(plan, o, W, H).save(png)
            cmd += ["-loop", "1", "-t", "%.3f" % dur, "-framerate", str(fps), "-i", png]
            pre, pos = "", "0:0"
        fd = min(0.25, dur / 3)
        filt.append("[%d:v]%sformat=rgba,fade=in:st=0:d=%.2f:alpha=1,fade=out:st=%.3f:d=%.2f:alpha=1,setpts=PTS+%.3f/TB[o%d]"
                    % (n_in, pre, fd, dur - fd, fd, o["start"], i))
        filt.append("[%s][o%d]overlay=%s:enable='between(t,%.3f,%.3f)':eof_action=pass[v%d]"
                    % (last, i, pos, o["start"], o["end"], i + 1))
        last = "v%d" % (i + 1)
        n_in += 1
    filt.append("[%s]format=yuv420p[vout]" % last)
    au = plan.get("audio") or {}
    dur = plan["seconds"]
    ins = {}
    for k in ("voice", "music", "sfx", "amb"):              # dialogue + effects duck the music; the room bed sits under
        pth = _path(au.get(k))
        if pth:
            cmd += ["-i", pth]
            ins[k] = n_in
            n_in += 1
    lufs = au.get("lufs", -14)
    if ins:
        import music as _m
        filt.append(_m.mix_filter_full(ins, dur, lufs))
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
