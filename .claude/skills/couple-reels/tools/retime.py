#!/usr/bin/env python3
"""Tighten the pace AFTER the voice exists: every spoken beat ends a breath after its last word.

  python3 tools/retime.py content/<date>/<reel>.hi.script.json out/<id>/     # -> out/<id>/script.json (+ voice.wav,
                                                                              #    words.json rewritten in place)

Script `seconds` are generous on purpose (the voice engine must fit the line). Real speech is usually shorter, which left
0.6-1.2 s of dead air between lines and 3-5 s holes on padded beats. Here each beat becomes
  lead-in + speech + tail      tail: 0.30 s; a `react` punchline +0.75 s for the listener's face; the CTA 0.6 s
never below the beat's `min_s` (dance / reveal / hook beats keep their room). The voice is cut per beat and re-joined,
words shift with it, so the lip-sync and subtitles stay exact. If the reel would drop under 25 s, the missing time goes
to the slow beats (CTA, sweet, dance, reveal) first, max 1.5 s each, never to the punchlines.
"""
import os
import sys

import numpy as np

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import load, read_json, write_json  # noqa: E402
from make_plan import end_card_s  # noqa: E402

TAIL = float(load("voices").get("tail_s", 0.30))      # quiet after each line (data/voices.json: pace and gaps)
REACT, CTA_TAIL, BUTTON_TAIL, FLOOR = 0.75, 0.60, 0.50, 1.0
MIN_TOTAL = 25.3          # whole reel incl. the end card (validate wants 25-45 s)


def slow(b):
    return b.get("card") in ("cta", "reveal") or b.get("duet") or b.get("slowmo") or "hearts" in (b.get("fx") or [])


def retime(script, words, audio, sr):
    beats = script["beats"]
    old, t = [], 0.0
    for b in beats:
        old.append((t, t + float(b.get("seconds", 3.0))))
        t = old[-1][1]
    new = []
    for i, b in enumerate(beats):
        s0, e0 = old[i]
        ws = [w for w in words if w.get("beat") == i]
        keep = max(FLOOR, float(b.get("min_s", 0)))
        if ws:
            tail = CTA_TAIL if b.get("card") in ("cta", "pitch") else BUTTON_TAIL if b.get("button") else TAIL
            if b.get("react"):
                tail += REACT
            need = ws[-1]["end"] - s0 + tail
            dur = max(keep, need)
        else:
            dur = e0 - s0                         # silent beat (insert, dance): as written
        new.append(round(dur * 30) / 30.0)        # whole frames
    total = sum(new) + end_card_s(script)
    if total < MIN_TOTAL:                         # too short now: breathe on the slow beats, not on the jokes
        need = MIN_TOTAL - total
        pool = [i for i, b in enumerate(beats) if slow(b)] or list(range(len(beats)))
        for i in pool:
            add = min(need / len(pool), 1.5)
            new[i] = round((new[i] + add) * 30) / 30.0
        while sum(new) + end_card_s(script) < MIN_TOTAL:
            for i in range(len(new)):
                new[i] = round((new[i] + 0.1) * 30) / 30.0
    # cut + rejoin the voice; shift the words
    out_audio, out_words, t = [], [], 0.0
    ch = audio.shape[1] if audio.ndim > 1 else 1
    for i, b in enumerate(beats):
        s0, e0 = old[i]
        a, z = int(round(s0 * sr)), int(round(s0 * sr)) + int(round(min(new[i], e0 - s0) * sr))
        seg = audio[a:min(z, len(audio))]
        want = int(round(new[i] * sr))
        if len(seg) < want:
            pad = np.zeros((want - len(seg),) + audio.shape[1:], dtype=audio.dtype)
            seg = np.concatenate([seg, pad]) if len(seg) else pad
        seg = seg[:want].copy()
        f = min(len(seg), int(0.02 * sr))         # 20 ms fade at the joins: no clicks
        if f:
            ramp = np.linspace(1.0, 0.0, f).reshape((-1,) + (1,) * (seg.ndim - 1))
            seg[-f:] = seg[-f:] * ramp
        out_audio.append(seg)
        for w in words:
            if w.get("beat") == i:
                out_words.append(dict(w, start=round(w["start"] - s0 + t, 3), end=round(w["end"] - s0 + t, 3)))
        t += new[i]
    tail = np.zeros((int(round(end_card_s(script) * sr)),) + audio.shape[1:], dtype=audio.dtype)
    out_audio.append(tail)
    s = dict(script, beats=[dict(b, seconds=round(new[i], 3)) for i, b in enumerate(beats)])
    return s, out_words, np.concatenate(out_audio), [round(e - s_, 2) for s_, e in old], new, ch


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    import soundfile as sf                        # only the CLI touches audio files (the core is plain numpy)
    script, work = read_json(argv[0]), argv[1]
    words = read_json(os.path.join(work, "words.json"))
    audio, sr = sf.read(os.path.join(work, "voice.wav"), always_2d=True)
    s, w, a, before, after, _ = retime(script, words, audio, sr)
    sf.write(os.path.join(work, "voice.wav"), a, sr)
    write_json(os.path.join(work, "words.json"), w)
    write_json(os.path.join(work, "script.json"), s)
    print("retime: %.1f s -> %.1f s of beats (%s)" % (sum(before), sum(after), " ".join("%.1f" % x for x in after)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
