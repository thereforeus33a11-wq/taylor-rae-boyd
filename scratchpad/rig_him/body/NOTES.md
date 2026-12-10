# rig_him/body: body base, touch regions, masks

Source of truth: `venice_help/him/him_front_Apose.png` (1664 x 2496, md5 9fa1cbe291c218a381587a751c89ff5b).
No other image was used as an input. Sides: his right = image-left.
Nothing under /home/user/kyoko-agent/ was written. I only read `taylor/live/js/{rig,body,main}.js` and `taylor/live/rig/rig.json`.

## Outputs

| File | What |
|---|---|
| `body.png` | The canon front at full size (1664 x 2496) with the jeans fly closed. |
| `regions.json` | Touch regions in body.png pixels. Same schema and check order as the old rig.json `regions`. |
| `masks/*.png` | Full-size 8-bit masks (255 = in): `hair`, `hair_white`, `hair_black`, `hair_crimson`, `skin`, `head`, `neck`, `chest`, `column` (head, neck or chest), `column_rgb` (R head, G neck, B chest), `figure` (not background). |
| `review/` | Before/after crops of the fly (`fly_before_after.png` at 1:1, `fly_before_after_2x.png`), `fly_region_outline.png` (the edited area in cyan), `body_small.png`, `regions_overlay.png` (boxes, arm capsules, navel circle), `regions_hitmap.png` (each pixel coloured by what `regionAt()` returns, in the real check order), `masks_hair.png`, `masks_skin.png`, `masks_column.png`. |
| `../tools/body_fly_draft.py`, `body_register.py`, `body_masks.py`, `body_regions.py` | The scripts. Each one rebuilds its output from scratch: `python3 ../tools/<script> body.png .` (the fly script takes the canon instead of body.png). |

The live app reads `"body": "body.jpg"`. I made only body.png, as asked. Whoever builds rig.json can convert it.

## 1. body.png: closed fly

**Result.** I closed the fly entirely on the machine (OpenCV/PIL). The two Venice tries were not used (see the table below).

- **Pixel identity.** 56,498 pixels differ from the canon. All of them are inside the edit mask, and 0 are outside it. They fall in x 657-1006, y 1010-1250 (checked with a diff against the canon). Everything else is the canon, byte for byte.
- **Edit region.** It starts at the new waistband top. It runs between the two old lapel fold lines (x about 657-687 on his right, about 997-1006 on his left), down to just below the old zipper rows and the pull tab (about y 1162-1250). This takes in:
  - the open V, which held skin and pubic hair,
  - both folded-out lapels with their plum inner facing,
  - the silver zipper teeth,
  - the slider and pull tab,
  - the lapels' cast shadow.
- **Feathering.** The feather always stays inside the region:
  - 1 px (crisp) where the waistband meets skin or background,
  - 3.5 px where the edge runs denim to denim.

