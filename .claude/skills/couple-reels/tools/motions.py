"""Motion library for the 2D card rig (pure Python: runs in the tests AND inside Blender).

A motion is f(t, bpm, seed) -> pose. A pose holds
  abs:  limb directions in the character's own body frame (see base()), mirrored per side, independent of the art;
  bone deltas in degrees for hips / torso / head / hands / feet / skirt / dupatta (+ = counter-clockwise on camera);
  root_dx, root_dz (metres), root_rot (degrees) and flip (card width: 1 front, -1 mirrored; used for spins).
resolve(pose, rest_angles(rig)) turns it into the flat bone deltas both renderers apply on top of the drawn A-pose.

Motions are beat-locked (they take the song's bpm) so dances land on the beat. Recorded dances
(tools/pose_to_motion.py -> assets/motions/<name>.json) are sampled the same way and stretched to the song's bpm.
"""
import json
import math
import os

BONES = ["hips", "torso", "head", "upper_arm_l", "forearm_l", "hand_l", "upper_arm_r", "forearm_r", "hand_r",
         "thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r", "skirt", "dupatta"]
KEYS = BONES + ["root_dx", "root_dz", "root_rot", "flip", "fs_l", "fs_r", "hs_l", "hs_r", "us_l", "us_r"]
DEFAULTS = {"flip": 1.0, "fs_l": 1.0, "fs_r": 1.0, "hs_l": 1.0, "hs_r": 1.0, "us_l": 1.0, "us_r": 1.0}
S, C, PI = math.sin, math.cos, math.pi


def zero():
    p = {k: DEFAULTS.get(k, 0.0) for k in KEYS}
    p["shape"] = {"l": "relax", "r": "relax"}
    return p


def shape(p, side, name):
    """hand shape for that side: relax (rest), palm (palm up - explaining), point, fist, open (flat, spread)"""
    p.setdefault("shape", {"l": "relax", "r": "relax"})
    p["shape"] = dict(p["shape"], **{side: name})
    return p


def fore(p, side, fs, hs=None):
    """foreshorten the forearm (fs < 1: it points at the camera - a hand held out in front, not across the belly);
    hs scales the hand (closer = bigger), by default with the foreshortening"""
    p["fs_" + side] = fs
    p["hs_" + side] = hs if hs is not None else 1.0 + 0.3 * (1.0 - fs)
    return p


# HANDS STAY IN FRONT OF THE BODY in every conversation move (talk, think, facepalm, whisper, hold...): a forearm that
# comes up travels INWARD (via -180, across the front), never out through 0 - a hand flung out sideways reads as a
# broken arm and leaves the frame in close-ups. tests/test_skill.py (hands_stay_in_front_of_the_body) checks it.
# Limb directions are ABSOLUTE in the character's body frame and mirrored per side, so a motion works on any art:
#   0 = straight out to that side, +90 = straight up, -90 = straight down, below -90 = across the front of the body
#   (-180 = pointing at the other side, -225 = up and across). Angles are continuous - never wrapped - so the author
#   says which way a limb travels: an arm folding in front of the chest goes -90 -> -180, never +90 -> +180.
# Forearm / shin directions are absolute too (not relative to the upper bone). resolve() turns them into the rig's
# bone deltas using the rig's own drawn rest angles.
REST_DEFAULT = {"arm_l": (-70.0, -74.0), "arm_r": (-70.0, -74.0), "leg_l": (-86.0, -88.0), "leg_r": (-86.0, -88.0)}
LIMBS = {"arm": ("upper_arm_", "forearm_"), "leg": ("thigh_", "shin_")}


def base(t=0.0, seed=0.0):
    """relaxed standing pose with breathing: arms hang close to the body with a soft bend at the elbow (the forearm a
    touch forward, so a little shorter on screen), hands relaxed - fingers gently curled, never a flat spread hand;
    the two sides are never identical (no twinning)"""
    p = zero()
    br = S(t * 2 * PI / 3.6 + seed)
    p["abs"] = {"arm_l": [-84 + 1.2 * br, -93 + 1.4 * br], "arm_r": [-85 + 1.2 * br, -97 + 1.0 * br],
                "leg_l": [-87.0, -89.0], "leg_r": [-87.0, -89.0]}
    fore(p, "l", 0.93, 1.0)
    fore(p, "r", 0.9, 1.0)
    p["torso"] = 1.0 * br
    p["head"] = 1.5 * S(t * 2 * PI / 5.1 + seed * 1.7)
    p["root_dz"] = 0.003 * br
    return p


def arm(p, side, upper, fore):
    p["abs"]["arm_" + side] = [upper, fore]
    return p


def leg(p, side, thigh, shin):
    p["abs"]["leg_" + side] = [thigh, shin]
    return p


# Spots on the face and body in units of the character's height, from the neck joint: x = outward toward the reaching
# arm's side, z = up. Measured on the owner's character sheet (26 Dec 2026, art/toon/reference/couple.png), one table per
# body - their heads and arms differ enough that a shared table missed the lips by a finger's width. pose_at() picks the
# table of the rig it poses (rest_angles carries "who"); BODY / SPOTS are the current one.
BODIES = {
    "abhishek": ({"shoulder": (0.0986, -0.0507), "upper": 0.1408, "fore": 0.1355, "hand": 0.042},
                 {"mouth": (0.0, 0.0466), "chin": (0.0, 0.020), "nose": (0.0, 0.0555), "cheek": (0.029, 0.058), "eyes": (0.0, 0.082), "brow": (0.012, 0.101),
                  "forehead": (0.0, 0.119), "ear": (0.052, 0.071), "heart": (-0.025, -0.093), "chest": (0.0, -0.086)}),
    "vidhi": ({"shoulder": (0.0769, -0.0401), "upper": 0.1311, "fore": 0.1232, "hand": 0.044},
              {"mouth": (0.0, 0.0409), "chin": (0.0, 0.0165), "nose": (0.0, 0.0515), "cheek": (0.027, 0.059), "eyes": (0.0, 0.0767), "brow": (0.012, 0.099),
               "forehead": (0.0, 0.119), "ear": (0.050, 0.071), "heart": (-0.022, -0.077), "chest": (0.0, -0.071)})}
BODY, SPOTS = dict(BODIES["abhishek"][0]), dict(BODIES["abhishek"][1])


def use_body(who):
    """the body the next reach() calls are for"""
    b, sp = BODIES.get(who) or BODIES["abhishek"]
    BODY.update(b)
    SPOTS.update(sp)


FACE_SPOTS = ("mouth", "chin", "nose", "cheek", "eyes", "brow", "forehead", "ear")


def reach(spot, elbow="down", dx=0.0, dz=0.0, us=1.0, fs=1.0):
    """(upper, fore) absolute arm directions that put the hand's centre on a body spot (2-bone IK on BODY).
    elbow = down (the lower of the two elbow positions) | up (raised out to the side: a phone at the ear, a salute,
    shading the eyes). us / fs = the upper arm / forearm foreshortened (coming toward the camera). The forearm always
    comes up INWARD (via -180), never out through 0."""
    tx, tz = SPOTS[spot]
    tx, tz = tx + dx, tz + dz
    sx, sz = BODY["shoulder"]
    a, b = BODY["upper"] * us, BODY["fore"] * fs + BODY["hand"]
    vx, vz = tx - sx, tz - sz
    L = max(abs(a - b) + 1e-4, min(a + b - 1e-4, math.hypot(vx, vz)))
    phi = math.degrees(math.atan2(vz, vx))
    alpha = math.degrees(math.acos(max(-1.0, min(1.0, (a * a + L * L - b * b) / (2 * a * L)))))
    c1, c2 = phi + alpha, phi - alpha
    z1, z2 = math.sin(math.radians(c1)), math.sin(math.radians(c2))
    if elbow == "down":
        up = c1 if z1 <= z2 else c2
    else:                                              # raised: the elbow that points out to the side, never across the face
        up = c1 if math.cos(math.radians(c1)) >= math.cos(math.radians(c2)) else c2
    while up > 90:                                     # continuous with the rest pose (-84): never wrapped past straight up
        up -= 360
    ex, ez = sx + a * math.cos(math.radians(up)), sz + a * math.sin(math.radians(up))
    k = L / max(1e-6, math.hypot(vx, vz))              # an out-of-reach target: aim at it
    fo = math.degrees(math.atan2(sz + vz * k - ez, sx + vx * k - ex))
    if fo > 0:
        fo -= 360
    return up, fo


