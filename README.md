# Abhishek & Vidhi — couple reels for @FlatFrameDocs

9:16 (1080x1920, 30 fps, 25-45 s) animated Hinglish reels about a fictional couple, **Abhishek & Vidhi**: bf/gf banter
on dates and gossip at the weddings they go to as guests. Their own Indian 2D cartoon characters (~6 heads tall, copied from the owner's sheet, cut-out rigs) (same face and body in
every reel, one locked outfit per look) act and dance in 3D drawn sets — a restaurant, a cinema and a boutique for
date life, a storybook wedding palace with well-dressed guests for the shaadi episodes. Voice = Hinglish (Gemini Flash
TTS), every spoken line subtitled in Roman Hinglish (1-3 words at a time, in the middle under the faces; eyes on the upper third, nothing under Instagram's buttons), page end card. Original background music made in code per reel
(`tools/music.py`: dhol, tabla, harmonium, shehnai, flute, santoor, lo-fi keys), ducked under the voice: nothing to
license, no copyright claims. Turn it off: `data/music.json` `"enabled": false`. No animals.

| file | what |
|---|---|
| `CHECKLIST.md` | what is built, what needs you |
| `INSTAGRAM_SETUP.md` | Gemini + Meta keys for auto-posting (one time, ~20 min) |
| `ASSET_GUIDE.md` | how the characters, expressions, dances, crowd and sets are made |
| `.claude/skills/couple-reels/` | the skill: rules, data, tools, prompts, tests |
| `content/` | **the posting plan**: day folders to 31 Dec (4 a night from 14 Dec), `CALENDAR.md`, `SCRIPTS.md` (all dialogue), captions |
| `scripts/` | two example scripts (`shaadi.hi.script.json`, `bfgf.hi.script.json`) |
| `assets/` | art: Abhishek + Vidhi (7 looks each), guests, 3D sets + props, motions, fonts |
| `art/` | the code that draws it all: `art/toon/` (people), `art/sets/` (sets and props) |

## The show
Every night 4 reels, taking turns: **shaadi gossip** episodes (the aunty's question, "khana kab khulega?", the same-lehenga
emergency, the uncle's one dance step, the late dulha, the photographer...) and **bf/gf** episodes (first message,
late replies, "ek bite doge?", who says sorry, rapid fire, pahaad ya beach...). Every reel: a hook card in 2 s, a
punchline, a sweet beat or a dance/reveal, a question for the comments. **1 reel in 4** (the night's 4th, 01:00; until 14 Dec every reel) then ends on the **order pitch**: Vidhi or
Abhishek says it to the viewer ("Apni shaadi ki aisi video chahiye? Aapke naam ke saath! DM karo, ORDER.") while the
card shows "Apni shaadi ki aisi video chahiye? · Aapke naam ke saath! · DM "ORDER" @FlatFrameDocs · Custom videos for
your wedding or with your names" (wording in `data/brand.json`; quiet days and the mandir get a soft line). **525 episodes** + **Valentine's Week** (55 reels + 1 spare, 7-14 Feb 2027,
`data/episodes/v01..v08`; the regular order pauses that week) + a **festival pack** (51 reels on 24 days, 24 Dec 2026 -
19 Apr 2027: Christmas, New Year, two birthdays, Lohri, Uttarayan, Sankranti, Republic Day, Ramzan, Eid, Holi, Good
Friday, Easter, Baisakhi... - `data/episodes/f01..f09`, dates and slots in `data/festivals.json`): 25 in
`tools/content.py` + 500 in `.claude/skills/couple-reels/data/episodes/*.txt`, written in Roman Hinglish; the voice gets
Devanagari from a checked lexicon (`data/hinglish.txt`, `tools/hinglish.py`). Every episode with its date:
`content/LIBRARY.md`. Plus the **wide-world pack** (74 episodes, `data/episodes/n01..n15`, keys `world_*`, joining the
order from 7 Dec 2026 - one after every two planned reels): gully cricket, football, the stands at a T20 / league match,
the beach, a cruise deck, the bus stop, a road trip (car, sports bike, dhaba), trekking in the snow mountains, a glacier,
the kitchen, his room, the home mandir with Ganpati ji, the office, a game-night lounge (play chips only) and the hall.
The daily job makes a missing day's scripts by itself, so the posting never runs out (after the
last episode the order starts again). The page and hashtags in `data/brand.json`. **Five hashtags a post, no more** (`hashtag_max`): 2 that fit the reel (3 on a festival: its own tags first, then the
series / place tags) + viral reach tags from `hashtags_viral`, a different run of that list for each reel. No fixed page tags
(`hashtags_core` is empty). `content.py captions START END` rewrites the caption files only.

