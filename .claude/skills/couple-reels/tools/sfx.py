#!/usr/bin/env python3
"""Sound effects, vocal reactions and room ambience for a reel - all made in code (original, nothing to license).

  python3 tools/sfx.py track out/<id>/plan.json out/<id>/sfx.wav out/<id>/amb.wav [--words out/<id>/words.json]
  python3 tools/sfx.py demo out/sfx_demo/            # every sound once, as separate WAVs (to listen and tune)

Two stems, mixed by finish.py:
  sfx.wav  timed events - whoosh on a whip cut, pop + ding on a card, a comic sting when a punchline cuts to the
           listener, sparkle / heart pop / confetti popper / firework / chime / gulal poof / drum roll on the fx cues,
           a pop when a prop changes hands, applause while they dance where there is a crowd - and the LISTENER's
           vocal reaction in the comic pause (laugh, giggle, chuckle, gasp, sigh, hmm, aww). Reactions never sit on a
           spoken word (they go in the gap after the line, from words.json).
  amb.wav  a quiet room bed per set: cafe clinks + murmur, wedding crowd murmur, rooftop wind + far city, fireplace
           crackle... (data/sfx.json "ambience"). No birds, no animals - ever.

Vocal reactions: the real ones are Gemini takes in the characters' own voices (tools/reactions.py makes the pack once:
assets/audio/reactions/<who>/<kind>.wav, one request). Without the pack they are synthesised here (formant voice:
glottal source through vowel resonances, aspiration, pitch per character) and kept short and quiet.
Quiet days (data/festivals.json music "reflective": Good Friday, Shivratri...) get no comic stings and no laughs.
"""
import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

T = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, T)
from common import REPO, load, read_json  # noqa: E402

SR = 44100
QUIET_MOODS = ("reflective",)
GENTLE_MOODS = ("devotional",)       # the home mandir: soft laughs are fine, comic stings and party pops are not


# ------------------------------------------------------------------------------------------------ dsp helpers
def tt(sec):
    return np.arange(int(sec * SR)) / SR


def _sos(kind, f, order=2):
    nyq = SR / 2.0
    if kind == "band":
        lo, hi = f
        return butter(order, [max(20.0, lo) / nyq, min(hi, nyq * 0.95) / nyq], btype="band", output="sos")
    return butter(order, min(f, nyq * 0.95) / nyq, btype=kind, output="sos")


def lp(x, f, o=2):
    return sosfilt(_sos("low", f, o), x)


def hp(x, f, o=2):
    return sosfilt(_sos("high", f, o), x)


def bp(x, lo, hi, o=2):
    lo, hi = min(lo, hi), max(lo, hi)
    return sosfilt(_sos("band", (lo, max(hi, lo * 1.2)), o), x)


class Rnd:
    def __init__(self, seed):
        self.g = np.random.default_rng(int(hashlib.md5(str(seed).encode()).hexdigest()[:8], 16))

    def noise(self, n):
        return self.g.standard_normal(n)

    def u(self, a=0.0, b=1.0):
        return float(self.g.uniform(a, b))


def env_ad(n, a, d):
    """attack a s, exponential decay d s"""
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / max(d, 1e-4))


def norm(y, peak=0.9):
    m = np.max(np.abs(y)) + 1e-9
    return y / m * peak


def room(y, r, size=0.35, wet=0.18):
    """small room reverb (exponential noise tail)"""
    ir_t = tt(size * 3)
    ir = r.noise(len(ir_t)) * np.exp(-ir_t / size)
    ir = lp(ir, 6000)
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    return y + wet * fftconvolve(y, ir)[:len(y)]


# ------------------------------------------------------------------------------------------------ sound library
def whoosh(r, dur=0.45, up=True):
    n = int(dur * SR)
    x = r.noise(n)
    lo, hi = bp(x, 250, 900), bp(x, 1400, 5200)
    t = np.linspace(0, 1, n)
    k = t if up else 1 - t
    y = lo * (1 - k) + hi * k
    e = np.sin(np.pi * np.clip(t / 0.62, 0, 1) * 0.5) ** 2 * np.exp(-np.maximum(t - 0.62, 0) / 0.12)
    return norm(y * e, 0.7)


def pop(r, f0=900.0, f1=240.0, dur=0.08):
    t = tt(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.012)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.018)
    y[:int(0.002 * SR)] += r.noise(int(0.002 * SR)) * 0.3
    return norm(y, 0.8)


