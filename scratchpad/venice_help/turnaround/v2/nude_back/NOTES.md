# Nude back view (v2): independent review result, FAIL, and the file was deleted

**Verdict: FAIL.** `FINAL.png` has been **deleted**. So have the full-body nude work copies it could be rebuilt from (`work/r2_p3_gapfix4.png`, `work/final_half.png` and `work/final_zoom_gap_thumbs.png`). The review made no image-model calls and spent nothing.

## Why it was deleted rather than fixed
- **The face does not read clearly adult.** The back view shows no face, but it is a nude of the same character. I looked at the v2 face both close up and at full-body scale (`v2/final/clothed_front_v2.png`). The revision helps close up: a heavier lid, a longer chin and a hint of jaw. At full-body scale the face is still small and soft, with big violet eyes, blushed cheeks and a petite 5'2" frame. That is borderline, not clearly 20+.
- **The other three nude views stopped for the same reason** (`v2/nude_front/NOTES.md`, `v2/nude_hisleft/NOTES.md`, `v2/nude_hisright/NOTES.md`). One nude view out of four would not be a usable set, and it carries the same problem.
- This stage's rule is to delete the nude file, not fix it, whenever the face reads as anything other than clearly adult.

## What else was wrong (it would have failed on these alone)
- **Male anatomy is missing where it would show.** The thigh gap opens just under the buttocks, which is exactly where an adult man's scrotum would hang into view from behind. The gap was painted as empty background, so the figure has no sex characteristics at all. The spec asks for adult male genitals wherever they are visible.
- **Two large round white shine discs on the buttocks.** They are clearly visible, not the "very faint halos" described below. Together with a smudgy, dark heart-shaped patch at the top of the crease, they give the seat a glossy pin-up look. The spec asks for a neutral reference.
- **Minor:** pink heels (not on the blush map), long talon-like nails on the fingers, and strong shoulder-blade strokes.
- **What was right:** the hair is on the correct sides (black section image-right, crimson lock and long strand image-left), the ear piercings are the source's own pixels, there is no choker remnant, the outline at the hips, thighs and knees matches the jeans, and the body proportions are adult.

## What remains usable
- The clothed back (`turnaround/final/clothed_back.png`) together with the v2 clothed front and side views is still the body reference for the rig.
- The prompts and scripts below are kept as a record. The deleted base image is not, so `work/compose_final.py` can no longer rebuild the file.

---

## Earlier notes from the generation step (kept for the record; FINAL.png no longer exists)

# Nude back view (v2): notes

**Result:** `FINAL.png` (1664 x 2496), aligned to `turnaround/final/clothed_back.png`. He is fully nude from behind in the same A-pose, camera, scale, flat grey background and cel-shaded line art, with no choker. This is a neutral body reference, not a pin-up.

