#!/usr/bin/env python3
"""The bot's brain: 10 reels posted every day, whatever GitHub does (owner, 8 Dec 2026: "daily 7 reels, final fix";
the same evening: "daily 10 reels now"; 9 Dec: "posting at night time 9:30pm to 1am"; 14 Dec: "post 4 a day, not 10").

post.yml runs this every 10 minutes (GitHub cron) and clock.yml runs it again at each slot time (on the dot). Every run
looks at the facts (the Release "reels-<date>" of today and tomorrow, the render runs still going) and does whatever
is due - nothing else. No run remembers anything, so a late, missed, doubled or failed run never breaks the day: the
next one (10 minutes later) simply sees the same facts and finishes the job.

  python3 tools/tick.py               # decide + act (needs GH_TOKEN, GITHUB_REPOSITORY); prints what it did
  python3 tools/tick.py --dry         # decide only

What it does, in this order:
  1. renders   today's reels that are missing (any hour), and TOMORROW's 10 from 14:05 India time (right after
               Gemini's day starts at midnight Pacific, so the batch never shares a quota day; ~19 h to redo a failure).
               A reel that fails to render 3 times is marked broken-NN (never blocks the rest); one dispatch per day
               at a time (a render run still going = wait).
  2. re-voices a reel that came out with a backup voice (edge-tts / Kokoro) once with Gemini, if it is >= 75 min
               before its slot (the old file stays and posts if the new one is not ready).
  3. posts     the day's first reel not posted yet once its slot time has come (21:15-01:30 India time, 14 min between
               posts at least; late reels catch up one after the other). 2 failed posts = the reel is rendered again,
               4 = broken-NN. Before posting, post_instagram.py checks Instagram itself so a reel never goes out twice.
  4. keeps     the slot timer (clock.yml) alive and the workflows switched on.
Marks on the release (all tiny JSON assets): posted-NN, broken-NN, rendertry-NN-K, postfail-NN-<run>, rerender-NN,
revoice-NN, <reel>_voice_<engine>.json (written by the render).
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
POST_TIMES = os.environ.get("POST_TIMES", "21:30 22:40 23:50 01:00").split()                # owner, 14 Dec 2026: 4 a night
# a night with more reels than that (a festival week: Valentine's Week has 7 a day) uses these, 35 min apart
WIDE_TIMES = os.environ.get("POST_TIMES_WIDE", "21:30 22:05 22:40 23:15 23:50 00:25 01:00 01:10 01:20 01:25").split()
WINDOW = ("21:15", "01:30")          # owner, 9 Dec 2026: night, 9:30 PM - 1 AM; late ones catch up until 01:30, then dropped
DAY_TURN = "12:00"                   # a posting day D runs from D 12:00 to D+1 12:00: the slots after midnight (00:13 ..
                                     # 01:00) are the end of the evening before, posted from D's release
GAP_MIN = 14                         # minutes between two posts at least
TOMORROW_FROM = "14:05"              # tomorrow's batch: after Gemini's daily reset (00:00 Pacific = 13:30 / 12:30 IST)
UPGRADE_LEAD_MIN = 75                # a re-voice needs ~20 min; never start one too close to the slot
MAX_RENDER_TRIES = 3
REPOST_AFTER = 2                     # failed posts before the reel is rendered again
MAX_POST_FAILS = 4
POST_FROM = os.environ.get("POST_FROM", "2026-12-06")


def hm(day, s):
    h, m = s.split(":")
    return dt.datetime(day.year, day.month, day.day, int(h), int(m), tzinfo=IST)


def at_slot(day, s):
    """the moment of slot time s on posting day `day` (a time before DAY_TURN is after midnight: the next date)"""
    t = hm(day, s)
    return t + dt.timedelta(days=1) if s < DAY_TURN else t


def post_day(now):
    """the posting day a moment belongs to (noon to noon, India time)"""
    return (now.astimezone(IST) - dt.timedelta(hours=int(DAY_TURN[:2]), minutes=int(DAY_TURN[3:]))).date()


def slot_of(reel):
    return int(reel[:2])


def due_at(day, reel, count=0):
    """when reel NN of a posting day goes out; count = the day's reels (more than POST_TIMES: the wide schedule)"""
    n = slot_of(reel)
    times = POST_TIMES if count <= len(POST_TIMES) else WIDE_TIMES
    return at_slot(day, times[min(n, len(times)) - 1])


