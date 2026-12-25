"""Camera direction for the 3D stage (tools/stage3d.py): every shot is a FRAMING (where the camera stands and what it
looks at) + a MOVE (how it travels during the shot) + a TRANSITION into it. Pure Python, shared by animatic.py
(the renderer) and fx.py (roll, shake, transitions, parallax of the overlays).

The camera is a real 3D camera: dolly, truck, crane and orbit moves show true parallax between the couple, the props
and the palace / restaurant / cinema behind them.

framings (shot):
  establishing  high, wide view of the whole set - openers, "welcome to..."      (lens 20)
  wide          full bodies + lots of set                                          (lens 20)
  two_shot      the couple head to toe, filling the frame (default)                (lens 26)
  medium        waist up, both faces big                                           (lens 35)
  close_vidhi / close_abhishek   one face + shoulders, eyes on the upper third       (lens 66)
  low_hero      camera near the floor looking up - power, swagger, hooks          (lens 22)
  high_angle    looking down on them - playful, "drone" feel                       (lens 24)
  fg_frame      two-shot through out-of-focus foreground props (flowers, glasses) (lens 30)
  insert        close on a set detail (scoreboard, dessert, popcorn, mannequin, screen) - set's "inserts"
moves:
  static, slow_push (default), push_in, pull_out, crane_up, crane_down, pan_right, pan_left (truck = slide sideways),
  orbit (arc around the couple), arc_reveal (wide arc + push), crash_zoom, dolly_zoom (vertigo), handheld, dutch,
  drift, rise (from the floor up, a reveal), rack_focus (foreground -> couple)
trans: cut (default), whip, flash, zoom, spin, blur
"""
import math

MOVES = {
    "static":     "locked off - lets a dance read",
    "slow_push":  "barely-there dolly in - keeps any shot alive (default)",
    "push_in":    "clear dolly towards the couple - emotion, reveals",
    "pull_out":   "start close, open out - endings, 'the whole venue'",
    "crane_up":   "camera rises, keeps them in frame - reveals the set above",
    "crane_down": "comes down onto the couple - openers",
    "pan_right":  "trucks right (slides sideways) - parallax across the set",
    "pan_left":   "trucks left",
    "orbit":      "arcs around the couple - dance energy",
    "arc_reveal": "big arc + push - hero reveal of a look",
    "crash_zoom": "fast punch-in on the beat - hooks, surprises",
    "dolly_zoom": "vertigo: camera moves in while the lens widens - 'wait, WHAT?' moments",
    "handheld":   "subtle handheld float - candid, behind-the-scenes, POV",
    "dutch":      "tilted frame - playful, retro, challenge",
    "drift":      "slow sideways drift - calm, romantic",
    "rise":       "starts at the floor, rises to eye level - reveals",
    "rack_focus": "focus pulls from the foreground to the couple",
}
TRANS = {"cut": "hard cut", "whip": "whip-pan blur across the cut", "flash": "white flash on the cut",
         "zoom": "zoom-punch blur into the new shot", "spin": "spin blur (roll) across the cut",
         "blur": "soft dream blur dissolve"}

