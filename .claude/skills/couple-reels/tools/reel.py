"""One command: a Hindi (Hinglish) script -> one finished Reel.

  python3 tools/reel.py content/2026-12-05/02_couple_talk_E2          # -> out/reels/2026-12-05/02_couple_talk_E2.mp4
  python3 tools/reel.py content/2026-12-05                           # every reel of that day
  python3 tools/reel.py content/2026-12-05 --jobs 4 --voice local    # 4 render processes, offline voice only

Hindi only (no English versions). Voice = the Devanagari `line` (Hinglish as spoken); on screen = Roman Hinglish
captions/cards. Steps: validate -> voice (Gemini Flash TTS with GEMINI_API_KEY, else edge-tts Indian voices, else offline
Kokoro; a line that does not fit its beat also falls back) -> retime (cut the dead air) -> plan -> music (original, made
in code, tools/music.py) -> frames (3D stage renderer, split across --jobs processes) -> fx look pass ->
finish.py (cards, Hinglish subtitles, voice). Stops on the first failed check.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import REPO, load, read_json, write_json  # noqa: E402


def why(text, n=360):
    """one line saying why a step failed: the last line that names an error (progress lines like "gemini: 1 request"
    are skipped), else the last line"""
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    key = [l for l in lines if any(k in l for k in ("HTTP", "gemini", "Error", "error", "network", "beat "))
           and not l.startswith(("gemini: 1 request", "beat ", "  "))] or \
          [l for l in lines if any(k in l for k in ("HTTP", "Error", "error", "network", "beat "))]
    return " ".join((key or lines or ["failed"])[-1].split())[:n]      # the last error is the one that stopped it


def run(cmd, quiet=False, silent_fail=False):
    r = subprocess.run([sys.executable] + cmd, cwd=REPO, capture_output=True, text=True)
    if r.returncode != 0 or "FAIL" in r.stdout:
        if not silent_fail:
            sys.stdout.write(r.stdout + r.stderr)
        else:
            print("    (%s: %s)" % (os.path.basename(cmd[0]), why(r.stdout + "\n" + r.stderr)))
        raise SystemExit("step failed: %s" % " ".join(os.path.basename(c) for c in cmd[:2]))
    if not quiet:
        lines = r.stdout.strip().splitlines()
        if lines:
            print("   ", lines[-1])
    return r.stdout


def voice_and_plan(script, work, mode):
    """Gemini Flash TTS first (when GEMINI_API_KEY is set), then edge-tts (Indian voices), then offline Kokoro.
    A failed engine (no key, no network, a line too long for its beat) hands the WHOLE reel to the next one."""
    has_key = bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
    order = {"gemini": ["voice_gemini.py"], "edge": ["voice.py"], "local": ["voice_local.py"],
             "auto": (["voice_gemini.py"] if has_key else []) + ["voice.py", "voice_local.py"]}[mode]
    if mode == "auto" and not has_key:
        print("    (no GEMINI_API_KEY: skipping Gemini voices)")
    last = None
    for n, tool in enumerate(order):
        soft = n < len(order) - 1                     # a failed first try just falls back to the next voice
        try:
            run([os.path.join(T, tool), script, work], quiet=True, silent_fail=soft)
            run([os.path.join(T, "retime.py"), script, work], quiet=True)          # tight pace: a breath after each line
            run([os.path.join(T, "make_plan.py"), os.path.join(work, "script.json"), os.path.join(work, "plan.json"), "--fixed-timing",
                 "--words", os.path.join(work, "words.json"), "--voice", os.path.join(work, "voice.wav")], quiet=True, silent_fail=soft)
            run([os.path.join(T, "validate.py"), "plan", os.path.join(work, "plan.json")], quiet=True)
            print("    voice: %s" % {"voice_gemini.py": "Gemini Flash TTS", "voice.py": "edge-tts",
                                     "voice_local.py": "Kokoro (offline)"}[tool])
            return
        except SystemExit as e:
            last = e
    raise last


def parallel(tool, plan, src, dst, total, jobs, only=None):
    """split frames 1..total (or the frame list `only`) across `jobs` processes"""
    procs = []
    frames = sorted(only) if only is not None else list(range(1, total + 1))
    if not frames:
        return
    per = (len(frames) + jobs - 1) // jobs
    os.makedirs(dst, exist_ok=True)
    for j in range(jobs):
        chunk = frames[j * per:(j + 1) * per]
        if not chunk:
            continue
        args = [sys.executable, os.path.join(T, tool), plan]
        args += ([dst, "--scale", "1.0"] if tool == "animatic.py" else [src, dst])
        args += ["--first", str(chunk[0]), "--last", str(chunk[-1])]
        if only is not None:
            lst = os.path.join(dst, ".only_%d.txt" % j)
            with open(lst, "w") as f:
                f.write(" ".join(map(str, chunk)))
            args += ["--only", lst]
        procs.append(subprocess.Popen(args, cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
    for p in procs:
        out, _ = p.communicate()
        if p.returncode:
            sys.stdout.write(out)
            raise SystemExit("%s failed" % tool)


def add_music(work):
    """original background music for this reel (tools/music.py), written into the plan for finish.py"""
    plan = os.path.join(work, "plan.json")
    wav = os.path.join(work, "music.wav")
    run([os.path.join(T, "music.py"), "track", os.path.join(work, "script.json"), wav, "--plan", plan])
    p = read_json(plan)
    p["audio"]["music"] = os.path.relpath(wav, REPO)
    write_json(plan, p)


def add_sfx(work):
    """sound effects, the listener's vocal reactions and the room bed (tools/sfx.py), written into the plan"""
    plan = os.path.join(work, "plan.json")
    sfx, amb = os.path.join(work, "sfx.wav"), os.path.join(work, "amb.wav")
    cmd = [os.path.join(T, "sfx.py"), "track", plan, sfx, amb, "--script", os.path.join(work, "script.json")]
    if os.path.exists(os.path.join(work, "words.json")):
        cmd += ["--words", os.path.join(work, "words.json")]
    run(cmd)
    p = read_json(plan)
    p["audio"]["sfx"], p["audio"]["amb"] = os.path.relpath(sfx, REPO), os.path.relpath(amb, REPO)
    write_json(plan, p)