def to_spot(p, side, spot, k, elbow="down", dx=0.0, dz=0.0, start=(-84.0, -88.0), us=None, fs=None):
    """blend one arm from rest (k = 0) to the hand on a body spot (k = 1). A hand to the own FACE with the elbow down
    brings the elbow forward (both arm bones foreshortened) - in a flat front view that is what keeps the elbow at the
    side instead of swinging across the chest. Elsewhere the forearm straightens out of its rest foreshortening."""
    face = spot in FACE_SPOTS and elbow == "down"
    us = (0.62 if face else 1.0) if us is None else us
    fs = (0.74 if face else 1.0) if fs is None else fs
    up, fo = reach(spot, elbow, dx, dz, us, fs)
    arm(p, side, start[0] + (up - start[0]) * k, start[1] + (fo - start[1]) * k)
    fs0 = p.get("fs_" + side, 1.0)
    fore(p, side, fs0 + (fs - fs0) * k, 1.0 + 0.08 * k * (1.0 - fs))
    p["us_" + side] = 1.0 + (us - 1.0) * k
    return p


def _palms_together(p, k):
    """namaste / prayer: both palms pressed together at the heart, fingers up - never crossed"""
    for s_ in "lr":
        to_spot(p, s_, "chest", k, dx=-0.014, dz=-0.035)
        if k > 0.5:
            p["abs"]["hand_" + s_] = [95.0 - 360.0]      # fingers straight up (the forearm came up inward, via -180)
            shape(p, s_, "namaste")
    return p


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def rest_angles(rig):
    """the rig's drawn rest directions in the same mirrored body frame (from its joints in metres)"""
    J = rig["joints"]
    out = {"who": rig.get("who")}
    use_body(out["who"])
    for limb, names in (("arm", ("shoulder", "elbow", "wrist")), ("leg", ("hip", "knee", "ankle"))):
        for s in "lr":
            a, b, c = (J["%s_%s" % (n, s)] for n in names)
            ang = []
            for p0, p1 in ((a, b), (b, c)):
                dx, dz = p1[0] - p0[0], p1[1] - p0[1]
                if s == "r":
                    dx = -dx
                th = math.degrees(math.atan2(dz, dx))
                ang.append(th)
            out["%s_%s" % (limb, s)] = tuple(ang)
    return out


def resolve(p, rest=None):
    """pose with absolute limb directions -> flat bone deltas the renderers apply"""
    rest = rest or REST_DEFAULT
    out = {k: p.get(k, DEFAULTS.get(k, 0.0)) for k in KEYS}
    out["shape"] = dict(p.get("shape") or {"l": "relax", "r": "relax"})
    for key, val in p.get("abs", {}).items():
        if key.startswith("hand_") or val is None:
            continue
        t_up, t_lo = val
        limb, s = key.split("_")
        r_up, r_lo = rest[key]
        d_up = t_up - r_up
        d_lo = (t_lo - r_lo) - d_up
        sign = 1.0 if s == "l" else -1.0
        up_bone, lo_bone = LIMBS[limb]
        out[up_bone + s] += sign * d_up
        out[lo_bone + s] += sign * d_lo
    for s in "lr":                                    # a hand given its own direction (palm up: fingers to the camera)
        hd = p.get("abs", {}).get("hand_" + s)
        if hd is not None and "arm_" + s in p.get("abs", {}):
            out["hand_" + s] += (1.0 if s == "l" else -1.0) * (hd[0] - p["abs"]["arm_" + s][1])
    return out


# ------------------------------------------------------------------ procedural motions: f(t, bpm, seed) -> pose
def _h(seed, k):
    """a stable pseudo-random number in [0, 1) from (seed, k)"""
    x = math.sin(seed * 12.9898 + k * 78.233) * 43758.5453
    return x - math.floor(x)


def m_idle(t, bpm, seed):
    """listening / standing: relaxed, with a variant per segment so two listeners (or two lines) never look cloned -
    arms soft at the sides, or one hand resting in front of the hip; small nods while the partner talks"""
    p = base(t, seed)
    v = _h(seed, 1)
    if v > 0.62:                                    # one hand rests in front of the hip, the other hangs soft
        sd = "l" if v > 0.81 else "r"
        k = ease(min(1.0, t / 0.6))
        arm(p, sd, -82 - 4 * k, -97 - 32 * k)
        fore(p, sd, 1.0 - 0.3 * k)
    p["head"] += 1.6 * S(t * 2 * PI / 1.7 + seed * 3) * (0.5 + 0.5 * S(t * 0.9 + seed))      # small listening nods
    return p


def m_sway(t, bpm, seed):
    ph = t / (2 * 60.0 / bpm) * 2 * PI
    p = base(t, seed)
    p["root_rot"] = 3.5 * S(ph)
    p["root_dx"] = 0.03 * S(ph)
    p["hips"] = 4 * S(ph)
    p["torso"] -= 3 * S(ph)
    p["head"] += 3 * S(ph - 0.6)
    arm(p, "l", -86 + 3 * S(ph), -92 + 4 * S(ph))           # the long new-look arms swing less: hands stay by the hips
    arm(p, "r", -86 - 3 * S(ph), -92 - 4 * S(ph))
    return p


def m_couple_sway(t, bpm, seed):
    """slow sway, her/his near arm reaching toward the partner (the plan mirrors the character to face them)"""
    p = m_sway(t * 0.5, bpm, seed)
    arm(p, "l", -45, -20)
    p["head"] += 4
    return p


def m_clap(t, bpm, seed):
    k = 0.5 + 0.5 * C(t / (60.0 / bpm) * 2 * PI)          # 1 = hands together on the beat
    p = base(t, seed)
    for s in "lr":                                    # palms meet at the chest on the beat, open a hand's width between
        up, fo = reach("chest", dx=0.014 + 0.055 * (1 - k), dz=0.0)
        arm(p, s, up, fo)
        fore(p, s, 1.0, 1.0)
        p["abs"]["hand_" + s] = [-255.0]              # fingers up, palm to palm
        shape(p, s, "namaste")
    p["root_dz"] -= 0.012 * k
    p["head"] += 2 * k
    return p


def m_wave(t, bpm, seed):
    p = base(t, seed)
    arm(p, "r", 55, 95 + 22 * S(t * 2 * PI * 1.6))
    p["head"] += 4
    return p


def m_namaste(t, bpm, seed):
    k = ease(min(1.0, t / 0.6))
    p = base(t, seed)
    _palms_together(p, k)
    p["head"] = -6 * k
    p["root_dz"] -= 0.01 * k
    return p


def m_thumka(t, bpm, seed):
    """the hip pop on every second beat: one hand curved over the head, the other on the hip"""
    b = 60.0 / bpm
    ph = (t / (2 * b)) % 1.0
    pop = math.exp(-ph * 6) - math.exp(-((ph - 0.5) % 1.0) * 6)
    p = base(t, seed)
    p["hips"] = 9 * pop
    p["root_dx"] = 0.05 * pop
    p["torso"] = -6 * pop
    p["head"] = 5 * pop
    arm(p, "l", 55 + 6 * S(t / b * PI), 100 + 8 * S(t / b * PI))   # hand curves above the head, never across the face
    arm(p, "r", -45, -160)
    leg(p, "l", -87 + 6 * max(0, pop), -89)
    leg(p, "r", -87 + 6 * max(0, -pop), -89)
    return p


