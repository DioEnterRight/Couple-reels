"""Couple choreography: keyframed 8-count dance phrases + a groove layer, so the cards DANCE instead of swaying.

Why the old moves looked "zombie": one joint swinging on a sine wave, legs locked straight, everything moving at the
same time. Real dancing (and good 2D cut-out animation) needs:
  1. Poses that HIT on the beat and hold (keyframes on counts, eased in/out)          -> `snap`
  2. Weight shift + knee bounce on every beat (the body drops on the beat)           -> groove layer
  3. Overlapping action: forearms, shins and the head arrive a moment after the body -> lag sampling
  4. Partners that relate: joined hands, him leading her twirl, the dip, the heart   -> duets (one phrase per person)

A dance here is a list of keyframes over N counts (1 count = 1 beat at the event bpm, or half-time with `half`).
Each key is a partial pose: arms/legs as ABSOLUTE limb directions in the dancer's own frame (0 = straight out to
that side, +90 up, -90 down, below -90 = across the front), bones in degrees, root_dx/root_dz in metres.
Duets are registered as  "duet_<name>@abhishek"  and  "duet_<name>@vidhi"; a script just says  "duet": "<name>".
Abhishek always stands on the viewer's LEFT: his left arm (arm_l) and her right arm (arm_r) are the ones that reach
toward each other. Positive root_dx = towards the viewer's right (towards Vidhi).
Pure Python (runs in the tests and inside Blender). Preview any duet as a GIF: tools/preview2d.py duet couple E3 twirl out/twirl.gif
"""
import math

PI = math.pi
KEYS = ["hips", "torso", "head", "upper_arm_l", "forearm_l", "hand_l", "upper_arm_r", "forearm_r", "hand_r",
        "thigh_l", "shin_l", "foot_l", "thigh_r", "shin_r", "foot_r", "skirt", "dupatta", "root_dx", "root_dz", "root_rot", "flip"]
LIMBS = ("arm_l", "arm_r", "leg_l", "leg_r")
NEUTRAL = {"arm_l": (-82.0, -88.0), "arm_r": (-82.0, -88.0), "leg_l": (-86.0, -88.0), "leg_r": (-86.0, -88.0)}
SCALAR = ["hips", "torso", "head", "hand_l", "hand_r", "foot_l", "foot_r", "skirt", "dupatta", "root_dx", "root_dz", "root_rot"]

# ------------------------------------------------------------------ handy limb shapes (abs directions)
DOWN = (-82, -88)
HIP = (-50, -165)          # hand on hip: elbow out, forearm back across to the waist
CHEST = (-95, -175)        # hand on own chest
UP = (62, 80)              # up (angled out so the hand clears the big chibi head)
UP_V = (42, 62)            # up and out (V)
OPEN = (12, 25)            # arms wide open, slightly up (the "SRK" pose)
OUT = (-10, -5)            # straight out
REACH = (-34, -48)         # reaching down-across to the partner's hand (joined hands, low)
REACH_MID = (-8, -22)      # joined hands at chest height
REACH_UP = (44, 72)        # lead hand raised beside her head (twirl)
CLAP_HI = (46, 74)         # clap up beside the head (never over the face)
CLAP_LO = (-70, -150)      # clap in front of the chest
ELBOW = (-40, -140)        # elbows bent, fists in (twist / groove)
POINT = (-28, -18)         # point out-down at the viewer's side
FIST_UP = (46, 76)         # fist pump

LEG_STEP = (-74, -94)      # leg stepping out
LEG_IN = (-94, -86)        # leg drawn in / touching
LEG_BEND = (-74, -104)     # knee popped out (bounce, twist)
KNEE_UP = (-38, -112)      # bhangra knee lift
LEG_POINT = (-70, -76)     # toe pointed out, leg straight


def key(c, **kw):
    return (float(c), kw)


