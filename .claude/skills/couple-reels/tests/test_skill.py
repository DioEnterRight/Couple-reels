"""Offline tests (no network, no Blender): python3 .claude/skills/couple-reels/tests/test_skill.py"""
import datetime
import json
import math
import re
import os
import sys
import tempfile
import time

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
    assert {o["beat"] for o in caps} == set(range(len(hi()["beats"]))), caps          # every line, in short pieces
    for i, bt in enumerate(hi()["beats"]):
        mine = [o for o in caps if o["beat"] == i]
        assert " ".join(o["text"] for o in mine) == bt["caption"], (i, mine)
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
    # owner, 8 Dec 2026: 9 Dec's 7 posted that evening (EARLY), then 10 a day - the order runs on after them
    assert content.plan_day(D(2026, 12, 8)) == O[18:25] and content.early_keys(D(2026, 12, 8)) == O[25:32]
    assert content.plan_day(D(2026, 12, 9)) == O[32:42] and content.plan_day(D(2026, 12, 10)) == O[42:52]
    seen, d = [], D(2026, 12, 4)
    while len(seen) < len(O):
        seen += [k for k in content.plan_day(d) if k not in content.OCCASION]   # festival episodes take their slots
        seen += content.early_keys(d)
        d += datetime.timedelta(days=1)
    assert seen[:len(O)] == O                      # every episode once, in order, before any repeat


@test
def workflows_tick_posts_and_renders():
    """owner, 8 Dec 2026 ("final fix", full freedom): post.yml is a stateless tick every 10 min + clock.yml wakes it on
    the dot at each slot; daily.yml only renders when asked (no crons, no chain to break)"""
    import re
    root = os.path.join(REPO, ".github", "workflows")
    wf = open(os.path.join(root, "post.yml")).read()
    assert '- cron: "*/10 * * * *"' in wf and "python3 $T/tick.py" in wf and "--dedupe" in wf
    assert 'concurrency: {group: "instagram-tick", cancel-in-progress: false}' in wf and "issues: write" in wf
    assert "postfail-$SLOT-" in wf and "RC -eq 3" in wf                           # counted failures; token = issue
    dw = open(os.path.join(root, "daily.yml")).read()
    assert "schedule:" not in dw and "kick:" not in dw and "run-name:" in dw and "inputs.date" in dw.split("run-name:")[1].split("\n")[0]
    assert "force:" in dw and "_voice_$E.json" in dw and "set -o pipefail" in dw and "timeout-minutes: 75" in dw
    assert '"(posted|broken)-${R:0:2}' in dw                                     # never re-renders a done reel
    clock = open(os.path.join(root, "clock.yml")).read()
    assert "/ 900 + 1) * 900" in clock and "post.yml/dispatches" in clock and "clock.yml/dispatches" in clock and "select(.id <" in clock
    assert "END=$(( $(date +%s) + 19200 ))" in clock                         # every 15 min + each slot, hops < 6 h
    times = "21:30 22:40 23:50 01:00"                     # owner, 14 Dec 2026: 4 a night, 9:30 PM - 1 AM
    wide = "21:30 22:05 22:40 23:15 23:50 00:25 01:00"    # a festival week with more reels (Valentine's Week: 7)
    assert 'POST_TIMES: "%s"' % times in open(os.path.join(root, "post.yml")).read()
    assert 'POST_TIMES: "%s"' % wide in open(os.path.join(root, "clock.yml")).read()   # the clock wakes for both
    import tick
    assert " ".join(tick.POST_TIMES) == times and " ".join(tick.WIDE_TIMES).startswith(wide)
    for f in os.listdir(root):                    # 7 Dec 2026: the kick died on HTTP 403 without this permission
        w = open(os.path.join(root, f)).read()
        if "workflow run" in w or "/dispatches" in w:
            assert re.search(r"^permissions:(\n  .*)*\n  actions: write", w, re.M), f + " starts workflows: needs actions: write"
    import content
    assert content.reels_on(datetime.date(2026, 12, 20)) == 4 and len(tick.POST_TIMES) == 4
    assert content.reels_on(datetime.date(2027, 2, 8)) == 7                                # Valentine's Week keeps its 7
    assert all(x in content.POST_TIMES for x in times.split()), times


@test
def captions_carry_five_hashtags_at_most():
    """owner, 7 Dec 2026: exactly 5 hashtags a post - 2 that fit the reel (3 on a festival) + viral reach tags, rotating;
    no fixed page tags, no #Hinglish; every planned caption obeys"""
    import glob
    import json
    import re
    import content
    import post_instagram as pi
    brand = content.load("brand")
    assert brand["hashtag_max"] == 5 and brand["hashtags_core"] == [] and len(brand["hashtags_viral"]) >= 6
    banned = {"#FlatFrameDocs", "#AbhishekVidhi", "#Hinglish"}
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "content")
    seen, sets = 0, {}
    for path in glob.glob(os.path.join(root, "20*", "captions.json")):
        day = os.path.basename(os.path.dirname(path))
        if day < "2026-12-08":                                           # days already posted keep what went out
            continue
        for name, cap in json.load(open(path, encoding="utf-8")).items():
            tags = re.findall(r"#\w+", cap)
            assert len(tags) == 5 and len(set(tags)) == 5 and not banned & set(tags), (path, name, tags)
            assert len(set(tags) & set(brand["hashtags_viral"])) >= 2, (path, name, tags)
            sets.setdefault(day, set()).add(tuple(tags))
            seen += 1
    assert seen > 0
    assert sum(len(v) > 1 for v in sets.values()) >= len(sets) * 0.9      # the day's reels do not all carry the same five
    V = brand["hashtags_viral"]
    # festival tags lead (3), the other 2 are viral; a place reel gets its place tag; a thin topic is filled from the general tags
    assert content.pick_tags(brand, ["#MerryChristmas", "#Christmas2026", "#ChristmasVibes"], ["#FestiveSeason"], []) == [
        "#MerryChristmas", "#Christmas2026", "#ChristmasVibes", V[0], V[1]]
    assert content.pick_tags(brand, [], ["#BfGfGoals", "#DateNight"], ["#BeachVibes", "#BeachDay"]) == [
        "#BfGfGoals", "#BeachVibes", V[0], V[1], V[2]]
    assert content.pick_tags(brand, [], [], []) == ["#CoupleComedy", "#DesiCouple", V[0], V[1], V[2]]
    assert content.pick_tags(brand, [], [], [], seed=1)[2:] == [V[1], V[2], V[3]]            # another run of the list
    assert "#CoupleGoals" not in content.pick_tags(brand, [], ["#CoupleGoals", "#ValentinesDay"], [], seed=4)[2:]   # no repeats
    # the post step trims a hand-edited caption to 5 and leaves a good one alone
    many = "Hook\n\n#a #b #c #d #e #f #g"
    assert pi.cap_hashtags(many) == "Hook\n\n#a #b #c #d #e" and pi.cap_hashtags("Hook\n\n#a #b") == "Hook\n\n#a #b"
    assert pi.cap_hashtags("no tags here") == "no tags here"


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
    assert "man" in st and "teasing" in st and "quick" in st and cfg["pace"] in st      # pace hint rides along
    assert cfg["voices"]["vidhi"] != cfg["voices"]["abhishek"]
    # owner, 7 Dec 2026: Vidhi = Leda, Abhishek = Puck, final - change only when the owner asks
    assert cfg["voices"]["vidhi"] == "Leda" and cfg["voices"]["abhishek"] == "Puck", cfg["voices"]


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
    # owner, 11 Dec 2026 ("captions are so dead"): the reel's own opening exchange, its question, a share / tag line,
    # the page; different on every reel
    lines = cap.split("\n")
    assert lines[0].startswith(("Him: \"", "Her: \"")) and lines[1].startswith(("Him: \"", "Her: \"")), cap
    assert lines[0][:3] != lines[1][:3] and "Comment karo" not in cap and "👇" in cap, cap
    assert any(x in cap for x in content.SHARE_LINES) and "@FlatFrameDocs" in cap and len(cap) < 2200, cap
    assert content.post_caption(content.build("aunty_sawaal", datetime.date(2026, 12, 5), 1)) != cap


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
            assert all(math.isfinite(v) for k, v in r.items() if k != "shape"), name
            assert set(r["shape"]) == {"l", "r"}, name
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
    """dead air is cut after the voice, punchlines cut to the listener, the button gag follows the CTA and the spoken
    order pitch closes the reel with the end card on it"""
    import numpy as np
    import content
    import retime
    s = content.build("sorry", datetime.date(2026, 12, 10), 2)
    assert s["beats"][-1].get("card") == "pitch" and s["beats"][-2].get("button") and s["beats"][-3].get("card") == "cta"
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
        assert gap >= retime.TAIL - 0.02 and (gap <= 1.1 or b.get("min_s") or b.get("react") or b.get("card") in ("cta", "pitch")), (i, gap)
    assert abs(len(a2) / sr - (sum(after) + make_plan.end_card_s(s2))) < 0.01
    p = make_plan.build(s2, w2, fixed=True)
    assert any(sh.get("react") for sh in p["shots"])
    for a_, b_ in zip(p["shots"], p["shots"][1:]):
        assert abs(a_["end"] - b_["start"]) < 1e-6
    end = [o for o in p["overlays"] if o["kind"] == "end_card"][0]
    assert abs(end["start"] - (sum(after) - after[-1] + 0.15)) < 0.01 and 25 <= p["seconds"] <= 50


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
    """conversation mode: ONE request for every line that starts with a change of speaker, cut back into lines at the
    pauses (each cut pitch-checked); a line that follows the SAME speaker is its own request (owner, 8 Dec 2026:
    "subtitles don't match with voice" - such a cut could only be guessed, and a wrong guess swapped lines)"""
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
    B = s["beats"]
    conv = [i for i, b in enumerate(B) if i == 0 or b["speaker"] != B[i - 1]["speaker"]]
    solo = [i for i in range(len(B)) if i not in conv]
    assert solo, "the test script needs two lines in a row by one speaker"

    def ans_for(a):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes((a * 32767).astype("<i2").tobytes())
        return {"steps": [{"type": "model_output", "content": [{"type": "audio", "data": b64.b64encode(buf.getvalue()).decode()}]}]}

    def fake_post(url, body, tries=5):
        calls.append((url, body))
        txt = json.dumps(body, ensure_ascii=False)
        if "speakers" in txt:
            return ans_for(_fake_dialogue([B[i] for i in conv])[0])
        i = next(i for i in solo if B[i]["line"] in txt)
        return ans_for(_fake_dialogue([B[i]], seed=20 + i)[0])
    real_post, real_key = vg.post, os.environ.get("GEMINI_API_KEY")
    vg.post = fake_post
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
            assert rc == 0 and len(calls) == 1 + len(solo), (rc, len(calls), solo)
            body = calls[0][1]
            items = body["input"][0]["content"]                 # 3.8 TTS: one text item per turn, speaker + mood in speech_metadata
            assert len(items) == len(conv) and {i["annotations"][0]["speaker"] for i in items} == {"Vidhi", "Abhishek"}
            assert all(i["annotations"][0]["type"] == "speech_metadata" and i["annotations"][0]["style"] for i in items)
            assert not any("Director" in i["text"] or "Vidhi:" in i["text"] or "Abhishek:" in i["text"] for i in items)   # read aloud otherwise
            assert body["generation_config"]["speech_config"]["speakers"][0]["voice"]
            words = json.load(open(os.path.join(d, "words.json"), encoding="utf-8"))
            assert {w["beat"] for w in words} == set(range(len(s["beats"])))
            # every word is timed inside real speech of the finished voice track - never inside a silence
            import soundfile as sf
            from voice_local import speech_runs
            va, vsr = sf.read(os.path.join(d, "voice.wav"))
            runs = speech_runs(va, vsr)
            for w in words:
                assert any(x - 0.06 <= w["start"] <= y + 0.02 for x, y in runs), (w, runs[:4])
    finally:
        vg.post = real_post
        if real_key is None:
            os.environ.pop("GEMINI_API_KEY", None)
        else:
            os.environ["GEMINI_API_KEY"] = real_key


