# Abhishek & Vidhi — couple reels for @FlatFrameDocs

9:16 (1080x1920, 30 fps, 25-45 s) animated Hinglish reels about a fictional couple, **Abhishek & Vidhi**: bf/gf banter
on dates and gossip at the weddings they go to as guests. Their own chibi character cards (same face and body in
every reel, one locked outfit per look) act and dance in 3D drawn sets — a restaurant, a cinema and a boutique for
date life, a storybook wedding palace with well-dressed guests for the shaadi episodes. Voice = Hinglish (Gemini Flash
TTS), every spoken line subtitled in Roman Hinglish, page end card. Original background music made in code per reel
(`tools/music.py`: dhol, tabla, harmonium, shehnai, flute, santoor, lo-fi keys), ducked under the voice: nothing to
license, no copyright claims. Turn it off: `data/music.json` `"enabled": false`. No animals.

| file | what |
|---|---|
| `CHECKLIST.md` | what is built, what needs you |
| `INSTAGRAM_SETUP.md` | Gemini + Meta keys for auto-posting (one time, ~20 min) |
| `ASSET_GUIDE.md` | how the characters, expressions, dances, crowd and sets are made |
| `.claude/skills/couple-reels/` | the skill: rules, data, tools, prompts, tests |
| `content/` | **the posting plan**: day folders to 31 Dec (7 a day from 6 Dec), `CALENDAR.md`, `SCRIPTS.md` (all dialogue), captions |
| `scripts/` | two example scripts (`shaadi.hi.script.json`, `bfgf.hi.script.json`) |
| `assets/` | art: Abhishek + Vidhi (7 looks each), guests, 3D sets + props, motions, fonts |
| `art/` | the code that draws it all: `art/chibi/` (people), `art/sets/` (sets and props) |

## The show
Every day 7 reels, taking turns: **shaadi gossip** episodes (the aunty's question, "khana kab khulega?", the same-lehenga
emergency, the uncle's one dance step, the late dulha, the photographer...) and **bf/gf** episodes (first message,
late replies, "ek bite doge?", who says sorry, rapid fire, pahaad ya beach...). Every reel: a hook card in 2 s, a
punchline, a sweet beat or a dance/reveal, a question for the comments, and then the **order pitch**: Vidhi or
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
**Runs by itself** (no Claude, no laptop, nothing to click): GitHub renders, posts and keeps its own clock - each post
starts the next slot's post at its time, the last post of the day hands over to the `clock` workflow, which starts the
night's 03:31 render of all 7 reels (the cron schedules are only a backup, GitHub can run them hours late). Scripts are in
`content/` through 14 Feb 2027 and the episode library covers new reels until mid-March 2027; after that the order
remixes reruns, so a day is never missed. Voices: Gemini TTS, else edge-tts, else the offline Kokoro model.
To stop everything: repo variable `IG_AUTOPOST = off`. To post several in a row: Actions -> post in a row.

**Actions -> daily reels** renders the day's reels + covers one at a time from 6:01 AM India time, about 3 hours before each post (Releases -> reels-<date>) and
**Actions -> post to instagram** posts 7 a day between 9 AM and 8 PM (09:01, 10:46, 12:31, 14:16, 16:01,
17:46, 19:31; each run the next reel not posted yet) with their captions (`content/<date>/captions.json`).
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
python3 art/chibi/build_all.py && python3 art/sets/build_sets.py  # redraw people and sets (needs cairosvg)
python3 .claude/skills/couple-reels/tests/test_skill.py
```
Director vocabulary per beat: `set`, `shot` (10 framings), `move` (17 camera moves), `trans` (whip/flash/zoom/spin/
blur), `duet` (14 couple dances), skit motions (talk, shrug, facepalm, think, whisper, eat_popcorn...), `slowmo`,
`fx` (confetti, fireworks, petal_shower, sparkle_burst, light_sweep, hearts, speed_lines), cards `hook question reveal cta`.
