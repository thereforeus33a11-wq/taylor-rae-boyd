# BUILD_EYES3: eye variants v3 (E1 "detail", E2 "his look")

## Outputs (all in new_body/detail/v3/)
- `eyes_E1.png`, `eyes_E2.png`: 1936x2903 RGB, no metadata chunks. They differ from T5 only inside the eye boxes (his left x 962-1064, y 306-364; his right x 864-936, y 318-364).
  - E1 changes 2,748 px and E2 changes 3,784 px. All of them lie in x 877-1058, y 313-361, and 0 px change outside the boxes.
  - Locked areas: 0 px change in the hair lock, the sideburn (x > 1058) or the brow.
  - The strand over his right eye: E1 changes 3 px (maximum difference 1 level).
  - In E2 the strand's foot (x 903-912, y 328-335) is lengthened down into the lowered lid in its own colour. The 57 px that change there are the same strand pixels stretched vertically: none are painted over and none move sideways.
- `eyes_E1_4x.png`, `eyes_E2_4x.png`: 4x Lanczos crops of both eyes (T5 x 856-1072, y 292-376), 864x336.
- `eyes_v3_sheet.jpg`: T5, E1 v3 and E2 v3 shown at:
  - eyes 4x;
  - face 2x and 1x;
  - the head from the 900 px full figure;
  - the 400 px full-figure thumbnail.
- Code and checks are in `v3/work/`:
  - `render3.py` renders the variants (`python3 render3.py E1 E2`);
  - `measure3.py` produces `measure3.txt` and `measure3.json`, and uses the same rules as the round 2 `measure2.py`;
  - `sheet3.py` builds the sheet;
  - `info_E2.json` holds the lid lowering per column.
- No Venice calls were made: the whole round was painted in code, so it cost 0.00 USD and nothing was added to `spend.jsonl`. No image model got any input.
- The owner's references were not opened or used.

## Method: start from T5's own pixels
Round 2 rebuilt the lids from scratch, crisped them and estimated the skin, and that produced the sticker look and the patches. v3 instead keeps T5's eye drawing and only works on top of it:
- **Base.** Each eye box is upscaled 4x with nearest neighbour, painted, then area-averaged back to 1x. Unpainted pixels therefore come back exactly as T5.
- **Softness.** Painted layers carry about 0.45-0.5 px of softness at 1x, to match the edge softness T5 already has (about 2 px transitions).
- **E2 heavier lid.** T5's own upper lid stroke is moved down by a per-column remap:
  - the lid skin between the crease and the stroke is stretched, so the crease stays in place;
  - the stroke itself is translated down;
  - the opening below is compressed toward the lower lid, so T5's sclera shadow follows the new lid edge.
  - The lower lid, the closing stroke and the hair lock are not moved. The warp fades out over 5 px from the lock edge and before the sideburn.

## The four defects, and what was done
1. **Left eye, outer-lower corner.**
   - The skin triangle between the closing stroke and the tail is now T5's own pixels. There is no mauve block and no flat strips.
   - T5's lower-rim tail is kept on its path from (1026.6, 352.0) to (1037.6, 357.25). A thin, slightly darker broken stroke goes over it, with one small break at x ~1031.4.
   - Tail darkness, mean of the column minimum L over x 1027-1038: T5 90.0, E1 57.7, E2 59.8.
   - The main lower line stops thin at x 1024.7. The join with the closing stroke's foot (x 1025-1027, y 350-352) is opened toward skin, which leaves a 1-2 px gap.
2. **Right eye band and strand.**
   - The band is T5's own soft lid shadow. It is not repainted, so it is not blocky and has no notch.
   - The painted iris starts under it with a near-black lid-shadow ramp, so there is no edge between them.
   - In E2 the band moves down with the lid warp, and the strand continues straight down into it in its own colour. There is no grey patch, no copied strand foot and no pale notch.