@test
def gemini_repairs_suspect_lines_and_survives_a_retired_model():
    """owner, 8 Dec 2026: good Gemini audio is never thrown away - a line that sounds like the wrong speaker is re-voiced
    on its own (one more request), the rest of the take stays; a retired model moves on to the next one"""
    import base64 as b64
    import io
    import wave
    import numpy as np
    import content
    import voice_gemini as vg
    s = content.build("sorry", datetime.date(2026, 12, 10), 2)
    beats = [dict(b) for b in s["beats"]]
    swap = next(i for i, b in enumerate(beats) if b["speaker"] == "vidhi" and i > 0)
    fake = [dict(b, speaker=("abhishek" if i == swap else b["speaker"])) for i, b in enumerate(beats)]
    audio, _ = _fake_dialogue(fake)                         # Vidhi's line comes out in Abhishek's pitch
    issues = []
    vg.split_turns(audio, 24000, beats, issues=issues)
    assert swap in issues, (swap, issues)
    try:
        vg.split_turns(audio, 24000, beats)
        raise AssertionError("strict mode must still refuse the take")
    except vg.SplitError:
        pass

    def wav_b64(a):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(24000)
            w.writeframes((a * 32767).astype("<i2").tobytes())
        return {"steps": [{"type": "model_output", "content": [{"type": "audio", "data": b64.b64encode(buf.getvalue()).decode()}]}]}
    line, _ = _fake_dialogue([beats[swap]], seed=5)
    calls = []
    # the shared take holds only the lines that start with a change of speaker (the others are voiced on their own)
    conv = [i for i, b in enumerate(beats) if i == 0 or b["speaker"] != beats[i - 1]["speaker"]]
    conv_audio, _ = _fake_dialogue([fake[i] for i in conv])

    def fake_post(url, body, tries=5):
        calls.append(body.get("model") or url)
        if body.get("model") == "retired-tts" or "retired-tts" in url:
            raise vg.TTSError("HTTP 404: models/retired-tts is not found")
        return wav_b64(conv_audio if "speakers" in json.dumps(body) else line[int(0.2 * 24000):])
    real_post, real_key, real_load = vg.post, os.environ.get("GEMINI_API_KEY"), vg.load
    vg.post = fake_post
    os.environ["GEMINI_API_KEY"] = "test"
    try:
        for model, want in (("gemini-3.8-flash-tts", 2), ("retired-tts", 3)):
            def load(name, model=model):
                v = real_load(name)
                if name == "voices":
                    v = json.loads(json.dumps(v))
                    v["gemini"].update(model=model, per_line_fallback=True, model_fallbacks=["gemini-3.8-flash-tts"])
                return v
            vg.load = load
            calls.clear()
            with tempfile.TemporaryDirectory() as d:
                sp = os.path.join(d, "s.json")
                json.dump(s, open(sp, "w", encoding="utf-8"), ensure_ascii=False)
                orig = vg.REPO
                vg.REPO = d
                try:
                    rc = vg.main([sp, d])
                finally:
                    vg.REPO = orig
            assert rc == 0 and calls[-2:] == ["gemini-3.8-flash-tts"] * 2, (model, rc, calls)   # 1 take + 1 line on the live model
    finally:
        vg.post, vg.load = real_post, real_load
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
    """festival days: their episodes squeezed into the night's 4 slots in their order (greeting first), the regular
    order in the rest; a day with more festival episodes than 4 (Valentine's Week: 7) posts them all"""
    import content
    D = datetime.date
    val = [D(2027, 2, 7) + datetime.timedelta(days=k) for k in range(8)]
    assert set(val) <= set(content.SPECIAL)
    for d in val:
        assert len(content.SPECIAL[d]) == 7 and all(k.startswith(("val_", "fest_")) for _, k, _ in content.SPECIAL[d])
    assert content.plan_day(D(2027, 2, 7))[:7] == [k for _, k, _ in content.SPECIAL[D(2027, 2, 7)]]
    assert content.day_start(D(2027, 2, 15)) - content.day_start(D(2027, 2, 6)) == 4       # Feb 7-14: no regular reel
    for d in sorted(content.SPECIAL):
        p = content.plan_day(d)
        n = len(content.SPECIAL[d])
        assert len(p) == max(4, n) and len(set(p)) == len(p), (d, p)
        fest = [k for k in p if k in content.OCCASION]
        assert fest == [k for _, k, _ in sorted(content.SPECIAL[d])], (d, p)              # all of them, in their order
        assert content.day_start(d + datetime.timedelta(days=1)) - content.day_start(d) == max(0, 4 - n), d   # paused
    keys = [k for o in content.load("festivals")["occasions"] for k in o["episodes"]]
    assert len(keys) == len(set(keys)) and all(k in content.EPISODES for k in keys)
    assert not any(k.startswith(("val_", "fest_")) for k in content.ORDER)
    want = {D(2026, 12, 25): "fest_xmas_morning", D(2027, 1, 1): "fest_ny_selfie", D(2027, 1, 7): "fest_bday_dikshit_wish",
            D(2027, 1, 14): "fest_uttarayan_morning", D(2027, 1, 21): "fest_bday_creator_wish",
            D(2027, 1, 26): "fest_republic_morning", D(2027, 3, 10): "fest_eid_mubarak", D(2027, 3, 22): "fest_holi_morning",
            D(2027, 3, 26): "fest_good_friday"}
    for d, k in want.items():
        assert content.plan_day(d)[0] == k, (d, content.plan_day(d))       # the day opens with the greeting at 21:30
    s = content.build("val_rose_kickoff", D(2027, 2, 7), 1)
    cap = content.post_caption(s)
    assert cap.startswith("Happy Rose Day!") and "#RoseDay" in cap and cap.count("#") == 5
    assert s["look"] in ("V1", "V2") and s["outfit"] == "E1"
    s = content.build("fest_republic_morning", D(2027, 1, 26), 1)
    assert s["look"] == "R1" and s.get("music_mood") == "patriotic" and script_rc(s)[0] == 0
    cap = content.post_caption(s)
    assert "Republic Day" in cap.splitlines()[0] and cap.count("#") == 5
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
        free = next((t0 for t0, pr in c.get("hold", []) if pr is None), 1e9)      # the order pitch frees the hands
        assert all(t["motion"] in ("idle", "hold_up", "fly_kite") or t["motion"].startswith("duet_")
                   for t in c["track"] if t["start"] < free - 0.3), c["track"]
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
    both hands inside the body's outline: shoulders + 10 cm below the neck, the head + 6 cm above it."""
    import content
    import motions
    import preview2d
    assert content.S("vidhi", "a", "अ")["motion"] == {"vidhi": "talk", "abhishek": "idle"}      # the defaults are checked
    for who, look in (("abhishek", "V2"), ("vidhi", "V1"), ("abhishek", "C1"), ("vidhi", "E2")):
        rig = read_json(os.path.join(REPO, "assets", "characters", who, "build", look, "rig.json"))
        rest = motions.rest_angles(rig)
        parts = {p["name"]: p for p in rig["parts"]}
        head = parts["head"]
        sh, neck = abs(rig["joints"]["shoulder_l"][0]), rig["joints"]["neck"][1] + rig["pelvis_height_m"]   # world z is from the floor
        for name in CONVERSATION_MOVES:
            for k in range(45):
                pose = motions.resolve(motions.motion_pose(name, k * 0.1, 110, 0.4), rest)
                wb = preview2d.world_bones(rig, pose)
                shown = preview2d.hands_drawn(rig, pose)
                for side, sign in (("l", 1), ("r", -1)):
                    hp = parts[next(n for n in shown if n.startswith("hand_" + side))]
                    x, z, _, _, _ = preview2d.part_xform(rig, pose, wb, hp)
                    lim = head["w"] / 2 + 0.06 if z > neck - 0.05 else sh + 0.10
                    assert x * sign <= lim, "%s %s: %s's %s hand %.2f m out at %.1f s (limit %.2f)" % (
                        who, look, name, side, x * sign, k * 0.1, lim)



