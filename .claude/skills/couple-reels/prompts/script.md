Write ONE Hinglish episode (lang hi) of Abhishek & Vidhi - a fictional couple on the Instagram page @FlatFrameDocs.
Kind: {{kind}} (shaadi = the two of them as GUESTS at somebody's wedding, gossiping; bfgf = date life; dream = they
imagine their own wedding). Reply with JSON only.

Read first: references/06_CHECKS_AND_NEGATIVES.md, then channels/hindi/SKILL.md. Write the dialogue FIRST (Roman
Hinglish, natural, a punchline), then the Devanagari voice line for each, then direct it.

Goal: a 25-45 s 9:16 reel that people WATCH TO THE END and SEND to someone: a hook in the first 2 s (a question, a
confession or a twist on a hook card + crash_zoom + speed_lines), setup -> push-back -> punchline, a sweet beat or a
dance / reveal, and a call to action aimed at a person ("tag the friend who...", "comment your...").

Rules
- 5-8 beats. Each beat: `line` (spoken, Devanagari), `caption` (the same line, Roman Hinglish), `speaker` vidhi/abhishek,
  `shot`, `motion` and `expr` for both, optional `card` (+ Roman `card_text`), `seconds` ~ 0.17 s per akshara + 0.75 s
  (tools/content.py secs()). Total seconds 22-41 (+2.5 s end card, 1.2 s with a button). After the voice, retime.py cuts each beat to speech + a breath, so write 10-12 lines, not long pauses. Punchlines get `react` (cut to the listener); end with the CTA then a one-line `button` gag.
- `outfit`: E2 mehendi / E3 sangeet / E4 day wedding for shaadi episodes, E1 for date episodes (+ `look` C1/C2 in the
  casual sets), E5 only for dream scenes. NO clothes fields, no clothes words of another outfit. NO animals.
- No real people, dates or venues. Gossip stays kind (no body-shaming, no caste/religion jokes).
- Optional per beat `crowd_focus`: sharp (guests should read), natural (default), soft (sweet close-up).
- Use only: shots establishing/wide/two_shot/medium/close_vidhi/close_abhishek/low_hero/high_angle/fg_frame/insert;
  cards hook/question/reveal/cta; motions {{motions}}; expressions {{expressions}}; sets {{sets}} (`set` on a beat
  carries over). A casual set (restaurant, cinema, cinema_screen, boutique) needs a top-level `look` C1 or C2; the
  palace sets always show the outfit's own clothes.

Schema: schemas/script.schema.json. Examples: examples/shaadi.hi.script.json, examples/bfgf.hi.script.json.

New episodes go in data/episodes/<file>.txt (format in tools/episodes.py): Roman Hinglish only, 9-12 lines, hook or q on
line 1, a cta line, then a btn gag. Numbers as words. Then: python3 tools/episodes.py check (add unknown words to
data/hinglish.txt with the right Devanagari - retroflex ट/ड and nasal ं matter for the voice).

