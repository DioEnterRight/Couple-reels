"""script.json (written by a model, one language) -> plan.json (everything the renderers need). Code decides here.

  python3 tools/make_plan.py script.json out/<id>/plan.json [--words out/<id>/words.json --voice out/<id>/voice.mp3]
         [--music assets/music/<file>] [--screen-script devanagari|roman] [--no-captions]

WARDROBE LOCK: the script names only `outfit` (E1-E5, data/looks.json) and, for the casual sets, `look` (C1/C2); the
outfit folders come from data here, never from the model. The end card is the page's (data/brand.json).
"""
import argparse
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera  # noqa: E402
import visemes  # noqa: E402
from common import ASSETS, REPO, load, read_json, write_json  # noqa: E402

D = 4.2                 # camera -> couple (m)
X = {"vidhi": 0.42, "abhishek": -0.42}      # bride on the groom's left = viewer's right
# Crowd focus is a per-scene choice, not "always blurred": the f-stop above is multiplied by this.
#   sharp   - guests' faces and outfits read clearly (group dance, everyone celebrating, wide reveals)
#   natural - default: crisp in wide shots, softer as the lens closes in on the couple
#   soft    - portrait look, crowd melts away (emotional close-ups, vows)
CROWD_FOCUS = {"sharp": 2.5, "natural": 1.0, "soft": 0.25}
# motions that are directional: which way they point when not mirrored (+1 viewer-right, -1 viewer-left)
# gestures that lift a hand to the face / chest, by the arm they use (rig sides: Abhishek holds props in "l", Vidhi in
# "r" - the inner hands). With a prop in that hand the prop would sweep over the face: the hands stay on the prop.
FACE_ARMS = {"facepalm": "r", "whisper": "r", "salute": "r", "shy_smile": "r", "think": "lr",
             "cheeks": "lr", "blow_kiss": "lr", "phone": "lr", "wipe_sweat": "r", "shield_eyes": "r", "rub_hands": "lr",
             "pray": "lr", "yawn_stretch": "lr", "check_watch": "r"}
PROP_HAND = {"abhishek": "l", "vidhi": "r"}
TOWARD = {"couple_sway": +1, "high_five": +1, "look_at_partner": -1, "hold": +1, "hold_talk": +1, "offer": +1, "smell": +1,
          "blow_kiss": +1, "phone": +1, "hold_up": +1, "fly_kite": +1,
          # person moments with the prop hand (bat, ball, ladle, aarti thali, phone, cup, plate, snowball, pole, cards)
          "bat_swing": +1, "bowl": +1, "kick_ball": +1, "fan_cheer": +1, "stir_cook": +1, "taste": +1, "aarti": +1,
          "phone_call": +1, "selfie": +1, "throw_snowball": +1, "hike": +1, "shuffle_cards": +1, "sip": +1, "eat_bite": +1,
          "eat_popcorn": +1}
GAZE = {"vidhi": "look_right", "abhishek": "look_left"}     # eyes toward the partner (character's right/left)
END_CARD_S = 2.5          # trailing end card (wide pull-out); 1.2 s when a `button` gag already carries the card
END_CARD_BUTTON_S = 1.2
END_CARD_PITCH_S = 1.2    # the spoken order pitch (card "pitch", content.pitch) already carries the end card
END_TAIL_S = 1.0          # a reel without the ad (script "ad": false, 3 in 4 from 15 Dec 2026): a breath, no card
OTHER = {"vidhi": "abhishek", "abhishek": "vidhi"}


def end_card_s(script):
    if any(b.get("card") == "pitch" for b in script["beats"]):
        return END_CARD_PITCH_S
    if any(b.get("button") for b in script["beats"]):
        return END_CARD_BUTTON_S
    return END_CARD_S if script.get("ad", True) else END_TAIL_S


