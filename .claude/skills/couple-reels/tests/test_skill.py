"""Offline tests (no network, no Blender): python3 .claude/skills/couple-reels/tests/test_skill.py"""
import datetime
import json
import math
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import make_plan  # noqa: E402
import motions  # noqa: E402
import pose_to_motion  # noqa: E402
import validate  # noqa: E402
import visemes  # noqa: E402
from common import REPO, SKILL, load, read_json  # noqa: E402

EX = os.path.join(SKILL, "examples")
FAILS = []


def test(fn):
    try:
        fn()
        print("ok  ", fn.__name__)
    except Exception as e:                      # noqa: BLE001
        FAILS.append(fn.__name__)
        print("FAIL", fn.__name__, "-", repr(e))
    return fn


def script_rc(obj):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False)
    import io
    import contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = validate.check_script(f.name)
    return rc, buf.getvalue()


def hi():
    return read_json(os.path.join(EX, "shaadi.hi.script.json"))


@test
def looks_locked_and_no_wedding_data():
    looks = load("looks")
    for eid, ev in looks["looks"].items():
        assert not ({"date", "weekday", "venue", "display_en", "sub_events"} & set(ev)), eid
        for who, o in ev["outfits"].items():
            assert o["locked"] in o["options"], (eid, who)
    assert "venue" not in looks and load("brand")["page"].startswith("@")


@test
def examples_pass():
    for name in ("shaadi.hi.script.json", "bfgf.hi.script.json"):
        rc, out = script_rc(read_json(os.path.join(EX, name)))
        assert rc == 0, out


@test
def hindi_only():
    s = hi()
    s["lang"] = "en"
    rc, out = script_rc(s)
    assert rc == 2 and "Hindi/Hinglish only" in out, out


@test
def blocks_animals_all_scripts():
    for line, cap in (("घोड़ी पर दूल्हा", "Dulha aayega"), ("दूल्हा आएगा", "dulha ghodi pe aayega"),
                      ("दूल्हा आएगा", "The groom arrives on a horse"), ("दूल्हा आएगा", "A peacock dance")):
        s = hi()
        s["beats"][0]["line"], s["beats"][0]["caption"] = line, cap
        rc, out = script_rc(s)
        assert rc == 2 and "animals" in out, cap


@test
def no_false_animal_on_everyday_hindi():
    s = hi()
    s["beats"][0]["line"] = "शादी की तैयारी शुरू हो गई है।"
    s["beats"][0]["caption"] = "Shaadi ki taiyaari shuru ho gayi hai."
    rc, out = script_rc(s)
    assert "animals" not in out, out


@test
def blocks_outfit_mixing():
    s = hi()
    s["beats"][1]["caption"] = "Aaj uski sequined saree dekhna."
    rc, out = script_rc(s)
    assert rc == 2 and "never mix" in out, out
    s = hi()
    s["beats"][1]["outfit"] = {"vidhi": "gown"}
    rc, out = script_rc(s)
    assert rc == 2 and "LOCKED" in out, out


@test
def allows_own_outfit_words():
    s = hi()
    s["beats"][1]["caption"] = "Vintage lehenga aur classic suit. Best moves ready rakho."
    rc, out = script_rc(s)
    assert rc == 0, out


@test
def hindi_voice_devanagari_only():
    s = hi()
    s["beats"][1]["line"] = "अपने best dance moves तैयार रखिए 18 को।"
    rc, out = script_rc(s)
    assert rc == 2 and "Devanagari only" in out, out


@test
def screen_text_is_roman_hinglish():
    s = hi()
    s["beats"][1]["caption"] = "हर शादी में एक ही स्टेप।"
    rc, out = script_rc(s)
    assert rc == 2 and "Roman Hinglish" in out, out
    s = hi()
    del s["beats"][2]["caption"]
    rc, out = script_rc(s)
    assert rc == 2 and "subtitle" in out, out
    s = hi()
    s["beats"][1]["line"] = "विधि, हर शादी में एक ही स्टेप करते हैं।"
    rc, out = script_rc(s)
    assert rc == 2 and "does not show Vidhi" in out, out


