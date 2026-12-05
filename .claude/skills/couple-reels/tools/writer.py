#!/usr/bin/env python3
"""What happens when the scripts run out - the backup plan, in three layers:

 1. RUNWAY  python3 tools/writer.py runway     -> how many days of NEW episodes are left (then the order would repeat).
            The daily job prints it every morning and opens a GitHub issue when it drops under data/writer.json
            warn_days, so the owner hears about it weeks ahead.
 2. WRITER  python3 tools/writer.py auto       -> when the runway is under min_days (and GEMINI_API_KEY is set), Gemini
            writes new episodes in the house format (data/episodes/auto_<date>.txt, keys auto_*): the rules, three real
            episodes as examples, every title already used (no repeats). Each one must pass EVERY check the
            hand-written ones pass (lexicon, length, Hindi only, no animals, outfit lock, a valid build); a word the
            lexicon lacks gets its Devanagari from a second small request and joins data/hinglish.txt; anything that
            fails is dropped. New episodes go to the END of the posting order, so no planned day changes.
            python3 tools/writer.py write --count 30 tops it up by hand (or Actions -> write episodes).
 3. REMIX   if nothing new comes in, the order starts again - never a missed day - and a rerun is not a copy: the
            second time round an episode gets the other casual look, the other relocation set (chai tapri <-> park),
            a new music key and new camera rhythm (content.build(cycle)).
"""
import argparse
import datetime as dt
import importlib
import json
import os
import re
import sys
import urllib.request

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import SKILL, load  # noqa: E402

DIR = os.path.join(SKILL, "data", "episodes")
LEX = os.path.join(SKILL, "data", "hinglish.txt")
BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
DEVANAGARI = re.compile(r"^[ऀ-ॿ‌‍]+$")


def today_ist():
    return (dt.datetime.utcnow() + dt.timedelta(hours=5, minutes=30)).date()


def runway(day=None):
    """(days of new episodes left from `day`, the first day that would repeat an episode)"""
    import content
    day = day or today_ist()
    n, d = len(content.ORDER), day
    for _ in range(3000):
        if content.day_start(d) + content.regular_used(d) > n:
            return (d - day).days, d
        d += dt.timedelta(days=1)
    return 3000, d


# ------------------------------------------------------------------------------------------------ the prompt
FORMAT = """FORMAT (exactly like the examples):
= key | Title (3-6 words, Roman Hinglish) | where | outfit
V hook: <line> | <hook card text, 2-5 words>
A <tags>: <line>
...
<speaker> cta: <a question to the viewers> Comment karo! | <card text, 2-5 words>
<speaker> btn: <one last small gag>

- speaker: V = Vidhi, A = Abhishek. Only these two talk. 7 to 12 lines. Lines short (3-12 words), spoken, funny.
- tags (optional, before the colon): p = punchline, s = sweet moment; faces "speaker/listener" from: laugh, smile, shy,
  teasing, surprised, love, pout, proud, happy, playful, wink, emotional, determined (e.g. "A p shy/laugh:").
  m=facepalm or m=think or m=shrug or m=whisper for a gesture. Nothing else.
- where/outfit, one of:
    date life: restaurant | E1, cinema | E1, boutique | E1, chai_tapri | E1, park | E1
    wedding gossip (they are GUESTS at a family wedding): palace | E2 (mehendi), palace | E3 (sangeet), palace | E4 (day wedding)
- Language: Roman Hinglish only (Hindi in English letters, everyday English words fine). No Devanagari, no digits
  (write numbers as words), no emojis.
- NEVER: animals or pets of any kind, real people, celebrities, real brands, real places, real dates, politics,
  religion jokes, anything adult, insults about looks/body/caste/region. Clean, warm, relatable couple comedy.
- The penultimate line is the cta (a question to the audience ending with "Comment karo!"), the last line is btn.
- Keys: auto_{stamp}_<two digit number>, unique."""


def examples():
    import episodes
    want = load("writer").get("examples", [])
    eps = {e["key"]: e for e in episodes.load_all()}
    out = []
    for path in sorted(os.listdir(DIR)):
        if not path.endswith(".txt"):
            continue
        text = open(os.path.join(DIR, path), encoding="utf-8").read()
        for blk in text.split("\n= ")[1:]:
            key = blk.split("|")[0].strip()
            if key in want:
                out.append("= " + blk.strip())
    return "\n\n".join(out), sorted({e["title"] for e in eps.values()})