def react_cut(i, b, times, words):
    """punchline beat -> the moment to cut to the listener: just before the last word lands (or 55% into the beat)"""
    s, e = times[i]
    ws = [w for w in (words or []) if w.get("beat") == i]
    cut = ws[-1]["end"] - 0.15 if ws else s + 0.55 * (e - s)
    cut = max(s + 0.7, min(cut, e - 0.6))
    return round(cut, 3) if e - cut >= 0.5 and cut - s >= 0.7 else None


class PlanError(Exception):
    pass


def gesture_beats(ws, s0):
    """stroke times for the talking hand (s from the line start): the onsets of the content words - a stroke at most
    every 0.45 s, the short particles (to, hi, na...) skipped unless they start the line"""
    out, last = [], -9.0
    for w in sorted(ws, key=lambda w: w["start"]):
        t0 = max(0.12, w["start"] - s0)
        short = len(str(w.get("word", "")).strip(" ,.!?।")) < 3
        if (short and out) or t0 - last < 0.45:
            continue
        out.append(round(t0, 3))
        last = t0
    return out[:16]


_PAUSE = "\u0964,?!;:\u2026."


def _phrases(tokens):
    out, cur = [], []
    for t in tokens:
        cur.append(t)
        if t.rstrip("\"')")[-1:] in _PAUSE:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def _spread(toks, ws):
    """on-screen words over the spoken words' own time (the silences between spoken words are skipped)"""
    if len(toks) == len(ws):
        return [[round(w["start"], 3), round(w["end"], 3)] for w in ws]
    segs = [(w["start"], max(w["end"], w["start"] + 0.01)) for w in ws]
    sp = sum(y - x for x, y in segs)

    def at(frac):
        need = frac * sp
        for x, y in segs:
            if need <= y - x + 1e-9:
                return x + need
            need -= y - x
        return segs[-1][1]
    tot = float(sum(len(t) + 1 for t in toks))
    out, acc = [], 0.0
    for t in toks:
        a = at(acc / tot)
        acc += len(t) + 1
        out.append([round(a, 3), round(max(at(acc / tot), a + 0.01), 3)])
    return out


def caption_times(text, ws):
    """[[start, end]] per on-screen word of a Roman subtitle, from the spoken words' timings (words.json, one beat).
    Same word count -> one to one (the Roman line is the spoken line in Latin letters). Otherwise phrase by phrase
    (cut at the punctuation both lines share), and inside a phrase each on-screen word takes its share of the SPOKEN
    time - never of a pause. None when the beat has no timings."""
    toks = text.split()
    if not toks or not ws:
        return None
    if len(toks) == len(ws):
        return _spread(toks, ws)
    pa, pb = _phrases(toks), _phrases([w["word"] for w in ws])
    if len(pa) == len(pb) and len(pa) > 1:
        out, k = [], 0
        for a, b in zip(pa, pb):
            out += _spread(a, ws[k:k + len(b)])
            k += len(b)
        return out
    return _spread(toks, ws)


CHUNK_WORDS, CHUNK_CHARS, CHUNK_MIN_S = 3, 18, 0.25