@test
def wrong_name_spelling():
    s = hi()
    s["beats"][0]["caption"] = "Vidhee aur Abhisek ki request hai."
    rc, out = script_rc(s)
    assert rc == 2 and "spells" in out, out


@test
def length_window():
    s = hi()
    for b in s["beats"]:
        b["seconds"] = 7.0
    rc, out = script_rc(s)
    assert rc == 2 and "25-45" in out, out


@test
def plan_locks_wardrobe_per_event():
    for eid in ("E1", "E5"):
        s = hi()
        s["outfit"] = eid
        s["beats"][0]["set"] = load("sets")["look_sets"][eid][0]
        p = make_plan.build(s)
        for c in p["characters"]:
            assert c["rig"].endswith("/build/%s/rig.json" % eid), c["rig"]
        assert p["wardrobe"]["vidhi"] == load("looks")["looks"][eid]["outfits"]["vidhi"]["locked"]
        assert all("/crowd/%s/" % eid in x["file"] for st in p["sets"].values() for x in st.get("people", []))


@test
def casual_look_only_in_casual_sets():
    s = hi()
    s["look"] = "C1"
    s["beats"][0]["set"] = "restaurant"
    s["beats"][3]["set"] = "banquet_hall"
    p = make_plan.build(s)
    for sh in p["shots"]:
        kind = p["sets"][sh["set"]]["kind"]
        assert sh["look"] == ("C1" if kind == "casual" else "E3"), (sh["set"], sh["look"])
    s2 = hi()
    s2["beats"][0]["set"] = "cinema"
    try:
        make_plan.build(s2)
        raise AssertionError("casual set without a casual look must fail")
    except make_plan.PlanError:
        pass


@test
def plan_shows_roman_hinglish():
    p = make_plan.build(hi(), fixed=True)
    assert p["screen_script"] == "roman" and 25 <= p["seconds"] <= 45
    caps = [o for o in p["overlays"] if o["kind"] == "caption"]
    assert len(caps) == len(hi()["beats"]), len(caps)
    for o in p["overlays"]:
        txt = " ".join([o.get("text", "")] + o.get("lines", []) + o.get("wear", []) + o.get("avoid", []))
        assert not validate.DEV.search(txt), (o["kind"], txt)
    end = [o for o in p["overlays"] if o["kind"] == "end_card"][0]
    assert end["lines"] == load("brand")["end_card"], end


@test
def content_calendar_is_hindi_and_valid():
    import content
    day = datetime.date(2026, 12, 9)
    for k in content.ORDER:
        s = content.build(k, day, 1)
        assert s["lang"] == "hi" and all(b.get("caption") for b in s["beats"]), k
        rc, out = script_rc(s)
        assert rc == 0, (k, out)
    assert len(set(content.plan_day(day, 2))) == 2


@test
def seven_a_day_without_gaps_or_repeats():
    import content
    D = datetime.date
    O = content.ORDER
    assert content.plan_day(D(2026, 12, 4)) == O[0:2] and content.plan_day(D(2026, 12, 5)) == O[2:4]   # as before
    assert content.plan_day(D(2026, 12, 6)) == O[4:11] and content.plan_day(D(2026, 12, 7)) == O[11:18]
    seen, d = [], D(2026, 12, 4)
    while len(seen) < len(O):
        seen += [k for k in content.plan_day(d) if k not in content.OCCASION]   # festival episodes take their slots
        d += datetime.timedelta(days=1)
    assert seen[:len(O)] == O                      # every episode once, in order, before any repeat


