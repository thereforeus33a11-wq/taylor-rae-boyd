# Detail pass result: T6 (skin/body detail from candidate A + eye variants E1/E2)

## Files (all in new_body/detail/)
- `T6_E1.png`, `T6_E2.png`: 1936x2903 RGB. Each is cand_A with E1's or E2's eye regions put in. Only the IHDR, IDAT and IEND chunks are present, so there is no metadata.
- `detail_before_after.jpg` (2400x4995, quality 92): T5 next to T6_E1 as full figures, then matching close-ups of the face, shoulder and arm (image left), and abdomen.
- `eyes_options.jpg` (2400x3789, quality 92): the eyes at 4x, labelled "Now", "E1 · more detail" and "E2 · more detail + his look". Below them are the three faces at portrait size: cand_A (T5 eyes), T6_E1 and T6_E2.
- Code: `T6work/compose.py` and `T6work/sheets.py`. Join check: `T6work/join_check.png`.

## How T6 was composed
- Inside the eye masks (`E/work2_E{1,2}_m1.npy`, the feathered masks behind eyes_E1/E2), cand_A's pixels are exactly T5's: 0 px differ. So T6 takes E's pixels wherever the mask is above 0, and cand_A's everywhere else. E's own feathered blend toward T5 is kept, and nothing is re-blended.
- Checks:
  - T6_E1 differs from cand_A in 4,375 px. These are exactly E1's changes, all inside x 878-1058, y 307-364.
  - T6_E2 differs from cand_A in 4,617 px, again exactly E2's changes.
  - In both, the 198,455 px that cand_A changed are untouched.
- Freckles and flush: at 4x, the freckle band starts below the lower lash line and the cheek flush sits under it. There is no seam, step or halo where the eye masks end (`T6work/join_check.png`).

## What was taken from each reference, and how it was applied
The two owner references were used as words only, through SPEC.md. They never went to a model, and no sheet contains them or crops of them.

**ref1: skin, freckles, flush**
- **Skin.** ref1 has a flat warm peach base with soft, airbrushed, warm (coral/rose) shadows, a matte surface and tiny cream glints.
  - Applied in code to all body skin: the shadows were remapped warmer and lighter toward #ecbfae and #dc9888 and their edges softened.
  - His base tone was kept, so his body is still as pale as his face. No grey or mauve is left in the shadows.
  - Two tiny cream glints were added: one on the lower belly, one on the forearm.