def bell(f, dur=1.2, bright=1.0):
    t = tt(dur)
    y = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.55) + 0.45 * bright * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.22)
         + 0.25 * bright * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08))
    return y * np.minimum(t / 0.002, 1)


def ding(r, two=False):
    y = bell(1568.0, 1.3)
    if two:                                      # question card: a little rising two-tone
        y2 = bell(2093.0, 1.1)
        k = int(0.11 * SR)
        y = np.concatenate([y, np.zeros(k)])
        y[k:k + len(y2)] += y2
    return norm(y, 0.6)


def sparkle(r, dur=0.7, n=16):
    y = np.zeros(int(dur * SR) + SR // 2)
    for i in range(n):
        f = r.u(2600, 7200)
        at = int(r.u(0, dur * 0.8) * SR)
        b = bell(f, 0.25, 0.3) * (1 - i / (n + 4))
        y[at:at + len(b)] += b[:len(y) - at]
    return norm(room(y, r, 0.25, 0.35), 0.5)


def heart_pop(r):
    y = pop(r, 700, 300, 0.09)
    out = np.zeros(int(0.9 * SR))
    out[:len(y)] += y
    for k, f in enumerate((1047.0, 1319.0, 1568.0)):               # C6 E6 G6 - a tiny happy arpeggio
        b = bell(f, 0.6, 0.5) * 0.45
        a = int((0.05 + 0.06 * k) * SR)
        out[a:a + len(b)] += b[:len(out) - a]
    return norm(room(out, r, 0.2, 0.25), 0.65)


def popper(r):
    """party popper: a bang, a cardboard thump, then paper confetti crackle"""
    n = int(1.1 * SR)
    y = np.zeros(n)
    bang = bp(r.noise(int(0.03 * SR)), 500, 6500) * env_ad(int(0.03 * SR), 0.001, 0.01)
    thump = np.sin(2 * np.pi * 120 * tt(0.08)) * np.exp(-tt(0.08) / 0.025)
    y[:len(bang)] += bang * 1.2
    y[:len(thump)] += thump
    for i in range(140):                                         # paper bits
        a = int((0.05 + r.u(0, 0.9) ** 1.6) * SR)
        c = hp(r.noise(int(0.004 * SR)), 2500) * r.u(0.05, 0.25) * (1 - a / n)
        y[a:a + len(c)] += c[:n - a]
    return norm(y, 0.8)


def firework(r):
    """a whistle up, a boom, the crackle falling"""
    w = tt(0.55)
    f = 700 + 1700 * (w / w[-1]) ** 1.3
    whistle = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bp(r.noise(len(w)), 1500, 4000) * 0.15) * np.minimum(w / 0.05, 1)
    boom_n = int(1.3 * SR)
    boom = lp(r.noise(boom_n), 700) * np.exp(-tt(1.3) / 0.35) * 2.2 + np.sin(2 * np.pi * 52 * tt(1.3)) * np.exp(-tt(1.3) / 0.3)
    out = np.zeros(len(w) + boom_n + SR // 2)
    out[:len(w)] += whistle * 0.6
    out[len(w):len(w) + boom_n] += boom
    for i in range(120):
        a = len(w) + int((0.1 + r.u(0, 1.2)) * SR)
        c = hp(r.noise(int(0.003 * SR)), 3000) * r.u(0.05, 0.3)
        out[a:a + len(c)] += c[:len(out) - a]
    return norm(room(out, r, 0.6, 0.3), 0.8)


def chime(r, n=5):
    notes = [2093.0, 2349.0, 2637.0, 3136.0, 3520.0]                # pentatonic glockenspiel
    y = np.zeros(int(1.6 * SR))
    for i in range(n):
        b = bell(notes[int(r.u(0, 5))], 0.9, 0.4)
        a = int((0.12 * i + r.u(0, 0.05)) * SR)
        y[a:a + len(b)] += b[:len(y) - a] * (1 - 0.12 * i)
    return norm(room(y, r, 0.4, 0.35), 0.5)


def poof(r):
    """gulal: a soft burst of powder"""
    n = int(0.8 * SR)
    x = lp(r.noise(n), 1600) * env_ad(n, 0.012, 0.22)
    return norm(x + 0.3 * bp(r.noise(n), 2000, 6000) * env_ad(n, 0.005, 0.06), 0.6)


def drumroll(r, dur=1.0):
    n = int((dur + 1.5) * SR)
    y = np.zeros(n)
    k, t = 0, 0.0
    while t < dur:
        g = 0.25 + 0.75 * (t / dur) ** 1.5
        s = bp(r.noise(int(0.03 * SR)), 900, 6000) * env_ad(int(0.03 * SR), 0.001, 0.012) * g
        a = int(t * SR)
        y[a:a + len(s)] += s
        t += 1 / 24.0 + r.u(-0.004, 0.004)
        k += 1
    a = int(dur * SR)
    crash = hp(r.noise(len(tt(1.3))), 3500) * np.exp(-tt(1.3) / 0.45)
    y[a:a + len(crash)] += crash * 0.9
    y[a:a + int(0.1 * SR)] += np.sin(2 * np.pi * 70 * tt(0.1)) * np.exp(-tt(0.1) / 0.04)
    return norm(room(y, r, 0.4, 0.2), 0.7)


def kiss(r):
    """a cartoon mwah: lips smack + a little pop"""
    n = int(0.25 * SR)
    y = np.zeros(n)
    sm = bp(r.noise(int(0.012 * SR)), 1800, 5000) * env_ad(int(0.012 * SR), 0.001, 0.004)
    y[:len(sm)] += sm
    p = pop(r, 1200, 500, 0.07) * 0.6
    a = int(0.06 * SR)
    y[a:a + len(p)] += p
    return norm(y, 0.6)


def boing(r):
    t = tt(0.6)
    f = 210 * (1 + 0.35 * np.sin(2 * np.pi * 13 * t) * np.exp(-t / 0.25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return norm((np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t / 0.3), 0.6)


def bonk(r):
    t = tt(0.25)
    y = (np.sin(2 * np.pi * 880 * t) * np.exp(-t / 0.04) + 0.6 * np.sin(2 * np.pi * 1520 * t) * np.exp(-t / 0.025)
         + 0.8 * np.sin(2 * np.pi * 170 * t) * np.exp(-t / 0.06))
    y[:int(0.002 * SR)] += r.noise(int(0.002 * SR)) * 0.4
    return norm(y, 0.6)


def slide_down(r):
    t = tt(0.55)
    f = 1300 * (400 / 1300) ** (t / t[-1])
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.1 * bp(r.noise(len(t)), 800, 3000)
    return norm(y * np.minimum(t / 0.03, 1) * np.clip((0.55 - t) / 0.08, 0, 1), 0.45)


def sad_trombone(r):
    """wah wah wah waaah - for a pout / a fail"""
    out = []
    for m, d in ((58, 0.28), (57, 0.28), (56, 0.28), (55, 0.75)):
        t = tt(d)
        f = 440 * 2 ** ((m - 69) / 12.0) * (1 + (0.012 * np.sin(2 * np.pi * 6 * t) if d > 0.5 else 0))
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 12))
        wah = 0.4 + 0.6 * np.minimum(t / 0.08, 1) * np.clip((d - t) / 0.07, 0, 1)
        out.append(lp(y * wah, 900 + 1800 * float(np.mean(wah))))
    return norm(np.concatenate(out), 0.45)


def scratch(r):
    """record scratch - 'wait, what?'"""
    n = int(0.32 * SR)
    t = np.arange(n) / SR
    x = r.noise(n)
    y = np.zeros(n)
    for a, b, f0, f1 in ((0.0, 0.14, 600, 2400), (0.14, 0.3, 2600, 500)):
        i, j = int(a * SR), int(b * SR)
        seg = x[i:j]
        k = np.linspace(0, 1, j - i)
        y[i:j] = bp(seg, f0 + (f1 - f0) * 0.3, f0 + (f1 - f0) * 0.9) * np.sin(np.pi * k)
    return norm(y + 0.2 * np.sin(2 * np.pi * (300 + 600 * np.sin(2 * np.pi * 6 * t)) * t) * np.exp(-t / 0.2), 0.6)


def applause(r, dur=2.5, density=34):
    n = int((dur + 0.6) * SR)
    y = np.zeros(n)
    m = int(dur * density)
    for i in range(m):
        a = int(r.u(0, dur) * SR)
        cl = int(0.03 * SR)
        c = bp(r.noise(cl), r.u(700, 1400), r.u(2200, 4200)) * env_ad(cl, 0.0008, r.u(0.006, 0.014)) * r.u(0.3, 1.0)
        y[a:a + cl] += c[:n - a]
    t = np.arange(n) / SR
    y *= np.minimum(t / 0.35, 1) * np.clip((dur + 0.4 - t) / 0.6, 0, 1)
    return norm(room(y, r, 0.5, 0.35), 0.55)


SOUNDS = {"whoosh": lambda r: whoosh(r), "whoosh_short": lambda r: whoosh(r, 0.28), "pop": pop, "ding": ding,
          "ding2": lambda r: ding(r, True), "sparkle": sparkle, "heart_pop": heart_pop, "popper": popper,
          "firework": firework, "chime": chime, "poof": poof, "drumroll": drumroll, "kiss": kiss, "boing": boing,
          "bonk": bonk, "slide_down": slide_down, "sad_trombone": sad_trombone, "scratch": scratch,
          "applause": applause}


# ------------------------------------------------------------------------------------------------ voices (synth)
VOWELS = {   # formants (Hz) and bandwidths for a cartoon voice; F scaled up for her
    "a": ((800, 80), (1250, 90), (2600, 120)), "e": ((480, 70), (2000, 100), (2700, 120)),
    "i": ((320, 60), (2300, 100), (3000, 120)), "o": ((560, 70), (880, 80), (2500, 120)),
    "u": ((330, 60), (800, 80), (2400, 120)), "m": ((260, 60), (1100, 300), (2400, 300))}
PITCH = {"vidhi": 290.0, "abhishek": 135.0}
FSCALE = {"vidhi": 1.17, "abhishek": 1.0}


def resonate(x, vowel, fs, nasal=False):
    out = np.zeros_like(x)
    for k, (f, bw) in enumerate(VOWELS[vowel]):
        f = f * fs
        g = (1.0, 0.55, 0.25)[k]
        out += g * sosfilt(_sos("band", (f - bw, f + bw), 2), x)
    return lp(out, 1500) if nasal else out


def glottal(f0_curve, r, breath=0.25, jitter=0.012):
    """band-limited glottal source following a pitch curve (Hz per sample), a little jitter, plus aspiration"""
    n = len(f0_curve)
    f = f0_curve * (1 + jitter * lp(r.noise(n), 30) * 4)
    ph = 2 * np.pi * np.cumsum(f) / SR
    fm = float(np.median(f))
    y = sum(np.sin(k * ph) / k ** 1.6 for k in range(1, int(5000 / max(fm, 60))))
    return y + breath * r.noise(n) * 0.5


def syllables(who, r, vowel, n_syl, rate, f_start, f_end, voiced=0.7, breath=0.35, decay=0.85):
    """'ha ha ha' / 'hi hi hi': each syllable = aspirated h + a voiced vowel with a falling pitch"""
    per = 1.0 / rate
    total = int((n_syl * per + 0.25) * SR)
    y = np.zeros(total)
    fs = FSCALE[who]
    for k in range(n_syl):
        a = int(k * per * SR)
        h_n, v_n = int(0.03 * SR), int(per * voiced * SR)
        f0 = f_start + (f_end - f_start) * k / max(1, n_syl - 1)
        curve = np.linspace(f0 * 1.06, f0 * 0.9, v_n)
        v = resonate(glottal(curve, r, breath), vowel, fs) * np.sin(np.pi * np.linspace(0, 1, v_n)) ** 0.6
        h = resonate(r.noise(h_n), vowel, fs) * np.linspace(0, 1, h_n) * 0.5
        g = decay ** k
        y[a:a + h_n] += h * g
        y[a + h_n:a + h_n + v_n] += v[:total - a - h_n] * g
    return y


def vocal(kind, who, r):
    """synthesised reaction (used when the Gemini pack is missing)"""
    p = PITCH[who]
    if kind == "laugh":
        y = syllables(who, r, "a", 5, 5.0, p * 1.25, p * 0.95)
    elif kind == "giggle":
        y = syllables(who, r, "i", 4, 6.5, p * 1.35, p * 1.15, voiced=0.55)
    elif kind == "chuckle":
        y = syllables(who, r, "e", 3, 5.2, p * 1.1, p * 0.95, voiced=0.5, breath=0.5)
    elif kind == "gasp":                     # a sharp in-breath
        n = int(0.35 * SR)
        y = resonate(r.noise(n), "a", FSCALE[who]) * env_ad(n, 0.04, 0.12)
        y = hp(y, 600)
    elif kind == "sigh":                     # a long out-breath, a touch of voice at the start
        n = int(0.75 * SR)
        y = resonate(r.noise(n), "a", FSCALE[who] * 0.95) * env_ad(n, 0.06, 0.35)
        v = resonate(glottal(np.linspace(p * 0.95, p * 0.7, int(0.3 * SR)), r, 0.6), "a", FSCALE[who]) * 0.25
        y[:len(v)] += v * np.linspace(1, 0, len(v))
    elif kind == "hmm":
        n = int(0.55 * SR)
        k = np.linspace(0, 1, n)
        curve = p * (0.95 + 0.18 * np.sin(np.pi * k) - 0.08 * k)
        y = resonate(glottal(curve, r, 0.1), "m", FSCALE[who], nasal=True) * np.sin(np.pi * k) ** 0.5
    elif kind == "aww":
        n = int(0.7 * SR)
        k = np.linspace(0, 1, n)
        curve = p * (1.18 - 0.3 * k)
        y = resonate(glottal(curve, r, 0.3), "o", FSCALE[who]) * np.sin(np.pi * k) ** 0.7
    else:
        raise KeyError(kind)
    return norm(lp(y, 6000), 0.5)


REACTION_DIR = os.path.join(REPO, "assets", "audio", "reactions")


def reaction(kind, who, r):
    """the Gemini take in the character's own voice when the pack has it (tools/reactions.py), else synthesised"""
    takes = []
    d = os.path.join(REACTION_DIR, who)
    if os.path.isdir(d):
        takes = sorted(f for f in os.listdir(d) if f.startswith(kind) and f.endswith(".wav"))
    if takes:
        import soundfile as sf
        a, sr = sf.read(os.path.join(d, takes[int(r.u(0, len(takes)))]), dtype="float32", always_2d=False)
        if a.ndim > 1:
            a = a.mean(axis=1)
        if sr != SR:
            a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a)
        return norm(a, 0.8), "gemini"
    return vocal(kind, who, r), "synth"


