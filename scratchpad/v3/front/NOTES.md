# Front view v3a, review fixes (v3b pass)

Final: `front_v3a.png` (md5 e7842d83...) = `3_chest.png`. Previous versions are kept as `*_prefix.png`
(`front_v3a_prefix.png`, `1_level_prefix.png`, `2_pierce_prefix.png`, `3_chest_prefix.png`, `3_chest_alt_prefix.png`,
and the sheets). The sheets `face_2x.png`, `chest_2x.png`, `full_thumb.png` show base (left) against new (right).

Re-run, all byte-identical (checked):
1. `python3 v3/tools/level_B.py fly_closed/final/clothed_front.png v3/front/1_level.png`
2. `python3 v3/tools/pierce_front.py --make-pos fly_closed/final/clothed_front.png v3/front/1_level.png v3/front/pierce_pos.json --work v3/front/pierce_work`
3. `python3 v3/tools/pierce_front.py v3/front/1_level.png v3/front/pierce_pos.json v3/front/2_pierce.png --check-cfg v3/front/pierce_check_cfg.json`
4. `python3 v3/tools/chest_front.py v3/front/2_pierce.png v3/front/3_chest.png` (default strength "cel")

**Chest (must-fix).** The old "clear" pass was one soft haze behind the print. Now (`chest_front.py`, strength "cel"):
- each pec has its own cel light shape: soft top, a defined lower edge 9 rows above the pec border (the border is
  level at the breastbone, y ~776, and rises to ~730 at the armpits), carried out to the armpit seams. Light is
  +24 luma on his right pec (image-left, key light) and +19.5 on his left, with a cool violet tint like the fabric sheen;
- plain fabric at the breastbone: no light within 14 px of the centre and no shadow within 16 px, so there is no
  cleavage line and no under-curve at the centre;
- a defined turn-under shadow under each pec, thin near the middle and deepest toward the armpits (y ~730-776 at
  the sides), up to 62% darker. The print takes about half of the light and shadow;
- one faint drape fold per side from the lower pec toward the hem. The print bends by at most 2 px over the curve.
Only tee pixels change (0 outside the tee). Checked at 1x, 2x, 0.25x and 0.12x. At 0.25x the two pec planes and their
lower edges read. At 0.12x it reads as a lit upper chest with a darker band under it. No nipple marks.

**Septum (#1).** The detailed ring read gunmetal. Its metal pixels now get a lifting tone curve (the outline and the
skin are untouched) and a ~1 px wider near-white highlight (`pierce_front.py`, SEPTUM_LIFT). Metal median luma:
septum 200 (was 96) against the ear hoops 32-42, so the septum is brighter than the hoops again, as the spec says.

**Background seam by his right ear.** The faint diagonal seam (x ~677-707, y ~417-447) is re-plated from clean
background (`level_B.py` seam_fix, using `replate.py`). Only background pixels near what moved, inside a feathered
box, are touched; thin hair tips are protected. It no longer shows in a contrast stretch.

Changes against the previous final: the ear seam box, the septum box and the tee only.
Piercing checker: every D check passes; A1/A2 fail as before (not about this image).

---

# Front view v3a: level head + straight ahead (reviewed fixes), detailed piercings, front chest swell

Input: `fly_closed/final/clothed_front.png` (md5 f1824978...). It was only read.
Final: `v3/front/front_v3a.png` (md5 c52ebc19...), the same file as `3_chest.png`.
Comparison sheets (before on the left, after on the right):
- `face_2x.png`: the face at 2x
- `chest_2x.png`: the chest at 2x
- `full_thumb.png`: the full body at thumbnail size

Spend: **$0**. The whole job was pixel and vector work. I made no image-model call, so the balance did not change. The entry is logged in `v3/spend.jsonl`.

Stages:

| File | What it is |
|---|---|
| `1_level.png` | Level and straight ahead, with every reviewer fix |
| `2_pierce.png` | Plus detailed piercings |
| `3_chest.png` | Plus the front chest swell, "clear" strength (the pick) |
| `3_chest_alt.png` | Same, "subtle" strength (kept) |

All three tools are deterministic. Re-running each one gives a byte-identical file (checked).

## 1. Level + straight ahead (`1_level.png`), tool `v3/tools/level_B.py`

Command: `python3 v3/tools/level_B.py fly_closed/final/clothed_front.png v3/front/1_level.png`. The reviewed run is kept as `level_B_v1.py`.

The head roll, the feature-cluster shift and the gaze shift are the same as the reviewed method B:
- roll 5.75 deg about (846, 500)
- nose, septum, mouth, bites and chin moved +5 px
- irises moved -2 px

Reviewer fixes, all built into the script so that a re-run includes them:

**Long strand**
- It stays rigid with the head down past the lobe hoop, to original row 440 (new row about 452). The drawn ear front, concha, lobe and hoop are kept as they were, so no ear or lobe refill is needed. This fixes:
  - the smeared ear-front strip (x 958-976)
  - the dark fragments at the lobe (x 957-963)
  - the pale band at x 944-950
- One smooth ease to plumb over 55 rows (new rows 452-507). There is no elbow at the jaw.
- Plumb at x 947.6, which is the natural end of the ease. The reviewers asked for about 948.
- The rows are compressed evenly down to the curl. The temple end moved down with the head and the curl rests on the shoulder.
- The curl is moved **whole**, by +9.9 px. There is no taper, so there is no S-kink and no doubled outline.
- The collarbone line that touches the curl was being picked up as part of the strand. It is now excluded, so it stays on the skin and does not travel with the curl.
- The drawn strand uses a tight mask on the shoulder, so no pale rim travels with the curl.

**Old strand path on the shoulder**
- It is cloned from the skin just left of it, shifted along whichever line crosses there: the shoulder outline (slope 0.45) or the collarbone line (slope -0.17).
- The lines continue, and the freckles and grain are the skin's own.
- There is no flat patch and no pale strip at x 920-947, y 555-563.

**Nape wisps**
- They are stretched by a small head-layer warp so that they meet the moved strand edge.
- Their tips end in drawn points. They no longer fade or smear.

**Fringe tip at the nose bridge**
- The feature shift now starts at y 392 instead of 383, with its full shift from y 404. The nose glint is at y 413.5.
- The fringe tip at (838-844, 377-390) is no longer sheared.

**Bead re-stamp:** this is done in step 2.

Numbers, from `measure_B.py` on the final image (`measure_front_v3a.json`):

**Roll** (base about 6 deg)

| Measure | deg |
|---|---|
| Outer eye corners | 0.07 |
| Eye-opening midpoints | 0.24 |
| Inner eye corners | 0.74 |
| Iris circles | 1.41 (a lid-clipped fit, about ±0.8) |
| Median of the rigid features | 0.15 |
| Jaw-V axis, y 440-500 | -0.10 |

**Turn** (px from the jaw axis; base 4-7 px to the left)

| Feature | px |
|---|---|
| Nose glint | -0.3 |
| Septum | +1.2 |
| Lip centre | +1.3 |
| Bites midpoint | -0.45 |
| Chin | +0.8 |

**Gaze**
- Shared sideways look: 0.0 px (base 2 px toward image-right).
- Nasal offset: 4.28 px in each eye, so the slight canon convergence is kept.

**Line crispness** (99th-percentile edge strength, 1_level against the base)

| Region | 1x | 4x |
|---|---|---|
| Eyes | 0.98 | 0.95 |
| Brows | 1.01 | 0.95 |
| Hair | 0.99 | 0.98 |
| Nose and mouth | 0.99 | 0.98 |
| Jaw | 0.98 | 0.97 |

These match the reviewed method-B run.

**Containment:** 150,258 px changed. All of them are inside x 587-1089, y 65-607.

**Looked at** (1x, 4-10x):
- the ear and lobe hoop
- the nape gap and wisp tips
- the strand ease
- where the strand crosses the shoulder outline and collarbone line
- the curl and the refill on its left
- the fringe tip
- the neck junctions

## 2. Detailed piercings (`2_pierce.png`), tool `v3/tools/pierce_front.py`

This follows the locked recipe (`venice_help/piercing_detail/RECIPE.md`). The tools were copied to `v3/tools/pd/`, and the copy's `safe_out` also refuses `venice_help/`, `fly_closed/` and the other off-limits folders.