**Step order.**
1. **Cover.** I filled the region with plain smooth denim. The fill is a normalised convolution of the median-filtered denim ring just outside the region: only dark pixels (Y 14-70), and nothing above the waistband line. It is clamped to the jeans' range, with faint grain. The result is `work/fly_covered.png`. No explicit content was ever sent anywhere: the only image sent to Venice was a crop of the covered-and-drawn version.
2. **Draw the closed fly** (supersampled 4x):
   - **Waistband top:** a quadratic curve from the left jeans corner (662, 1013) to the right corner (1003, 1027), lowest at the centre at y 1040. That is the line the waistband makes once both lapels fold back up and button. It sits about 35-45 px under the skull barbell, so it stays low-rise.
   - **Band:** 36 px deep, near-black (#242027). It has a lit roll under the top edge, thin lighter topstitch lines (about #544E5A) under the top and above the lower seam, and a dark lower seam with a lit lip.
   - **Button:** the canon's own brass button, cut out at (714.5, 1122.5), r 10, and moved to the closure at (836, 1058), with a soft drop shadow.
   - **Overlapping tab:** its end edge sits 14 px image-left of the button.
   - **Fly opening:** a line from x 836 down to 831 at y 1205.
   - **J-stitch:** a double stitch line on **his left** (image-right) panel at x about 873, curving into the opening at y 1205. This is standard men's jeans: left over right. It also matches the canon, where the button is on his right side and the buttonhole dot on his left flap.
   - **Centre seam:** continues from the fly bottom down to the canon seam on the bulge.
   - **Pockets:** both scoop-pocket arcs continue from where they met the old lapel ((689, 1112) and (990, 1142)) up to the band.
3. **Gloss pass.** Soft airbrushed grey streaks like the canon's wet-look sheen:
   - two highlights along the band, and the band's lower edge rolled into shade,
   - a 5 px soft cast shadow of the band on the panels,
   - one diagonal streak on each front panel, one along the placket,
   - a continuation of the canon's sheen wedge right of the old right lapel.

**How I read the lead's wording.** "Brass button on his right flap kept" means the same brass button stays and does the closing. Once buttoned it sits at the centre of the band, on his right-side button tab, with the J-flap on his left.

**Not changed:**
- **Skull barbell and moles:** both stay, along with the 7 navel moles. The mole at (754, 1021) is still above the band.
- **Bulge below the fly:** left as the canon; it is under denim.
- **Belly blush:** the upper part of the lower-belly blush still shows above the band. The rest is now under the waistband.

### Venice calls (all through vimg.py; costs are vimg.py's own estimates)

| # | Model | Input | Cost | Result | Kept |
|---|---|---|---|---|---|
| 1 | seedream-v5-5-edit, 2K | `venice/in_draft_crop.png`: crop x 452-1212, y 880-1450 of the covered + drawn draft (clothed, no skin in the fly). Prompt `venice/p1.txt`. | $0.051 | Not blurred, no violation. It re-drew folded-out lapels with a denim panel in the V, so it does not read as a closed fly. The waistband also dropped about 5 px. | No |
| 2 | seedream-v5-5-edit, 2K | Same crop. Prompt `venice/p2.txt` (flat closed fly, "no folded-back flaps, no lapels"). | $0.051 | Not blurred, no violation. The waistband, button and J-fly were nicely rendered, but it added bat-wing flaps under the band on both sides: the lapels again. My guess is that the old fold-rim lines it sees at both hips (canon pixels outside my region) push it toward lapels. A band-only hybrid was not clean, because its band is 3-5 px lower than mine and its lower seam would double up. | No |

- Total: 2 calls, about $0.10.
- The third allowed call was not used.
- The ledger balance after my last call was $52.85. Other jobs share the account; it read $51.17 when I finished.
- Both outputs were registered to the sent crop (`body_register.py`, ECC affine with the region masked; warp about 0.34 px). They are kept for reference as `venice/v1_*`, `venice/v2_*`, and compared in `work/cmp_draft_v2.png`.
- There were no refusals.

## 2. regions.json

Measured on his body from the figure and skin masks:

| Region | Value | Measured from |
|---|---|---|
| navel | (838, 985), r 55 | The skull barbell's silver pixels span x 805-871, y 966-1001. r 55 keeps it on the barbell and above the new waistband (y 1040). The old rig used r 110, which would swallow most of his short midriff. |
| stomach | [692, 848, 998, 1030] | The bare midriff from just under the shirt hem (centre about 835, lowest corner 886) to the waistband top. |
| face | [700, 315, 1010, 506] | Brows to chin (chin 501, choker top 507), most of both ears. The long strand next to his left jaw falls inside it; boxes can't separate them. If the face job sets a plate_box, the old rig used plate_box as `face`. |
| chest | [672, 506, 1016, 860] | Choker, neck base and shirt down to the hem. It stops at the inner edge of the upper arms (his right arm's inner edge is x 665 at y 800, his left 1011). |
| arm | r 55 | Upper arm is about 99 px wide. |
| arm lines | his right (660, 625) -> (555, 900) -> (442, 1062); his left (1025, 625) -> (1117, 900) -> (1233, 1062) | Shoulder, elbow, wrist. Below y 800 the arms are separate from the torso in the figure mask. Arm centre rows: 615/555/488 at y 800/900/1000 on his right, 1060/1117/1182 on his left. Elbows are level with the waist at y 900. The glove cuff starts about y 1075. |
| hands | [222, 1068, 482, 1292], [1190, 1068, 1452, 1292] | Gloves and fingers (figure: x 222-479 and 1195-1452, down to y 1290). |
| hair | [588, 60, 1072, 330] | Hair mask spans x 592-1064; the top spike is at y 70. |
| hairSides | [588, 330, 700, 530], [1010, 330, 1072, 530] | White side wisps and the shadowed nape tips on his right (down to y about 517), and the hair behind his left ear. |
| hips | [578, 1010, 1090, 1300] | Waistband to crotch; widest hips are about 502 px at y 1285. |
| leg | [470, 1290, 1192, 2455] | Legs and boots: figure x 473-1187, soles at y 2452. |

I checked every box on `review/regions_overlay.png` and `review/regions_hitmap.png`. The hit map runs a Python copy of `regionAt()` in the same order (navel, stomach, face, chest, arm, hair/hairSides, hips, leg), so overlaps resolve as on the phone:
- Shoulder caps and sleeves read as arm.
- Midriff reads as stomach.
- The navel circle sits on the skull.
- The closed fly reads as hips.

## 3. Masks and thresholds

All masks are made from body.png, so the closed fly is in them. Y = 0.3R + 0.59G + 0.11B.

### figure.png (not background)

- **Background test:** pixels that are neutral and mid-light (|R-G| < 9, |G-B| < 9, Y 140-205), flood-filled from the image border with 4-connectivity.
- **Why the hair survives:** every grey in his hair is pink-tinted (R-G 14-17), so the hair never passes the neutral test, and the fill stops at line art.
- **Clean-up:** open 3x3, keep pieces of 5000 px or more, fill holes up to 4000 px. The big gaps between arm and torso and between the legs stay open.

### skin.png

- **Test:** R-G >= 24, G >= 0.45 R, Y >= 70, inside the figure.
- **What each threshold does:**
  - R-G >= 24 keeps out the pink-tinted white hair (R-G about 16) and the background.
  - G/R >= 0.45 keeps out the crimson hair (G/R about 0.25).
  - Y >= 70 drops the dark maroon line art.
  - Freckles (G/R 0.58), blush (0.67), lips (0.59) and deep shadow #8E615A (0.68) all pass.
- **Clean-up:**
  - Open 3x3.
  - Keep pieces of 150 px or more, which removes the brass button.
  - Fill holes up to 260 px (moles, studs).
  - Subtract the hair mask: the hair's mauve-brown line art #7C605F passes the skin test.

### hair.png (white + black + crimson)

- **Where it can be:** only in the head zone, y < 625 and x 590-1100.
- **White:** R-G 0..32, |B-G| <= 14, Y >= 80, figure only.
  - The lit long strand is almost neutral (#F5F0F1).
  - The shaded hair is #9E8D91.
  - The nape tips in shadow are #79696F.
  - The background passes this colour test too and is removed by `figure`.
  - Pieces must be 400 px or more. That drops the nose glint, chrome glints and the two shoulder gloss spots.
- **Black panel:** Y < 48 and max-min < 14 (neutral near-black, #141313), as one piece of 1500 px or more.
  - Brows (#1F1110 is warmer), liner, studs, hoops and moles are all far smaller.
  - The choker and shirt are cut: no black below y 545, and none in the neck band x 780-925 below y 498.
- **Crimson:** R 85-200, G < 0.42 R, B < 0.5 R, pieces of 60 px or more. This catches the temple lock #761D21 and the strand tip #8E2025.
- **Eye cut:** the eye openings (sclera and iris, found only in x 735-936, y 330-410) are dilated 9 px and are never hair. The x limit matters: the near-neutral lit long strand beside his left eye (x about 949-958) passes the sclera test.
- **Joining the parts:** union, close 5x5 (fills the 1-3 px line art between strands and parts), fill holes up to 400 px, keep pieces of 200 px or more.
- **Checked on `review/masks_hair.png`:**
  - crown spikes,
  - black fringe over his right eye,
  - crimson temple lock,
  - the long strand, white then crimson down to (968, 598),
  - the shadowed nape tips on both sides.
- **Not included:** brows, eyes, piercings, choker, shirt.

### head.png, neck.png, chest.png, column.png

- **head:** the hair, plus everything in the figure above the choker top (y 505) inside the head zone, with holes filled (eyes, mouth, piercings). It includes the long strand and the nape tips that hang below y 505.
- **neck:** the figure from y 505 to 561 in x 787-913, without the hair or the head: the choker plus the shadowed neck strip down to the choker's cast shadow. The short neck strip above the choker (chin to y 505) belongs to the head.
- **chest:** the torso polygon, cut at the arms by straight lines from each shoulder top to the armpit (his right (665, 548) -> (698, 795), his left (1020, 548) -> (990, 790)). Its bottom is the shirt hem, found per column as the lowest dark (Y < 60) pixel in y 800-900, so it includes the hem fangs and the low left corner. Columns with no shirt there are not cut.
- **column:** head, neck or chest.

## Uncertain / for the lead

- **Waistband height and dip** (centre y 1040, 36 px band) is my call. If the lead wants it lower or higher, change `WB_C` / `BAND` in `body_fly_draft.py` and rerun. Everything downstream (masks, regions) can then be rerun.
- **Old lapel fold rims:** the thin lighter rims at both hips are left as canon pixels. They are outside the region, and removing them would expose a mismatch with the canon's tall hip waistband. They now read as side seams beside the front panels. At 2x a careful eye can see them.
- **Flat finish:** the closed fly is drawn in a flatter, cleaner style than the airbrushed canon denim, even with the gloss pass. At phone size it reads as part of the jeans (see `review/fly_before_after.png`).
- **Covered blush:** the lower-belly blush oval (a canon blush point) is now mostly under the waistband. Only its upper part shows.
- **hair_black.png** also holds the line art closed between hair parts. Use `hair.png` for the silhouette.
- **Eye cut and the fringe:** the cut takes a few pixels off the fringe tips right at his right eye.
- **Region boxes are coarse.** The long strand by his jaw counts as face. The background inside the side-hair boxes counts as hair. Touches between his legs count as leg. The old rig had the same trade-offs.