def parse_time(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


class Day:
    """one day's facts: its reels (content/<date>) and the assets on its release"""

    def __init__(self, date, reels, assets, busy=False):
        self.date, self.reels, self.busy = date, sorted(reels), busy
        self.assets = assets                  # name -> {"id": int, "updated_at": "...Z"}

    def has(self, name):
        return name in self.assets

    def count(self, prefix):
        return sum(1 for a in self.assets if a.startswith(prefix))

    def done(self, reel):
        nn = reel[:2]
        return self.has("posted-%s.json" % nn) or self.has("broken-%s.json" % nn)

    def rendered(self, reel):
        return self.has(reel + ".mp4")

    def voice(self, reel):
        for eng in ("gemini", "edge", "local"):
            if self.has("%s_voice_%s.json" % (reel, eng)):
                return eng
        return None

    def recent_request(self, now, minutes=5):
        """a render was asked for a moment ago (its run may not be listed by GitHub yet): treat the day as busy"""
        for k, v in self.assets.items():
            if re.match(r"(rendertry-|revoice-|rerender-)", k) and now - parse_time(v["updated_at"]) < dt.timedelta(minutes=minutes):
                return True
        return False

    def last_post(self):
        ts = [parse_time(v["updated_at"]) for k, v in self.assets.items() if re.match(r"posted-\d\d\.json$", k)]
        return max(ts) if ts else None


def decide(now, today, tomorrow):
    """-> dict of actions; pure (tests feed it made-up days)"""
    act = {"renders": [], "marks": [], "deletes": [], "post": None, "notes": []}
    for day in (today, tomorrow):
        if day is tomorrow and now < hm(today.date, TOMORROW_FROM):
            continue
        missing = []
        for r in day.reels:
            if day.done(r) or day.rendered(r):
                continue
            tries = day.count("rendertry-%s-" % r[:2])
            if tries >= MAX_RENDER_TRIES:
                act["marks"].append((day.date, "broken-%s.json" % r[:2], {"reel": r, "why": "%d renders failed" % tries}))
                act["notes"].append("%s %s: rendered %d times without a file - skipped so the rest still post" % (day.date, r, tries))
                continue
            missing.append((r, tries))
        busy = day.busy or day.recent_request(now)
        if missing and busy:
            act["notes"].append("%s: %d reel(s) missing, a render is running - wait" % (day.date, len(missing)))
        elif missing:
            act["renders"].append({"day": day.date, "reel": "", "force": False,
                                   "why": "missing: " + " ".join(r for r, _ in missing)})
            for r, k in missing:
                act["marks"].append((day.date, "rendertry-%s-%d.json" % (r[:2], k + 1), {"reel": r}))
        elif not busy:                                       # all there: one Gemini re-voice for a backup-voice reel
            for r in day.reels:
                if day.done(r) or not day.rendered(r) or day.voice(r) in (None, "gemini") or day.has("revoice-%s.json" % r[:2]):
                    continue
                if due_at(day.date, r, len(day.reels)) - now < dt.timedelta(minutes=UPGRADE_LEAD_MIN):
                    continue
                act["renders"].append({"day": day.date, "reel": r[:2], "force": True, "why": "re-voice %s (%s)" % (r, day.voice(r))})
                act["marks"].append((day.date, "revoice-%s.json" % r[:2], {"reel": r, "was": day.voice(r)}))
                break                                        # one at a time
    # posting: today only, inside the window
    if today.date.isoformat() < POST_FROM:
        return act
    if not (at_slot(today.date, WINDOW[0]) <= now <= at_slot(today.date, WINDOW[1])):
        act["notes"].append("outside the posting window %s-%s IST" % WINDOW)
        return act
    for r in today.reels:
        if today.done(r):
            continue
        nn = r[:2]
        due = due_at(today.date, r, len(today.reels))
        if now < due - dt.timedelta(seconds=60):
            act["notes"].append("next post: %s at %s IST" % (r, due.strftime("%H:%M")))
            break
        fails = today.count("postfail-%s-" % nn)
        if fails >= MAX_POST_FAILS:
            act["marks"].append((today.date, "broken-%s.json" % nn, {"reel": r, "why": "%d posts failed" % fails}))
            act["notes"].append("%s: %d failed posts - skipped so the rest still post" % (r, fails))
            continue
        if fails >= REPOST_AFTER and not today.has("rerender-%s.json" % nn) and today.rendered(r):
            act["deletes"].append((today.date, r + ".mp4"))
            act["marks"].append((today.date, "rerender-%s.json" % nn, {"reel": r, "why": "%d failed posts" % fails}))
            act["notes"].append("%s: %d failed posts - rendering it again" % (r, fails))
            break
        if not today.rendered(r):
            act["notes"].append("%s is due but not rendered yet (render requested)" % r)
            break
        last = today.last_post()
        if last and now - last < dt.timedelta(minutes=GAP_MIN):
            act["notes"].append("%s waits: last post %d min ago" % (r, (now - last).seconds // 60))
            break
        act["post"] = {"day": today.date.isoformat(), "slot": nn, "reel": r}
        break
    return act


# ---------------------------------------------------------------- GitHub side (REST only; gh CLI with GH_TOKEN)
def gh(*args, check=True, inp=None):
    r = subprocess.run(["gh"] + list(args), capture_output=True, text=True, input=inp)
    if check and r.returncode != 0:
        raise RuntimeError("gh %s: %s" % (" ".join(args[:3]), (r.stderr or r.stdout).strip()[:300]))
    return r.stdout


def repo():
    return os.environ["GITHUB_REPOSITORY"]


def day_reels(date):
    d = os.path.join("content", date.isoformat())
    if not os.path.isdir(d):
        subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "content.py"), "calendar",
                        date.isoformat(), date.isoformat(), "--no-docs"], check=False, capture_output=True)
    return sorted(f[:-len(".hi.script.json")] for f in os.listdir(d) if f.endswith(".hi.script.json")) if os.path.isdir(d) else []


