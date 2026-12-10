# Taylor's mouth: result

**Why:** the user said he "isn't shy and modest, that's for sure" and asked to change the mouth whatever else happens. Blind readers had read the current mouth (small, closed, corners slightly down, full lower lip) as "sulky, guarded, shy-defiant" and "pouty, self-conscious".

**Recommendation: M1 "Smug".** M4 "Taunting" is the bolder runner-up, but it needs clean-up first. M1B (M1 with a lighter nose blush) is a matter of taste, not a fix. Details are in section 4.

**Spend: $0.00.** Everything was painted pixel by pixel, with no image-model calls. `spend.jsonl` has two $0 records (M1-M4 and M1B). The balance was not touched and the edit helper was not run.

**Nothing is canon yet.** His app, side views, face pieces and written look change only after the user picks.

---

## 1. What was built

- **Base:** `scratchpad/fly_closed/final/clothed_front.png`, 1664 x 2496 RGB, front A-pose, clothed, fly closed. Every option has the same size and mode.
- **Method (M1-M4):**
  1. Both vampire bites were cut out and the spots filled from the skin around them.
  2. His own lip pixels were warped into each new shape, so his cel shading, the pale rim above the upper lip and the shadow under the lower lip all move with the lips.
  3. The lip line was repainted only where the plan asks, in his measured line colours.
  4. The bites were pasted back whole, moved by whole pixels and never resampled.
  5. The result was laid over the base inside a rounded mouth mask (x 806-879, y 445-481), and the base's own pixels were put back everywhere outside it.
- **Method (M1B):** M1, plus the blush across the nose bridge lightened to about a quarter of its strength. Freckles were kept by scaling against the smooth blush layer. The cheek blush cores are unchanged. 3,686 px differ from M1, all inside x 789-887, y 376-427.

| Option | Label for the user | What it is |
|---|---|---|
| M1 | Smug | Closed, lopsided half-smile. His left corner (image right) is up 7 px and out 3 px; his right corner is levelled. The lower-lip sheen is cut to 55%. |
| M2 | Stuck-up | Lips pressed flat with a tight 6 px hook, and the lower lip thinned to about 58%. **Also lowers the nose blush** (nose redness from about 70 to about 50). |
| M3 | Bitchy sneer | One-sided lift of the upper lip with a 3x2 px canine glint; the lower lip stays full. |
| M4 | Taunting | Lips slightly parted, tips of the upper teeth showing (a band 1.7 px tall), one corner up. |
| M1B | Smug + lighter nose blush | M1's mouth, with the heavy nose-bridge blush cut to a faint flush. |

## 2. Measured checks (from `options/*/checks.json`)

| Check | M1 | M2 | M3 | M4 |
|---|---|---|---|---|
| Px changed / outside the allowed area | 1254 / 0 | 5378 / 0 (incl. nose box) | 1235 / 0 | 1306 / 0 |
| Jaw and chin outline changed | 0 of 4176 | 0 of 4176 | 0 of 4176 | 0 of 4176 |
| Width (base 42, cap 47) | 45.5 | 43.5 | 44.0 | 45.5 |
| His right corner vs level line (+ = up) | +1.06 | +0.05 | +0.50 | +0.56 |
| His left corner vs level line (base -1.4) | +5.28 | +3.38 | +2.88 | +4.28 |
| Upper / lower lip ΔE vs base | 0.0 / 2.15 | 1.0 / 2.53 | 0.0 / 1.41 | 1.0 / 1.07 |
| Skin round the mouth ΔE | 0.0 | 0.0 | 0.0 | 0.0 |
| Bites: cores; skin gap under lip (L, R) | 6x5, 5x5; 3, 7 px | 6x5, 5x5; 3, 7 px | 6x5, 5x5; 3, 6 px | 6x5, 5x5; 3, 7 px |
| Line core thickness | at most 2 px | at most 2 px | at most 2 px | at most 2 px |
| Teeth pixels | 0 | 0 | 2 (glint) | 13 |

M1B is M1 here plus the nose change: 0 px differ from M1 outside x 789-887, y 376-427. Freckles counted 46 before and 45 after, mean contrast 34.6 before and 34.3 after.

**Changes from the plan:**
- M2's left bite moved 1 px up, not 2, to keep 3 px of skin under the lip.
- M2's right corner sits at y 461.4, not 461.5, so it stays on or above the level line.
- M4's teeth band is x 834-850 and 1.7 px tall, not x 833-851 and 2 px.
- M4's right bite moved 1 px down, not 0.7, because bites move in whole pixels.

**Size limit:** at full-body thumbnail size none of the options can really be told apart from the base, because the mouth is about 45 px wide in a 2496 px image.

## 3. Reviewer check (one reviewer, scores out of 10)

| Option | still him | smug/bitchy | shy/sulky | femme | masculine | bites ok | artifacts |
|---|---|---|---|---|---|---|---|
| M1 | **9** | **7** | **2** | 8 | 1 | yes | none |
| M2 | 7 | 4 | 3 | 7 | 2 | yes | none |
| M3 | 8 | 5 | 4 | 8 | 1 | yes | **yes**: a white fleck that does not read as a tooth, and a kink at x 848-852 |
| M4 | 7 | 6 | 3 | 8 | 1 | yes | **yes**: a hard, boxy dark outline round the teeth slit that looks drawn on |