# ------------------------------------------------------------------------------------------------ ambience
def babble(r, sec, voices=10, level=1.0):
    """a crowd murmur far away: many voices of random pitch, vowels changing every syllable, never words"""
    n = int(sec * SR)
    y = np.zeros(n)
    vk = list("aeiou")
    for v in range(voices):
        who = "vidhi" if v % 2 else "abhishek"
        p = PITCH[who] * r.u(0.8, 1.25)
        t = r.u(0, 0.8)
        while t < sec:
            if r.u() < 0.18:                                   # a pause between phrases
                t += r.u(0.3, 0.9)
                continue
            d = r.u(0.09, 0.22)
            m = int(d * SR)
            a = int(t * SR)
            if a + m >= n:
                break
            curve = np.full(m, p * r.u(0.85, 1.15))
            s = resonate(glottal(curve, r, 0.4), vk[int(r.u(0, 5))], FSCALE[who]) * np.sin(np.pi * np.linspace(0, 1, m))
            y[a:a + m] += s * r.u(0.3, 1.0)
            t += d
    y = lp(y, 2600)
    return norm(room(y, r, 0.7, 0.6), 0.5) * level


def clinks(r, sec, every=1.1):
    n = int(sec * SR)
    y = np.zeros(n)
    t = r.u(0.2, every)
    while t < sec - 0.3:
        b = bell(r.u(2400, 4200), 0.25, 0.6) * r.u(0.2, 0.6)
        a = int(t * SR)
        y[a:a + len(b)] += b[:n - a]
        t += r.u(every * 0.4, every * 1.8)
    return y