class Dance:
    def __init__(self, counts, keys, half=False, snap=0.6, energy=1.0, bounce=1.0, lag=0.14, flip=None, desc=""):
        self.n, self.half, self.snap, self.energy, self.bounce, self.lag = float(counts), half, snap, energy, bounce, lag
        self.flip, self.desc = flip, desc
        full = []
        for c, kw in sorted(keys, key=lambda k: k[0]):
            v = {s: 0.0 for s in SCALAR}
            for limb in LIMBS:
                a = kw.get(limb, NEUTRAL[limb])
                v[limb + "_u"], v[limb + "_d"] = float(a[0]), float(a[1])
            for s in SCALAR:
                if s in kw:
                    v[s] = float(kw[s])
            full.append((c, v))
        self.keys = full

    def sample(self, c):
        """Catmull-Rom through the keys (looping), blended with a smoothstep 'hit' so poses land on the counts"""
        n, ks = self.n, self.keys
        c = c % n
        m = len(ks)
        i = max(j for j in range(m) if ks[j][0] <= c) if c >= ks[0][0] else m - 1
        c0 = ks[i][0]
        c1 = ks[(i + 1) % m][0] + (n if i + 1 >= m else 0)
        cc = c if c >= c0 else c + n
        u = (cc - c0) / max(1e-6, c1 - c0)
        u = (1 - self.snap) * u + self.snap * (u * u * (3 - 2 * u))
        p0, p1, p2, p3 = ks[(i - 1) % m][1], ks[i][1], ks[(i + 1) % m][1], ks[(i + 2) % m][1]
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u * u + 1, u ** 3 - 2 * u * u + u, -2 * u ** 3 + 3 * u * u, u ** 3 - u * u
        out = {}
        for ch in p1:                       # monotone cubic (Fritsch-Carlson): smooth, but never swings past a pose
            a, b, cpt, d = p0[ch], p1[ch], p2[ch], p3[ch]
            s0, s1, s2 = b - a, cpt - b, d - cpt
            m1 = 0.0 if s0 * s1 <= 0 else max(-3 * min(abs(s0), abs(s1)), min(3 * min(abs(s0), abs(s1)), 0.5 * (s0 + s1)))
            m2 = 0.0 if s1 * s2 <= 0 else max(-3 * min(abs(s1), abs(s2)), min(3 * min(abs(s1), abs(s2)), 0.5 * (s1 + s2)))
            out[ch] = h00 * b + h10 * m1 + h01 * cpt + h11 * m2
        return out

    def pose(self, t, bpm, seed=0.0):
        beat = 60.0 / bpm * (2 if self.half else 1)
        c = t / beat
        now, lag = self.sample(c), self.sample(c - self.lag)
        p = {k: 0.0 for k in KEYS}
        p["flip"] = 1.0
        p["shape"] = {"l": "open", "r": "open"}                         # dancing hands are open, alive
        for s in SCALAR:
            p[s] = now[s]
        p["head"] = lag["head"]                                         # head arrives a moment late
        p["abs"] = {}
        for limb in LIMBS:
            up = now[limb + "_u"]
            lo = lag[limb + "_d"] + (now[limb + "_u"] - lag[limb + "_u"])  # forearm / shin overlap the upper bone
            p["abs"][limb] = [up, lo]
        # ---- groove: drop on every beat, weight shift every two, breathing chest, head nod
        e, b = self.energy, self.bounce
        ph = 2 * PI * c
        drop = 0.5 + 0.5 * math.cos(ph)                                 # 1 on the beat, 0 between
        p["root_dz"] += -0.022 * e * b * drop
        for leg in ("leg_l", "leg_r"):
            p["abs"][leg][0] += 5 * e * b * drop
            p["abs"][leg][1] -= 9 * e * b * drop
        p["hips"] += 3.0 * e * math.sin(ph / 2)
        p["torso"] += -1.6 * e * math.sin(ph / 2) + 0.8 * math.sin(2 * PI * t / 3.3 + seed)
        p["head"] += 2.5 * e * math.sin(ph - 0.9)
        for arm in ("arm_l", "arm_r"):
            p["abs"][arm][0] += 2.0 * e * math.cos(ph)
        if self.flip:
            p["flip"] = self.flip(c % self.n)
        return p