@test
def workflows_render_at_six_and_post_seven_between_9_and_8():
    import re
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", ".github", "workflows")
    def ist(path):
        out = []
        for m, h in re.findall(r'cron: "(\d+) (\d+) \* \* \*"', open(os.path.join(root, path)).read()):
            t = (int(h) * 60 + int(m) + 330) % 1440
            out.append(t)
        return out
    assert ist("daily.yml") == [6 * 60 + 1]
    posts = ist("post.yml")
    assert len(posts) == 7 == len(set(posts)) and all(9 * 60 <= t <= 20 * 60 for t in posts), posts
    import content
    assert content.reels_on(datetime.date(2026, 12, 20)) == 7
    times = ["%02d:%02d" % divmod(t, 60) for t in sorted(posts)]
    assert all(x in content.POST_TIMES for x in times), times


@test
def gemini_audio_both_api_shapes():
    import base64 as b64
    import io
    import wave
    import numpy as np
    import voice_gemini as vg
    pcm = (np.sin(np.arange(2400) / 5.0) * 8000).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(pcm)
    new = {"steps": [{"type": "model_output", "content": [{"type": "audio", "data": b64.b64encode(buf.getvalue()).decode()}]}]}
    old = {"candidates": [{"content": {"parts": [{"inlineData": {"mimeType": "audio/L16;codec=pcm;rate=24000",
                                                                 "data": b64.b64encode(pcm).decode()}}]}}]}
    for ans in (new, old):
        a, sr = vg.decode(*vg.find_audio(ans))
        assert sr == 24000 and len(a) == 2400 and abs(float(a.max()) - 8000 / 32768) < 1e-3
    cfg = load("voices")["gemini"]
    st = vg.direction(cfg, "abhishek", "teasing", "quick")
    assert "man" in st and "teasing" in st and st.endswith("quick")
    assert cfg["voices"]["vidhi"] != cfg["voices"]["abhishek"]


@test
def instagram_post_guards():
    import post_instagram as pi
    mp4 = os.path.join(EX, "shaadi.hi.script.json")              # any file: nothing is sent in these checks
    try:
        pi.post(mp4, "x", "IGQtoken", "1", video_url=None)
        raise AssertionError("an Instagram-Login token without a public URL must fail")
    except pi.PostError as e:
        assert "video-url" in str(e)
    assert pi.post(mp4, "x", "EAAtoken", "1", dry=True) == {"dry_run": True}
    import content
    s = content.build("aunty_sawaal", datetime.date(2026, 12, 4), 1)
    cap = content.post_caption(s)
    assert cap.startswith("Har shaadi mein woh ek aunty") and "@FlatFrameDocs" in cap and len(cap) < 2200


@test
def partner_motion_mirrors_motion_not_art():
    s = hi()
    s["beats"][1].pop("duet", None)
    s["beats"][1]["motion"] = {"vidhi": "couple_sway", "abhishek": "couple_sway"}
    p = make_plan.build(s, fixed=True)
    pr = [c for c in p["characters"] if c["who"] == "vidhi"][0]
    seg = [x for x in pr["track"] if x["motion"] == "couple_sway"][0]
    assert seg.get("mirror") is True
    assert all(abs(motions.pose_at(pr["track"], t / 10)["flip"]) <= 1.0 for t in range(0, 290, 7))


@test
def motions_finite_and_mirror_involution():
    for name in motions.PROCEDURAL:
        for t in (0.0, 0.37, 1.9):
            p = motions.motion_pose(name, t, 120)
            r = motions.resolve(p)
            assert all(math.isfinite(v) for v in r.values()), name
            m2 = motions.mirror_pose(motions.mirror_pose(p))
            assert motions.resolve(m2) == r, name


@test
def resolve_symmetric():
    r = motions.resolve(motions.motion_pose("clap", 0.0, 120))
    assert abs(r["upper_arm_l"] + r["upper_arm_r"]) < 1e-6 and abs(r["forearm_l"] + r["forearm_r"]) < 1e-6


