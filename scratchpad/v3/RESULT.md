# Display set v3: result (front and back, clothed, fly closed)

Date: 9 Dec 2026. Spend: **$0**. Pixel and vector work only, with no image-model calls; every step is logged in
`v3/spend.jsonl`. Inputs were only read: `fly_closed/final/clothed_front.png` (md5 f1824978...) and
`fly_closed/final/clothed_back.png` (md5 98c11659...).

| View | Final file | md5 |
|---|---|---|
| Front | `v3/front/front_v3a.png` (same file as `3_chest.png`) | e7842d83d97ee3e6b3c030e73ed8663b |
| Back | `v3/back/back_v3a.png` | 8b10389b4890eac80156b0725c7fc012 |

Both are 1664x2496 RGB. Re-running the tools reproduces both byte for byte. The earlier versions are kept as `*_prefix.png`.

## 1. What the user asked, and where each item stands

| Ask | Status in these two images |
|---|---|
| Head upright: level, looking straight ahead (front) | **Done.** Level on the back too. |
| Detailed piercings (bites and every other piece read as 3D, not flat dots) | **Done** on front and back with the locked recipe. Before this job it had never been applied to the shipped pictures. |
| Flat chest with a slight soft swell (the second chest request) | **Done on the front** as cel shading on the tee. The side views already had it (about 13 px of swell). |
| Side bulge and arm/hand fixes | **Not in these two images.** They belong to the side views, which come from another job. |

## 2. Measurements (before)

**Front head:** rolled **5.6 deg** toward his right shoulder, so the image-left side is lower. The measures range from 5.2 to 5.9 deg: iris centres 5.59, eye corners 5.58-5.86, brows 5.75, hoops 5.01, bites 4.83 and jaw axis 5.2-5.5.
- **Turn:** about 2.5 deg toward his right. The nose, septum, mouth, bites and chin sat 3-6 px (mean 4.6) left of the jaw axis.
- **Eyes:** a shared 2 px glance toward image-right on top of the canon slight convergence.
- **Neck, choker and shoulders:** level. This is what read as "not standing upright / not looking straight ahead".

**Back head:** rolled about **11 deg** the same way. Its lobe hoops sat 43.8 px apart in height.

**Chest (front):** the real pec cue was only +3-5 luma per lobe on the black tee. The bright band behind ERASE is the print's own haze and is as bright at the sternum as on the pecs. So the user was right that the swell did not show from the front.

Details: `v3/MEASURE.md`, `v3/measure.json`, `v3/look_head_lines.png`, `v3/look_back_lines.png`.

## 3. Levelling methods and the pick

| | Method A (rigid roll) | Method B (roll + straight ahead) |
|---|---|---|
| Roll | 5.58 deg about (846, 500) | 5.75 deg about (846, 500) |
| Turn fix | none | nose, septum, mouth, bites and chin moved +5 px toward image-right; the shift tapers to 0 at the cheek outlines and the jaw/neck corners |
| Gaze fix | none | both irises moved 2 px toward image-left inside their openings |
| Reviewer 1 | level, not straight ahead; strand doubled outline and S-kink | level and straight ahead; ear-front smear and lobe fragments |
| Reviewer 2 | level, not straight ahead; strand elbow | level and straight ahead; strand re-hang damaged the ear and shoulder |

**Both reviewers picked B.** Only B fixes "not looking straight ahead". Its defects all came from how it re-hung the long strand.

The final front uses B's roll, face shift and gaze shift with A-style strand handling:
- the strand stays rigid with the head past the lobe hoop;
- it then eases to plumb over 55 rows, plumb at x 947.6;
- the curl is moved whole by +9.9 px.

## 4. Front, final (`front_v3a.png`)

Built in three stages. Each tool is deterministic.

**1. Level + straight ahead** (`1_level.png`, `tools/level_B.py`):
- **Roll:** outer eye corners 0.07 deg, eye-opening midpoints 0.24, median of the rigid features 0.15, jaw axis -0.10 (before about 6). The jaw axis is vertical at x 848.7, over the neck centre (849).
- **Turn:** the lower face sits within 1.3 px of the jaw axis (before 4-7 px left).
- **Gaze:** sideways glance 0.0 px; each eye keeps 4.28 px of canon convergence.
- **Line sharpness:** 0.98-1.01 of base at 1x.
- **Containment:** 150,258 px changed, all inside x 587-1089, y 65-607.
- The reviewer fixes are built in: no ear or lobe refill; the old strand path on the shoulder is cloned from the freckled skin next to it; the nape wisps end in drawn points; the fringe tip is not bent; and there is no pale rim on the curl.

**2. Detailed piercings** (`2_pierce.png`, `tools/pierce_front.py`, using the locked recipe copied to `tools/pd/`):
- All 10 piece boxes on the base matched the canon. The pieces were transplanted onto the unlevelled base, then levelled with the same script.
- The septum, helix ball, hoops and navel skull are copied in their boxes only.
- The bites and brow balls are re-stamped crisp at their levelled centres: bites (831.7, 470.1) and (865.3, 470.8), brow balls (939.3, 320.9) and (938.1, 334.9).
- **Checker:** every D check passes, with 0 px changed outside the piece boxes. The beads have glints at 10.8-11.3 o'clock and contact shadows, with no halo.
- **Septum lift (fix round):** metal median luma 200, against 32-42 for the ear hoops, so the septum reads brighter silver than the hoops as the spec says.