def spin(c0, c1):
    """card turn from count c0 to c1: 1 -> -1 -> 1 (a full turn, seen as the card narrowing through edge-on)"""
    def f(c):
        if c0 <= c <= c1:
            u = (c - c0) / (c1 - c0)
            w = math.cos(2 * PI * (u * u * (3 - 2 * u)))
            return math.copysign(max(0.34, abs(w)), w)          # never thinner than a third: the turn stays readable
        return 1.0
    return f


# ================================================================== DUETS  (name -> (abhishek, vidhi, description))
DUETS = {}


def duet(name, abhishek, vidhi, desc):
    DUETS[name] = (abhishek, vidhi, desc)


# 1. joined-hands step-touch: both step the same way together, hands linked between them
duet("hand_sway",
     Dance(4, [key(0, arm_l=REACH, arm_r=DOWN, leg_r=LEG_STEP, leg_l=LEG_IN, root_dx=-0.05, root_rot=2, torso=-2),
               key(1, arm_l=REACH, arm_r=(-70, -60), root_dx=-0.06, root_rot=2),
               key(2, arm_l=REACH, arm_r=DOWN, leg_l=LEG_STEP, leg_r=LEG_IN, root_dx=0.05, root_rot=-2, torso=2),
               key(3, arm_l=REACH, arm_r=(-70, -60), root_dx=0.06, root_rot=-2)], snap=0.35, energy=0.8),
     Dance(4, [key(0, arm_r=REACH, arm_l=HIP, root_dx=-0.05, root_rot=2, head=-4, skirt=4),
               key(1, arm_r=REACH, arm_l=HIP, root_dx=-0.06, root_rot=3, head=-3),
               key(2, arm_r=REACH, arm_l=HIP, root_dx=0.05, root_rot=-2, head=4, skirt=-4),
               key(3, arm_r=REACH, arm_l=HIP, root_dx=0.06, root_rot=-3, head=3)], snap=0.35, energy=0.8),
     "hands joined, both step side to side together - warm, easy opener")

# 2. the twirl: he raises their joined hands, she spins underneath, both finish with a flourish
duet("twirl",
     Dance(8, [key(0, arm_l=REACH, arm_r=DOWN), key(1.5, arm_l=REACH_MID, arm_r=DOWN, root_rot=-2),
               key(2.5, arm_l=REACH_UP, arm_r=HIP, root_rot=-3, head=-5), key(5, arm_l=REACH_UP, arm_r=HIP, head=-6),
               key(6, arm_l=REACH_MID, arm_r=OPEN, head=-3), key(7, arm_l=REACH, arm_r=OPEN, root_rot=-2)], snap=0.55, energy=0.7),
     Dance(8, [key(0, arm_r=REACH, arm_l=DOWN), key(1.5, arm_r=REACH_MID, arm_l=(-60, -40), root_rot=3),
               key(2.5, arm_r=(52, 82), arm_l=(-30, -10), skirt=-6), key(4, arm_r=(55, 85), arm_l=(-20, 5), skirt=10, root_dz=0.01),
               key(5, arm_r=(52, 82), arm_l=(-30, -10), skirt=-8), key(6, arm_r=REACH_MID, arm_l=OPEN, head=5, root_rot=-3),
               key(7, arm_r=REACH, arm_l=OPEN, head=6)], snap=0.5, energy=0.6, flip=spin(2.8, 4.4)),
     "he lifts their hands, she spins under them, both open out - the showstopper")

# 3. the dip: slow, romantic - she leans back, he leans in and supports her
duet("dip",
     Dance(8, [key(0, arm_l=REACH_MID, arm_r=DOWN), key(2, arm_l=(-20, -40), arm_r=(-60, -30), root_rot=-3),
               key(4, arm_l=(-12, -50), arm_r=(-40, -10), root_rot=-9, torso=-4, head=-8, root_dx=0.04),
               key(6, arm_l=(-12, -50), arm_r=(-40, -10), root_rot=-9, torso=-4, head=-8, root_dx=0.04),
               key(7.2, arm_l=REACH_MID, arm_r=DOWN, root_rot=-2)], half=True, snap=0.7, energy=0.3, bounce=0.4),
     Dance(8, [key(0, arm_r=REACH_MID, arm_l=DOWN), key(2, arm_r=(0, 10), arm_l=(-30, -20), root_rot=-4),
               key(4, arm_r=(15, 30), arm_l=(20, 40), root_rot=-16, torso=-8, head=-14, skirt=8),
               key(6, arm_r=(15, 30), arm_l=(20, 40), root_rot=-16, torso=-8, head=-14, skirt=8),
               key(7.2, arm_r=REACH_MID, arm_l=DOWN, root_rot=-2, skirt=-3)], half=True, snap=0.7, energy=0.3, bounce=0.4),
     "she leans back into his arm, he leans in - slow and romantic (vows, close-ups)")

