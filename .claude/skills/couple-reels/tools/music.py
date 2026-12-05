#!/usr/bin/env python3
"""Original background music, made in code: every reel gets its own track, timed to the reel.

  python3 tools/music.py track out/<id>/script.json out/<id>/music.wav [--plan out/<id>/plan.json]
  python3 tools/music.py onto  reel.mp4 plan.json out.mp4        # add music to a finished reel (video is copied as is)
  python3 tools/music.py demo  <mood> out.wav [--seconds 30]

No samples and no stock tracks: drums (dhol, tabla, kick, clap), harmonium, shehnai, flute, santoor, strings, electric
piano and bass are synthesised here (numpy + scipy), so there is nothing to license and nothing for Instagram to claim.
The mood follows the look (data/looks.json music_mood) or the casual set (data/music.json casual).

Timed to the story: the groove starts on the hook, drops out for a beat when a punchline cuts to the listener's
reaction (`react` shots: comic pause), and resolves on a tonic hit at the end card. The key, melody and small groove
details come from the video id, so two reels never share a track. finish.py ducks it under the voice.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import load, read_json  # noqa: E402

SR = 44100
SCALES = {"major": [0, 2, 4, 5, 7, 9, 11], "minor": [0, 2, 3, 5, 7, 8, 10],
          "kafi": [0, 2, 3, 5, 7, 9, 10], "khamaj": [0, 2, 4, 5, 7, 9, 10]}
VEL = {".": 0.0, "o": 0.45, "x": 0.75, "X": 1.0}
_rng = np.random.default_rng(7)


# ------------------------------------------------------------------------------------------------ dsp helpers
def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def _sos(kind, f, order=2):
    if kind == "band":
        lo, hi = f
        return butter(order, [max(20, lo) / (SR / 2), min(hi, SR / 2 - 100) / (SR / 2)], "band", output="sos")
    return butter(order, min(f, SR / 2 - 100) / (SR / 2), kind, output="sos")


def lp(x, f, o=2):
    return sosfilt(_sos("low", f, o), x)


def hp(x, f, o=2):
    return sosfilt(_sos("high", f, o), x)


def bp(x, lo, hi, o=2):
    return sosfilt(_sos("band", (lo, hi), o), x)


def noise(n):
    return _rng.standard_normal(n)


def tt(sec):
    return np.arange(int(sec * SR)) / SR


def adsr(n, a=0.005, d=0.1, s=0.7, r=0.08, hold=None):
    """attack / decay / sustain over `hold` seconds, then release; length n samples"""
    t = np.arange(n) / SR
    hold = n / SR - r if hold is None else hold
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip(1 - (t - hold) / max(r, 1e-4), 0, 1)
    return e * np.where(t > hold, rel, 1.0)


# ------------------------------------------------------------------------------------------------ drums
def kick():
    t = tt(0.45)
    f = 46 + 100 * np.exp(-t / 0.032)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.17)
    y += hp(noise(len(t)), 1800) * np.exp(-t / 0.004) * 0.25
    return np.tanh(1.6 * y) * 0.95


def clap():
    t = tt(0.3)
    n = bp(noise(len(t)), 900, 5200)
    e = np.zeros(len(t))
    for k, d in enumerate((0.0, 0.011, 0.023)):
        e += (t >= d) * np.exp(-np.clip(t - d, 0, None) / (0.006 if k < 2 else 0.07))
    return n * e * 0.5


def rim():
    t = tt(0.12)
    return (np.sin(2 * np.pi * 1750 * t) * np.exp(-t / 0.012) + bp(noise(len(t)), 2000, 7000) * np.exp(-t / 0.008)) * 0.45


def hat(open_=False):
    t = tt(0.35 if open_ else 0.08)
    return hp(noise(len(t)), 7000, 4) * np.exp(-t / (0.16 if open_ else 0.022)) * (0.16 if open_ else 0.2)


def shaker():
    t = tt(0.1)
    e = np.minimum(t / 0.012, 1) * np.exp(-t / 0.035)
    return bp(noise(len(t)), 4500, 12000) * e * 0.3


def membrane(f0, ratios, amps, decay, sec=0.6, slap=0.2, glide=0.0):
    t = tt(sec)
    f = f0 * (1 + glide * (1 - np.exp(-t / 0.05)))
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = sum(a * np.sin(r * ph) * np.exp(-t / (decay / (1 + 0.6 * i))) for i, (r, a) in enumerate(zip(ratios, amps)))
    y += lp(noise(len(t)), 1800) * np.exp(-t / 0.006) * slap
    return y


def mixs(*parts):
    """sum arrays of different lengths (zero-padded)"""
    out = np.zeros(max(len(p) for p in parts))
    for p in parts:
        out[:len(p)] += p
    return out


def dha():          # dhol bass head (+ a touch of the stick side)
    return mixs(np.tanh(1.3 * membrane(78, [1, 1.5, 2.0], [1, 0.3, 0.12], 0.32, glide=-0.15)) * 0.9, na() * 0.25)


def na():           # dhol treble side (thin stick)
    return membrane(340, [1, 1.59, 2.14, 2.65], [1, 0.5, 0.35, 0.2], 0.08, 0.3, slap=0.5) * 0.45


def ge():           # rising bass stroke (gamak)
    return membrane(70, [1, 2], [1, 0.2], 0.35, glide=0.45) * 0.7


def tabla(f0, ring):
    return membrane(f0, [1, 2, 3, 4, 5], [1, 0.6, 0.4, 0.25, 0.12], ring, 0.7, slap=0.15) * 0.4


# ------------------------------------------------------------------------------------------------ pitched voices
def ks(f, sec, bright=0.6, decay=0.996):
    """Karplus-Strong plucked string (santoor / guitar / pizzicato), fractional-delay tuned"""
    n_tot = int(sec * SR)
    D = SR / f - 0.5                         # the 2-tap average adds half a sample of delay
    N = max(2, int(D))
    fr = D - N
    exc = noise(N + 1)
    exc = bright * exc + (1 - bright) * lp(exc, f * 3)
    y = np.zeros(n_tot + N + 3)
    y[2:N + 3] = exc
    i = N + 3
    while i < len(y):
        m = min(N, len(y) - i)
        a0 = 0.5 * (y[i - N:i - N + m] + y[i - N - 1:i - N - 1 + m])
        a1 = 0.5 * (y[i - N - 1:i - N - 1 + m] + y[i - N - 2:i - N - 2 + m])
        y[i:i + m] = decay * ((1 - fr) * a0 + fr * a1)
        i += m
    out = y[2:n_tot + 2]
    return out / (np.max(np.abs(out[:N * 4])) + 1e-9)


def additive(f, sec, amps, detune_c=0.0, vib=(0, 0)):
    t = tt(sec)
    fr = f * 2 ** ((detune_c + vib[1] * np.sin(2 * np.pi * vib[0] * t) * np.minimum(t / 0.3, 1)) / 1200.0)
    ph = 2 * np.pi * np.cumsum(fr) / SR
    return sum(a * np.sin((k + 1) * ph) for k, a in enumerate(amps) if (k + 1) * f < SR / 2.3)


def saw_amps(n=16):
    return [1.0 / k for k in range(1, n + 1)]


FORMANTS = {"a": ((800, 90), (1200, 100), (2650, 130)), "o": ((560, 80), (900, 90), (2500, 130)),
            "u": ((340, 70), (820, 90), (2400, 130)), "e": ((480, 80), (1900, 110), (2700, 130))}


def formant(x, vowel, scale=1.1):
    """a vowel: the source through three resonances (a sung 'aah' / 'ooh' - original, synthesised)"""
    out = np.zeros_like(x)
    for k, (f, bw) in enumerate(FORMANTS[vowel]):
        out += (1.0, 0.6, 0.3)[k] * bp(x, f * scale - bw, f * scale + bw)
    return out


def voice_src(f, L, detune_c=0.0, vib=(5.2, 14.0)):
    amps = [1.0 / k ** 1.5 for k in range(1, max(2, int(4200 / f)))]
    return additive(f, L, amps, detune_c, vib) + 0.04 * noise(int(L * SR))[:len(tt(L))]


_NOTES = {}


def note(inst, m, sec, vel=1.0):
    """one note of a pitched instrument -> mono array (includes its release tail); cached"""
    key = (inst, m, round(sec, 3))
    if key not in _NOTES:
        if len(_NOTES) > 4000:
            _NOTES.clear()
        _NOTES[key] = _note(inst, m, sec)
    return _NOTES[key] * vel


def _note(inst, m, sec):
    f = hz(m)
    if inst in ("choir_aah", "choir_ooh"):           # a small synthesised choir: three voices, vibrato, breath
        L = sec + 0.45
        v = "a" if inst == "choir_aah" else "u"
        y = sum(formant(voice_src(f, L, d, (5.0 + 0.3 * i, 12.0)), v) for i, d in enumerate((-7, 0, 7)))
        return lp(y * adsr(len(tt(L)), 0.28, 0.4, 0.9, 0.4, hold=sec), 5000) * 1.6
    if inst == "vox":                                # vocal chop: a short sung 'ah' on the off-beat
        L = min(sec, 0.22) + 0.06
        y = formant(voice_src(f, L, 0, (0, 0)), "a" if m % 2 else "o")
        return y * adsr(len(tt(L)), 0.008, 0.08, 0.6, 0.05, hold=L - 0.06) * 1.8
    if inst in ("pluck", "pluck_lead"):
        y = ks(f, sec + 0.6, 0.75, 0.994) * adsr(int((sec + 0.6) * SR), 0.002, 0.25, 0.5, 0.15, hold=sec)
    elif inst == "pizz":
        y = ks(f, 0.5, 0.5, 0.985)
    elif inst == "santoor":
        y = 0.6 * ks(f, 1.4, 0.95, 0.997) + 0.4 * ks(f * 1.003, 1.4, 0.95, 0.997)
    elif inst == "harmonium":
        L = sec + 0.15
        amps = [1.0 / k ** 1.05 for k in range(1, 11)]
        y = (additive(f, L, amps, -3) + additive(f, L, amps, +3)) * adsr(int(L * SR), 0.05, 0.2, 0.85, 0.12, hold=sec)
        y = lp(y, 3200)
    elif inst in ("pad", "strings"):
        L = sec + 0.5
        v = (5.0, 6.0) if inst == "strings" else (0, 0)
        y = sum(additive(f, L, saw_amps(14), d, v) for d in (-8, 0, 8))
        y = lp(y * adsr(int(L * SR), 0.3 if inst == "strings" else 0.2, 0.5, 0.9, 0.45, hold=sec), 2200)
    elif inst == "brass":
        L = sec + 0.12
        y = sum(additive(f, L, saw_amps(18), d) for d in (-6, 6)) * adsr(int(L * SR), 0.012, 0.12, 0.55, 0.1, hold=sec)
        y = lp(y, 2800)
    elif inst == "ep":                       # FM electric piano
        L = sec + 0.6
        t = tt(L)
        idx = 1.6 * np.exp(-t / 0.25) + 0.25
        y = np.sin(2 * np.pi * f * t + idx * np.sin(2 * np.pi * f * t))
        y += 0.06 * np.sin(2 * np.pi * f * 7 * t) * np.exp(-t / 0.05)
        y *= np.exp(-t / 1.4) * adsr(len(t), 0.002, 1, 1, 0.25, hold=sec)
    elif inst == "bell":
        t = tt(1.4)
        y = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t / 0.12)) * np.exp(-t / 0.45)
    elif inst in ("bass", "sub"):
        L = sec + 0.08
        t = tt(L)
        y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
        y = np.tanh(1.8 * y) * adsr(len(t), 0.004, 0.25, 0.75, 0.06, hold=sec)
    else:
        raise ValueError(inst)
    return y


def legato(inst, notes, n_total):
    """flute / shehnai / synth lead: one continuous voice with glides (meend) and vibrato"""
    f = np.zeros(n_total)
    amp = np.zeros(n_total)
    last = None
    for (st, du, m) in notes:
        a, b = int(st * SR), min(n_total, int((st + du) * SR))
        if b <= a:
            continue
        tgt = hz(m)
        seg = np.full(b - a, tgt)
        if last is not None and abs(st - last[0]) < 0.06:      # slur from the previous note
            g = min(b - a, int(0.07 * SR))
            seg[:g] = last[1] + (tgt - last[1]) * (1 - np.exp(-np.arange(g) / (0.018 * SR)))
        tn = np.arange(b - a) / SR
        depth = {"shehnai": 22, "flute": 14, "synth_lead": 10, "hum": 16}[inst]
        seg = seg * 2 ** (depth * np.sin(2 * np.pi * 5.4 * tn) * np.clip((tn - 0.18) / 0.25, 0, 1) / 1200)
        f[a:b] = seg
        e = np.minimum(tn / 0.045, 1) * np.clip((du - tn) / 0.09, 0, 1) * (0.85 + 0.15 * np.exp(-tn / 0.2))
        amp[a:b] = np.maximum(amp[a:b], e)
        last = (st + du, tgt)
    f = np.where(f > 0, f, 440.0)
    ph = 2 * np.pi * np.cumsum(f) / SR
    fm = float(np.median(f[amp > 0])) if np.any(amp > 0) else 440.0
    if inst == "flute":
        y = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph) + 0.04 * np.sin(4 * ph)
        y += bp(noise(n_total), 1200, 4500) * 0.06
    elif inst == "shehnai":
        g = lambda x, c, w: math.exp(-((x - c) / w) ** 2)
        amps = [(1 / k ** 0.5) * (0.35 + 2.4 * g(k * fm, 1250, 450) + 1.4 * g(k * fm, 2700, 700)) for k in range(1, 16)]
        y = sum(a * np.sin((k + 1) * ph) for k, a in enumerate(amps) if (k + 1) * fm < 9000)
        y = y / max(amps) * 0.6 + bp(noise(n_total), 1500, 3500) * 0.02
    elif inst == "hum":                      # a hummed melody ('mm-mm', then an open 'ooh'): her voice, no words
        y = sum(np.sin(k * ph) / k ** 1.4 for k in range(1, 16) if k * fm < 6000)
        y = formant(y, "u", 1.15) * 1.8 + lp(y, 900) * 0.3 + 0.02 * bp(noise(n_total), 2000, 6000)
    else:                                    # synth_lead: soft square
        y = sum(np.sin(k * ph) / k for k in (1, 3, 5, 7, 9))
        y = lp(y, 3000)
    return y * amp


def drum(name):
    return {"kick": kick, "clap": clap, "rim": rim, "hat": hat, "ohat": lambda: hat(True), "shaker": shaker,
            "dha": dha, "na": na, "ge": ge,
            "t_dha": lambda: mixs(tabla(SA[0], 0.3), ge() * 0.6), "t_ge": lambda: ge() * 0.7, "t_na": lambda: tabla(SA[0], 0.22),
            "t_ti": lambda: tabla(SA[0] * 1.5, 0.05), "t_dhi": lambda: mixs(tabla(SA[0], 0.45), ge() * 0.5)}[name]()


SA = [261.6]                                 # tabla tuned to the key's Sa (set per track)


# ------------------------------------------------------------------------------------------------ composition
def chord_notes(scale, root, deg, sevenths=False):
    k = 4 if sevenths else 3
    return [root + scale[(deg + 2 * i) % 7] + 12 * ((deg + 2 * i) // 7) for i in range(k)]


def voice_lead(prev, ch, lo=55, hi=70):
    """put the chord in the 55-70 range, closest to the previous voicing"""
    best = None
    for shift in (-24, -12, 0, 12):
        v = sorted(n + shift for n in ch)
        if v[0] < lo or v[-1] > hi + 4:
            continue
        cost = sum(abs(a - b) for a, b in zip(v, prev)) if prev else abs(v[0] - 60)
        if best is None or cost < best[0]:
            best = (cost, v)
    return best[1] if best else sorted(ch)


def melody(rnd, scale, root, chords_per_bar, mid, bars, beat):
    """motif-based tune: 2-bar phrases A A' B A'', chord tones on strong beats, steps in between"""
    pool = [root + s + 12 * o for o in range(-2, 4) for s in scale]
    pool = sorted(p for p in pool if mid - 8 <= p <= mid + 10)
    cells = [[4], [2, 2], [3, 1], [1, 1, 2], [2, 1, 1], [6, 2], [2, 2, 4], [8]]

    def rhythm():
        r, s = [], 0
        while s < 28:
            c = list(rnd.choice(cells))
            if s + sum(c) > 28:
                c = [28 - s]
            r += c
            s += sum(c)
        return r + [4]                                       # the phrase ends on a held note / breath

    def pitches(rh, start_bar, base=None):
        out, cur, s = [], base or min(pool, key=lambda p: abs(p - mid)), 0
        for i, d in enumerate(rh):
            bar = start_bar + s // 16
            ch = chords_per_bar[bar % len(chords_per_bar)]
            strong = s % 8 == 0
            if strong or i == len(rh) - 1:
                cands = [p for p in pool if (p - root) % 12 in [(c - root) % 12 for c in ch]]
                cur = min(cands, key=lambda p: abs(p - cur) + rnd.random() * 2.5)
            else:
                k = pool.index(min(pool, key=lambda p: abs(p - cur)))
                step = rnd.choice([-2, -1, -1, 1, 1, 2]) if s < 16 else rnd.choice([-2, -1, -1, -1, 1, 2])
                cur = pool[max(0, min(len(pool) - 1, k + step))]
            out.append(cur)
            s += d
        return out

    A, B = rhythm(), rhythm()
    plan, notes = ["A", "A", "B", "A"], []
    for ph in range(int(math.ceil(bars / 2))):
        sb = ph * 2
        rh = A if plan[ph % 4] == "A" else B
        ps = pitches(rh, sb)
        s = 0
        for d, p in zip(rh, ps):
            if s < 32:
                notes.append((sb * 4 * beat + s * beat / 4, d * beat / 4 * 0.95, p, ph))
            s += d
    return notes