# where the couple is: Abhishek x = -0.42, Vidhi x = +0.42, y = 0. The owner's sheet (26 Dec 2026, ~6 heads): Abhishek 1.78 m,
# eyes at 1.59 m; Vidhi 1.62 m, eyes at 1.45 m. Frame height = dist * 24 / lens.
# Screen template (owner, 15 Dec 2026, data/render.json "template"): the eyes sit on the upper-third line (~34 % from
# the top) in every framing where the faces are big; nothing that matters sits in the top 11 % / bottom 17 % / the
# side 14 % (Instagram's buttons); the middle band under the faces (51 %+) is for the subtitle, so no face goes below
# ~48 % (EYES, test: faces_on_the_upper_third).
EYES = {"abhishek": (-0.42, 1.591), "vidhi": (0.42, 1.45)}       # (x, eye height m) standing; seated: - SEATED_DZ
FRAMES = {   # dist (m from the couple), cam height (m), look-at (x, y, z), lens (mm 24 mm sensor), f-stop
    "establishing": {"dist": 11.0, "h": 3.4, "look": (0.0, 2.0, 0.3), "lens": 20.0, "fstop": 11.0},   # faces above the subtitle
    "wide":         {"dist": 6.8, "h": 1.5, "look": (0.0, 0.0, 1.05), "lens": 20.0, "fstop": 8.0},
    "two_shot":     {"dist": 3.5, "h": 1.05, "look": (0.0, 0.0, 0.915), "lens": 26.0, "fstop": 4.0},   # heads clear of the hook title
    "medium":       {"dist": 2.8, "h": 1.35, "look": (0.0, 0.0, 1.145), "lens": 32.0, "fstop": 2.8},     # thighs up, both faces
    "close_vidhi": {"dist": 2.5, "h": 1.46, "look": (0.42, 0.0, 1.305), "lens": 66.0, "fstop": 2.0},     # head + shoulders,
    "close_abhishek":  {"dist": 2.5, "h": 1.591, "look": (-0.42, 0.0, 1.446), "lens": 66.0, "fstop": 2.0}, # eyes at 34 %, chin 48 %
    "low_hero":     {"dist": 2.9, "h": 0.32, "look": (0.0, 0.0, 0.995), "lens": 22.0, "fstop": 4.0},
    "high_angle":   {"dist": 3.0, "h": 3.4, "look": (0.0, 0.0, 0.495), "lens": 24.0, "fstop": 4.0},
    "fg_frame":     {"dist": 4.2, "h": 1.05, "look": (0.0, 0.0, 0.845), "lens": 30.0, "fstop": 2.4},
    "insert":       {"dist": 1.3, "h": 1.2, "look": (0.0, 0.0, 0.8), "lens": 50.0, "fstop": 2.0},
}
SEATED_DZ = 0.40          # seated couple (restaurant booth, cinema seats): their own framings, over the table
SEATED = {
    "two_shot":     {"dist": 3.4, "h": 1.3, "look": (0.0, 0.0, 0.685), "lens": 26.0},
    "medium":       {"dist": 2.7, "h": 1.95, "look": (0.0, -0.2, 0.665), "lens": 26.0},     # over the table, looking down
    "close_vidhi": {"dist": 2.4, "h": 1.04, "look": (0.42, 0.0, 0.891), "lens": 58.0},       # eyes at 34 % (template)
    "close_abhishek":  {"dist": 2.4, "h": 1.171, "look": (-0.42, 0.0, 1.032), "lens": 58.0},
    "low_hero":     {"dist": 2.7, "h": 0.95, "look": (0.0, 0.0, 0.845), "lens": 24.0},
    "high_angle":   {"dist": 2.8, "h": 2.6, "look": (0.0, 0.0, 0.545), "lens": 26.0},
    "fg_frame":     {"dist": 3.6, "h": 1.25, "look": (0.0, 0.0, 0.745), "lens": 30.0},
    "wide":         {"dist": 6.0, "h": 1.7, "look": (0.0, 0.0, 0.8), "lens": 20.0},
}


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def noise(t, seed=0.0):
    """smooth pseudo-noise in [-1, 1] (sum of incommensurate sines)"""
    return math.sin(t * 1.7 + seed) * 0.5 + math.sin(t * 2.9 + seed * 2.3) * 0.3 + math.sin(t * 5.3 + seed * 0.7) * 0.2


def framing(sh):
    """base camera of a shot -> pos, look, lens, fstop (before the move)"""
    f = dict(FRAMES.get(sh.get("name"), FRAMES["two_shot"]))
    for k in ("dist", "h", "lens", "fstop"):
        if k in sh.get("frame", {}):
            f[k] = sh["frame"][k]
    if sh.get("seated_dz") and sh.get("name") in SEATED and not sh.get("frame", {}).get("look"):
        f.update(SEATED[sh["name"]])
    look = list(sh.get("frame", {}).get("look", f["look"]))
    side = sh.get("frame", {}).get("side", 0.0)                 # camera off-axis (deg): a 3/4 angle on the couple
    a = math.radians(side)
    pos = [look[0] + math.sin(a) * f["dist"], look[1] - math.cos(a) * f["dist"], f["h"]]
    return pos, look, f["lens"], f["fstop"]