# 4. Bollywood hook step, in sync: shoulder pops, open arms, diagonal points
_hook = [key(0, arm_l=OPEN, arm_r=OPEN, head=4, torso=0),
         key(1, arm_l=(-60, -150), arm_r=(-60, -150), leg_l=LEG_BEND, root_dz=-0.01),
         key(2, arm_l=OPEN, arm_r=OPEN, leg_l=LEG_POINT, head=-4),
         key(3, arm_l=HIP, arm_r=HIP, torso=4, root_rot=3),
         key(4, arm_l=(48, 52), arm_r=HIP, leg_l=LEG_STEP, root_dx=0.05, root_rot=-4, head=6),
         key(5, arm_l=(48, 52), arm_r=HIP, leg_l=LEG_STEP, root_dx=0.05, root_rot=-4, torso=-5),
         key(6, arm_r=(-30, -40), arm_l=HIP, leg_r=LEG_STEP, root_dx=-0.05, root_rot=4, head=-6),
         key(7, arm_r=(-30, -40), arm_l=HIP, leg_r=LEG_STEP, root_dx=-0.05, root_rot=4, torso=5)]
duet("bollywood_hook", Dance(8, _hook, snap=0.75, energy=1.0), Dance(8, _hook, snap=0.75, energy=1.0, lag=0.2),
     "both do the same hook step on the beat - open arms, shoulder pops, diagonal points")

# 5. bhangra: arms up, shoulders pumping, alternating knee lifts
_bh_a = [key(0, arm_l=UP_V, arm_r=UP_V, leg_l=KNEE_UP, torso=3, head=3),
         key(1, arm_l=(50, 72), arm_r=(50, 72), torso=-3, root_dz=0.01),
         key(2, arm_l=UP_V, arm_r=UP_V, leg_r=KNEE_UP, torso=-3, head=-3),
         key(3, arm_l=(50, 72), arm_r=(50, 72), torso=3, root_dz=0.01)]
duet("bhangra", Dance(4, _bh_a, snap=0.7, energy=1.2), Dance(4, _bh_a, snap=0.7, energy=1.1, lag=0.2),
     "both: arms up, shoulders pumping, alternating knee lifts - pure celebration energy")

# 6. garba / dandiya-style clap and step (no sticks): clap high to one side, step, clap to the other
_gb = [key(0, arm_l=CLAP_HI, arm_r=(30, 70), leg_l=LEG_STEP, root_dx=0.04, root_rot=-4, head=4),
       key(1, arm_l=CLAP_LO, arm_r=CLAP_LO, leg_r=LEG_IN, root_dx=0.05),
       key(2, arm_r=CLAP_HI, arm_l=(30, 70), leg_r=LEG_STEP, root_dx=-0.04, root_rot=4, head=-4),
       key(3, arm_l=CLAP_LO, arm_r=CLAP_LO, leg_l=LEG_IN, root_dx=-0.05)]
duet("garba_clap", Dance(4, _gb, snap=0.6, energy=0.9), Dance(4, _gb, snap=0.6, energy=0.9, lag=0.18),
     "both: high claps side to side with a step - festive, festive garba feel")