def wind(r, sec):
    n = int(sec * SR)
    k = np.arange(n) / SR
    lfo = 0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * k + r.u(0, 6)) * np.sin(2 * np.pi * 0.037 * k + 1)
    return bp(r.noise(n), 250, 900) * lfo * 0.6 + lp(r.noise(n), 120) * 0.5        # gusts + far city rumble


def crackle(r, sec):
    n = int(sec * SR)
    y = lp(r.noise(n), 400) * 0.6 + bp(r.noise(n), 300, 1200) * 0.08 * (0.6 + 0.4 * np.sin(np.arange(n) / SR * 2.3))
    t = 0.0
    while t < sec:
        c = hp(r.noise(int(0.005 * SR)), 1200) * r.u(0.03, 0.25) * (2.5 if r.u() < 0.06 else 1.0)
        a = int(t * SR)
        y[a:a + len(c)] += c[:n - a]
        t += r.u(0.02, 0.3)
    return y


def room_tone(r, sec):
    return lp(r.noise(int(sec * SR)), 300) * 0.4


def surf(r, sec):
    """waves: slow swells of filtered noise, each with a soft hiss as it breaks"""
    n = int(sec * SR)
    y = lp(r.noise(n), 500) * 0.3
    t = r.u(0, 2.0)
    while t < sec:
        d = r.u(3.0, 5.5)
        m = int(d * SR)
        a = int(t * SR)
        k = np.linspace(0, 1, m)
        e = np.sin(np.pi * k) ** 2
        w = (lp(r.noise(m), 900) * 0.8 + hp(r.noise(m), 2500) * 0.25 * np.clip((k - 0.4) * 3, 0, 1)) * e
        y[a:a + m] += w[:n - a]
        t += d * r.u(0.6, 0.9)
    return y


