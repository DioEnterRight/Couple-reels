"""Real dance -> motion clip. Film the choreography, get a clip every character can dance.

  pip install mediapipe opencv-python
  python3 tools/pose_to_motion.py dance.mp4 assets/motions/sangeet_step.json --bpm 124 [--loop] [--model pose_landmarker_full.task]
  python3 tools/pose_to_motion.py landmarks.json assets/motions/sangeet_step.json      # already-tracked landmarks

Filming (free, any phone): full body in frame head to feet, phone on a tripod or wall at chest height, facing the
dancer, plain background, good light, 30 fps, 4-16 s per step. Mirror-free: the dancer's LEFT hand is their left.
Say the song's bpm (--bpm) and the clip will stretch onto any event's tempo.

Output = motions.py clip: per frame `abs` limb directions in the body frame (arm_l / arm_r / leg_l / leg_r as
[upper, lower] degrees), torso / hips / head tilts, root_dx / root_dz in metres. Angles are unwrapped (continuous) and
smoothed. Then: python3 tools/preview2d.py motion vidhi E3 <name> out/check.gif

landmarks.json format: {"width": W, "height": H, "fps": 30, "frames": [[[x, y, visibility] * 33], ...]} with x, y
normalised 0..1 like MediaPipe Pose (index 11/12 shoulders, 13/14 elbows, 15/16 wrists, 23/24 hips, 25/26 knees,
27/28 ankles, 7/8 ears; even = the person's right side).
NOTE: the video path needs MediaPipe's pose_landmarker model file (see ASSET_GUIDE.md); the landmark -> clip maths is
covered by tests/test_skill.py, the MediaPipe step itself was not run in the build sandbox.
"""
import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import write_json  # noqa: E402

L = {"sh": (11, 12), "el": (13, 14), "wr": (15, 16), "hip": (23, 24), "kn": (25, 26), "an": (27, 28), "ear": (7, 8)}


def track_video(path, model):
    import cv2
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions
    from mediapipe.tasks.python.vision import PoseLandmarker, PoseLandmarkerOptions, RunningMode
    opts = PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=model), running_mode=RunningMode.VIDEO)
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    frames, i = [], 0
    with PoseLandmarker.create_from_options(opts) as lm:
        while True:
            ok, img = cap.read()
            if not ok:
                break
            res = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps))
            if res.pose_landmarks:
                frames.append([[p.x, p.y, p.visibility] for p in res.pose_landmarks[0]])
            elif frames:
                frames.append(frames[-1])
            i += 1
    return {"width": W, "height": H, "fps": fps, "frames": frames}


def unwrap(seq):
    out = [seq[0]]
    for v in seq[1:]:
        p = out[-1]
        while v - p > 180:
            v -= 360
        while v - p < -180:
            v += 360
        out.append(v)
    return out


def smooth(seq, n=2):
    """centred moving average; the window shrinks symmetrically at the ends so the first/last poses are not dragged"""
    out = []
    for i in range(len(seq)):
        k = min(n, i, len(seq) - 1 - i)
        out.append(sum(seq[i - k:i + k + 1]) / (2 * k + 1))
    return out


