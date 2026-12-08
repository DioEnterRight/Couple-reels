"""Offline voice (no internet): Kokoro-82M neural TTS, run on this machine. Same outputs as voice.py.

  pip install kokoro-onnx soundfile
  # model files (once, ~350 MB) from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0):
  #   kokoro-v1.0.onnx + voices-v1.0.bin  ->  put them in  ~/.cache/kokoro/   (or set KOKORO_DIR)
  python3 tools/voice_local.py script.json out/<id>/      ->  out/<id>/voice.wav + words.json

Use it when edge-tts (voice.py) is unreachable. Voices: data/voices.json -> "local". Hindi uses Kokoro's Hindi
voices (Devanagari in); English uses a clear neutral voice (Kokoro has no Indian-English voice).
Every line must finish inside its beat: a line that is too long is spoken a little faster (up to 1.25x), and fails
if it still does not fit. Word timings are estimated from syllable length (narrator lines need no lip-sync).
"""
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, read_json, write_json  # noqa: E402

SR_OUT = 48000
TAIL = 0.25          # seconds of quiet kept at the end of every beat


def model():
    from kokoro_onnx import Kokoro
    d = os.environ.get("KOKORO_DIR", os.path.expanduser("~/.cache/kokoro"))
    return Kokoro(os.path.join(d, "kokoro-v1.0.onnx"), os.path.join(d, "voices-v1.0.bin"))


def resample(a, sr):
    if sr == SR_OUT:
        return a
    n = int(len(a) * SR_OUT / sr)
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)


def trim(a, thr=0.01):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - 400): idx[-1] + 1200] if len(idx) else a


def est_words(line, start, dur):
    words = [w for w in re.split(r"\s+", line.strip()) if w]
    weights = [max(1, len(re.sub(r"[^\w\u0900-\u097F]", "", w))) for w in words]
    tot, t, out = float(sum(weights)), start, []
    for w, k in zip(words, weights):
        d = dur * k / tot
        out.append({"word": w, "start": round(t, 3), "end": round(t + d, 3)})
        t += d
    return out


PAUSE_MARKS = "\u0964,?!;:\u2026"          # danda, comma ... : a speaker breathes here


def _weight(word):
    """how long a word takes to say, in rough syllables (Devanagari: consonants and full vowels, a halant joins two;
    Latin: vowel groups)"""
    w = re.sub(r"[^\w\u0900-\u097F]", "", word)
    dev = sum(1 for c in w if "\u0905" <= c <= "\u0939" or "\u0958" <= c <= "\u095f") - w.count("\u094d")
    lat = len(re.findall(r"[aeiouy]+", w.lower()))
    rest = len(re.sub(r"[\u0900-\u097Fa-zA-Z_]", "", w))          # digits
    return max(1.0, dev + lat + rest + 0.15 * len(w))


def speech_runs(a, sr, gap=0.09):
    """[(start, end)] seconds of the stretches where someone is speaking (10 ms energy frames; holes < gap are speech)"""
    a = np.asarray(a, dtype=np.float32)
    if a.ndim > 1:
        a = a.mean(axis=1)
    hop = max(1, int(sr * 0.01))
    n = len(a) // hop
    if n < 3:
        return [(0.0, len(a) / float(sr))] if len(a) else []
    e = np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(axis=1))
    e = np.convolve(e, np.ones(3) / 3.0, mode="same")
    on = e > max(0.06 * float(np.percentile(e, 95)), 1e-4)
    runs, i = [], 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            runs.append([i * hop / float(sr), j * hop / float(sr)])
            i = j
        else:
            i += 1
    out = []
    for r in runs:
        if out and r[0] - out[-1][1] < gap:
            out[-1][1] = r[1]
        elif r[1] - r[0] >= 0.03 or not out:
            out.append(r)
    return [(x, y) for x, y in out] or [(0.0, len(a) / float(sr))]