@test
def lipsync_closes_in_pauses():
    k = visemes.track([{"word": "Vidhi", "start": 0.1, "end": 0.6}, {"word": "अभिषेक", "start": 0.9, "end": 1.4}])
    assert ["X"] == [s for f, s in k if 16 <= f <= 20], k
    assert k[-1][1] == "X"


@test
def pose_to_motion_recovers_arm_raise():
    def frame(raise_deg):
        pts = [[0.5, 0.5, 1.0] for _ in range(33)]
        def put(i, x, y):
            pts[i] = [x, y, 1.0]
        put(7, 0.53, 0.12); put(8, 0.47, 0.12)
        put(11, 0.56, 0.22); put(12, 0.44, 0.22); put(23, 0.54, 0.5); put(24, 0.46, 0.5)
        put(25, 0.545, 0.7); put(26, 0.455, 0.7); put(27, 0.55, 0.9); put(28, 0.45, 0.9)
        a = math.radians(-90 + raise_deg)          # left arm in the person's own frame
        put(13, 0.56 + 0.12 * math.cos(a), 0.22 - 0.12 * math.sin(a)); put(15, 0.56 + 0.24 * math.cos(a), 0.22 - 0.24 * math.sin(a))
        put(14, 0.44, 0.34); put(16, 0.44, 0.46)
        return pts
    clip = pose_to_motion.convert({"width": 1, "height": 1, "fps": 30, "frames": [frame(d) for d in range(0, 181, 10)]})
    ups = [f["abs"]["arm_l"][0] for f in clip["frames"]]
    assert abs(ups[0] + 90) < 3 and ups[-1] > 60, ups
    assert abs(clip["frames"][0]["abs"]["arm_r"][0] + 90) < 3


@test
def preview_composes_on_assets():
    rig_path = os.path.join(REPO, "assets", "characters", "vidhi", "build", "E3", "rig.json")
    if not os.path.exists(rig_path):
        print("     (skipped: run tools/prep_assets.py first)")
        return
    import preview2d
    rig = read_json(rig_path)
    img = preview2d.compose(rig, motions.resolve(motions.motion_pose("namaste", 1.0, 120), motions.rest_angles(rig)),
                            preview2d.face_choice("happy"), ppm=200, size=(500, 500))
    assert img.getchannel("A").getbbox() is not None


@test
def every_set_renders_in_3d():
    import glob as _g
    import stage3d as _s
    for f in sorted(_g.glob(os.path.join(REPO, "assets", "sets", "*", "*.json"))):
        st = _s.Stage(f)
        assert st.s["planes"], f
        cam = _s.Cam.look((0.0, -3.5, 1.0), (0.0, 0.0, 0.9), 26.0, 54, 96)
        img, depth = st.render_background(cam, 3.5, 4.0)
        assert img.size == (54, 96) and img.getbbox(), f
        for sp in st.sprites():
            assert os.path.exists(os.path.join(REPO, sp["img"])), sp["img"]


@test
def retime_button_and_reaction_cut():
    """dead air is cut after the voice, punchlines cut to the listener, the end card rides on the button gag"""
    import numpy as np
    import content
    import retime
    s = content.build("sorry", datetime.date(2026, 12, 10), 2)
    assert s["beats"][-1].get("button") and s["beats"][-2].get("card") == "cta"
    assert any(b.get("react") for b in s["beats"])
    sr, words, t = 8000, [], 0.0
    for i, b in enumerate(s["beats"]):           # fake voice: every line is 60% of its generous beat
        words.append({"word": "x", "start": t + 0.15, "end": t + 0.15 + 0.6 * (b["seconds"] - 0.15), "beat": i})
        t += b["seconds"]
    audio = np.zeros((int(t * sr), 2))
    s2, w2, a2, before, after, _ = retime.retime(s, words, audio, sr)
    assert sum(after) < sum(before)
    for i, b in enumerate(s2["beats"]):          # a breath after each line; react beats keep room for the listener
        st = sum(after[:i])
        gap = st + after[i] - w2[i]["end"]
        assert gap >= 0.29 and (gap <= 1.1 or b.get("min_s") or b.get("react") or b.get("card") == "cta"), (i, gap)
    assert abs(len(a2) / sr - (sum(after) + make_plan.end_card_s(s2))) < 0.01
    p = make_plan.build(s2, w2, fixed=True)
    assert any(sh.get("react") for sh in p["shots"])
    for a_, b_ in zip(p["shots"], p["shots"][1:]):
        assert abs(a_["end"] - b_["start"]) < 1e-6
    end = [o for o in p["overlays"] if o["kind"] == "end_card"][0]
    assert end["start"] < sum(after) - after[-1] + 0.5 and 25 <= p["seconds"] <= 45