def m_bhangra_shoulders(t, bpm, seed):
    b = 60.0 / bpm
    ph = t / b * 2 * PI
    p = base(t, seed)
    for i, s in enumerate("lr"):
        arm(p, s, 50 + 12 * S(ph + i * PI), 95 + 10 * S(ph + i * PI))
    p["torso"] = 4 * S(ph)
    p["head"] = -3 * S(ph)
    p["root_dz"] = -0.03 * abs(S(ph / 2))
    if S(ph / 2) > 0:
        leg(p, "l", -60, -100)
    return p


def m_twirl(t, bpm, seed, period=None):
    T = period or 4 * 60.0 / bpm
    ph = (t % T) / T
    p = base(t, seed)
    p["flip"] = C(2 * PI * ease(ph))
    arm(p, "l", -10, 5)
    arm(p, "r", -10, 5)
    p["skirt"] = 7 * S(2 * PI * ph)
    p["root_dz"] = -0.015 * S(PI * ph)
    return p


def m_slow_twirl(t, bpm, seed):
    return m_twirl(t, bpm, seed, period=8 * 60.0 / bpm)


def m_fist_pump(t, bpm, seed):
    k = 0.5 + 0.5 * S(t / (60.0 / bpm) * 2 * PI)
    p = base(t, seed)
    arm(p, "r", 28 + 14 * k, 56 + 30 * k)                 # the fist pumps up beside the head, never over the face
    arm(p, "l", -45, -160)
    p["root_dz"] = -0.02 * (1 - k)
    p["head"] = 4 * k
    return p


def m_high_five(t, bpm, seed):
    """reach up toward the partner and back (plan: the reaching side faces the partner)"""
    k = ease(min(1.0, t / 0.4)) - ease(max(0.0, (t - 1.2) / 0.4))
    p = base(t, seed)
    arm(p, "l", -84 + 140 * k, -88 + 165 * k)
    p["torso"] = 5 * k
    return p


def m_victory_jump(t, bpm, seed):
    ph = (t % (2 * 60.0 / bpm)) / (2 * 60.0 / bpm)
    h = max(0.0, S(PI * min(1.0, ph * 1.6)))
    p = base(t, seed)
    for s in "lr":                                    # a V over the head: chibi arms straight up would cover the face
        arm(p, s, 18 + 22 * h, 40 + 26 * h)
        leg(p, s, -87 + 12 * h, -89 - 20 * h)
    p["root_dz"] = 0.16 * h
    return p


def m_challenge_point(t, bpm, seed):
    b = 60.0 / bpm
    p = base(t, seed)
    arm(p, "r", 5, 2 + 4 * S(t / b * 2 * PI))
    arm(p, "l", -45, -160)
    p["torso"] = -3
    p["head"] = -4 + 3 * S(t / b * 2 * PI)
    return p


def m_hand_heart(t, bpm, seed):
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    for s in "lr":                                    # fingertips meet in a heart at the upper chest, never crossed
        to_spot(p, s, "chest", k, dx=0.03, dz=0.035)
        if k > 0.5:
            p["abs"]["hand_" + s] = [p["abs"]["arm_" + s][1] - 35]
    p["head"] = 6 * S(t * 2.4)
    return p


def m_point_cam(t, bpm, seed):
    """points at YOU (the viewer): the arm comes forward, so the forearm is short on screen and the pointing hand big -
    not an arm stretched out sideways (Dec 2026 fix); a little jab on the word"""
    k = ease(min(1.0, t / 0.3))
    jab = 0.5 + 0.5 * S(t * 2 * PI / 0.8)
    p = base(t, seed)
    arm(p, "l", -84 + k * 12, -94 - k * (124 + 8 * jab))       # the hand up at the chest, toward the lens
    fore(p, "l", 1.0 - k * (0.58 + 0.04 * jab), 1.0 + k * (0.32 + 0.05 * jab))
    if k > 0.4:
        p["abs"]["hand_l"] = [-96 - 6 * jab]
    shape(p, "l", "aim" if k > 0.4 else "relax")
    p["head"] = 3 * S(t * 3) - 2 * jab
    return p


def m_retro_twist(t, bpm, seed):
    ph = t / (60.0 / bpm) * 2 * PI
    p = base(t, seed)
    p["hips"] = 10 * S(ph)
    p["torso"] = -10 * S(ph)
    p["root_dz"] = -0.04 - 0.02 * abs(S(ph))
    for s in "lr":
        arm(p, s, -60, -5 + 15 * S(ph))
        leg(p, s, -72, -104)
    return p


def m_shoulder_shimmy(t, bpm, seed):
    sh = S(t / (60.0 / bpm) * 4 * PI)
    p = base(t, seed)
    p["torso"] = 3 * sh
    p["head"] = -2 * sh
    arm(p, "l", -78 + 6 * sh, -80 + 6 * sh)
    arm(p, "r", -78 - 6 * sh, -80 - 6 * sh)
    return p


def m_baraat_dance(t, bpm, seed):
    """baraat celebration step (on foot - never on a horse): both arms up, alternating knee lifts"""
    ph = t / (60.0 / bpm) * 2 * PI
    p = m_bhangra_shoulders(t, bpm, seed)
    arm(p, "l", 70 + 8 * S(ph), 100 + 8 * S(ph))
    arm(p, "r", 70 - 8 * S(ph), 100 - 8 * S(ph))
    return p


def m_varmala_raise(t, bpm, seed):
    """hold the garland at the chest, then lift it up and over"""
    k = ease(min(1.0, t / 1.2))
    p = base(t, seed)
    for s in "lr":                                    # garland ends held up beside the shoulders, elbows down - the
        arm(p, s, -84 - 20 * k + 42 * k * k, -88 + 148 * k + 36 * k * k)   # face stays free (chibi arms are short)
        fore(p, s, 0.92)
    p["head"] = 4 * k
    return p


def m_shy_smile(t, bpm, seed):
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    to_spot(p, "r", "cheek", k, dx=0.03, dz=-0.03)
    p["head"] = -8 * k + 2 * S(t * 2)
    p["torso"] = -3 * k
    return p


def m_bow(t, bpm, seed):
    k = ease(min(1.0, t / 0.6)) - ease(max(0.0, (t - 1.4) / 0.6))
    p = base(t, seed)
    p["head"] = -14 * k
    p["root_dz"] = -0.03 * k
    to_spot(p, "l", "chest", k, dx=0.025, dz=0.0)         # a hand on the heart
    shape(p, "l", "palm" if k > 0.5 else "relax")
    return p


def m_toast(t, bpm, seed):
    k = ease(min(1.0, t / 0.6))
    p = base(t, seed)
    arm(p, "r", -84 + 70 * k, -88 + 170 * k)
    p["head"] = 3 * k
    return p


def m_look_at_partner(t, bpm, seed):
    p = base(t, seed)
    p["head"] += 7
    p["torso"] += 2
    return p


def m_hop_back(t, bpm, seed):
    k = ease(min(1.0, t / 0.25))
    p = base(t, seed)
    p["root_dz"] = 0.05 * S(PI * min(1.0, t / 0.35))
    p["root_rot"] = -4 * k
    for s in "lr":
        arm(p, s, -84 + 80 * k, -88 + 140 * k)
    return p


def m_laugh_bounce(t, bpm, seed):
    p = base(t, seed)
    p["root_dz"] = -0.012 * abs(S(t * 2 * PI * 3))
    p["torso"] = 3 * S(t * 2 * PI * 3)
    p["head"] = 6
    arm(p, "r", -105, -175)
    return p


