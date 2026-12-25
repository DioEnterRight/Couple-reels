# Checklist — what is done, what needs you

✅ built + tested here · 🟡 built, not run here (needs internet / your keys) · ⏳ needs you

## Characters (fictional)
- ✅ Abhishek: short quiff, round glasses, clean-shaven, watch · Vidhi: glossy bob with bangs, light-brown eyes, hoops
- ✅ 7 looks each: C1, C2 (casual, date sets) · E1 game day · E2 mehendi · E3 sangeet · E4 day wedding (as guests) ·
  E5 dream wedding (only in "dream" episodes). One outfit per look, code-locked (`data/looks.json`, `data/sets.json`)
- ✅ 17 expressions with open eyes, natural blinks + glances at whoever talks, lip-sync, 27 motions, 14 couple dances
- ✅ Guests per look (`assets/crowd/`), no animals anywhere

## Content
- ✅ 525 Hinglish episodes (25 in `tools/content.py` + 500 in `data/episodes/`): 250 wedding gossip / dream, 275 date
  life; posting order to 19 Apr 2027 in `content/CALENDAR.md`, every dialogue in `content/LIBRARY.md`; 4 a night,
  all validated; dialogue book `content/SCRIPTS.md`; captions + hashtags `content/<date>/captions.json`
- ✅ Valentine's Week 7-14 Feb 2027: 56 episodes (55 posted - 9 Feb opens with Ramzan Mubarak - 1 spare; one story, each night teases tomorrow), 4 new sets
  (rose garden, rooftop, gift shop, Valentine cafe), looks V1 red + V2 matching pink, 14 props held in hand (rose, bouquet,
  ring box, chocolates, teddy, giant teddy, balloon, letters...), side hug / cheek kiss / pinky promise / propose duets,
  heart burst / rose rain / kiss pop / love frame effects, two Valentine music moods, "Happy Rose Day!" captions
- ✅ Festival pack 24 Dec 2026 - 19 Apr 2027: 51 episodes (`data/episodes/f01..f09`, keys `fest_*`) on 24 days -
  Christmas Eve + Christmas, New Year's Eve + New Year, birthdays (Dikshit @dikshit_bagrecha 7 Jan, creator Jinesh @outrichguy 21 Jan),
  Lohri, Uttarayan, Makar Sankranti + Pongal, Republic Day, Ramzan, an iftar, Maha Shivratri, Women's Day, Chand Raat,
  Eid, Holika Dahan, Holi, Good Friday, Easter, Gudi Padwa + Ugadi, Baisakhi, Ram Navami, Mahavir Jayanti. Dates and
  posting slots in `data/festivals.json` (the regular order fills the other slots, 4 a night); 6 sets (home,
  christmas_home, kite_terrace, holi_gali, party_terrace, eid_lane), 6 looks (X1 Christmas, N1 party, F1 marigold
  festive, R1 tiranga white, H1 Holi colours, D1 Eid mint), 25 festive props, salute / kite / drum moves, snow / kites
  / gulal / tiranga effects, 6 festival music moods; captions open with the day's greeting
- ⏳ Moon-sighting days (Ramzan 9 Feb, Chand Raat 9 Mar, Eid 10 Mar 2027): move them in `data/festivals.json` if the
  announcement differs, then `tools/content.py calendar <date> <date> --no-docs` for the days touched
- ⏳ Skim `content/LIBRARY.md` and say which jokes to change (edit `data/episodes/*.txt`, run `episodes.py check`)
- ✅ Gemini voice = ONE request per reel (the whole scene as a two-voice dialogue, cut back into lines and pitch-checked),
  so the free tier's ~10 requests a day covers the 7 reels (a same-day re-run can go over:
  then the backup voice speaks); the 7 render jobs start 20 s apart

- ✅ Hands rebuilt from research (Dec 2026): talking hand forward + palm up, strokes on the stressed words, one hand
  leads per line, relaxed curled fingers at rest, grip on props, point at the lens; 6 hand shapes for every look;
  tests `hands_move_like_people` + `hands_stay_in_front_of_the_body`
- ✅ Sound design: synthesised SFX (whoosh, pop, ding, sparkle, heart pop, popper, firework, chime, gulal poof, drum
  roll, kiss, comic stings, applause), the listener's vocal reaction in the pause, room beds per set, a sung layer in
  the music (choir ooh/aah, 'ah' chops), Gemini inline laughs / gasps / sighs
- ⏳ Run **Actions -> reactions pack** once (or let the daily job do it): real laughs in their Gemini voices
- ✅ 2 new places (chai tapri, park) + 14 new props, the prop director gives them what they talk about
- ✅ The wide world: 14 places (cricket, football, stands, beach, cruise, bus stop, road trip with car + sports bike,
  trek, glacier, kitchen, room, home mandir with Ganpati ji, office, game night) + the hall, 4 looks, 25 props, 28
  person moments, 74 episodes woven in from 7 Dec (test `wide_world_pack`)
- ⏳ Skim the `world_*` scripts in `content/LIBRARY.md` (especially the mandir ones) and say what to change
- ✅ Backup plan: runway alert (GitHub issue under 30 days), Gemini writer under 21 days, remixed reruns otherwise

## Voice + text
- 🟡 Gemini Flash TTS (`voice_gemini.py`, Vidhi = Leda, Abhishek = Puck), acted per line from the face in the
  scene; tested against a mock of the API (Google is not reachable from the build sandbox)
- ✅ Offline fallback Kokoro (used for the sample reels) · 🟡 edge-tts fallback
- ✅ Roman-Hinglish subtitles on every line, hook / reveal / CTA cards, page end card, -14 LUFS, spec check
- ✅ Characters copied same to same from the owner's sheet (26 Dec 2026, `art/toon/reference/couple.png`): faces, 17 expressions,
  17 mouths, 7 hand shapes, 24 outfits each, all moves, and the 72 guests in the same style (`art/toon/build_all.py`)
- ✅ New names in every reel (owner, 15 Dec 2026): same two characters, a new pair of names each reel (`content.names_for`)
- ✅ Screen template (owner, 15 Dec 2026): eyes on the upper third, subtitles 1-3 words in the middle band, cards above
  the heads or under the subtitle, nothing under Instagram's buttons (top 11 %, bottom 17 %, sides 14 %)
- ✅ Order pitch on 1 reel in 4 (owner, 14 Dec 2026: was every reel; the night's 4th): spoken by Vidhi or Abhishek + the "DM ORDER" card (`data/brand.json`)
- ⏳ Answer the DMs that say ORDER (price list, delivery time, samples) - say if you want an auto-reply or an order tool

## Posting
- ✅ `tools/post_instagram.py` + `.github/workflows/post.yml`: 4 posts a night, 21:30-01:00 IST (each run the next
  reel not posted yet), never twice;
  tested against a mock of Meta's API
- ⏳ Push the repo, add secrets `GEMINI_API_KEY`, `IG_ACCESS_TOKEN`, `IG_USER_ID` (`INSTAGRAM_SETUP.md`), dry run, post
- ⏳ Music: add it in Instagram when posting by hand (the API cannot add Instagram's music library)
