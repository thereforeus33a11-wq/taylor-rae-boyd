# Soft chest (slight swell): measurements of the finished set (8 Dec)

Every number here was measured with code: `chest_swell/fix/tools/measure_final.py`. The raw output is in `chest_swell/final/measure.json`. All comparisons are against the approved flat canon in `venice_help/turnaround/final/`, which was only read and never written. Its md5s are unchanged: front 09af27cd..., his left 93646a83..., his right c01e08fc..., back 98c11659....

**Files.** `chest_swell/final/clothed_{front,hisleft,hisright,back}.png`. All four are 1664x2496 RGB, with the same framing as the canon.

**Method.** Deterministic pixel work only (PIL/numpy/opencv). No generative editing was used, so the spend is $0.

**Rebuild.** `python3 build_final.py && python3 measure_final.py` in `chest_swell/fix/tools/`. Running it again gave byte-identical files:

| File | md5 |
|---|---|
| front | d3d5cb14... |
| his left | edb35ed9... |
| his right | e8cfe935... |
| back | 98c11659... (the canon file) |

**Starting point.** This is level s2, the reviewer's pick, with the reviewer's fixes 1, 2, 3 and 5 applied:
- Fix 4 (raise the lobe lift later) was not applied, as instructed.
- Fix 6 is the set of checks reported below.

## Summary

| View | What changed | Side bow (px, perpendicular to the chord) | Fullest point | Changed pixels vs flat | Box of any change |
|---|---|---|---|---|---|
| Front | Tone only, inside the tee chest panel. The silhouette is identical to the canon. | — | — | 43,260 (3,377 over 8 levels) | x 666-1006, y 632-822 |
| His left | Profile swell with the lower tuck | 21.92 (flat 9.36, old bust 71.66) | y 693, within 0.5 px over y 691-705 | 19,832 (5,071 over 8 levels) | x 657-826, y 601-825 |
| His right | The his-left method mirrored, matched to his left | 21.83 (flat 8.11, old bust 71.94) | y 666, within 0.5 px over y 664-679 | 17,144 (4,179 over 8 levels) | x 847-991, y 575-811 |
| Back | Nothing (byte-identical copy of the canon) | — | — | 0 | none |

- No pixel changed outside the reviewer's boxes: front x 656-1014, y 598-834; his left x 590-833, y 594-842.
- No red-hair pixel changed in any view. This uses the red-hair class from `chest_flat/review_r2/classify.py`.

## His left (fix 1: tuck the lower profile)

**How it was measured.**
- The contour is the first non-background run of at least 4 px from the background side.
- The chord is (768,600) to (662,835).
- This is the same method as `chest_flat/review_r2/prof.py`.

**How it was built.**
- The s2 push was kept exactly down to y 703. Every row from 0 to 703 is byte-identical to s2.
- Below that, the push was pulled back row by row until the profile followed the reviewer's targets. The largest pull-back is 5.5 px at y 765-780.
- The push is still forward of the flat canon everywhere. So the edge only covers canon background, and where it moved back the canon's own background shows. The same 6 px halo strip and 6 px cross-fade as s2 are used.

**Deviation from the chord at the reviewer's rows:**

| y | 720 | 735 | 750 | 765 | 780 | 795 | 810 | 825 |
|---|---|---|---|---|---|---|---|---|
| Reviewer target (px) | 19.5 | 16.0 | 12.5 | 9.5 | 7.0 | 4.5 | 2.0 | 1.0 |
| **Final (px)** | **19.9** | **15.6** | **12.2** | **9.6** | **7.1** | **4.6** | **2.1** | **0.5** |
| s2 before the fix (px) | 19.9 | 18.3 | 16.7 | 14.2 | 11.7 | 8.2 | 3.9 | 1.4 |

- Every target is met within 0.5 px. The contour is whole pixels, so one step is 0.91 px perpendicular to the chord.
- Deviation every 15 rows from y 600: 0, 5.7, 8.6, 13.4, 15.4, 19.3, 21.3, 21.5, 19.9, 15.6, 12.2, 9.6, 7.1, 4.6, 2.1, 0.5.