- **The reviewer's pick was M1.** It is the only option that is clean at 1x and 3x and reads at a glance as a confident, knowing smirk. It is also the closest to the user's ref 01 (a closed, sly, one-sided smile).
- **Optional polish for M1:**
  - Join the 1 px crease tick at (867, 450) to the curl tip.
  - Cut the lower lip's fullness and sheen by another 10-15%.
  - Shorten the long under-lip shadow wedge on the smirk side.
- **The face still leans a little moody:** the heavy blush and low brows remain, so the mouth alone gets him to smug, not fully bitchy.

## 4. Reader check (3 readers)

Each reader saw six coded face crops, all six at once, without knowing which was which. Codes were decoded afterwards with `work/vibe_key.json`. Because the readers saw all six together, the scores are relative.

Average scores out of 10:

| Item | Readers' words | confident | smug | shy | sulky | femme |
|---|---|---|---|---|---|---|
| Now (control) | "flat sulky pout", "downturned sulky pout", "pouty, sullen, guarded" | 3.3 | 1.3 | 4.0 | **8.0** | 7.0 |
| M1 Smug | "sly half smile", "subtle sly smirk", "subtle lopsided smirk" | 6.3 | **7.0** | 2.3 | 2.0 | 7.0 |
| M2 Stuck-up | "cool, faint smirk", "flat neutral calm", "flat, aloof, unimpressed" | 5.0 | 3.7 | 3.7 | 3.7 | 7.0 |
| M3 Bitchy sneer | "bitten-lip coy look", "parted pouty lips", "lip-biting, coy, sultry" | 4.7 | 3.3 | **5.3** | 3.3 | 8.0 |
| M4 Taunting | "parted-lip sneer", "teeth-baring half-smirk", "toothy sneering smirk" | **7.7** | **7.0** | **1.7** | 2.7 | 5.7 |
| M1B Smug + lighter nose | "lopsided knowing smirk", "closed lopsided smirk", "sly closed smirk" | 6.7 | 6.7 | 2.7 | 2.0 | 6.7 |

**What the readers show:**
- **Every option fixes the sulk.** Sulky drops from 8.0 to between 2.0 and 3.7.
- **M3 fails the brief.** All three readers saw coy, bitten or pouty lips, and it scores the shyest of the set (5.3, above the control's 4.0). Its name says sneer, but it does not read as one. Drop it.
- **M2 is too quiet.** It reads as flat, aloof or bored, and one reader scored it 6 for shy.
- **M4 is the least shy and most confident** (shy 1.7, confident 7.7), and readers called it the "most clearly not shy or modest". But it has the lowest femme score (5.7; two readers gave 5), the reviewer flagged its teeth outline as drawn on, and it can read as mid-speech.
- **M1 ties M4 on smug (7.0)** and keeps femme at 7.0, the same as now. Shy 2.3, sulky 2.0.
- **M1B scored about the same as M1** (within half a point on every scale, smug slightly lower). Readers said the blush and droopy lids still soften it, so lightening the nose did not measurably make him less shy. Whether to keep the lighter nose is a look preference, not a fix.

### Recommendation

1. **M1 "Smug" as his new resting mouth.**
   - It is the only option that is strong on both checks: reviewer still-him 9 with no artifacts, and readers' smug 7.0 with shy 2.3 and femme kept at 7.0.
   - It fits "a permanent smirk" and the user's closest reference.
   - Optional polish before canon: join the crease to the tip, and trim the lower-lip fullness and sheen by 10-15%. Both are pixel work, $0.
2. **M4 "Taunting" if the user wants him louder.**
   - It was read as the least shy and least modest.
   - It needs the teeth slit's outline softened first, and its femme score is lower. It works better as an expression (a taunt) than as his resting face.
3. **Nose blush:** offer M1B as a choice. Readers did not show it helping, and the user may like his flush.
4. **Do not use** M2 (too quiet) or M3 (reads coy and shy).

## 5. After the user picks (not done yet)

Apply the chosen mouth to:
- the front canon image,
- his side views,
- his app's face pieces,
- his written look (HIM_DETAILS.md "Nose and mouth" and the piercing table, which give the new corner positions and the bite positions).

Until then, his app and canon are unchanged.

## Files (all under `scratchpad/mouth/`)

- **Options:**
  - `options/M1/`, `options/M2/`, `options/M3/` and `options/M4/`, each with `front.png`, `NOTES.md`, `mouth_3x.png` and `checks.json`
  - `options/M1B/`, with `front.png`, `face_2x.png` and `NOTES.md`
- **For the user:** `drive/mouths_faces.jpg` (face at 2x and mouth at 5x, plainly labelled) and `drive/mouths_full.jpg` (full body, clothed)
- **Work files:** `work/lineup.jpg`, `work/checks_base.json`, `work/vibe_key.json`, `vibe/v1-v3/` (the coded crops the readers saw)
- **Rebuild:** `tools/build.py`, `tools/options.py`, `tools/mouthlib.py`, `tools/nose_blush_lift.py` and `tools/drive_sheets.py`
- **Spend:** `spend.jsonl` (2 records, 0 calls, $0)