def release_assets(date):
    r = subprocess.run(["gh", "api", "repos/%s/releases/tags/reels-%s" % (repo(), date.isoformat())], capture_output=True, text=True)
    if r.returncode != 0:
        return None
    rel = json.loads(r.stdout)
    return {a["name"]: {"id": a["id"], "updated_at": a["updated_at"]} for a in rel.get("assets", [])}


def busy_days():
    """dates with a daily.yml run still queued or going (run-name 'daily reels <date> ...')"""
    out = set()
    for st in ("queued", "in_progress", "waiting", "pending", "requested"):
        r = gh("api", "repos/%s/actions/workflows/daily.yml/runs?status=%s&per_page=50" % (repo(), st), check=False)
        try:
            runs = json.loads(r or "{}").get("workflow_runs", [])
        except ValueError:
            runs = []
        for run in runs:
            m = re.search(r"(\d{4}-\d\d-\d\d)", run.get("display_title") or run.get("name") or "")
            out.add(m.group(1) if m else "unknown")
    return out


def ensure_release(date):
    if release_assets(date) is None:
        gh("release", "create", "reels-%s" % date.isoformat(), "--title", "Reels %s" % date.isoformat(),
           "--notes", "Reels for %s (Hinglish) + covers. Captions: content/%s/captions.json" % (date, date), check=False)


def mark(date, name, body):
    ensure_release(date)
    path = os.path.join("/tmp", name)
    with open(path, "w") as f:
        json.dump(dict(body, at=dt.datetime.now(IST).isoformat(timespec="seconds")), f)
    gh("release", "upload", "reels-%s" % date.isoformat(), path, "--clobber", check=False)


def dispatch(workflow, **inputs):
    args = ["api", "-X", "POST", "repos/%s/actions/workflows/%s/dispatches" % (repo(), workflow), "-f", "ref=main"]
    for k, v in inputs.items():
        args += ["-f", "inputs[%s]=%s" % (k, v)]
    gh(*args)


def keep_alive():
    """the slot timer runs (or is waiting); all four workflows switched on (GitHub switches off idle schedules)"""
    for wf in ("post.yml", "daily.yml", "clock.yml"):
        gh("api", "-X", "PUT", "repos/%s/actions/workflows/%s/enable" % (repo(), wf), check=False)
    alive = False
    for st in ("queued", "in_progress", "waiting", "pending", "requested"):
        r = gh("api", "repos/%s/actions/workflows/clock.yml/runs?status=%s&per_page=5" % (repo(), st), check=False)
        try:
            alive = alive or bool(json.loads(r or "{}").get("workflow_runs"))
        except ValueError:
            pass
    if not alive:
        dispatch("clock.yml")
        return "slot timer restarted"
    return "slot timer running"


def issue(title, body):
    """one open issue per problem (GitHub e-mails the owner); never a second copy while one is open"""
    key = title.split(":")[0]
    r = subprocess.run(["gh", "issue", "list", "--repo", repo(), "--state", "open", "--search", "in:title \"%s\"" % key,
                        "--json", "number", "-q", ".[].number"], capture_output=True, text=True)
    if r.returncode == 0 and r.stdout.strip():
        return "issue already open (#%s)" % r.stdout.split()[0]
    r = subprocess.run(["gh", "issue", "create", "--repo", repo(), "--title", title, "--body", body], capture_output=True, text=True)
    return "issue opened: %s" % (r.stdout.strip() or r.stderr.strip()[:200])


