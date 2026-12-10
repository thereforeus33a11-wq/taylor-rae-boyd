# Candidate A: code-painted detail pass on T5 (10 Dec)

Base: `new_body/tall5/T5.png` (1936x2903). Spec: `detail/SPEC.md` (sections 1-8). Eyes are out of scope and are
byte-identical to T5.

## Files
- `detail/cand_A.png`: 1936x2903 RGB PNG. Its only chunks are IHDR, IDAT and IEND, so there is no metadata.
- `detail/cand_A_crops.jpg`: T5 (left) against A (right) for the face, the neck/collar and left arm, the abdomen
  and both hands, with labels.
- `detail/A/build_A.py`: the whole build, deterministic (seed 20261210).
  `detail/A/measure_A.py` → `detail/A/measure_A.json`. `detail/A/crops_A.py` makes the sheet.
- `detail/A/edit_sd1.png`: the Seedream edit (used). `detail/A/edit_qw1.png`: the Qwen edit (rejected).
  `detail/A/prompt_edit1.txt`: the prompt. `detail/A/work/`: masks. `detail/A/view/`: inspection crops.

## Method
1. **Image-model edit (body lines and abdomen depth only).** I ran `vimg.py edit` with T5 as the only input image
   and a word prompt written from SPEC sections 4-5 (the full text is in `A/prompt_edit1.txt`; it says "adult man",
   gives no age, and names no reference). I ran it on two models:
   - **seedream-v5-5-edit (2K): used.** It is pixel-aligned with T5 to within 0.2 px on the arms, hands, head and
     boots (phase correlation).
   - **qwen-image-3-pro-edit (2K): rejected.** It was shifted 5-25 px, and its belly and ring were worse.