# 7. the twist (retro E3): knees bent, hips swivel, elbows swing the other way
_tw = [key(0, arm_l=(-35, -150), arm_r=(-55, -120), leg_l=LEG_BEND, leg_r=LEG_BEND, hips=12, torso=-10, root_dz=-0.025, skirt=8),
       key(1, arm_l=(-55, -120), arm_r=(-35, -150), leg_l=LEG_BEND, leg_r=LEG_BEND, hips=-12, torso=10, root_dz=-0.03, skirt=-8),
       key(2, arm_l=(-35, -150), arm_r=(-55, -120), leg_l=(-70, -110), leg_r=LEG_BEND, hips=12, torso=-10, root_dz=-0.05, skirt=8),
       key(3, arm_l=(-55, -120), arm_r=(-35, -150), leg_l=LEG_BEND, leg_r=(-70, -110), hips=-12, torso=10, root_dz=-0.03, skirt=-8)]
duet("twist", Dance(4, _tw, snap=0.3, energy=0.9), Dance(4, _tw, snap=0.3, energy=0.9, lag=0.18),
     "60s twist side by side - knees bent, hips swivel, elbows swing (Rhythm & Revelry)")

# 8. slow waltz sway (E5): raised joined hands, outer hands relaxed, 3/4 lilt
duet("waltz",
     Dance(6, [key(0, arm_l=(30, 55), arm_r=DOWN, root_dx=-0.03, root_rot=3, head=-4),
               key(1.5, arm_l=(28, 50), arm_r=(-75, -70), root_dz=0.008),
               key(3, arm_l=(30, 55), arm_r=DOWN, root_dx=0.03, root_rot=-3, head=-6),
               key(4.5, arm_l=(28, 50), arm_r=(-75, -70), root_dz=0.008)], half=True, snap=0.2, energy=0.35, bounce=0.5),
     Dance(6, [key(0, arm_r=(30, 55), arm_l=HIP, root_dx=-0.03, root_rot=3, head=6, skirt=5),
               key(1.5, arm_r=(28, 50), arm_l=HIP, root_dz=0.008, skirt=-2),
               key(3, arm_r=(30, 55), arm_l=HIP, root_dx=0.03, root_rot=-3, head=8, skirt=-5),
               key(4.5, arm_r=(28, 50), arm_l=HIP, root_dz=0.008, skirt=2)], half=True, snap=0.2, energy=0.35, bounce=0.5),
     "slow waltz: raised joined hands, heads tilted together (Eternal Vows)")

# 9. the heart: they lean their heads together, inner hands meet between them, outer hands on their hearts
duet("heart",
     Dance(4, [key(0, arm_l=REACH_MID, arm_r=DOWN), key(1.5, arm_l=(-30, -2), arm_r=CHEST, root_dx=0.06, root_rot=-7, head=-9),
               key(3.2, arm_l=(-30, -2), arm_r=CHEST, root_dx=0.07, root_rot=-8, head=-10)], snap=0.7, energy=0.3, bounce=0.4),
     Dance(4, [key(0, arm_r=REACH_MID, arm_l=DOWN), key(1.5, arm_r=(-30, -2), arm_l=CHEST, root_dx=-0.06, root_rot=7, head=9),
               key(3.2, arm_r=(-30, -2), arm_l=CHEST, root_dx=-0.07, root_rot=8, head=10)], snap=0.7, energy=0.3, bounce=0.4),
     "heads lean together, inner hands meet between them, outer hands on their hearts - the perfect last beat")

# 10. come on! - both point at the viewer then wave them in (CTA: share / come)
_cm = [key(0, arm_l=POINT, arm_r=HIP, head=3), key(1, arm_l=POINT, arm_r=HIP, root_dz=-0.01),
       key(2, arm_l=(10, 60), arm_r=HIP, head=-3), key(2.5, arm_l=(14, 92), arm_r=HIP), key(3, arm_l=(10, 60), arm_r=HIP),
       key(3.5, arm_l=(14, 92), arm_r=HIP)]
_cm_p = [key(0, arm_r=POINT, arm_l=HIP, head=-3), key(1, arm_r=POINT, arm_l=HIP, root_dz=-0.01),
         key(2, arm_r=(10, 60), arm_l=HIP, head=3), key(2.5, arm_r=(14, 92), arm_l=HIP), key(3, arm_r=(10, 60), arm_l=HIP),
         key(3.5, arm_r=(14, 92), arm_l=HIP)]