def health(today, tomorrow, now):
    """once a day: the Instagram token and the voices. Problems become a GitHub issue that says what to do."""
    if today.has("health.json") or now < hm(today.date, "20:00"):      # once a day, before the night's first post
        return
    notes = []
    if os.environ.get("IG_ACCESS_TOKEN"):
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "post_instagram.py"),
                            "--check-token"], capture_output=True, text=True)
        try:
            tk = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            tk = {"ok": True, "days_left": None, "text": "could not check: " + (r.stdout + r.stderr)[-200:]}
        notes.append("instagram token: " + tk["text"])
        if not tk["ok"] or (tk["days_left"] is not None and tk["days_left"] < 12):
            notes.append(issue("Instagram token: renew it (%s)" % tk["text"][:80],
                               "Posting stops when the Instagram token runs out. Make a new long-lived token (INSTAGRAM_SETUP.md, "
                               "best a Page token, which never expires) and paste it into the repo secret IG_ACCESS_TOKEN "
                               "(Settings -> Secrets and variables -> Actions). Nothing else to do: the bot picks it up on its own.\n\n"
                               "Check: %s" % tk["text"]))
    backup = [r for r in today.reels + tomorrow.reels
              if (today if r in today.reels else tomorrow).voice(r) in ("edge", "local")]
    if len(backup) >= 4:
        notes.append(issue("Voices: %d reels used the backup voice" % len(backup),
                           "Gemini (Leda + Puck) did not voice these reels: %s.\nMost likely the Gemini credit ran out or the key "
                           "changed: aistudio.google.com -> Billing (top up; auto top-up if offered) and API keys (the key in the "
                           "repo secret GEMINI_API_KEY must belong to the paid project). The reels still post with the backup "
                           "voice; the bot re-voices the ones not posted yet by itself once Gemini answers again." % ", ".join(backup)))
    mark(today.date, "health.json", {"notes": notes})
    for n in notes:
        print("  health: " + n)


def post_now(date, slot=""):
    """manual / 'post in a row': the day's next reel not posted yet (or the given slot), now, whatever the clock says"""
    d = Day(date, day_reels(date), release_assets(date) or {})
    for r in d.reels:
        if (slot and r[:2] != slot.zfill(2)) or (not slot and d.done(r)):
            continue
        if d.has("posted-%s.json" % r[:2]):
            return None
        return {"day": date.isoformat(), "slot": r[:2], "reel": r} if d.rendered(r) else None
    return None


def main(argv):
    dry = "--dry" in argv
    now = dt.datetime.now(IST)
    if "--post-now" in argv:                                 # manual run: post the next reel right away
        i = argv.index("--post-now")
        date = dt.date.fromisoformat(argv[i + 1]) if len(argv) > i + 1 and argv[i + 1] else post_day(now)
        slot = argv[i + 2] if len(argv) > i + 2 else ""
        post = post_now(date, slot)
        print("post now: %s" % (post or "nothing to post (posted already or not rendered)"))
        out = os.environ.get("GITHUB_OUTPUT")
        if out:
            with open(out, "a") as f:
                f.write(("day=%s\nslot=%s\nreel=%s\n" % (post["day"], post["slot"], post["reel"])) if post else "skip=yes\n")
        return 0
    if "--now" in argv:
        now = dt.datetime.fromisoformat(argv[argv.index("--now") + 1]).astimezone(IST)
    d0 = post_day(now)                                       # after midnight it is still the evening before
    d1 = d0 + dt.timedelta(days=1)
    busy = busy_days()
    today = Day(d0, day_reels(d0), release_assets(d0) or {}, d0.isoformat() in busy or "unknown" in busy)
    tomorrow = Day(d1, day_reels(d1), release_assets(d1) or {}, d1.isoformat() in busy or "unknown" in busy)
    act = decide(now, today, tomorrow)
    print("tick %s IST: today %d/%d posted, %d rendered | tomorrow %d rendered" % (
        now.strftime("%Y-%m-%d %H:%M"), sum(today.done(r) for r in today.reels), len(today.reels),
        sum(today.rendered(r) for r in today.reels), sum(tomorrow.rendered(r) for r in tomorrow.reels)))
    for n in act["notes"]:
        print("  " + n)
    if not dry:
        for date, name in act["deletes"]:
            a = (today if date == d0 else tomorrow).assets.get(name)
            if a:
                gh("api", "-X", "DELETE", "repos/%s/releases/assets/%d" % (repo(), a["id"]), check=False)
                print("  deleted %s/%s" % (date, name))
        for date, name, body in act["marks"]:
            mark(date, name, body)
        for r in act["renders"]:
            dispatch("daily.yml", date=r["day"].isoformat(), reel=r["reel"], if_missing="true", force=str(r["force"]).lower())
            print("  render %s: %s" % (r["day"], r["why"]))
        print("  " + keep_alive())
        try:
            health(today, tomorrow, now)
        except Exception as e:                               # a health check never stops the posting
            print("  health check failed: %s" % e)
    else:
        for r in act["renders"]:
            print("  (dry) render %s: %s" % (r["day"], r["why"]))
    post = act["post"]
    if post:
        print("  post: %s %s" % (post["day"], post["reel"]))
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a") as f:
            if post:
                f.write("day=%s\nslot=%s\nreel=%s\n" % (post["day"], post["slot"], post["reel"]))
            else:
                f.write("skip=yes\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