@test
def music_original_per_reel_and_timed():
    """every look / casual set has a mood; tracks are exact length, clean, different per reel, quiet on reaction shots"""
    import numpy as np
    import content
    import music
    looks = load("looks")["looks"]
    moods = load("music")["moods"]
    for e, lk in looks.items():
        assert lk["music_mood"] in moods, e
    for k in content.ORDER:
        assert music.mood_for(content.build(k, datetime.date(2026, 12, 10), 1)) in moods, k
    a, info = music.compose("carnival_fusion", 12.0, "t1", react=[(5.0, 6.5)], end_card=10.0)
    b, _ = music.compose("carnival_fusion", 12.0, "t2")
    assert a.shape == (12 * music.SR, 2) and np.isfinite(a).all() and np.abs(a).max() < 0.99
    assert info["end_hit"] >= 9.7 and not np.allclose(a[:music.SR], b[:music.SR])
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)))
    assert rms(a[int(5.3 * music.SR):int(6.2 * music.SR)]) < 0.7 * rms(a[int(3.0 * music.SR):int(4.5 * music.SR)])
    for m in moods:
        y, _ = music.compose(m, 6.0, "t-" + m)
        assert np.isfinite(y).all() and rms(y) > 0.05, m


def _fake_dialogue(beats, sr=24000, seed=3):
    """a stand-in for Gemini's two-voice take: buzzy 'syllables' at Vidhi's / Abhishek's pitch, pauses between turns"""
    import numpy as np
    rnd = np.random.default_rng(seed)
    out, ends, t = [np.zeros(int(0.3 * sr))], [], 0.3
    for b in beats:
        f0 = 235.0 if b["speaker"] == "vidhi" else 125.0
        syl = max(2, sum(1 for c in b["line"] if "\u0915" <= c <= "\u0939"))
        for k in range(syl):
            n = int(rnd.uniform(0.12, 0.2) * sr)
            tt = np.arange(n) / sr
            f = f0 * (1 + 0.06 * np.sin(2 * np.pi * 3 * tt + k))
            ph = 2 * np.pi * np.cumsum(f) / sr
            s = sum(np.sin(h * ph) / h for h in range(1, 8)) * np.hanning(n) * 0.3
            out.append(s)
            t += n / sr
            if "," in b["line"] and k == syl // 2:          # a comma: a pause inside the line
                out.append(np.zeros(int(0.3 * sr)))
                t += 0.3
        ends.append(t)
        gap = rnd.uniform(0.25, 0.55)
        out.append(np.zeros(int(gap * sr)))
        t += gap
    return np.concatenate(out).astype(np.float32), ends