- **Head and hair are the source's own pixels.** Everything above y 456 is pixel-identical to the clothed v2 back (checked: `np.array_equal` = True). That covers the hair, the black section on the image-right, the crimson lock and the strand on the image-left, and all ear piercings. From y 466 down, the image model's nude body is used. The 10 px between is a soft blend. The cut sits just above the top edge of the choker (which starts at y 468), so no trace of the choker is left. Below the cut, the neck edges match the source within 2 px (775-855 vs 773-854 at y 472), and the strand matches within 1-2 px down to y 530.
- **No face is visible** in this view, so no head composite from the front was needed. The body reads clearly adult: adult shoulders, back, arms and hands, a narrow waist, wide hips, full thighs and adult feet, at the same 7.6-head build as the clothed views.
- **Between the legs there is only smooth skin and the closed buttock crease.** The crease runs down to the point where the two lower buttock contours meet. Below that is a small flat shadow where the inner thighs meet, then the narrow thigh gap opens with a rounded top at y about 1288 (the clothed back's gap also opens at y 1300). No genitals of either sex are drawn. The spec allows this ("only smooth skin and the closed buttock crease").

## Calls (7, all succeeded, none refused or blurred; 0.24 USD; balance after about 46.46 USD)

| # | Call | Input | Prompt | Result |
|---|---|---|---|---|
| 1 | edit (nude model) | clothed v2 back | `p1.txt`: direct "remove the clothes", outline-preserving, explicit "no vulva, labia, slit" | **Rejected.** Hair mirrored (black section image-left, strand image-right). Heavy red blush on the buttocks. Seat 5% wider than the jeans. Female folds at the top of the thigh gap. |
| 2 | edit (nude model) | clothed v2 back | `p2.txt`: "turn the clothing into bare skin", same outline, **no genital words at all** | **Rejected.** Hair on the correct sides and silhouette within 1%, but a vulva-like shape at the top of a wide thigh gap, a glossy pin-up seat and muscle lines on the back. |
| 3 | edit (nude model) | clothed v2 back | `p3.txt`: p2 plus "neutral character-sheet reference", "modest seat filling exactly the jeans' outline, flat matte shading, no shine or blush", "inner thighs press together", "no muscle lines" | **Used as the base.** Hair on the correct sides, matte, seat inside the jeans' outline (253 vs 252 px at the hip), freckles and blush correct. Faults: tiptoe feet (heels raised), small female folds above the gap top, two round shine spots on the seat, faint shoulder-blade strokes. |
| 4 | edit (nude model) | clothed v2 back | `p4.txt`: p3 with "plain, neutral figure-drawing reference" | **Feet only.** Feet flat on the floor, heels toward the viewer. Faults: blotchy pink background, shine dots, the same folds in the gap, pink heels. |
| 5 | upscale 2x | output 3 | - | 1664 x 2496 base |
| 6 | upscale 2x | output 4 | - | 1664 x 2496 (only rows 1900+ kept: the feet) |
| 7 | edit (nude model), **the one groin crop edit** | 384 px groin crop of fresh output 3, enlarged to 768 | `p5_groin.txt`: paint the small rounded shape out as flat shadow skin, one crease line down to the gap top, remove the shine spots | **Rejected.** It removed the shine spots but drew the same small pouch with a centre line again, and it re-framed the crop. Not used. |

## What failed, and how it was fixed

- **Female anatomy in the thigh gap (all 5 nude edits, and all 8 in the first back pass).** The image model reads this silhouette (narrow waist, wide hips, round seat) as female. It fills the top of the thigh gap with folds every time, whether the prompt names male anatomy, bans a vulva or names nothing at all. The one crop edit allowed (call 7) failed the same way.
  **Fix: a hand paint-over with PIL/OpenCV, no image model** (`work/fix_gap4.py`, applied to output 3). The fold shape (about 50 x 60 px at x 806-854, y 1234-1290) was inpainted with the surrounding inner-cheek shading. The two lower buttock contours were extended along their own curves (joined at x 774 and x 886) so they meet the crease at one point (830, 1266). Below that point is flat thigh shadow (167,129,122). The gap top was redrawn as a rounded arch (centre 829, top y 1288) that joins the existing gap side lines (x 817 and x 841) with vertical tangents, and it is filled with the gap's own grey. Everything is drawn at 4x and downsampled to match the anti-aliased line art. The result is in `work/final_zoom_gap_thumbs.png` (3x).
- **Tiptoe feet (output 3):** the lower legs and feet came from output 4. Its legs line up with output 3 within 2-5 px, and the two are blended over rows 1960-2040 (lower shins).
- **Seat shine:** the crease-top shine and the two round shine spots were inpainted, keeping about 15% of each.
- **Pink heels (from output 4):** pulled about 70% back to the foot's own skin tone. Heels are not on the blush map.
- **Thumbnails:** both thumbnails came out as long talons (about 52 px; canon thumbnail about 27 px, "medium-long"). They were shortened to about 28 px, anchored at the nail base, and the old tips were replaced with background.
- **Background:** the clothed figure was removed from the source background (row-wise fill plus matching grain), and the nude body was composited over it with a 1 px feathered edge. That leaves the background the source's own outside the old clothing area.

## Checks on FINAL.png

| Check | Source (clothed back) | FINAL |
|---|---|---|
| Size | 1664 x 2496 | 1664 x 2496 |
| Crown | 73 | 73 |
| Sole | 2453 (boot sole) | 2443 (bare sole; 10 px / 0.4% higher, without the platform boots) |
| Width at y 1238 / 1274 (hips) | 505 / 505 | 504 / 512 |
| Width at y 1500 / 1655 (thighs, knees) | 440 / 434 | 442 / 431 |
| Thigh-gap top | y 1300 | rounded top at y 1288, side lines continue as before |

- Kept from HIM_DETAILS.md where it shows from behind: ear piercings (source pixels), black pointed nails on all fingers, freckles on the shoulders, upper back and arms, blush on both shoulder caps, the elbows and the fingers. Not visible from behind, and correctly absent: the face, the face piercings, the navel barbell, the nipples, the pubic hair, and the knee blush (which is on the front of the knees).
- Removed: crop top, jeans, gloves, boots, choker.

## Remaining defects (minor)

1. Faint shoulder-blade strokes and a spine line on the back. The spec asks for only a faint spine line. These read as a male back, but they are a little stronger than "faint".
2. The two seat shine spots still show as very faint round halos.
3. The feet show the toes peeking out on the outer sides (feet slightly turned out), and the heels keep a light pink.
4. The bare soles sit 10 px (0.4%) above the boot-sole guide row.
5. The hair nape tips below y 466 and the strand below y 466 are the image model's redraw. They align with the source within 1-2 px.
6. Inherited from the source: the faint pink blotch in the background at about (350, 1900), the lighter band at the right and bottom frame edges, and the elbow blush on the backs of the elbows.

## Files

- `FINAL.png`: the result.
- Prompts: `p1.txt`, `p2.txt`, `p3.txt`, `p4.txt`, `p5_groin.txt`.
- `work/r2_p3_gapfix4.png`: output 3 upscaled, with the gap paint-over (the body source of FINAL).
- `work/feet_r2_p4_up_y1900.png`: output 4 upscaled, rows 1900-2495 only (the feet source of FINAL).
- `work/compose_final.py`: rebuilds FINAL.png exactly from those two files and the clothed v2 back (`python3 work/compose_final.py OUT.png`; verified pixel-identical). `work/fix_gap4.py` is the gap paint-over. `fix_gap.py` to `fix_gap3.py`, `compose.py` and `compose_b.py` are earlier iterations.
- Inspection: `work/final_half.png` (half size), `work/final_zoom_gap_thumbs.png` (gap at 3x, thumbs at 2x), `work/neck_grid.png` (source vs nude neck with a 20 px grid), `work/r2_upper.png` (source vs outputs 3 and 4, head and shoulders).
- **Deleted on purpose:** the raw outputs 1-4, their full upscales, the groin crops and the call-7 output, and every inspection crop showing the thigh gap before the fix. They all show female anatomy, which is never allowed for him, and none is needed to rebuild FINAL. Their prompts and results are recorded above.
