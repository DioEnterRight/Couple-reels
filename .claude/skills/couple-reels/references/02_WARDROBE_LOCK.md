# Wardrobe lock — 5 dressed-up looks + 2 casual looks per character

Source of truth: `data/looks.json` (`outfits.<who>.locked`). Art: `assets/characters/<who>/outfits/<outfit>/`.
These are wardrobe presets, not events: no dates, no venue.

| id | look | used for | Vidhi (locked) | Abhishek (locked) |
|---|---|---|---|---|
| E1 | Game Day | sporty date episodes | dusty-lilac tracksuit co-ord, white sneakers · bob + lilac headband | navy tracksuit co-ord, sneakers |
| E2 | Mehendi Day | guests at a mehendi | mint lehenga + rainbow gota, fuchsia floral blouse, tassel dupatta · bob + flower clip | pastel pink floral suit, white shirt |
| E3 | Sangeet Night | guests at a sangeet | champagne-gold sequined lehenga, black sequinned blouse · retro bouffant | champagne retro suit, black trousers |
| E4 | Day Wedding | guests at a day wedding | soft pastel powder-blue flowing lehenga, silver · low bun | powder-blue bandhgala + safa |
| E5 | Dream Wedding | ONLY dream scenes (their imagined wedding) | crimson bridal saree, gold zari · bridal bun | classic black tuxedo |

## How the lock is enforced
1. A script has no clothes field. `validate.py script` fails on any `outfit/costume/clothes/wardrobe/dress` key.
2. A line naming clothes of another look fails ("saree" in an E3 script while E3 is the lehenga).
3. `make_plan.py` builds the rig path from `outfit` only: `assets/characters/<who>/build/<outfit>/rig.json`.
4. `validate.py plan` fails if a rig, crowd card or wardrobe text belongs to another look.
5. `prep_assets.py` takes identity layers ONLY from `base/` and clothes ONLY from that look's folder
   (an outfit may override `hand_l/hand_r` for bangles or mehendi and `hair_front/hair_back` for that look's
   hairstyle - nothing else crosses).

## Changing an outfit choice
Edit `locked` (must be one of `options`) and set `confirmed: true` BEFORE drawing that folder. Never keep two
versions of one look's outfit in the repo.

## Crowd wardrobe follows the look
`crowd_wardrobe` in looks.json: sporty (E1), global prints and pastels (E2), retro glam (E3), soft pastels with
safas (E4), black-tie grandeur (E5). Casual guests in the date sets: `assets/crowd/C`. Crowd cards never copy the couple's outfits.

## Casual looks (date sets only) — `data/sets.json` → `looks`
| look | Vidhi | Abhishek |
|---|---|---|
| C1 | white crop top, high-waist blue jeans, white canvas sneakers, bob with a pink clip, gold hoops | sky-blue oxford shirt (sleeves to the elbow), beige chinos, white canvas sneakers |
| C2 | coral sweetheart-neck top, white wide-leg trousers, nude vegan flats, sleek bob | rust-maroon half-sleeve casual shirt (untucked), dark denim, tan vegan-suede loafers |
| C3 | mustard tee, blue denim midi skirt, white sneakers, high ponytail | denim shirt (sleeves rolled), black jeans, white sneakers |
| C4 | terracotta floral kurti, ivory wide-leg pants, gold juttis, jhumkas | olive cotton kurta over blue jeans, tan juttis |
| C5 | emerald sweetheart top, black wide-leg trousers, black block heels, gold chain | black full-sleeve shirt, grey trousers, black loafers |
| C6 | cream knit sweater, maroon pleated midi skirt, white sneakers, maroon headband | grey knit sweater, dark jeans, white sneakers |
| C7 | lilac floral midi dress, white sneakers, lilac bow | mint-green tee, off-white trousers, white sneakers |
C3-C7 were added on 12 Dec 2026 (owner: "add new outfits"); from 14 Dec the date-life reels rotate all seven
(content.CASUAL_LOOKS). A script sets `"look": "C1"` ... `"C7"` at the top level; the look is worn ONLY in the casual sets (restaurant,
cinema, cinema_screen, boutique). The moment a beat moves to a palace set, the script's `outfit` comes back
(the outfit follows the set; make_plan.py + validate.py check every shot). Drawn by `art/toon/vidhi.py C1 ... C7` and
`art/toon/abhishek.py C1 ... C7`. No leather (canvas, vegan suede).