@test
def gemini_one_request_per_reel():
    """conversation mode: ONE request for the whole scene, cut back into lines at the right pauses (pitch-checked)"""
    import base64 as b64
    import io
    import wave
    import numpy as np
    import content
    import voice_gemini as vg
    s = content.build("sorry", datetime.date(2026, 12, 10), 2)
    audio, ends = _fake_dialogue(s["beats"])
    bo = []
    segs = vg.split_turns(audio, 24000, s["beats"], bo)
    assert len(segs) == len(s["beats"])
    for i in range(len(ends) - 1):
        assert ends[i] - 0.05 <= bo[i + 1] <= ends[i] + 0.6, (i, ends[i], bo[i + 1])
    calls = []
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes((audio * 32767).astype("<i2").tobytes())
    ans = {"steps": [{"type": "model_output", "content": [{"type": "audio", "data": b64.b64encode(buf.getvalue()).decode()}]}]}
    real_post, real_key = vg.post, os.environ.get("GEMINI_API_KEY")
    vg.post = lambda url, body, tries=5: (calls.append((url, body)), ans)[1]
    os.environ["GEMINI_API_KEY"] = "test"
    try:
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "s.json")
            json.dump(s, open(sp, "w", encoding="utf-8"), ensure_ascii=False)
            cfg_cache = os.path.join(d, "cache")
            orig = vg.REPO
            vg.REPO = d                                       # cache in the temp dir, not out/cache
            try:
                rc = vg.main([sp, d])
            finally:
                vg.REPO = orig
            assert rc == 0 and len(calls) == 1, (rc, len(calls))
            body = calls[0][1]
            assert "Vidhi:" in body["input"] and "Abhishek:" in body["input"]
            words = json.load(open(os.path.join(d, "words.json"), encoding="utf-8"))
            assert {w["beat"] for w in words} == set(range(len(s["beats"])))
    finally:
        vg.post = real_post
        if real_key is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = real_key


@test
def episode_library_all_valid():
    """500 written episodes: parse, every word in the Hinglish lexicon, every scene passes validate.py"""
    import episodes
    eps, probs = episodes.check()
    assert len(eps) >= 500 and not probs, probs[:5]


@test
def festivals_seven_a_day_and_order_resumes():
    """Valentine's Week and the festival days keep 7 a day: their episodes in their slots, the order in the rest"""
    import content
    D = datetime.date
    val = [D(2027, 2, 7) + datetime.timedelta(days=k) for k in range(8)]
    assert set(val) <= set(content.SPECIAL)
    for d in val:
        assert len(content.SPECIAL[d]) == 7 and all(k.startswith(("val_", "fest_")) for _, k, _ in content.SPECIAL[d])
    assert content.plan_day(D(2027, 2, 7)) == [k for _, k, _ in content.SPECIAL[D(2027, 2, 7)]]
    assert content.day_start(D(2027, 2, 15)) - content.day_start(D(2027, 2, 6)) == 7     # Feb 7-14 take no regular reel
    for d in sorted(content.SPECIAL):
        p = content.plan_day(d)
        assert len(p) == 7 and len(set(p)) == 7, (d, p)
        n = len(content.SPECIAL[d])
        assert content.day_start(d + datetime.timedelta(days=1)) - content.day_start(d) == 7 - n, d   # paused, not skipped
    keys = [k for o in content.load("festivals")["occasions"] for k in o["episodes"]]
    assert len(keys) == len(set(keys)) and all(k in content.EPISODES for k in keys)
    assert not any(k.startswith(("val_", "fest_")) for k in content.ORDER)
    want = {D(2026, 12, 25): "fest_xmas_morning", D(2027, 1, 1): "fest_ny_selfie", D(2027, 1, 7): "fest_bday_dikshit_wish",
            D(2027, 1, 14): "fest_uttarayan_morning", D(2027, 1, 21): "fest_bday_creator_wish",
            D(2027, 1, 26): "fest_republic_morning", D(2027, 3, 10): "fest_eid_mubarak", D(2027, 3, 22): "fest_holi_morning",
            D(2027, 3, 26): "fest_good_friday"}
    for d, k in want.items():
        assert content.plan_day(d)[0] == k, (d, content.plan_day(d))       # the day opens with the greeting at 09:01
    s = content.build("val_rose_kickoff", D(2027, 2, 7), 1)
    cap = content.post_caption(s)
    assert cap.startswith("Happy Rose Day!") and "#RoseDay" in cap and cap.count("#CoupleGoals") == 1
    assert s["look"] in ("V1", "V2") and s["outfit"] == "E1"
    s = content.build("fest_republic_morning", D(2027, 1, 26), 1)
    assert s["look"] == "R1" and s.get("music_mood") == "patriotic" and script_rc(s)[0] == 0
    cap = content.post_caption(s)
    assert "Republic Day" in cap.splitlines()[0] and cap.count("#") <= 30
    cap = content.post_caption(content.build("fest_bday_creator_wish", D(2027, 1, 21), 1))
    assert cap.startswith("Happy Birthday Jinesh!") and "@outrichguy" in cap.splitlines()[0]
    assert "@dikshit_bagrecha" in content.post_caption(content.build("fest_bday_dikshit_party", D(2027, 1, 7), 6)).splitlines()[0]
    g = content.build("fest_good_friday", D(2027, 3, 26), 1)
    assert g.get("music_mood") == "reflective" and not any(b.get("react") for b in g["beats"])   # quiet day: no punchlines


