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
  life; posting order to Aug 2027 in `content/CALENDAR.md`, every dialogue in `content/LIBRARY.md`; 2 a day,
  all validated; dialogue book `content/SCRIPTS.md`; captions + hashtags `content/<date>/captions.json`
- ⏳ Skim `content/LIBRARY.md` and say which jokes to change (edit `data/episodes/*.txt`, run `episodes.py check`)
- ✅ Gemini voice = ONE request per reel (the whole scene as a two-voice dialogue, cut back into lines and pitch-checked),
  so the free tier's ~10 requests a day covers both reels

## Voice + text
- 🟡 Gemini Flash TTS (`voice_gemini.py`, Vidhi = Leda, Abhishek = Puck), acted per line from the face in the
  scene; tested against a mock of the API (Google is not reachable from the build sandbox)
- ✅ Offline fallback Kokoro (used for the sample reels) · 🟡 edge-tts fallback
- ✅ Roman-Hinglish subtitles on every line, hook / reveal / CTA cards, page end card, -14 LUFS, spec check

## Posting
- ✅ `tools/post_instagram.py` + `.github/workflows/post.yml`: 2 posts a day (13:01, 20:01 IST), never twice;
  tested against a mock of Meta's API
- ⏳ Push the repo, add secrets `GEMINI_API_KEY`, `IG_ACCESS_TOKEN`, `IG_USER_ID` (`INSTAGRAM_SETUP.md`), dry run, post
- ⏳ Music: add it in Instagram when posting by hand (the API cannot add Instagram's music library)
