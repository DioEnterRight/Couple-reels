---
name: couple-reels-hindi
description: Hinglish rules for the Abhishek & Vidhi reels (the only language): Devanagari voice lines, Roman-Hinglish subtitles and cards. Use with the head skill whenever a reel script is written or checked.
---
# Hinglish (the only language)

Write the conversation first, the way Abhishek and Vidhi would actually talk - short, natural Hinglish, one thought per
line, a punchline that lands. Then direct it. Never translate English sentences.

- `lang: "hi"`, `screen_script: "roman"`.
- **`line` = what the voice says, Devanagari only.** English words written as said: डांस, आउटफ़िट, रिप्लाई, ऑब्वियसली.
  No Latin letters, no digits (तीन सौ, not 300). Hindi TTS spells Latin text letter by letter (lesson from shorts-bot).
- **`caption` = the same line in Roman Hinglish** (English letters), on every spoken beat: "Bas ek kaam tha…".
  Digits are fine on screen (300 log, 7 baje). Title and `card_text` also Roman Hinglish. No Devanagari on screen.
- Names: Vidhi / विधि, Abhishek / अभिषेक. If the voice says a name, the subtitle shows it (code-checked).
- Characters: Vidhi = sharp, teasing, the planner. Abhishek = chill, goofy, secretly romantic. Every line has a speaker
  (vidhi / abhishek) so the right voice speaks and the right mouth moves. No Marwadi (not wanted).
- Voices (data/voices.json): Gemini Flash TTS first - Vidhi `Leda`, Abhishek `Puck`, each line acted from the speaker's
  expression (styles table); fallbacks edge-tts Swara / Madhur, then Kokoro hf_alpha / hm_omega.
- Every reel ends on the page's end card (data/brand.json). Episodes are fiction: no real people, dates or places.