3. **Left eye, closing stroke and lower line.**
   - The closing stroke is T5's own, with no hard vertical edge.
   - The lower line is redrawn on T5's darkest ridge as brush segments 4-10.5 px long, with uneven width (0.95-1.6 px plus jitter) and alpha. The breaks are 0.9-1.6 px, and T5's softer line shows through them, so they never become pale holes.
   - The line gets darker and slightly wider over the outer third, in colour #5A3634 at the inner end to #241010 at the outer end.
   - Mean column minimum L, T5 against E1:

     | stretch | T5 | E1 |
     |---|---|---|
     | inner (x 976-995) | 123.7 | 119.4 |
     | middle (x 995-1015) | 37.7 | 46.6 |
     | outer third (x 1015-1026) | 30.0 | 29.6 (E2 30.7) |

   - The middle reads slightly lighter because the iris's lower glow now reaches the lid. In the outer third the ridge row itself is darker than T5: L 23-27 against 29-33 at x 1014-1024.
4. **Right eye lower edge.**
   - The iris paint fades out 1.4-2.6 px above the lower contour, so T5's contour shows.
   - Mean L over x 895-905: y 357 is 29.5 in T5 against 31.2 in E1 and 31.3 in E2; y 358 is 58.6 in all three.

## Making the eyes belong to his face
- **Sclera.** T5's own shaded sclera, recoloured by its luminance:
  - shadows go to cool grey-mauve #8E7F8E instead of T5's teal-grey, and lights to warm white #ECE3E2, at 72%;
  - extra shade sits under the (new) lid edge and toward both corners;
  - a warm pink #DA948F caruncle sits at each inner corner.
- **Catchlights.** The big rounded-square block is gone. In its place is one small soft catchlight in the same spot: a core about 3 px across, #FFF2EF, with a pink falloff halo. It moves down with the lid in E2. The soft pink lower catchlight #E9A6B0 stays, in both eyes; his right eye's is dimmer because it sits in the fringe shadow.
- **Upper lid line.** T5's own tapered stroke is kept, with no crisping, no slab and no halo:
  - low-frequency warm-brown value changes run along its length;
  - the inner end is a little lighter and the outer third deeper.
  - **Lashes.** His left eye has 4 irregular clumps on the outer third (two of them doubles). They have wedge bases, are uneven in length (3.6-8.4 px; E2 adds 1.4 px) and in spacing (x 1030, 1034, 1043.6, 1048.9), and curve outward. His right eye has one flick beside the lock. There are no comb serrations.
- **Iris.** All the parts are kept, but softened and darker so that they match T5's values:
  - limbal ring, lid shadow and lower glow;
  - 24 soft fibres, a broken collarette and 3 soft flecks;
  - a tall-oval pupil, widened 0.35 px so it does not read as a slit.
  - The whole layer is softened with a blur of about 0.47 px at 1x.

  Mean colour, T5 against E1 v3 (old E1 in brackets):

  | region | T5 | E1 v3 | old E1 |
  |---|---|---|---|
  | left iris, top | (51,11,18) | (42,9,15) | (73,21,30) |
  | left iris, middle | (86,15,25) | (79,13,26) | |
  | left iris, bottom | (125,38,54) | (140,31,51) | (161,39,61) |
  | right iris, middle | (70,11,20) | (65,13,23) | (91,26,38) |

- **E2 extras.**
  - The wing extends T5's own tip into a feathered needle point that stops at x 1058.3, before the sideburn.
  - A rose-mauve #B77E8C wash (about 36% on his left eye, 28% on his right) sits on the mobile lid, densest at the outer third, with a Gaussian blur of about 1.25 px at 1x. It is masked off the line itself.
  - A 15% wash runs under the outer lower line.
  - The 1 px lower-lid lift from EYES_SPEC was **not** applied: it falls exactly on the outer-lower corner, which is defect 1's area.

## Measurements against T5 (1x, `measure3.py`, same rules as round 2)

| | eye | upper / lower edge at iris centre | mean height over iris columns | opening x | iris width | iris centre x |
|---|---|---|---|---|---|---|
| T5 | L | 328 / 350 | 20.94 | 971-1035 | 35 | 1002.0 |
| E1 | L | 329 / 349 | 20.13 | 974-1035* | 35 | 1003.0 |
| E2 | L | 332 / 349 | 17.61 | 974-1035* | 35 | 1003.0 |
| T5 | R | 338 / 358 | 19.24 | 879-914 | 36 | 898.5 |
| E1 | R | 339 / 358 | 18.52 | 879-914 | 35 | 899.0 |
| E2 | R | 341 / 358 | 17.58 | 879-914 | 34 | 898.5 |