@test
def subtitles_follow_the_voice():
    """owner, 8 Dec 2026: "subtitles don't match with voice". Word times come from the take's own speech: a pause in
    the line (after a comma / danda / ?) is found in the audio and no word is timed inside it; a laugh before the
    words is skipped; the Roman subtitle's words follow the spoken phrases even when the word counts differ."""
    import numpy as np
    import make_plan
    from voice_local import align_words, speech_runs
    sr = 24000

    def say(n, f=200.0):
        t = np.arange(int(0.16 * sr)) / sr
        syl = np.concatenate([(np.sin(2 * np.pi * f * t) * np.hanning(len(t)) * 0.4), np.zeros(int(0.02 * sr))])
        return np.tile(syl, n).astype(np.float32)

    def sil(d):
        return np.zeros(int(d * sr), np.float32)
    line = "अभिषेक, सनस्क्रीन लगाया? धूप बहुत तेज़ है।"
    a = np.concatenate([sil(0.1), say(3), sil(0.25), say(6), sil(0.5), say(5), sil(0.15)])
    runs = speech_runs(a, sr)
    assert len(runs) == 3, runs
    ws = align_words(line, a, sr)
    assert [w["word"] for w in ws] == line.split()
    assert abs(ws[0]["start"] - runs[0][0]) < 0.03 and abs(ws[0]["end"] - runs[0][1]) < 0.03, ws[0]
    assert abs(ws[1]["start"] - runs[1][0]) < 0.03 and abs(ws[2]["end"] - runs[1][1]) < 0.03, ws[1:3]
    assert abs(ws[3]["start"] - runs[2][0]) < 0.03 and abs(ws[-1]["end"] - runs[2][1]) < 0.03, ws[3:]
    for w in ws:                                             # nothing starts in a silence
        assert any(x - 0.02 <= w["start"] < y for x, y in runs), w
    laugh = np.concatenate([sil(0.05), say(2, 320.0), sil(0.3), a])
    wl = align_words(line, laugh, sr, lead_sound=1.0)
    assert wl[0]["start"] > 0.6, wl[0]                       # the first word waits for the laugh to end
    # the Roman subtitle has other word counts ("lagaya?" is two words here): still phrase by phrase
    times = make_plan.caption_times("Abhishek, sunscreen laga liya? Dhoop bahut tez hai.", [dict(w) for w in ws])
    assert len(times) == 8
    assert times[0] == [ws[0]["start"], ws[0]["end"]]
    assert times[1][0] >= runs[1][0] - 0.01 and times[3][1] <= runs[1][1] + 0.01, times[1:4]
    assert times[4][0] >= runs[2][0] - 0.01, times[4]
    for a_, b_ in zip(times, times[1:]):
        assert a_[0] <= b_[0]


HAND_LOOKS = (("abhishek", "C1"), ("vidhi", "C2"), ("abhishek", "F1"), ("vidhi", "E3"))


@test
def hands_move_like_people():
    """Dec 2026 (user: "hands a very big issue ... this time hand issue must be stopped"). Researched rules, checked
    on every talk line and listening stretch: the talking hand comes FORWARD (foreshortened) with an open palm, it is
    never a forearm laid flat across the belly; strokes land just before the stressed words; the two hands never
    mirror each other (no twinning); a resting hand is relaxed (fingers curled), never the flat spread hand; lines
    differ (lead hand and stroke rhythm change per line)."""
    import motions
    import preview2d
    shapes = ("relax", "palm", "point", "fist", "aim")
    for who, look in HAND_LOOKS:
        rig = read_json(os.path.join(REPO, "assets", "characters", who, "build", look, "rig.json"))
        names = {p["name"] for p in rig["parts"]}
        for sd in "lr":
            for shp in shapes:
                assert "hand_%s_%s" % (sd, shp) in names, (who, look, sd, shp)
    leads = set()
    for line in range(24):
        seed = 0.4 + 1.37 * line * 2.9
        beats = [0.3, 0.9, 1.6, 2.4]
        for k in range(8, 30):
            t = k * 0.1
            p = motions.m_talk(t, 110, seed, beats)
            assert "palm" in p["shape"].values(), (line, t, p["shape"])
            for sd in "lr":
                up, fa = p["abs"]["arm_" + sd]
                flat_across = -205 < fa < -155 and p["fs_" + sd] > 0.75
                assert not flat_across, "line %d: %s forearm flat across the belly (%.0f, fs %.2f)" % (line, sd, fa, p["fs_" + sd])
                if p["shape"][sd] == "palm":
                    assert p["fs_" + sd] < 0.7, "a gesturing forearm must come forward (fs %.2f)" % p["fs_" + sd]
            l, r = p["abs"]["arm_l"], p["abs"]["arm_r"]
            twin = abs(l[0] - r[0]) + abs(l[1] - r[1]) + 100 * abs(p["fs_l"] - p["fs_r"])
            assert twin > 3 or p["shape"]["l"] != p["shape"]["r"], "twinned hands (line %d, %.1f s)" % (line, t)
        leads.add(next(sd for sd in "rl" if motions.m_talk(1.0, 110, seed, beats)["shape"][sd] == "palm"))
        for b in beats:                                                  # the stroke apex sits just before the word
            e_at, _ = motions.strokes(b - 0.08, seed, beats)
            e_late, _ = motions.strokes(b + 0.4, seed, beats)
            assert e_at > 0.55 and e_at > e_late, (line, b, e_at, e_late)
    assert leads == {"l", "r"}, "every line gestures with the same hand"
    idle = [motions.m_idle(1.0, 110, 0.37 + i * 1.37) for i in range(12)]
    assert all(set(p["shape"].values()) == {"relax"} for p in idle)       # resting hands are relaxed, never flat
    assert len({round(p["abs"]["arm_l"][1]) for p in idle} | {round(p["abs"]["arm_r"][1]) for p in idle}) > 2
    for sd in "lr":                                                         # idle arms hang soft, not across the body
        assert all(p["abs"]["arm_" + sd][1] > -140 for p in idle)