def m_walk_in_place(t, bpm, seed):
    ph = t / (60.0 / bpm) * PI
    p = base(t, seed)
    leg(p, "l", -87 + 5 * S(ph), -89 - 8 * max(0, S(ph)))
    leg(p, "r", -87 - 5 * S(ph), -89 - 8 * max(0, -S(ph)))
    arm(p, "l", -84 - 8 * S(ph), -86 - 8 * S(ph))
    arm(p, "r", -84 + 8 * S(ph), -86 + 8 * S(ph))
    p["root_dz"] = -0.015 * abs(C(ph))
    return p


# ------------------------------------------------------------------ holding things (Valentine's Week props, data/props.json)
# These use the LEFT arm = Abhishek's inner arm (towards Vidhi); the plan mirrors them for Vidhi (TOWARD), so both hold
# and give with the hand nearest the partner. animatic.py draws the prop at that hand.
def m_hold(t, bpm, seed):
    """carry it at the waist, in front (a rose, a box, a little teddy): the hand closed round it"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    arm(p, "l", -84 + 4 * k, -88 - 26 * k + 2 * S(t * 2.1 + seed))
    fore(p, "l", 1.0 - 0.12 * k, 1.0)
    shape(p, "l", "fist")
    return p


def m_hold_talk(t, bpm, seed, beats=None):
    """talks with the free (outer) hand, keeps holding it with the inner hand"""
    p = m_talk(t, bpm, seed, beats, only="r")
    q = m_hold(t, bpm, seed)
    p["abs"]["arm_l"] = q["abs"]["arm_l"]
    p["fs_l"], p["hs_l"], p["hand_l"] = q["fs_l"], q["hs_l"], 0.0
    shape(p, "l", "fist")
    return p


def m_offer(t, bpm, seed):
    """holds it out to the partner at chest height, a small lean in"""
    k = ease(min(1.0, t / 0.55))
    p = base(t, seed)
    arm(p, "l", -84 + 62 * k, -88 + 92 * k + 2 * S(t * 3))
    p["root_rot"] = -3 * k
    p["head"] = -5 * k
    p["torso"] = -2 * k
    return p


def m_hug_prop(t, bpm, seed):
    """hugs it to the chest with both arms (the giant teddy)"""
    k = ease(min(1.0, t / 0.45))
    p = base(t, seed)
    to_spot(p, "l", "chest", k, dx=-0.02, dz=-0.02)       # both arms wrapped round it, one above the other
    to_spot(p, "r", "chest", k, dx=-0.02, dz=-0.06)
    p["head"] = 4 * S(t * 1.8 + seed) * k
    p["root_rot"] = 2.5 * S(t * 1.8 + seed) * k
    return p


def m_smell(t, bpm, seed):
    """brings the rose up under the chin, a happy sniff - aww"""
    k = ease(min(1.0, t / 0.6))
    p = base(t, seed)
    to_spot(p, "l", "chin", k, dz=-0.07)
    shape(p, "l", "fist")
    p["head"] = -6 * k
    return p


def m_cheeks(t, bpm, seed):
    """both hands up to the cheeks: 'aww' / 'oh my god'"""
    k = ease(min(1.0, t / 0.35))
    p = base(t, seed)
    for s_ in "lr":
        to_spot(p, s_, "cheek", k, dx=0.03, dz=-0.03)
        shape(p, s_, "palm" if k > 0.5 else "relax")
    p["head"] = 4 * S(t * 3) * k
    p["root_dz"] = 0.01 * k
    return p


def m_blow_kiss(t, bpm, seed):
    """hand to the lips, then the kiss flies to the partner"""
    p = base(t, seed)
    up, fo = reach("mouth", dz=-0.032)
    if t < 0.55:
        k = ease(t / 0.55)
        to_spot(p, "l", "mouth", k, dz=-0.032)
        p["head"] = -3 * k
    else:
        k = ease(min(1.0, (t - 0.55) / 0.35))
        arm(p, "l", up + (-20 - up) * k, fo + (12 - fo) * k)
        shape(p, "l", "palm" if k > 0.5 else "relax")
        p["head"] = -3 + 6 * k
    return p


def m_phone(t, bpm, seed):
    """looks down at the phone held in front of the chest, thumb scrolling"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    to_spot(p, "l", "chest", k, dx=0.035, dz=-0.03 + 0.003 * S(t * 4))
    fore(p, "l", 1.0 - 0.2 * k, 1.0)
    shape(p, "l", "fist")
    p["head"] = -7 * k
    return p


def m_hold_up(t, bpm, seed):
    """holds it up high on the inner side (a sparkler, the 2027 balloons, a kite on its string), a little wave"""
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    arm(p, "l", -84 + 120 * k, -88 + 165 * k + 6 * S(t * 3.2 + seed))
    p["head"] = 3 * k
    return p


def m_drum(t, bpm, seed):
    """plays the dhol hung at the chest: both hands beat it, the head bobs on the beat"""
    ph = t / (60.0 / bpm) * 2 * PI
    k = ease(min(1.0, t / 0.35))
    p = base(t, seed)
    for s_, off in (("l", 0.0), ("r", PI)):                 # elbows out, forearms toward the drum (foreshortened), a hand on each end
        arm(p, s_, -84 + k * (24 + 3 * S(ph + off)), -88 - k * (80 + 10 * S(ph + off)))
        fore(p, s_, 1.0 - 0.45 * k)
    p["head"] = 4 * S(ph) * k
    p["root_dz"] = -0.01 * abs(S(ph)) * k
    return p


def m_salute(t, bpm, seed):
    """Republic Day salute: the right hand rises IN FRONT of the body to the brow, chin up"""
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    to_spot(p, "r", "brow", k, "up", dx=0.03, dz=0.004)
    shape(p, "r", "namaste" if k > 0.5 else "relax")
    p["head"] = 3 * k
    p["torso"] = 1.5 * k
    return p


def m_fly_kite(t, bpm, seed):
    """flies a kite: the inner hand up holding the string, the outer hand tugging the manja in short pulls"""
    k = ease(min(1.0, t / 0.5))
    tug = max(0.0, S(t * 2 * PI / 0.8 + seed)) ** 2
    p = base(t, seed)
    arm(p, "l", -84 + 112 * k, -88 + 160 * k)
    arm(p, "r", -84 + 10 * k, -88 - k * (70 + 30 * tug))
    p["head"] = 8 * k
    p["root_rot"] = -2 * tug * k
    return p


def strokes(t, seed, beats=None, lead=0.08):
    """co-speech gesture strokes (McNeill / Kendon: preparation -> stroke -> hold -> retraction; the stroke apex lands
    just BEFORE the stressed syllable): `beats` = word onsets in s from the line start (make_plan.py adds them from
    the voice timings), else a seeded speech rhythm. Returns (envelope 0..1 at t, index of the current stroke)."""
    if beats is None:
        beats, x, k = [], 0.25 + 0.2 * _h(seed, 7), 0
        while x < 12.0:
            beats.append(x)
            k += 1
            x += 0.55 + 0.4 * _h(seed, 10 + k)
    env, idx = 0.0, -1
    for i, b in enumerate(beats):
        a = b - lead
        if t < a - 0.16:
            break
        rise = ease((t - (a - 0.16)) / 0.16)                     # quick stroke up to the apex
        fall = 1.0 - ease((t - (a + 0.06)) / 0.38)               # short hold, then eases back
        e = min(rise, fall) * (1.0 if i == 0 else 0.6 + 0.4 * _h(seed, 40 + i))
        if e > env:
            env, idx = e, i
    return env, idx


