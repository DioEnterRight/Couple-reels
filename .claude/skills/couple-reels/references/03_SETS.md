# The sets — a storybook wedding palace + date spots, in 3D, in the characters' own style

No photos. Every background is drawn by code in the SAME chibi style as Abhishek and Vidhi (warm dark-brown outline,
flat colours, one shade tone, cute rounded shapes) and rendered by a real 3D camera (`tools/stage3d.py`):

- **planes** — textured flat surfaces placed in 3D: floors, back walls, side walls, ceilings, the far sky. Each is
  drawn with an exact perspective warp, so dolly / truck / crane / orbit moves show true parallax.
- **sprites** — cut-out props that stand on the floor or hang from the ceiling and face the camera: lamps, urns,
  floral hoops, chandeliers, tables, cinema seat rows, mannequins. Guests and the couple are sprites too.
- **glows** — warm light points (lanterns, candles, the havan, the projector), added with bloom.
- **depth of field** — a depth map is built with the planes; everything blurs by its distance from the focus.

Build everything: `python3 art/sets/build_sets.py` (`--rebuild` redraws existing textures). Output:
`assets/sets/<set>/<variant>.json` + `assets/sets/tex/*.png` (surfaces) + `assets/sets/props/*.png` (props).
Code: `art/sets/setkit.py` (style kit, metres), `palace.py` (palace surfaces), `props.py`, `casual.py`.

## Palace sets (dressed-up outfits only; the couple are wedding guests here) — `data/sets.json` → `look_sets`
| set | variants | what is in it |
|---|---|---|
| palace_lawn | E1 night (games: scoreboard, trophy table, balloon arch, cones), E2 day (flag bunting, world food carts, globe, parasols), E4 day (petal runner, floral arches, urns) | lawn, pastel drape canopies, floral hoops, lanterns, the palace facade, sky |
| palace_courtyard | E1 night (balloon arch, bunting), E5 night (diyas) | sandstone courtyard, two fountains, lamps, topiaries, the palace close up |
| palace_gate | E2 day, E4 day | the rose-and-marigold gateway, see-through arch to the inner court, carpet runner, urns |
| corridor | E3 night | the arched colonnade in deep perspective, garlands, lamps, RETRO NIGHT sign |
| banquet_hall | E3 night (retro: light-up dance floor, gold curtains, disco ball, marquee), E5 night (floral wall, throne sofa) | ivory hall, jaali windows, mirrors, chandeliers, round tables, marble floor with reflections |
| varmala_stage | E4 day | floral wall, flower pillars, stage floor with petals |
| mandap | E5 night | four flower pillars, white drapes, havan kund (fire glow), rangoli, diyas, the lit palace |

## Casual sets (casual looks C1 / C2 only) — `casual_sets`
| set | what is in it | the couple |
|---|---|---|
| restaurant | brick + city-night windows, booths, candle tables, pendant lamps, "date night" neon, chalkboard menu | seated in a booth behind their table (legs hidden) |
| cinema | stadium seating, red seats, popcorn, sconces, projector glow, screen light flicker | seated in a row (the row in front hides the legs) |
| cinema_screen | the reverse shot: the screen shows "NOW SHOWING · ABHISHEK & VIDHI · A LOVE STORY · @FLATFRAMEDOCS" | not in shot |
| boutique | blush walls, gold arches, mannequins in lehengas, racks, mirror, pouf, shopping bags | standing |

Casual looks (`looks`): C1 = Vidhi white crop top + high-waist jeans + sneakers, open hair with clip / Abhishek sky-blue
oxford shirt + beige chinos + sneakers. C2 = Vidhi peach sweetheart-neck top + white wide-leg trousers + flats, soft
bun / Abhishek rust-maroon half-sleeve shirt + dark denim + vegan-suede loafers. Casual guests: `assets/crowd/C/`.
**The outfit always follows the set**: casual set → casual look, palace set → the script's `outfit`. A dream episode
may cut from a date set into the mandap (E5 dream look, trans `spin`).

## Inserts (shot `insert`)
Close details per set (`inserts`): scoreboard, trophy, globe, food cart, floral arch, fountain, diya, gate, disco ball,
marquee, throne, flowers, havan, table, menu, popcorn, screen, mannequins, bags.

## Adding a set
Draw its surfaces/props in `art/sets/` (metres, the kit's outline + palette), add a `Set(...)` builder in
`build_sets.py`, list it in `data/sets.json` (look_sets or casual_sets + inserts), run the builder, look at a still:
`python3 .claude/skills/couple-reels/tools/stage3d.py assets/sets/<set>/<variant>.json out.png`.
No animals, no animal motifs, no real brands or logos.

Venue facts (public): see `data/sets.json` → `venue_facts`.

## Valentine's Week sets (7-14 Feb; casual sets, variant V, looks V1 / V2) - `art/sets/valentine.py`
| set | time | what is in it | inserts |
|---|---|---|---|
| rose_garden | day | rose hedges, stone path with petals, a heart-of-roses photo frame behind the couple, white bench, "GULAB" rose cart, heart balloons, lamp posts, gazebo far back | heart_frame, bench, cart, roses |
| rooftop | night | invented city skyline, glass railing, fairy-light strings on poles, candles, lanterns, a rose-petal heart round the couple, cake table, cushions, balloons, "you + me" neon | cake, city, petals, candles, lights |
| gift_shop | day | blush walls, shelves of plush teddies + heart chocolate boxes + gift boxes, rose buckets, card rack, chocolate tower, a giant pink teddy, heart garlands | giant_teddy, roses, chocolates, shelves |
| valentine_cafe | night, seated | the restaurant dressed for the week: red booth, hearts on the windows, heart garlands, balloons, neon, rose buckets | table, neon |

Hand props (`data/props.json`, `assets/sets/props/hand/`): rose, rose_yellow, bouquet, ring_box, choco_box, choco_bar,
teddy, teddy_big (hugged at the chest), heart_balloon, gift_box, letter, hug_card, phone, promise_jar. They sit in the
inner hand (his left, her right); idle / talk become hold / hold_talk while the hands are full, `give` becomes offer.