@test
def sound_design_events_and_mix():
    """sfx.py: whoosh on whip cuts, pop + ding on the hook card, the fx cues have sounds, the listener's reaction sits
    in a gap (never on a spoken word), quiet days get no stings / laughs, no animal sounds anywhere; the full mix
    (voice + sfx duck the music, room bed under) is a valid ffmpeg graph"""
    import shutil
    import subprocess
    import music
    import sfx
    cfg = load("sfx")
    bad = {"bird", "birds", "dog", "cat", "cow", "cricket", "crickets", "rooster", "chirp", "bark", "moo"}
    assert not bad & set(re.findall(r"[a-z_]+", json.dumps({k: v for k, v in cfg.items() if k != "_doc"}).lower())), \
        "animal sounds in data/sfx.json"
    plan = {"seconds": 12.0, "video_id": "t", "shots": [
        {"name": "two_shot", "start": 0.0, "end": 3.0, "set": "restaurant/C"},
        {"name": "close_vidhi", "start": 3.0, "end": 5.0, "set": "restaurant/C", "trans": "whip"},
        {"name": "close_abhishek", "start": 5.0, "end": 7.0, "set": "restaurant/C", "react": True,
         "react_who": "abhishek", "react_expr": "laugh"}],
        "overlays": [{"kind": "hook", "start": 0.0, "end": 2.5}, {"kind": "cta", "start": 8.0, "end": 10.0}],
        "fx_cues": [{"start": 1.0, "kind": "hearts"}, {"start": 2.0, "kind": "confetti"}], "characters": []}
    words = [{"start": 4.9, "end": 5.3, "beat": 2}, {"start": 7.2, "end": 7.6, "beat": 3}]
    ev = sfx.plan_events(plan, {}, words, cfg)
    names = [e[1] if isinstance(e[1], str) else e[1][0] for e in ev]
    for want in ("whoosh", "pop", "ding", "heart_pop", "popper", "voice"):
        assert want in names, (want, names)
    log, amb = sfx.render(plan, {}, words, cfg)
    react = [x for x in log if "abhishek" in x]
    assert react, log
    t = float(react[0].split()[0])
    assert not any(w["start"] - 0.06 < t + 0.2 and w["end"] + 0.06 > t for w in words), (t, words)
    quiet = sfx.plan_events(plan, {"music_mood": "reflective"}, words, cfg)
    assert not any(isinstance(e[1], tuple) or e[1] in ("popper", "boing", "scratch", "sad_trombone") for e in quiet)
    assert amb == "cafe"
    if shutil.which("ffmpeg"):
        with tempfile.TemporaryDirectory() as td:
            ins = []
            for k in ("voice", "music", "sfx", "amb"):
                f = os.path.join(td, k + ".wav")
                subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=440:d=3", f], check=True)
                ins += ["-i", f]
            g = music.mix_filter_full({"voice": 0, "music": 1, "sfx": 2, "amb": 3}, 3.0, -14)
            subprocess.run(["ffmpeg", "-v", "error"] + ins + ["-filter_complex", g, "-map", "[aout]", os.path.join(td, "o.wav")], check=True)


@test
def music_vocals_and_voice_tags():
    """the music has an original sung layer (choir 'ooh/aah' or 'ah' chops) and Gemini performs laughs / gasps / sighs
    (inline tags: <gasp> on 3.8, [gasp] on 3.1), at most 3 a reel, never on the CTA, none on quiet days"""
    import music
    import numpy as np
    import voice_gemini as vg
    for inst in ("choir_ooh", "choir_aah", "vox"):
        y = music.note(inst, 64, 1.0)
        assert np.isfinite(y).all() and np.abs(y).max() > 0.05, inst
    moods = load("music")["moods"]
    assert sum(1 for m in moods.values() if m.get("vocal")) >= 10
    a, info = music.compose("eid_soft", 8.0, "t")
    assert np.isfinite(a).all() and a.shape[0] > 0
    cfg = dict(load("voices")["gemini"])
    beats = [{"speaker": "vidhi", "line": "x", "expr": {"vidhi": "surprised"}},
             {"speaker": "abhishek", "line": "x", "expr": {"abhishek": "laugh"}},
             {"speaker": "vidhi", "line": "x", "expr": {"vidhi": "pout"}},
             {"speaker": "abhishek", "line": "x", "expr": {"abhishek": "surprised"}},
             {"speaker": "vidhi", "line": "x", "card": "cta", "expr": {"vidhi": "laugh"}}]
    tags = vg.inline_tags(cfg, beats)
    assert tags[:3] == ["<gasp>", "<chuckle>", "<sigh>"] and tags[3] == "" and tags[4] == "", tags
    assert vg.inline_tags(dict(cfg, model="gemini-3.1-flash-tts-preview"), beats)[0] == "[gasp]"
    assert vg.inline_tags(cfg, [dict(b, _quiet=True) for b in beats]) == [""] * 5


@test
def props_follow_the_script_and_new_places():
    """the prop director hands the speaker the thing they talk about (chai at the tapri, popcorn in the cinema), only
    where it belongs and only when the episode has no props of its own; generic restaurant talks play at the chai
    tapri or in the park; the new sets and props exist"""
    import content
    raw = [{"speaker": "vidhi", "rom": "Ek aur chai?"}, {"speaker": "abhishek", "rom": "Haan."}]
    assert content.auto_props(raw, "chai_tapri") == "chai_cup" and raw[0]["hold"] == {"vidhi": "chai_cup"}
    raw = [{"speaker": "vidhi", "rom": "Popcorn lo"}]
    assert content.auto_props(raw, "boutique") is None                  # popcorn only in the cinema
    raw = [{"speaker": "vidhi", "rom": "Ek aur chai?", "hold": {"vidhi": "rose"}}]
    assert content.auto_props(raw, "chai_tapri") is None                # its own props win
    sets = load("sets")
    for name in ("chai_tapri", "park"):
        assert os.path.exists(os.path.join(REPO, "assets", "sets", name, "C.json")), name
        assert name in sets["casual_sets"] and name in load("music")["casual"] and name in load("look")["sets"]
    props = load("props")["props"]
    for name in ("chai_cup", "popcorn_tub", "samosa_plate", "bill_folder", "mehendi_cone", "mic", "ice_cream"):
        assert os.path.exists(os.path.join(REPO, props[name]["img"])), name
    where = {content.build(k, datetime.date(2026, 12, 20), 1)["beats"][0].get("set") for k in content.ORDER}
    assert {"chai_tapri", "park", "restaurant"} <= where


WORLD_SETS = ("cricket_ground", "football_ground", "stadium_stands", "beach", "cruise_deck", "bus_stop", "road_trip",
              "mountain_trail", "glacier", "kitchen", "bedroom", "prayer_room", "office", "casino_lounge")
WORLD_PROPS = ("cricket_bat", "cricket_ball", "football", "foam_finger", "bike_helmet", "car_keys", "backpack", "trek_pole",
               "snowball", "coconut", "beach_ball", "mocktail", "chips_stack", "playing_cards", "camera", "map", "laptop",
               "coffee_mug", "office_file", "ladle", "food_thali", "aarti_thali", "modak_plate", "pillow", "alarm_clock")
WORLD_MOVES = ("bat_swing", "bowl", "kick_ball", "fan_cheer", "type_laptop", "stir_cook", "taste", "aarti", "pray",
               "yawn_stretch", "phone_call", "selfie", "shiver", "throw_snowball", "hike", "steer", "ride_bike",
               "shuffle_cards", "check_watch", "wipe_sweat", "point_far", "shield_eyes", "rub_hands", "sip", "eat_bite",
               "sleepy_nod", "pillow_fight", "cheer_jump")


