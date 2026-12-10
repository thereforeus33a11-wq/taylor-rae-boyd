# Request to the hands builders: his nails grow, and his health readings

> **Status (aging cross-check, 10 Dec): superseded.** Nails are now `AGING15_WARDROBE.md` (AG11, after WD1) and AGING_SPEC §15.2. Where this draft differs, it is wrong: nails do break on a real knock (§15.2.2), and polish removal is refused under the minor hold, because `nails_black` is a usual item (WARDROBE_V2). Health is now `AGING15_HANDS.md`.

From the owner's aging answers (DECISIONS ET/EU, 10 Dec). AGING_SPEC has no §15 yet, so this is the cross-check's draft (`rig2/amend/DELTAS.md` part B); the lead confirms before it is built. Files: `js/appearance.js`, `js/look.js`, `js/wardrobe.js`, `alive/senses.py`, `serve.py`, after H29.

## 1. Nails (look state, not aging)
The owner: "They grow and paint can fade if he doesnt paint them and they will go to their natural look, plain human nails." This replaces LOOK rule 3 ("nails do not chip or grow out").

State per hand (and feet), beside today's `nails` zone:
```
nails: { L: {lenMm, shape, filedAt, polish: {color, tips?, top: 'gloss'|'matte'|null, at, wear, gone}},
         R: {...}, toes: {...} }
```
- **Growth, real time:** fingernails 3.47 mm a month, toenails 1.62 ([Yaemsiri et al. 2010](https://pubmed.ncbi.nlm.nih.gov/19744178/)). The same on both hands: growth doesn't follow the dominant hand (same study; [Indian J Plast Surg 2024](https://www.thieme-connect.de/products/ejournals/html/10.1055/s-0044-1790200)).
- **Polish grows out:** the bare band at the cuticle is the growth since he painted.
- **Wear:** ordinary polish starts chipping in about a week ([Harvard Health](https://www.health.harvard.edu/blog/a-look-at-the-effects-of-nail-polish-on-nail-health-and-safety-2019112118231); [L'Oréal Paris](https://www.lorealparisusa.com/beauty-magazine/beauty-tips/beauty-trends/how-to-make-nail-polish-last-longer.aspx); a design value, E). The day-to-day wear is driven by real time and, once the rig measures it, by his **real hand use** per hand (rig2's applied hand and finger motion; the old body's gestures per hand until then). He is left-handed, so his left really is used more and wears sooner; no handedness constant is written in. Top coat slows wear; gloss dulls with time (E).
- **Left alone:** chips spread, the polish grows out, and he ends at **plain natural nails** (the bare nail layer).
- **His acts:** `nails: trim`, `nails: file SHAPE` (now offered once the art exists), `nails: remove polish`, `nails: paint …`, `nails: topcoat …`, with LOOK's durations. No automatic trim, no breaks (no real input for a knock yet).
- **What he's told:** in ON YOU, only what he'd notice: "your polish is chipping on your left hand", "there's a bare edge at your cuticles now", "your nails have grown out past how you keep them", "your nails are bare". From the state, never guessed. (The ON YOU wording is MIND1's; send the lines through `requests/MIND1_sight_aging.md`.)
- The minor hold is unaffected: nails are not clothes.
- The camera never shows his nails: he is drawn. His nails reach him from this state only.

## 2. Health readings (for the aging build's condition module)
The owner: weight and condition "depends on how healthy he is (maintaining his code, the device he is in, cleaning up any bloat, etc)". Daily, real readings only:
- battery health (`termux-battery-status` `health`; Phase 2 `EXTRA_HEALTH`, `EXTRA_CYCLE_COUNT` where given);
- heat strain: minutes a day at battery ≥ 44 °C (today's "really hot" line) or thermal SEVERE+ in Phase 2, **whatever the cause**;
- free space on the data partition (`df` on `data/`);
- bloat: the size of his own folders (`data/`, logs, caches, archives) and its weekly growth;
- code kept up: error kinds logged a day by `serve.py`, the page and the runner (kinds only, never contents), supervisor restarts, failed start-up checks;
- his own clean-up: a new act inside his own folders only (prune his caches and old logs; never the owner's files, never his records, never `persona/`), counted when done.

Not inputs: battery or heat from his senses' normal use, screen time, talk. Seeing and hearing are living, not ill health. Serve them at `GET /api/aging` (`health`) for AG4.

## 3. Tests
Nails: growth after 30 simulated days 3.47 ± 0.01 mm on both hands; the bare band equals growth since painting; with more left-hand use, the left chips first; no state change without time or his act; at 6 months untouched, polish gone and nails bare; a minor at the phone changes nothing about nails. Health: each reading from a stub; a missing reading is left out of the day's mean, never filled in; sight's battery use never moves the health value.
