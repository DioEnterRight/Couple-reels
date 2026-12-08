"""Voice for one script (one language): every beat's line is spoken inside its beat, with real word timings.

  pip install edge-tts
  python3 tools/voice.py script.json out/<id>/      ->  out/<id>/voice.wav + words.json
  python3 tools/make_plan.py script.json out/<id>/plan.json --fixed-timing --words out/<id>/words.json --voice out/<id>/voice.wav

Beats keep their script `seconds` (shared picture for EN + HI); a line longer than its beat fails in make_plan.py.
Voices: data/voices.json. Hindi lines are Devanagari only (validate.py), so the Hindi voice never spells Latin letters.
NOTE: edge-tts needs internet; it was not reachable from the build sandbox, so this tool is untested here.
"""
import asyncio
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, read_json, write_json  # noqa: E402


async def speak(text, voice, rate, mp3):
    import edge_tts
    try:
        comm = edge_tts.Communicate(text, voice, rate=rate, boundary="WordBoundary")
    except TypeError:                       # older edge-tts sends word boundaries by default
        comm = edge_tts.Communicate(text, voice, rate=rate)
    words = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"word": ch["text"], "start": ch["offset"] / 1e7, "end": (ch["offset"] + ch["duration"]) / 1e7})
    return words


def say(text, voice, rate, mp3, tries=6):
    """edge-tts drops a connection now and then (8 Dec 2026: "closed the connection before sending any audio" sent a
    reel to the robotic offline voice): try again with a growing pause before giving up"""
    for n in range(tries):
        try:
            ws = asyncio.run(speak(text, voice, rate, mp3))
            if os.path.getsize(mp3) > 0:
                return ws
            raise RuntimeError("no audio")
        except Exception as e:                       # edge_tts raises its own classes; any failure is retried
            if n == tries - 1:
                raise
            wait = 3 * 2 ** n
            print("  edge-tts: %s - retry in %d s" % (str(e)[:100], wait), file=sys.stderr)
            time.sleep(wait)


def main(argv):
    script, out = read_json(argv[0]), argv[1]
    os.makedirs(out, exist_ok=True)
    cfg = load("voices")
    vc = cfg[script["lang"]]
    tmp = tempfile.mkdtemp(prefix="voice_")
    t, words, inputs, delays = 0.0, [], [], []
    for i, b in enumerate(script["beats"]):
        voice = vc.get(b.get("speaker", "narrator"), vc["narrator"])
        mp3 = os.path.join(tmp, "b%02d.mp3" % i)
        ws = say(b["line"], voice, vc.get("rate", "+0%"), mp3)
        start = t + cfg.get("lead_in_s", 0.15)
        for w in ws:
            words.append({"word": w["word"], "start": round(start + w["start"], 3), "end": round(start + w["end"], 3), "beat": i})
        inputs += ["-i", mp3]
        delays.append(int(start * 1000))
        t += float(b.get("seconds", 3.0))
    filt = ";".join("[%d:a]aresample=48000,adelay=%d|%d[a%d]" % (i, d, d, i) for i, d in enumerate(delays))
    filt += ";" + "".join("[a%d]" % i for i in range(len(delays))) + "amix=inputs=%d:normalize=0[out]" % len(delays)
    wav = os.path.join(out, "voice.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", filt, "-map", "[out]", "-ac", "2", wav], check=True)
    write_json(os.path.join(out, "words.json"), words)
    print("voice %s: %d words -> %s" % (script["lang"], len(words), wav))


if __name__ == "__main__":
    main(sys.argv[1:])
