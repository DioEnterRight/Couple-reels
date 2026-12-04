"""Gemini Flash TTS voices (Google AI Studio API key) - the main voice for the Hinglish reels.

  export GEMINI_API_KEY=...                       # aistudio.google.com -> Get API key (GitHub: repo secret GEMINI_API_KEY)
  python3 tools/voice_gemini.py content/<date>/<reel>.hi.script.json out/<id>/      # -> voice.wav + words.json

Each beat is one request: the Devanagari `line` (Hinglish as spoken), the speaker's own voice (Vidhi / Abhishek, set in
data/voices.json -> gemini) and an acting direction built from the speaker's expression in that beat ("teasing and
playful", "shy, a little embarrassed"...). Gemini acts the line; the code then trims the silence, places it inside its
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
from voice_local import SR_OUT, TAIL, est_words, resample, trim  # noqa: E402

BASE = os.environ.get("GEMINI_API_BASE", "https://generativelanguage.googleapis.com/v1beta")
MAX_STRETCH = 1.3


class TTSError(Exception):
    pass


def key():
    k = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not k:
        raise TTSError("GEMINI_API_KEY is not set (aistudio.google.com -> Get API key; on GitHub: Settings -> Secrets -> "
                       "Actions -> GEMINI_API_KEY)")
    return k


def post(url, body, tries=5):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8")
    for n in range(tries):
        req = urllib.request.Request(url, data=data, method="POST",
                                     headers={"Content-Type": "application/json", "x-goog-api-key": key()})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:400]
            if e.code in (429, 500, 502, 503, 504) and n < tries - 1:          # rate limit / busy: wait and retry
                wait = float(e.headers.get("Retry-After") or 0) or min(60, 4 * 2 ** n)
                print("    gemini %d, retry in %.0f s" % (e.code, wait))
                time.sleep(wait)
                continue
            raise TTSError("HTTP %d: %s" % (e.code, msg))
        except (urllib.error.URLError, TimeoutError) as e:
            if n < tries - 1:
                time.sleep(3 * (n + 1))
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
    return ", ".join(x for x in (base, mood, extra) if x)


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


def main(argv):
    import soundfile as sf
    script, out = read_json(argv[0]), argv[1]
    os.makedirs(out, exist_ok=True)
    voices = load("voices")
    cfg = dict(voices["gemini"])
    lead = voices.get("lead_in_s", 0.15)
    cache = os.path.join(REPO, "out", "cache", "gemini")
    beats = script["beats"]
    total = sum(float(b.get("seconds", 3.0)) for b in beats)
    mix = np.zeros(int((total + 1) * SR_OUT), dtype=np.float32)
    t, words = 0.0, []
    try:
        for i, b in enumerate(beats):
            sec = float(b.get("seconds", 3.0))
            who = b.get("speaker", "narrator")
            voice = cfg["voices"].get(who, cfg["voices"]["narrator"])
            expr = (b.get("expr") or {}).get(who, "smile")
            extra = cfg.get("cta_style", "") if b.get("card") == "cta" else ""
            room = sec - lead - TAIL
            style = direction(cfg, who, expr, extra)
            a, sr = synth(cfg, b["line"], voice, style, cache)
            a = resample(trim(a), sr)
            if len(a) / SR_OUT > room * 1.12:                                  # a slow take: ask once for a quicker one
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
            for w in est_words(b["line"], t + lead, dur):
                w["beat"] = i
                words.append(w)
            print("  beat %d  %.2f/%.2f s  x%.2f  %s [%s]  %s" % (i + 1, dur, sec, speed, voice, expr, b["line"]))
            t += sec
    except TTSError as e:
        print("gemini: %s" % e)
        return 2
    peak = float(np.max(np.abs(mix))) or 1.0
    mix = mix / peak * 0.89
    wav = os.path.join(out, "voice.wav")
    sf.write(wav, np.stack([mix, mix], axis=1), SR_OUT)
    write_json(os.path.join(out, "words.json"), words)
    print("voice hi (gemini %s): %d words -> %s" % (cfg["model"], len(words), wav))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
