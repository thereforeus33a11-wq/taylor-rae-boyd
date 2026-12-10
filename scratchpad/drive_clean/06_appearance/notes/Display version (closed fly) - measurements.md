# Closed fly on the soft-chest set: measurements (8 Dec)

This is the display version (what his phone avatar shows now). His look is the OG look, with the open fly (06 > HIM_DETAILS; 08 > "OG look - fallback, keep (9 Dec)").

All numbers come from code: `fly_closed/tools/front.py` (`check/front.json`), `fly_closed/tools/proof_views.py`
(`check/views.json`), `fly_closed/rig/_work/tools/proof.py` (`rig/proof/proof.json`). Inputs were only read:
`chest_swell/final/clothed_*.png` (the soft-chest set), `rig_him/body/body.png` and `rig_him/body/work/fly_region.png`,
`venice_help/turnaround/final/` and `venice_help/him/him_front_Apose.png`. Every script re-run gives byte-identical files.

## Summary

| View | Changed px vs soft-chest view | Box of change (x, y) | Edit mask px | Changed px outside mask | md5 new |
|---|---|---|---|---|---|
| Front | 56,498 | 657-1006, 1010-1250 | 58,520 (`rig_him/body/work/fly_region.png` > 0) | **0** | f1824978... |
| His left | 17,758 | 624-808, 1054-1271 | 19,124 (`check/fly_region_hisleft.png` > 0) | **0** | 1cf8ff49... |
| His right | 17,292 | 880-1034, 1054-1250 | 18,475 (`check/fly_region_hisright.png` > 0) | **0** | a7de8129... |
| Back | 0 | none | none | 0 | 98c11659... (= soft back = canon back) |

All four are 1664x2496 RGB.

## Front

