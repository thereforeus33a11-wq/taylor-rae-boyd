# Rebuild pipeline: front after the mouth pick, and what the side views need

```bash
S=/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad
T=$S/v3/tools
```

## Rules for every step

- Write only under `$S/v3/` or a new folder of your own.
- Never write to `venice_help/` or `fly_closed/`; the copied recipe's `safe_out` refuses both.
- Always pass explicit in and out paths. The stock configs in `$T/pd/views/` default to inputs in `venice_help/turnaround/final/` and outputs in `venice_help/piercing_detail/`.
- Work on copies. Keep the old final as `*_prefix.png` before overwriting.
- Every tool below is deterministic, so the same input gives a byte-identical output.
- The front pipeline needs no image-model call ($0). Log each run in `$S/v3/spend.jsonl` all the same.

## A. Front, after the user picks a mouth

Order: mouth on the unlevelled front, then level, then piercings, then chest. The mouth must go on the **unlevelled** base. `level_B.py` then moves it +5 px with the rest of the lower face, unchanged in shape.

```bash
OUT=$S/v3/front_mouth          # new folder; do not overwrite v3/front
mkdir -p $OUT

# 0. Mouth patch: produced by the mouth job on a COPY of the unlevelled fly_closed front.
#    The result is NEW_BASE. Put the new mouth where the old one sits on the
#    unlevelled base (centre about (841, 459), on its rolled mouth line).
#    level_B.py then rolls it and shifts it +5 px, which lands its centre at
#    about (850, 459), on the levelled jaw axis (x ~848.7).
NEW_BASE=$OUT/0_mouth.png

# 1. Level + straight ahead (roll 5.75 deg about (846,500), face shift +5 px, gaze -2 px, strand rigid/eased/plumb)
python3 $T/level_B.py $NEW_BASE $OUT/1_level.png --debug $OUT/dbg_level

# 2a. Piercing positions: transplant the detailed pieces onto NEW_BASE, level them the same way, re-find the beads
python3 $T/pierce_front.py --make-pos $NEW_BASE $OUT/1_level.png $OUT/pierce_pos.json --work $OUT/pierce_work

# 2b. Apply the pieces, re-stamp the bites and brow balls crisp, lift the septum
python3 $T/pierce_front.py $OUT/1_level.png $OUT/pierce_pos.json $OUT/2_pierce.png --check-cfg $OUT/pierce_check_cfg.json

# 2c. Checker (per-item D checks). A1/A2 fail for path/md5 reasons only; ignore those two.
python3 $T/pd/check.py --no-front --rig /none --view $OUT/pierce_check_cfg.json $OUT/2_pierce.png

# 3. Chest swell (default strength "cel")
python3 $T/chest_front.py $OUT/2_pierce.png $OUT/3_chest.png

# 4. Measure (expect: rigid-feature roll median ~0.15 deg, jaw axis ~0 deg at x ~848.7, lower face within ~1.5 px)
python3 $T/measure_B.py $OUT/3_chest.png --json $OUT/measure.json
```

### Things to watch

