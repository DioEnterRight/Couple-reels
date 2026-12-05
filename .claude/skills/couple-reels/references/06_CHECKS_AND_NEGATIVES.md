# Checks, negatives and mistakes — read first

## Hard rules (code-enforced; a single ERROR means the work is not done)
| rule | checked by |
|---|---|
| exactly Vidhi + Abhishek as characters; crowd only from the outfit's crowd folder (casual sets: crowd/C) | validate.py plan |
| casual looks C1/C2 only in casual sets; palace sets always show the script's outfit (per shot) | validate.py script / plan |
| face/hair/body from base/ only; no per-video face generation; art never mirrored | prep_assets.py, motions.mirror_pose |
| one outfit per look, no clothes field in a script, no other look's clothes named | validate.py script / plan |
| no animal words (en / hi / Hinglish), crowd names, overlays; sets, props + crowd eyeballed | validate.py, check_assets.py |
| Hindi/Hinglish only. Voice line: Devanagari only, numbers in words. Screen (title, captions, cards): Roman Hinglish; every spoken line subtitled | validate.py script |
| names spelled Vidhi / विधि, Abhishek / अभिषेक | validate.py script |
| 1080x1920, 30 fps, 25-45 s (incl. end card: 2.5 s, or 1.2 s after a `button` gag) | validate.py plan, finish.py (ffprobe) |
| overlays inside the safe zone (x 8-92 %, y 12-80 %), never on faces | finish.py |
| Subtitle shows every name the voice says (Vidhi / Abhishek) | validate.py script |

## Negative prompt (for ANY image tool used while designing art; data/banned.json)
face change, different face, face morphing, morph, warped face, extra fingers, missing fingers, fused fingers,
extra limbs, extra arms, extra legs, deformed hands, asymmetric eyes, inconsistent hairstyle, different hairstyle,
different outfit, outfit from another look, mixed outfits, body shape change, animal, pet, horse, elephant, bird,
peacock motif, text artifacts, watermark, logo.
The render itself needs no negative prompt: it draws only your layers, so faces cannot morph and fingers cannot multiply.

## Mistakes list (add one line each time a mistake happens; never repeat one)
- M01 Outfit of one look shown in another → outfits come only from data/looks.json by outfit.
- M02 A face redrawn or generated per video drifts → identity lives in base/ and is never regenerated.
- M03 An animal slipped in (baraat ghodi, peacock décor, pet in the crowd) → banned words + set/prop/crowd eyeball checks.
- M04 Mirroring the art flipped the hair parting → mirror the motion, never the art.
- M05 Hindi TTS spelled English words letter by letter → Hindi voice lines in Devanagari only (डांस, म्यूज़िक).
- M06 A model typed a wrong date → dates/times/venue on screen come from data only; spoken dates are checked.
- M07 End card covered the couple's faces → end card on the wide shot, above their heads.
- M08 Thumka hand crossed the face → arm curves above the head (motions.py).
- M09 Crowd too sharp on wide lenses, read as extra cast → crowd 3-9 m back, f/0.8-1.1 (make_plan.py SHOTS).
- M10 Blender 4.4+ ignored batch keyframes (unbound action slot) → bake() binds the slot.
- M11 English and Hindi timed differently, two full renders → shared beat seconds (`--fixed-timing`), render once.
- M12 Stick-figure / pipe-hand characters looked cheap → chibi kit with real hands, tapered limbs (art/chibi/kit.py).
- M13 cairosvg merged clip-path children with opposite winding → unshaded discs at joints; limb() winds clockwise.
- M14 Floor decals (petal runner, rangoli, light pools) drawn UNDER the floor → decal `order` must be below the floor's.
- M15 Seated close-ups shot through the mocktail glasses → table props sit at the table ends; seated framings.
- M16 ^^ closed "happy" eyes on happy/love/proud kept the eyes shut for whole reels (user: "eyes closed every time") →
  eyes OPEN in every expression except a short `laugh`; natural blinks (2-5 s, sometimes double) + glances at the
  partner while listening (animatic.py eyes_at).
- M17 Three wide shots in a row at the end of a reel felt flat → date on a two-shot drift, CTA on a medium pull-out.
- M18 Photo plates did not match the drawn characters → every set is drawn in the characters' own style.

## Judge (after code checks pass): prompts/judge.md
- M19 Trousers drawn with a V outline at the crotch looked like a diaper → pelvis_layer: hip strokes, fly seam, folds.
- M20 English TTS said "Vidhi"/"Abhishek" wrong → Hindi/Hinglish only; names in Devanagari for the voice.
- M21 Scripts translated from English sounded stiff → write the Hinglish dialogue first (setup, push-back, punchline).
- M22 Every reel pitched an event → pure couple episodes (bf/gf + shaadi gossip), end card = the page.
- M23 Listener faces got overwritten by look_at_partner gazes → listeners idle/react; the eyes find the speaker by themselves.
- M23 Dead air: 0.6-1.2 s between lines, 3-5 s holes on padded beats, a 5 s tail → `retime.py` cuts every beat to
  lead-in + speech + 0.3 s after the voice exists; reels reach 25 s with MORE lines, not with silence.
