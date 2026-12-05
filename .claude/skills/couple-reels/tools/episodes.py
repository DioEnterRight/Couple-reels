#!/usr/bin/env python3
"""The episode library: data/episodes/*.txt, written in Roman Hinglish, one small scene each.

  python3 tools/episodes.py check            # parse every file, every word in the lexicon, every scene valid
  python3 tools/episodes.py stats            # how many, by kind / place / outfit

Format (one episode):

  = key | Title | where | outfit
  V hook: Abhishek, tumne phir se dice chhupaya? | Ludo mein cheating?
  A shy/teasing: Main? Kabhi nahi.
  V: Toh tumhari jeb mein kya hai?
  A p m=facepalm: Lucky dice. Sirf emergency ke liye.
  V cta: Tumhari jodi mein cheating kaun karta hai? Comment karo! | Cheating kaun karta hai?
  A btn: Comment bhi main hi karunga.

  where  : restaurant / cinema / boutique (date life, casual look) or palace (any set of that outfit) or a palace set;
           Valentine's Week: rose_garden / rooftop / gift_shop / valentine_cafe (or any casual set)
  outfit : E1 game day, E2 mehendi, E3 sangeet, E4 day wedding (they are GUESTS), E5 their dream wedding; casual = E1;
           or a casual look by name: V1 (red date night), V2 (matching pink day), C1, C2
  Valentine's Week (vNN_*.txt, keys val_*) and festivals (fNN_*.txt, keys fest_*) post on the dates and slots that
  data/festivals.json gives them
  tags   : V / A speaker first; hook / q (card on beat 1, text after |); cta (text after |); btn (the gag after the CTA);
           p punch (crash zoom + cut to the listener), s sweet, r reveal; ex/ox faces (shy/laugh, - = default);
           m=motion o=listener-motion d=duet set= ins= shot= move= fx=a,b lo= slow=
           h=<prop> the speaker holds it from here (h=- empty hands), oh=<prop> the listener holds it,
           give (hands the held prop over on this line), give=<prop> (takes it out and hands it over) - data/props.json
Subtitles show the Roman text as written; the voice reads tools/hinglish.py's Devanagari of it.
"""
import contextlib
import glob
import hashlib
import io
import json
import os
import re
import sys
import tempfile

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import SKILL, load  # noqa: E402
import hinglish  # noqa: E402

DIR = os.path.join(SKILL, "data", "episodes")
EXPR = {"determined", "emotional", "excited", "happy", "laugh", "look_left", "look_right", "love", "neutral", "playful",
        "pout", "proud", "shy", "smile", "surprised", "teasing", "wink"}
ALIAS = {"think": "neutral", "sad": "emotional", "angry": "pout", "smug": "proud", "confused": "surprised",
         "shock": "surprised", "shocked": "surprised", "cry": "emotional", "naughty": "playful", "flirty": "wink"}
CASUAL = tuple(k for k in load("sets")["casual_sets"] if k != "cinema_screen")   # date life + Valentine's Week sets
SEATED = ("restaurant", "cinema", "cinema_screen", "valentine_cafe")


OTHER = {"vidhi": "abhishek", "abhishek": "vidhi"}


class EpisodeError(Exception):
    pass


def _pick(seed, opts):
    return opts[int(hashlib.md5(seed.encode("utf-8")).hexdigest()[:6], 16) % len(opts)]


def parse_file(path):
    eps, cur = [], None
    for n, raw in enumerate(open(path, encoding="utf-8"), 1):
        ln = raw.rstrip("\n").strip()
        if not ln or ln.startswith("#"):
            continue
        if ln.startswith("="):
            f = [x.strip() for x in ln[1:].split("|")]
            if len(f) != 4:
                raise EpisodeError("%s:%d header needs key | Title | where | outfit" % (path, n))
            cur = {"key": f[0], "title": f[1], "where": f[2], "outfit": f[3], "lines": [], "src": "%s:%d" % (os.path.basename(path), n)}
            eps.append(cur)
            continue
        if cur is None or ":" not in ln:
            raise EpisodeError("%s:%d not a line: %r" % (path, n, ln))
        tags, rest = ln.split(":", 1)
        text, card = (rest.split("|", 1) + [None])[:2]
        cur["lines"].append({"tags": tags.split(), "text": text.strip(), "card": card.strip() if card else None, "at": n})
    return eps