def m_talk(t, bpm, seed, beats=None, only=None):
    """talking with the hands, the way people do (research Dec 2026): the gesture lives in front of the torso
    (McNeill's centre gesture space), the forearm comes FORWARD toward the camera (drawn shorter - foreshortened),
    the palm opens upward (the casual explaining hand), and the strokes land on the stressed words. One hand leads
    (seeded per line: right, left, or both with the second smaller and later - never twinned); the other hand
    rests relaxed. Never a forearm laid flat across the belly, never a hand flung out sideways."""
    k = ease(min(1.0, t / 0.3))
    p = base(t, seed)
    mode = _h(seed, 3)
    lead_side = "r" if mode < 0.55 or mode >= 0.82 and _h(seed, 4) < 0.5 else "l"
    both = mode >= 0.82
    if only:                                               # the other hand is busy (holding something)
        lead_side, both = only, False
    env, idx = strokes(t, seed, beats)
    big = 0.35 * _h(seed, 60 + max(idx, 0))                    # some strokes reach higher (emphasis)

    def gesture(sd, e, amp):
        low = 1.0 - amp                                         # the second hand sits lower and closer (no twins)
        up = -81 + k * (4 + 3 * amp * e - 3 * low)              # elbow eases a little away from the body
        fa = -97 - k * (93 - 14 * low + amp * e * (22 + 18 * big))      # forearm comes forward, hand to belly height
        arm(p, sd, up, fa)                                       # on the stroke
        fore(p, sd, 1.0 - k * (0.5 - 0.2 * low + 0.04 * amp * e), 1.0 + k * (0.1 + 0.06 * e))
        if k > 0.4:                                             # palm up, fingers toward the camera (they point down
            p["abs"]["hand_" + sd] = [-84 + 16 * amp * e]       # on screen), flicking open on the beat
            shape(p, sd, "palm")

    gesture(lead_side, env, 1.0)
    if both:
        env2, _ = strokes(t - 0.12, seed + 5.1, beats)
        gesture("l" if lead_side == "r" else "r", env2, 0.55)
    p["head"] = 1.8 * S(t * 2 * PI / 0.9 + seed) - 2.2 * env           # nods into the stressed word
    p["torso"] = 1.2 * S(t * 2 * PI / 1.3 + seed) + 0.8 * env
    return p


def m_shrug(t, bpm, seed):
    """'who, me?' - both forearms out, palms up, shoulders and head tilt"""
    k = ease(min(1.0, t / 0.35))
    p = base(t, seed)
    for s in "lr":                                    # elbows by the waist, forearms out and FORWARD, palms up - the
        arm(p, s, -84 + 6 * k, -88 + 50 * k + 4 * S(t * 3))   # hands stay near the body (and in a close-up's frame)
        fore(p, s, 1.0 - 0.38 * k)
    p["head"] = 8 * k * S(t * 1.5 + 0.8)
    p["root_dz"] = 0.01 * k
    return p


def m_facepalm(t, bpm, seed):
    """hand up to the forehead, head down a little - comic despair"""
    k = ease(min(1.0, t / 0.45))
    p = base(t, seed)
    to_spot(p, "r", "brow", k, dx=-0.012, dz=-0.008)                  # forearm sweeps up IN FRONT (not out) to the forehead
    shape(p, "r", "palm" if k > 0.5 else "relax")
    p["head"] = -9 * k + 1.5 * S(t * 2)
    p["torso"] = -2 * k
    return p


def m_think(t, bpm, seed):
    """hand to the chin, head tilted, eyes up"""
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    to_spot(p, "l", "chin", k, dz=-0.035)                        # hand rises in front of the chest to the chin
    shape(p, "l", "fist" if k > 0.5 else "relax")
    arm(p, "r", -84 - 25 * k, -88 - 85 * k)
    p["head"] = 7 * k + 2 * S(t * 1.3)
    return p


def m_whisper(t, bpm, seed):
    """hand at the side of the mouth, leaning in (the plan turns them toward the partner)"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    to_spot(p, "r", "mouth", k, dx=0.02, dz=-0.022)                # up in front of the body to the side of the mouth
    shape(p, "r", "namaste" if k > 0.5 else "relax")
    p["head"] = 6 * k
    p["torso"] = 4 * k
    return p


def m_eat_popcorn(t, bpm, seed):
    """the tub in the inner hand at the waist, the other hand tub -> lips and back, every ~1.4 s (the plan mirrors it for
    Vidhi, so the tub is always in the prop hand)"""
    ph = (t % 1.4) / 1.4
    k = ease(min(1.0, ph / 0.35)) - ease(max(0.0, (ph - 0.55) / 0.35))
    p = base(t, seed)
    arm(p, "l", -84 + 30, -88 - 72)                                    # the tub, held low in front
    fore(p, "l", 0.85)
    up, fo = reach("mouth", dz=-0.034)
    arm(p, "r", -54 + (up + 54) * k, -150 + (fo + 150) * k)            # tub -> lips
    p["head"] = -3 + 2 * k
    return p


# ------------------------------------------------------------------ person moments (the wide world: sport, travel, home,
# office, prayer). The prop hand is the LEFT (inner) arm, as in the holding moves; the plan mirrors the TOWARD ones for
# Vidhi. A bat / ladle / trekking pole turns with the hand (props.json "rotate"). Cycles loop, so a long line keeps going.
def _cyc(t, period, seed=0.0):
    return ((t + 0.37 * seed) % period) / period


def m_bat_swing(t, bpm, seed):
    """cricket: guard, backlift, the drive and the follow-through - head down over the ball"""
    ph = _cyc(t, 1.9)
    lift = ease(min(1.0, ph / 0.35)) * (1 - ease(max(0.0, (ph - 0.42) / 0.1)))
    drive = ease(max(0.0, min(1.0, (ph - 0.42) / 0.14))) * (1 - ease(max(0.0, (ph - 0.75) / 0.25)))
    p = base(t, seed)
    arm(p, "l", -86 + 50 * lift - 12 * drive, -100 + 188 * lift - 42 * drive)     # the drive ends low, bat in frame
    arm(p, "r", -96 + 40 * lift - 10 * drive, -150 + 120 * lift - 30 * drive)
    fore(p, "r", 0.78)
    leg(p, "l", -84 - 3 * lift, -88)
    leg(p, "r", -92 + 3 * lift, -91)
    p["root_rot"] = -4 * lift + 5 * drive
    p["torso"] = -3 * drive
    p["head"] = -6 + 2 * lift
    p["root_dz"] = -0.01
    return p


def m_bowl(t, bpm, seed):
    """cricket: a little run-up hop, the bowling arm wheels up over the head and comes down across the front"""
    ph = _cyc(t, 2.0)
    w = ease(max(0.0, min(1.0, (ph - 0.3) / 0.35)))
    hop = max(0.0, S(PI * min(1.0, ph / 0.3)))
    p = base(t, seed)
    a = -88 + 280 * w if ph >= 0.3 else -88
    arm(p, "l", a, a + 4)
    arm(p, "r", -84 + 40 * (1 - w), -88 + 50 * (1 - w))
    p["root_dz"] = 0.05 * hop
    p["torso"] = -5 * w
    p["head"] = 4 * (1 - w) - 3 * w
    return p


def m_kick_ball(t, bpm, seed):
    """football: arms out for balance, the inner leg swings back and kicks out"""
    ph = _cyc(t, 1.6)
    back = ease(min(1.0, ph / 0.3)) * (1 - ease(max(0.0, (ph - 0.3) / 0.12)))
    kick = ease(max(0.0, min(1.0, (ph - 0.32) / 0.12))) * (1 - ease(max(0.0, (ph - 0.6) / 0.3)))
    p = base(t, seed)
    leg(p, "l", -87 - 10 * back + 42 * kick, -89 - 22 * back + 40 * kick)
    leg(p, "r", -88, -90)
    arm(p, "l", -84 + 34 * kick, -88 + 30 * kick)
    arm(p, "r", -84 + 40 * (back + kick), -88 + 50 * (back + kick))
    p["root_rot"] = 4 * kick
    p["head"] = -6
    return p


def m_fan_cheer(t, bpm, seed):
    """in the stands: the inner hand stays up (the foam finger), the outer fist pumps, little jumps on the beat"""
    beat = 60.0 / bpm
    ph = (t % beat) / beat
    k = ease(min(1.0, t / 0.4))
    h = max(0.0, S(PI * ph)) * k
    p = base(t, seed)
    arm(p, "l", -84 + 146 * k, -88 + 180 * k + 8 * S(t * 2 * PI / beat))
    arm(p, "r", -84 + k * (80 + 30 * h), -88 + k * (128 + 30 * h))
    p["root_dz"] = 0.06 * h
    p["head"] = 6 * k
    return p


def m_type_laptop(t, bpm, seed):
    """office: both hands forward at the waist, fingers tapping fast, head down at the screen"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    for s_, o in (("l", 0.0), ("r", 1.9)):
        tap = 4 * max(0.0, S(t * 2 * PI * 4.3 + o + seed))
        arm(p, s_, -84 + 8 * k, -88 - k * (64 + tap))
        fore(p, s_, 1.0 - 0.4 * k, 1.0 + 0.08 * k)
        shape(p, s_, "relax")
    p["head"] = -8 * k
    return p


