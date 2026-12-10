# Taylor Rae Boyd: turnaround v2 (revised face)

All paths below are under
`/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/v2/`
unless they start with `/`.

## In short

- **Clothed turnaround: done.** It uses the revised face you approved: front, his left, back and his right on one sheet, `SHEET_clothed_v2.png`.
- **Nude turnaround: not made.** No nude view passed review, so `SHEET_nude.png` and `final/nude_*.png` do not exist. The reason is below, under "Nude set: not built".
- **This assembly step cost nothing.** It used no image-model calls. The whole v2 round used 26 image calls, about 1.21 USD.

---

## What changed in his face, and why

On 8 Dec you asked us to "slightly alter the eyes and head shape" so the face reads clearly as an adult man. Before that, every reviewer had judged the old face borderline: a short doll-like lower face, a small pointed chin, big round eyes, a pout, a heavy blush and no Adam's apple. The body already read adult.

The change is slight on purpose, and he is still clearly the same character. Full details and measurements are in `FACE_CHANGES.md`. The front image is the main change:

| | Before | After |
|---|---|---|
| Eyes | big and round-ish | narrower almond with a heavier upper lid and a visible crease. About 28% less iris shows. Still plum-violet, with the same winged liner, rose-mauve shadow and lashes |
| Lower face (nose tip to chin) | 88 px | 97 px (about 10% longer). Mouth to chin is about 18% longer |
| Chin and jaw | small pointed V, soft jaw | firmer, slightly squared chin, and a straight jaw line with a defined angle |
| Cheeks | round and full | narrower, with a hint of cheekbone |
| Neck | 99 px wide at the choker, no Adam's apple | 112 px wide, with a faint Adam's apple |
| Blush | strong | lighter, still there, freckles kept |
| Mouth | small pout | relaxed and closed. No teeth, fangs or smile |

**What stayed exactly the same:** his hair (warm off-white, the black fringe over his right eye, the crimson lock above his left temple and the long white-to-crimson strand), brows, freckles, the 2 moles under his left eye, every piercing, the choker, the deadpan expression, the head tilt and the art style.

**Side views:** the same changes were made in profile:
- His left: the lower face is about 8% longer and the mouth-to-chin distance about 21% longer (`clothed_hisleft/NOTES.md`).
- His right: the lower face is about 7% longer (`clothed_hisright/NOTES.md`).

In both, only the face, jaw and throat changed. The ears, hair and body are the old pixels.

**Back view:** unchanged, because no face shows from behind.

**Your reference images:** they were used only as written notes on what makes a face read adult (`face/ADULT_CUES.md`). Only 3 of the 10 were used: 01, 07 and 09. The others were skipped because they read young, or had school-uniform styling, or were explicit. No reference was given to the image model, and no other character's face was copied.

---

## Files

| File | What it is |
|---|---|
| `SHEET_clothed_v2.png` | 4250 x 2856. Front, his left, back and his right on one grey canvas, with guide lines and labels. Every view is at full resolution |
| `final/clothed_front_v2.png` | The new canon front (1664 x 2496). It is pixel-identical to the old front outside the head box (x 655-1033, y 254-605) |
| `final/clothed_hisleft_v2.png` | His left, with the new face. Only x 604-807, y 270-547 changed |
| `final/clothed_back_v2.png` | His back. This is a byte-identical copy of the old `turnaround/final/clothed_back.png`, renamed to match the set; no face shows from behind |
| `final/clothed_hisright_v2.png` | His right, with the new face. Only x 784-1077, y 240-545 changed |
| `final/face_before_after.png` | Old head next to new head, at 1:1 and as an enlarged close-up |
| `final/_front_v2_diffmask.png` | Shows which pixels of the front changed |
| `drive/` | Small JPEG copies for Drive (quality 88, longest side 2000 px or less), all between 0.18 and 0.36 MB: `SHEET_clothed_v2.jpg`, `clothed_front_v2.jpg`, `clothed_hisleft_v2.jpg`, `clothed_back_v2.jpg`, `clothed_hisright_v2.jpg`, `face_before_after.jpg` |
| `FACE_CHANGES.md`, `clothed_hisleft/NOTES.md`, `clothed_hisright/NOTES.md` | What each step did, and how |
| `nude_front/NOTES.md`, `nude_hisleft/NOTES.md`, `nude_hisright/NOTES.md`, `nude_back/NOTES.md` | Why no nude view was made or kept |
| `_assemble/sheet_v2.py`, `_assemble/check/` | The sheet script and my review crops (all clothed) |

