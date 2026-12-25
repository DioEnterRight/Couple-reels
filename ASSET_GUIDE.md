# Make your own assets — free, step by step

Everything here is free: **Krita** (drawing), **GIMP** (photo touch-ups, pixel coordinates), **Blender 4.5 LTS**
(render), **Python 3.11/3.12**, **ffmpeg**, **MediaPipe** (dance tracking). Exact file names: `.claude/skills/couple-reels/references/07_ASSET_SPEC.md`.
Run the placeholder pipeline first (`python3 .claude/skills/couple-reels/tools/make_placeholders.py`) and look
at `assets/characters/vidhi/` - your files replace those, one by one, with the same names.

---

## Part A — Abhishek and Vidhi (do this once; it is the identity lock)

### 1. Collect references (30 min)
Abhishek and Vidhi are fictional - designed in code (`art/toon/abhishek.py`, `vidhi.py`), not from anyone's photos.
Reference boards for clothes are fine; never trace a real person's face. Decide the drawing style once (flat colour + outline, or soft shading).

### 2. Design sheet (1-2 h)
One page per person, front view, full body, in the A-pose (arms ~30° below horizontal, feet hip-width apart):
- face shape, eye shape, brows, nose, lips, any recognisable mark, glasses / beard
- hairstyle: `base/hair_*` = the everyday look; each look may set its own in `outfits/<E#>/hair_front.png` +
  `hair_back.png` (locked with that outfit, never mixed)
- skin, hair and eye colours as hex codes → `data/characters.json → identity`
- height in metres and head-to-body ratio (6-6.5 heads works well)
Optional: an AI image tool may help you explore the first sketch (local Stable Diffusion is free). Use it ONLY for this
sheet; then redraw everything by hand. Negative list for any AI tool: `data/banned.json → negative_prompt`.

### 3. Set up the canvas in Krita
File → New: **2048 x 4096 px**, transparent background. Put the design sheet on a locked reference layer at low opacity.
Draw the body in the A-pose, centred, feet ~60 px from the bottom, head ~120 px from the top.

### 4. Draw the identity layers (folder `base/`) — one Krita layer each, exact names
| layer | tips |
|---|---|
| `head` | face skin + ears + neck stub; no eyes/brows/mouth on it |
| `hair_back` | hair behind the head (long hair, bun) |
| `hair_front` | fringe / front hair over the forehead |
| `hand_l`, `hand_r` | relaxed open hands at the wrists (the character's own left = viewer's right) |
| `eyes_open … eyes_wink` (8) | open, half, closed, happy (^ ^), wide, look_l, look_r, wink — all on the face, same place |
| `brows_neutral … brows_playful` (5) | neutral, up, sad, angry, playful |
| `mouth_X … mouth_smirk` (15) | lip-sync X rest · A m/b/p (lips pressed) · B teeth together · C e/i · D a (wide open) · E o · F u/w (small round) · G f/v (top teeth on lip) · H l/th (tongue) + smile, grin, laugh, o, pout, smirk |
| `blush` (optional) | soft pink cheeks |
Tip: draw ONE mouth, duplicate the layer, change only the shape — same position, same line weight.