def m_stir_cook(t, bpm, seed):
    """kitchen: the ladle goes round the pot in front, the other hand on the counter edge"""
    k = ease(min(1.0, t / 0.4))
    a = t * 2 * PI / 1.3 + seed
    p = base(t, seed)
    arm(p, "l", -84 + k * (10 + 6 * C(a)), -88 - k * (54 + 14 * S(a)))
    fore(p, "l", 1.0 - 0.32 * k)
    arm(p, "r", -84 + 4 * k, -88 - 40 * k)
    p["head"] = -7 * k + 1.5 * S(a)
    return p


def m_taste(t, bpm, seed):
    """chakh ke dekho: the ladle stays in the pot (inner hand), the other hand brings a taste to the lips, a happy
    little nod - mmm"""
    k = ease(min(1.0, t / 0.6))
    nod = S(max(0.0, t - 0.7) * 2 * PI / 0.6) if t > 0.7 else 0.0
    p = base(t, seed)
    arm(p, "l", -84 + 10 * k, -88 - 56 * k)
    fore(p, "l", 1.0 - 0.3 * k)
    to_spot(p, "r", "mouth", k, dz=-0.034)
    p["head"] = -6 * k + 3 * nod
    p["root_dz"] = 0.006 * k
    return p


def m_aarti(t, bpm, seed):
    """prayer room: the aarti thali circles slowly, clockwise, in front of the murti; head gently bowed"""
    k = ease(min(1.0, t / 0.8))
    a = t * 2 * PI / 2.6 + seed
    p = base(t, seed)
    to_spot(p, "l", "chest", k, dx=0.03 + 0.03 * C(a), dz=-0.035 + 0.025 * S(a))
    fore(p, "l", 1.0 - 0.25 * k, 1.0)
    shape(p, "l", "fist")
    to_spot(p, "r", "chest", k, dx=0.03, dz=0.0)             # the other hand rests at the heart
    shape(p, "r", "palm" if k > 0.5 else "relax")
    p["head"] = -5 * k
    p["torso"] = -1 * k
    return p


def m_pray(t, bpm, seed):
    """hands folded at the heart, head bowed, very still - the eyes close (expression), no sway"""
    k = ease(min(1.0, t / 0.8))
    p = base(t, seed)
    _palms_together(p, k)
    p["head"] = -9 * k
    p["torso"] = -1.5 * k
    p["root_dz"] = 0.0
    return p


def m_yawn_stretch(t, bpm, seed):
    """bedroom / office: both arms up over the head in a long stretch, up on the toes, then back down"""
    up = ease(min(1.0, t / 0.8)) * (1 - ease(max(0.0, (t - 2.2) / 0.7)))
    p = base(t, seed)
    for s_ in "lr":
        arm(p, s_, -84 + 124 * up, -88 + 150 * up)
    p["head"] = 7 * up
    p["root_dz"] = 0.02 * up
    return p


def m_phone_call(t, bpm, seed):
    """phone at the ear (inner hand), head tilted into it, the free hand talks a little"""
    k = ease(min(1.0, t / 0.45))
    p = base(t, seed)
    to_spot(p, "l", "ear", k, "up", dx=0.03, dz=-0.012)
    shape(p, "l", "fist")
    p["abs"]["arm_r"] = [-84 + 6 * k, -88 - 28 * k + 6 * S(t * 3 + seed)]
    p["head"] = -5 * k
    return p


def m_selfie(t, bpm, seed):
    """phone held up and out at arm's length on the partner's side, chin up, a tilt - smile"""
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    arm(p, "l", -84 + 120 * k, -88 + 140 * k + 3 * S(t * 2.2))
    fore(p, "l", 1.0 - 0.2 * k)
    arm(p, "r", -84 + 4 * k, -88 - 50 * k)
    p["head"] = 6 * k
    p["root_rot"] = -3 * k
    return p


def m_shiver(t, bpm, seed):
    """cold (glacier, snow): arms wrapped round the body, a fast little shiver"""
    k = ease(min(1.0, t / 0.4))
    sh = S(t * 2 * PI * 9.0)
    p = base(t, seed)
    for s_ in "lr":
        arm(p, s_, -84 - 12 * k, -88 - 82 * k + 3 * sh)
        fore(p, s_, 1.0 - 0.15 * k)
    p["root_dx"] = 0.004 * sh * k
    p["head"] = -4 * k + 1.2 * sh
    p["root_dz"] = -0.012 * k
    return p


def m_throw_snowball(t, bpm, seed):
    """wind up over the shoulder, then the throw toward the partner"""
    ph = _cyc(t, 1.8)
    wind = ease(min(1.0, ph / 0.4)) * (1 - ease(max(0.0, (ph - 0.45) / 0.1)))
    thr = ease(max(0.0, min(1.0, (ph - 0.45) / 0.12))) * (1 - ease(max(0.0, (ph - 0.75) / 0.25)))
    p = base(t, seed)
    arm(p, "l", -84 + 130 * wind + 84 * thr, -88 + 170 * wind + 98 * thr)
    arm(p, "r", -84 + 20 * thr, -88 + 30 * thr)
    p["root_rot"] = 4 * wind - 6 * thr
    p["head"] = 3 * wind
    return p


def m_hike(t, bpm, seed):
    """trekking: a strong step in place, leaning in, the pole planted with the step"""
    ph = t / (60.0 / min(bpm, 100)) * PI
    p = base(t, seed)
    leg(p, "l", -87 + 6 * S(ph), -89 - 12 * max(0, S(ph)))
    leg(p, "r", -87 - 6 * S(ph), -89 - 12 * max(0, -S(ph)))
    arm(p, "l", -82 + 10 * S(ph), -100 + 6 * S(ph))
    arm(p, "r", -84 - 8 * S(ph), -88 - 10 * S(ph))
    p["torso"] = -4
    p["head"] = -3 + 1.5 * S(2 * ph)
    p["root_dz"] = -0.02 * abs(C(ph))
    return p


def m_steer(t, bpm, seed):
    """driving: both hands on the wheel at the chest, turning it a little side to side"""
    k = ease(min(1.0, t / 0.4))
    w = S(t * 2 * PI / 2.4 + seed)
    p = base(t, seed)
    arm(p, "l", -84 + k * (14 + 8 * w), -88 - k * (70 - 10 * w))
    arm(p, "r", -84 + k * (14 - 8 * w), -88 - k * (70 + 10 * w))
    for s_ in "lr":
        fore(p, s_, 1.0 - 0.45 * k)
    p["root_rot"] = 2 * w * k
    p["head"] = 1.5 * w
    return p


def m_ride_bike(t, bpm, seed):
    """on the bike: hands wide on the handlebar, a lean, small bumps of the road"""
    k = ease(min(1.0, t / 0.4))
    bump = 0.5 + 0.5 * S(t * 2 * PI * 2.1)
    p = base(t, seed)
    for s_ in "lr":
        arm(p, s_, -84 + 34 * k, -88 - 2 * k)
        fore(p, s_, 1.0 - 0.45 * k)
    p["torso"] = -4 * k
    p["root_rot"] = 2 * S(t * 2 * PI / 3.0) * k
    p["root_dz"] = -0.03 * k + 0.008 * bump * k
    p["head"] = 2 * k
    return p


