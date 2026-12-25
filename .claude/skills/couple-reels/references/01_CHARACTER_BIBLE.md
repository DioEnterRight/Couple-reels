# Character bible — Abhishek & Vidhi (identity lock)

Abhishek and Vidhi are a FICTIONAL couple (girlfriend/boyfriend) drawn as Indian 2D cartoon characters (~6 heads tall, copied from the owner's sheet, cut-out rigs) for @FlatFrameDocs.
They are not based on any real person.

## The lock
- **One design, forever.** Face, skin, eye colour, body shape and proportions are drawn ONCE in
  `assets/characters/<who>/base/` and measured ONCE in `joints.json`. Every look reuses them untouched.
- **Clothes, jewellery and hairstyle change per look**, in `outfits/<outfit>/` (02_WARDROBE_LOCK.md). A look's
  `hair_front.png` / `hair_back.png` override `base/` hair for that look only - never borrowed by another look.
- **No generative faces in the pipeline.** AI image tools may help sketch the first design sheet; after that the
  drawn layers are the truth. Video AI that "re-imagines" a face each shot is exactly what causes face drift.
- **Never mirror the art.** Mirroring flips a side parting, a hair clip, a dupatta drape. Motions are mirrored instead
  (`motions.mirror_pose`). The only art flip is the brief edge-on moment of a twirl.

## Who they are (data/characters.json -> identity)
| field | Vidhi | Abhishek |
|---|---|---|
| look | glossy chin-length bob with bangs, big light-brown eyes, rosy cheeks, small gold hoops | short textured quiff, rounded rectangular glasses, clean-shaven, fabric-strap watch |
| skin / hair | #EDBD9C (shadow #D09D7E) / #2A1B16 | #C99070 (shadow #AA7457) / #16110F |
| hair per look | bob (base and most looks, with that look's clip / bow / headband / flower / hat); C2 soft bun; E3 retro bouffant; E4 low bun with gajra; E5 bridal bun | quiff (base and most looks); V1 + E5 neat side part; E3 pompadour; E4 safa; X1 Santa hat; W1 beanie |
| personality | sharp, teasing, the planner, wins every argument | chill, goofy, always hungry, secretly romantic |
| body | ~6 heads, 1.62 m, slim, natural proportions | ~6 heads, 1.78 m, broader shoulders, bigger hands |

## Proportions that work for these cards
Current style (the owner's character sheet, 26 Dec 2026): Indian 2D cartoon, ~6 heads tall, copied from the owner's sheet, drawn by `art/toon/` (kit.py, heads.py,
wear.py, abhishek.py, vidhi.py, crowd.py). The old chibi art stays in `art/chibi/` for reference only (crowd.py reuses its guest lists).

Stylised but human: 6-6.5 heads tall, eyes at mid-head, hands ~0.75 face height. Keep both characters in the SAME
style and line weight. Draw the A-pose (arms ~30° below horizontal, feet hip-width) - every motion is measured from it.

## Placement in every video
Abhishek stands on the viewer's left, Vidhi on the viewer's right, 0.84 m apart, 4.2 m
from the camera. `make_plan.py` owns this; scripts never place characters.