def caption_chunks(text, times, start, end):
    """one spoken line's subtitle as short pieces shown one after another (owner, 15 Dec 2026, the screen template:
    1-3 words at a time, one line, in the middle band under the faces - the eye reads it without leaving the faces).
    A piece is <= 3 words and <= 18 letters and ends at a comma / full stop / question mark. With word timings each
    piece shows from its first word to the next piece's first word (the first from the beat's start, the last to its
    end); a piece shorter than 0.25 s joins the next. Without timings the beat is shared by letter count.
    -> [(text, start, end, word times of the piece or None)]"""
    toks = text.split()
    if not toks:
        return []
    phrases, cur = [], []
    for j, w in enumerate(toks):                  # cut at the punctuation first ...
        cur.append(j)
        if w[-1] in ",.?!;:\u2026":
            phrases.append(cur)
            cur = []
    if cur:
        phrases.append(cur)
    groups = []
    for ph in phrases:                            # ... then a long phrase into even pieces (4 words: 2 + 2, not 3 + 1)
        n = -(-len(ph) // CHUNK_WORDS)
        while True:
            parts = [ph[len(ph) * q // n: len(ph) * (q + 1) // n] for q in range(n)]
            if n >= len(ph) or all(len(" ".join(toks[j] for j in g)) <= CHUNK_CHARS for g in parts):
                break
            n += 1
        groups += parts
    if times and len(times) == len(toks):
        cuts = [start] + [max(start, min(end, times[g[0]][0])) for g in groups[1:]] + [end]
    else:
        tot = float(sum(len(toks[j]) + 1 for g in groups for j in g))
        acc, cuts = 0.0, [start]
        for g in groups[:-1]:
            acc += sum(len(toks[j]) + 1 for j in g)
            cuts.append(start + (end - start) * acc / tot)
        cuts.append(end)
        times = None
    k = 0
    while k < len(groups) - 1:                    # too short to read: joins the next piece
        if cuts[k + 1] - cuts[k] < CHUNK_MIN_S:
            groups[k] = groups[k] + groups.pop(k + 1)
            cuts.pop(k + 1)
        else:
            k += 1
    if len(groups) > 1 and cuts[-1] - cuts[-2] < CHUNK_MIN_S:   # a too-short last piece joins the one before
        groups[-2] = groups[-2] + groups.pop()
        cuts.pop(-2)
    return [(" ".join(toks[j] for j in g), round(cuts[k], 3), round(cuts[k + 1], 3),
             [times[j] for j in g] if times else None) for k, g in enumerate(groups)]


def beat_times(script, words, fixed=False):
    """[(start, end)] per beat. Default: real word timings win over the model's estimates. fixed=True keeps every beat
    at its script `seconds` (the voice is placed inside its beat) so the English and Hindi versions share ONE picture:
    render once, finish twice (finish.py checks the frame count)."""
    out, t = [], 0.0
    if fixed:
        for i, b in enumerate(script["beats"]):
            ws = [w for w in (words or []) if w.get("beat") == i]
            dur = float(b.get("seconds", 3.0))
            if ws and ws[-1]["end"] - ws[0]["start"] > dur - 0.2:
                raise PlanError("beat %d voice runs %.2f s but the shared beat is %.2f s: shorten the line or lengthen "
                                "the beat in BOTH language scripts" % (i + 1, ws[-1]["end"] - ws[0]["start"], dur))
            out.append((t, t + dur))
            t += dur
        return out
    for i, b in enumerate(script["beats"]):
        ws = [w for w in (words or []) if w.get("beat") == i]
        if ws:
            s, e = ws[0]["start"], ws[-1]["end"] + 0.25
            s = min(s, t) if out else 0.0
            out.append((s, max(e, s + 0.8)))
            t = out[-1][1]
        else:
            out.append((t, t + float(b.get("seconds", 3.0))))
            t = out[-1][1]
    return out


def set_path(name, variant):
    return os.path.join("assets", "sets", name, variant + ".json")


def resolve_set(name, eid):
    """set name + event -> (key "name/variant", json path, kind)"""
    sets = load("sets")
    if name in sets["casual_sets"]:
        v = sets["casual_sets"][name]["variant"]
        return "%s/%s" % (name, v), set_path(name, v), "casual"
    if name not in sets["look_sets"][eid]:
        raise PlanError("set %r is not an %s set %s (or a casual set %s)" % (name, eid, sets["look_sets"][eid], sorted(sets["casual_sets"])))
    v = sets["variants"][name][eid]
    return "%s/%s" % (name, v), set_path(name, v), "palace"


def crowd_people(folder_id, set_json, seed, count):
    """guests for one set: standing in its crowd zones (faces clear of the couple), or sitting in its seats"""
    folder = os.path.join(ASSETS, "crowd", folder_id)
    if not os.path.exists(os.path.join(folder, "crowd.json")):
        return []
    meta = read_json(os.path.join(folder, "crowd.json"))["people"]
    st = read_json(os.path.join(REPO, set_json))
    if not meta:
        return []
    rnd = random.Random(seed)
    pool = meta[:]
    rnd.shuffle(pool)
    people = []
    spots = st.get("crowd_spots") or []
    if spots:
        sp = spots[:]
        rnd.shuffle(sp)
        for i, (x, y, z) in enumerate(sp[:max(count, 8)]):
            m = pool[i % len(pool)]
            people.append({"file": os.path.relpath(os.path.join(folder, m["file"]), REPO), "height_m": m.get("height_m", 1.6),
                           "x": x, "y": y, "z": z, "mirror": rnd.random() < 0.5})
        return people
    zones = st.get("crowd_zones") or []
    if not zones:
        return []
    for i in range(count):
        m = pool[i % len(pool)]
        z = zones[i % len(zones)]
        for _ in range(60):
            x, y = rnd.uniform(*z["x"]), rnd.uniform(*z["y"])
            if all(math.hypot(x - p["x"], y - p["y"]) > 0.75 for p in people):
                break
        people.append({"file": os.path.relpath(os.path.join(folder, m["file"]), REPO), "height_m": m.get("height_m", 1.7),
                       "x": round(x, 3), "y": round(y, 3), "z": 0.0, "mirror": rnd.random() < 0.5})
    return people


def build(script, words=None, voice=None, music=None, screen_script=None, captions=True, seed=7, fixed=False):
    ev_all = load("looks")
    ev = ev_all["looks"].get(script.get("outfit"))
    if ev is None:
        raise PlanError("unknown outfit %r" % script.get("outfit"))
    eid, lang = script["outfit"], script["lang"]
    render = load("render")
    times = beat_times(script, words, fixed)
    seconds = round(times[-1][1] + end_card_s(script), 3)
    tod = ev["time_of_day"]
    setsdata = load("sets")
    look = script.get("look")                                   # casual look (C1 / C2) for the casual sets
    if look and look not in setsdata["looks"]:
        raise PlanError("look %r is not one of %s" % (look, sorted(setsdata["looks"])))
    cur = script["beats"][0].get("set") or setsdata["look_sets"][eid][0]
    beat_sets, plan_sets = [], {}
    for b in script["beats"]:
        cur = b.get("set") or cur
        key, path, kind = resolve_set(cur, eid)
        if kind == "casual" and not look:
            raise PlanError("set %r is a casual set: the script needs a casual look (C1-C7, data/sets.json)" % cur)
        beat_sets.append((key, kind))
        plan_sets[key] = {"json": path, "kind": kind}
    location = {"sets": sorted(plan_sets), "time_of_day": tod}

    # what each one holds (Valentine's Week props): "hold" carries over beat to beat, "give" hands it over at 70 %
    props = load("props")["props"] if any(b.get("hold") or b.get("give") for b in script["beats"]) else {}
    cur_hold, hold_tl, beat_hold, gives = {"abhishek": None, "vidhi": None}, {"abhishek": [], "vidhi": []}, [], {}
    for i, b in enumerate(script["beats"]):
        s0, e0 = times[i]
        for who_, pr in (b.get("hold") or {}).items():
            if pr is not None and pr not in props:
                raise PlanError("beat %d: %s holds %r, not in data/props.json" % (i + 1, who_, pr))
            if pr == cur_hold[who_]:                     # no change (the pitch frees hands that may be empty)
                continue
            cur_hold[who_] = pr
            hold_tl[who_].append([round(s0, 3), pr])
        beat_hold.append(dict(cur_hold))
        if b.get("give"):
            g = b["give"]
            if not cur_hold.get(g):
                raise PlanError("beat %d: %s gives but holds nothing" % (i + 1, g))
            tg = round(s0 + 0.7 * (e0 - s0), 3)
            gives[i] = (g, OTHER[g], tg, cur_hold[g])
            cur_hold[OTHER[g]], cur_hold[g] = cur_hold[g], None
            hold_tl[g].append([tg, None])
            hold_tl[OTHER[g]].append([tg, gives[i][3]])

    def held_motion(mo, prop_name, who):
        """idle / talk become the prop's holding motions while the hands are full. A gesture that lifts the prop hand
        to the face (facepalm with Vidhi's right hand, think...) would sweep the prop over the face, and a raised prop
        (kite: hold_up) sits over the face unless the arm stays up - the hands stay on the prop, the face acts"""
        if not prop_name or mo.startswith("duet_"):
            return mo
        pm = props[prop_name]
        if pm["motion"] == "hold_up" and mo not in ("hold_up", "fly_kite", "fan_cheer"):
            return "hold_up"
        if mo in ("idle", "talk") or PROP_HAND[who] in FACE_ARMS.get(mo, ""):
            return pm["motion"] if mo == "idle" else pm.get("talk", "hold_talk")
        return mo

    chars = []
    for who in ("abhishek", "vidhi"):
        rig = os.path.join("assets", "characters", who, "build", eid, "rig.json")      # <- the wardrobe lock
        rigs = {eid: rig}
        if look:
            rigs[look] = os.path.join("assets", "characters", who, "build", look, "rig.json")
        track, expr, speaking, vis = [], [], [], []
        side = -1 if X[who] > 0 else +1            # where the partner stands (viewer side)
        for i, b in enumerate(script["beats"]):
            s, e = times[i]
            mo = (b.get("motion") or {}).get(who) or ("duet_%s@%s" % (b["duet"], who) if b.get("duet") else "idle")
            if b.get("give") == who and mo in ("idle", "talk"):
                mo = "offer"
            else:
                mo = held_motion(mo, beat_hold[i][who], who)
            seg = {"start": round(s, 3), "motion": mo}
            if b.get("speaker") == who and mo in ("talk", "hold_talk") and words:
                gb = gesture_beats([w for w in words if w.get("beat") == i], s)
                if gb:
                    seg["beats"] = gb                    # gesture strokes land on the words (motions.strokes)
            if mo in TOWARD and TOWARD[mo] != side:
                seg["mirror"] = True
            track.append(seg)
            if i in gives and gives[i][1] == who and not b.get("duet"):      # takes it: holds it for the rest of the beat
                m2 = held_motion("idle", gives[i][3], who)
                if mo in ("idle", "talk", "cheeks", "shy_smile"):
                    seg2 = {"start": gives[i][2], "motion": m2}
                    if m2 in TOWARD and TOWARD[m2] != side:
                        seg2["mirror"] = True
                    track.append(seg2)
            ex = (b.get("expr") or {}).get(who, "smile")
            if mo == "look_at_partner":
                ex = GAZE[who]
            expr.append({"start": round(s, 3), "expr": ex})
            if b.get("speaker") == who:
                speaking.append([round(s, 3), round(e, 3)])
                ws = [w for w in (words or []) if w.get("beat") == i]
                vis += visemes.track(ws, render["fps"])
        last = times[-1][1]
        track.append({"start": round(last, 3), "motion": script.get("end_motion", {}).get(who, "sway")})
        expr.append({"start": round(last, 3), "expr": "smile"})
        warp = [[round(times[i][0], 3), round(times[i][1], 3), float(b["slowmo"])]
                for i, b in enumerate(script["beats"]) if b.get("slowmo")]
        ch = {"who": who, "rig": rig, "rigs": rigs, "x": X[who], "y": 0.0, "track": track, "expr": expr,
              "speaking": speaking, "visemes": vis, "seed": 1.3 if who == "vidhi" else 0.4, "timewarp": warp}
        if hold_tl[who]:
            ch["hold"] = [[t0, ({"name": pr, **props[pr]} if pr else None)] for t0, pr in hold_tl[who]]
        chars.append(ch)

    inserts = setsdata.get("inserts", {})
    shots = []
    for i, b in enumerate(script["beats"]):
        key, kind = beat_sets[i]
        stj = read_json(os.path.join(REPO, plan_sets[key]["json"]))
        name = b.get("shot", "two_shot")
        focus = b.get("crowd_focus") or script.get("crowd", {}).get("focus", "natural")
        f0 = camera.FRAMES.get(name, camera.FRAMES["two_shot"])
        sh = {"name": name, "set": key, "look": look if kind == "casual" else eid,
              "fstop": round(f0["fstop"] * CROWD_FOCUS[focus], 3), "lens": f0["lens"],
              "start": round(times[i][0], 3), "end": round(times[i][1], 3), "crowd_focus": focus,
              "move": b.get("move", "slow_push"), "trans": b.get("trans", "cut")}
        if stj.get("couple", {}).get("seated"):
            sh["seated_dz"] = camera.SEATED_DZ
        if b.get("side"):
            sh["frame"] = {"side": float(b["side"])}
        if name == "insert":
            tgt = inserts.get(key, {}).get(b.get("insert", ""))
            if tgt is None:
                raise PlanError("beat %d insert %r: %s has inserts %s" % (i + 1, b.get("insert"), key, sorted(inserts.get(key, {}))))
            sh["frame"] = {"look": tgt["look"], "dist": tgt["dist"], "h": tgt["look"][2] + tgt.get("rise", 0.25), "lens": tgt["lens"]}
            sh["lens"] = tgt["lens"]
        if stj.get("couple", {}).get("hidden") and name != "insert":
            v = stj.get("view", {"look": [0, 6, 3.2], "dist": 10.0, "h": 2.0, "lens": 22.0})
            sh["frame"] = dict(v)
            sh["name"] = "set_view"
        cut = react_cut(i, b, times, words) if (b.get("react") and b.get("speaker") in OTHER and sh["name"] not in
                                                ("insert", "set_view") and not b.get("duet")) else None
        if cut:                                   # reaction shot: the listener's face sells the punchline
            fr = camera.FRAMES["close_" + OTHER[b["speaker"]]]
            sh["end"] = cut
            shots.append(sh)
            sh = {"name": "close_" + OTHER[b["speaker"]], "set": key, "look": sh["look"], "lens": fr["lens"],
                  "fstop": round(fr["fstop"] * CROWD_FOCUS[focus], 3), "start": cut, "end": round(times[i][1], 3),
                  "crowd_focus": focus, "move": "push_in", "trans": "cut", "react": True,
                  "react_who": OTHER[b["speaker"]], "react_expr": (b.get("expr") or {}).get(OTHER[b["speaker"]], "smile")}
            if stj.get("couple", {}).get("seated"):
                sh["seated_dz"] = camera.SEATED_DZ
        shots.append(sh)
    lk, lkind = beat_sets[-1]
    end = {"name": "wide", "set": lk, "look": look if lkind == "casual" else eid, "lens": camera.FRAMES["wide"]["lens"],
           "fstop": camera.FRAMES["wide"]["fstop"], "start": round(times[-1][1], 3), "end": seconds, "push": 0.03,
           "move": "pull_out", "trans": "flash"}
    if read_json(os.path.join(REPO, plan_sets[lk]["json"])).get("couple", {}).get("hidden"):
        end["set"], end["look"] = beat_sets[0][0], (look if beat_sets[0][1] == "casual" else eid)
    if read_json(os.path.join(REPO, plan_sets[end["set"]]["json"])).get("couple", {}).get("seated"):
        end["seated_dz"] = camera.SEATED_DZ
    shots.append(end)

    scr = screen_script or script.get("screen_script") or ("roman" if lang == "hi" else "latin")   # Hindi reels: Roman Hinglish on screen
    dev = lang == "hi" and scr == "devanagari"
    brand = load("brand")
    first_card = script["beats"][0].get("card")
    overlays = [] if first_card in ("hook", "question") else \
        [{"kind": "title", "start": 0.2, "end": min(3.0, times[0][1]), "text": script["title"]}]
    for i, b in enumerate(script["beats"]):
        k = b.get("card")
        st, en_ = round(times[i][0] + (0.05 if k == "hook" else 0.2), 3), round(times[i][1], 3)
        if k in ("hook", "question", "cta", "reveal"):
            overlays.append({"kind": k, "start": st, "end": en_, "text": b.get("card_text") or script["title"]})
        elif k not in (None, "none", "pitch"):
            raise PlanError("beat %d card %r: cards are hook / question / reveal / cta / pitch" % (i + 1, k))
        if captions and b.get("caption") and k != "pitch":          # the pitch: the end card shows it, no subtitle
            ct = caption_times(b["caption"], [w for w in (words or []) if w.get("beat") == i])
            for text, c0, c1, tt in caption_chunks(b["caption"], ct, times[i][0], times[i][1]):
                cap = {"kind": "caption", "start": c0, "end": c1, "text": text, "beat": i}
                if tt:
                    cap["times"] = tt                  # finish.py lights the word being spoken (word-by-word subtitle)
                overlays.append(cap)
    pi = next((i for i, b in enumerate(script["beats"]) if b.get("card") == "pitch"), None)
    bi = next((i for i, b in enumerate(script["beats"]) if b.get("button")), None)
    start = (times[pi][0] + 0.15) if pi is not None else (times[bi][0] + 0.3) if bi is not None else (times[-1][1] + 0.2)
    if script.get("ad", True):                    # owner, 14 Dec 2026: the DM ORDER card only on a reel with the ad
        overlays.append({"kind": "end_card", "start": round(start, 3), "end": seconds,
                         "lines": brand["end_card_hi" if dev else "end_card"], "style": brand.get("end_card_style", [])})

    crowd = script.get("crowd", {})
    for k, (key, kind) in enumerate(dict.fromkeys(beat_sets)):
        plan_sets[key]["people"] = crowd_people("C" if kind == "casual" else eid, plan_sets[key]["json"], seed + k,
                                                int(crowd.get("count", 12)))
    return {
        "video_id": script.get("video_id") or "%s-%s-%s" % (eid, ev["slug"], lang),
        "names": script.get("names"),             # this reel's names for the two of them (content.rename)
        "outfit": eid, "lang": lang, "screen_script": scr, "seconds": seconds, "bpm": ev["bpm"],
        "render": {k: render[k] for k in ("width", "height", "fps", "engine", "samples", "denoise")} | {"preview_samples": render["preview"]["samples"]},
        "location": location,
        "sets": plan_sets,
        "look": look,
        "characters": chars,
        "fx_cues": [{"start": round(times[i][0] + 0.05, 3), "kind": k} for i, b in enumerate(script["beats"]) for k in b.get("fx", [])]
        + [{"start": round(times[-1][1], 3), "kind": k} for k in script.get("end_fx", [])],
        "crowd": {"seed": seed, "focus": crowd.get("focus", "natural")},
        "shots": shots,
        "overlays": overlays,
        "audio": {"voice": voice, "music": music, "duck_db": render["music_duck_db"], "lufs": render["loudness_lufs"]},
        "fixed_timing": fixed,
        "beats": [[round(s, 3), round(e, 3)] for s, e in times],
        "wardrobe": {who: ev["outfits"][who]["locked"] for who in ("vidhi", "abhishek")},
        "wardrobe_casual": setsdata["looks"][look] if look else None,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("out")
    ap.add_argument("--words")
    ap.add_argument("--voice")
    ap.add_argument("--music")
    ap.add_argument("--screen-script", choices=["devanagari", "roman"])
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--fixed-timing", action="store_true", help="beats keep their script seconds (shared EN/HI picture)")
    a = ap.parse_args()
    script = read_json(a.script)
    words = read_json(a.words) if a.words else None
    plan = build(script, words, a.voice, a.music, a.screen_script, not a.no_captions, a.seed, a.fixed_timing)
    write_json(a.out, plan)
    print("plan %s: %.1f s, %d shots, %d crowd -> %s" % (plan["video_id"], plan["seconds"], len(plan["shots"]),
                                                        sum(len(v.get("people", [])) for v in plan["sets"].values()), a.out))


if __name__ == "__main__":
    main()