**3. Chest swell** (`3_chest.png`, `tools/chest_front.py`, strength "cel"):
- **Light:** each pec has its own cel light shape with a soft top and a defined lower edge, carried out to the armpit seams. It adds +24 luma on his right pec and +19.5 on his left.
- **Shadow:** a turn-under shadow sits under each pec, deepest toward the armpits (y about 730-776).
- **Fold:** one faint drape fold per side.
- **Print:** ERASE bends by at most 2 px.
- **Middle:** plain fabric at the breastbone, with no cleavage, no under-curve and no nipple marks.
- **Containment:** 0 px changed outside the tee.
- **Reads at 0.25x** (the full-body thumbnail) as two soft pec planes on a flat male chest.

## 5. Back, final (`back_v3a.png`, `tools/back.py`)

- **Roll only:** 12.75 deg about (818, 466), at the base size and position.
  - In the nape columns the roll eases to 0 over rows 392-434, so the hair tips stay on the neck.
  - The lobe hoops are now 4.3 px apart in height over 218 px. The front's are 3.2 px apart, so the two views match within about 1 px.
- **Kept as the base drew them:** the neck sides, the choker with its curved ends, the tee strap and the shoulder line, all on their base rows.
- **Long strand:** hangs plumb below the moved ear.
- **Background:** re-plated with `tools/replate.py`, so no ghost of the old hair outline remains.
- **Piercings #5-#9:** done with the locked recipe, 0 px changed outside the piece boxes. The helix ball is now the black stud, as on the front; it used to be silver.
- **Untouched:** the body, tee, arms and everything below y 590 are byte-identical to the input.

## 6. Verification

**First verify pass: both reviewers failed it.**
- **Back:** the head had also been scaled x1.106 and dropped 47 px, which erased the neck.
- **Front:** the chest did not read at thumbnail size.
- **Should-fix items:** a ghost halo on the back, a faint background seam by his right ear on the front, and a gunmetal septum.

**Fix round: all fixed** (section 4 and section 5 above):
- The back is roll only, with the neck kept.
- The chest was rebuilt as cel pec planes.
- The septum was lifted.
- Both background seams were re-plated.

**After the fix round, the front reviewer's lens passes:**
- The head is level and looking straight ahead.
- The piercings read as jewellery.
- He is clearly the same character.
- Changes are limited to the head and neck, the tee and the navel box.

## 7. Open items

1. **Mouth.** The user's mouth pick (another job) still has to go through `level_B.py`, then `pierce_front.py`, then the chest step; see `PIPELINE.md`.
2. **Side views.** These come from the bulge/arm-hand job. They still need:
   - the piercing recipe;
   - an upright head;
   - rows matched to the front.

   See `PIPELINE.md`.
3. **Back differences** (drawn that way in the base):
   - the shoulders sit 10-18 px higher than the front's;
   - the neck is wider (109 vs 95 px);
   - the head sits 33-42 px higher than the front's head rows.

   I left these alone because warping the body is what broke the neck in the first back pass.
4. **HIM_DETAILS.md is now out of date.** It still calls the 6 deg head roll canon (line 37 and the ambiguity table). I did not edit it: `venice_help/` is a no-write folder for this job. Whoever owns the spec should change that line to "head level, facing straight ahead". They should also add that the back helix ball is black.
5. **Checker A1/A2 failures are path and md5 checks, not image faults.**
   - **A1:** `venice_help/him/him_front_Apose.png` was rewritten by another job on 8 Dec at 20:22 (md5 now 09af27cd...).
   - **A2:** the checker's default front path is inside a protected folder.
6. **Rule slip in the back job.** The stock back checker config opened `venice_help/turnaround/final/clothed_back.png` in code once. The image was not viewed or copied, and the checker was re-run on the fly_closed back.

## 8. Files

- Before/after sheets (clothed only): `v3/drive/front_before_after.jpg`, `v3/drive/back_before_after.jpg`. They are built by `v3/tools/drive_sheets.py`.
- **Front** (`v3/front/`):
  - Stages: `1_level.png`, `2_pierce.png`, `3_chest.png`, `front_v3a.png`.
  - `NOTES.md` and the sheets `face_2x.png`, `chest_2x.png`, `full_thumb.png`.
  - Data: `measure_front_v3a.json`, `pierce_pos.json`, `pierce_check_cfg.json`, `2_pierce_report.json`, `pierce_work/`.
- **Back** (`v3/back/`): `back_v3a.png`, `NOTES.md`, `head_2x.png`, `neck_4x.png`, `full_thumb.png`, `back_v3a_info.json`, `work/`.
- **Method runs** (`v3/level/`): `A/` and `B/`.
- **Tools** (`v3/tools/`):
  - Levelling, piercing and chest: `level_B.py`, `pierce_front.py`, `chest_front.py`, `back.py`, `replate.py`.
  - Measuring: `measure_B.py`, `measure_level.py`.
  - The recipe copy: `pd/`.
  - Older versions are kept beside them.