SENSOR_H = 24.0
PAIR_W = 2 * 0.42 / 0.60    # a two-face picture is at least this wide (m): the faces (x = +-0.42) at 20 % / 80 %
FACE_SHOTS = ("two_shot", "medium", "close_vidhi", "close_abhishek", "low_hero", "high_angle", "fg_frame")


def eye_line(sh):
    """the eye height (m) the screen template keeps on the third line: that face in a close-up, the couple's middle in
    a two-shot; None where the faces are small or absent (wide, establishing, insert, set views)"""
    name = sh.get("name")
    if name not in FACE_SHOTS:
        return None
    dz = SEATED_DZ if sh.get("seated_dz") else 0.0
    if name.startswith("close_"):
        return EYES[name[6:]][1] - dz
    return sum(z for _, z in EYES.values()) / len(EYES) - dz


def rig_at(sh, t):
    """shot + absolute time -> camera: pos, look, lens, fstop, focus (m), roll (deg), shake (x, y frame fractions)"""
    dur = max(1e-3, sh["end"] - sh["start"])
    tt = t - sh["start"]
    k = ease(tt / dur)
    pos, look, lens, fstop = framing(sh)
    f_lens = lens
    px, py, pz = pos
    lx, ly, lz = look
    roll, sx, sy = 0.0, 0.0, 0.0
    mv = sh.get("move") or "slow_push"
    push = sh.get("push", 0.05)
    focus_k = 1.0

    def dolly(frac):                                             # move along the view line (frac of the distance)
        nonlocal px, py, pz
        px, py, pz = px + (lx - px) * frac, py + (ly - py) * frac, pz + (lz - pz) * frac * 0.5

    def orbit_deg(deg):
        nonlocal px, py
        dx, dy = px - lx, py - ly
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        px, py = lx + dx * c - dy * s, ly + dx * s + dy * c

    close = str(sh.get("name", "")).startswith("close")
    if mv == "slow_push":
        dolly(push * k)
    elif mv == "push_in":
        dolly((0.14 if close else 0.30) * k)
    elif mv == "pull_out":
        dolly((0.2 if sh.get("name") in ("medium", "two_shot") else 0.32) * (1 - k))
    elif mv == "crane_up":
        pz += -0.5 + 1.6 * k
        dolly(0.06 * k)
    elif mv == "crane_down":
        pz += 1.8 * (1 - k)
        dolly(0.08 * k)
    elif mv in ("pan_right", "pan_left"):                       # truck: the camera slides, the eye stays on them
        d = 1 if mv == "pan_right" else -1
        sw = min(0.8, 0.22 * math.hypot(px - lx, py - ly))
        px += d * (-sw + 2 * sw * k)
        lx += d * (-sw + 2 * sw * k) * 0.25
    elif mv == "orbit":
        orbit_deg(-13 + 26 * k)
        dolly(0.06 * k)
    elif mv == "arc_reveal":
        orbit_deg(24 * (1 - k))
        dolly(0.22 * k)
        pz += 0.25 * (1 - k)
    elif mv == "crash_zoom":
        lens *= 1 + (0.2 if close else 0.42) * ease_out(tt / 0.26)
    elif mv == "dolly_zoom":
        f = 0.42 * k                                            # move in 42 % while the lens widens by the same
        px, py = px + (lx - px) * f, py + (ly - py) * f         # amount: the couple keep their size, the set
        lens = max(12.0, lens * (1 - f))                        # behind them stretches away
    elif mv == "handheld":
        sx, sy = 0.006 * noise(t * 1.3, 1.1), 0.005 * noise(t * 1.1, 4.2)
        roll = 0.7 * noise(t * 0.9, 2.7)
        px += 0.03 * noise(t * 0.7, 5.0)
        pz += 0.02 * noise(t * 0.8, 6.0)
    elif mv == "dutch":
        roll = sh.get("roll", 5.0)
        dolly(0.05 * k)
    elif mv == "drift":
        sw = min(0.45, 0.12 * math.hypot(px - lx, py - ly))
        px += -sw + 2 * sw * k
        lx += (-sw + 2 * sw * k) * 0.3
        dolly(0.04 * k)
    elif mv == "rise":
        pz = 0.25 + (pz - 0.25 + 0.2) * k
        dolly(0.08 * k)
    elif mv == "rack_focus":
        dolly(0.04 * k)
        focus_k = k
    if sh.get("name") in FACE_SHOTS and not sh["name"].startswith("close_") and not sh.get("frame", {}).get("look"):
        wide_m = math.hypot(px - lx, py - ly) * SENSOR_H / lens * 9 / 16     # picture width at the couple (m)
        if wide_m < PAIR_W:               # both faces stay off the side strips (the template's 14 %): a push or a
            lens *= wide_m / PAIR_W       # zoom that would crowd them out widens the lens instead
    eye = eye_line(sh)
    if eye is not None:                    # a push / zoom grows the picture round its centre and lifts the faces up
        d0 = math.hypot(pos[0] - look[0], pos[1] - look[1])          # toward the top edge: aim up with it, so the
        m = (d0 / max(1e-3, math.hypot(px - lx, py - ly))) * (lens / f_lens)   # eyes stay on the third line
        if m > 1.01:
            lz = eye - (eye - lz) / m
    focus = math.hypot(px - lx, py - ly)
    if mv == "rack_focus" or sh.get("name") == "fg_frame":
        near = sh.get("fg_dist", 1.0)
        kk = ease(tt / min(dur, 1.2)) if mv == "rack_focus" else 1.0
        focus = near + (focus - near) * kk
    return {"pos": (px, py, pz), "look": (lx, ly, lz), "lens": lens, "fstop": fstop, "focus": focus, "roll": roll,
            "shake": (sx, sy)}


