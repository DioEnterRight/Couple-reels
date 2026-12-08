"""Gemini Flash TTS voices (Google AI Studio API key) - the main voice for the Hinglish reels.

  export GEMINI_API_KEY=...                       # aistudio.google.com -> Get API key (GitHub: repo secret GEMINI_API_KEY)
  python3 tools/voice_gemini.py content/<date>/<reel>.hi.script.json out/<id>/      # -> voice.wav + words.json

ONE request per reel (mode "conversation", the default): the whole scene goes to Gemini as a two-speaker dialogue
(Vidhi = Leda, Abhishek = Puck, data/voices.json -> gemini) with director's notes per turn (from each beat's
expression: "teasing and playful", "shy, a little embarrassed"...). That fits the free tier (about 10 requests a day)
and the two of them sound like they are talking to each other. The answer is cut back into lines at the pauses: a
dynamic-programming fit of the pauses to where each line should end, checked by length and by voice pitch (Vidhi's
turns must sound higher than Abhishek's). A suspect line (length or pitch off) is re-voiced on its own (same voice, same
direction); a take that cannot be cut, or more than 5 suspect lines, = every line on its own ("per_line_fallback",
paid key: the price is per second of audio, so this costs about the same). Only then exit 2 (reel.py moves the WHOLE
reel to the next voice). A retired model: data/voices.json gemini.model_fallbacks are tried in turn.
Mode "per_line": each beat is one request (the old way). Either way the code then trims the silence, places it inside its
beat (same timing contract as voice.py / voice_local.py: lead-in 0.15 s, 0.25 s quiet at the end) and, if a take runs
long, asks once more for a quicker take, then time-stretches up to 1.3x (pitch kept). Still too long = exit 2, and
reel.py falls back to the next voice for the WHOLE reel (never two voice engines in one reel).
Every take is cached in out/cache/gemini/ (same text + voice + direction = no second request, no second charge).
Word timings for lip-sync are estimated from syllable length (Gemini returns no timestamps).
API: POST /v1beta/interactions (gemini-3.8-flash-tts). Older TTS models (gemini-2.5-flash-preview-tts,
gemini-3.1-flash-tts-preview) use models/<model>:generateContent - set "api": "generate_content", or it switches by itself
when the interactions call is refused.
"""
import base64
import hashlib
import io
import json
import math
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import REPO, load, read_json, write_json  # noqa: E402
from voice_local import SR_OUT, TAIL, align_words, est_words, resample, trim  # noqa: E402

BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
MAX_STRETCH = 1.3


class TTSError(Exception):
    pass


DEBUG = False
NAMES = {"vidhi": "Vidhi", "abhishek": "Abhishek", "narrator": "Vidhi"}


def key():
    k = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not k:
        raise TTSError("GEMINI_API_KEY is not set (aistudio.google.com -> Get API key; on GitHub: Settings -> Secrets -> "
                       "Actions -> GEMINI_API_KEY)")
    return k


RETRY_BUDGET_S = 100        # all waiting for one request, so a busy or out-of-quota Gemini costs a reel ~2 minutes, not 15