## Daily, automatic
**Runs by itself** (no Claude, no laptop, nothing to click). Every 10 minutes, and on the dot at each post time (`clock`),
`post to instagram` runs `tools/tick.py`, which looks at the facts and does what is due: renders tomorrow's 4 reels from
14:05 India time (right after Gemini's day starts), any of today's that are missing, re-voices a backup-voice reel with
Gemini, posts the next reel when its time has come (late ones catch up 14 min apart until 23:45), skips a reel that fails
3 renders or 4 posts so the rest still go out, checks Instagram before posting so nothing goes out twice, and opens a
GitHub issue (an e-mail to you) only when a human is needed: the Instagram token or the Gemini credit. No run remembers
anything, so a late, missed or failed GitHub run is simply caught up by the next one. Scripts are in
`content/` through 14 Feb 2027 and the episode library covers new reels until mid-March 2027; Gemini writes more when the
runway runs low, after that the order remixes reruns, so a day is never missed. Voices: Gemini TTS (Leda + Puck; a
suspect line is re-voiced on its own, a retired model moves to the next), else edge-tts (retried), else offline Kokoro.
To stop everything: repo variable `IG_AUTOPOST = off`. To post several in a row: Actions -> post in a row.

**Actions -> daily reels** renders reels + covers when the bot asks (tomorrow's 10 from 14:05 India time; Releases -> reels-<date>) and
**Actions -> post to instagram** posts 4 a night: 21:30, 22:40, 23:50 and 01:00 (a festival week with more reels: every 35 min;
the ones after midnight belong to the evening before; each run the next reel not posted yet) with their captions (`content/<date>/captions.json`).
Secrets: `GEMINI_API_KEY`, `IG_ACCESS_TOKEN`, `IG_USER_ID` (`INSTAGRAM_SETUP.md`). Pause posting: repo variable
`IG_AUTOPOST=off`. Run either workflow by hand for any date.

**Never runs out of scripts:** every morning the daily job prints the runway (days of new episodes left; today the
library lasts to 14 March 2027) and opens a GitHub issue when it drops under 30 days. Under 21 days it asks Gemini for
new episodes (`tools/writer.py`), checks each one like a hand-written one and commits the good ones to the end of the
posting order. If nothing new comes in, the order starts again - remixed (other look, other place, new music) - so no
day is ever missed. Top up by hand any time: **Actions -> write episodes**. **Actions -> reactions pack** makes the
characters' laughs / giggles / gasps in their own Gemini voices once (the daily job also does it the first time).

## By hand
```bash
pip install -r requirements.txt                       # + ffmpeg
T=.claude/skills/couple-reels/tools
export GEMINI_API_KEY=...                             # optional: Gemini voices (else edge-tts, else offline Kokoro)
python3 $T/reel.py content/2026-12-04/01_aunty_sawaal_E4      # one reel -> out/reels/2026-12-04/01_aunty_sawaal_E4.mp4
python3 $T/reel.py content/2026-12-04                         # that day's reels
python3 $T/cover.py --auto out/work/2026-12-04/01_aunty_sawaal_E4/hi/plan.json cover.png   # 1080x1920 cover
python3 $T/content.py calendar 2027-01-16 2027-02-15                # write more day folders (optional: CI makes them)
python3 $T/episodes.py check                                      # every library episode valid, every word known
python3 $T/writer.py runway                                       # days of new episodes left
python3 $T/writer.py write --count 14                             # Gemini writes 14 more, checked (GEMINI_API_KEY)
python3 $T/sfx.py demo out/sfx_demo/                              # every sound effect / reaction / room bed as WAVs
python3 art/toon/build_all.py && python3 art/sets/build_sets.py  # redraw people and sets (needs cairosvg)
python3 .claude/skills/couple-reels/tests/test_skill.py
```
Director vocabulary per beat: `set`, `shot` (10 framings), `move` (17 camera moves), `trans` (whip/flash/zoom/spin/
blur), `duet` (14 couple dances), skit motions (talk, shrug, facepalm, think, whisper, eat_popcorn...), `slowmo`,
`fx` (confetti, fireworks, petal_shower, sparkle_burst, light_sweep, hearts, speed_lines), cards `hook question reveal cta`.