@test
def content_folders_match_the_calendar():
    """a committed day folder is what daily.yml renders: it must hold exactly that day's plan (no stale 2-a-day folder)"""
    import content
    root = os.path.join(REPO, "content")
    for d in sorted(x for x in os.listdir(root) if x[:2] == "20"):
        day = datetime.date.fromisoformat(d)
        want = {"%02d_%s_%s" % (k, key, content.build(key, day, k)["outfit"]) for k, key in enumerate(content.plan_day(day), 1)}
        have = {f[:-15] for f in os.listdir(os.path.join(root, d)) if f.endswith(".hi.script.json")}
        caps = set(json.load(open(os.path.join(root, d, "captions.json"), encoding="utf-8")))
        assert have == want == caps, (d, sorted(have ^ want), "run: tools/content.py calendar %s %s --no-docs" % (d, d))


@test
def festival_looks_sets_and_props():
    """every festival look, set and prop exists, and every festival episode builds and validates on its own date"""
    import content
    sets, props = load("sets"), load("props")["props"]
    for lk in ("X1", "N1", "F1", "R1", "H1", "D1"):
        assert lk in sets["looks"], lk
        for who in ("vidhi", "abhishek"):
            assert os.path.exists(os.path.join(REPO, "assets", "characters", who, "outfits", lk, "torso.png")), (who, lk)
    for name in ("christmas_home", "kite_terrace", "holi_gali", "party_terrace", "eid_lane", "home"):
        assert os.path.exists(os.path.join(REPO, "assets", "sets", name, "F.json")), name
        assert name in sets["casual_sets"] and name in load("music")["casual"] and name in load("look")["sets"]
    for name in ("kite", "pichkari", "tiranga", "bday_cake", "eidi", "dhol", "gulal_plate", "candle"):
        assert name in props, name
    p = make_plan.build(content.build("fest_uttarayan_kaipoche", datetime.date(2027, 1, 14), 4), fixed=True)
    for c in p["characters"]:                     # a held kite stays up (lower, it sits over the face), facepalm too
        assert all(t["motion"] in ("idle", "hold_up", "fly_kite") or t["motion"].startswith("duet_") for t in c["track"]), c["track"]
    for o in content.load("festivals")["occasions"]:
        d = datetime.date.fromisoformat(o["date"])
        for k in o["episodes"]:
            rc, out = script_rc(content.build(k, d, 1))
            assert rc == 0, (k, out)