def traffic(r, sec):
    n = int(sec * SR)
    y = lp(r.noise(n), 140) * 0.5
    t = r.u(0.5, 3.0)
    while t < sec - 1:
        m = int(2.5 * SR)
        a = int(t * SR)
        k = np.linspace(-1, 1, m)
        y[a:a + m] += (bp(r.noise(m), 150, 900) * np.exp(-k * k * 6) * 0.9)[:n - a]
        t += r.u(2.5, 6.0)
    return y


def simmer(r, sec):
    n = int(sec * SR)
    y = lp(r.noise(n), 300) * 0.2
    t = 0.0
    while t < sec:
        b = pop(r, r.u(500, 900), r.u(200, 400), 0.05) * r.u(0.03, 0.12)
        a = int(t * SR)
        y[a:a + len(b)] += b[:n - a]
        t += r.u(0.05, 0.35)
    return y


def keys(r, sec):
    n = int(sec * SR)
    y = np.zeros(n)
    t = r.u(0.5, 2.0)
    while t < sec - 0.5:
        for k in range(int(r.u(4, 14))):                       # a burst of typing
            c = bp(r.noise(int(0.012 * SR)), 1500, 5000) * env_ad(int(0.012 * SR), 0.0005, 0.004) * r.u(0.1, 0.3)
            a = int(t * SR)
            y[a:a + len(c)] += c[:n - a]
            t += r.u(0.07, 0.18)
        t += r.u(1.0, 3.5)
    return y