All people are drawn by code in one style (the owner's character sheet, 26 Dec 2026): an Indian 2D cartoon, ~6 heads tall, copied from the owner's sheet, ink
outline + one cel-shade crescent per shape: `art/toon/kit.py`
(the style), `vidhi.py`, `abhishek.py`, `crowd.py`. Edit and run `python3 art/toon/build_all.py` - never hand-edit the PNGs.

Kit rules that keep the look right (Dec 2026 pass):
- **Hands** are real hands (`hand_layer`): palm, four fingers with knuckle creases and nails, a jointed thumb with a
  split line. Mehendi, bangles, rings and watches sit on that hand. Never go back to mittens.
- **Limbs taper** (`limb(..., bulge, at)`): deltoid / forearm / calf swell, wrists and ankles slim. Cloth (trousers)
  uses a small bulge so it hangs straight. Shin top radius = thigh knee radius (no step at the knee).
- **Faces**: almond eyes with gradient iris + 3 highlights, her winged lash line + 2 flicks; tapered brows; real lips
  (cupid's-bow upper, fuller lower) and mouths wide enough to read on a phone. Vidhi's skin is light wheatish `#E2AE90`.
- **cairosvg clip paths** merge all children into one path (nonzero rule): every polygon must wind clockwise like the
  circles, or the overlaps cancel and leave unshaded discs at elbows / knees. `limb()` already does this.
- Long holds use open or ^^ eyes - never "closed" for seconds (looks asleep).

### 5. Draw each look's clothes (folder `outfits/E1` … `outfits/E5`, `C1`, `C2`)
Same canvas, same A-pose, on top of the same body. Layers: `torso` (neck to waist, incl. sleeves' shoulder caps),
`pelvis`, `upper_arm_l/r`, `forearm_l/r`, `thigh_l/r`, `shin_l/r`, `foot_l/r` (shoes). Optional: `skirt` (lehenga,
saree, gown — one layer from waist to ankles), `dupatta` / pallu, `jewellery_head`, `jewellery_neck`, `hand_l/hand_r`
(bangles, mehendi). For a lehenga/saree/gown, write `outfit.json` = `{"hide": ["thigh_l","thigh_r","shin_l","shin_r"]}`.
**The cut-out trick:** every limb part ends in a round cap that overlaps past its joint (shoulder, elbow, wrist,
hip, knee, ankle). Then bends never open a gap. Draw sleeves over the cap.

### 6. Export the layers
Krita: Settings → Configure Krita → Python Plugin Manager → enable **Export Layers**, restart, then
Tools → Scripts → Export Layers → PNG, "adjust to image size" OFF (every layer must stay **2048 x 4096**).
Put base layers in `assets/characters/<who>/base/`, clothes in `assets/characters/<who>/outfits/<E#>/`.
Delete the `PLACEHOLDER.txt` file in each folder you replace.

### 7. Mark the joints (`joints.json`)
Flatten a copy of the A-pose and open it in GIMP: the pointer's pixel x, y shows at the bottom-left. Hover each joint
centre and write it down: pelvis, neck, head_top, shoulder/elbow/wrist/hip/knee/ankle/toe for `_l` and `_r` (17).
```json
{"canvas": [2048, 4096], "joints": {"pelvis": [1024, 2100], "neck": [1024, 1120], "head_top": [1024, 300], "shoulder_l": [1236, 1220], "...": [0, 0]}}
```
Same joints for all five outfits (the body never changes).

### 8. Check before any render (minutes)
```bash
T=.claude/skills/couple-reels/tools
python3 $T/check_assets.py                                     # what is missing / still placeholder
python3 $T/prep_assets.py vidhi E3                            # crop + build the rig
python3 $T/preview2d.py sheet   vidhi E3 out/vidhi_E3_sheet.png       # A-pose + all 15 expressions
python3 $T/preview2d.py motions vidhi E3 out/vidhi_E3_motions.png     # every dance / action pose
python3 $T/preview2d.py motion  vidhi E3 thumka out/thumka.gif         # one dance moving
```
Gaps at a joint → extend that part's round cap. A limb bending the wrong way → that joint's x, y is off.

---

## Part B — Actions, movements, reactions

- **27 motions are built in** (thumka, bhangra shoulders, twirl, clap, namaste, varmala lift, baraat dance, couple
  sway, high five, hand heart, victory jump…). They work on your art automatically.
- **Reactions** = expression + motion (react_cheer, react_shy, react_love, react_win…; `data/expressions.json`).
- **Your own dances, human-like (free):**
  1. Film the step: whole body in frame, phone on a tripod or shelf at chest height, plain wall, good light, 30 fps,
     4-16 s, dancer facing the phone. Note the song's bpm.
  2. `pip install mediapipe opencv-python`; download MediaPipe's free `pose_landmarker_full.task` model
     (Google's MediaPipe Pose Landmarker page) next to the tools.
  3. `python3 $T/pose_to_motion.py step.mp4 assets/motions/sangeet_step.json --bpm 124 --loop`
  4. `python3 $T/preview2d.py motion vidhi E3 sangeet_step out/check.gif` → then use `"sangeet_step"` in scripts.
  Film Vidhi's and Abhishek's real choreography and their cards dance their own steps.

---

## Part C — Crowd (well-dressed guests; focus set per scene)
Per look, 10-15 people, one PNG each (`assets/crowd/<E#>/crowd_01.png`, transparent, full body, ~512 x 1024):
mixed ages, genders, skin tones, faces and outfits in that look's crowd wardrobe (`data/looks.json`). Draw them
properly (faces, smart outfits) — they are often in focus (`crowd_focus` sharp/natural). Generated by
`art/toon/crowd.py`. No pets, no animal prints on clothes. List them in `crowd.json`
with a height each, look at every card, then set `"no_animals_checked": true`.

---

## Part D — The sets (a storybook wedding palace + restaurant, cinema, boutique) — drawn, 3D, no photos
The backgrounds are drawn by code in a flat cartoon style and rendered with a real 3D camera:
`python3 art/sets/build_sets.py` → `assets/sets/`. Palace sets per look (lawn, courtyard, gate, corridor, banquet
hall, varmala stage, mandap) and casual sets for story skits (restaurant, cinema + its screen, bridal boutique).
To change a set: edit `art/sets/palace.py` / `props.py` / `casual.py` (everything in metres, the kit's outline and
palette), rebuild, and look at a still: `python3 $T/stage3d.py assets/sets/<set>/<variant>.json out.png`.
Full list and rules: `.claude/skills/couple-reels/references/03_SETS.md`. No animals, no real brands.

Casual looks C1 / C2 for both (story skits only): `python3 art/toon/vidhi.py C1 C2 && python3 art/toon/abhishek.py C1 C2`,
casual guests: `python3 art/toon/crowd.py C`.

Valentine's Week (`art/sets/valentine.py`): sets rose_garden, rooftop, gift_shop, valentine_cafe and the props they
hold in their hands (`assets/sets/props/hand/`, sizes and grip points in `data/props.json`); looks V1 / V2 are in
`vidhi.py` / `abhishek.py`. Rebuild: `python3 art/sets/build_sets.py valentine` and `python3 art/toon/vidhi.py V1 V2`.

Hands: every hand is drawn in six shapes (`art/toon/kit.py` hand_layer shape=open/relax/palm/point/fist/aim);
`kit.save()` writes `hand_l_relax.png` ... next to each hand automatically. Everyday (`art/sets/everyday.py`): sets
chai_tapri, park + 14 hand props; `python3 art/sets/build_sets.py everyday`.

The wide world (`art/sets/world_out.py`, `art/sets/world_in.py`): sets cricket_ground, football_ground, stadium_stands,
beach, cruise_deck, bus_stop, road_trip, mountain_trail, glacier, kitchen, bedroom, prayer_room, office, casino_lounge
and 25 hand props; looks W1 B1 O1 S1. Rebuild: `python3 art/sets/build_sets.py world hand_props` and
`python3 art/toon/vidhi.py W1 B1 O1 S1` (same for abhishek.py), then `tools/prep_assets.py`.

Festivals (`art/sets/festive.py`): sets home, christmas_home, kite_terrace, holi_gali, party_terrace, eid_lane and the
festive hand props; looks X1 N1 F1 R1 H1 D1 in `vidhi.py` / `abhishek.py`. Rebuild: `python3 art/sets/build_sets.py
home christmas kite holi party eid` and `python3 art/toon/vidhi.py X1 N1 F1 R1 H1 D1` (same for abhishek.py), then
`python3 .claude/skills/couple-reels/tools/prep_assets.py`.

---

## Part E — Music and voice
Voices are free (`voice.py`, Hindi neural voices for Abhishek and Vidhi; Hinglish lines). Music: compose your own or use tracks whose
licence covers BOTH Instagram and YouTube; put them in `assets/music/` and set each look's `bpm`.

## Consistency rules to tape on the wall
1. Never redraw `base/`. 2. One outfit folder per look — never two versions. 3. Same canvas size, same A-pose,
same joints for every file. 4. No mirrored art. 5. Check sheets before every render.