- M24 Punchlines on the speaker only → `react: true` beats cut to the LISTENER's close-up as the line lands.
- M25 Reel died after the CTA (3.5 s of card) → a `button` gag beat after the CTA carries the end card; 1.2 s tail.
- M26 Abhishek in a safa at the day wedding read as the groom → guests never wear a safa.
- M27 Laugh eyes (^^) held for whole beats → happy-eyes open again after 1.1 s; close-ups framed looser.
- M28 Voice-only reels felt empty → original music per reel (`tools/music.py`, made in code, no samples or stock
  tracks), mood per look, ~15 dB under the voice while someone talks, ~7 dB in pauses; drops out on reaction shots;
  tonic hit on the end card. Never use film songs or downloaded tracks (copyright claims, muted reels).
- M29 Gemini free tier is ~10 requests a day and a reel had ~12 lines (one request each) → one request per reel: the
  whole scene as a two-speaker dialogue, cut at the pauses (dynamic programming on expected line lengths + whole-line
  pitch: Vidhi above Abhishek), refused and handed to edge-tts when a cut does not check out.
- M30 Stories ran out after 25 → 500-episode library (data/episodes, Roman Hinglish + checked Devanagari lexicon); the
  daily job makes a missing day itself. Watch for: animal words (pet = stomach still trips the check), clothes that are
  not the look's (saree in E1/E4, sneakers in E3), brands, real places, a duet in a seated set.
- M31 A hugged giant teddy covered Abhishek's face, a held bouquet sat over his chin → props are drawn at `h_m` with a
  grip point (`data/props.json`); the chest grip sits under the chin. A slow duet looped every 2 s at 118 bpm → the
  Valentine duets run half-time. A teddy is a stitched plush toy (button eyes, seams) - never a real animal.
- M32 (user, Dec 2026: "the boy's hand goes left, it should go right") The talk gesture - used on EVERY spoken line -
  pointed the forearm straight out sideways: the speaker's hand shot off the body to the screen-left, out of every
  close-up (and poked at the partner in two-shots). Facepalm / think / whisper / popcorn flicked the hand out on the way
  up. → conversation moves keep the hands IN FRONT of the body; a rising forearm travels inward (via -180), never out
  through 0. Test `hands_stay_in_front_of_the_body` checks every conversation move, both characters, every 0.1 s.
- M33 Festival pack review (storyboards): a held kite sat over Abhishek's face as soon as his arm left `hold_up`, and a
  facepalm with a prop in that hand would sweep it over the face → while a prop is held, face gestures with the prop
  hand and every non-raised move of a raised prop become the prop's hold. Holi gulal clouds covered the faces → the
  puffs burst from the edges and the bottom, lighter, gone in 2.2 s. Vidhi's C2 top was pale peach #F7B99A on skin
  #EDBD9C - on a phone it read as no top at all → coral #EE8466 (a clothing colour must never sit near a skin tone).
  The old 2-a-day folders for 1-15 Jan were still in git (daily.yml renders a folder that exists) → every content day
  folder is regenerated with the calendar, and test `content_folders_match_the_calendar` fails on a stale one.
- M34 (owner, Dec 2026: "hands a very big issue ... this time hand issue must be stopped") The talk gesture laid the
  forearm flat across the belly in every line (a 2D rig cannot point an arm at the camera) - it read as holding the
  stomach, the same in every reel, both hands often identical. Research (animation hand-posing, McNeill / Kendon
  gesture studies): gestures live in front of the torso, the stroke lands just before the stressed syllable, hands
  never twin, a resting hand curls. → foreshortened forearms (`fs_l/fs_r`), hand shapes per motion, palm-up talk with
  word-timed strokes, a lead hand per line, wrist drag, point-at-lens. Tests check every line and listening stretch.
- M35 Reels were voice + music only → original synthesised SFX, listener reactions, room beds, a sung music layer.
  Reactions never sit on a word; quiet days get none; no animal sound, ever (no birds in the park).
- M37 Wide-world pack review (pose sheets + storyboards): namaste / pray crossed the forearms to the other shoulder
  (palms never met) → angles solved on the rigs; a raised-arm stretch covered the face (chibi arms end at the eyes) →
  a V over the head; a phone at the ear sat on the cheek → elbow out; a tasting spoon poked the eye (the ladle turns
  with the hand) → the free hand tastes; the bat's drive left the frame → it ends low; thali plates were cropped →
  redrawn; "cricket_ground" tripped the animal-sound check → the check reads whole set names. Sample reels: the mandir
  CTA had the hug duet + floating hearts in front of the murti and a bouncing laugh on "Ganpati Bappa Morya" →
  `content.devotional()`: folded hands, sparkles, no whip / speed lines, devotional music, no comic stings; the
  victory jump and fist pump covered the face (chibi arms end at the eyes) → a V beside the head.
- M38 25-reel review loop (storyboards of every shot): clap, hand heart, hands-on-heart crossed the forearms in an X;
  the varmala hold covered the face; the dhol was hit in the middle with crossed hands; popcorn was swapped out for a
  plain hold; a shrug flung the hands out of a close-up → poses solved on the rigs (palms meet / beside the shoulders /
  a hand on each drum end / elbows by the waist). Backgrounds: the "sunset" episode played at noon → beach_sunset;
  the bike, car, tent, snowman and game tables sat outside the two-shot → moved in; the glacier had a green band →
  snow, bigger snow caps on the far peaks.
- M36 "What if the scripts run out?" → runway count + alert, a checked Gemini writer that appends to the END of the
  order (no planned day moves), remixed reruns as the last resort. Never a missed day.