def kind_of(ep):
    if ep["key"].startswith("val_"):                  # Valentine's Week (data/episodes/vNN_*.txt): posted on its own day
        return "valentine"
    if ep["key"].startswith("fest_"):                 # festivals (data/episodes/fNN_*.txt): data/festivals.json says when
        return "festival"
    if ep["where"] in CASUAL or ep["outfit"] == "E1":
        return "bfgf"
    return "dream" if ep["outfit"] == "E5" else "shaadi"


def build_raw(ep, seated):
    """episode -> raw beats for content.direct() (same shape as the hand-written episode functions)"""
    import content
    beats = []
    n = len(ep["lines"])
    for i, L in enumerate(ep["lines"]):
        tg = L["tags"]
        who = {"V": "vidhi", "A": "abhishek"}.get(tg[0])
        if who is None:
            raise EpisodeError("%s line %d: speaker must be V or A" % (ep["key"], L["at"]))
        flags = set(t for t in tg[1:] if "=" not in t and "/" not in t)
        kv = dict(t.split("=", 1) for t in tg[1:] if "=" in t)
        faces = [t for t in tg[1:] if "/" in t]
        text = L["text"]
        dev = hinglish.to_dev(text)
        seed = ep["key"] + str(i)
        punch, sweet = "p" in flags, "s" in flags
        if faces:
            ex, ox = faces[0].split("/")
        else:
            ex = ox = "-"
        if ex == "-":
            ex = ("love" if sweet else _pick(seed, ["proud", "playful", "wink", "teasing"]) if punch else
                  _pick(seed, ["surprised", "teasing"]) if text.endswith("?!") else
                  _pick(seed, ["teasing", "smile", "surprised"]) if text.endswith("?") else
                  _pick(seed, ["excited", "happy"]) if text.endswith("!") else _pick(seed, ["smile", "happy", "playful"]))
        if ox == "-":
            ox = (_pick(seed + "o", ["shy", "love"]) if sweet else _pick(seed + "o", ["laugh", "surprised", "pout", "laugh"]) if punch
                  else _pick(seed + "o", ["smile", "smile", "surprised", "teasing"]))
        ex, ox = ALIAS.get(ex, ex), ALIAS.get(ox, ox)
        for e in (ex, ox):
            if e not in EXPR:
                raise EpisodeError("%s line %d: face %r (use %s)" % (ep["key"], L["at"], e, ", ".join(sorted(EXPR))))
        kw = {}
        if "m" in kv:
            kw["m"] = kv["m"]
        if "o" in kv:
            kw["o"] = kv["o"]
        if "d" in kv:
            kw["duet"] = kv["d"]
        for k_src, k_dst in (("set", "set"), ("ins", "insert"), ("shot", "shot"), ("move", "move")):
            if k_src in kv:
                kw[k_dst] = kv[k_src]
        if "ins" in kv:
            kw.setdefault("shot", "insert")
        if "fx" in kv:
            kw["fx"] = kv["fx"].split(",")
        hold = {}
        if "h" in kv:                                           # the speaker holds it from this line (h=- : empty hands)
            hold[who] = None if kv["h"] == "-" else kv["h"]
        if "oh" in kv:                                          # the listener holds it
            hold[OTHER[who]] = None if kv["oh"] == "-" else kv["oh"]
        if "give" in kv:                                        # give=rose: takes it out and hands it over on this line
            hold[who] = kv["give"]
        if hold:
            kw["hold"] = hold
        if "give" in flags or "give" in kv:
            kw["give"] = who
        if "lo" in kv:
            kw["lo"] = float(kv["lo"])
        if "slow" in kv:
            kw["slowmo"] = float(kv["slow"])
        if i == 0:
            if not flags & {"hook", "q"}:
                raise EpisodeError("%s: the first line needs hook or q" % ep["key"])
            kw["card"] = "hook" if "hook" in flags else "question"
            kw["card_text"] = L["card"] or ep["title"]
        if "cta" in flags:
            if i != n - 2:
                raise EpisodeError("%s: cta must be the second-last line (then the btn gag)" % ep["key"])
            fx = kw.pop("fx", None) or (["hearts"] if kind_of(ep) == "bfgf" else [_pick(seed, ["confetti", "sparkle_burst", "hearts"])])
            extra = {k: v for k, v in kw.items() if k in ("duet", "set", "shot", "hold", "give")}
            beats.append(content.cta(who, text, dev, L["card"] or "Comment karo!", fx, seated, **extra))
            continue
        if "btn" in flags:
            if i != n - 1:
                raise EpisodeError("%s: btn must be the last line" % ep["key"])
            beats.append(content.btn(who, text, dev, ex if faces else "laugh", ox if faces else "smile",
                                     **{k: v for k, v in kw.items() if k in ("m", "o", "shot", "set", "hold", "give")}))
            continue
        if "r" in flags:
            kw.setdefault("card", "reveal")
            kw.setdefault("card_text", L["card"] or text)
        tag = "punch" if punch else "sweet" if sweet else "reveal" if "r" in flags else None
        beats.append(content.S(who, text, dev, ex, ox, tag=tag, **kw))
    if n < 7 or n > 14:
        raise EpisodeError("%s: %d lines (write 7-14)" % (ep["key"], n))
    if "cta" not in ep["lines"][-2]["tags"] or "btn" not in ep["lines"][-1]["tags"]:
        raise EpisodeError("%s: end with a cta line, then a btn line" % ep["key"])
    return beats