- **Iris spacing.** T5 103.5, E1 104.0, E2 104.5. The painted iris and pupil ellipses are round-2 geometry, unchanged, so gaze and iris position hold within ±1 px.
- **E1.** Every edge is within ±1 px of T5, and the mean height is within 0.8 px.
  - \* The opening's inner end reads 974 only because the new pink caruncle pixels are too saturated for the measure's sclera rule. The lid lines at the inner corner are T5's own.
- **E2 lid lowering.**
  - Applied, from `info_E2.json`: mean 2.57 px (max 3.0) over the left iris columns, and mean 2.33 px (max 2.8) over the right iris columns. It tapers to 0 at the inner corners and to about 0.6-0.25 px at his left outer corner and wing.
  - Measured on the stroke's top edge (L=110 crossing): left 1.8-2.9 px, right 2.4-2.75 px over the iris.
  - So both eyes are about 2.5-3 px heavier than T5 over the iris, and matched between them. The opening only gets smaller, never larger.

## Looked at
- At 1x, 2x, 4x (Lanczos), 8-14x (nearest) and at full-figure size (900 px and 400 px); see `eyes_v3_sheet.jpg`.
- At 4x the eyes now read as painted on the face: soft iris, small catchlight, T5's own tapered lid line and shaded sclera.
- E2 reads half-lidded, bored and smug at 2x and at 900 px. Neither variant reads wide-eyed or glossy.

## Still open
- The lash clumps are a close-up detail; at 400 px they only make the outer corner a little spikier.
- The E2 wing is about 2 px longer than T5's tip, not the 5 px in the spec, because the sideburn starts at x ~1059.
- His right eye's single lash flick sits next to the lock. At 8x and above it reads as a fine stroke.

## Fix round 1 (checker must-fix: E2 right-eye lash flick notch)
- **Changed: E2 only, 6 pixels** (x 883-886, y 335-336). Script: `work/fix_flick.py`. The pre-fix copy is `work/eyes_E2_before_flickfix.png`.
- Each pixel was blended toward the lowered lid's own ink, the mean of (883,336), (887,337) and (887,336), about RGB(38,24,22).

  | pixel | L before | L after | change |
  |---|---|---|---|
  | (885,336) | 110 | 32 | pale notch in the lid top row filled |
  | (886,336) | 97 | 35 | pale notch in the lid top row filled |
  | (885,335) | 144 | 58 | flick root joins the lid |
  | (886,335) | 67 | 51 | flick root joins the lid |
  | (884,335) | 125 | 95 | ragged grey edge smoothed |
  | (883,335) | 88 | 81 | ragged grey edge smoothed |

- The lid top row at y 336 is now continuous dark (L 20-41) from x 882 to 888. The flick (885-886,334, L 105/108, left untouched) rises straight out of the lid edge with no pale gap.
- E1 is unchanged. Its flick needed no fix.
- **Locked pixels re-checked.**
  - E1: 2748 px differ from T5 (bbox x 877-1057, y 319-361).
  - E2: 3784 px differ from T5 (bbox x 877-1058, y 313-361). This is the same count and bbox as before: the 6 pixels were already inside the changed set.
  - Both are 1936x2903 RGB with no metadata. Size, opening, gaze and lid lowering are unchanged.
- **Looked at.**
  - 24x nearest before/after: `check/Rflick24x_before_after.png`.
  - 4x Lanczos before/after: `check/Rflick4x_before_after.png`.
  - New crops: `check/Rflick16x_fix_new.png`, `check/Rflick8x_fix_new.png`, `check/both4x_fix.png`, `check/face2x_fix.png`, `check/face1x_fix.png`.
  - At 4x the pale nick is gone and the flick reads as one dark stroke off the lid. At 2x and 1x nothing else changed.
- `eyes_E2_4x.png`, `eyes_E1_4x.png` and `eyes_v3_sheet.jpg` were regenerated with `work/sheet3.py`.