duet("come_on", Dance(4, _cm_p, snap=0.6, energy=0.8), Dance(4, _cm, snap=0.6, energy=0.8),
     "both point at the viewer, then wave them in - use with 'come', 'share', 'tag'")

# 11. cheer: jump-bounce with fist pumps (big news, countdown numbers)
_ch = [key(0, arm_l=FIST_UP, arm_r=HIP, root_dz=0.0), key(1, arm_l=(56, 80), arm_r=HIP, root_dz=0.05, leg_l=LEG_BEND, leg_r=LEG_BEND),
       key(2, arm_r=FIST_UP, arm_l=HIP), key(3, arm_r=(56, 80), arm_l=HIP, root_dz=0.05, leg_l=LEG_BEND, leg_r=LEG_BEND)]
duet("cheer", Dance(4, _ch, snap=0.7, energy=1.1), Dance(4, _ch, snap=0.7, energy=1.0, lag=0.2),
     "bouncy fist pumps - hype moments")

# 12. namaste welcome with a small bow, then open palms
_nm = [key(0, arm_l=(-75, -170), arm_r=(-75, -170)), key(1.5, arm_l=(-75, -170), arm_r=(-75, -170), torso=0, head=8, root_dz=-0.02),
       key(3, arm_l=(-52, -25), arm_r=(-52, -25), head=0), key(3.8, arm_l=(-52, -25), arm_r=(-52, -25))]
duet("namaste", Dance(4, _nm, half=True, snap=0.7, energy=0.2, bounce=0.2), Dance(4, _nm, half=True, snap=0.7, energy=0.2, bounce=0.2),
     "namaste, small bow, then open palms - warm welcome (family elders love it)")

# 13. pose: model stance for outfit reveals / dress code (weight on one hip, hand on hip, slow turn of the head)
duet("pose",
     Dance(4, [key(0, arm_l=DOWN, arm_r=HIP, leg_l=LEG_POINT, root_rot=-2, head=-3), key(2, arm_l=(-60, -40), arm_r=HIP, leg_l=LEG_POINT, root_rot=-3, head=3)],
           half=True, snap=0.5, energy=0.2, bounce=0.2),
     Dance(4, [key(0, arm_r=DOWN, arm_l=HIP, leg_r=LEG_POINT, root_rot=3, head=4, skirt=3), key(2, arm_r=(-40, -10), arm_l=HIP, leg_r=LEG_POINT, root_rot=4, head=-3, skirt=-3)],
           half=True, snap=0.5, energy=0.2, bounce=0.2),
     "runway stance: hand on hip, weight on one leg - outfit reveals and dress-code reels")

# 14. shoulder shimmy pair (playful, E1 / E2)
_sh = [key(0, arm_l=ELBOW, arm_r=ELBOW, torso=6, root_rot=-2), key(0.5, arm_l=ELBOW, arm_r=ELBOW, torso=-6, root_rot=2),
       key(1, arm_l=ELBOW, arm_r=ELBOW, torso=6, root_rot=-2), key(1.5, arm_l=ELBOW, arm_r=ELBOW, torso=-6, root_rot=2),
       key(2, arm_l=(40, 60), arm_r=HIP, root_dz=-0.02, head=5), key(3, arm_l=HIP, arm_r=(40, 60), root_dz=-0.02, head=-5)]
duet("shimmy", Dance(4, _sh, snap=0.4, energy=0.9), Dance(4, _sh, snap=0.4, energy=0.9, lag=0.2),
     "shoulder shimmy then a pop to each side - playful")


# 15. side hug (Hug Day): they step in, his arm around her back, hers around his waist, heads lean together
duet("side_hug",
     Dance(4, [key(0, arm_l=DOWN, arm_r=DOWN), key(1.2, arm_l=(-30, -12), arm_r=CHEST, root_dx=0.17, root_rot=-6, head=-8),
               key(3.2, arm_l=(-30, -12), arm_r=CHEST, root_dx=0.18, root_rot=-7, head=-9)], half=True, snap=0.7, energy=0.25, bounce=0.3),
     Dance(4, [key(0, arm_r=DOWN, arm_l=DOWN), key(1.2, arm_r=(-48, -40), arm_l=CHEST, root_dx=-0.17, root_rot=8, head=12),
               key(3.2, arm_r=(-48, -40), arm_l=CHEST, root_dx=-0.18, root_rot=9, head=13)], half=True, snap=0.7, energy=0.25, bounce=0.3),
     "side hug: they step together, his arm round her back, her head on his shoulder - Hug Day, sweet beats")