**Shape checks.**
- **Fullest point:** 21.92 px at y 693, within 0.5 px over y 691-705. That is no lower than y 705, as required.
- **Largest inward deviation:** -0.82 px. This is the canon's own value at the same spot, so the change adds no concavity.
- **Largest second difference:** 2 px over y 606-830. Over all rows it is 7 px, at the neck/tee corner (y 602-603), which is canon pixels.
- **Torso lean:** 24.28 degrees, unchanged.

**Changed pixels compared with s2:** 8,774 px, in the box x 658-826, y 704-833. Only the lower profile changed.

## His right (fix 5)

**How it was built.**
- It uses the same method in a mirrored frame (x' = 1663 - x):
  - the same w = 0.2330 interpolation from the flat outline toward the old outline;
  - the protected back limit from the flat build (`chest_flat/sides/build_final.py`);
  - the same halo strip and cross-fade.
- The push was then corrected row by row, with smooth corrections, until the profile matched the finished his-left profile at matching rows. Matching rows have the same offset below the chord top: his left 600→835, his right 575→812.
- The largest push is 17.8 px. The w interpolation alone gave 17.1 px.
- The chord is the review's chord, (890,575) to (985,812).

**Profile results.**
- **Bow:** 21.83 px at y 666 (offset 91). His left has 21.92 at offset 93.
- **Largest inward deviation:** -0.74 px.
- **Largest second difference:** 1 px.
- **Lean:** 21.84 degrees, the same as the canon.

**His left and his right at matching rows** (deviation in px, every 15 rows from the tee top):

| Offset | 0 | 15 | 30 | 45 | 60 | 75 | 90 | 105 | 120 | 135 | 150 | 165 | 180 | 195 | 210 | 225 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| His left | 0.0 | 5.7 | 8.6 | 13.4 | 15.4 | 19.3 | 21.3 | 21.5 | 19.9 | 15.6 | 12.2 | 9.6 | 7.1 | 4.6 | 2.1 | 0.5 |
| His right | 0.0 | 5.6 | 9.3 | 13.0 | 15.7 | 19.4 | 21.3 | 21.3 | 19.4 | 15.7 | 12.9 | 9.2 | 7.3 | 4.5 | 1.7 | 0.8 |

- **From offset 5 to the hem, row by row,** the largest difference is 1.3 px. The mean is 0.34 px, and smoothed over 1.5 rows the largest is 1.03 px. That is within the 1.5 px requirement.
- **Offsets 2-4 are the only exception,** with differences up to 2.55 px:
  - These are the neck/tee corner. His left there is canon pixels, with the canon's 7 px corner step.
  - In the flat canon the two sides differ by up to 4.4 px at those rows.
  - This is not chest shape.

## Pixels outside the chest (side views)

**Identical crops (SHA-1):**

| View | Crops |
|---|---|
| His left | head/face/piercings/choker (0,0,1664,594); sleeve/arm/butt (833,0,1664,2496); below the hem (0,842,1664,2496); background far in front (0,0,593,2496) |
| His right | head/face/piercings/choker (0,0,1664,569); sleeve/arm/butt (0,0,843,2496); below the hem (0,816,1664,2496); background far in front (1071,0,1664,2496) |

**Neckline.** The neckline moves with the chest surface. This is the reviewer's point 4, and it is unchanged from s2:
- His left: 1,095 px change by more than 8 levels in x 727-792, y 602-649. That covers the two torn slits and a strip of upper-chest skin.
- His right: 745 px change by more than 8 levels at the strap/neck junction, x 847-1000, y 575-625.
- At 4x contrast neither shows doubling.

**Background in front of the new edge.** These are distance-matched against the canon at the same distance from its own edge:

| Distance from the edge | His left: new / canon mean | His left: new / canon grain (high-pass sigma 1.5) | His right: new / canon mean | His right: new / canon grain |
|---|---|---|---|---|
| 1-5 px (halo) | 184.0 / 183.8 | 17.5 / 17.3 | 180.8 / 180.8 | 18.6 / 18.4 |
| 5-14 px | 179.8 / 180.9 | 1.09 / 1.57 | 176.9 / 177.7 | 1.03 / 1.38 |
| 14-30 px | 177.0 / 177.6 | 0.41 / 0.42 | 175.2 / 175.8 | 0.38 / 0.42 |

- Some changed background pixels lie more than 4 px from the edge: 825 on his left (at most 20 levels) and 893 on his right (at most 16 levels). They are the canon's edge halo strip and its 6 px cross-fade, carried forward with the edge.
- At 6x contrast around the background level there is no seam, ghost outline or doubled edge. See `chest_swell/fix/look_bg6x_hisleft.png` and `look_bg6x_hisright.png`.

## Front (fixes 2 and 3)

**Kept exactly from s2:**
- the print/surface warp (p = 0.3369, largest print move 1.26 px);
- the lift on each lobe (lift 3.03);
- the upper-chest and sternum tone.

**Silhouette (fix 3).**
- The side easing was removed.
- Pixels within 3 px of background or skin are the canon's, cross-fading into the edited panel over the next 4 px. Without this, the surface warp nudged the side edges and the wedge tips by up to 1 px.
- The result:
  - Both tee side edges moved 0 px. Their largest second difference is 1, the same as the canon.
  - Tee widths are identical to the flat canon at every row: 347, 337, 327, 290, 288, 287, 282 and 271 px at y 770, 775, 780, 785, 790, 795, 800 and 805. s2 was 292 at y 790.
  - Background pixels changed: 0. The only 4 bright pixels that changed are print-stroke pixels of the last E, at x 919-926, y 714-735.
  - Skin pixels changed: 0.
- All changes are inside the tee chest-panel polygon (0 pixels outside it).

**Identical crops (SHA-1):**
- head/face/all face piercings/choker (0,0,1664,600);
- both arms and gloves;
- midriff, navel skull, hips, jeans and boots (0,850,1664,2496). This includes the open-fly area, which is untouched;
- the neckline band (640,560,1060,617);
- both sleeves;
- the hem band (640,834,1060,880).

**Under-pec shade (fix 2).** This is the low-frequency luminance change against the flat canon: sigma 6, fabric only, print masked. "Darkest row" is the darkest row in y 755-825 for each column.

| x | 700 | 710 | 720 | 735 | 750 | 765 | 780 | 795 | 810 | 825 | **842** | 855 | 870 | 885 | 900 | 915 | 930 | 945 | 960 | 970 | 980 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Final, darkest row | 779 | 782 | 786 | 791 | 791 | 794 | 795 | 795 | 795 | 795 | **795** | 795 | 794 | 794 | 796 | 793 | 792 | 791 | 786 | 783 | 781 |
| Final, levels | -1.2 | -1.6 | -2.0 | -2.4 | -3.0 | -2.9 | -2.9 | -2.9 | -2.8 | -2.1 | **-1.8** | -1.9 | -2.6 | -3.0 | -3.1 | -2.9 | -2.6 | -2.9 | -2.6 | -2.0 | -1.4 |
| s2, levels | -1.7 | -1.8 | -2.0 | -2.5 | -3.6 | -4.0 | -3.9 | -3.9 | -3.3 | -1.4 | **-0.5** | -1.1 | -2.7 | -3.8 | -4.0 | -3.8 | -3.3 | -3.5 | -2.7 | -2.1 | -1.4 |

- **Outer thirds rise toward the armpit and never droop:**
  - His right (image-left): from row 794-795 under the lobe to 786 at x 720 (9 px), 782 at x 710 and 779 at x 700.
  - His left (image-right): from row 793-796 under the lobe to 786 at x 960 (9-10 px), 783 at x 970 and 781 at x 980.
  - The outer ends keep about 70% of the lobe strength. In s2 they kept about 50%, which is why the rise hardly showed.
- **Strength:** the lobe mean is -2.94 levels, against -3.93 for s2. That is 75% of s2.
- **Sternum gap filled:**
  - The centre (x 842) is -1.75 levels, 60% as dark as the lobes. In s2 it was -0.51 levels, 13% of the lobes.
  - It now reads as one gentle band across the chest, slightly lighter at the sternum, rather than two cups.
  - See `chest_swell/fix/look_front_delta.png` (s2 against final).
- **The old bust's under-curve is no longer used.** That is the negative part of the old-vs-flat difference below the pec line, which sat low (y 800-830) under each lobe.
- **Lift and sternum tone are unchanged from s2.** Change at (770,725), (842,725) and (915,725): +2.96, +1.31 and +2.37 levels, identical to s2.

**Sigma-10 samples, for comparison with the level table** (flat / s2 / final):

| Point | Flat | s2 | Final |
|---|---|---|---|
| His-right lobe (770,725) | 32.8 | 35.3 | 35.3 |
| Sternum (842,725) | 27.1 | 28.8 | 28.8 |
| His-left lobe (915,725) | 29.7 | 32.2 | 32.2 |
| Under his-right lobe (770,800) | 19.5 | 16.9 | 17.7 |
| Under his-left lobe (915,800) | 20.3 | 17.2 | 18.2 |
| Sternum, low (842,795) | 21.9 | 21.4 | 20.6 |

**Pec-band parameters.**
- **The line:** level at about y 783-784 from the sternum out to about 70 px. It then rises to 777 at 110 px, 771 at 125 px and 764 at 140 px from the sternum.
- **Shade:** 6.05, with a centre fill of 0.55 and an outer fade from 145 to 172 px.
- The tone multiplier stays in the range 0.78-1.21.
- All parameters are in `chest_swell/fix/build_params.json`.

**Print.**
- **Letter tops and bottoms:** E 671-780, R 682-772, A 673-773, S with tick 671-788. These are the same as s2 and within 1 px of the flat.
- **Edge sharpness:** 217.6, against 221.3 for the flat (-1.7%, from cubic resampling, the same as s2).
- **Mean brightness:** 120.1, the same as the flat.
- **The S and its tick are one connected shape:** a single 212 px component at luminance over 60 in x 884-920, y 660-692. The canon has 213 px. The only other component is the same 3 px piece of the last E that the canon has.

## Back (step 3)

- **Kept byte-identical** (md5 98c11659...).
- **Why no change is needed:**
  - The old 72 px bust version of the back is byte-identical to the canon back, so even the bust never showed past the back silhouette.
  - The front silhouette is now exactly the flat canon's, so the tee sides under the sleeves have nothing to match.
- The flat review measured the back torso width as 279, 259 and 245 px at y 760, 790 and 830. Those are unchanged.

## Quarter-scale read

All four views at quarter scale (`chest_swell/fix/look_quarter.png`) read as the same slim young man:
- The profiles show a soft, high pec swell that tucks back under the pec.
- The front reads flat to softly full.

## Sheet and Drive files

**Sheet:** `chest_swell/SHEET_clothed_soft.png`, 4250x2856.
- **Tool:** a copy of `chest_flat/sheet/tools/sheet.py` in `chest_swell/sheet/tools/`, with only `FIN` changed.
- **Guide rows:** 72,500,552,905,1302,1655,2453. With these rows the original tool rebuilds the flat sheet byte for byte.

Against the flat sheet:
- **Front panel:** 43,260 px changed, the chest only. The head rows are identical.
- **His left:** 22,390 px changed. In the head rows, 13 background pixels in front of the neck are off by 1 level. This comes from the sheet's soft figure mask.
- **His right:** 20,373 px changed. In the head rows, 118 such background pixels are off by 1 level.
- **Back:** 0 px changed.
- **Title:** changed only in its text.

**Drive JPEGs:** in `chest_swell/drive/`, quality 88, long side 2000.

| File | Size (px) | Size (bytes) |
|---|---|---|
| `SHEET_clothed_soft.jpg` | 2000x1344 | 269,192 |
| `clothed_front_soft.jpg` | 1333x2000 | 250,146 |
| `clothed_hisleft_soft.jpg` | 1333x2000 | 180,721 |
| `clothed_back_soft.jpg` | 1333x2000 | 201,492 (identical bytes to the flat set's back JPEG) |
| `clothed_hisright_soft.jpg` | 1333x2000 | 176,360 |
| `chest_before_after.jpg` | 1885x2000 | 372,516 |

- `chest_before_after.jpg` uses the same crops as the flat set's version and is labelled "BEFORE (flat)" / "AFTER (slight swell)".
- In the three changed view JPEGs, the decoded head rows are identical to the flat set's JPEGs.