def prompt(n, stamp):
    ex, titles = examples()
    return ("You write short Hinglish comedy reels for an Instagram page: Abhishek and Vidhi, a fictional young Indian "
            "couple (chibi cartoons). Write %d NEW episodes - about half date life, half wedding gossip.\n\n%s\n\n"
            "EXAMPLES (the house style):\n%s\n\nALREADY USED TITLES (pick new topics):\n%s\n\nNow write the %d episodes, "
            "nothing else (no commentary, no markdown)." % (n, FORMAT.format(stamp=stamp), ex, "; ".join(titles), n))


# ------------------------------------------------------------------------------------------------ the API
def key():
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")


def _req(url, body=None):
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "x-goog-api-key": key()},
                               method="POST" if body is not None else "GET")
    with urllib.request.urlopen(r, timeout=180) as f:
        return json.loads(f.read().decode())


def text_model():
    """data/writer.json model, or "auto": the newest Flash text model the key can use (not TTS / image / embedding)"""
    m = load("writer").get("model", "auto")
    if m != "auto":
        return m
    names = []
    for mod in _req(BASE + "/models?pageSize=200").get("models", []):
        nm = mod["name"].split("/")[-1]
        if "generateContent" in mod.get("supportedGenerationMethods", []) and "flash" in nm and not re.search(
                r"tts|image|embed|audio|live|thinking|exp|lite", nm):
            names.append(nm)
    if not names:
        raise RuntimeError("no Flash text model for this key")
    ver = lambda s: [float(x) if x.replace(".", "").isdigit() else 0 for x in re.findall(r"\d+(?:\.\d+)?", s)]  # noqa: E731
    return sorted(names, key=lambda s: (ver(s), "preview" not in s))[-1]


def generate(text, temperature=0.9):
    model = text_model()
    ans = _req("%s/models/%s:generateContent" % (BASE, model),
               {"contents": [{"parts": [{"text": text}]}], "generationConfig": {"temperature": temperature}})
    parts = ans["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts), model


# ------------------------------------------------------------------------------------------------ checks
def blocks(text):
    """model answer -> episode blocks ('= key | ...' + lines), markdown fences stripped"""
    text = re.sub(r"```[a-z]*", "", text)
    out, cur = [], None
    for ln in text.splitlines():
        ln = ln.rstrip()
        if ln.startswith("= "):
            if cur:
                out.append(cur)
            cur = [ln]
        elif cur is not None and re.match(r"^[VA]( [^:]*)?: ", ln):
            cur.append(ln)
    if cur:
        out.append(cur)
    return out


def lexicon_fill(words):
    """Devanagari for Hinglish words the lexicon lacks (one small request); only clean Devanagari is kept"""
    if not words:
        return {}
    ask = ("Give the Devanagari spelling a Hindi speaker uses for each of these Hinglish (Roman) words, as spoken in a "
           "casual conversation. Answer ONLY with a JSON object word -> Devanagari.\n" + json.dumps(sorted(words)))
    txt, _ = generate(ask, 0.1)
    m = re.search(r"\{.*\}", txt, re.S)
    got = json.loads(m.group(0)) if m else {}
    return {k.lower(): v.strip() for k, v in got.items() if k.lower() in words and DEVANAGARI.match(v.strip() or "x")}


def accept(block_lines, day):
    """True when the episode passes every check the hand-written ones pass"""
    import content
    import episodes
    import validate
    path = os.path.join(DIR, "_probe.txt")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(block_lines) + "\n")
        ep = episodes.parse_file(path)[0]
        unk = set()
        for L in ep["lines"]:
            import hinglish
            hinglish.to_dev(L["text"], unk)
            if re.search(r"\d", L["text"]):
                return False, "digits"
        if unk:
            return False, "unknown words " + " ".join(sorted(unk))
        if not 7 <= len(ep["lines"]) <= 12:
            return False, "%d lines" % len(ep["lines"])
        importlib.reload(episodes)
        importlib.reload(content)
        s = content.build(ep["key"], day)
        import tempfile, io, contextlib  # noqa: E401
        with tempfile.NamedTemporaryFile("w", suffix=".hi.script.json", delete=False, encoding="utf-8") as fh:
            json.dump(s, fh, ensure_ascii=False)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = validate.check_script(fh.name)
        os.unlink(fh.name)
        if rc:
            return False, " / ".join(x for x in buf.getvalue().splitlines() if x.startswith("ERROR"))[:200]
        return True, "ok"
    except Exception as e:  # noqa: BLE001
        return False, str(e)[:200]
    finally:
        if os.path.exists(path):
            os.unlink(path)


