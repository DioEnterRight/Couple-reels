---
name: couple-reels
description: Makes the 9:16 Hinglish couple reels of Abhishek and Vidhi (fictional couple) for the Instagram page @FlatFrameDocs - their own Indian 2D cartoon characters (~6 heads tall, copied from the owner's sheet, cut-out rigs) (locked faces, one locked outfit per look) acting and dancing in 3D drawn sets (restaurant, cinema, boutique for bf/gf date stories; a storybook wedding palace with guests for shaadi-gossip episodes), Hinglish voice + Roman-Hinglish subtitles, 25-45 s, 1080x1920 @ 30 fps, auto-posted to Instagram. Use for ANY work on these reels - new episodes or dialogue, captions and hashtags, dances or expressions, rendering, covers, posting, character art, sets, props, guests - even if the request only says "make today's post", "new couple talk", "shaadi gossip reel" or "more episodes".
---

# Abhishek & Vidhi couple reels — head skill

Read `references/06_CHECKS_AND_NEGATIVES.md` first (the hard rules and every mistake already made), then the
reference for your job. Code enforces the rules; a model only writes `script.json`.

## Locks (never broken, all code-checked)
1. **Identity:** Abhishek's and Vidhi's face and body come from `assets/characters/<who>/base/` + `joints.json`, drawn
   once (`art/toon/`). Hairstyle is per look, locked with the outfit. Nothing redraws a face per video. Motions mirror
   the *movement*, never the art. Fictional people: no real names, dates or venues anywhere.
2. **Wardrobe:** a script names `outfit` (E1 game day, E2 mehendi, E3 sangeet, E4 day wedding, E5 dream wedding -
   `data/looks.json`) and, for the casual sets, `look` (C1 / C2 - `data/sets.json`). The outfit always follows the set
   (code-checked per shot); naming clothes of another outfit fails `validate.py`. E5 (red saree) only in dream scenes.
3. **No animals** anywhere: words (English, Hindi, Hinglish), crowd cards, props, décor, sets.
4. **Spec:** 1080x1920, 30 fps, 25-45 s, safe zone, -14 LUFS (`data/render.json`). **Screen template** (owner, 15 Dec
   2026, `render.json` "template"): nothing in the top 11 % / bottom 17 % / side 14 % (Instagram's buttons); eyes on the
   upper-third line (`camera.py` framings; pushes and zooms keep them there and keep both faces off the sides); the
   subtitle 1-3 words at a time (`make_plan.caption_chunks`) in the middle band under the faces (52 %); cards in the box
   above the heads (12-21 %) or under the subtitle (60-77 %: the comment card, the order card).
5. **Hindi/Hinglish only.** `line` = what is spoken, Devanagari (English words as said: डांस, आउटफ़िट; numbers in words).
   `caption` = the same line as a Roman-Hinglish subtitle (every spoken line). Title / card text: Roman Hinglish.
   Names: episodes are written with Abhishek / अभिषेक, Vidhi / विधि; from 15 Dec 2026 (owner: "random names in every
   video") `content.build` gives every reel its own pair (`HIS_NAMES` / `HER_NAMES`, `names_for`, `rename`: dialogue,
   voice, subtitles, title, caption, cover; script field `names`). Code-checked: the subtitle shows the name the voice
   says, and no reel with `names` still says Abhishek / Vidhi.
6. **Branding from data:** end card, page handle and hashtags come from `data/brand.json`. **Exactly 5 hashtags a caption**
   (`content.pick_tags`: 2 that fit the reel (3 on a festival) + viral tags from `hashtags_viral`, rotating per reel; no fixed page tags; `post_instagram.cap_hashtags` trims any caption to 5; a test checks every planned day). 1 reel in 4 (the night's 4th, 01:00;
   `content.has_ad`, owner 14 Dec 2026 - the other 3 end on their own last line, no card, a follow line in the caption) ends with the
   spoken order pitch (`content.pitch`, card `pitch`, the LAST beat): one of them says a `brand.pitch` line to the
   viewer, pointing at the lens, while the order card (`end_card` + `end_card_style`, drawn low so faces stay free,
   no subtitle on it) is on screen; quiet / devotional reels get the soft line with folded hands. Story <= 45 s, the
   reel <= 50 s with the pitch.

## Pipeline (one reel)
```bash
T=.claude/skills/couple-reels/tools
python3 $T/reel.py content/2026-12-04/01_aunty_sawaal_E4    # validate -> voice -> plan -> 3D frames -> fx -> mp4
python3 $T/reel.py content/2026-12-04 --jobs 4              # a whole day
# step by step (what reel.py does):
python3 $T/validate.py script X.hi.script.json
python3 $T/voice_gemini.py X.hi.script.json out/X/     # Gemini Flash TTS (GEMINI_API_KEY); or voice.py / voice_local.py
python3 $T/make_plan.py X.hi.script.json out/X/plan.json --fixed-timing --words out/X/words.json --voice out/X/voice.wav
python3 $T/animatic.py out/X/plan.json out/X/raw --scale 1.0          # the 3D stage renderer (stage3d.py)
python3 $T/fx.py out/X/plan.json out/X/raw out/X/fx                   # grade, glow, particles, transitions
python3 $T/finish.py out/X/plan.json out/X/fx out/X.mp4               # cards, Hinglish subtitles, voice, end card
# (reel.py runs voice -> retime.py (cuts dead air, rewrites out/X/script.json) -> make_plan on the retimed script)
# then music.py track (original music for that reel, timed to its plan, with a sung choir / 'ah' layer) and
# sfx.py track (whooshes, pops, comic stings, the listener's laugh / giggle / gasp in the pause, a room bed per set)
# -> finish.py: voice + effects duck the music, the room bed sits under, -14 LUFS
# python3 $T/music.py onto old.mp4 out/X/plan.json new.mp4 --script out/X/script.json   # add music to a finished reel
python3 $T/post_instagram.py out/X.mp4 --caption-file c.txt            # IG_ACCESS_TOKEN + IG_USER_ID
```
Art: `python3 art/toon/build_all.py` (characters, looks, guests) and `python3 art/sets/build_sets.py` (sets).
Tests: `python3 .claude/skills/couple-reels/tests/test_skill.py`. Daily: `.github/workflows/daily.yml` + `post.yml`.

## Episodes (director mode)
`tools/content.py` holds the episodes, written language-first (Roman subtitle + Devanagari voice line per beat), then
directed (hook two-shot + crash zoom, shot-reverse-shot close-ups, crash zoom on the punchline, soft two-shot on the
sweet beat, pull-out CTA). Two kinds alternate daily: **shaadi** (guests at a wedding: aunty's question, khana kab
khulega, same lehenga, the uncle's step, late dulha, gossip, photographer, sangeet step) and **bfgf** (first message,
late reply, contact name, ek bite, photo, sorry, movie night, trip, rapid fire, aux war, ziddi...), plus **dream**
(their own imagined wedding, E5). Add an episode = one function + one EPISODES row + its place in ORDER.
The episode library (500 more) is `data/episodes/*.txt`, one small Roman-Hinglish scene per header - format and tags in
`tools/episodes.py`; the Devanagari voice line comes from `data/hinglish.txt` (`tools/hinglish.py`; an unknown word
fails `episodes.py check` with a first guess to fix). Posting order: the 25 first, then date life / wedding gossip in
turn, files round-robin (`content._library`).

**Valentine's Week (7-14 Feb 2027):** `data/episodes/v01_rose_day.txt` ... `v08_valentines_day.txt` (keys `val_*`), 7 a
day, posted on their own day in file order (Rose, Propose, Chocolate, Teddy, Promise, Hug, Kiss, Valentine's Day); the
regular order pauses and goes on after (`content.SPECIAL`). One story across the week ("saat din, saat surprise"), each
night's last reel teases tomorrow. Sets `rose_garden` `gift_shop` (day, look V2 matching pink) and `rooftop`
`valentine_cafe` (night, look V1 red); captions open with "Happy <day>!" + that day's hashtags. Props in hand:
episode tags `h=rose` (speaker holds it), `oh=teddy` (listener), `give` / `give=bouquet` (hands it over) -
`data/props.json`, drawn in `art/sets/valentine.py`. A teddy is a stitched plush toy (no animals).

**Festivals (24 Dec 2026 - 19 Apr 2027):** `data/episodes/f01_christmas.txt` ... `f09_april.txt` (keys `fest_*`, 51).
`data/festivals.json` is the one place for every special day (Valentine's Week too): date, the episodes, their posting
slots (squeezed into the night's 4: 21:30 22:40 23:50 01:00; the regular order fills the other slots, so a day always posts 10 and nothing is
skipped), greeting + icon for the caption's first line, hashtags, music mood. Sets (variant F): `home`,
`christmas_home`, `kite_terrace`, `holi_gali`, `party_terrace`, `eid_lane` (`art/sets/festive.py`); looks X1
Christmas, N1 party, F1 marigold festive, R1 Republic Day white, H1 Holi colours, D1 Eid mint. Two real names are on
the owner's request only: Dikshit (7 Jan, @dikshit_bagrecha) and the creator Jinesh (21 Jan, @outrichguy; the
@handle goes in the caption via `mention` in festivals.json) - a birthday wish by name, never
invented facts about them; no other real person. Faith days (Ramzan, Eid, Shivratri, Good Friday, Ram Navami,
Mahavir Jayanti) are warm and respectful: no jokes about the faith or the fast, Good Friday has no punchline and calm
music; no religious figures drawn, no slogans. Moon-sighting dates (Ramzan, Eid) move in `festivals.json`.

**Hands (Dec 2026, owner: "this time the hand issue must be stopped"):** researched rules, in code and in tests
(`hands_move_like_people`, `hands_stay_in_front_of_the_body`): a talking hand comes FORWARD (the forearm drawn shorter -
foreshortened, `fore()`), palm up (the explaining hand), in front of the torso, strokes landing just before the stressed
words (word onsets from the voice, `motions.strokes`); one hand leads per line (right / left / both, never twinned);
resting hands are relaxed (curled fingers - `hand_*_relax`), a held prop is gripped (`_fist`), a hand pointing at the
viewer comes at the lens (`_aim`). Never a forearm laid flat across the belly, never a hand flung out sideways.
Hand shapes: `art/toon/kit.py` (relax, palm, point, fist, aim + the open hand); the motion says which (`shape()`).

**Sound (Dec 2026):** `tools/sfx.py` (all synthesised, `data/sfx.json`), vocal reactions from the Gemini pack
(`tools/reactions.py`, one request, `assets/audio/reactions/`) or synthesised; Gemini also performs inline `<laugh>`
`<gasp>` `<sigh>` in the lines (`data/voices.json` inline_tags). No animal sounds, ever.

**More places + props:** `chai_tapri` (evening street chai stall + chaat cart) and `park` (`art/sets/everyday.py`);
generic restaurant talks play there (`data/sets.json` relocate). The prop director (`content.auto_props`,
`data/props.json` auto) hands the speaker what they talk about (chai, popcorn, samose, the bill, mehendi, kulfi, mic...).

**The wide world (Dec 2026):** 14 more places (`art/sets/world_out.py`, `world_in.py`): cricket_ground,
football_ground, stadium_stands, beach, cruise_deck, bus_stop, road_trip (car, sports bike, dhaba), mountain_trail,
glacier, kitchen, bedroom, prayer_room (home mandir, Ganpati ji's murti), office, casino_lounge (game night: play chips
only); four looks W1 (mountain), B1 (beach), O1 (office), S1 (fan jerseys, no team / logo); 25 hand props (bat, ball,
football, foam finger, helmet, keys, backpack, trek pole, snowball, coconut, beach ball, mocktail, play chips, cards,
camera, map, laptop, mug, file, ladle, thali, aarti thali, modak plate, pillow, alarm clock - the bat, ladle and pole
turn with the hand, `rotate`); 28 person moments (`motions.py`: bat_swing, bowl, kick_ball, fan_cheer, type_laptop,
stir_cook, taste, aarti, pray, yawn_stretch, phone_call, selfie, shiver, throw_snowball, hike, steer, ride_bike,
shuffle_cards, check_watch, wipe_sweat, point_far, shield_eyes, rub_hands, sip, eat_bite, sleepy_nod, pillow_fight,
cheer_jump - hands land on the lips / chin / brow / ear through motions.reach(), the 2-bone IK on the new body of the owner's sheet);
74 episodes (`data/episodes/n*.txt`, `world_*`) woven into the order from `content.WORLD_FROM`. Rules: generic only (no
league, team, brand, ship line or real place - "pahaad", "barf wale pahaad"), the mandir is always respectful (the
humour is about the couple, never the murti, puja or prasad; `content.devotional()` keeps the mandir reels gentle -
folded hands, sparkles not hearts, no hug duet or bounce, devotional music, no comic stings), game night is play chips for fun - never real money.

**When the scripts run out (`tools/writer.py`):** runway = days of new episodes left (printed daily; a GitHub issue under
30); under 21 days Gemini writes new episodes, each checked like a hand-written one, appended to the END of the order
(`data/episodes/auto_*.txt`); without new ones the order repeats, remixed (other look, other place, new music).

## Where things are
| need | read / use |
|---|---|
| hard rules, negative list, mistakes | `references/06_CHECKS_AND_NEGATIVES.md` |
| write a script | `prompts/script.md` + `channels/hindi/SKILL.md` (Hinglish rules), schema `schemas/script.schema.json`, examples `examples/` |
| who Abhishek and Vidhi are | `references/01_CHARACTER_BIBLE.md`, `data/characters.json` |
| outfits per look | `references/02_WARDROBE_LOCK.md`, `data/looks.json` |
| the 3D sets (wedding palace + date spots), props, inserts, casual looks | `references/03_SETS.md`, `data/sets.json`, `art/sets/` |
| dances, expressions, reactions, lip-sync | `references/04_MOTION_DANCE_ACTING.md`, `tools/motions.py`, `data/expressions.json` |
| camera (framings, moves, angles), light, crowd | `references/05_CAMERA_AND_LOOK.md`, `tools/camera.py` |
| art layer names, joints, sizes | `references/07_ASSET_SPEC.md`, `ASSET_GUIDE.md` (repo root) |
| judge a render | `prompts/judge.md` |
| page, end card, hashtags | `data/brand.json` |
| posting to Instagram | `INSTAGRAM_SETUP.md` (repo root), `tools/post_instagram.py` |

## Script vocabulary (anything else fails validation)
shots `establishing wide two_shot medium close_vidhi close_abhishek low_hero high_angle fg_frame insert` (+ `insert` name,
`side` -40..40 deg) · set = a palace set of the outfit or a casual set (`data/sets.json`; carries over) · look `C1 C2`
(script level, needed for casual sets; Valentine's Week `V1 V2`) · crowd_focus `sharp natural soft` ·
hold `{"vidhi": "rose"}` (props from `data/props.json`, carries over, null = empty hands) · give `vidhi|abhishek` ·
cards `hook question reveal cta` (+ `card_text`) ·
duet = couple dance from `tools/choreo.py` (`hand_sway twirl dip bollywood_hook bhangra garba_clap twist waltz heart
come_on cheer namaste pose shimmy side_hug cheek_kiss pinky_promise propose`) · move `static slow_push push_in pull_out crane_up crane_down pan_right pan_left
orbit arc_reveal crash_zoom dolly_zoom handheld dutch drift rise rack_focus` · trans `cut whip flash zoom spin blur` ·
slowmo 0.3-1.0 · fx `confetti fireworks petal_shower sparkle_burst light_sweep hearts speed_lines heart_burst rose_rain
kiss_pop love_frame` ·
speakers `narrator vidhi abhishek` · motions = `python3 -c "import sys; sys.path.insert(0,'$T'); import motions; print(motions.names())"`
(incl. talk shrug facepalm think whisper eat_popcorn for skits; hold offer hug_prop smell cheeks blow_kiss phone) · expressions = keys of `data/expressions.json`.