@test
def wide_world_pack():
    """Dec 2026 (user: "add sports, cricket, football, cruise, casino, beach, bus, car, sports bike, trekking, mountains,
    glaciers, kitchen, bedroom, office, hall, phone, food, plate, Lord Ganesha idol and prayer room..."): every new place
    is built, graded, scored and has its room sound; the four new looks exist; every new prop has art (the bat, ladle and
    pole turn with the hand); every new person moment is a real move with hand shapes; the episodes use every place, stay
    generic (no league, brand or real place), keep game night to play chips, and join the order from WORLD_FROM - one
    after every two planned reels, the days before untouched"""
    import animatic
    import content
    import episodes
    import make_plan
    import motions
    sets, music, look, sfx = load("sets"), load("music"), load("look"), load("sfx")
    for name in WORLD_SETS:
        assert os.path.exists(os.path.join(REPO, "assets", "sets", name, "C.json")), name
        assert name in sets["casual_sets"] and name + "/C" in sets["inserts"], name
        assert name in music["casual"] and name in look["sets"] and name in sfx["ambience"], name
    for lk in ("W1", "B1", "O1", "S1"):
        assert lk in sets["looks"], lk
        for who in ("vidhi", "abhishek"):
            assert os.path.exists(os.path.join(REPO, "assets", "characters", who, "outfits", lk, "torso.png")), (who, lk)
    props = load("props")["props"]
    for name in WORLD_PROPS:
        assert os.path.exists(os.path.join(REPO, props[name]["img"])), name
    assert all(props[n].get("rotate") for n in ("cricket_bat", "ladle", "trek_pole"))
    rig = read_json(os.path.join(REPO, "assets", "characters", "abhishek", "build", "C1", "rig.json"))
    rest = motions.rest_angles(rig)
    up = motions.resolve(motions.motion_pose("bat_swing", 0.75, 110, 0.0), rest)        # the backlift: bat raised
    lay = animatic.compose_at(rig, up, animatic.face_choice("happy"), 300, 600, 800, 300, 780, (props["cricket_bat"], "l"))
    bare = animatic.compose_at(rig, up, animatic.face_choice("happy"), 300, 600, 800, 300, 780)
    assert lay.getbbox()[1] < bare.getbbox()[1] - 20, "the raised bat should rise above the head"
    for mv in WORLD_MOVES:
        assert mv in motions.PROCEDURAL and mv in motions.SHAPE_OF, mv
    for mv in ("bat_swing", "stir_cook", "aarti", "sip", "phone_call", "throw_snowball", "hike", "shuffle_cards"):
        assert make_plan.TOWARD.get(mv) == +1, mv                     # the prop hand is the inner hand for both
    world = [e for e in episodes.load_all() if e["key"].startswith(content.WORLD_PREFIX)]
    assert len(world) >= 70, len(world)
    used = {e["where"] for e in world}
    assert set(WORLD_SETS) <= used and "home" in used, set(WORLD_SETS) - used
    bad = {"ipl", "maggi", "youtube", "titanic", "goa", "manali", "ladakh", "shimla", "himalaya", "bet", "jua", "satta",
           "casino"}
    for e in world:
        words = set(re.findall(r"[a-z]+", " ".join(ln["text"] for ln in e["lines"]).lower()))
        assert not bad & words, (e["key"], bad & words)
    game = [e for e in world if e["where"] == "casino_lounge"]
    assert any("khel ke chips" in " ".join(ln["text"] for ln in e["lines"]).lower() for e in game)
    days = [content.WORLD_FROM - datetime.timedelta(days=k) for k in (1, 2)]
    assert not any(k.startswith(content.WORLD_PREFIX) for d in days for k in content.plan_day(d))
    first = content.plan_day(content.WORLD_FROM)
    assert any(k.startswith(content.WORLD_PREFIX) for k in first), first
    idx = [content.ORDER_INDEX[e["key"]] for e in world]
    gaps = sorted(b - a for a, b in zip(sorted(idx), sorted(idx)[1:]))
    assert gaps[0] == gaps[-1] == content.WORLD_EVERY + 1, gaps[:3]
    cap = content.post_caption(content.build("world_cricket_first_ball", content.WORLD_FROM, 3))
    assert "#Cricket" in cap and "#IPL" not in cap
    for e in world:                                   # in front of the murti: folded hands, no hearts, hug or bounce
        if e["where"] != "prayer_room":
            continue
        sc = content.build(e["key"], content.WORLD_FROM, 1)
        assert sc["end_motion"] == {"vidhi": "namaste", "abhishek": "namaste"} and sc["music_mood"] == "devotional"
        for b in sc["beats"]:
            assert not b.get("duet") and "hearts" not in (b.get("fx") or []) and b.get("trans") != "whip", e["key"]
            assert not set((b.get("motion") or {}).values()) & set(content.LOUD_MOVES), e["key"]


@test
def new_names_in_every_reel():
    """owner, 15 Dec 2026: "don't just use Abhishek and Vidhi - keep using random names in every video". Same two
    characters (faces, voices, looks); from 15 Dec every reel calls them by its own pair of names - dialogue, voice,
    subtitles, title, caption, cover - and the validator refuses a reel that still says Abhishek / Vidhi"""
    import content
    import re as _re
    D = content.NAMES_FROM
    assert D == datetime.date(2026, 12, 15) and content.names_for(D - datetime.timedelta(days=1), 1) is None
    pairs = [content.names_for(D + datetime.timedelta(days=d), k) for d in range(14) for k in range(1, 8)]
    assert len({(a[0], b[0]) for a, b in pairs}) == len(pairs)                   # two weeks: never the same couple
    for d in range(30):                                                         # nobody twice in one night
        night = [content.names_for(D + datetime.timedelta(days=d), k) for k in range(1, 5)]
        assert len({a[0] for a, _ in night}) == 4 and len({b[0] for _, b in night}) == 4, night
    every = [n for n, _ in content.HIS_NAMES + content.HER_NAMES]
    assert not {"Abhishek", "Vidhi", "Jinesh", "Dikshit", "Ram", "Sita", "Radha", "Krishna", "Shiva", "Parvati"} & set(every)
    assert all(re.fullmatch(r"[A-Z][a-z]+", n) for n in every) and all(validate.DEV.search(dv) for _, dv in content.HIS_NAMES + content.HER_NAMES)
    assert not any(p in content.NO_PAIRS for p in ((a[0], b[0]) for a, b in pairs))
    seen = set()
    d = D
    for _ in range(21):
        for k, key in enumerate(content.plan_day(d), 1):
            s = content.build(key, d, k)
            him, her = s["names"]["abhishek"], s["names"]["vidhi"]
            assert him[0] != her[0] and him[0] in [n for n, _ in content.HIS_NAMES] and her[0] in [n for n, _ in content.HER_NAMES]
            txt = " ".join([s["title"]] + [b.get(x, "") for b in s["beats"] for x in ("line", "caption", "card_text")])
            assert not _re.search(r"\bAbhishek\b|\bVidhi\b|अभिषेक|विधि", txt), (d, key)
            assert "Abhishek" not in content.post_caption(s) and "Vidhi" not in content.post_caption(s)
            for b in s["beats"]:                      # the voice says the name the subtitle shows
                for rom, dev in (him, her):
                    assert (dev in b.get("line", "")) == (rom in b.get("caption", "")), (key, b["line"], b["caption"])
            assert script_rc(s)[0] == 0, (key, script_rc(s)[1])
            seen.add(him[0])
        d += datetime.timedelta(days=1)
    assert len(seen) >= 20                                                      # really random, not two or three names
    old = content.build("talk_phone_wallpaper", datetime.date(2026, 12, 14), 1)
    assert "names" not in old and "Vidhi" in old["beats"][0]["caption"]          # before 15 Dec: as they were
    s = content.build("talk_phone_wallpaper", D, 1)
    s["beats"][0]["caption"] += " Vidhi."
    assert script_rc(s)[0] != 0                                                  # a leftover old name is refused
    s = content.build("sangeet_wrong_name", D, 1)                               # "Komal. Komal. Komal." - every one
    assert "विधि" not in json.dumps(s, ensure_ascii=False) and s["names"]["vidhi"][1] in s["beats"][0]["line"]
    for k in range(1, 8):                             # it talks about Neha and Pooja: she is never called either
        s = content.build("sangeet_wrong_name", D + datetime.timedelta(days=k), k)
        assert s["names"]["vidhi"][0] not in ("Neha", "Pooja") and s["names"]["abhishek"][0] not in ("Neha", "Pooja")