def temple_bell(r, sec):
    n = int(sec * SR)
    y = np.zeros(n)
    t = r.u(1.0, 3.0)
    while t < sec - 2:
        b = bell(r.u(820, 900), 2.5, 0.8) * 0.4
        a = int(t * SR)
        y[a:a + len(b)] += b[:n - a]
        t += r.u(5.0, 9.0)
    return y


def ambience(kind, sec, seed):
    r = Rnd("amb-%s-%s" % (kind, seed))
    if kind == "cafe":
        y = room_tone(r, sec) + babble(r, sec, 8, 0.8) + clinks(r, sec, 1.4) * 0.5
    elif kind == "crowd":
        y = room_tone(r, sec) + babble(r, sec, 14, 1.0)
    elif kind == "street":
        y = wind(r, sec) * 0.6 + babble(r, sec, 10, 0.8)
    elif kind == "outdoor":
        y = wind(r, sec)
    elif kind == "fireplace":
        y = crackle(r, sec) + room_tone(r, sec)
    elif kind == "shop":
        y = room_tone(r, sec) + babble(r, sec, 4, 0.5) + clinks(r, sec, 3.0) * 0.2
    elif kind == "stadium":                          # a big crowd far away, swelling now and then
        k = np.arange(int(sec * SR)) / SR
        y = babble(r, sec, 18, 1.0) * (0.8 + 0.3 * np.sin(2 * np.pi * 0.07 * k)) + lp(r.noise(int(sec * SR)), 1200) * 0.15
    elif kind == "waves":
        y = surf(r, sec) + wind(r, sec) * 0.25
    elif kind == "road":
        y = traffic(r, sec) + wind(r, sec) * 0.3
    elif kind == "kitchen":
        y = room_tone(r, sec) + simmer(r, sec) + clinks(r, sec, 3.5) * 0.25
    elif kind == "temple":
        y = room_tone(r, sec) + temple_bell(r, sec)
    elif kind == "office":
        y = room_tone(r, sec) + keys(r, sec) + babble(r, sec, 5, 0.35)
    else:
        y = room_tone(r, sec)
    n = len(y)
    f = int(0.5 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[n - f:] *= np.linspace(1, 0, f)
    y = y / (np.sqrt(np.mean(y ** 2)) + 1e-9) * 0.1          # every bed at the same loudness (RMS), peaks tamed
    return np.tanh(y * 2.0) / 2.0


# ------------------------------------------------------------------------------------------------ the reel
def speech_gaps(words, voice_end):
    """[(start, end)] of the spoken words, to keep reactions off them"""
    return sorted((w["start"], w["end"]) for w in (words or []))


def free_at(spoken, t0, dur):
    """first time >= t0 where [t, t+dur] does not touch a spoken word (0.06 s margin), or None"""
    t = t0
    for _ in range(40):
        clash = [e for (s, e) in spoken if s - 0.06 < t + dur and e + 0.06 > t]
        if not clash:
            return t
        t = max(clash) + 0.07
    return None


def plan_events(plan, script, words, cfg):
    """the timed list [(t, sound or ('voice', kind, who), gain_db, pan)] for this reel"""
    ev = []
    mood = (script or {}).get("music_mood") or ""
    quiet = mood in QUIET_MOODS
    gentle = quiet or mood in GENTLE_MOODS
    seed = plan.get("video_id") or (script or {}).get("video_id") or "x"
    r = Rnd("ev-" + str(seed))
    shots = plan.get("shots", [])
    spoken = speech_gaps(words, plan["seconds"])
    for i, sh in enumerate(shots):
        if i and sh.get("trans") == "whip":
            ev.append((sh["start"] - 0.22, "whoosh", -6, 0.0))
        elif i and sh.get("move") == "crash_zoom" and not quiet:
            ev.append((sh["start"] - 0.05, "whoosh_short", -12, 0.0))
    for o in plan.get("overlays", []):
        k = o["kind"]
        if k in ("hook", "question"):
            ev.append((o["start"], "pop", -8, 0.0))
            ev.append((o["start"] + 0.05, "ding2" if k == "question" else "ding", -14, 0.0))
        elif k == "cta":
            ev.append((o["start"], "pop", -12, 0.0))
        elif k == "end_card":                                 # the order pitch card lands with a soft chime
            ev.append((o["start"], "chime" if gentle else "sparkle", -15, 0.0))
        elif k in ("reveal", "info"):
            ev.append((o["start"], "sparkle", -14, 0.0))
    fxmap = cfg["fx"]
    for c in plan.get("fx_cues", []):
        snd = fxmap.get(c["kind"])
        if snd and not (gentle and snd in ("popper", "firework", "boing", "heart_pop")):
            ev.append((c["start"], snd, cfg["gain"].get(snd, -10), r.u(-0.3, 0.3)))
    chars = {c["who"]: c for c in plan.get("characters", [])}
    for c in plan.get("characters", []):                   # a prop changes hands: a little pop
        hold = c.get("hold") or []
        for (t0, pr), (t1, pr2) in zip(hold, hold[1:]):
            if pr is None and pr2 is not None and t1 > 0.3:
                ev.append((t1, "pop", -16, 0.2 if c["who"] == "vidhi" else -0.2))
    crowd_sets = tuple(cfg.get("applause_sets", []))
    for sh in shots:                                         # they dance where people watch: applause
        if not any(sh.get("set", "").startswith(s) for s in crowd_sets):
            continue
        dancing = any(seg["motion"].startswith("duet_") and sh["start"] - 0.01 <= seg["start"] < sh["end"]
                      for c in plan.get("characters", []) for seg in c.get("track", []))
        if dancing and sh["end"] - sh["start"] > 1.2 and not quiet:
            ev.append((sh["start"] + 0.4, ("applause", sh["end"] - sh["start"] - 0.4), -16, 0.0))
    if not quiet:                                            # the punchline cuts to the listener: sting + reaction
        stings = cfg["stings"]
        last_sting, n_st, n_re = -9.0, 0, 0
        for sh in shots:
            if not sh.get("react"):
                continue
            t_react = sh["start"]
            listener = sh.get("react_who") or sh["name"].replace("close_", "")
            ex = sh.get("react_expr") or "smile"
            st = stings.get(ex)
            if st and not gentle and t_react - last_sting > 4.0 and n_st < cfg.get("max_stings", 2):
                ev.append((t_react, st, cfg["gain"].get(st, -14), 0.0))
                last_sting, n_st = t_react, n_st + 1
            kinds = cfg["reactions"].get(ex) or []
            kinds = [k for k in ([kinds] if isinstance(kinds, str) else kinds) if k in cfg["voice_kinds"].get(listener, [])]
            if kinds and listener in PITCH and n_re < cfg.get("max_reactions", 3):
                kind = kinds[(n_re + int(r.u(0, 7))) % len(kinds)]
                ev.append((t_react + 0.12, ("voice", kind, listener), cfg["gain"].get("reaction", -9),
                           0.25 if listener == "vidhi" else -0.25))
                n_re += 1
    out = []
    for t, snd, g, pan in sorted(ev, key=lambda e: e[0]):
        if isinstance(snd, tuple) and snd[0] == "voice":
            out.append((t, snd, g, pan, spoken))
        else:
            out.append((t, snd, g, pan, None))
    return out


def render(plan, script, words, cfg, sfx_out=None, amb_out=None):
    import soundfile as sf
    sec = plan["seconds"]
    n = int((sec + 0.1) * SR)
    L, R = np.zeros(n), np.zeros(n)
    seed = plan.get("video_id") or (script or {}).get("video_id") or "x"
    r = Rnd("snd-" + str(seed))
    log = []
    for t, snd, g, pan, spoken in plan_events(plan, script, words, cfg):
        if isinstance(snd, tuple) and snd[0] == "voice":
            y, src = reaction(snd[1], snd[2], r)
            t = free_at(spoken, t, len(y) / SR)
            if t is None or t + len(y) / SR > sec - 0.2:
                continue
            log.append("%.2f %s %s (%s)" % (t, snd[2], snd[1], src))
        elif isinstance(snd, tuple) and snd[0] == "applause":
            y = applause(r, max(0.8, min(4.0, snd[1])))
            log.append("%.2f applause" % t)
        else:
            y = SOUNDS[snd](r)
            log.append("%.2f %s" % (t, snd))
        a = int(max(0.0, t) * SR)
        if a >= n:
            continue
        y = y[:n - a] * 10 ** (g / 20.0)
        L[a:a + len(y)] += y * math.cos((pan + 1) * math.pi / 4)
        R[a:a + len(y)] += y * math.sin((pan + 1) * math.pi / 4)
    if sfx_out:
        sf.write(sfx_out, np.stack([L, R], axis=1).astype(np.float32), SR, subtype="PCM_16")
    amb_kind = "room"
    first = next((s.get("set", "") for s in plan.get("shots", [])), "")
    for key, kind in cfg["ambience"].items():
        if first.split("/")[0] == key or first.startswith(key):
            amb_kind = kind
            break
    if amb_out:
        a = ambience(amb_kind, sec + 0.1, seed)
        width = np.roll(a, int(0.013 * SR))
        sf.write(amb_out, np.stack([a, width], axis=1).astype(np.float32), SR, subtype="PCM_16")
    return log, amb_kind


def main(argv):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd")
    a1 = sub.add_parser("track")
    a1.add_argument("plan")
    a1.add_argument("sfx_out")
    a1.add_argument("amb_out")
    a1.add_argument("--words")
    a1.add_argument("--script")
    a2 = sub.add_parser("demo")
    a2.add_argument("out")
    a = ap.parse_args(argv)
    cfg = load("sfx")
    if a.cmd == "demo":
        import soundfile as sf
        os.makedirs(a.out, exist_ok=True)
        r = Rnd("demo")
        for k, fn in SOUNDS.items():
            sf.write(os.path.join(a.out, k + ".wav"), fn(r).astype(np.float32), SR)
        for who in PITCH:
            for kind in ("laugh", "giggle", "chuckle", "gasp", "sigh", "hmm", "aww"):
                sf.write(os.path.join(a.out, "%s_%s.wav" % (who, kind)), vocal(kind, who, r).astype(np.float32), SR)
        for kind in ("cafe", "crowd", "street", "outdoor", "fireplace", "shop", "room", "stadium", "waves", "road", "kitchen", "temple", "office"):
            sf.write(os.path.join(a.out, "amb_%s.wav" % kind), ambience(kind, 6.0, 1).astype(np.float32), SR)
        print("demo ->", a.out)
        return 0
    if a.cmd == "track":
        plan = read_json(a.plan)
        script = read_json(a.script) if a.script else plan.get("script")
        words = read_json(a.words) if a.words and os.path.exists(a.words) else None
        log, amb = render(plan, script, words, cfg, a.sfx_out, a.amb_out)
        print("sfx: %d sounds, ambience %s%s" % (len(log), amb, (" - " + ", ".join(log[:6])) if log else ""))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