def load_all():
    eps = []
    for path in sorted(glob.glob(os.path.join(DIR, "*.txt"))):
        eps += parse_file(path)
    return eps


def check(strict=True):
    """parse + build + validate every episode; returns (episodes, problems)"""
    import datetime as dt
    import content
    import validate
    eps, probs, keys = load_all(), [], set(content.HAND_EPISODES)
    sets = load("sets")
    for ep in eps:
        if ep["key"] in keys:
            probs.append("%s: duplicate key" % ep["key"])
        keys.add(ep["key"])
        unk = set()
        for L in ep["lines"]:
            hinglish.to_dev(L["text"], unk)
            if re.search(r"\d", L["text"]):
                probs.append("%s line %d: write numbers as words (the voice reads them)" % (ep["key"], L["at"]))
        if unk and strict:
            probs.append("%s: words not in the lexicon: %s" % (ep["key"], " ".join(sorted(unk))))
        w, o = ep["where"], ep["outfit"]
        if w not in CASUAL and w != "palace" and w not in sets["look_sets"].get(o, []):
            probs.append("%s: %s is not a set of %s (%s)" % (ep["key"], w, o, sets["look_sets"].get(o)))
        try:
            s = content.build(ep["key"], dt.date(2026, 12, 20))
            with tempfile.NamedTemporaryFile("w", suffix=".hi.script.json", delete=False, encoding="utf-8") as f:
                json.dump(s, f, ensure_ascii=False)
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = validate.check_script(f.name)
            os.unlink(f.name)
            if rc:
                probs.append("%s: %s" % (ep["key"], " / ".join(x for x in buf.getvalue().splitlines() if x.startswith("ERROR"))))
        except Exception as e:  # noqa: BLE001
            probs.append("%s: %s" % (ep["key"], e))
    return eps, probs


def main(argv):
    cmd = argv[0] if argv else "check"
    if cmd == "check":
        eps, probs = check()
        for p in probs:
            print("FAIL", p)
        print("%d episodes, %d problems" % (len(eps), len(probs)))
        return 1 if probs else 0
    if cmd == "stats":
        from collections import Counter
        eps = load_all()
        print(len(eps), "episodes")
        print(Counter(kind_of(e) for e in eps))
        print(Counter(e["where"] for e in eps))
        print(Counter(e["outfit"] for e in eps))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