- **Vampire bites.** `--make-pos` re-finds them within ±6 px of their listed centres, (831.6, 470.2) and (865.2, 470.7). If the new mouth puts them further away, raise `"win"` in `pierce_pos.json`, or set the centres by hand at the new mouth corners. The spec puts them 4-6 px inside each corner, just under the lower lip. Re-run 2b afterwards.
- **Skipped pieces.** A piece is skipped, and reported in `pierce_work/`, if its box on NEW_BASE no longer matches the canon. This hits the septum (#1, box x 830-870, y 418-450 after levelling) if the mouth patch reaches it. In that case, either keep the mouth patch below the septum, or re-run the recipe's septum piece on the new crop.
- **Jaw line.** `level_B.py` looks for the jaw line below y 480, between x 812 and 870. A lip shape that reaches lower than that needs a look at the neck junction in the `--debug` output.
- **Final checks:**
  - At 1x, 4x and 8x, look at the mouth, the bites, the neck junction, the strand and the shoulder.
  - At 0.25x, look at the chest.
  - Count the pixels changed against NEW_BASE outside x 587-1089, y 65-607, the tee and the navel box. The count must be 0.
- **Before/after sheet.** Edit the input paths at the top of `$T/drive_sheets.py` (FB/FA), then run it. Point the output at your own folder.

## B. Back

The back has no mouth, so it does not need a re-run for the mouth. If the back base ever changes:

```bash
python3 $T/back.py --in NEW_BACK.png --out $S/v3/back_new/back.png --work $S/v3/back_new/work --debug $S/v3/back_new/dbg
```

Keep it roll-only (the default, `rows_to_front=False`). Do not scale or shift the head; that is what erased the neck.

## C. Side views (from the bulge / arm-hand job)

When the new side views arrive, each needs the following.

### 1. Head upright

- Measure the roll on the profile with the same idea as the front: the eye line, the brow, the ear top and the lobe hoop, against the neck and the choker. It also helps to compare against the front's levelled rows.
- If it is off by more than about 1 deg, roll the head layer about the neck/choker-top point. Use a single 1x Lanczos resample, and keep the neck, choker and body as base pixels; see `back.py` for the pattern.
- No scaling and no shifting.

### 2. Rows matched to the front

On the levelled front `v3/front/front_v3a.png`, these rows are:

| Feature | Row (y) |
|---|---|
| Crown, solid hair top | 82 |
| Eyes, iris centres | about 368-371 |
| Brow balls | 321 / 335 |
| Septum ring | about 434 |
| Lip centre | about 459 |
| Bites | about 470 |
| Lobe hoops | about 437-440 |
| Chin | 502 |
| Choker | top 518-519, bottom 539 |

Side rows should land within about ±3 px. The back is still 33-42 px high; see RESULT.md open items.

### 3. Piercing recipe

- **Profiles.** Use `$T/pd/make_view.py` with the side configs `pd/views/clothed_hisleft_test.json` and `pd/views/clothed_hisright_test.json`. Copy each config into your own folder and **always** pass `--in` and `--out`:

  ```bash
  python3 $T/pd/make_view.py --cfg MY_hisleft.json --in NEW_SIDE_LEFT.png --out $S/v3/sides/hisleft_pierce.png
  ```

- **Order.** Apply the piercings on the unlevelled side first, then roll the head, then re-stamp the beads at their new centres. This is the same order as the front.
- **Which pieces show:**

  | Side | Pieces |
  |---|---|
  | His left side | septum edge-on (#1), brow pair (#2), near bite (#4), helix ball (#5, black), mid-helix hoop (#6), lobe hoop (#7) |
  | His right side | septum edge-on (#1), near bite (#3), rim hoop (#8), lobe hoop (#9) |

- **Cached sources.** The model sources cached for the sides (`src_views/hisleft`, `src_views/hisright`) were made from the old turnaround sides.
  - If the new sides' head crops still match those pixels, the recipe runs at $0.
  - If the bulge/arm job changed the head pixels, the boxes will not match. A new source would then need an image-model call, which costs money. Ask the user before making one.
  - The his-left note says the first source made the septum dark gunmetal; use `o2_face.png` / `p_face2.txt`.
- **Septum brightness.** It must read brighter silver than the ear hoops, so check its value order. On the front, `pierce_front.py` SEPTUM_LIFT does this.

### 4. Chest

The sides already carry the swell, about a 13 px bow at y about 693 and 666. Check it survived the bulge/arm edits: bow 21.9 and 21.8 px, against a flat 9.4 and 8.1.

### 5. Checks

- No pixel changes outside the head/neck box, the piece boxes and the strand path.
- No seams at 4x and 8x, and no ghost of the old hair outline in a contrast stretch (use `$T/replate.py`).
- The full set (front, back, sides) is consistent at 0.25x.

## D. Then

Ship the set to the phone app and Drive only after the user approves the mouth and the sides. Ship clothed images.