- **Pre-check.** `rig_him/body/body.png` vs `chest_swell/final/clothed_front.png`: 111,006 px differ, all inside the chest
  box (x 656-1014, y 598-834) or the fly box (x 657-1006, y 1010-1250); 0 elsewhere. Split:
  - fly edit (plate vs canon, y >= 900): 56,498 px, x 657-1006, y 1010-1250, **0 outside the fly mask**;
  - chest: the plate still carries the old bust (54,597 px vs today's flat canon), the soft chest is 43,260 px vs canon.
    The chest change and the fly mask do not overlap (0 px).
- **Paste.** soft front with the plate's pixels on every fly-mask pixel (the mask, not a box).
- **Band-end skin tick removed (482 px, x 673-1001, y 1030-1072).** The fly tool pastes with a soft edge; at both
  ends of the new waistband that edge mixed 25-75% of the old open-V skin into the band (a pink tick, 83 px with
  R-B >= 14 below the band top). An unmodified copy of `body_fly_draft.py` (`tools/_copy/`) run on today's canon
  reproduces `rig_him/body/body.png` on all 58,520 mask px and its mask byte for byte; those 482 px take the tool's own
  drawn value at full weight. Warm px below the band top line (button excluded): 83 -> 2.
- **Proof.** new vs soft front: 56,498 px, x 657-1006, y 1010-1250, 0 outside the mask; inside the mask it equals the
  fixed plate, outside it equals the soft front byte for byte. New vs canon: 99,758 px = soft chest (43,260) + fly
  (56,498), no overlap.
- **Content of the mask** (skin test of `body_masks.py` plus R-B >= 25): skin px 30,294 -> 987; the 987 are the belly
  above the waistband line, continuing from outside the mask. Skin-coloured px fully enclosed by the mask: 116, all the
  brass button (x 830-842, y 1052-1063). Bright neutral (zipper-like) px on the figure: 367 -> 4.

## Side views: what showed at 1:1, and the fix

The open fly **did show** in both side views at 1:1:
- **his left:** the folded-out outer flap stuck out past his front to x 634 (front edge x 674-680 above and 684 below);
  inner lapel; zipper teeth, slider and pull (x 672-692, y 1190-1250); a lower-belly skin wedge between the dropped
  band and the flap (x ~676-745, y ~1080-1150). Front-edge x over y 1110-1209: 634-679, row step up to 4 px.
- **his right:** outer flap out to x 1029 (front edge 974-983); lapel with the brass button at (940,1125); zipper teeth
  from (933,1152) to (950,1235); a skin wedge x ~935-977, y ~1095-1140. Front-edge x over y 1110-1209: 974-1029.

Fix (`tools/side_fly.py`, his right done in a mirrored frame and flipped back), the body_fly_draft.py recipe:
1. plain smooth denim from the median-filtered denim ring just outside the region (normalised convolution,
   clamped to the jeans range, faint grain); the protruding flap becomes smooth background (from clean background
   9+ px from the figure, grain 1.1);
2. drawn at 4x: waistband top outline carried forward (his left: old top kept right of x 802, new top reaches his front
   at y ~1081; his right: kept left of x 885, front at y ~1070), band sheen, topstitches, lower seam (band ~42-46 px
   deep, joining the canon's lower seam), new front outline with a faint inner rim, double J-stitch just behind the
   front, the scoop-pocket arc carried up to the band (his left), and the canon front's brass button squeezed to an
   edge-on sliver at the front of the band; faint gloss streaks;
3. pasted through a feather that stays inside the region: crisp next to skin/background, soft (13 px erode, 3.5 px blur
   his left; 7 px / 2.0 px his right, for the narrow zipper strip) denim to denim.

| | his left | his right |
|---|---|---|
| region px (smallest mask that takes in flap, lapels, zipper, skin wedge, folded band front) | 19,124 | 18,475 |
| changed px / box | 17,758 / x 624-808, y 1054-1271 | 17,292 / x 880-1034, y 1054-1250 |
| changed outside mask | 0 | 0 |
| skin px in mask before -> after | 3,243 -> 237 | 2,426 -> 172 |
| skin px fully enclosed by the mask, after | 33 (brass button sliver, x 678-681, y 1094-1104) | 33 (button, x 976-979, y 1085-1095) |
| zipper-like bright px on the figure in mask | 191 -> 8 | 63 -> 7 |
| front-edge x, y 1110-1209, before -> after | 634-679 -> 675-681 | 974-1029 -> 978-982 |
| largest row-to-row step of the front edge | 4 -> 1 | 5 -> 1 |

The skin left in the masks is the belly just above the new waistband (connected to the belly outside the mask).

## Back

Byte copy (md5 98c11659..., same as the soft set and the canon). Hip silhouette over y 1000-1299 is continuous, and the
waistband and back pockets are all that show; no fly part can appear in a back view.

## Sheet

`SHEET_clothed.png`, 4250x2856, md5 b58f4ad0.... Tool: a copy of `chest_swell/sheet/tools/sheet.py` with only `FIN`
changed (that copy, pointed back at chest_swell, rebuilds `SHEET_clothed_soft.png` byte for byte). Guide rows
72,500,552,905,1302,1655,2453. Panel x/width identical to the soft sheet (front 210/1373, his left 1583/633,
back 2216/1341, his right 3557/623). Against the soft sheet: title text only (9,354 px), front 56,803 px, his left
19,815, his right 19,563 (each = the fly change plus 1-level edge pixels from the sheet's soft figure mask), back 0,
footer 0 (`check/sheet_vs_soft_sheet.json`).

## Drive JPEGs (`drive/`, quality 90, long side 2000)

| File | px | bytes |
|---|---|---|
| SHEET_clothed.jpg | 2000x1344 | 286,545 |
| clothed_front.jpg | 1333x2000 | 282,577 |
| clothed_hisleft.jpg | 1333x2000 | 203,288 |
| clothed_hisright.jpg | 1333x2000 | 198,097 |
| clothed_back.jpg | 1333x2000 | 227,951 |

No before/after image of the fly area was made.

## Phone rig staging

See `rig/INSTALL_NOTES.md`. body.png = rig_him's plate + 54,508 soft-chest px + the same 482 band-end px (identical to
the new front). Tools reproduced rig_him byte for byte first; new body.jpg 876fbe50..., icons 81ba7184... / 60e6f254....