- **Freckles.** ref1 has terracotta dots (#f0a08c, #de877d, #bd6763) of 3-5 px, in a band across the nose bridge and upper cheeks that fades at its edges.
  - Applied in code: 30 face dots in the band under the lower lids, across the bridge and onto both cheeks. Each has its own size, opacity and edge softness, and they pass under his hair strands.
  - 27 body dots: on the upper arms by the sleeve hems, the sides of the neck, the sternum notch, and one on the back of each hand. None on the belly.
- **Flush.** ref1 has soft pink-coral (#f08a80) discs. On him it is at about 60% of ref1's strength (12-22%): cheeks, nose bridge and tip, ear rim and lobes, elbows, wrists, knuckles, finger joints, fingertips, the lower-belly fold and the hip points.
- Not taken from ref1: her face, eyes and eyeshadow, hair, jewellery, clothes or pose.

**ref2: body line work and abdomen depth**
- **Line work.** ref2 has thin warm grey-brown lines, two weights, and form carried by shading.
  - Applied: a Seedream edit from a word prompt (T5 was the only input image), composited only on the arm, abdomen and neck/collar skin, with each region's colour matched back to T5.
  - The body lines were evened toward the head's line colour, #43191a. The body-to-head line-width ratio went from 1.15 to 1.01.
- **Abdomen.** ref2 has a soft-defined belly, not a six-pack. Applied:
  - a deeper navel: dark interior, shadow under the upper rim, lighter lower rim, warm halo;
  - a contact shadow and a drop shadow for his ring, whose metal is unchanged;
  - a shade band under the tee hem and a crescent highlight under the navel;
  - gentle, broken V-line hints at 18% that run under his hip tattoos.
- Not taken from ref2: her face, outfit, chest or bust, mole, charm, or anything below the waistband. His chest stays flat under the tee, and 0 px changed in the chest/tee box.
- Hard-protected: eyes (in cand_A), metal, tee, jeans, belt, cuffs, choker, nails, tattoos, the grey outline and the background. Silhouette and body widths are identical to T5, and the head count stays at 7.997.

## Eye variants
The references were not used for the eyes. Image-model tries (seedream, qwen, grok) all changed his eye shape or gaze, so no model pixels were used. Both variants were painted in code on T5's own eye geometry.

**E1 "more detail"**: the same eye, finished.
- Iris: dark limbal ring, lid shadow, crimson body with a brighter lower pool, soft radial fibres, a broken collarette and flecks.
- Pupil: a crisp tall oval, not a slit.
- Catchlights: a sharp white one at the upper right and a soft pink one at the lower left.
- Sclera: warm, with a mauve shadow under the lid and a pink inner corner.
- Lids: a crisper upper lash line with lash clumps on the outer third, and a broken lower line with a few small lower lashes.
- Unchanged: size, gaze, iris position and red, all within ±1 px of T5.

**E2 "more detail + his look"**: E1 plus an attitude change from Taylor_ID.
- A heavier half-lid: the upper lid sits about 2.7-3 px lower over the iris, so the opening is about 10% lower ("bored even when you aren't").
- A sharp wing to a needle point and a rose-mauve wash on the lid.
- Lashes 1.6 px longer, and a 1 px lift of the lower lid at the outer tail (the smirk).
- The eyeball, iris and gaze are unchanged.

## Checkers' notes
There is no separate reviewer verdict file in detail/.

**From the pick review of candidate A (must-fix list, all done in A fix round 2):**
- The oversized cheek freckles were reshaped.
- The V lines were softened from scratch-like dashes.
- The cool rim light was removed: 0 skin pixels are cooler than T5.
- T5's near-black edge pixels were restored.
- Hand flush was added.
- The clear zone round the nostril stud was tightened.

**Still open in A:**
- The forearm shading is smoother than T5's cel planes.
- The elbow crooks look slightly smudgy at 4x.
- The neck strokes are straight and reddish, with no true S-curved collarbone stroke (most of that area is under the tee).
- Body contours are evened in colour and coverage only, not redrawn as vectors.

**Eye build, still open:**
- The E2 strand foot shows faint edges at 4x and above.
- His right iris is redder and more detailed than T5's.
- The E2 wash is subtle at full-figure size.
- The wing is only 2-3 px longer, not 5 px, because the sideburn is protected.

**My own look at the sheets:**
- At portrait size both variants read clean and crisp. The catchlight and lid line carry, and E2 reads clearly more lidded and winged.
- At 4x some hand-painted edges show:
  - His right eye (under the fringe) has a blocky, squared dark band with a notch where the strand crosses, worst in E2, where it leaves a small grey patch.
  - His left eye has a hard vertical black edge at the bottom of the outer closing stroke.
  - The lower lid line on his left eye looks slightly smudged/doubled.
- These are close-up-only issues and do not show at full figure.
- In the before/after sheet, the freckles, flush and navel depth are clearly visible. The arm and line changes are subtle at full-figure scale.

## Spend
All calls went through vimg.py and are logged in detail/spend.jsonl.

| Job | Calls | Cost (USD) |
|---|---|---|
| Candidate A (seedream + qwen) | 2 | 0.141 |
| Candidate B | 3 | 0.241 |
| Eyes (3 models x E1/E2; none used) | 6 | 0.482 |
| **Total** | **11** | **0.864** |

- Lowest balance seen: 28.92 USD (floor 25).
- This compose/sheet step made no model calls and spent $0.00.

## Canon text, from SPEC.md section 9
- Pale, warm skin rendered smooth and matte, with soft-edged peach shadows. No grey in the shading.
- Terracotta freckles across his nose bridge and upper cheeks, plus a light scatter on his neck, shoulders,
  collarbones and upper arms that fades out at the edges.
- A light pink-coral warmth on his cheeks, nose tip, ear rims, knuckles, fingertips, elbows and the points of his
  hips. It is subtle, never a full blush.
- Clean, fine line work with soft definition: collarbones, wrist and knuckle creases, and gentle hip lines that
  curve down toward his belt.
- A soft, lightly defined belly: a shallow centre groove to a deep navel around his ring, and a rounded lower
  belly that rolls into full hips. He is curvy and toned, never bulky.

## Canon text, from EYES_SPEC.md section 7
**E1 "detail"**
- Red eyes with depth: a dark limbal ring, a crimson body that glows brighter at the bottom, a fine inner ring and radial fibres, and a crisp tall-oval pupil.
- One sharp white catchlight at the upper outer pupil, plus a soft pink one low and inside.
- A thick warm-black upper lash line with clumped lashes on the outer third and a short pointed tip. The lower line is thin and broken, with a faint wet waterline.
- Same eyes, same lids and same level gaze as always, just finished.

**E2 "his look"**
- Everything in E1, with a heavier, half-lidded upper lid that sits low over the iris: bored even when he isn't.
- A sharp black wing flicked up from the outer corner, and a rose-mauve wash on the lid, deepest at the outer corner.
- The faintest lift of the lower lid at the outer corner, the smirk reaching the eyes.
- Same size, same red, same gaze. The difference is attitude, not anatomy.
