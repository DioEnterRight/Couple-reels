# shorts-bot analysis (DioEnterRight/shorts-bot, read-only, 2026-12-03 main)

Nothing in shorts-bot was changed. This repo is new; it reuses lessons, not code.

## Architecture
- **Cloud bot on GitHub Actions** (`.github/workflows/make-video.yml` hourly, `post-video.yml` every 30 min,
  `render-chunks.yml` render farm, `ticker.yml` stand-in timer). Python orchestrates (`pipeline/`): `ideas.py` →
  `brain.py` (Claude idea + script) → `voice.py` (edge-tts / Gemini / Kokoro + word timings) → `studio.py`
  (director plan, gates, autofix, repair rounds, judge, final render, mix) → `qc.py` → `publish.py` (YouTube + Instagram).
- **Head skill** `.claude/skills/animated-shorts-kit/`: `SKILL.md`, `references/00-13` (master rulebook, story formula,
  camera grammar, shape guide, plan format, judge, mistakes list M01-M55+), `library/` (characters, places, props),
  `code/` (Three.js + @react-three/fiber + Remotion engine: rig, places, camera solver, look/ink pass, gates, render).
- **Director = model writes a JSON shot plan; code compiles it** (`code/src/engine/tools/plan.py`), gates check every
  frame (faces cut, people in walls…), a free vision model judges contact sheets, the better version ships.
- `toon2d/` = emergency flat 2D engine so a video always ships. `tools/blender_spike.py` = a measured experiment with
  PNG character cards on planes in headless Blender (the direction this repo takes).
- Output: 1080x1920, 30 fps (`code/src/Root.tsx`), 45-65 s+, -14 LUFS, Cons & Coins branding.

## How characters are built in the Hindi and English skills
- `channels/hindi/` and `channels/english/` are production packs (packets for models, validators, timeline, captions,
  voice, music, mix, references R1-R5 / EN1-EN5). They share ONE engine and ONE character design.
- Characters are **not image assets**. Every body part is drawn by code into a Canvas2D texture
  (`code/src/engine/chars/card/parts.ts`) and mounted on camera-facing planes posed by a 3D skeleton (`rig3d.tsx`,
  `CardChar.tsx`). The design: white ball head, dot eyes, stick limbs, costume = identity.
- The cast is data: 94 ids in `charparts.ts` (`LOOKS` + `Who`), tables in `library/characters/CHARACTERS.md`
  (56 English period cast, 38 Hindi Indian cast), never mixed across languages. Looks = outfit family (suit, kurta,
  saree…), hat, colours, glasses, moustache, scale. A plan's `costumes` changes clothes without a new id.
- Casting is exact, not guessed: `roles.json` maps narration words ("chaiwala", "three robbers") to ids;
  `pipeline/casting.py` enforces it. Hindi cast is also drawn by `channels/hindi/tools/cast.py` from `profiles.json`.
- Acting is code-owned: 52 actions (`Act3`), 30 expressions (`Expr3`), lip-sync from Preston Blair letters
  (`pipeline/visemes.py`), one held pose per beat with at most one change; one procedural `dance` loop.

## Why it cannot make Abhishek & Vidhi as is
| need | shorts-bot | this repo |
|---|---|---|
| two specific real people, 100 % same face | generic procedural faces | drawn image layers, identity lock |
| realistic palace | stylised toon world + ink pass, KayKit props | photo plate + matched camera + Cycles shadows |
| full-body dancing | one-pose-per-beat rule, one dance loop | 27 beat-locked motions + dances from phone video |
| 5 events × fixed outfits | costumes per story | wardrobe lock by event_id |
| no animals | street kit has a horse card | banned list + checks |
| 25-45 s, invites | 45-65 s+ story explainers | 25-45 s event invites |
| licence | proprietary, all rights reserved (owner: you) | new code, your choice of licence |

## Lessons carried over
Hindi voice lines in Devanagari only (TTS spelled Latin letter by letter) · models never write timestamps or event
facts · validate every model reply with code · a mistakes list read first · one character design for every video ·
safe zone and no text on faces · music ducked under the voice at -14 LUFS · approve a cheap preview before the
expensive render · keep a fallback so a video always ships (here: the animatic).