def m_shuffle_cards(t, bpm, seed):
    """both hands close at the waist, the cards riffling - quick little bounces of the inner hand"""
    k = ease(min(1.0, t / 0.35))
    r_ = max(0.0, S(t * 2 * PI * 3.2))
    p = base(t, seed)
    arm(p, "l", -84 + 6 * k, -88 - k * (60 + 12 * r_))
    arm(p, "r", -84 + 6 * k, -88 - k * (52 - 6 * r_))
    for s_ in "lr":
        fore(p, s_, 1.0 - 0.35 * k)
    p["head"] = -6 * k
    return p


def m_check_watch(t, bpm, seed):
    """lifts the wrist, a glance at the watch - 'late again?'"""
    k = ease(min(1.0, t / 0.4)) * (1 - ease(max(0.0, (t - 1.6) / 0.4)))
    p = base(t, seed)
    arm(p, "r", -84 - 2 * k, -88 - 124 * k)
    fore(p, "r", 1.0 - 0.35 * k)
    p["head"] = -9 * k
    return p


def m_wipe_sweat(t, bpm, seed):
    """phew: the back of the hand across the forehead, a puff"""
    k = ease(min(1.0, t / 0.45))
    sweep = ease(max(0.0, min(1.0, (t - 0.45) / 0.5)))
    p = base(t, seed)
    up0, fo0 = reach("forehead", "up", dx=0.045)
    up1, fo1 = reach("forehead", "up", dx=-0.03)
    arm(p, "r", -84 + (up0 - -84 + (up1 - up0) * sweep) * k, -88 + (fo0 - -88 + (fo1 - fo0) * sweep) * k)
    fore(p, "r", 1.0, 1.0)
    p["head"] = -6 * k + 4 * sweep
    p["root_dz"] = -0.008 * sweep
    return p


