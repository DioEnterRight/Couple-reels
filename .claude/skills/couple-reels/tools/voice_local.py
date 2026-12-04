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
        for w in est_words(b["line"], t + lead, dur):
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