@test
def characters_match_the_owners_sheet():
    """owner, 26 Dec 2026: "replicate same to same characters in my attached image". The C1 rigs, standing in the sheet's
    pose, laid over art/toon/reference/couple.png: nearly every pixel agrees; every face part exists for both; a hand
    sent to the mouth lands on the mouth of either body"""
    import numpy as np
    from PIL import Image
    import motions
    import preview2d
    ref = Image.open(os.path.join(REPO, "art", "toon", "reference", "couple.png")).convert("RGBA")
    chars = load("characters")["parts"]["face_slots"]
    for who, cx, box, limit in (("abhishek", 274.0, (60, 15, 490, 1510), 0.12), ("vidhi", 760.0, (580, 150, 940, 1510), 0.12)):
        rig = read_json(os.path.join(REPO, "assets", "characters", who, "build", "C1", "rig.json"))
        for slot, names in chars.items():
            assert set(names) <= set(rig["face"][slot]), (who, slot)
        px = (1503.5 - (23 if who == "abhishek" else 158)) / rig["height_m"]           # sheet pixels per metre
        im = Image.new("RGBA", ref.size, (255, 255, 255, 255))
        for p in rig["parts"]:
            n = p["name"]
            if (p["slot"] and n not in ("eyes_open", "brows_neutral", "mouth_smile")) or (n.startswith("hand_") and not n.endswith("_relax")) or n == "blush":
                continue
            a = Image.open(os.path.join(REPO, "assets", "characters", who, "build", "C1", p["file"])).convert("RGBA")
            a = a.resize((max(1, round(p["w"] * px)), max(1, round(p["h"] * px))), Image.HAMMING)
            im.alpha_composite(a, (round(cx + p["cx"] * px - a.width / 2), round(1503.5 - (p["cz"] + rig["pelvis_height_m"]) * px - a.height / 2)))
        base = Image.new("RGBA", ref.size, (255, 255, 255, 255))
        base.alpha_composite(ref)
        x = np.asarray(base.convert("RGB").crop(box).resize((box[2] // 4, 360), Image.BOX), int)
        y = np.asarray(im.convert("RGB").crop(box).resize((box[2] // 4, 360), Image.BOX), int)
        off = float((np.abs(x - y).sum(2) > 110).mean())
        assert off < limit, "%s differs from the sheet in %.1f %% of the picture" % (who, 100 * off)
        rest = motions.rest_angles(rig)
        up, fo = motions.reach("mouth", "up")
        pose = motions.zero()
        pose["abs"] = {"arm_r": [up, fo]}
        pose = motions.resolve(pose, rest)
        wb = preview2d.world_bones(rig, pose)
        hand = next(p for p in rig["parts"] if p["name"] == "hand_r_relax")
        hx, hz = preview2d.part_xform(rig, pose, wb, hand)[:2]
        m = next(p for p in rig["parts"] if p["name"] == "mouth_smile")
        assert math.hypot(hx - m["cx"], hz - rig["pelvis_height_m"] - m["cz"]) < 0.06, (who, hx, hz, m["cx"], m["cz"])


@test
def screen_template_everything_has_a_space():
    """owner, 15 Dec 2026 (a reel: "everything has a space on screen" - watch this and implement): Instagram covers the
    top 11 %, the bottom 17 % and the side 14 % with its buttons, so nothing that matters goes there; the eyes sit on
    the upper-third line; the subtitle shows 1-3 words at a time in the middle band right under the faces; text cards
    go in the box above the heads (12-21 %) or the box under the subtitle (60-77 %)"""
    import camera
    import content
    import finish
    import stage3d
    r = load("render")
    assert r["safe_zone"]["x"] == [0.14, 0.86] and r["safe_zone"]["y"] == [0.11, 0.83]
    tp = r["template"]
    assert tp["eyes"] == 0.34 and tp["subtitle_top"] == 0.52 and tp["text_high"] == [0.12, 0.21] and tp["text_low"] == [0.6, 0.77]

    def eyes(name, t, seated=False):
        sh = {"name": name, "start": 0.0, "end": 3.0, "move": "slow_push"}
        if seated:
            sh["seated_dz"] = camera.SEATED_DZ
        rg = camera.rig_at(sh, t)
        cam = stage3d.Cam.look(rg["pos"], rg["look"], rg["lens"], 1080, 1920)
        out = {}
        for w, (x, z) in camera.EYES.items():
            u, v, _ = cam.project((x, 0.0, z - (camera.SEATED_DZ if seated else 0.0)))
            if 0 <= u <= 1080:                                    # a face out of the picture does not count
                out[w] = v / 1920
        return out
    for seated in (False, True):
        for t in (0.0, 3.0):
            for who in ("vidhi", "abhishek"):                     # a close-up: that face's eyes on the third line
                assert 0.31 <= eyes("close_" + who, t, seated)[who] <= 0.36, (who, seated, t)
            for name in ("two_shot", "medium", "fg_frame"):       # both faces up top, eyes around the third line
                e = eyes(name, t, seated)
                assert all(0.24 <= v <= 0.42 for v in e.values()), (name, seated, e)
            for name in camera.FRAMES:                           # no face ever sits in the subtitle band
                if name == "insert" or (seated and name not in camera.SEATED):
                    continue
                e = eyes(name, t, seated)
                assert all(not (0.47 <= v <= 0.62) for v in e.values()), (name, seated, e)
    for seated in (False, True):                                  # a push / zoom keeps both faces off the side strips
        for name in ("two_shot", "medium", "fg_frame", "low_hero", "high_angle"):   # and the eyes near the third line
            for mv in ("crash_zoom", "push_in", "pull_out", "slow_push", "orbit"):
                sh = {"name": name, "start": 0.0, "end": 3.0, "move": mv}
                if seated:
                    sh["seated_dz"] = camera.SEATED_DZ
                for t in (0.0, 1.5, 3.0):
                    rg = camera.rig_at(sh, t)
                    cam = stage3d.Cam.look(rg["pos"], rg["look"], rg["lens"], 1080, 1920)
                    for x, z in camera.EYES.values():
                        u, v, _ = cam.project((x, 0.0, z - (camera.SEATED_DZ if seated else 0.0)))
                        assert 0.18 <= u / 1080 <= 0.82 and 0.22 <= v / 1920 <= 0.45, (name, mv, seated, t, u / 1080, v / 1920)
    plan = {"lang": "hi", "screen_script": "roman"}

    def box(o):
        b = finish.draw_overlay(plan, o, 1080, 1920).getchannel("A").getbbox()
        return b[0] / 1080, b[1] / 1920, b[2] / 1080, b[3] / 1920
    D = datetime.date(2026, 12, 20)
    for k, key in enumerate(content.plan_day(D), 1):
        s = content.build(key, D, k)
        for b in s["beats"]:
            for text, c0, c1, _ in make_plan.caption_chunks(b.get("caption", ""), None, 0.0, b["seconds"]):
                x0, y0, x1, y1 = box({"kind": "caption", "text": text})
                assert 0.49 <= y0 and y1 <= 0.60 and 0.14 <= x0 and x1 <= 0.86, (text, y0, y1)   # one line, the band
                assert len(text.split()) <= 6 and c1 - c0 >= 0.2, text
    ws = [[0.2 + 0.31 * i, 0.45 + 0.31 * i] for i in range(9)]
    ch = make_plan.caption_chunks("Abhishek, aaj main umpire hoon. Mera faisla final.", ws[:8], 0.0, 3.2)
    assert [c[0] for c in ch] == ["Abhishek,", "aaj main", "umpire hoon.", "Mera faisla final."], ch
    assert ch[0][1] == 0.0 and ch[-1][2] == 3.2 and all(a[2] == b[1] for a, b in zip(ch, ch[1:]))
    assert ch[2][3] == ws[3:5]                                    # each piece keeps its own word times
    for t in ("Comment: aunty ka sawaal?", "Tumhari shaadi wali aunty ka favourite sawaal? Comment karo!"):
        x0, y0, x1, y1 = box({"kind": "cta", "text": t})
        assert 0.58 <= y0 and y1 <= 0.775 and 0.14 <= x0 and x1 <= 0.86, (t, y0, y1)
    br = load("brand")
    x0, y0, x1, y1 = box({"kind": "end_card", "lines": br["end_card"], "style": br["end_card_style"]})
    assert 0.52 <= y0 and y1 <= 0.775 and 0.135 <= x0 and x1 <= 0.865, (x0, y0, x1, y1)
    x0, y0, x1, y1 = box({"kind": "reveal", "text": "Shaadi ki date fix!"})
    assert 0.11 <= y0 and y1 <= 0.22, (y0, y1)


@test
def order_pitch_closes_one_reel_in_four():
    """owner, 14 Dec 2026: the "DM ORDER" ad was on every reel - people swipe away and don't follow a page of ads. From
    15 Dec it closes 1 reel in 4 (the night's 4th, 01:00); the other 3 end on their own last line: no pitch, no card,
    a 1 s breath, a follow line (never "ORDER") in the caption.
    The ad (Dec 2026, owner): one of them SAYS the order pitch to the viewer (pointing at the lens,
    hands free) while the card shows "Apni shaadi ki aisi video chahiye? / Aapke naam ke saath! / DM "ORDER"
    @FlatFrameDocs / Custom videos for your wedding or with your names" at the bottom (faces free, no subtitle on it);
    quiet days and the mandir get the soft line with folded hands; the voice is Devanagari, the card Roman"""
    import content
    import finish
    brand = load("brand")
    assert brand["end_card"] == ["Apni shaadi ki aisi video chahiye?", "Aapke naam ke saath!", 'DM "ORDER" @FlatFrameDocs',
                                 "Custom videos for your wedding or with your names"]
    speakers = set()
    for key, day in (("sorry", datetime.date(2026, 12, 10)), ("world_cricket_first_ball", content.WORLD_FROM),
                     ("val_rose_kickoff", datetime.date(2027, 2, 7)), ("fest_good_friday", datetime.date(2027, 3, 26))):
        if key not in content.EPISODES:
            continue
        s = content.build(key, day, 4)
        last = s["beats"][-1]
        assert s["ad"] and last["card"] == "pitch" and sum(b.get("card") == "pitch" for b in s["beats"]) == 1, key
        assert 'DM "ORDER"' in content.post_caption(s), key                # the ad reel's caption carries the order line
        assert not validate.LATIN.search(last["line"]) and "DM" in last["caption"], last
        assert last["hold"] == {"vidhi": None, "abhishek": None}
        speakers.add(last["speaker"])
        assert script_rc(s)[0] == 0, (key, script_rc(s)[1])
        p = make_plan.build(s, fixed=True)
        end = [o for o in p["overlays"] if o["kind"] == "end_card"][0]
        caps = [o for o in p["overlays"] if o["kind"] == "caption"]
        assert end["lines"] == brand["end_card"] and end["style"] and caps[-1]["end"] <= end["start"], key
        assert p["seconds"] - end["start"] > 2.5, key                   # the card stays up through the pitch
    gentle = content.build("world_mandir_aarti", content.WORLD_FROM, 4)["beats"][-1]
    assert set(gentle["motion"].values()) == {"namaste"} and "shaadi" not in gentle["caption"].lower()
    lines = [x["rom"] for x in brand["pitch"]["lines"]]
    assert all("DM" in x for x in lines) and {x["who"] for x in brand["pitch"]["lines"]} == {"vidhi", "abhishek"}
    keys = [k for k in content.ORDER[:60]]
    who = {content.build(k, datetime.date(2026, 12, 20), 4)["beats"][-1]["speaker"] for k in keys}
    assert who == {"vidhi", "abhishek"}                                 # both say it, reel by reel
    for k in range(1, 4):                                               # the other 3: no ad anywhere
        D = datetime.date(2026, 12, 20)
        s = content.build(content.plan_day(D)[k - 1], D, k)
        assert s["ad"] is False and not any(b.get("card") == "pitch" for b in s["beats"]), k
        assert s["beats"][-1].get("card") == "cta" or s["beats"][-1].get("button"), k     # ends on its own question / gag
        assert script_rc(s)[0] == 0, (k, script_rc(s)[1])
        p = make_plan.build(s, fixed=True)
        assert not [o for o in p["overlays"] if o["kind"] == "end_card"] and 25 <= p["seconds"] <= 45, k
        assert make_plan.end_card_s(s) in (make_plan.END_TAIL_S, make_plan.END_CARD_BUTTON_S)
        cap = content.post_caption(s)
        assert "ORDER" not in cap and "DM" not in cap and "Follow @FlatFrameDocs" in cap, cap
    d = content.AD_FROM                                                 # 1 in 4, every night, festival nights too
    for _ in range(120):
        n = len(content.plan_day(d))
        assert [k for k in range(1, n + 1) if content.has_ad(d, k)] == list(range(4, n + 1, 4)), d
        d += datetime.timedelta(days=1)
    assert all(content.has_ad(datetime.date(2026, 12, 14), k) for k in range(1, 5))      # tonight: rendered with it
    img = finish.draw_overlay({"lang": "hi", "screen_script": "roman"},
                              {"kind": "end_card", "lines": brand["end_card"], "style": brand["end_card_style"]}, 1080, 1920)
    box = img.getbbox()
    assert box[1] > 1920 * 0.45, "the pitch card sits low - the faces stay free"


@test
def script_backup_plan():
    """the scripts never run out: the runway is known, new episodes (tools/writer.py) are checked like hand-written
    ones and go to the END of the order (no planned day moves), and a rerun is remixed (other look / place)"""
    import importlib
    import content
    import episodes
    import writer
    n, first = writer.runway(datetime.date(2026, 12, 5))
    assert n > 30 and first > datetime.date(2027, 1, 1), (n, first)
    order0 = list(content.ORDER)
    path = os.path.join(episodes.DIR, "auto_testrun.txt")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write("= auto_testrun_01 | Chai pe charcha | chai_tapri | E1\nV hook: Abhishek, ek aur chai? | Ek aur chai?\n"
                    "A shy/laugh: Teesri ho jayegi.\nV p teasing/laugh: Toh? Sardi hai.\nA s love/shy: Tumhare saath sab achha.\n"
                    "V s love/smile: Sach.\nV cta: Tum din mein kitni chai peete ho? Comment karo! | Kitni chai?\nA btn: Bhaiya, do aur.\n")
        importlib.reload(episodes)
        c2 = importlib.reload(content)
        assert c2.ORDER[:len(order0)] == order0 and c2.ORDER[-1] == "auto_testrun_01"
        ok, why = writer.accept(open(path, encoding="utf-8").read().splitlines(), datetime.date(2027, 1, 10))
        assert ok, why
    finally:
        os.unlink(path)
        importlib.reload(episodes)
        importlib.reload(content)
    bl = writer.blocks("```\n= auto_x_01 | T | park | E1\nV hook: Hi | Hi\nnoise\nA: Haan.\n```")
    assert bl == [["= auto_x_01 | T | park | E1", "V hook: Hi | Hi", "A: Haan."]]
    k = next(k for k in content.ORDER if content.build(k, datetime.date(2026, 12, 20), 1)["beats"][0].get("set") in ("chai_tapri", "park"))
    i = content.ORDER.index(k)
    d1 = next(d for d in (datetime.date(2026, 12, 4) + datetime.timedelta(days=j) for j in range(400))
              if k in content.plan_day(d))
    d2 = next(d for d in (d1 + datetime.timedelta(days=j) for j in range(1, 400)) if k in content.plan_day(d))
    assert content.cycle_of(k, d2) == content.cycle_of(k, d1) + 1, (i, d1, d2)
    s1, s2 = content.build(k, d1, 1), content.build(k, d2, 1)
    assert s1["beats"][0]["set"] != s2["beats"][0]["set"]                     # the rerun plays somewhere else


@test
def caption_lights_the_spoken_word():
    """owner, 7 Dec 2026: word-by-word subtitle - the plan carries one [start, end] per on-screen word and finish.py
    draws one crop per word state (gold word, white rest), same size, adding up to the caption's length"""
    import finish
    words = [{"word": w, "start": round(0.15 + 0.4 * i, 3), "end": round(0.5 + 0.4 * i, 3), "beat": 0}
             for i, w in enumerate(["ek", "do", "teen", "char"])]
    assert make_plan.caption_times("Ek do teen char", words) == [[w["start"], w["end"]] for w in words]
    ct = make_plan.caption_times("Ek do teen char paanch", words)                 # different word count: proportional
    assert len(ct) == 5 and ct[0][0] == words[0]["start"] and abs(ct[-1][1] - words[-1]["end"]) < 0.01
    assert all(a[1] <= b[0] + 0.002 for a, b in zip(ct, ct[1:]))
    assert make_plan.caption_times("Ek do", []) is None
    plan = {"lang": "hi", "screen_script": "roman"}
    o = {"kind": "caption", "start": 0.0, "end": 1.9, "text": "Ek do teen char", "times": [[w["start"], w["end"]] for w in words]}
    (ox, oy), states = finish.caption_states(plan, o, 1080, 1920)
    assert len(states) == 4 and len({im.size for im, _ in states}) == 1
    assert abs(sum(s for _, s in states) - 1.9) < 0.01
    gold = [sum(1 for px in im.getdata() if px[3] and px[0] > 240 and 200 < px[1] < 230 and px[2] < 90) for im, _ in states]
    assert all(g > 200 for g in gold), gold                                     # a gold word in every state
    assert states[0][0].tobytes() != states[1][0].tobytes()
    assert 0 <= ox < 1080 and 0 <= oy < 1920


@test
def every_reel_gets_posted():
    """owner, 7 Dec 2026: late or early, all 7 reels go out every day. A failed upload is tried again in the same run
    (the publish never twice); a failed post is tried again at the next slot, then every 15 min until 23:00; a reel that
    cannot render twice is skipped so it never blocks the rest; the clock always hands over to tomorrow"""
    import post_instagram as pi
    mp4 = os.path.join(EX, "shaadi.hi.script.json")
    calls = []

    def fake(method, url, token, params=None, **k):
        calls.append(url.rsplit("/", 1)[-1])
        if url.endswith("/media"):
            if calls.count("media") < 3:
                raise pi.PostError("HTTP 400 ProcessingFailedError")
            return {"id": "c1"}
        if url.endswith("/media_publish"):
            return {"id": "m1"}
        return {"permalink": "https://instagram.com/reel/x"}
    old = (pi.call, pi.wait_ready, pi.time.sleep)
    pi.call, pi.wait_ready, pi.time.sleep = fake, (lambda *a, **k: None), (lambda s: None)
    try:
        res = pi.post(mp4, "x", "IGQtoken", "1", video_url="https://x/y.mp4")
        assert res["media_id"] == "m1" and calls.count("media") == 3 and calls.count("media_publish") == 1
        calls.clear()
        pi.UPLOAD_PAUSES, keep = [], pi.UPLOAD_PAUSES
        try:
            pi.post(mp4, "x", "IGQtoken", "1", video_url="https://x/y.mp4")
            raise AssertionError("no retries left: must fail")
        except pi.PostError:
            assert "media_publish" not in calls
        finally:
            pi.UPLOAD_PAUSES = keep
    finally:
        pi.call, pi.wait_ready, pi.time.sleep = old
    assert pi.AuthError.__mro__[1] is pi.PostError                              # a dead token never counts against a reel


@test
def tick_brain_scenarios():
    """tools/tick.py decides from facts only: post when due, catch up, never twice, render missing, skip the broken"""
    import tick
    D, IST = datetime.date(2026, 12, 9), tick.IST
    reels = ["%02d_r%d" % (i, i) for i in range(1, 5)]           # 4 a night (owner, 14 Dec 2026)

    def at(h, m):                                                           # a moment of the 9 Dec posting day: before noon = after midnight
        return datetime.datetime(2026, 12, 9, h, m, tzinfo=IST) + datetime.timedelta(days=1 if h < 12 else 0)

    def z(h, m):                                                            # an asset time (UTC) from India time
        return at(h, m).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def day(names, date=D, busy=False, rs=None):
        return tick.Day(date, rs or reels, {n: {"id": i, "updated_at": t} for i, (n, t) in enumerate(names)}, busy)
    allmp4 = [(r + ".mp4", z(15, 0)) for r in reels]
    tmr = day(allmp4, D + datetime.timedelta(days=1))
    # 0. a posting day runs noon to noon (owner, 9 Dec 2026: night posting 9:30 PM - 1 AM); 4 slots, 7 on a festival week
    assert tick.post_day(at(0, 30)) == D and tick.post_day(at(23, 0)) == D and tick.post_day(at(12, 0)) == D
    assert tick.post_day(at(11, 59)) == D and tick.post_day(at(12, 0) + datetime.timedelta(days=1)) == D + datetime.timedelta(days=1)
    assert tick.due_at(D, "01_r1", 4) == at(21, 30) and tick.due_at(D, "04_r4", 4) == at(1, 0)
    assert tick.due_at(D, "02_r2", 7) == at(22, 5) and tick.due_at(D, "07_r7", 7) == at(1, 0)
    # 1. on time: reel 1 at 21:30, not at 21:28
    assert tick.decide(at(21, 28), day(allmp4), tmr)["post"] is None
    assert tick.decide(at(21, 30), day(allmp4), tmr)["post"]["reel"] == "01_r1"
    # 2. never twice, next one waits for its slot
    one = allmp4 + [("posted-01.json", z(21, 31))]
    assert tick.decide(at(22, 0), day(one), tmr)["post"] is None
    assert tick.decide(at(22, 40), day(one), tmr)["post"]["reel"] == "02_r2"
    # 3. a late start catches up one by one, 14 min apart
    assert tick.decide(at(23, 30), day(one), tmr)["post"]["reel"] == "02_r2"
    two = one + [("posted-02.json", z(23, 31))]
    assert tick.decide(at(23, 40), day(two), tmr)["post"] is None
    assert tick.decide(at(23, 50), day(two), tmr)["post"]["reel"] == "03_r3"
    # 4. only 21:15 - 01:30
    assert tick.decide(at(1, 40), day(allmp4), tmr)["post"] is None and tick.decide(at(21, 0), day(allmp4), tmr)["post"] is None
    # 5. missing reels: one render request for all of them, counted; a running render = wait; 3 tries = skipped
    act = tick.decide(at(20, 0), day([]), tmr)
    assert len(act["renders"]) == 1 and act["renders"][0]["reel"] == "" and len(act["marks"]) == 4
    assert tick.decide(at(20, 0), day([], busy=True), tmr)["renders"] == []
    assert tick.decide(at(20, 0), day([("rendertry-01-1.json", z(19, 57))]), tmr)["renders"] == []      # just asked
    tried = allmp4[1:] + [("rendertry-01-%d.json" % k, z(15, 0)) for k in (1, 2, 3)]
    act = tick.decide(at(20, 5), day(tried), tmr)
    assert any(m[1] == "broken-01.json" for m in act["marks"]) and act["renders"] == []
    assert tick.decide(at(22, 40), day(tried + [("broken-01.json", z(20, 5))]), tmr)["post"]["reel"] == "02_r2"
    # 6. tomorrow's batch only from 14:05 (Gemini's new day)
    empty_tmr = day([], D + datetime.timedelta(days=1))
    assert tick.decide(at(13, 0), day(allmp4), empty_tmr)["renders"] == []
    r = tick.decide(at(14, 5), day(allmp4), empty_tmr)["renders"]
    assert len(r) == 1 and r[0]["day"] == D + datetime.timedelta(days=1)
    # 7. failed posts: 2 = render again (file deleted), 4 = skipped
    f2 = allmp4 + [("postfail-01-%d.json" % k, z(21, 30 + k)) for k in (1, 2)]
    act = tick.decide(at(21, 40), day(f2), tmr)
    assert act["post"] is None and act["deletes"] == [(D, "01_r1.mp4")]
    f4 = f2 + [("rerender-01.json", z(21, 41))] + [("postfail-01-%d.json" % k, z(21, 42 + k)) for k in (3, 4)]
    act = tick.decide(at(22, 40), day(f4), tmr)
    assert any(m[1] == "broken-01.json" for m in act["marks"]) and act["post"]["reel"] == "02_r2"
    # 8. a backup-voice reel is re-voiced once with Gemini, only with time to spare
    ev = allmp4 + [("04_r4_voice_local.json", z(15, 0)), ("03_r3_voice_edge.json", z(15, 0))]
    act = tick.decide(at(20, 0), day(ev), tmr)
    assert [x["reel"] for x in act["renders"]] == ["03"] and act["renders"][0]["force"]
    act = tick.decide(at(23, 40), day(ev + [("revoice-03.json", z(20, 0))]), tmr)
    assert [x["reel"] for x in act["renders"]] == ["04"]
    assert tick.decide(at(23, 50), day(ev + [("revoice-03.json", z(20, 0))]), tmr)["renders"] == []   # 01:00 too close
    assert tick.decide(at(20, 0), day(ev + [("04_r4_voice_gemini.json", z(16, 0)), ("revoice-03.json", z(17, 0))]), tmr)["renders"] == []
    # 9. after midnight it is still the same night: the last one (4) at 01:00
    three = allmp4 + [("posted-01.json", z(21, 31)), ("posted-02.json", z(22, 41)), ("posted-03.json", z(23, 51))]
    assert tick.decide(at(0, 55), day(three), tmr)["post"] is None
    assert tick.decide(at(1, 0), day(three), tmr)["post"]["reel"] == "04_r4"
    # 10. a festival night with 7 reels runs on the wide schedule, 35 min apart
    seven = ["%02d_r%d" % (i, i) for i in range(1, 8)]
    mp7 = [(r + ".mp4", z(15, 0)) for r in seven] + [("posted-01.json", z(21, 31))]
    assert tick.decide(at(22, 0), day(mp7, rs=seven), tmr)["post"] is None
    assert tick.decide(at(22, 5), day(mp7, rs=seven), tmr)["post"]["reel"] == "02_r2"


@test
def tick_runs_end_to_end_with_a_fake_github():
    """tools/tick.py main(): real content folders, a fake `gh` (REST answers + a log of what it was asked to do)"""
    import subprocess
    import tick
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, "gh.log")
        fake = os.path.join(d, "gh")
        with open(fake, "w") as f:
            f.write("""#!/usr/bin/env python3
import json, sys
a = sys.argv[1:]
open(%r, "a").write(json.dumps(a) + "\\n")
if a[:1] == ["api"] and len(a) > 1 and "releases/tags/reels-2026-12-09" in a[1]:
    names = ["%%02d.mp4" %% 0]
    print(json.dumps({"assets": []}))
elif a[:1] == ["api"] and len(a) > 1 and "releases/tags/" in a[1]:
    sys.exit(1)
elif a[:1] == ["api"] and len(a) > 1 and "/runs?status=" in a[1]:
    print(json.dumps({"workflow_runs": []}))
elif a[:2] == ["issue", "list"]:
    print("")
""" % log)
        os.chmod(fake, 0o755)
        env = dict(os.environ, PATH=d + os.pathsep + os.environ["PATH"], GITHUB_REPOSITORY="o/r", GH_TOKEN="x",
                   GITHUB_OUTPUT=os.path.join(d, "out"), IG_ACCESS_TOKEN="")
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "tools", "tick.py"), "--now", "2026-12-09T13:30:00+05:30"],
                           cwd=REPO, env=env, capture_output=True, text=True)
        assert r.returncode == 0, r.stdout + r.stderr
        calls = [json.loads(l) for l in open(log)]
        disp = [c for c in calls if c[:3] == ["api", "-X", "POST"] and "daily.yml/dispatches" in c[3]]
        assert len(disp) == 1 and "inputs[date]=2026-12-09" in disp[0] and "inputs[if_missing]=true" in disp[0], disp
        assert any(c[:2] == ["release", "upload"] and "rendertry-01-1.json" in c[3] for c in calls)
        assert any("clock.yml/dispatches" in " ".join(c) for c in calls)            # no timer running: started
        assert any("enable" in " ".join(c) for c in calls)
        assert "skip=yes" in open(os.path.join(d, "out")).read()                     # nothing rendered: nothing to post
        assert "tick 2026-12-09 13:30 IST" in r.stdout


@test
def instagram_never_twice_and_token_errors():
    import post_instagram as pi
    cap = "Same reel caption\n#a #b"
    real = pi.call
    try:
        pi.call = lambda *a, **k: {"data": [{"id": "9", "caption": "Same reel  caption #a #b", "permalink": "p",
                                            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S+0000", time.gmtime())}]}
        assert pi.already_posted(cap, "EAA", "1")["id"] == "9"
        pi.call = lambda *a, **k: {"data": [{"id": "9", "caption": "another", "timestamp": "2026-01-01T00:00:00+0000"}]}
        assert pi.already_posted(cap, "EAA", "1") is None

        def dead(*a, **k):
            raise pi.AuthError("HTTP 400: Error validating access token: Session has expired")
        pi.call = dead
        with tempfile.TemporaryDirectory() as d:
            mp4, cf = os.path.join(d, "r.mp4"), os.path.join(d, "c.txt")
            open(mp4, "wb").write(b"x")
            open(cf, "w").write(cap)
            os.environ.update(IG_ACCESS_TOKEN="EAAx", IG_USER_ID="1")
            try:
                assert pi.main([mp4, "--caption-file", cf, "--dedupe"]) == 3
                assert pi.check_token("EAAx", "1")[0] is False
            finally:
                os.environ.pop("IG_ACCESS_TOKEN", None)
                os.environ.pop("IG_USER_ID", None)
    finally:
        pi.call = real


if __name__ == "__main__":
    print("%d failed" % len(FAILS) if FAILS else "all passed")
    sys.exit(1 if FAILS else 0)
