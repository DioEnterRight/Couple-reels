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
KEYS = BONES + ["root_dx", "root_dz", "root_rot", "flip"]
S, C, PI = math.sin, math.cos, math.pi


def zero():
    p = {k: 0.0 for k in KEYS}
    p["flip"] = 1.0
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
    """relaxed standing pose with breathing: arms hang close to the body, legs straight"""
    p = zero()
    br = S(t * 2 * PI / 3.6 + seed)
    p["abs"] = {"arm_l": [-84 + 1.2 * br, -88 + 1.2 * br], "arm_r": [-84 + 1.2 * br, -88 + 1.2 * br],
                "leg_l": [-87.0, -89.0], "leg_r": [-87.0, -89.0]}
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


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def rest_angles(rig):
    """the rig's drawn rest directions in the same mirrored body frame (from its joints in metres)"""
    J = rig["joints"]
    out = {}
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
    out = {k: p.get(k, 0.0) for k in KEYS}
    for key, (t_up, t_lo) in p.get("abs", {}).items():
        limb, s = key.split("_")
        r_up, r_lo = rest[key]
        d_up = t_up - r_up
        d_lo = (t_lo - r_lo) - d_up
        sign = 1.0 if s == "l" else -1.0
        up_bone, lo_bone = LIMBS[limb]
        out[up_bone + s] += sign * d_up
        out[lo_bone + s] += sign * d_lo
    return out


# ------------------------------------------------------------------ procedural motions: f(t, bpm, seed) -> pose
def m_idle(t, bpm, seed):
    return base(t, seed)


def m_sway(t, bpm, seed):
    ph = t / (2 * 60.0 / bpm) * 2 * PI
    p = base(t, seed)
    p["root_rot"] = 3.5 * S(ph)
    p["root_dx"] = 0.03 * S(ph)
    p["hips"] = 4 * S(ph)
    p["torso"] -= 3 * S(ph)
    p["head"] += 3 * S(ph - 0.6)
    arm(p, "l", -80 + 7 * S(ph), -84 + 9 * S(ph))
    arm(p, "r", -80 - 7 * S(ph), -84 - 9 * S(ph))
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
    for s in "lr":
        arm(p, s, -112 + 6 * k, -138 - 22 * k)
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
    for s in "lr":
        arm(p, s, -84 - 30 * k, -88 - 150 * k)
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
    arm(p, "r", 55 + 20 * k, 95 + 25 * k)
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
    for s in "lr":
        arm(p, s, 20 + 50 * h, 40 + 50 * h)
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
    for s in "lr":
        arm(p, s, -84 - 26 * k, -88 - 120 * k)
    p["head"] = 6 * S(t * 2.4)
    return p


def m_point_cam(t, bpm, seed):
    p = base(t, seed)
    arm(p, "l", -25, -10)
    p["head"] = 3 * S(t * 3)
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
    for s in "lr":
        arm(p, s, -112 - 140 * k, -170 - 95 * k)     # lifts in front of the body, never flaps out sideways
    p["head"] = 4 * k
    return p


def m_shy_smile(t, bpm, seed):
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    arm(p, "r", -84 - 28 * k, -88 - 140 * k)
    p["head"] = -8 * k + 2 * S(t * 2)
    p["torso"] = -3 * k
    return p


def m_bow(t, bpm, seed):
    k = ease(min(1.0, t / 0.6)) - ease(max(0.0, (t - 1.4) / 0.6))
    p = base(t, seed)
    p["head"] = -14 * k
    p["root_dz"] = -0.03 * k
    arm(p, "l", -84 - 26 * k, -88 - 95 * k)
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
    """carry it at the waist, in front (a rose, a box, a little teddy)"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    arm(p, "l", -84 + 4 * k, -88 - 26 * k + 2 * S(t * 2.1 + seed))
    return p


def m_hold_talk(t, bpm, seed):
    """talks with the free hand, keeps holding it with the inner hand"""
    p = m_talk(t, bpm, seed)
    q = m_hold(t, bpm, seed)
    p["abs"]["arm_l"] = q["abs"]["arm_l"]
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
    for s_ in "lr":
        arm(p, s_, -84 + 4 * k, -88 - 80 * k)
    p["head"] = 4 * S(t * 1.8 + seed) * k
    p["root_rot"] = 2.5 * S(t * 1.8 + seed) * k
    return p


def m_smell(t, bpm, seed):
    """brings the rose up under the chin, a happy sniff - aww"""
    k = ease(min(1.0, t / 0.6))
    p = base(t, seed)
    arm(p, "l", -84 - 14 * k, -88 - 122 * k)
    p["head"] = -6 * k
    return p


def m_cheeks(t, bpm, seed):
    """both hands on the heart: 'aww' / 'oh my god'"""
    k = ease(min(1.0, t / 0.35))
    p = base(t, seed)
    for s_ in "lr":
        arm(p, s_, -84 - 26 * k, -88 - 142 * k)
    p["head"] = 4 * S(t * 3) * k
    p["root_dz"] = 0.01 * k
    return p


def m_blow_kiss(t, bpm, seed):
    """hand to the lips, then the kiss flies to the partner"""
    p = base(t, seed)
    if t < 0.55:
        k = ease(t / 0.55)
        arm(p, "l", -84 - 24 * k, -88 - 150 * k)
        p["head"] = -3 * k
    else:
        k = ease(min(1.0, (t - 0.55) / 0.35))
        arm(p, "l", -108 + 88 * k, -238 + 250 * k)
        p["head"] = -3 + 6 * k
    return p


def m_phone(t, bpm, seed):
    """looks down at the phone held in front of the chest, thumb scrolling"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    arm(p, "l", -84 + 4 * k, -88 - 105 * k + 2 * S(t * 4))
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
    arm(p, "l", -84 + 6 * k, -88 - k * (72 + 14 * S(ph)))
    arm(p, "r", -84 + 6 * k, -88 - k * (72 + 14 * S(ph + PI)))
    p["head"] = 4 * S(ph) * k
    p["root_dz"] = -0.01 * abs(S(ph)) * k
    return p