2. **Composite, through feathered masks, of only the arm, abdomen and neck/collar skin from the edit.**
   - The masks are connected components of T5's skin (closed and hole-filled). They take in each region's own
     contour line, but never the grey outline, the tee, belt, cuffs, nails, choker, ring or tattoos.
   - Kept as T5 pixels:
     - the edit's invented hip-tattoo strokes and its small isolated dark dashes on the flanks;
     - a feathered band around the navel metal (the edit redrew the ring edges slightly differently);
     - both elbow crooks (the edit drew a hard V notch there; T5's crook shape is kept).
   - The edit's neck/collar strokes are used at 45%, with darkening capped (its sternum wedge was black). Its pale
     flank rim light is capped at +16 levels.
   - The edit's colour cast is removed per region: its base-skin median is matched to T5 in Lab.
   - The head, hands, tee, jeans, belt, boots and outline are not taken from the edit.
3. **Skin gradients (code), on all body skin including the hands.**
   - Shadows are remapped warmer and lighter. Lab L: 59→64.5, 69→74, 75→78. a/b move toward `#ecbfae` (main
     shade) and `#dc9888` (deep crease) at 80%.
   - The base values are left alone, so he stays as pale as his face (the median body Lab is within 0.5 of T5).
   - The shadow edges are softened with a normalised Gaussian of sigma 2.4, at 60%, held off the lines. On the
     hands it is 30%, so the finger and knuckle structure stays.
4. **Line evening (SPEC 8).**
   - For body lines, ink alpha is measured against the local skin, the ink colour is unmixed, and its hue is moved
     to the head's measured line colour (`#43191a`).
   - The coverage is then recomposited, eroded by about 0.5 px on the skin side of contour lines only. The side
     next to the grey outline is held, so no skin gap opens. Interior creases keep their weight.
   - There is no pixel-level morphological thinning, so tapers survive.
5. **Flush (code).** These are Gaussian-feathered discs and ovals of `#f08a80`, blended normally and limited to skin
   pixels.
   - **Face, 18-22%:** both cheeks, the nose bridge, the nose tip, the image-right ear rim and both lobes at the
     hoops. Everything sits below the eye boxes.
   - **Arms and hands:** the elbow points at 19% and the crooks at 13%. The wrists under the cuffs at 12%. The
     knuckles and finger joints at 14%, softly feathered. The fingertips by the nails at 17%.
   - **Belly:** one 10% wash at the navel, the lower-belly fold above the belt at 17%, and the hip points at 16%.
6. **Freckles (code).** They are supersampled 4x as soft anti-aliased ellipses. Sizes are lognormal, colours are
   `#f0a08c` / `#de877d` / `#bd6763`, and they are multiply-blended relative to the base skin.
   - **Face: 30 dots,** placed by Poisson-disc sampling in a band under the lower lids, across the nose bridge and
     onto both upper cheeks.
     - The band is densest at x ≈ 950 and gets smaller, lighter and sparser outward.
     - Two larger irregular dots and two tiny ones at the nose tip.
     - Clipped to skin, so they pass under the hair strands. 12 px clear discs around the nostril stud and the brow
       stud; nothing in the eye boxes, on the lips or on the fangs.
   - **Body: 27 dots in all.**
     - 9 on the left arm and 8 on the right, densest at the sleeve hem and fading by mid-forearm.
     - 5 on the neck sides below the choker and 3 at the sternum notch.
     - 1 tiny, light dot on the back of each hand. None on the belly.
7. **Abdomen details (code, on top of the edit).**
   - **Navel:** a warm deep halo, a near-black interior between the barbell ball and the ring bead, a shadow under
     the upper rim and a lighter lower rim.
   - **Ring shadows:** a contact shadow under the upper ball and a soft drop shadow 3 px under the ring. The metal is
     T5's pixels, and its anti-aliased edges take on the surrounding skin change in proportion to their skin
     fraction.
   - **Hem and lower belly:** a warm shade band under the tee hem and a faint crescent highlight under the ring.
   - **V lines:** gentle iliac lines in two tapered segments each (1.5 px, 40%), with a highlight ridge inside and
     warm shade outside, passing under T5's hip tattoos.
   - **Glints:** two tiny cream glints, one on the lower belly and one on the forearm.
8. **Hard protections at the end.** These are copied back from T5: the eye boxes, metal, the big dark objects (tee,
   jeans, belt, cuffs, nails, choker), the grey outline, the tattoos and the neutral background.

## Measurements (`A/measure_A.json`)
| Check | Result |
|---|---|
| **Eye boxes** (x 862-946 / 952-1068, y 276-372; eyes, lids, lashes and brows, 16,928 px) | 0 px changed |
| **Head mean abs diff, whole head** (y<495, x 740-1160) | 0.174 / 255 |
| **Head mean abs diff, away from the freckles** (flush included) | 0.090 |
| **Face box** (x 845-1065, y 230-495), away from the freckles | 0.266 |
| **Head, outside freckle + flush areas** | 0.0 (0 px changed). Face shape, mouth, nose, hair and piercings are T5 pixels. |
| **Silhouette** | 0 px changed on T5's grey outline; 0 on the neutral background; 0 below y 1470 (jeans, boots) |
| **Head count** | 7.997, unchanged: the skull-top, chin and sole pixels are untouched |
| **Body widths, T5 → A** | identical: waist y1110 683 → 683, hips y1300 673 → 673, hips y1380 705 → 705, thighs y1550 699 → 699, thighs y1700 611 → 611 |
| **Chest/tee** (x 760-1180, y 620-1000) | 0 px changed. The chest stays flat under the tee; no nipple shapes were drawn anywhere. |
| **Line width** (alpha-weighted, px) | head 3.18 → 3.18; body 3.65 → 3.22. The body-to-head ratio goes from 1.15 to 1.01. |
| **Body line colour** (median) | `#372420` → `#3b211f`, toward the head's `#43191a` |
| **Pixels changed in total** | 198,505 (about 3.5% of the canvas) |

## Spend (Venice, all through vimg.py; also logged in `detail/spend.jsonl` with `"job": "cand_A"`)
| Call | Estimated cost | Balance after |
|---|---|---|
| seedream-v5-5-edit, 2K | $0.051 | 29.567 |
| qwen-image-3-pro-edit, 2K | $0.090 | 29.495 |

- **Candidate A total: $0.141 (2 calls), with no blurred or refused results.**
- Last balance seen: $29.495. Candidate B was spending at the same time, so the balance drop is shared.

## Known flaws
- **Freckles:** at 1:1 the face freckles are fairly saturated terracotta and evenly round, so they read a little
  "polka-dot" next to his softer face rendering. The arm freckles are small (3-6 px) and at a glance could pass for
  tiny spots.
- **Arm shading:** the arms come mostly from the edit. Its forearm shading is smoother than T5's crisp cel planes,
  and it adds a thin cool pale rim light (spec-intended, but stronger than ref1's matte look). The elbow crooks are
  T5's shapes, softened, so they look slightly smudgy at 4x.
- **Belly:** a faint lavender rim stripe stays on the image-right flank, inside the contour (capped, visible at 4x
  and up). The lower belly has a soft sheen above the belt from the edit. My iliac lines are short and
  understated; at 4x they read as drawn strokes more than as form.
- **Neck and collarbones:** the strokes from the edit at 45% are straight and slightly reddish. There is no proper
  S-curved collarbone stroke, because the crew neck covers most of that area.
- **Line evening:** it only works on colour and coverage. Contours keep T5's bicubic softness on the outline side,
  and there was no true vector redraw.
- **Hand flush:** the knuckle and fingertip flush is subtle, because T5's fingers are already pink. Its placement
  is hand-picked to ±5 px.
- **Body freckles:** the body was sampled once with a fixed seed. The 3-4 neck/notch dots are hand-placed.

## Fix round 2 (10 Dec): the must-fix list from the pick review
Same base, same edit, same seed. The build is `detail/A2/build_A2.py` (it is `A/build_A.py` with the changes below);
`A2/measure_A2.py` → `A2/measure_A2.json`; `A2/crops_A2.py` makes the new `cand_A_crops.jpg` (rows 1-4 T5 vs A,
fix rows A-before vs A-now). The previous A is kept as `A2/cand_A_v1.png` (+ `A2/cand_A_v1_crops.jpg`).
`detail/cand_A.png` is overwritten with `A2/cand_A2.png` (byte-identical; chunks IHDR/IDAT/IEND only).
No image-model calls in this round: $0.00, nothing added to spend.jsonl.

1. **Face freckles.** The two oversized cheek dots (7-7.5 px plus a lobe, about 9-10 px across: the blob under the
   image-right eye at the inner cheek, x 990 y 376, and the image-left cheek dot, x 905 y 382) are now 4.2-4.6 px
   irregular specks with a small satellite (about 5.5-6 px overall). All 30 face dots were re-sized (2.6-5.5 px,
   most 3-5) and each now has its own opacity (0.32-0.8), edge softness (blur 0.32-0.85 px), eccentricity,
   slight colour jitter, and about a third of the larger ones are two-blob irregular specks. Positions are A's.
   Blend is 60% multiply + 40% normal so a dot over T5's few olive-tinted cheek pixels still reads terracotta.
   Measured (alpha > 0.25): 29 blobs, extents 2-7 px, 20 of them 3-5 px. Body freckles unchanged (a separate rng
   stream keeps A's body dot draws identical).
2. **Hip V lines.** A's two dark 1.5 px dashes (40%, `#4a2624`) read as scratches. Now three short tapered pieces per
   side, softened (blur 0.7), warm `#8a4a44` at 18%, moved 2 px onto the outer edge of the highlight ridge, ending
   well above the belt. They read as a faint form hint; the ridge highlight and warm outer shade are unchanged.
3. **Rim light.** The edit's cool lavender-white streak (inside the underside contour of both forearms near the
   elbow, and on the image-right flank) is gone: the edit may no longer make skin cooler than T5 (b* floor T5-1),
   and within 24 px of a long side contour the edit's lightening is removed on the unlit side (arm undersides,
   image-right flank) and capped at +9 levels with a slight warm shift on the lit side (outer arm edges,
   image-left flank, T5's lighter flank). Sleeve hems, cuffs, tee hem, belt edges, navel and ring are not treated
   as contours. Pixels cooler than T5 on the body: 2,541 → 0; locally bluish + lightened pixels: 713 → 59.
4. **Background / T5 black.** All T5 pixels with max channel < 30 (the 373 near-black pixels next to the sticker
   outline around the waist, arms and hands, y 518-1435) are T5 exactly again. Outline grey: 0 changed; neutral
   background: 0 changed.
5. **Hands.** Added SPEC flush discs (feather 0.6): knuckle bumps 21% (12x10 px, moved off the flat back of the
   hand), one joint per finger 18% (9x8 px), fingertips 21% (9 px). A's softer discs stay underneath. Hand
   structure, lines and nails untouched; pixels below y 1436 are A's exactly.
6. **Nostril stud.** The clear zone is now the stud's own pixels (dark grey ball, x 922-938, y 388-404) dilated
   3 px, with a 2 px feather, instead of a 12 px disc. At 7x there is no visible hole in the cheek or nose flush.

Checks (`A2/measure_A2.json`): eye boxes 0 px changed vs T5; ring metal 0 px changed vs A-before; 0 px changed
below y 1436 vs A-before (0 below y 1470 vs T5); outline 0; background 0; T5 near-black 0 (was 373). Changed vs
A-before: 54,758 px (face 1,502; neck 442; left arm 16,372; right arm 18,441; belly 14,891; hands 1,461).

Still open: the eyes are T5 pixels here (out of scope for this pass; the separate eyes job E1/E2 handles them).