def align_words(line, a, sr, start=0.0, lead_sound=0.0):
    """word timings FROM THE TAKE ITSELF (owner, 8 Dec 2026: "subtitles don't match with voice" - words used to be spread
    evenly over the whole take, so every pause inside a line pushed the highlighted word and the lips off the voice).
    Now: the speech stretches are found in the audio; the pauses the speaker makes are matched to the line's own
    punctuation (danda, comma, ?, !); inside each phrase the words share the SPOKEN time by their syllables. Nothing is
    ever timed inside a silence. lead_sound = syllables of a performed sound before the words (a laugh, a gasp)."""
    words = [w for w in re.split(r"\s+", line.strip()) if w]
    if not words:
        return []
    runs = speech_runs(a, sr)
    wts = [_weight(w) for w in words]
    if lead_sound > 0 and len(runs) > 1:               # the laugh / gasp is its own first stretch: the words start after it
        first = runs[0][1] - runs[0][0]
        if first < 0.6 * sum(y - x for x, y in runs):
            runs = runs[1:]
    # phrases: cut after a word that ends in a pause mark
    cuts = [i + 1 for i, w in enumerate(words[:-1]) if w.rstrip("\"')\u201d")[-1:] in PAUSE_MARKS]
    gaps = [(runs[k][1], runs[k + 1][0]) for k in range(len(runs) - 1)]            # the silences, in order
    spoken = sum(y - x for x, y in runs)
    tot = float(sum(wts))

    def voiced_before(t):
        return sum(max(0.0, min(y, t) - x) for x, y in runs)
    # match cuts to gaps in order (dynamic programming): long pauses near where the cut is expected win
    best = {(-1, -1): (0.0, [])}
    for ci, c in enumerate(cuts):
        want = sum(wts[:c]) / tot
        nxt = {}
        for (pc, pg), (sc, path) in best.items():
            if pc != ci - 1:
                continue
            nxt.setdefault((ci, pg), (sc, path + [None]))                                        # this cut has no pause
            if nxt[(ci, pg)][0] < sc:
                nxt[(ci, pg)] = (sc, path + [None])
            for gi in range(pg + 1, len(gaps)):
                g0, g1 = gaps[gi]
                off = abs(voiced_before(g0) / max(spoken, 1e-6) - want)
                if off > 0.3:
                    continue
                val = sc + min(g1 - g0, 0.6) - 1.2 * off * min(spoken, 3.0) / 3.0
                if (ci, gi) not in nxt or nxt[(ci, gi)][0] < val:
                    nxt[(ci, gi)] = (val, path + [gi])
        best.update(nxt)
    final = [v for (pc, _), v in best.items() if pc == len(cuts) - 1]
    path = max(final, key=lambda v: v[0])[1] if final else []
    # regions of speech per phrase group (cuts without a pause stay inside their neighbour's region)
    bounds, last_t, last_w = [], runs[0][0], 0
    for c, gi in zip(cuts, path):
        if gi is None:
            continue
        bounds.append((last_w, c, last_t, gaps[gi][0]))
        last_w, last_t = c, gaps[gi][1]
    bounds.append((last_w, len(words), last_t, runs[-1][1]))
    out = []
    for w0, w1, t0, t1 in bounds:
        segs = [(max(x, t0), min(y, t1)) for x, y in runs if min(y, t1) > max(x, t0)] or [(t0, max(t1, t0 + 0.05))]
        sp = sum(y - x for x, y in segs)
        wt = float(sum(wts[w0:w1]))

        def at(frac):                                   # spoken-time fraction -> clock time, skipping the silences
            need = frac * sp
            for x, y in segs:
                if need <= y - x + 1e-9:
                    return x + need
                need -= y - x
            return segs[-1][1]
        acc = 0.0
        for k in range(w0, w1):
            s0 = at(acc / wt)
            acc += wts[k]
            e0 = at(acc / wt)
            for x, y in segs:                           # a word that would begin at the very end of a stretch starts the next
                if abs(s0 - y) < 1e-6 and y < segs[-1][1]:
                    s0 = next(x2 for x2, _ in segs if x2 > y - 1e-9)
                    break
            out.append({"word": words[k], "start": round(start + s0, 3), "end": round(start + max(e0, s0 + 0.04), 3)})
    return out


def main(argv):
    import soundfile as sf
    script, out = read_json(argv[0]), argv[1]
    os.makedirs(out, exist_ok=True)
    cfg = load("voices")
    vc = cfg["local"][script["lang"]]
    lead = cfg.get("lead_in_s", 0.15)
    k = model()
    beats = script["beats"]
    total = sum(float(b.get("seconds", 3.0)) for b in beats)
    mix = np.zeros(int((total + 1) * SR_OUT), dtype=np.float32)
    t, words = 0.0, []
    for i, b in enumerate(beats):
        sec = float(b.get("seconds", 3.0))
        voice = vc.get(b.get("speaker", "narrator"), vc["narrator"])
        room = sec - lead - TAIL
        speed = vc.get("speed", 1.0)
        while True:
            a, sr = k.create(b["line"], voice=voice, speed=speed, lang=vc["lang"])
            a = resample(trim(np.asarray(a, dtype=np.float32)), sr)
            dur = len(a) / SR_OUT
            if dur <= room or speed >= 1.25:
                break
            speed = round(min(1.25, speed * dur / room + 0.02), 3)
        if dur > room + 0.05:
            sys.exit("beat %d: line takes %.2f s, beat has %.2f s - shorten the line or lengthen the beat" % (i + 1, dur, room))
        s0 = int((t + lead) * SR_OUT)
        mix[s0:s0 + len(a)] += a
        for w in align_words(b["line"], a, SR_OUT, t + lead):
            w["beat"] = i
            words.append(w)
        print("  beat %d  %.2f/%.2f s  speed %.2f  %s" % (i + 1, dur, sec, speed, b["line"]))
        t += sec
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix / peak * 0.89
    wav = os.path.join(out, "voice.wav")
    sf.write(wav, np.stack([mix, mix], axis=1), SR_OUT)
    write_json(os.path.join(out, "words.json"), words)
    print("voice %s (local): %d words -> %s" % (script["lang"], len(words), wav))


if __name__ == "__main__":
    main(sys.argv[1:])