How it works:
- **Measure:** all 10 piece boxes on the base are pixel-identical to the canon front the recipe was made on.
- **Transplant (recipe section 4.2):** the finished pieces are copied onto the unlevelled base. That copy is levelled with the same `level_B.py`, using `--strand-ref` so the strand lands on exactly the same path. The result is `pierce_work/detailed_levelled.png`.
- **Decals:** inside each levelled piece box only, the detailed pixels are copied onto `1_level.png`. These cover the septum (#1), helix ball (#5), mid-helix hoop (#6), both lobe hoops (#7, #9), the rim hoop (#8) and the navel skull barbell (#10).
- **Halo fix:** the recipe's "halo" fix then runs on #5-#9 (93 px removed in all). The levelling resample left a faint pale rim on the grey there.
- **Beads:** the vampire bites (#3, #4) and both brow balls (#2) are painted fresh and crisp at 1x at their levelled centres, using the recipe's stud (d 7.2 / 7.0, light from the upper left). The centres are re-found on the image:
  - bites at (831.7, 470.1) and (865.3, 470.8)
  - brow balls at (939.3, 320.9) and (938.1, 334.9)
- The brow seat angles follow the tilted bar (95.75 / -84.25 deg).

The septum, the hoops and the helix ball went through the same levelling resample as the head, so they sit exactly where the head moved them.

Per-item checker, run as `python3 v3/tools/pd/check.py --no-front --rig /none --view v3/front/pierce_check_cfg.json v3/front/2_pierce.png`. Every D check passes:

| Check | Result |
|---|---|
| D2: every piece changed | Pass |
| D3: changed outside the piece boxes | **0 px** (5,544 px changed in all) |
| D4: beads | Glint at 10.8-11.3 o'clock, max 241-254, contact -15 to -26, no halo |
| D5: stripe and core | Pass |
| D6: tube texture | 10.1-16.8, all under their limits |
| D7: halo | Pass |
| D8: navel darks | Warm black (6.3, 4.2, 4.8) |

Two checks in section A fail, and neither is about this image:
- **A1:** the canon `him_front_Apose.png` was rewritten by another job on 8 Dec at 20:22, after the recipe was locked, so its md5 no longer matches. I only read it.
- **A2:** the checker's default `--front` path is inside `venice_help/`, and my copy now protects that folder.

**After the mouth change:**
1. Re-run `level_B.py` on the new base, giving a new 1_level.
2. Run `python3 v3/tools/pierce_front.py --make-pos NEW_BASE NEW_1_LEVEL POS.json --work DIR`.
3. Run `python3 v3/tools/pierce_front.py NEW_1_LEVEL POS.json OUT.png --check-cfg CFG.json`.

The bites are re-found within ±6 px of the listed centres, so they follow the new mouth corners. Raise `win` in POS.json for a bigger move.

If the new base no longer matches the canon inside a piece box, that piece is skipped and reported, never forced. That would happen to the septum if the mouth job touches it.

## 3. Front soft-chest swell (`3_chest.png` = pick, `3_chest_alt.png`), tool `v3/tools/chest_front.py`

The chest is drawn as two wide, low pec plates. Their lower border is level at the breastbone (y 776) and rises 46 px toward each armpit (to about y 730). All of the following comes from that one geometry:

- **Light catch:** one soft cel shape across the top of each pec. Light comes from the upper left, as in the rest of the picture, so the pec on his left (image-right) gets 80% of it. Between the pecs the catch drops to 30%. There is no dark line at the breastbone, so no cleavage.
- **Lift:** a faint lift just above the border.
- **Shadow:** a soft cel shadow where each plate turns under, rising toward the armpits. The grey print takes 35% of the fabric's darkening.
- **Print bend:** the ERASE print and the fabric shift slightly over the curve (projected foreshortening of the lower edge).
  - The shift is at most 3 px for "clear" and 2 px for "subtle".
  - It is done at 2x: Lanczos up, warp, Lanczos down. The print keeps 99.9% of its edge strength from the bend.

Only tee pixels change: the dark fabric and the grey print. The skin, the holes, the tee outline and the neckline are not touched. Changed pixels outside the tee mask: 0. There are no mounds, no under-curve that dips at the middle, and no nipple marks.

| Strength | Light catch | Lift | Max darkening | Print bend | Changed px |
|---|---|---|---|---|---|
| Clear (pick) | +16 luma (fabric is about 20-35) | +5 | 45% | 3 px | 31,735 |
| Subtle (alt) | +9 | +3 | 30% | 2 px | 29,156 |

**Pick: clear.** At full-body thumbnail size the subtle version is nearly invisible, which is the user's complaint. The clear version reads as a slight swell, with a lighter top on each pec and a shadow rising to the armpits. It still reads as a flat male chest and not as breasts.

## Files

- `v3/front/front_v3a.png` (final), `1_level.png`, `2_pierce.png` (+`_report.json`), `3_chest.png`, `3_chest_alt.png`
- `face_2x.png`, `chest_2x.png`, `full_thumb.png`
- `measure_front_v3a.json`, `pierce_pos.json`, `pierce_check_cfg.json`, `pierce_work/` (the levelled detailed source and its transplant report)
- Tools in `v3/tools/`:
  - `level_B.py` (v2), `level_B_v1.py`
  - `pierce_front.py`, `chest_front.py`
  - `pd/`: the recipe tools, copied

## Left open

- The septum is the recipe's detailed piece, copied as it is. At 1x it reads darker (more gunmetal) than the old flat ring. The recipe's value-order check (B13, septum brighter than the hoops) belongs to its canon-front section and was not run here, because the halo-cleaned grey pixels around the levelled hoops skew that median. A reviewer should judge the septum by eye in `face_2x.png`.
- The mouth (another job) still has to be re-run through steps 1-2 as described above.
- The side views are a separate job.