def camera_at(sh, t):
    """compatibility view for the post pass (fx.py): lens, pan/tilt in degrees, roll, shake"""
    r = rig_at(sh, t)
    px, py, pz = r["pos"]
    lx, ly, lz = r["look"]
    pan = math.degrees(math.atan2(lx - px, ly - py)) + (px * 4.0)     # sideways moves read as pan for the overlays
    tilt = math.degrees(math.atan2(lz - pz, math.hypot(lx - px, ly - py)))
    return {"lens": r["lens"], "tilt": tilt, "pan": pan, "roll": r["roll"], "shake": r["shake"]}


def transition_at(shots, t, fps=30):
    """-> (kind, strength 0..1, direction) for the post pass, around each cut"""
    for i, sh in enumerate(shots):
        if i == 0:
            continue
        tr = sh.get("trans", "cut")
        if tr == "cut":
            continue
        d = t - sh["start"]
        if tr == "whip" and -0.16 <= d <= 0.16:
            return "whip", 1 - abs(d) / 0.16, (1 if i % 2 else -1)
        if tr == "flash" and 0 <= d <= 0.22:
            return "flash", 1 - d / 0.22, 0
        if tr == "zoom" and -0.05 <= d <= 0.22:
            return "zoom", 1 - max(0.0, d) / 0.22, 0
        if tr == "spin" and -0.18 <= d <= 0.18:
            return "spin", 1 - abs(d) / 0.18, (1 if d < 0 else -1)
        if tr == "blur" and -0.25 <= d <= 0.25:
            return "blur", 1 - abs(d) / 0.25, 0
    return None, 0.0, 0


def warp(segments, t):
    """time remap for slow motion: segments = [[start, end, rate], ...] -> the character's time at real time t"""
    shift = 0.0
    for s, e, r in sorted(segments or []):
        if t <= s:
            break
        shift += (min(t, e) - s) * (1 - r)
    return t - shift
