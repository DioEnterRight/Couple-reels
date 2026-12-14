"""Hard rules, checked by code. Exit 2 on any ERROR (the work is not done), 0 otherwise (WARN lines may remain).

  python3 tools/validate.py script out/<id>/script.json
  python3 tools/validate.py plan   out/<id>/plan.json
  python3 tools/validate.py data                         # events / characters setup (unconfirmed outfits, TODOs)

Reels are Hindi only: the voice `line` is Devanagari (Hinglish as spoken), everything on screen (title, captions =
subtitles of every spoken line, card text) is Roman Hinglish in English letters.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import motions  # noqa: E402
from common import REPO, load, read_json  # noqa: E402

DEV = re.compile(r"[\u0900-\u097F]")
LATIN = re.compile(r"[A-Za-z]")
DIGIT = re.compile(r"[0-9]")
import camera as _cam  # noqa: E402
SHOTS = set(_cam.FRAMES)
CROWD_FOCI = {"sharp", "natural", "soft"}
import camera  # noqa: E402
import choreo  # noqa: E402
DUET_NAMES = set(choreo.DUETS)
FX_CUES = {"confetti", "fireworks", "petal_shower", "sparkle_burst", "light_sweep", "hearts", "speed_lines", "heart_burst",
           "rose_rain", "kiss_pop", "love_frame", "gulal", "tiranga", "snow_burst"}
CASUAL_WORDS = ["shirt", "jeans", "chinos", "crop top", "top", "trousers", "loafers", "denim", "शर्ट", "जींस"]
CARDS = {"none", "hook", "question", "cta", "reveal", "pitch"}
SPEAKERS = {"narrator", "vidhi", "abhishek"}
LOCK_KEYS = {"outfit", "outfits", "costume", "costumes", "clothes", "wardrobe", "dress"}
OUTFIT_WORDS = ["tracksuit", "track suit", "co-ord", "athleisure", "sneakers", "lehenga", "blouse", "dupatta", "tassel",
                "saree", "sari", "sequined", "sequin", "gown", "tuxedo", "jodhpuri", "bandhgala", "suit", "ensemble",
                "लहंगा", "लहँगा", "दुपट्टा", "साड़ी", "गाउन", "टक्सीडो", "जोधपुरी", "बंदगला", "ट्रैकसूट", "सूट", "स्नीकर्स"]
OUTFIT_ALIASES = {"sari": "saree", "track suit": "tracksuit", "sequin": "sequined", "लहँगा": "लहंगा"}
HI_OF = {"लहंगा": "lehenga", "दुपट्टा": "dupatta", "साड़ी": "saree", "गाउन": "gown", "टक्सीडो": "tuxedo",
         "जोधपुरी": "jodhpuri", "बंदगला": "bandhgala", "ट्रैकसूट": "tracksuit", "सूट": "suit", "स्नीकर्स": "sneakers"}
NAMES = (("विधि", "vidhi"), ("अभिषेक", "abhishek"))


class Report:
    def __init__(self):
        self.errors, self.warns = [], []

    def err(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warns.append(msg)

    def done(self, what):
        for m in self.errors:
            print("ERROR", m)
        for m in self.warns:
            print("WARN ", m)
        print("%s: %s (%d errors, %d warnings)" % (what, "FAIL" if self.errors else "PASS", len(self.errors), len(self.warns)))
        return 2 if self.errors else 0


def words_of(text):
    return re.findall(r"[\w\u0900-\u0963\u0966-\u097F'-]+", (text or "").lower())    # (। ॥ are not letters)


def animal_hits(text):
    b = load("banned")
    low = (text or "").lower()
    toks = set(words_of(low))
    hits = [w for w in b["animals_en"] + b["animals_roman"] if w in toks]
    hits += [w for w in b["animals_hi"] if toks & {w, w + "ें", w + "ों", w + "े", w + "ो", w + "ी"}]    # whole words:
    return hits                                                  # गाया / लगाया are not गाय


def outfit_terms(text):
    low = (text or "").lower()
    found = set()
    for w in OUTFIT_WORDS:
        pat = r"(?<![\w\u0900-\u097F])" + re.escape(w) + r"(?![\w\u0900-\u097F])"
        if re.search(pat, low):
            w = OUTFIT_ALIASES.get(w, w)
            found.add(HI_OF.get(w, w))
    return found


def allowed_outfit_terms(event):
    allowed = set()
    for who in ("vidhi", "abhishek"):
        allowed |= outfit_terms(event["outfits"][who]["locked"])
    if "tracksuit" in allowed:
        allowed |= {"athleisure", "co-ord"}
    allowed |= outfit_terms(event.get("crowd_wardrobe", ""))          # the guests' dress code is fine to talk about
    return allowed


def texts_of(script):
    yield "title", script.get("title", "")
    for i, b in enumerate(script.get("beats", [])):
        for k in ("line", "caption", "visual", "card_text"):
            if b.get(k):
                yield "beat %d %s" % (i + 1, k), b[k]


def check_script(path):
    r = Report()
    s = read_json(path)
    evs = load("looks")["looks"]
    ev = evs.get(s.get("outfit"))
    if ev is None:
        r.err("outfit %r is not one of %s" % (s.get("outfit"), list(evs)))
        return r.done("script")
    lang = s.get("lang")
    if lang != "hi":
        r.err("lang must be 'hi': reels are Hindi/Hinglish only (English versions are retired), got %r" % lang)
    roman = lang == "hi" and s.get("screen_script", "roman") == "roman"
    if not s.get("title"):
        r.err("title missing")
    beats = s.get("beats") or []
    n_story = len(beats) - (1 if beats and beats[-1].get("card") == "pitch" else 0)
    if not 4 <= n_story <= 14:
        r.err("%d beats; use 4-14 for a 25-45 s video (plus the order pitch)" % n_story)
    sets = load("sets")
    allowed_sets = set(sets["look_sets"][s["outfit"]]) | set(sets["casual_sets"])
    look = s.get("look")
    if look is not None and look not in sets["looks"]:
        r.err("look %r is not a casual look %s" % (look, sorted(sets["looks"])))
    cur = (beats[0].get("set") if beats else None) or sets["look_sets"][s["outfit"]][0]
    names = set(motions.names())
    exprs = set(load("expressions")["expressions"])
    total = 0.0
    holding = {}
    for i, b in enumerate(beats, 1):
        bad = LOCK_KEYS & {k.lower() for k in b}
        if bad:
            r.err("beat %d sets %s: clothes are LOCKED per event (data/events.json), never chosen in a script" % (i, sorted(bad)))
        if not (b.get("line") or "").strip():
            r.err("beat %d has no line" % i)
        if b.get("crowd_focus", "natural") not in CROWD_FOCI:
            r.err("beat %d crowd_focus %r not in %s" % (i, b.get("crowd_focus"), sorted(CROWD_FOCI)))
        if b.get("shot", "two_shot") not in SHOTS:
            r.err("beat %d shot %r not in %s" % (i, b.get("shot"), sorted(SHOTS)))
        if b.get("spot"):
            r.err("beat %d uses the old 'spot' key: use 'set' (data/sets.json)" % i)
        cur = b.get("set") or cur
        if cur not in allowed_sets:
            r.err("beat %d set %r is not a %s set %s or a casual set %s" % (i, cur, s["outfit"], sets["look_sets"][s["outfit"]], sorted(sets["casual_sets"])))
        elif cur in sets["casual_sets"] and not look:
            r.err("beat %d is in the casual set %r: the script needs a casual \"look\" (C1-C7, data/sets.json; casual outfits only live there)" % (i, cur))
        if b.get("shot") == "insert":
            key = "%s/%s" % (cur, sets["casual_sets"][cur]["variant"] if cur in sets["casual_sets"] else sets["variants"].get(cur, {}).get(s["outfit"], ""))
            if b.get("insert") not in sets.get("inserts", {}).get(key, {}):
                r.err("beat %d insert %r: %s has inserts %s" % (i, b.get("insert"), key, sorted(sets.get("inserts", {}).get(key, {}))))
        if b.get("side") is not None and not -40 <= float(b["side"]) <= 40:
            r.err("beat %d side %r must be -40..40 degrees" % (i, b["side"]))
        if b.get("card", "none") not in CARDS:
            r.err("beat %d card %r not in %s" % (i, b.get("card"), sorted(CARDS)))
        if b.get("speaker", "narrator") not in SPEAKERS:
            r.err("beat %d speaker %r not in %s" % (i, b.get("speaker"), sorted(SPEAKERS)))
        if b.get("move", "slow_push") not in camera.MOVES:
            r.err("beat %d move %r not in %s" % (i, b.get("move"), sorted(camera.MOVES)))
        if b.get("trans", "cut") not in camera.TRANS:
            r.err("beat %d trans %r not in %s" % (i, b.get("trans"), sorted(camera.TRANS)))
        for fxn in b.get("fx", []):
            if fxn not in FX_CUES:
                r.err("beat %d fx %r not in %s" % (i, fxn, sorted(FX_CUES)))
        if b.get("slowmo") is not None and not 0.3 <= float(b["slowmo"]) <= 1.0:
            r.err("beat %d slowmo %r must be 0.3-1.0" % (i, b["slowmo"]))
        for who, pr in (b.get("hold") or {}).items():
            if who not in ("vidhi", "abhishek"):
                r.err("beat %d hold %r: only vidhi and abhishek hold things" % (i, who))
            elif pr is not None and pr not in load("props")["props"]:
                r.err("beat %d %s holds %r: not in data/props.json %s" % (i, who, pr, sorted(load("props")["props"])))
            else:
                holding[who] = pr
        if b.get("give"):
            g = b["give"]
            if not holding.get(g):
                r.err("beat %d: %s gives, but holds nothing (set \"hold\" first)" % (i, g))
            else:
                holding[{"vidhi": "abhishek", "abhishek": "vidhi"}[g]], holding[g] = holding[g], None
        if b.get("duet") and b["duet"] not in DUET_NAMES:
            r.err("beat %d duet %r unknown: %s" % (i, b["duet"], ", ".join(sorted(DUET_NAMES))))
        for who, mo in (b.get("motion") or {}).items():
            if who not in ("vidhi", "abhishek"):
                r.err("beat %d moves %r: only vidhi and abhishek are characters (the crowd is automatic)" % (i, who))
            elif mo not in names:
                r.err("beat %d %s motion %r unknown (procedural or assets/motions/*.json): %s" % (i, who, mo, ", ".join(sorted(names))))
        for who, ex in (b.get("expr") or {}).items():
            if ex not in exprs:
                r.err("beat %d %s expr %r unknown: %s" % (i, who, ex, ", ".join(sorted(exprs))))
        total += float(b.get("seconds", 3.0))
    allowed = allowed_outfit_terms(dict(ev, _id=s["outfit"]))
    if look:
        for who_look in sets["looks"].get(look, {}).values():
            allowed |= outfit_terms(who_look)
    for where, text in texts_of(s):
        hits = animal_hits(text)
        if hits:
            r.err("%s mentions animals %s (strictly no animals, M03)" % (where, hits))
        other = outfit_terms(text) - allowed
        if other:
            r.err("%s names clothes %s that are not outfit %s's (%s) - never mix outfits (M01)"
                  % (where, sorted(other), s["outfit"], "; ".join(ev["outfits"][w]["locked"] for w in ("vidhi", "abhishek"))))
        if lang == "en" and DEV.search(text):
            r.err("%s has Devanagari in the English version" % where)
        if roman and not where.endswith((" line", " visual")) and DEV.search(text):
            r.err("%s is on screen: write it in Roman Hinglish (English letters), e.g. 'Bas ek kaam tha…'" % where)
        low = text.lower()
        for bad, good in (("vidhee", "Vidhi"), ("vidi ", "Vidhi"), ("abhisek", "Abhishek"), ("abishek", "Abhishek"), ("abhishekh", "Abhishek"), ("विधी", "विधि"), ("अभिशेक", "अभिषेक")):
            if bad in low:
                r.err("%s spells %r - the name is %s" % (where, bad, good))
    names = [(v[1], v[0].lower()) for v in s["names"].values()] if s.get("names") else NAMES   # (Devanagari, roman)
    if lang == "hi":
        for i, b in enumerate(beats, 1):
            line = b.get("line", "")
            if LATIN.search(line) or DIGIT.search(line):
                r.err("beat %d voice line must be Devanagari only (write English words as said: डांस, म्यूज़िक; numbers in words) - Hindi TTS spells Latin letters out (M05)" % i)
            cap = (b.get("caption") or "").lower()
            if roman and not cap:
                r.err("beat %d has no caption: every spoken line gets a Roman Hinglish subtitle" % i)
            for dn, rn in names:
                if roman and cap and dn in line and rn not in cap:
                    r.err("beat %d says %s but the subtitle does not show %s" % (i, dn, rn.title()))
    said = (s.get("title", "") + " ".join(b.get("line", "") for b in beats)).lower()
    for dn, rn in names:                                 # the reel's own names (content.rename, from 15 Dec 2026)
        if dn not in said and rn not in said:
            r.warn("%s is never named" % rn.title())
    if s.get("names"):
        shown = " ".join([s.get("title", "")] + [b.get(x) or "" for b in beats for x in ("line", "caption", "card_text")]).lower()
        for old in ("abhishek", "vidhi", "अभिषेक", "विधि"):
            if re.search(r"(?<![\w\u0900-\u0963\u0966-\u097F])%s(?![\w\u0900-\u0963\u0966-\u097F])" % old, shown):
                r.err("this reel calls them %s - but it still says %r" % (" & ".join(v[0] for v in s["names"].values()), old))
    pit = [i for i, b in enumerate(beats, 1) if b.get("card") == "pitch"]
    if pit and pit != [len(beats)]:
        r.err("the order pitch (card pitch) must be the LAST beat, and only one")
    if s.get("ad") is False and pit:
        r.err("a reel with \"ad\": false has no order pitch")
    body = beats[:-1] if pit else beats                  # the story before the pitch
    btn = [i for i, b in enumerate(body, 1) if b.get("button")]
    if btn and (btn != [len(body)] or len(body) < 2 or body[-2].get("card") != "cta"):
        r.err("a button beat must be the last story beat, right after the CTA beat")
    end_s = 1.2 if (btn or pit) else 2.5 if s.get("ad", True) else 1.0     # no ad: no end card
    est = total + end_s
    hi = 50 if pit else 45                               # the spoken order pitch adds its ~4 s after the story
    if not 25 <= est <= hi:
        r.err("estimated length %.1f s (beats %.1f + %.1f s end card) is outside 25-%d s" % (est, total, end_s, hi))
    return r.done("script")


def check_plan(path):
    r = Report()
    p = read_json(path)
    spec = load("render")
    evs = load("looks")["looks"]
    rr = p.get("render", {})
    if (rr.get("width"), rr.get("height"), rr.get("fps")) != (spec["width"], spec["height"], spec["fps"]):
        r.err("render must be %dx%d @ %d fps, plan has %sx%s @ %s" % (spec["width"], spec["height"], spec["fps"], rr.get("width"), rr.get("height"), rr.get("fps")))
    if not spec["min_seconds"] <= p.get("seconds", 0) <= spec["max_seconds"]:
        r.err("length %.2f s outside %d-%d s" % (p.get("seconds", 0), spec["min_seconds"], spec["max_seconds"]))
    eid = p.get("outfit")
    if eid not in evs:
        r.err("unknown event %r" % eid)
        return r.done("plan")
    who = sorted(c["who"] for c in p.get("characters", []))
    if who != ["abhishek", "vidhi"]:
        r.err("characters must be exactly vidhi + abhishek, got %s" % who)
    sdata = load("sets")
    looks_ok = {eid} | ({p["look"]} if p.get("look") else set())
    for c in p.get("characters", []):
        want = "/build/%s/rig.json" % eid
        for lk, path in c.get("rigs", {eid: c["rig"]}).items():
            if lk not in looks_ok or not path.replace("\\", "/").endswith("/build/%s/rig.json" % lk):
                r.err("%s rig %s for look %s breaks the wardrobe lock" % (c["who"], path, lk))
            elif not os.path.exists(os.path.join(REPO, path)):
                r.err("%s rig not built: run tools/prep_assets.py %s %s" % (c["who"], c["who"], lk))
        if not c["rig"].replace("\\", "/").endswith(want) or "/characters/%s/" % c["who"] not in c["rig"].replace("\\", "/"):
            r.err("%s uses %s - must be its %s outfit (%s): wardrobe lock" % (c["who"], c["rig"], eid, want))
        elif not os.path.exists(os.path.join(REPO, c["rig"])):
            r.err("%s rig not built: run tools/prep_assets.py %s %s" % (c["who"], c["who"], eid))
        else:
            rig = read_json(os.path.join(REPO, c["rig"]))
            if rig.get("placeholder"):
                r.warn("%s is still PLACEHOLDER art" % c["who"])
    for key, st in p.get("sets", {}).items():
        name = key.split("/")[0]
        if st.get("kind") == "casual":
            if name not in sdata["casual_sets"]:
                r.err("%s is not a casual set" % key)
        elif name not in sdata["look_sets"][eid]:
            r.err("set %s is not an %s set" % (key, eid))
        if not os.path.exists(os.path.join(REPO, st["json"])):
            r.err("set missing: %s (python3 art/sets/build_sets.py)" % st["json"])
        want_crowd = "C" if st.get("kind") == "casual" else eid
        for person in st.get("people", []):
            if "/crowd/%s/" % want_crowd not in person["file"].replace("\\", "/"):
                r.err("crowd card %s is not from assets/crowd/%s/" % (person["file"], want_crowd))
            if animal_hits(os.path.basename(person["file"]).replace("_", " ")):
                r.err("crowd card name suggests an animal: %s" % person["file"])
    for sh in p.get("shots", []):
        st = p.get("sets", {}).get(sh.get("set"))
        if st is None:
            r.err("shot %s uses an unknown set %r" % (sh.get("name"), sh.get("set")))
            continue
        want = p.get("look") if st.get("kind") == "casual" else eid
        if sh.get("look") != want:
            r.err("shot at %.2f s in %s wears %r - must be %r (outfits follow the set)" % (sh["start"], sh["set"], sh.get("look"), want))
    for o in p.get("overlays", []):
        txt = " ".join([o.get("text", "")] + o.get("lines", []))
        if animal_hits(txt):
            r.err("overlay %s mentions animals" % o.get("kind"))
        if p.get("lang") == "en" and DEV.search(txt):
            r.err("overlay %s has Devanagari in the English version" % o.get("kind"))
        if p.get("lang") == "hi" and p.get("screen_script") == "roman" and DEV.search(txt + " ".join(o.get("wear", []) + o.get("avoid", []))):
            r.err("overlay %s has Devanagari on a Roman-Hinglish screen" % o.get("kind"))
    for w, txt in p.get("wardrobe", {}).items():
        if txt != evs[eid]["outfits"][w]["locked"]:
            r.err("%s wardrobe %r is not the locked %s outfit" % (w, txt, eid))
    return r.done("plan")


def check_data():
    r = Report()
    for eid, ev in load("looks")["looks"].items():
        for who, o in ev["outfits"].items():
            if not o.get("confirmed"):
                r.warn("%s %s outfit not confirmed: using %r of %s - confirm in data/events.json before drawing"
                       % (eid, who, o["locked"], o["options"]))
            if o["locked"] not in o["options"]:
                r.err("%s %s locked outfit is not one of its options" % (eid, who))
    for who, c in load("characters")["characters"].items():
        todo = [k for k, v in c["identity"].items() if str(v).startswith("TODO")]
        if todo:
            r.warn("%s identity not filled: %s (references/01_CHARACTER_BIBLE.md)" % (who, ", ".join(todo)))
    return r.done("data")


def main(argv):
    if not argv or argv[0] not in ("script", "plan", "data") or (argv[0] != "data" and len(argv) < 2):
        print(__doc__)
        return 1
    return {"script": lambda: check_script(argv[1]), "plan": lambda: check_plan(argv[1]), "data": check_data}[argv[0]]()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
