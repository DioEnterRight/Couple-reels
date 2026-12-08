# Motion, dance and acting

## The rig
Cut-out parts on bones (`data/characters.json → rig`): root → hips (thighs → shins → feet, skirt) and
torso (head + face, upper arms → forearms → hands, dupatta). Each part turns around its joint from `joints.json`.
Both arms draw in front of the torso and face (claps, namaste, hand-heart read).

## Motions (`tools/motions.py`) — beat-locked to the outfit's bpm
idle, sway, couple_sway, clap, wave, namaste, thumka, bhangra_shoulders, twirl, slow_twirl, fist_pump, high_five,
victory_jump, challenge_point, hand_heart, point_cam, retro_twist, shoulder_shimmy, baraat_dance, varmala_raise,
shy_smile, bow, toast, look_at_partner, hop_back, laugh_bounce, walk_in_place — plus every recorded clip in
`assets/motions/`.
Person moments (the wide world): bat_swing, bowl, kick_ball, fan_cheer, cheer_jump, type_laptop, stir_cook, taste,
aarti, pray, yawn_stretch, sleepy_nod, phone_call, selfie, shiver, rub_hands, throw_snowball, hike, steer, ride_bike,
shuffle_cards, check_watch, wipe_sweat, point_far, shield_eyes, sip, eat_bite, pillow_fight. The prop hand is the inner
arm (mirrored for Vidhi, `make_plan.TOWARD`); hand-to-face targets (lips, ear, brow, heart) were solved on the rigs -
chibi arms are short, so the lips need the elbow up and namaste palms meet at the heart (not crossed).
Suggested per look: `data/looks.json → suggested_motions`.

- Limb directions are absolute in the body frame (0 = out to the side, +90 up, -90 down, below -90 = across the
  front) and converted per rig, so motions work on any art that follows the A-pose.
- Cross-fade 0.3 s between motions; the skirt and dupatta lag the hips/torso (follow-through).
- Partner motions (couple_sway, high_five, look_at_partner) are mirrored automatically so they reach toward the
  partner - the MOTION is mirrored, the art never is.
- Twirl = the card turns edge-on and back (only moment the art is flipped).

## Human-like dances from real dancing (free)
Film the step (full body, tripod, plain wall, 30 fps) → `tools/pose_to_motion.py video.mp4 assets/motions/<name>.json
--bpm <song bpm>` → preview `tools/preview2d.py motion vidhi E3 <name> out/x.gif` → use `<name>` in scripts.
Film Vidhi's and Abhishek's real sangeet steps and they dance their own choreography.

## Faces
Expressions (`data/expressions.json`): neutral, smile, happy, laugh, shy, love, surprised, playful, wink,
determined, pout, proud, emotional, look_left, look_right, excited, teasing. Eyes stay OPEN in all of them (only a
short `laugh` uses ^^, `wink` one eye); animatic.py adds natural blinks every 2-5 s (sometimes double) and glances:
the listener looks at whoever is talking, the talker glances at the partner now and then. Reactions = expression + motion (react_cheer,
react_surprise, react_shy, react_laugh, react_love, react_win, react_tease).
Lip-sync only when a beat's `speaker` is vidhi/abhishek (Preston Blair mouths X A B C D E F G H from real word timings,
mouth closes in pauses). With the narrator speaking, mouths keep the expression.

## Acting rules
- One motion per character per beat; change on the beat's start (the cross-fade does the rest).
- Pick motions that fit the line: "practising for weeks" → shoulder_shimmy; "he says he's ready" → challenge_point;
  date/venue lines → couple_sway / clap / twirl; ending → hand_heart / namaste.
- Never cover a face with a hand for more than a beat (shy_smile is short by design).


## New look (8 Dec 2026): how hands find the face and each other
The bodies are ~7 heads tall now, so the chibi-era arm angles no longer land. `tools/motions.py` has:
- `SPOTS` (mouth, chin, nose, cheek, eyes, brow, forehead, ear, heart, chest) in units of the body height, and
  `reach(spot, elbow, dx, dz, us, fs)` - 2-bone IK that returns the arm directions putting the hand on a spot.
- `to_spot(p, side, spot, k)` - blends an arm from rest onto a spot. A hand to the own FACE brings the elbow forward
  (pose keys `us_l` / `us_r` foreshorten the upper arm, `fs_*` the forearm) so the elbow stays at the side instead of
  swinging across the chest.
- `_palms_together()` - namaste / prayer: palms pressed at the heart, fingers up (hand shape `namaste`), never crossed.
Every hand-to-face or two-hand move uses these (think, sip, eat, taste, blow_kiss, whisper, facepalm, shy_smile, smell,
cheeks, salute, shield_eyes, phone, phone_call, wipe_sweat, rub_hands, clap, namaste, pray, hand_heart, hug_prop, aarti,
bow, drum). Check a move on both rigs before using new numbers: `python3 tools/preview2d.py motions vidhi C1 out/m.png`.

## Expressions (data/expressions.json, rewritten 8 Dec 2026)
17 expressions, each different at a glance on both faces. Open-eye variants: `soft` (happy, proud), `down` (shy),
`sparkle` (love, excited), `teary` (emotional); brows `frown` (pout) and `soft`; mouths `small` (shy), `wavy` (emotional).
Eyes are closed only in `laugh` (^^) and `wink`.
