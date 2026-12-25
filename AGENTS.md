# couple-reels
Hinglish couple reels of Abhishek & Vidhi (fictional) for @FlatFrameDocs: Indian 2D cartoon characters (~6 heads tall, copied from the owner's sheet, cut-out rigs) in 3D drawn sets (date
spots + a storybook wedding palace where they are guests). The head skill is `.claude/skills/couple-reels/SKILL.md`;
read `references/06_CHECKS_AND_NEGATIVES.md` first.
- Never change identity layers (`assets/characters/*/base/`, `joints.json`) unless the owner asks; never mix outfits.
- No animals anywhere. Hindi/Hinglish only (Devanagari voice lines, Roman-Hinglish subtitles). Page + hashtags: `data/brand.json` (5 hashtags a post, never more; 2 fit the reel + viral ones).
- No real people, dates or venues: the couple and every place are fictional.
- Tests: `python3 .claude/skills/couple-reels/tests/test_skill.py`. Never touch DioEnterRight/shorts-bot.
