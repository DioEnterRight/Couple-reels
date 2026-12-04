"""Lip-sync mouths from word timings (Preston Blair set, the same letters the face art uses):
X rest, A m/b/p, B most consonants, C e/i, D a, E o, F u/w, G f/v, H l/th. English and Devanagari.
A word's sounds are spread over its spoken time; every shape holds >= MIN_HOLD frames; gaps > GAP s close the mouth."""
import re

GAP = 0.12
MIN_HOLD = 3
LATIN = [(r"oo|ou|ew|w|u", "F"), (r"o", "E"), (r"a", "D"), (r"ee|ea|e|i|y", "C"), (r"th|l", "H"), (r"ph|f|v", "G"),
         (r"m|b|p", "A"), (r"[a-z]", "B")]
DEV = {}
for ch in "आाऔौअ":
    DEV[ch] = "D"
for ch in "इईएऐिीेै":
    DEV[ch] = "C"
for ch in "ओो":
    DEV[ch] = "E"
for ch in "उऊुू":
    DEV[ch] = "F"
for ch in "मबपभ":
    DEV[ch] = "A"
for ch in "फव":
    DEV[ch] = "G"
for ch in "लथ":
    DEV[ch] = "H"


def units(word):
    w = word.lower()
    if any("\u0900" <= ch <= "\u097f" for ch in w):
        out = [DEV.get(ch, "B") for ch in w if ch in DEV or "\u0915" <= ch <= "\u0939"]
        return out or ["B"]
    w = re.sub(r"[^a-z]", "", w)
    out = []
    i = 0
    while i < len(w):
        for pat, shape in LATIN:
            m = re.match(pat, w[i:])
            if m:
                out.append(shape)
                i += len(m.group(0))
                break
    return out or ["B"]


def track(words, fps=30):
    """words = [{"word", "start", "end"}] (seconds) -> [[start_frame, shape], ...] change points"""
    keys = []
    last_end = None
    for w in words:
        if last_end is not None and w["start"] - last_end > GAP:
            keys.append([int(round(last_end * fps)), "X"])
        u = units(w["word"])
        dur = max(1e-3, w["end"] - w["start"])
        for i, shape in enumerate(u):
            keys.append([int(round((w["start"] + dur * i / len(u)) * fps)), shape])
        last_end = w["end"]
    if last_end is not None:
        keys.append([int(round(last_end * fps)), "X"])
    out = []
    for f, s in sorted(keys, key=lambda k: k[0]):
        if out and f - out[-1][0] < MIN_HOLD:
            if s == "X":            # a pause always closes the mouth: the too-short shape before it gives way
                out[-1][1] = "X"
            continue
        out.append([f, s])
    merged = []
    for f, s in out:
        if not merged or merged[-1][1] != s:
            merged.append([f, s])
    return merged
