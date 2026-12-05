#!/usr/bin/env python3
"""Roman Hinglish (what the subtitles show) -> Devanagari (what the voice reads).

  python3 tools/hinglish.py "Abhishek, tum phir late ho!"        # -> अभिषेक, तुम फिर लेट हो!
  python3 tools/hinglish.py --unknown data/episodes/*.txt          # words not in the lexicon, with a guess each

Episodes are written once, in Roman Hinglish (data/episodes/). Every word goes through data/hinglish.txt, a checked
lexicon (roman -> Devanagari, Hindi words and the English words people say in Hinglish: phone -> फ़ोन). A word that is not
in the lexicon gets a rule-based guess, and validate.py refuses the episode until the word is added - the guess is only
a starting point, because Roman spelling cannot tell त from ट or न from ं.
"""
import os
import re
import sys

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import SKILL  # noqa: E402

LEX_PATH = os.path.join(SKILL, "data", "hinglish.txt")
WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_lex = None

CONS = [("chh", "छ"), ("cch", "च्छ"), ("ksh", "क्ष"), ("kh", "ख"), ("gh", "घ"), ("ch", "च"), ("jh", "झ"), ("th", "थ"),
        ("dh", "ध"), ("ph", "फ"), ("bh", "भ"), ("sh", "श"), ("k", "क"), ("g", "ग"), ("j", "ज"), ("t", "त"), ("d", "द"),
        ("n", "न"), ("p", "प"), ("b", "ब"), ("m", "म"), ("y", "य"), ("r", "र"), ("l", "ल"), ("v", "व"), ("w", "व"),
        ("s", "स"), ("h", "ह"), ("z", "ज़"), ("f", "फ़"), ("q", "क़"), ("x", "क्स"), ("c", "क")]
VOWS = [("aa", "आ", "ा"), ("ai", "ऐ", "ै"), ("au", "औ", "ौ"), ("ee", "ई", "ी"), ("oo", "ऊ", "ू"), ("ou", "औ", "ौ"),
        ("a", "अ", ""), ("e", "ए", "े"), ("i", "इ", "ि"), ("o", "ओ", "ो"), ("u", "उ", "ु")]


def lexicon():
    global _lex
    if _lex is None:
        _lex = {}
        with open(LEX_PATH, encoding="utf-8") as f:
            for ln in f:
                ln = ln.split("#", 1)[0].strip()
                if not ln:
                    continue
                parts = ln.split()
                if len(parts) >= 2:
                    _lex[parts[0].lower()] = " ".join(parts[1:])
    return _lex


def guess(word):
    """rule-based first guess (dental t/d, short vowels) - reviewed before it goes in the lexicon"""
    w = word.lower()
    out, i, prev_c = [], 0, False
    while i < len(w):
        for r, ind, mat in VOWS:
            if w.startswith(r, i):
                last = i + len(r) == len(w)
                if prev_c:
                    if r == "a" and last:
                        mat = "ा"
                    elif r == "i" and last:
                        mat = "ी"
                    out.append(mat)
                else:
                    out.append(ind)
                i += len(r)
                prev_c = False
                break
        else:
            for r, d in CONS:
                if w.startswith(r, i):
                    nxt = w[i + len(r):i + len(r) + 1]
                    if r == "n" and out and not prev_c and nxt and nxt not in "aeiouy" and i + 1 < len(w):
                        out.append("ं")                  # n before a consonant after a vowel: anusvara
                        prev_c = False
                    else:
                        if prev_c:
                            out.append("्")
                        out.append(d)
                        prev_c = True
                    i += len(r)
                    break
            else:
                i += 1
    s = "".join(out)
    if re.search(r"(ain|ein|oon|een)$", w):              # main, hain, mein, hoon, nahin: nasal ending
        s = re.sub("न$", "ं", s)
    return s


def to_dev(text, unknown=None):
    """Roman Hinglish line -> Devanagari line. Unknown words are guessed and collected in `unknown`."""
    lex = lexicon()

    def word(m):
        w = m.group(0)
        d = lex.get(w.lower())
        if d is None:
            d = guess(w)
            if unknown is not None:
                unknown.add(w.lower())
        return d
    s = text.replace("...", "…")
    s = WORD.sub(word, s)
    s = re.sub(r"\.(\s|$)", r"।\1", s)                    # full stop -> danda
    return s


def main(argv):
    if argv and argv[0] == "--unknown":
        import glob
        words = {}
        for pat in argv[1:]:
            for path in glob.glob(pat):
                for ln in open(path, encoding="utf-8"):
                    if ":" not in ln or ln.startswith(("#", "=")):
                        continue
                    text = ln.split(":", 1)[1].split("|")[0]
                    unk = set()
                    to_dev(text, unk)
                    for w in unk:
                        words[w] = words.get(w, 0) + 1
        for w, n in sorted(words.items(), key=lambda x: (-x[1], x[0])):
            print("%s %s   # x%d" % (w, guess(w), n))
        print("# %d unknown words" % len(words), file=sys.stderr)
        return 0
    print(to_dev(" ".join(argv)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