## How the sheet was put together

I used the same method as the first sheet (`turnaround/TURNAROUND.md`):
- **Measuring:** the top of the hair (crown) and the boot soles were measured with the same figure mask.
- **Alignment:** all four views were already aligned, so nothing was rescaled. Crowns are at y 71-72 and soles at y 2452-2453, so the heights are within 2 px of each other. The v2 edits only changed pixels inside each head box.
- **Background:** each figure was pasted with a soft-edged silhouette onto the views' own background grey (RGB 178, 176, 174).
- **Guide lines** (taken from the v2 front):

  | Guide | Row (y) | Note |
  |---|---|---|
  | crown | 72 | |
  | chin | 508 | was 501 on the old front; the longer chin moved it down 7 px |
  | shoulder | 552 | |
  | waist | 905 | |
  | crotch | 1302 | |
  | knee | 1655 | |
  | sole | 2453 | |

The nude sheet's barefoot alignment was never needed, because there were no nude views to align.

---

## Nude set: not built

**No nude view passed review, so none was delivered.**

| View | What happened |
|---|---|
| Front, his left, his right | No image calls were made. Each reviewer judged that the revised face is better close up but still reads borderline at full-body scale: a small, soft head, eyes that are still fairly big, blush, and a petite 5'2" frame. They would not make an explicit nude while the age read is in doubt. |
| Back | It was generated (7 image calls, about 0.24 USD). The reviewer then failed it and deleted it. The reasons were the same face concern (it is the same character), plus missing male anatomy and a glossy pin-up look on the seat. |

**Reviewers disagree, depending on scale:**
- The three face reviewers looked at the face close up. They judged it clearly adult, about 21-22.
- The four nude reviewers looked at the whole figure. They judged it borderline.

When there is doubt about how old a figure reads, the rule is not to make the nude. So the clothed v2 views are the body reference for now.

---

## Known flaws, per view

**Front v2**
1. The neck is still about 13% thicker than the old canon (112 px against 99 px).
2. The choker sits about 20 px lower than on the old front, because the chin is longer.
3. The long strand hangs about 25 px clear of the choker end. On the old front it was about 40 px.
4. The canon outfit's open fly with a small tuft of pubic hair is unchanged. See "What still needs you", point 4.

**His left v2**
1. At 3-4x zoom there is a small stepped zigzag in the throat outline, between the jaw corner and the choker.
2. The background just in front of the face is about 1-2 levels lighter. It is invisible at normal size.
3. The face skin is a little paler than the neck skin.
4. The Adam's apple is subtle, because the long strand hangs in front of the throat.
5. Still open from the first review (these areas were not touched in v2):
   - the hand rests on the seat instead of hanging in the A-pose;
   - there is no profile bulge, while his right has one;
   - the midsection sits about 30-60 px lower than in his right;
   - the strand lies over the choker.

**Back (unchanged)**
1. The choker is now further from the front's. It sits roughly 65-70 px higher than the v2 front's choker (about 2.8% of his height). Against the old front the gap was about 50 px.
2. The neck width is the old one.
3. Still open from the first review:
   - the strand starts right under the ear hoop;
   - the upper-helix ball is grey instead of black;
   - the nape shadow band is wide;
   - the jeans look slightly wet or leather-like;
   - there is a faint pink blotch in the background (the sheet hides it).