def convert(data, bpm=None, loop=True, height_m=1.7):
    W, H = data.get("width", 1), data.get("height", 1)
    ar = W / H

    def pt(fr, idx):                         # -> (x, y-up) in one unit system (height units)
        return fr[idx][0] * ar, -fr[idx][1]

    def ang(a, b, side):
        dx, dy = b[0] - a[0], b[1] - a[1]
        if side == "r":
            dx = -dx
        return math.degrees(math.atan2(dy, dx))

    frames = data["frames"]
    tracks = {k: [] for k in ("arm_l0", "arm_l1", "arm_r0", "arm_r1", "leg_l0", "leg_l1", "leg_r0", "leg_r1",
                              "torso", "hips", "head", "rx", "rz")}
    heights = []
    for fr in frames:
        P = {k: (pt(fr, a), pt(fr, b)) for k, (a, b) in L.items()}       # (left, right)
        smid = ((P["sh"][0][0] + P["sh"][1][0]) / 2, (P["sh"][0][1] + P["sh"][1][1]) / 2)
        hmid = ((P["hip"][0][0] + P["hip"][1][0]) / 2, (P["hip"][0][1] + P["hip"][1][1]) / 2)
        tau = math.degrees(math.atan2(-(smid[0] - hmid[0]), smid[1] - hmid[1]))       # torso tilt, CCW +
        hip_t = math.degrees(math.atan2(P["hip"][0][1] - P["hip"][1][1], P["hip"][0][0] - P["hip"][1][0]))
        roll = math.degrees(math.atan2(P["ear"][0][1] - P["ear"][1][1], P["ear"][0][0] - P["ear"][1][0]))
        for i, s in enumerate("lr"):
            sgn = -1 if s == "l" else 1          # body frame: left side subtracts the torso tilt, right side adds it
            tracks["arm_%s0" % s].append(ang(P["sh"][i], P["el"][i], s) + sgn * tau)
            tracks["arm_%s1" % s].append(ang(P["el"][i], P["wr"][i], s) + sgn * tau)
            tracks["leg_%s0" % s].append(ang(P["hip"][i], P["kn"][i], s) + sgn * hip_t)
            tracks["leg_%s1" % s].append(ang(P["kn"][i], P["an"][i], s) + sgn * hip_t)
        tracks["torso"].append(tau)
        tracks["hips"].append(hip_t)
        tracks["head"].append(roll - tau)
        tracks["rx"].append(hmid[0])
        tracks["rz"].append(hmid[1])
        top = max(P["ear"][0][1], P["ear"][1][1]) + 0.06
        heights.append(top - min(P["an"][0][1], P["an"][1][1]))
    hs = sorted(heights)
    unit = height_m / max(1e-6, hs[len(hs) // 2] * 1.04)               # metres per height unit (median pose)
    for k, v in tracks.items():
        if k in ("rx", "rz"):
            continue
        v = unwrap(v)
        if k[:3] in ("arm", "leg"):
            while v[0] > 90:                   # start in the continuous convention: hanging limbs near -90
                v = [x - 360 for x in v]
            while v[0] <= -270:
                v = [x + 360 for x in v]
        tracks[k] = smooth(v)
    rx0, rz0 = tracks["rx"][0], tracks["rz"][0]
    out = []
    for i in range(len(frames)):
        out.append({"abs": {limb: [round(tracks[limb + "0"][i], 2), round(tracks[limb + "1"][i], 2)]
                            for limb in ("arm_l", "arm_r", "leg_l", "leg_r")},
                    "torso": round(tracks["torso"][i], 2), "hips": round(tracks["hips"][i], 2), "head": round(tracks["head"][i], 2),
                    "root_dx": round((tracks["rx"][i] - rx0) * unit, 4), "root_dz": round((tracks["rz"][i] - rz0) * unit, 4)})
    clip = {"fps": data.get("fps", 30), "loop": loop, "frames": out, "source": "pose_to_motion"}
    if bpm:
        clip["bpm"] = bpm
    return clip


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--bpm", type=float)
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--model", default="pose_landmarker_full.task")
    a = ap.parse_args()
    data = json.load(open(a.src)) if a.src.endswith(".json") else track_video(a.src, a.model)
    if not data["frames"]:
        raise SystemExit("no person found in %s" % a.src)
    clip = convert(data, a.bpm, a.loop)
    write_json(a.out, clip)
    print("motion clip: %d frames @ %s fps -> %s (name: %s)" % (len(clip["frames"]), clip["fps"], a.out,
                                                                  os.path.splitext(os.path.basename(a.out))[0]))


if __name__ == "__main__":
    main()