def unknown_words(blk):
    import hinglish
    unk = set()
    for ln in blk[1:]:
        hinglish.to_dev(ln.split(":", 1)[1].split("|")[0], unk)
    return unk


def write(count, stamp=None):
    import content
    stamp = stamp or today_ist().strftime("%Y%m%d")
    cfg = load("writer")
    txt, model = generate(prompt(count, stamp), cfg.get("temperature", 0.9))
    bl = blocks(txt)
    taken = set(content.EPISODES)
    bl = [b for b in bl if b[0][2:].split("|")[0].strip().startswith("auto_") and b[0][2:].split("|")[0].strip() not in taken]
    print("writer: %s wrote %d episodes" % (model, len(bl)))
    unk = set()
    for b in bl:
        unk |= unknown_words(b)
    new = lexicon_fill(unk) if unk else {}
    if new:
        with open(LEX, "a", encoding="utf-8") as f:
            f.write("# --- auto (tools/writer.py %s)\n" % stamp)
            for w in sorted(new):
                f.write("%s %s\n" % (w, new[w]))
        import hinglish
        importlib.reload(hinglish)
        print("writer: +%d lexicon words" % len(new))
    good, day = [], today_ist() + dt.timedelta(days=30)
    for b in bl:
        ok, why = accept(b, day)
        print("  %s %s%s" % ("ok  " if ok else "drop", b[0][2:].split("|")[0].strip(), "" if ok else " - " + why))
        if ok:
            good.append(b)
    if new:                                           # keep only the words the accepted episodes use
        used = set()
        for b in good:
            used |= {w for w in re.findall(r"[a-z']+", " ".join(ln.split(":", 1)[1].split("|")[0].lower() for ln in b[1:]))}
        lex = open(LEX, encoding="utf-8").read()
        head = "# --- auto (tools/writer.py %s)\n" % stamp
        lex = lex[:lex.rindex(head)] if head in lex else lex
        keep = sorted(w for w in new if w in used)
        if keep:
            lex += head + "".join("%s %s\n" % (w, new[w]) for w in keep)
        open(LEX, "w", encoding="utf-8").write(lex)
    if good:
        path = os.path.join(DIR, "auto_%s.txt" % stamp)
        fresh = not os.path.exists(path)
        with open(path, "a", encoding="utf-8") as f:
            if fresh:
                f.write("# Written by tools/writer.py (%s, %s) - checked like every hand-written episode. Edit freely.\n" % (model, stamp))
            for b in good:
                f.write("\n" + "\n".join(b) + "\n")
        print("writer: %d episodes -> %s" % (len(good), os.path.relpath(path, SKILL)))
    return len(good)


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("runway")
    a2 = sub.add_parser("auto")
    a2.add_argument("--date")
    a3 = sub.add_parser("write")
    a3.add_argument("--count", type=int, default=14)
    a = ap.parse_args(argv)
    cfg = load("writer")
    if a.cmd == "runway":
        n, d = runway()
        print("runway: %d days of new episodes (first repeat %s)" % (n, d))
        return 0
    if a.cmd in ("auto", "write"):
        day = dt.date.fromisoformat(a.date) if getattr(a, "date", None) else today_ist()
        n, d = runway(day)
        print("runway: %d days of new episodes (first repeat %s)" % (n, d))
        if a.cmd == "auto" and n >= cfg.get("min_days", 21):
            return 0
        if not key():
            print("writer: no GEMINI_API_KEY - nothing written (the order repeats with remixed reruns)")
            return 0
        try:
            total, rounds = 0, 0
            want = a.count if a.cmd == "write" else cfg.get("per_run", 14)
            while total < want and rounds < cfg.get("max_requests", 3):
                total += write(min(14, want - total), stamp=day.strftime("%Y%m%d") + ("" if not rounds else "b%d" % rounds))
                rounds += 1
            return 0
        except Exception as e:  # noqa: BLE001  never fail the render day over the writer
            print("writer: failed (%s) - the order repeats with remixed reruns" % e)
            return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