def post(url, body, tries=5):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    waited = 0.0
    for n in range(tries):
        req = urllib.request.Request(url, data=data, method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": key()})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            msg = " ".join(e.read().decode("utf-8", "replace").split())[:500]
            spent = e.code == 429 and any(k in msg for k in ("PerDay", "per day", "limit: 0", "billing"))      # a spent daily quota: waiting will not help
            wait = min(60, float(e.headers.get("Retry-After") or 0) or 4 * 2 ** n)      # never trust a huge Retry-After
            if e.code in (429, 500, 502, 503, 504) and n < tries - 1 and not spent and waited + wait <= RETRY_BUDGET_S:
                print("    gemini %d, retry in %.0f s" % (e.code, wait))
                time.sleep(wait)
                waited += wait
                continue
            raise TTSError("HTTP %d%s: %s" % (e.code, " (daily quota spent)" if spent else "", msg))
        except (urllib.error.URLError, TimeoutError) as e:
            if n < tries - 1 and waited < RETRY_BUDGET_S:
                time.sleep(3 * (n + 1))
                waited += 3 * (n + 1)
                continue
            raise TTSError("network: %s" % e)
    raise TTSError("no answer")


def find_audio(obj):
    """base64 audio from either API shape: interactions (steps[].content[] type audio) or generateContent
    (candidates[].content.parts[].inlineData). Takes the last audio block."""
    found = []

    def walk(o):
        if isinstance(o, dict):
            mime = str(o.get("mime_type") or o.get("mimeType") or "")
            if isinstance(o.get("data"), str) and (o.get("type") == "audio" or mime.startswith("audio")):
                found.append((o["data"], mime))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(obj)
    if not found:
        raise TTSError("no audio in the answer: %s" % json.dumps(obj)[:300])
    return found[-1]


def decode(b64, mime):
    """WAV (RIFF, 3.8 models) or headerless 16-bit PCM (older models, 24 kHz mono) -> float32 mono, sample rate"""
    raw = base64.b64decode(b64)
    if raw[:4] == b"RIFF":
        with wave.open(io.BytesIO(raw)) as w:
            sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
            pcm = w.readframes(w.getnframes())
        a = np.frombuffer(pcm, dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
        a /= 32768.0 if sw == 2 else 2147483648.0
        if ch > 1:
            a = a.reshape(-1, ch).mean(axis=1)
        return a, sr
    sr = 24000
    for part in mime.replace(" ", "").split(";"):
        if part.startswith("rate="):
            sr = int(part[5:])
    return np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0, sr


def direction(cfg, who, expr, extra=""):
    base = cfg["persona"].get(who, cfg["persona"]["narrator"])
    mood = cfg["styles"].get(expr, cfg["styles"]["smile"])
    return ", ".join(x for x in (base, mood, extra, cfg.get("pace", "")) if x)


def synth(cfg, text, voice, style, cache_dir):
    """one take: cached by (model, voice, direction, text)"""
    h = hashlib.sha1(json.dumps([cfg["model"], voice, style, text], ensure_ascii=False).encode("utf-8")).hexdigest()[:20]
    path = os.path.join(cache_dir, h + ".wav")
    if os.path.exists(path):
        with wave.open(path) as w:
            a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            return a, w.getframerate()
    api = cfg.get("api", "interactions")
    if api == "interactions":
        body = {"model": cfg["model"],
                "input": [{"type": "user_input", "content": [{"type": "text", "text": text,
                                                             "annotations": [{"type": "speech_metadata", "style": style}]}]}],
                "response_format": {"type": "audio"},
                "generation_config": {"speech_config": [{"voice": voice}]}}
        try:
            ans = post(BASE + "/interactions", body)
        except TTSError as e:
            if not any(c in str(e) for c in ("HTTP 400", "HTTP 404")):
                raise
            print("    (interactions API refused - switching to generateContent)")
            cfg["api"] = api = "generate_content"
    if api == "generate_content":
        body = {"contents": [{"parts": [{"text": "%s. Say exactly this: %s" % (style, text)}]}],
                "generationConfig": {"responseModalities": ["AUDIO"],
                                     "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
        ans = post("%s/models/%s:generateContent" % (BASE, cfg["model"]), body)
    a, sr = decode(*find_audio(ans))
    os.makedirs(cache_dir, exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    return a, sr


def inline_tags(cfg, beats):
    """the little human sounds Gemini performs (Gemini 3.8 Flash TTS inline tags: <laugh>, <giggle>, <chuckle>,
    <gasp>, <sigh>...; 3.1 / 2.5 write them [laughs]): a laugh before the line of someone laughing, a gasp before a
    surprised line, a sigh before a pout. At most max_per_reel, never on the CTA, nothing on quiet days."""
    it = cfg.get("inline_tags") or {}
    out = [""] * len(beats)
    if not it.get("enabled"):
        return out
    square = any(m in cfg.get("model", "") for m in ("2.5", "3.1"))
    n = 0
    for i, b in enumerate(beats):
        who = b.get("speaker", "narrator")
        expr = (b.get("expr") or {}).get(who, "smile")
        tag = it.get("speaker", {}).get(expr)
        if isinstance(tag, dict):
            tag = tag.get(who)
        if not tag or b.get("card") in ("cta", "pitch") or n >= it.get("max_per_reel", 3) or b.get("_quiet"):
            continue
        out[i] = "[%s]" % tag if square else "<%s>" % tag
        n += 1
    return out


def turn_items(cfg, beats):
    """Gemini 3.8 TTS (Interactions API): the text is ONLY the words to say (a director's note in it would be read aloud).
    Every turn is its own text item whose speech_metadata names the speaker and the mood of that turn; point-in-time sounds
    (<laugh>, <short pause>) go in the text in angle brackets."""
    items = []
    for i, b in enumerate(beats):
        who = b.get("speaker", "narrator")
        expr = (b.get("expr") or {}).get(who, "smile")
        mood = cfg["styles"].get(expr, cfg["styles"]["smile"])
        if b.get("card") in ("cta", "pitch"):
            mood += ", " + cfg.get("cta_style", "")
        if cfg.get("pace"):
            mood += ", " + cfg["pace"]
        text = ((b["_vtag"] + " ") if b.get("_vtag") else "") + b["line"]
        if i < len(beats) - 1:
            text += " <short pause>"              # a clear gap between turns: the cut back into lines finds it
        items.append({"type": "text", "text": text,
                      "annotations": [{"type": "speech_metadata", "speaker": NAMES[who], "style": mood.strip(", ")}]})
    return items


def conversation(cfg, beats, cache_dir):
    """the whole scene in one request -> (audio float32 mono, sample rate)"""
    p = cfg["persona"]
    turns = []
    notes = ["Director's notes: a short funny Instagram reel in natural casual Hinglish (Hindi with English words), "
             "Indian accent, two people chatting.",
             "Vidhi: %s." % p["vidhi"], "Abhishek: %s." % p["abhishek"],
             "Read every turn EXACTLY as written, nothing added. Leave a clear pause of about half a second between "
             "turns. A sound in angle or square brackets (laugh, giggle, chuckle, gasp, sigh) is performed as that "
             "sound, never read out. Mood of each turn:"]
    for i, b in enumerate(beats):
        who = b.get("speaker", "narrator")
        expr = (b.get("expr") or {}).get(who, "smile")
        mood = cfg["styles"].get(expr, cfg["styles"]["smile"])
        if b.get("card") in ("cta", "pitch"):
            mood += ", " + cfg.get("cta_style", "")
        notes.append("  turn %d (%s): %s" % (i + 1, NAMES[who], mood.strip(", ")))
        turns.append("%s: %s%s" % (NAMES[who], (b["_vtag"] + " ") if b.get("_vtag") else "", b["line"]))
    text = "\n".join(notes) + "\n\nTRANSCRIPT:\n" + "\n".join(turns)          # the older models (2.5 / 3.1) read directions from the text
    speakers = [{"speaker": "Vidhi", "voice": cfg["voices"]["vidhi"]}, {"speaker": "Abhishek", "voice": cfg["voices"]["abhishek"]}]
    items = turn_items(cfg, beats)
    h = hashlib.sha1(json.dumps([cfg["model"], speakers, items, text], ensure_ascii=False).encode("utf-8")).hexdigest()[:20]
    path = os.path.join(cache_dir, "conv_" + h + ".wav")
    if os.path.exists(path):
        with wave.open(path) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0, w.getframerate()
    ans, api = None, cfg.get("api", "interactions")
    if api == "interactions":
        err = None
        for sc in ({"speakers": speakers}, speakers):           # documented shape first, then the list shape
            try:
                ans = post(BASE + "/interactions", {"model": cfg["model"], "input": [{"type": "user_input", "content": items}],
                                                    "response_format": {"type": "audio"},
                                                    "generation_config": {"speech_config": sc}})
                break
            except TTSError as e:
                if not any(c in str(e) for c in ("HTTP 400", "HTTP 404")):
                    raise
                err = e
        if ans is None:
            print("    (interactions API refused: %s - switching to generateContent)" % str(err)[:300])
            api = "generate_content"
    if api == "generate_content":
        msv = {"speakerVoiceConfigs": [{"speaker": s["speaker"], "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": s["voice"]}}}
                                       for s in speakers]}
        ans = post("%s/models/%s:generateContent" % (BASE, cfg["model"]),
                   {"contents": [{"parts": [{"text": text}]}],
                    "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": msv}}})
    a, sr = decode(*find_audio(ans))
    os.makedirs(cache_dir, exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
    return a, sr


class SplitError(Exception):
    pass


def _weight(line):
    """how long a line should take: Devanagari letters + pauses"""
    letters = sum(1 for c in line if "\u0905" <= c <= "\u0939" or "\u0958" <= c <= "\u095f")
    vowels = sum(1 for c in line if "\u093e" <= c <= "\u094c")
    pauses = sum(line.count(c) for c in ",।?!…:")
    return max(2.0, letters + 0.4 * vowels + 3.0 * pauses)


def f0(seg, sr):
    """median pitch (Hz) of the voiced 40 ms frames, autocorrelation"""
    n, hop = int(0.04 * sr), int(0.02 * sr)
    lo, hi = int(sr / 400), int(sr / 70)
    out = []
    lvl = np.sqrt(np.mean(seg ** 2)) + 1e-9
    for s in range(0, len(seg) - n, hop):
        x = seg[s:s + n] - np.mean(seg[s:s + n])
        if np.sqrt(np.mean(x ** 2)) < 0.5 * lvl:
            continue
        ac = np.correlate(x, x, "full")[n - 1:]
        if ac[0] <= 0:
            continue
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] / ac[0] > 0.35:
            out.append(sr / k)
    return float(np.median(out)) if out else 0.0


def pitch_track(a, sr, fr):
    """pitch per 10 ms frame (0 = unvoiced), FFT autocorrelation over 40 ms windows"""
    n = int(0.04 * sr)
    m = len(a) // fr
    pad = np.concatenate([a, np.zeros(n)])
    idx = np.arange(m)[:, None] * fr + np.arange(n)[None, :]
    X = pad[idx] * np.hanning(n)[None, :]
    X -= X.mean(axis=1, keepdims=True)
    P = np.abs(np.fft.rfft(X, 2 * n, axis=1)) ** 2
    ac = np.fft.irfft(P, axis=1)[:, :n]
    lo, hi = int(sr / 400), int(sr / 70)
    k = lo + np.argmax(ac[:, lo:hi], axis=1)
    rows = np.arange(m)
    for _ in range(2):                                 # octave errors: prefer half the lag when it is nearly as strong
        half = np.clip(k // 2, lo, hi)
        best_h = np.max(np.stack([ac[rows, np.clip(half + d, 0, n - 1)] for d in (-2, -1, 0, 1, 2)]), axis=0)
        arg_h = half + np.argmax(np.stack([ac[rows, np.clip(half + d, 0, n - 1)] for d in (-2, -1, 0, 1, 2)]), axis=0) - 2
        use = (k // 2 >= lo) & (best_h >= 0.8 * ac[rows, k])
        k = np.where(use, arg_h, k)
    strength = ac[rows, k] / (ac[:, 0] + 1e-12)
    energy = np.sqrt(np.mean(X ** 2, axis=1))
    voiced = (strength > 0.45) & (energy > 0.25 * np.percentile(energy, 90))
    return np.where(voiced, sr / k, 0.0)


def split_turns(a, sr, beats, bounds_out=None, issues=None):
    """one dialogue take -> one clip per beat, cut at the pauses that best match where each line should end.
    issues = a list: suspect lines (length / voice pitch off) are added to it (0-based) instead of failing the take,
    so main() re-voices just those lines on their own (owner, 8 Dec 2026: never throw good Gemini audio away)."""
    N = len(beats)
    if N == 1:
        return [a]
    fr = int(0.01 * sr)
    m = len(a) // fr
    rms = np.sqrt(np.mean(a[:m * fr].reshape(m, fr) ** 2, axis=1)) + 1e-9
    speech = np.percentile(rms, 90)
    quiet = rms < speech * 10 ** (-28 / 20)
    voiced = np.where(~quiet)[0]
    if len(voiced) < 10:
        raise SplitError("no speech in the take")
    s0, s1 = voiced[0], voiced[-1] + 1
    cands, k = [], s0
    while k < s1:                                      # pauses inside the speech: (mid frame, length in frames)
        if quiet[k]:
            j = k
            while j < s1 and quiet[j]:
                j += 1
            if j - k >= 7:
                cands.append(((k + j) / 2.0, j - k, k, j))
            k = j
        else:
            k += 1
    if len(cands) < N - 1:
        raise SplitError("%d pauses for %d lines" % (len(cands), N))
    w = [_weight(b["line"]) + (5.0 if b.get("_vtag") else 0.0) for b in beats]       # a laugh / gasp takes time too
    span = s1 - s0
    # who is talking: Vidhi (Leda) sits well above Abhishek (Puck); 2-means on log pitch
    pt = pitch_track(a, sr, fr)
    lp_ = np.log(pt[pt > 0]) if np.any(pt > 0) else np.array([0.0])
    c1, c2 = np.percentile(lp_, 25), np.percentile(lp_, 75)
    for _ in range(20):
        g = np.abs(lp_ - c1) < np.abs(lp_ - c2)
        if g.all() or (~g).all():
            break
        c1, c2 = lp_[g].mean(), lp_[~g].mean()
    two = abs(c2 - c1) > math.log(1.3)
    thr = math.exp((c1 + c2) / 2)
    gender = {"vidhi": 1.0, "abhishek": 0.0, "narrator": 1.0}

    def frac_high(f0s):
        v = f0s[f0s > 0]
        return (float(np.mean(v > thr)), len(v)) if len(v) else (0.5, 0)
    wg = [x + 3.0 for x in w]                          # + the pause after each line
    cum = (np.cumsum(wg)[:-1] - 1.5) / (sum(wg) - 3.0)
    exp_ = s0 + cum * span                             # where line k should end (frames)
    C, K = len(cands), N - 1
    INF = float("inf")
    tot_w = sum(wg)
    exp_len = [span * x / tot_w for x in wg]          # frames each line (+ its pause) should take
    lthr = math.log(thr)
    voiced_idx = pt > 0

    def seg_cost(i, a0, a1):
        """line i spoken between frames a0..a1: length fit + whose voice it is (median pitch of the whole line)"""
        ln = a1 - a0
        dev = (ln - exp_len[i]) / max(exp_len[i], 25.0)
        out = 4.0 * dev * dev
        if two:
            v = pt[a0:a1][voiced_idx[a0:a1]]
            if len(v) > 5:
                p_hi = 1.0 / (1.0 + math.exp(-(math.log(float(np.median(v))) - lthr) / 0.07))
                out += 6.0 * abs(gender[beats[i].get("speaker", "narrator")] - p_hi)
        return out

    def cut_bonus(kk, c):
        change = beats[kk].get("speaker") != beats[kk + 1].get("speaker")
        return -(1.0 if change else 0.7) * min(cands[c][1], 60) / 30.0

    # cost[kk][c]: best total with cut kk at pause c (segments 0..kk scored)
    cost = np.full((K, C), INF)
    back = np.full((K, C), -1, dtype=int)
    for c in range(C):
        cost[0, c] = seg_cost(0, s0, int(cands[c][0])) + cut_bonus(0, c)
    for kk in range(1, K):
        for c in range(kk, C):
            best, arg = INF, -1
            for c2 in range(kk - 1, c):
                if cost[kk - 1, c2] == INF:
                    continue
                v = cost[kk - 1, c2] + seg_cost(kk, int(cands[c2][0]), int(cands[c][0]))
                if v < best:
                    best, arg = v, c2
            if arg >= 0:
                cost[kk, c] = best + cut_bonus(kk, c)
                back[kk, c] = arg
    final = [cost[K - 1, c] + seg_cost(K, int(cands[c][0]), s1) if np.isfinite(cost[K - 1, c]) else INF for c in range(C)]
    c = int(np.argmin(final))
    if not np.isfinite(final[c]):
        raise SplitError("no fit")
    picks = [c]
    for kk in range(K - 1, 0, -1):
        c = int(back[kk, c])
        picks.append(c)
    picks = picks[::-1]
    bounds = [s0] + [int(cands[p][0]) for p in picks] + [s1]
    segs = [a[bounds[i] * fr:bounds[i + 1] * fr] for i in range(N)]
    if bounds_out is not None:
        bounds_out[:] = [b * fr / sr for b in bounds]
    if DEBUG:
        print("split: thr %.0f Hz two=%s pauses=%d" % (thr, two, len(cands)))
    # checks: length vs the expected share, and pitch: Vidhi's turns above Abhishek's
    ratio = [(bounds[i + 1] - bounds[i]) / exp_len[i] for i in range(N)]
    for i in range(N):
        ln = bounds[i + 1] - bounds[i]
        if not 0.4 <= ratio[i] <= 2.6 and abs(ln - exp_len[i]) > 70:
            if issues is None:
                raise SplitError("line %d is %.1fx its expected length" % (i + 1, ratio[i]))
            # a cut in the wrong pause shortens one line and lengthens its neighbour: re-voice both
            issues += [j for j in (i - 1, i, i + 1) if 0 <= j < N and (j == i or not 0.6 <= ratio[j] <= 1.7)]
    if two:
        bad = []
        for i in range(N):
            fh, nv = frac_high(pt[bounds[i]:bounds[i + 1]])
            if nv > 8 and abs(fh - gender[beats[i].get("speaker", "narrator")]) > 0.5:
                bad.append(i + 1)
        if bad:
            if issues is None:
                raise SplitError("lines %s do not sound like their speaker" % bad)
            issues += [b - 1 for b in bad]
    elif any(b.get("speaker") == "vidhi" for b in beats) and any(b.get("speaker") == "abhishek" for b in beats):
        raise SplitError("cannot tell the two voices apart")
    if issues is not None:
        issues[:] = sorted(set(issues))
    return segs


def stretch(a, factor):
    """speed up by `factor` keeping the pitch (ffmpeg atempo)"""
    with tempfile.TemporaryDirectory() as d:
        src, dst = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        with wave.open(src, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR_OUT)
            w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-filter:a", "atempo=%.4f" % factor, dst], check=True)
        with wave.open(dst) as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0


MAX_REPAIR = 5             # more suspect lines than this: the whole reel line by line (still Leda + Puck)


def model_gone(e):
    t = str(e)
    return "HTTP 404" in t or ("HTTP 400" in t and any(k in t.lower() for k in ("not found", "deprecated", "no longer", "not supported")))


def main(argv):
    """tries the configured model, then data/voices.json gemini.model_fallbacks (a retired preview model never
    silences the reels)"""
    voices = load("voices")
    cfg = dict(voices["gemini"])
    models = [cfg["model"]] + [m for m in cfg.get("model_fallbacks", []) if m != cfg["model"]]
    for n, m in enumerate(models):
        c = dict(cfg, model=m, api=cfg.get("api", "interactions") if n == 0 else "interactions")
        try:
            return voice_reel(argv, voices, c)
        except TTSError as e:
            if n < len(models) - 1 and model_gone(e):
                print("gemini model %s refused (%s) - trying %s" % (m, str(e)[:120], models[n + 1]))
                continue
            print("gemini: %s" % e)
            return 2
    return 2


def voice_reel(argv, voices, cfg):
    import soundfile as sf
    script, out = read_json(argv[0]), argv[1]
    os.makedirs(out, exist_ok=True)
    lead = voices.get("lead_in_s", 0.15)
    cache = os.path.join(REPO, "out", "cache", "gemini")
    beats = script["beats"]
    total = sum(float(b.get("seconds", 3.0)) for b in beats)
    mix = np.zeros(int((total + 1) * SR_OUT), dtype=np.float32)
    t, words = 0.0, []
    takes, repair = None, set()
    vtags = [""] * len(beats)
    per_line_ok = bool(cfg.get("per_line_fallback"))
    if cfg.get("mode", "conversation") == "conversation":
        quiet = script.get("music_mood") in ("reflective",)
        tagged = [dict(b, _quiet=quiet) for b in beats]
        for b, tg in zip(tagged, inline_tags(cfg, tagged)):
            b["_vtag"] = tg
        vtags = [b["_vtag"] for b in tagged]
        # owner, 8 Dec 2026 ("subtitles don't match with voice"): a cut between two lines of the SAME speaker can only be
        # guessed from pause lengths, and a wrong guess puts one line's words under the other line's subtitle. So the
        # shared take holds only lines that start with a change of speaker (every cut is then checked by the voice's
        # pitch); a line that follows the same speaker is voiced on its own - its audio is that line, nothing else.
        conv = [i for i, b in enumerate(tagged) if i == 0 or not per_line_ok
                or b.get("speaker") != tagged[i - 1].get("speaker")]
        try:
            if len(conv) < 2:
                raise SplitError("one speaker only")
            a, sr = conversation(cfg, [tagged[i] for i in conv], cache)
            issues = [] if per_line_ok else None
            cut = [resample(trim(s), sr) for s in split_turns(a, sr, [tagged[i] for i in conv], issues=issues)]
            takes = {i: cut[k] for k, i in enumerate(conv)}
            repair = set(conv[k] for k in (issues or []))
            if len(repair) > MAX_REPAIR:
                print("  gemini: 1 request, %d suspect lines - every line on its own" % len(repair))
                takes, repair = None, set()
            else:
                solo = [i + 1 for i in range(len(tagged)) if i not in takes]
                print("  gemini: 1 request, %d lines%s%s" % (len(takes), (", same-speaker lines %s on their own" % solo) if solo else "",
                                                            (", re-voicing lines %s on their own" % [i + 1 for i in sorted(repair)]) if repair else ""))
        except SplitError as e:
            print("gemini conversation: %s" % e)
            if not per_line_ok:
                return 2
            print("  every line on its own")
    for i, b in enumerate(beats):
        sec = float(b.get("seconds", 3.0))
        who = b.get("speaker", "narrator")
        voice = cfg["voices"].get(who, cfg["voices"]["narrator"])
        expr = (b.get("expr") or {}).get(who, "smile")
        extra = cfg.get("cta_style", "") if b.get("card") in ("cta", "pitch") else ""
        room = sec - lead - TAIL
        style = direction(cfg, who, expr, extra)
        own = takes is None or i in repair or i not in takes
        if not own:
            a = takes[i]
            if len(a) / SR_OUT > room * MAX_STRETCH and per_line_ok:      # too long even sped up: this line alone, quick
                print("  beat %d: conversation take %.2f s for %.2f s - re-voiced on its own" % (i + 1, len(a) / SR_OUT, room))
                own = True
        if own:
            a, sr = synth(cfg, b["line"], voice, style, cache)
            a = resample(trim(a), sr)
            want = 0.14 * _weight(b["line"])                   # ~ seconds this line takes at a normal pace
            if not 0.4 * want <= len(a) / SR_OUT <= 2.4 * want + 0.6:      # far too long / short: not just this line - once more
                print("  beat %d: own take %.2f s for a ~%.2f s line - asking again" % (i + 1, len(a) / SR_OUT, want))
                a2, sr2 = synth(cfg, b["line"], voice, style + ", say only these words", cache)
                a2 = resample(trim(a2), sr2)
                if abs(len(a2) / SR_OUT - want) < abs(len(a) / SR_OUT - want):
                    a = a2
            if len(a) / SR_OUT > room * 1.12:                 # a slow take: ask once for a quicker one
                a2, sr2 = synth(cfg, b["line"], voice, direction(cfg, who, expr, "quick, snappy pace"), cache)
                a2 = resample(trim(a2), sr2)
                if len(a2) < len(a):
                    a = a2
        dur = len(a) / SR_OUT
        speed = 1.0
        if dur > room:
            speed = dur / room + 0.01
            if speed > MAX_STRETCH:
                print("beat %d: Gemini take %.2f s, beat has %.2f s - shorten the line or lengthen the beat" % (i + 1, dur, room))
                return 2
            a = stretch(a, speed)
            dur = len(a) / SR_OUT
        peak = float(np.max(np.abs(a))) or 1.0
        a = a / peak * 0.9                                                 # every take at the same level
        s0 = int((t + lead) * SR_OUT)
        mix[s0:s0 + len(a)] += a
        for w in align_words(b["line"], a, SR_OUT, t + lead, lead_sound=1.0 if (vtags[i] and not own) else 0.0):
            w["beat"] = i
            words.append(w)
        print("  beat %d  %.2f/%.2f s  x%.2f  %s [%s]%s  %s" % (i + 1, dur, sec, speed, voice, expr, " (own take)" if own and takes is not None else "", b["line"]))
        t += sec
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix / peak * 0.89
    wav = os.path.join(out, "voice.wav")
    sf.write(wav, np.stack([mix, mix], axis=1), SR_OUT)
    write_json(os.path.join(out, "words.json"), words)
    print("voice hi (gemini %s): %d words -> %s" % (cfg["model"], len(words), wav))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