def ensure_rigs(script_path):
    """the rigs (assets/characters/*/build/, not in git) for every look this reel uses - BEFORE the plan is validated
    (a fresh GitHub checkout has none)"""
    s = read_json(script_path)
    looks = {s["outfit"]} | ({s["look"]} if s.get("look") else set())
    for who in ("vidhi", "abhishek"):
        for look in sorted(looks):
            if not os.path.exists(os.path.join(REPO, "assets", "characters", who, "build", look, "rig.json")):
                run([os.path.join(T, "prep_assets.py"), who, look], quiet=True)


def make(base, outdir, jobs, voice, keep, music=True):
    name = os.path.basename(base)
    script = base + ".hi.script.json"
    day = os.path.basename(os.path.dirname(os.path.abspath(base)))
    work = os.path.join(REPO, "out", "work", day, name)
    final_dir = os.path.join(outdir, day)
    os.makedirs(final_dir, exist_ok=True)
    t0 = time.time()
    print("==", day, name)
    run([os.path.join(T, "validate.py"), "script", script], quiet=True)
    ensure_rigs(script)
    voice_and_plan(script, os.path.join(work, "hi"), voice)
    if music and load("music").get("enabled", True):
        add_music(os.path.join(work, "hi"))
    if load("sfx").get("enabled", True):
        add_sfx(os.path.join(work, "hi"))
    plan = os.path.join(work, "hi", "plan.json")
    p = read_json(plan)
    for c in p["characters"]:
        for look, rig in c["rigs"].items():
            if not os.path.exists(os.path.join(REPO, rig)):
                run([os.path.join(T, "prep_assets.py"), c["who"], look], quiet=True)
    total = int(round(p["seconds"] * p["render"]["fps"]))
    raw, fx = os.path.join(work, "raw"), os.path.join(work, "fx")
    parallel("animatic.py", plan, None, raw, total, jobs)
    print("    frames: %d" % total)
    parallel("fx.py", plan, raw, fx, total, jobs)
    print("    look: %s" % p["outfit"])
    run([os.path.join(T, "finish.py"), plan, fx, os.path.join(final_dir, name + ".mp4")])
    if not keep:
        for d in (raw, fx):
            shutil.rmtree(d, ignore_errors=True)
    print("    done in %.0f s" % (time.time() - t0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", help="content/<date>/<NN_series_E#> (no .hi.script.json) or a whole content/<date> folder")
    ap.add_argument("--out", default=os.path.join(REPO, "out", "reels"))
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--voice", choices=["auto", "gemini", "edge", "local"], default="auto",
                    help="auto = Gemini (if GEMINI_API_KEY) -> edge-tts -> Kokoro")
    ap.add_argument("--keep", action="store_true", help="keep the frame folders")
    ap.add_argument("--no-music", action="store_true", help="voice only (data/music.json enabled=false does the same)")
    a = ap.parse_args()
    tgt = os.path.join(REPO, a.target) if not os.path.isabs(a.target) else a.target
    if os.path.isdir(tgt):
        bases = sorted({f[: -len(".hi.script.json")] for f in glob.glob(os.path.join(tgt, "*.hi.script.json"))})
    else:
        bases = [tgt]
    if not bases:
        raise SystemExit("no scripts in %s" % a.target)
    for b in bases:
        make(b, a.out, a.jobs, a.voice, a.keep, not a.no_music)


if __name__ == "__main__":
    main()