# 16. cheek kiss (Kiss Day, sweet and simple): she leans in on her toes, he freezes with a shy smile
duet("cheek_kiss",
     Dance(4, [key(0, arm_l=DOWN, arm_r=DOWN), key(1.4, arm_l=(-70, -60), arm_r=DOWN, root_dx=0.08, root_rot=-2, head=-4),
               key(3.2, arm_l=(-70, -60), arm_r=(-110, -228), root_dx=0.08, root_rot=-3, head=-6)], half=True, snap=0.6, energy=0.2, bounce=0.2),
     Dance(4, [key(0, arm_r=DOWN, arm_l=DOWN), key(1.4, arm_r=(-40, -30), arm_l=(-60, -40), root_dx=-0.15, root_rot=10, head=15, root_dz=0.03),
               key(2.6, arm_r=(-40, -30), arm_l=(-60, -40), root_dx=-0.16, root_rot=11, head=16, root_dz=0.035),
               key(3.4, arm_r=DOWN, arm_l=HIP, root_dx=-0.05, root_rot=2, head=4)], half=True, snap=0.6, energy=0.2, bounce=0.2),
     "she leans in on her toes for a peck on his cheek, he blushes - Kiss Day")

# 17. pinky promise (Promise Day): inner hands meet up between them, little fingers hooked, outer hands on hearts
duet("pinky_promise",
     Dance(4, [key(0, arm_l=DOWN, arm_r=DOWN), key(1.2, arm_l=(-12, 38), arm_r=CHEST, root_dx=0.07, root_rot=-4, head=-6),
               key(3.2, arm_l=(-12, 40), arm_r=CHEST, root_dx=0.08, root_rot=-5, head=-7)], half=True, snap=0.7, energy=0.25, bounce=0.3),
     Dance(4, [key(0, arm_r=DOWN, arm_l=DOWN), key(1.2, arm_r=(-12, 38), arm_l=CHEST, root_dx=-0.07, root_rot=4, head=7),
               key(3.2, arm_r=(-12, 40), arm_l=CHEST, root_dx=-0.08, root_rot=5, head=8)], half=True, snap=0.7, energy=0.25, bounce=0.3),
     "pinky promise: inner hands hooked up between them, outer hands on their hearts - Promise Day")

# 18. propose: he holds the ring out with a little bow, she covers her mouth with both hands then opens her arms
duet("propose",
     Dance(4, [key(0, arm_l=DOWN, arm_r=DOWN), key(1.0, arm_l=(-22, 4), arm_r=CHEST, root_dz=-0.03, head=-10, torso=-4),
               key(3.2, arm_l=(-22, 6), arm_r=CHEST, root_dz=-0.035, head=-11, torso=-4)], half=True, snap=0.6, energy=0.2, bounce=0.2),
     Dance(4, [key(0, arm_r=DOWN, arm_l=DOWN), key(1.0, arm_r=(-110, -230), arm_l=(-110, -230), head=4),
               key(2.4, arm_r=(-110, -230), arm_l=(-110, -230), head=6), key(3.4, arm_r=OPEN, arm_l=OPEN, head=0, root_dz=0.02)],
           half=True, snap=0.6, energy=0.3, bounce=0.2),
     "he bows and holds out the ring box, she covers her mouth, then opens her arms - Propose Day")


def register():
    """name -> pose function for motions.PROCEDURAL"""
    out = {}
    for name, (a, p, _) in DUETS.items():
        out["duet_%s@abhishek" % name] = (lambda d: (lambda t, bpm, seed: d.pose(t, bpm, seed)))(a)
        out["duet_%s@vidhi" % name] = (lambda d: (lambda t, bpm, seed: d.pose(t, bpm, seed)))(p)
    return out


def describe():
    return {name: desc for name, (_, _, desc) in DUETS.items()}
