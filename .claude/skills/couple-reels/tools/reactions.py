#!/usr/bin/env python3
"""The vocal reaction pack: laughs, giggles, chuckles, gasps, sighs, hmms and awws in Vidhi's and Abhishek's own Gemini
voices - made ONCE (one request), kept in assets/audio/reactions/<who>/<kind>.wav, used by tools/sfx.py for the
listener's reaction when a punchline cuts to them. Without the pack sfx.py synthesises them.

  GEMINI_API_KEY=... python3 tools/reactions.py            # make the pack (skips if it is there; --force to redo)
  python3 tools/reactions.py --check                       # what the pack has

GitHub: Actions -> "reactions pack" -> Run workflow (it commits the pack), or the daily job makes it the first time.
"""
import argparse
import os
import sys

import numpy as np

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import REPO, load  # noqa: E402

OUT = os.path.join(REPO, "assets", "audio", "reactions")
# (who, kind, the turn Gemini performs: a tag + a tiny Hinglish interjection, so the voice has something to say)
TURNS = [("vidhi", "laugh", "<laugh> हाहाहा!"), ("abhishek", "laugh", "<laugh> हाहाहा!"),
         ("vidhi", "giggle", "<giggle> हीही!"), ("abhishek", "chuckle", "<chuckle> हेहे."),
         ("vidhi", "gasp", "<gasp> हाय!"), ("abhishek", "gasp", "<gasp> अरे!"),
         ("vidhi", "sigh", "<sigh> उफ़्फ़..."), ("abhishek", "sigh", "<sigh> हाय रे..."),
         ("vidhi", "hmm", "हम्म?"), ("abhishek", "hmm", "हम्म..."),
         ("vidhi", "aww", "अव्व्व!"), ("abhishek", "aww", "ओह्ह!")]


def have():
    return {(w, k) for w, k, _ in TURNS if os.path.exists(os.path.join(OUT, w, k + ".wav"))}


def make(force=False):
    import soundfile as sf
    import voice_gemini as vg
    from voice_local import trim
    if not force and len(have()) == len(TURNS):
        print("reactions: pack complete (%d takes) - nothing to do" % len(TURNS))
        return 0
    cfg = dict(load("voices")["gemini"])
    if any(m in cfg.get("model", "") for m in ("2.5", "3.1")):
        conv = [(w, k, t.replace("<", "[").replace(">", "]")) for w, k, t in TURNS]
    else:
        conv = TURNS
    beats = [{"speaker": w, "line": t, "expr": {w: "laugh" if k in ("laugh", "giggle", "chuckle") else "smile"}}
             for w, k, t in conv]
    cache = os.path.join(REPO, "out", "cache", "gemini")
    a, sr = vg.conversation(cfg, beats, cache)
    parts = vg.split_turns(a, sr, beats)
    for (w, k, _), seg in zip(conv, parts):
        seg = trim(np.asarray(seg, dtype=np.float32))
        if len(seg) < 0.12 * sr or len(seg) > 2.5 * sr:
            print("  skip %s %s (%.2f s)" % (w, k, len(seg) / sr))
            continue
        seg = seg / (np.max(np.abs(seg)) + 1e-9) * 0.8
        f = int(0.01 * sr)
        seg[:f] *= np.linspace(0, 1, f)
        seg[-f:] *= np.linspace(1, 0, f)
        os.makedirs(os.path.join(OUT, w), exist_ok=True)
        sf.write(os.path.join(OUT, w, k + ".wav"), seg, sr, subtype="PCM_16")
        print("  %s %s %.2f s" % (w, k, len(seg) / sr))
    print("reactions: %d of %d takes in %s" % (len(have()), len(TURNS), os.path.relpath(OUT, REPO)))
    return 0


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    if a.check:
        h = have()
        for w, k, _ in TURNS:
            print("%-9s %-8s %s" % (w, k, "gemini" if (w, k) in h else "synth (no take yet)"))
        return 0
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        print("reactions: no GEMINI_API_KEY - the synthesised reactions are used (tools/sfx.py)")
        return 0
    try:
        return make(a.force)
    except Exception as e:                    # never fail a render day over the pack
        print("reactions: could not make the pack (%s) - synthesised reactions are used" % e)
        return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