def windows_from_plan(plan):
    react = [(s["start"], s["end"]) for s in plan.get("shots", []) if s.get("react")]
    end_card = next((o["start"] for o in plan.get("overlays", []) if o["kind"] == "end_card"), plan["seconds"] - 2)
    return react, end_card


def compose(mood_name, seconds, seed, react=(), end_card=None):
    cfg = load("music")
    M = cfg["moods"][mood_name]
    rnd = __import__("random").Random(seed)
    global _rng
    _rng = np.random.default_rng(int(hashlib.md5(str(seed).encode()).hexdigest()[:8], 16))
    bpm = M["bpm"] * (1 + rnd.uniform(-0.03, 0.03))
    beat, step = 60.0 / bpm, 60.0 / bpm / 4
    bar = 4 * beat
    root = rnd.choice(M["keys"])
    SA[0] = hz(root + 12 if root < 60 else root)
    scale = SCALES[M["scale"]]
    n = int((seconds + 0.5) * SR)
    # the ending: a tonic hit on a beat, ~1.2-1.6 s before the end (lets it ring under the end card)
    end_t = math.floor((seconds - 1.3) / beat) * beat
    if end_card is not None and end_t < end_card - 0.2:
        end_t = math.ceil((end_card - 0.2) / beat) * beat
    end_t = min(end_t, seconds - 0.8)
    bars = int(math.ceil(end_t / bar)) + 1
    degs = M["degrees"]
    swing = M.get("swing", 0.0)
    st = {k: np.zeros(n) for k in ("drums", "bass", "comp", "pad", "arp", "lead", "drone", "vox")}

    def at(stem, t, y, g=1.0):
        a = int(t * SR)
        if a >= n or t >= end_t + 0.02 and stem not in ("hit",):
            return
        b = min(n, a + len(y))
        st[stem][a:b] += y[:b - a] * g

    def step_t(b, s):
        return b * bar + s * step + (swing * step if s % 2 else 0.0)

    cache = {}
    # drums
    for b in range(bars):
        for name, row in M["drums"].items():
            for s, ch in enumerate(row):
                v = VEL[ch]
                if not v:
                    continue
                if b == 0 and name in ("kick", "dha", "t_dha") and s >= 8 and rnd.random() < 0.3:
                    continue
                if b % 4 == 3 and s >= 12 and name in ("clap", "na", "t_na") and rnd.random() < 0.5:
                    v *= 1.2                                  # small fill into the next phrase
                key = name
                if key not in cache:
                    cache[key] = drum(name)
                at("drums", step_t(b, s), cache[key], v * (0.9 + 0.2 * rnd.random()))
    # harmony
    prev = None
    voicings = []
    for b in range(bars):
        d = degs[b % len(degs)]
        ch = chord_notes(scale, root, d, M.get("sevenths", False))
        v = voice_lead(prev, ch)
        prev = v
        voicings.append((d, v, root + scale[d % 7]))
    for b, (d, v, r) in enumerate(voicings):
        t0 = b * bar
        bass_root = r - 24 if r - 24 >= 36 else r - 12
        for (s, iv, ln) in M["bass"]:
            at("bass", step_t(b, s), note("bass", bass_root + iv, ln * step * 0.95), 0.9)
        cp = M["comp"]
        if cp.get("inst"):
            for s in cp["steps"]:
                for m in v:
                    at("comp", step_t(b, s), note(cp["inst"], m, cp["len"] * step), 0.33)
        if M.get("pad"):
            for m in v:
                at("pad", t0, note(M["pad"], m, bar), 0.25)
        if M.get("arp"):
            seq = v + [v[1] + 12]
            for k in range(8):
                at("arp", step_t(b, 2 * k), note(M["arp"], seq[k % len(seq)] + 12, 2 * step), 0.35 if k % 2 == 0 else 0.25)
        voc = M.get("vocal")                              # vocals: a soft choir 'ooh / aah', or sung 'ah' chops
        if voc and voc["inst"].startswith("choir") and b % voc.get("every", 1) == 0:
            for m in v:
                at("vox", t0, note(voc["inst"], m + voc.get("octave", 0), bar * voc.get("every", 1) * 0.98), 0.3)
        elif voc and voc["inst"] == "vox" and b >= voc.get("from_bar", 1):
            for k, s_ in enumerate(voc["steps"]):
                at("vox", step_t(b, s_), note("vox", v[(k + b) % len(v)] + 12, 2 * step), 0.45)
        if M.get("drone") and b % 1 == 0:
            for k, iv in enumerate((7, 12, 12, 0)):
                at("drone", t0 + k * beat, ks(hz(root - 12 + iv), 2.5, 0.4, 0.9993) * np.tanh(1.0), 0.5)
    # melody: phrases on in the hook, then every other 2 bars (room for the dialogue), and the last phrase
    lead = M["lead"]
    mel = melody(rnd, scale, root, [v for (_, v, _) in voicings], M["lead_mid"], bars, beat)
    last_ph = max([p for (_, _, _, p) in mel] or [0])
    mel = [(s, d, m) for (s, d, m, p) in mel if (p % 2 == 0 or p == last_ph) and s < end_t - 0.05]
    if lead in ("flute", "shehnai", "synth_lead", "hum"):
        st["lead"] += legato(lead, [(s, min(d, end_t - s), m) for (s, d, m) in mel], n)
    else:
        for (s, d, m) in mel:
            at("lead", s, note(lead, m, d), 0.5)
    # the ending hit: everything before it stops cleanly, then tonic chord + low root + a big drum, ringing out
    k_end, f_end = int(end_t * SR), int(0.06 * SR)
    for k in st:
        st[k][k_end:k_end + f_end] *= np.linspace(1, 0, len(st[k][k_end:k_end + f_end]))
        st[k][k_end + f_end:] = 0
    v_end, r_end = voice_lead(prev, chord_notes(scale, root, 0)), root
    hit = {"comp": M["comp"].get("inst") or M.get("pad") or "harmonium"}
    a = int(end_t * SR)
    for m in v_end:
        y = note(hit["comp"] if hit["comp"] not in ("pizz",) else "pluck", m, 1.2)
        st["comp"][a:a + len(y)] += y[:max(0, n - a)] * 0.33
        if M.get("pad"):
            y = note(M["pad"], m, 1.4)
            st["pad"][a:a + len(y)] += y[:max(0, n - a)] * 0.25
    yb = note("bass", (r_end - 24 if r_end - 24 >= 36 else r_end - 12), 1.3)
    st["bass"][a:a + len(yb)] += yb[:max(0, n - a)]
    big = cache.get("kick") if "kick" in M["drums"] else dha() if "dha" in M["drums"] else drum("t_dhi")
    st["drums"][a:a + len(big)] += big[:max(0, n - a)] * 1.1
    if lead in ("flute", "shehnai", "synth_lead", "hum"):
        st["lead"] += legato(lead, [(end_t, 1.2, root + 12 if root + 12 <= M["lead_mid"] + 6 else root)], n) * 0.8
    # comic pauses: the groove drops out while a punchline cuts to the listener's face
    gate = np.ones(n)
    for (s, e) in react:
        a, b = int((s + 0.05) * SR), int((e - 0.05) * SR)
        if b - a < int(0.3 * SR) or s >= end_t:
            continue
        r = int(0.03 * SR)
        g = np.ones(n)
        g[a:b] = 0.12
        g[a:a + r] = np.linspace(1, 0.12, r)
        g[b - r:b] = np.linspace(0.12, 1, r)
        gate = np.minimum(gate, g)
    for k in ("drums", "bass", "lead", "arp", "vox"):
        st[k] *= gate
    # mix: per-stem gain, a little width, a short room reverb on the melodic parts
    mix = M["mix"]
    pan = {"drums": 0.0, "bass": 0.0, "comp": -0.25, "pad": 0.2, "arp": 0.35, "lead": 0.1, "drone": -0.3, "vox": -0.15}
    L, R = np.zeros(n), np.zeros(n)
    send = np.zeros(n)
    for k, y in st.items():
        g = 10 ** (mix.get(k, -16 if k == "vox" else -12) / 20.0)
        p = pan[k]
        L += y * g * math.cos((p + 1) * math.pi / 4)
        R += y * g * math.sin((p + 1) * math.pi / 4)
        if k in ("comp", "pad", "arp", "lead", "drone", "vox"):
            send += y * g * (1.6 if k == "vox" else 1.0)
    ir_t = tt(1.6)
    ir = noise(len(ir_t)) * np.exp(-ir_t / 0.38)
    ir = lp(ir, 5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = fftconvolve(send, ir)[:n] * M.get("reverb", 0.15) * 2.2
    wet2 = fftconvolve(send, np.roll(ir, 211))[:n] * M.get("reverb", 0.15) * 2.2
    L, R = L + wet, R + wet2
    out = np.stack([L, R], axis=1)
    out = hp(out.T, 30).T                                    # no rumble
    if M.get("master_lp"):
        out = lp(out.T, M["master_lp"]).T                    # lo-fi warmth
    rms = np.sqrt(np.mean(out ** 2)) + 1e-9
    out = out * (10 ** (-18 / 20) / rms)                     # -18 dBFS RMS bed
    out = np.tanh(out * 1.2) / 1.2                           # soft peak control
    fade = int(0.012 * SR)
    out[:fade] *= np.linspace(0, 1, fade)[:, None]
    tail = int(0.4 * SR)
    out[n - tail:] *= np.linspace(1, 0, tail)[:, None]
    return out[:int(seconds * SR)], dict(mood=mood_name, bpm=round(bpm, 1), key=root, end_hit=round(end_t, 2), bars=bars)


def mood_for(script):
    cfg = load("music")
    if script.get("music_mood") in cfg["moods"]:               # a festival day's own mood (data/festivals.json)
        return script["music_mood"]
    first_set = next((b.get("set") for b in script["beats"] if b.get("set")), None)
    if script.get("look") or first_set in cfg["casual"]:
        return cfg["casual"].get(first_set, "lofi_cute")
    return load("looks")["looks"][script["outfit"]]["music_mood"]


def write_wav(path, a):
    import soundfile as sf
    sf.write(path, a.astype(np.float32), SR, subtype="PCM_16")


def track(script, plan, out):
    react, end_card = windows_from_plan(plan)
    a, info = compose(mood_for(script), plan["seconds"], script.get("video_id", "x"), react, end_card)
    write_wav(out, a)
    return info


def mix_filter(vi, mi, dur, duck, level_db, lufs, music_already_stream=False):
    """voice [vi] + music [mi] -> [aout]: music under the voice (sidechain duck), mix normalised to `lufs`"""
    return ";".join([
        "[%d:a]aresample=48000,apad,atrim=0:%.3f,asplit=2[va][vs]" % (vi, dur),
        "[%d:a]aresample=48000,atrim=0:%.3f,volume=%sdB,afade=out:st=%.3f:d=1.2[mu]" % (mi, dur, level_db, dur - 1.2),
        "[mu][vs]sidechaincompress=threshold=%s:ratio=%s:attack=%s:release=%s[md]" % (
            duck["threshold"], duck["ratio"], duck["attack_ms"], duck["release_ms"]),
        "[va][md]amix=inputs=2:normalize=0,loudnorm=I=%s:TP=-1.5:LRA=11[aout]" % lufs])


def mix_filter_full(ins, dur, lufs):
    """voice + sfx (one dialogue stem) -> ducks the music; the room bed sits under everything at a fixed low level.
    ins = {"voice": i, "music": i, "sfx": i, "amb": i} (any may be missing) -> [aout]"""
    mc, sc = load("music"), load("sfx")
    duck = mc["duck"]
    f, fg = [], []
    if "voice" in ins:
        f.append("[%d:a]aresample=48000,apad,atrim=0:%.3f[v0]" % (ins["voice"], dur))
        fg.append("[v0]")
    if "sfx" in ins:
        f.append("[%d:a]aresample=48000,apad,atrim=0:%.3f,volume=%sdB[s0]" % (ins["sfx"], dur, sc.get("level_db", -3)))
        fg.append("[s0]")
    if fg:
        f.append("%samix=inputs=%d:normalize=0,asplit=2[dlg][dsc]" % ("".join(fg), len(fg)) if len(fg) > 1 else
                 "%sasplit=2[dlg][dsc]" % fg[0])
    parts = ["[dlg]"] if fg else []
    if "music" in ins:
        f.append("[%d:a]aresample=48000,apad,atrim=0:%.3f,volume=%sdB,afade=out:st=%.3f:d=1.2[mu]" % (
            ins["music"], dur, mc["level_db"], dur - 1.2))
        if fg:
            f.append("[mu][dsc]sidechaincompress=threshold=%s:ratio=%s:attack=%s:release=%s[md]" % (
                duck["threshold"], duck["ratio"], duck["attack_ms"], duck["release_ms"]))
            parts.append("[md]")
        else:
            parts.append("[mu]")
    elif fg:
        f.append("[dsc]anullsink")
    if "amb" in ins:
        f.append("[%d:a]aresample=48000,apad,atrim=0:%.3f,volume=%sdB,afade=out:st=%.3f:d=1.0[am]" % (
            ins["amb"], dur, sc.get("ambience_db", -27), dur - 1.0))
        parts.append("[am]")
    f.append("%samix=inputs=%d:normalize=0,loudnorm=I=%s:TP=-1.5:LRA=11[aout]" % ("".join(parts), len(parts), lufs)
             if len(parts) > 1 else "%sloudnorm=I=%s:TP=-1.5:LRA=11[aout]" % (parts[0], lufs))
    return ";".join(f)


def onto(mp4, plan_path, out, script_path=None):
    """add music to an already finished reel: video stream copied, voice + music re-mixed"""
    import tempfile
    plan = read_json(plan_path)
    script = read_json(script_path) if script_path else plan.get("script") or {}
    if not script.get("beats"):
        raise SystemExit("onto: need the script (pass --script out/<id>/script.json)")
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4],
                               capture_output=True, text=True).stdout.strip())
    plan = dict(plan, seconds=dur)
    cfg = load("music")
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "music.wav")
        info = track(script, plan, wav)
        filt = mix_filter(0, 1, dur, cfg["duck"], cfg["level_db"], load("render")["loudness_lufs"])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4, "-i", wav, "-filter_complex", filt, "-map", "0:v",
                        "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-movflags", "+faststart", out], check=True)
    return info


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    a1 = sub.add_parser("track")
    a1.add_argument("script")
    a1.add_argument("out")
    a1.add_argument("--plan")
    a1.add_argument("--seconds", type=float)
    a2 = sub.add_parser("onto")
    a2.add_argument("mp4")
    a2.add_argument("plan")
    a2.add_argument("out")
    a2.add_argument("--script")
    a3 = sub.add_parser("demo")
    a3.add_argument("mood")
    a3.add_argument("out")
    a3.add_argument("--seconds", type=float, default=30.0)
    a = ap.parse_args(argv)
    if a.cmd == "track":
        s = read_json(a.script)
        if a.plan:
            plan = read_json(a.plan)
        else:
            from make_plan import end_card_s
            secs = a.seconds or round(sum(float(b.get("seconds", 3)) for b in s["beats"]) + end_card_s(s), 3)
            plan = {"seconds": secs, "shots": [], "overlays": []}
        print("music:", track(s, plan, a.out))
    elif a.cmd == "onto":
        print("music:", onto(a.mp4, a.plan, a.out, a.script))
    elif a.cmd == "demo":
        y, info = compose(a.mood, a.seconds, "demo-" + a.mood)
        write_wav(a.out, y)
        print("music:", info)
    else:
        ap.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
