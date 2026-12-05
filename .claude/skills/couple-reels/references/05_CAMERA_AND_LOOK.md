# Camera, light and the look — direct it like a film

The camera is a real 3D camera moving through the chibi-style sets (`tools/stage3d.py`, `tools/camera.py`). The
couple and the guests are cut-outs that face the camera; floors, walls and the palace are true perspective planes,
so every move shows parallax: near props slide past, the palace drifts slowly behind.

## Framings (`shot`) — `camera.FRAMES`
| shot | where the camera is | use it for |
|---|---|---|
| establishing | 11 m back, 3.4 m high, 20 mm | "welcome to...", openers, the set before the people |
| wide | 6.8 m, 20 mm | big dance moments, venue card, end card |
| two_shot | 3.5 m, chibi eye level, 26 mm | the default: both, head to toe |
| medium | 2.6 m, 35 mm (seated: 3.1 m / 26 mm) | dialogue between them, dress-code card |
| close_vidhi / close_abhishek | 2.3 m, 55 mm (seated 50 mm) | one-person lines, reactions, punchlines |
| low_hero | 0.32 m high looking up, 22 mm | hooks, swagger, reveals ("power shot") |
| high_angle | 3.4 m high looking down, 24 mm | playful, "drone", dance formations |
| fg_frame | shooting through out-of-focus foreground props, 30 mm | cinematic depth, POV, "spying" |
| insert | close on a set detail (`insert`: popcorn, scoreboard, mannequins, screen...) | cutaways, jokes, product beats |
`side` (deg, -40..40) puts the camera off-axis for a 3/4 angle. Seated sets (restaurant, cinema) use their own
over-the-table framings automatically.

## Moves (`move`) and transitions (`trans`)
| move | feel |
|---|---|
| slow_push (default), push_in, pull_out | emotion in / release out |
| crane_up, crane_down, rise | reveals, openers |
| pan_right / pan_left (a truck: the camera slides) | parallax across the set |
| orbit, arc_reveal | dance energy, hero reveal of a look |
| crash_zoom | the hook, a surprise, a punchline |
| dolly_zoom (vertigo) | "wait, WHAT?" moments |
| handheld, dutch | candid / POV, cheeky challenge |
| drift, static | calm, romance / let a dance read |
| rack_focus | focus pulls from the foreground to the couple |
Transitions: cut, whip, flash, zoom, **spin** (the outfit-transition cut from a casual set into the palace), blur.

## Shot grammar used by `content.py`
1. **Hook 0-1.5 s**: low_hero / medium / establishing + crash_zoom or dolly_zoom + `speed_lines` + a hook card.
2. **Story**: medium ↔ close-ups (shot / reverse shot), dutch on the punchline, push_in on the reaction.
3. **Turn**: spin transition into the palace set, arc_reveal (often slow-motion twirl) + sparkle_burst.
4. **Info**: two_shot drift with the date / dress-code card (cards sit in the upper third, faces stay clear).
5. **CTA**: medium pull_out + a finale effect. Then the **button** (one-line gag, two-shot), then the **order pitch**
   (the speaker's close-up - straight to the viewer, pointing at the lens; the order card sits low on screen); 1.2 s wide pull-out after.
6. **Reaction cuts**: a `react` punchline cuts to the listener's close-up ~0.15 s before the last word ends; the listener holds ~1 s.
Never three wides in a row; alternate sides; at least one close-up per story reel.

## Focus and crowd
Depth of field is real (f-stop per framing x crowd focus): **sharp** x2.5 (guests' faces read - group dances,
celebrations), **natural** x1 (default), **soft** x0.25 (emotional close-ups, vows). Guests stand in the set's crowd
zones (never in front of the couple), or sit in the restaurant booths / cinema rows, from `assets/crowd/<outfit>/`
(palace) or `assets/crowd/C/` (casual). No animals anywhere.

## Light and look (`data/look.json`, applied by `fx.py`)
Per outfit on the palace sets, per set on the casual ones: grade, glow (bloom), vignette, light decor in front of the set
(spot beams, chandelier bokeh), ambient particles (petals, sparkles, bokeh, confetti) and one-off cues per beat:
confetti, fireworks, petal_shower, sparkle_burst, light_sweep, hearts, speed_lines. Night sets carry their own lamps
and glows (lanterns, candles, havan, projector); the cinema flickers with screen light.

## Speed
~1.3 s per 1080x1920 frame on one core (3D stage + depth of field + characters), plus the fx pass. A 30 s reel ≈
12-15 min on 2 cores; the Hindi version re-draws only the frames where the talking mouths differ.