def m_point_far(t, bpm, seed):
    """'woh dekho!' - the outer arm points far into the distance (the sea, the snow peaks), chin up"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    arm(p, "r", -84 + 112 * k, -88 + 120 * k)
    shape(p, "r", "point" if k > 0.4 else "relax")
    p["head"] = 7 * k
    p["root_rot"] = 3 * k
    return p


def m_shield_eyes(t, bpm, seed):
    """sun in the eyes: a flat hand over the brow, looking far"""
    k = ease(min(1.0, t / 0.45))
    p = base(t, seed)
    to_spot(p, "r", "brow", k, "up", dx=0.02, dz=0.012)
    shape(p, "r", "namaste" if k > 0.5 else "relax")
    p["head"] = 4 * k + 2 * S(t * 0.9)
    return p


def m_rub_hands(t, bpm, seed):
    """cold: both hands together in front of the mouth, rubbing and blowing warm air"""
    k = ease(min(1.0, t / 0.4))
    r_ = S(t * 2 * PI * 3.5)
    p = base(t, seed)
    to_spot(p, "l", "chin", k, dx=-0.01, dz=-0.045 + 0.006 * r_)
    to_spot(p, "r", "chin", k, dx=-0.01, dz=-0.045 - 0.006 * r_)
    p["head"] = -3 * k
    p["root_dz"] = -0.01 * k
    return p


def m_sip(t, bpm, seed):
    """a sip from the cup (chai, coffee, the mocktail), then back down - every ~2.6 s"""
    ph = _cyc(t, 2.6, seed)
    k = ease(min(1.0, ph / 0.25)) - ease(max(0.0, (ph - 0.55) / 0.25))
    p = base(t, seed)
    up, fo = reach("mouth", dz=-0.05)
    arm(p, "l", -82 + (up + 82) * k, -114 + (fo + 114) * k)
    fore(p, "l", 1.0 - 0.12 * (1 - k), 1.0)
    p["head"] = 4 * k
    return p


def m_eat_bite(t, bpm, seed):
    """the plate held in the inner hand, the other hand takes a bite to the mouth and back"""
    ph = _cyc(t, 1.8, seed)
    k = ease(min(1.0, ph / 0.3)) - ease(max(0.0, (ph - 0.55) / 0.3))
    p = base(t, seed)
    arm(p, "l", -84 + 4, -88 - 30)
    fore(p, "l", 0.86, 1.0)
    up, fo = reach("mouth", dz=-0.034)
    arm(p, "r", -82 + (up + 82) * k, -150 + (fo + 150) * k)
    p["head"] = -4 - 3 * k
    return p


def m_sleepy_nod(t, bpm, seed):
    """dozing off: the head drops slowly, jerks up, drops again"""
    ph = _cyc(t, 2.4)
    d = ease(min(1.0, ph / 0.8)) if ph < 0.85 else 1 - ease((ph - 0.85) / 0.15)
    p = base(t, seed)
    p["head"] = -14 * d
    p["torso"] = -2 * d
    p["root_dz"] = -0.006 * d
    return p


def m_pillow_fight(t, bpm, seed):
    """bedroom: the pillow swung over the head and down - playful"""
    ph = _cyc(t, 1.4)
    up = ease(min(1.0, ph / 0.45)) * (1 - ease(max(0.0, (ph - 0.5) / 0.2)))
    p = base(t, seed)
    arm(p, "l", -60 + 60 * up, -40 + 80 * up)
    arm(p, "r", -100 + 20 * up, -176 + 40 * up)
    fore(p, "r", 0.85)
    p["root_rot"] = -3 + 6 * up
    p["root_dz"] = 0.01 * up
    p["head"] = 3 * up
    return p


def m_cheer_jump(t, bpm, seed):
    """a goal / a six: both fists up, a big jump"""
    return m_victory_jump(t, bpm, seed)


PROCEDURAL = {name[2:]: fn for name, fn in globals().items() if name.startswith("m_") and callable(fn)}
BEAT_MOTIONS = ("talk", "hold_talk")                 # take the line's word onsets as gesture beats
VARIED = ("idle", "talk", "hold_talk", "hold", "look_at_partner")      # a fresh seed per segment
import choreo  # noqa: E402  (keyframed couple duets: "duet_<name>@abhishek" / "duet_<name>@vidhi")
PROCEDURAL.update(choreo.register())


# ------------------------------------------------------------------ recorded clips (pose_to_motion.py output)
_CLIPS = {}


def clip_dirs():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.abspath(os.path.join(here, "..", "..", "..", ".."))
    return [os.path.join(root, "assets", "motions")]


def load_clip(name):
    if name in _CLIPS:
        return _CLIPS[name]
    for d in clip_dirs():
        f = os.path.join(d, name + ".json")
        if os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                _CLIPS[name] = json.load(fh)
            return _CLIPS[name]
    return None


def sample_clip(clip, t, bpm):
    """recorded clip frames hold `abs` limb directions (pose_to_motion.py) and/or raw deltas"""
    fps = clip.get("fps", 30)
    if clip.get("bpm") and bpm:
        t = t * bpm / clip["bpm"]          # stretch the recorded dance onto this song's tempo
    frames = clip["frames"]
    x = t * fps
    n = len(frames)
    if clip.get("loop", True):
        x = x % n
    else:
        x = min(x, n - 1)
    i = int(math.floor(x))
    j = (i + 1) % n if clip.get("loop", True) else min(i + 1, n - 1)
    k = x - i
    p = base(t)
    for key in KEYS:
        if key in frames[i]:
            a = frames[i][key]
            b = frames[j].get(key, a)
            p[key] = a + (b - a) * k
    for limb, va in frames[i].get("abs", {}).items():
        vb = frames[j].get("abs", {}).get(limb, va)
        p["abs"][limb] = [va[0] + (vb[0] - va[0]) * k, va[1] + (vb[1] - va[1]) * k]
    return p


def names():
    out = set(PROCEDURAL)
    for d in clip_dirs():
        if os.path.isdir(d):
            out |= {f[:-5] for f in os.listdir(d) if f.endswith(".json")}
    return sorted(out)


# hand shapes per move (what the hands DO): a hand on the forehead is flat and open, a held prop is gripped in a fist,
# a shrug shows both palms, a salute is a flat hand, a thinker's knuckles sit under the chin. Unlisted = relaxed.
SHAPE_OF = {"wave": {"r": "open"}, "clap": {"l": "open", "r": "open"}, "namaste": {"l": "open", "r": "open"},
            "fist_pump": {"l": "fist", "r": "fist"}, "victory_jump": {"l": "fist", "r": "fist"},
            "high_five": {"l": "open"}, "challenge_point": {"r": "point", "l": "fist"}, "point_cam": {"l": "point"},
            "hand_heart": {"l": "open", "r": "open"}, "shrug": {"l": "palm", "r": "palm"}, "facepalm": {"r": "open"},
            "think": {"l": "fist"}, "whisper": {"r": "open"}, "eat_popcorn": {"l": "fist", "r": "fist"},
            "phone": {"l": "fist"}, "cheeks": {"l": "open", "r": "open"}, "blow_kiss": {"l": "open", "r": "open"},
            "salute": {"r": "open"}, "drum": {"l": "open", "r": "open"}, "fly_kite": {"l": "fist", "r": "fist"},
            "hold_up": {"l": "fist"}, "offer": {"l": "fist"}, "hug_prop": {"l": "open", "r": "open"},
            "smell": {"l": "fist"}, "toast": {"r": "fist"}, "varmala_raise": {"l": "fist", "r": "fist"},
            "couple_sway": {"l": "open"}, "thumka": {"l": "open", "r": "open"}, "twirl": {"l": "open", "r": "open"},
            "slow_twirl": {"l": "open", "r": "open"}, "bhangra_shoulders": {"l": "open", "r": "open"},
            "retro_twist": {"l": "fist", "r": "fist"}, "shoulder_shimmy": {"l": "open", "r": "open"},
            "baraat_dance": {"l": "open", "r": "open"},
            "bat_swing": {"l": "fist", "r": "fist"}, "bowl": {"l": "fist", "r": "open"}, "kick_ball": {"l": "open", "r": "open"},
            "fan_cheer": {"l": "fist", "r": "fist"}, "type_laptop": {"l": "relax", "r": "relax"}, "stir_cook": {"l": "fist"},
            "taste": {"l": "fist", "r": "fist"}, "aarti": {"l": "fist", "r": "open"}, "pray": {"l": "open", "r": "open"},
            "yawn_stretch": {"l": "open", "r": "open"}, "phone_call": {"l": "fist"}, "selfie": {"l": "fist"},
            "shiver": {"l": "fist", "r": "fist"}, "throw_snowball": {"l": "fist"}, "hike": {"l": "fist"},
            "steer": {"l": "fist", "r": "fist"}, "ride_bike": {"l": "fist", "r": "fist"}, "shuffle_cards": {"l": "fist", "r": "palm"},
            "check_watch": {"r": "fist"}, "wipe_sweat": {"r": "open"}, "point_far": {"r": "point"}, "shield_eyes": {"r": "open"},
            "rub_hands": {"l": "open", "r": "open"}, "sip": {"l": "fist"}, "eat_bite": {"l": "fist", "r": "fist"},
            "pillow_fight": {"l": "fist", "r": "fist"}, "cheer_jump": {"l": "fist", "r": "fist"}, "sleepy_nod": {}}


def motion_pose(name, t, bpm=110, seed=0.0):
    if name in PROCEDURAL:
        p = PROCEDURAL[name](t, bpm, seed)
        for sd, shp in SHAPE_OF.get(name, {}).items():
            if (p.get("shape") or {}).get(sd, "relax") == "relax":
                shape(p, sd, shp)
        return p
    clip = load_clip(name)
    if clip is None:
        raise KeyError("unknown motion: %s (not procedural, no assets/motions/%s.json)" % (name, name))
    return sample_clip(clip, t, bpm)


CENTRAL = ("hips", "torso", "head", "skirt", "dupatta", "root_rot", "root_dx")


def mirror_pose(p):
    """the same motion done with the other side (her LEFT-hand reach becomes a RIGHT-hand reach). Mirrors the MOTION,
    never the art, so the face, hair parting and outfit details stay exactly as drawn (identity lock)."""
    q = dict(p)
    for k in CENTRAL:
        q[k] = -p.get(k, 0.0)
    for a, b in (("hand_l", "hand_r"), ("foot_l", "foot_r")):
        q[a], q[b] = -p.get(b, 0.0), -p.get(a, 0.0)
    for a, b in (("fs_l", "fs_r"), ("hs_l", "hs_r"), ("us_l", "us_r")):
        q[a], q[b] = p.get(b, 1.0), p.get(a, 1.0)
    sh = p.get("shape") or {}
    q["shape"] = {"l": sh.get("r", "relax"), "r": sh.get("l", "relax")}
    if "abs" in p:
        ab = p["abs"]
        q["abs"] = {"arm_l": ab.get("arm_r"), "arm_r": ab.get("arm_l"), "leg_l": ab.get("leg_r"), "leg_r": ab.get("leg_l"),
                    "hand_l": ab.get("hand_r"), "hand_r": ab.get("hand_l")}
        q["abs"] = {k: v for k, v in q["abs"].items() if v is not None}
    return q


def blend(a, b, k):
    out = {key: a[key] + (b[key] - a[key]) * k for key in KEYS}
    out["shape"] = dict((b if k >= 0.5 else a).get("shape") or {"l": "relax", "r": "relax"})
    return out


def pose_at(track, t, bpm=110, seed=0.0, fade=0.3, rest=None):
    """track = [{start, motion}...] sorted -> flat bone deltas for this rig (`rest` = rest_angles(rig)).
    Cross-fades `fade` s into each new motion, then adds follow-through (skirt and dupatta lag the hips / torso)."""
    if rest and rest.get("who"):
        use_body(rest["who"])
    def seg_pose(seg, tt):
        sd = seed + 1.37 * seg["start"]                 # every line / listening stretch gestures a little differently
        if seg.get("beats") and seg["motion"] in BEAT_MOTIONS:
            p = PROCEDURAL[seg["motion"]](tt - seg["start"], bpm, sd, beats=seg["beats"])
        else:
            p = motion_pose(seg["motion"], tt - seg["start"], bpm, sd if seg["motion"] in VARIED else seed)
        return mirror_pose(p) if seg.get("mirror") else p

    def raw(tt):
        cur = prev = None
        for seg in track:
            if seg["start"] <= tt:
                prev, cur = cur, seg
        if cur is None:
            return resolve(base(tt, seed), rest)
        p = resolve(seg_pose(cur, tt), rest)
        k = (tt - cur["start"]) / fade if fade > 0 else 1.0
        if prev is not None and k < 1.0:
            q = resolve(seg_pose(prev, tt), rest)
            p = blend(q, p, ease(k))
        return p

    p = raw(t)
    lag = raw(max(0.0, t - 0.1))
    p["skirt"] += 0.6 * (lag["hips"] - p["hips"]) + 0.4 * (lag["root_rot"] - p["root_rot"])
    p["dupatta"] += 0.7 * (lag["torso"] - p["torso"]) + 0.5 * (lag["root_rot"] - p["root_rot"])
    for s_ in "lr":                                     # the wrist leads, the hand follows (overlapping action)
        turn = (lag["upper_arm_" + s_] + lag["forearm_" + s_]) - (p["upper_arm_" + s_] + p["forearm_" + s_])
        p["hand_" + s_] += max(-14.0, min(14.0, 0.45 * turn))
    return p