def m_salute(t, bpm, seed):
    """Republic Day salute: the right hand rises IN FRONT of the body to the brow, chin up"""
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    arm(p, "r", -84 + 38 * k, -88 - 148 * k)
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


def m_talk(t, bpm, seed):
    """talking with the hands: the elbow stays by the side and the forearm comes up IN FRONT of the body (inward,
    towards the body's middle - never straight out sideways), gesturing in small beats; head nods along.
    (Dec 2026: the forearm used to point out to the side - the hand flew off-screen in every close-up.)"""
    k = ease(min(1.0, t / 0.35))
    p = base(t, seed)
    g = S(t * 2 * PI / 1.1 + seed)
    g2 = S(t * 2 * PI / 0.7 + seed * 2)
    arm(p, "r", -84 + k * (12 + 4 * g), -88 - k * (92 + 16 * g2 + 8 * max(0.0, g)))
    arm(p, "l", -82 + 3 * g2, -95 - 25 * max(0.0, g))
    p["head"] = 3 * S(t * 2 * PI / 0.9 + seed) + 1.5 * g2
    p["torso"] = 1.5 * g
    return p


def m_shrug(t, bpm, seed):
    """'who, me?' - both forearms out, palms up, shoulders and head tilt"""
    k = ease(min(1.0, t / 0.35))
    p = base(t, seed)
    for s in "lr":
        arm(p, s, -84 + 14 * k, -88 + 70 * k + 4 * S(t * 3))
    p["head"] = 8 * k * S(t * 1.5 + 0.8)
    p["root_dz"] = 0.01 * k
    return p


def m_facepalm(t, bpm, seed):
    """hand up to the forehead, head down a little - comic despair"""
    k = ease(min(1.0, t / 0.45))
    p = base(t, seed)
    arm(p, "r", -84 + 40 * k, -88 - 150 * k)                     # forearm sweeps up IN FRONT (not out) to the forehead
    p["head"] = -9 * k + 1.5 * S(t * 2)
    p["torso"] = -2 * k
    return p


def m_think(t, bpm, seed):
    """hand to the chin, head tilted, eyes up"""
    k = ease(min(1.0, t / 0.5))
    p = base(t, seed)
    arm(p, "l", -84 - 10 * k, -88 - 185 * k)                     # hand rises in front of the chest to the chin
    arm(p, "r", -84 - 25 * k, -88 - 85 * k)
    p["head"] = 7 * k + 2 * S(t * 1.3)
    return p


def m_whisper(t, bpm, seed):
    """hand at the side of the mouth, leaning in (the plan turns them toward the partner)"""
    k = ease(min(1.0, t / 0.4))
    p = base(t, seed)
    arm(p, "r", -84 + 30 * k, -88 - 160 * k)                     # up in front of the body to the mouth
    p["head"] = 6 * k
    p["torso"] = 4 * k
    return p


def m_eat_popcorn(t, bpm, seed):
    """hand from the lap to the mouth and back, every ~1.4 s"""
    ph = (t % 1.4) / 1.4
    k = ease(min(1.0, ph / 0.35)) - ease(max(0.0, (ph - 0.55) / 0.35))
    p = base(t, seed)
    arm(p, "r", -84 - 20 * (1 - k) + 25 * k, -160 - 80 * k)       # lap -> mouth, in front of the body
    arm(p, "l", -84 - 25, -88 - 80)
    p["head"] = 2 * k
    return p


PROCEDURAL = {name[2:]: fn for name, fn in globals().items() if name.startswith("m_") and callable(fn)}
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


def motion_pose(name, t, bpm=110, seed=0.0):
    if name in PROCEDURAL:
        return PROCEDURAL[name](t, bpm, seed)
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
    if "abs" in p:
        ab = p["abs"]
        q["abs"] = {"arm_l": ab.get("arm_r"), "arm_r": ab.get("arm_l"), "leg_l": ab.get("leg_r"), "leg_r": ab.get("leg_l")}
        q["abs"] = {k: v for k, v in q["abs"].items() if v is not None}
    return q


def blend(a, b, k):
    return {key: a[key] + (b[key] - a[key]) * k for key in KEYS}


def pose_at(track, t, bpm=110, seed=0.0, fade=0.3, rest=None):
    """track = [{start, motion}...] sorted -> flat bone deltas for this rig (`rest` = rest_angles(rig)).
    Cross-fades `fade` s into each new motion, then adds follow-through (skirt and dupatta lag the hips / torso)."""
    def seg_pose(seg, tt):
        p = motion_pose(seg["motion"], tt - seg["start"], bpm, seed)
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
    return p