**His right v2**
1. The Adam's apple barely shows (only about 15 px of throat is visible).
2. The neck outline steps slightly where it meets the front end of the choker.
3. The cheek has slightly fewer freckles.
4. The nose is slightly longer and more pointed.
5. The eye and nose sit about 6 px higher than before.
6. The lower face grew about 7%, against about 10% on the front.
7. The choker sits roughly 45-55 px higher than the v2 front's.
8. Still open from the first review:
   - the hand hangs in front of the hip;
   - the top third of the ear is bare;
   - the navel skull faces the viewer.

**All views**
- The two side views still do not mirror each other: torso height, hands and bulge differ.
- The choker heights now differ more than before, because the front's choker moved down.

These are drawing-consistency issues. None of them changes who he is.

---

## Spend

| Item | Calls | Cost (USD) |
|---|---|---|
| This assembly step | 0 | 0 |
| Face revision (front) | 14 | 0.71 |
| His left face | 2 | 0.10 |
| His right face | 3 | 0.15 |
| Nude back (result deleted) | 7 | 0.24 |
| **v2 total** | **26** | **about 1.21** |

- The v2 total is well under the roughly 8 USD budget for this round.
- The same log also shows 14 calls (0.71 USD) in this period for a separate piercing-detail job, which is not part of the turnaround.
- Tool status now:
  - 143 image calls logged in total, 140 of them OK;
  - about 6.82 USD spent through this tool in total;
  - last known balance 46.46 USD, at the last call at 18:39.
- The balance also powers his phone brain, and that use is not in this log.

---

## What still needs you

1. **The nude set.** No nude was made, because the reviewers found the slight revision reads borderline at full-body scale. You can:
   - keep the clothed v2 set as the reference, or
   - decide on a further adult revision of the face that is judged at full-body scale, not only close up.

   Even then, the nude set would get a fresh review. It would not be automatic.
2. **His phone avatar still has the old face.** The phone rig's face and expression plates were built from the old front. If the v2 face is now canon, those plates need redoing from `final/clothed_front_v2.png`.
3. **The chest question is still open.** You said "AA, subtle", but the picture shows a fuller small, soft chest under the shirt. All the turnaround views keep the picture's chest. Your mind/persona text now says "a small A-cup chest that isn't flat", so the words and the picture should be settled together.
4. **The open fly on the front.** The canon outfit shows the fly folded open with a small tuft of pubic hair, on every sheet. Earlier reviewers flagged this as already a little explicit for a general reference sheet. A closed-fly version for everyday use is an option if you want one.
5. **Optional touch-ups for consistency:**
   - a small back-view fix (choker height and neck width);
   - the side-view mirror fixes listed above.

---

## Final check: nude-looking files under v2

I opened each final image: the sheet, the 4 singles and the before/after. All are clothed.

I then checked every image file under `v2/`:
- **The 21 full-size images (1664 x 2496):** below the head (from y 620 down), each is identical to one of the clothed views. The only exception is the diff mask, which is a black-and-white map.
- **The 2048 px and 1280 px work files:** clothed head-and-shoulder crops from the face edits.
- **The image log:** the only calls under `v2/` that used the image model for nudes were the 7 for the back. Their outputs, upscales and the crop edit are deleted.

**Nude images of Taylor under `v2/`: none.**

These leftovers come from the deleted nude back. They show no face, no buttocks and no genitals:
- `nude_back/work/r2_upper.png`: the clothed back next to two bare upper backs, from behind, cut at mid-back.
- `nude_back/work/neck_grid.png`: the clothed back next to a bare upper back, from behind, with a grid.
- `nude_back/work/feet_r2_p4_up_y1900.png`: the lower shins and bare feet only.

They can be deleted at any time; nothing needs them.

**Reference thumbnails** (`face/r1/work/refthumbs/`, 7 files) come from your references 01, 07 and 09. They are clothed, adult-reading third-party characters, and none of them shows Taylor.