@test
def props_hold_give_and_valentine_sets():
    """a held prop carries over beats, "give" hands it over at 70 % of the beat, the giver offers it"""
    import content
    s = content.build("val_propose_rooftop", datetime.date(2027, 2, 8), 6)
    p = make_plan.build(s, fixed=True)
    ab = next(c for c in p["characters"] if c["who"] == "abhishek")
    vi = next(c for c in p["characters"] if c["who"] == "vidhi")
    assert [h[1]["name"] if h[1] else None for h in ab["hold"]] == ["ring_box", None], ab["hold"]
    assert vi["hold"][0][1]["name"] == "ring_box" and vi["hold"][0][0] == ab["hold"][1][0]
    assert any(t["motion"] == "offer" for t in ab["track"])
    props = load("props")["props"]
    for name, m in props.items():
        assert os.path.exists(os.path.join(REPO, m["img"])), name
    sets = load("sets")
    for name in ("rose_garden", "rooftop", "gift_shop", "valentine_cafe"):
        assert os.path.exists(os.path.join(REPO, "assets", "sets", name, "V.json")), name
        assert name in sets["casual_sets"] and name in load("music")["casual"] and name in load("look")["sets"]
    assert {"V1", "V2"} <= set(sets["looks"])
    for who in ("vidhi", "abhishek"):
        for lk in ("V1", "V2"):
            assert os.path.exists(os.path.join(REPO, "assets", "characters", who, "outfits", lk, "torso.png")), (who, lk)


# every move used while people TALK or LISTEN: the hands must stay in front of the body, every frame
CONVERSATION_MOVES = ("idle", "talk", "hold", "hold_talk", "think", "whisper", "facepalm", "shy_smile", "laugh_bounce",
                      "look_at_partner", "eat_popcorn", "phone", "smell", "cheeks", "hug_prop", "namaste", "bow",
                      "hand_heart", "sway", "salute", "drum")


@test
def hands_stay_in_front_of_the_body():
    """Dec 2026 (user): "the boy's hand goes left, it should go right" - the talk gesture pointed the forearm straight
    out sideways, so in every spoken line a hand flew off the body (and out of close-ups). Conversation moves must keep
    both hands inside the body's outline: shoulders + 10 cm below the neck, the (wide chibi) head + 6 cm above it."""
    import content
    import motions
    import preview2d
    assert content.S("vidhi", "a", "अ")["motion"] == {"vidhi": "talk", "abhishek": "idle"}      # the defaults are checked
    for who, look in (("abhishek", "V2"), ("vidhi", "V1"), ("abhishek", "C1"), ("vidhi", "E2")):
        rig = read_json(os.path.join(REPO, "assets", "characters", who, "build", look, "rig.json"))
        rest = motions.rest_angles(rig)
        hands = {p["name"]: p for p in rig["parts"] if p["name"] in ("hand_l", "hand_r")}
        head = next(p for p in rig["parts"] if p["name"] == "head")
        sh, neck = abs(rig["joints"]["shoulder_l"][0]), rig["joints"]["neck"][1]
        for name in CONVERSATION_MOVES:
            for k in range(45):
                pose = motions.resolve(motions.motion_pose(name, k * 0.1, 110, 0.4), rest)
                wb = preview2d.world_bones(rig, pose)
                for side, sign in (("l", 1), ("r", -1)):
                    hp = hands["hand_" + side]
                    bx, bz, ba = wb[hp["bone"]]
                    piv = rig["bones"][hp["bone"]]["pivot"]
                    ox, oz = preview2d.rot((hp["cx"] - piv[0], hp["cz"] - piv[1]), ba)
                    x, z = bx + ox, bz + oz
                    lim = head["w"] / 2 + 0.06 if z > neck - 0.05 else sh + 0.10
                    assert x * sign <= lim, "%s %s: %s's %s hand %.2f m out at %.1f s (limit %.2f)" % (
                        who, look, name, side, x * sign, k * 0.1, lim)


if __name__ == "__main__":
    print("%d failed" % len(FAILS) if FAILS else "all passed")
    sys.exit(1 if FAILS else 0)
