#!/usr/bin/env python3
"""Does Gemini Flash TTS answer, and how do two voices sound? Run it on GitHub (Actions -> "voice check") - it prints WHY
a request fails (status + Google's own message) and saves a short two-person sample to listen to.

  GEMINI_API_KEY=... python3 tools/voice_check.py [--vidhi Leda] [--abhishek Puck] [--out out/voice_check]

ONE request (the same way a reel asks), so it costs one of the free-tier requests of the day.
"""
import argparse
import json
import os
import sys
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_gemini as vg  # noqa: E402
from common import load  # noqa: E402

SAMPLE = [("vidhi", "सुनो अभिषेक, आज शाम को शॉपिंग चलें?", "playful"),
          ("abhishek", "फिर से? कल ही तो गए थे!", "surprised"),
          ("vidhi", "कल वो कल था। आज नया दिन है।", "teasing"),
          ("abhishek", "ठीक है ठीक है, चलो। बिल मेरे नाम पे।", "smile")]


def models():
    req = urllib.request.Request(vg.BASE + "/models?pageSize=200", headers={"x-goog-api-key": vg.key()})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return [m["name"].split("/")[-1] for m in json.loads(r.read())["models"] if "tts" in m["name"].lower()]
    except Exception as e:  # noqa: BLE001
        return ["(model list failed: %s)" % str(e)[:200]]


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--vidhi")
    ap.add_argument("--abhishek")
    ap.add_argument("--out", default=os.path.join("out", "voice_check"))
    a = ap.parse_args(argv)
    cfg = dict(load("voices")["gemini"])
    cfg["voices"] = dict(cfg["voices"], **{k: v for k, v in (("vidhi", a.vidhi), ("abhishek", a.abhishek)) if v})
    print("model in data/voices.json: %s (api: %s)" % (cfg["model"], cfg.get("api")))
    print("TTS models this key can see: %s" % ", ".join(models()))
    beats = [{"speaker": w, "line": t, "expr": {w: e}} for w, t, e in SAMPLE]
    try:
        audio, sr = vg.conversation(cfg, beats, os.path.join(a.out, "cache"))
    except vg.TTSError as e:
        print("FAILED: %s" % e)
        return 1
    import soundfile as sf
    try:
        cuts = vg.split_turns(audio, sr, beats)
        print("cut back into lines: OK - %s s each" % ", ".join("%.1f" % (len(c) / sr) for c in cuts))
    except vg.SplitError as e:
        print("cut back into lines: FAILED - %s" % e)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "sample_%s_%s.wav" % (cfg["voices"]["vidhi"], cfg["voices"]["abhishek"]))
    sf.write(path, audio, sr)
    print("OK: %.1f s of speech -> %s (Vidhi = %s, Abhishek = %s)" % (len(audio) / sr, path, cfg["voices"]["vidhi"], cfg["voices"]["abhishek"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
