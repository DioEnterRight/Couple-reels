# Asset spec (what the tools read)

## Characters — `assets/characters/<who>/`
```
joints.json                      {"canvas": [2048, 4096], "joints": {"pelvis": [x, y], ...}}   pixels, y down
base/                            IDENTITY (shared by all looks)
  head.png hair_front.png hair_back.png hand_l.png hand_r.png
  eyes_{open,half,closed,happy,wide,look_l,look_r,wink}.png
  brows_{neutral,up,sad,angry,playful}.png
  mouth_{X,A,B,C,D,E,F,G,H,smile,grin,laugh,o,pout,smirk}.png
  blush.png (optional)
outfits/E1 … E5/                 CLOTHES ONLY
  torso pelvis upper_arm_l upper_arm_r forearm_l forearm_r thigh_l thigh_r shin_l shin_r foot_l foot_r (.png)
  skirt.png dupatta.png jewellery_head.png jewellery_neck.png hand_l.png hand_r.png (optional)
  outfit.json                    {"hide": ["thigh_l", "thigh_r", "shin_l", "shin_r"]}  (legs under a lehenga/gown)
build/<outfit>/                   made by prep_assets.py (cropped parts + rig.json) - never edit by hand
```
- Every PNG: RGBA, transparent background, **exported at the full canvas size**, A-pose, front view.
- `_l/_r` = the character's own left/right (her left arm is on the viewer's right).
- Joints (17): pelvis, neck, head_top, shoulder_l/r, elbow_l/r, wrist_l/r, hip_l/r, knee_l/r, ankle_l/r, toe_l/r.
- Joint ends overlap: each limb's end is a round cap that reaches past the joint, so bends never show gaps.
- Mouths X…H = lip-sync set: X rest, A m/b/p closed, B most consonants, C e/i, D a wide, E o, F u/w, G f/v, H l/th.

## Crowd — `assets/crowd/<outfit>/`
`crowd_NN.png` (one full-body person each, transparent, ~512x1024+) and `crowd.json`
`{"people": [{"file": "crowd_01.png", "height_m": 1.7, "tags": ["adult"]}], "no_animals_checked": true}`. ≥ 8 per look.

Casual guests: `assets/crowd/C/` (restaurant, cinema, boutique).

## Sets — `assets/sets/<set>/<variant>.json` (made by `art/sets/build_sets.py`)
`{"planes": [{"img", "p00", "p10", "p01", "order", "strips"}], "sprites": [{"img", "x", "y", "h", "z", "anchor"}],
"glows": [{"p", "r", "color", "k", "flicker"}], "crowd_zones" | "crowd_spots", "couple": {"z", "seated", "clip_y" | "hidden"},
"reflect", "view"}` - metres, x right, y away from the camera, z up, the couple at y = 0. Textures in
`assets/sets/tex/`, props in `assets/sets/props/` (transparent PNG, base at the bottom). See `references/03_SETS.md`.

## Casual looks — `assets/characters/<who>/outfits/C1|C2/` (same layers as a dressed-up outfit; `data/sets.json` → looks)

## Motions — `assets/motions/<name>.json` (pose_to_motion.py output)
## Music — `assets/music/` original or licensed only. Fonts — `assets/fonts/` (Poppins, Hind; SIL OFL).
Run `tools/check_assets.py` for the full missing/TODO list.
