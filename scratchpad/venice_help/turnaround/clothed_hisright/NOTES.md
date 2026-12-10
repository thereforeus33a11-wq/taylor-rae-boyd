# Clothed his-right view (we see his RIGHT side; he faces image-right)

**FINAL.png = v3_final.png** (fix round 2, 8 Dec), saved as a true PNG, 1664 x 2496, the same size as the canon front. It replaces r1_b, which the reviewer rejected; the old FINAL is kept as `work/FINAL_prev_r1b.png` (identical to r1_b.png).

## Fix round 2: what changed and how
The reviewer's main defects were pose (arm hanging straight down, hand about 110 px too low), the hand (back of the hand to the viewer, resting on the hip, thumb hooked into the rip) and the missing bulge. Seedream had ignored hand-only prompts in round 1 (4 tries), so this round worked from a paint-over instead:

1. `work/make_guide.py` builds a paint-over of r1_b (`guide_v2.png`, then `guide_v3.png`; `work/guide_v3b.png` is the same with the nape fix below):
   - The near arm is compressed toward the shoulder (y' = 760 + (y - 760) x 0.822). An arm angled about 30 deg toward the viewer projects about 0.82-0.87 of its length in a strict side view. The elbow moves up about 30 px and the cuff top moves from about y 1180 to 1106.
   - The old glove, fingers and thumb are erased. The jeans under them are rebuilt, and the corner of the high thigh rip that the thumb covered is redrawn. A new hand is drawn: glove, thumb at the front, fingers hanging free with the tips at about y 1300.
   - A small rounded profile bulge is drawn below the end of the zipper: y 1203-1314, about 28 px forward of the old flat contour, the same taut glossy denim with a soft sheen.
   - The extra chin dot (941, 452) and the ear dot above the lobe hoop are removed. The rim hoop is moved about 24 px down to mid-ear. The nape tips are tinted toward the grey-mauve shadow (white hair pixels only).
2. Seedream cleanup calls (all seedream-v5-5-edit at 2K, single-image edits; inputs are guide images or crops of them, never the canon or any superseded image):

| # | Out | Input | Prompt | Result |
|---|---|---|---|---|
| 1 | v2_a.png | guide_v2.png (full) | prompt_v2_clean.txt | Re-rendered the whole figure. It turned the bulge into a large glossy ball, added a mole on the jaw, brought back a second rim hoop, and redrew the hand palm-out with the thumb pointing back. Not used. |
| 2 | v2_b.png | guide_v2.png (full) | prompt_v2_clean.txt | Same glossy-ball bulge and 3 ear piercings; hand back-of-hand again, fingertips low. **Used only for the clean upper arm and elbow (y 752-1014)**, which is pixel-aligned with the guide. |
| 3 | v2_hand_a.png | crop_hand_in.png (guide_v2 hand crop, x 640-1000, y 960-1400, x3.5) | prompt_v2_hand.txt | Kept the sketch layout but stayed crude (block glove, claw thumb). Fingers lengthened to about y 1343. Not used. |
| 4 | v2_hand_b.png | same crop | prompt_v2_hand.txt | Polished, but the hand got bigger and the fingertips dropped to about y 1370. Not used. |
| 5 | v3_hand.png | crop_hand_in_v3.png (guide_v3 hand crop, curved sketch) | prompt_v3_hand.txt | **Used.** Clean glove with the thumb at the front, nail and fingers. It also cleaned the high rip into one almond opening with threads. The fingers came out about 40 px longer than the sketch (tips at about y 1340), so the hand below the cuff is squashed vertically x 0.772 in compositing (the same foreshortening as the arm). |
| 6 | v3_head.png | crop_head_in_v3.png (head crop x 600-1000, y 150-500) | prompt_v3_head.txt | **Used for the ear and side hair only** (the face stays from r1_b). Clean ear with exactly 2 piercings. Seedream dropped the painted wisps over the top of the ear, as it did in v2. |

None were refused or blurred. Cost this round: 6 x 0.051 = 0.306 USD. Balance after: 55.33 USD. Total for this view: 14 calls, 0.714 USD.

3. `work/compose_final.py` builds the FINAL. It starts from guide_v3b, then adds the v3_hand crop (hand, forearm above the cuff, high rip) with the hand squashed to the foreshortened length, the v2_b upper arm, and the v3_head ear and side hair. It removes one more faint ear speck. It replaces the outseam with one clean thin line (about 6 px, grey about 60) along the original path, from under the fingertips to the boot collar. All seedream outputs are pixel-aligned with their inputs (checked by shift search: 0, 0), so the patches are pasted with feathered masks and nothing else moves.

## Final check (new FINAL vs canon front, same 1664 x 2496 frame)
- Adult reading: clearly an adult man in his twenties, about 7.5 heads tall. He has adult proportions: narrow waist, wide hips, full seat, thick thighs and adult hands. The jaw and chin are defined in profile. The profile bulge now gives a male cue at the crotch. Face, chest, body outline, legs and boots are r1_b's pixels, unchanged.
- Arm and pose: the arm still hangs vertically, which is right for a strict side view of an A-pose arm angled toward the viewer, but it is now foreshortened. Glove cuff top at y 1106 (canon 1080, old 1180). Fingertip skin at y 1296 and nail tips at about 1305 (canon 1285-1290, crotch line 1300, old 1405). The elbow is about 30 px higher than before.
- Hand: it hangs free in front of the hip and touches nothing. The thumb sits at the front edge with its sheath and a black pointed nail, the fingers are relaxed and together with the last one shorter and slightly apart, and the nails are black and pointed. It is the same black fingerless glove with the thick folded cuff.
- Bulge: a small, smooth, rounded forward bump right below the end of the zipper (y about 1205-1310). It projects 28 px past the old flat contour (x 962 -> 990 at y 1260), in taut glossy near-black denim with a soft sheen. It is not enlarged and not glossy-ball-like.
- Outseam: a thin subtle line, about 6 px wide at grey about 60 (old: 10-11 px at about 85-100).
- Face: one black stud under the lip corner. The extra chin dot is gone. Eye, makeup, freckles, blush, septum ring and closed pout are unchanged.
- Ear: exactly 2 piercings, a silver rim hoop on the back rim at about y 378 (mid-lower ear) and the thick lobe hoop. The dot above the lobe hoop is gone.
- Rips: the high thigh rip is one clean almond opening with grey frayed edges and threads, plus the small slit above it. It is no longer covered by a thumb. Still 3 clusters on this leg.
- Chest: unchanged from r1_b (no pixels changed there), so it did not grow.
- Comparison sheet: `work/cmp_v3_final.png` (canon | old FINAL | new FINAL, with lines at y 900, 1080, 1290, 1300).

## Remaining defects (honest)
1. **Hand orientation is still not clearly "palm forward, thumb toward the viewer".** The thumb points forward and down at the front of the hand, and the four fingers show side by side. Many viewers will read that as the side or back of the hand, not the thumb-side view the canon implies. Seedream turned the stacked thumb-side fingers of my sketch into a side-by-side fan in all 4 hand outputs. Position, size, height and "not touching the body" are fixed.
2. **The top third of the ear is still exposed** (canon: under white wisps and black strands). Seedream removed the painted wisps in both runs (v2 full, v3 head crop), and the PIL-only wisps looked like flat cut-outs, so the clean exposed ear was kept.
3. The navel skull charm still faces the viewer instead of showing edge-on (minor, not touched).
4. The boot collar is still about 35 px lower than the canon, and the 6 deg head roll cannot be seen in profile (minor, not touched).
5. The nape tips are only slightly toned down; the lowest tips are still light grey.

---

## Round 1 history (r1_b was FINAL until fix round 2)

FINAL.png = r1_b.png, re-saved as a true PNG (Venice returns JPEG data under a .png name). 1664 x 2496, the same size as the canon front.

Source: `him/him_front_Apose.png` only, as a single-image edit. `clothed_back/FINAL.png` did not exist when this view started (12:04), so the planned multi-image start (front + back) was not possible. The back FINAL appeared at 12:09, after my last generation round, so I only used it afterwards for a side-by-side check (`work/cmp_back.png`). No superseded image and nothing from refs_excluded was used as an input.
Model: seedream-v5-5-edit at 2K for every call. Calls: 8 of 8, all succeeded. None were refused or blurred. Cost: 8 x 0.051 = 0.408 USD. Balance after: 55.83 USD.
Comparison sheets at equal figure height are in `work/`: cmp_r1..r4.png and cmp_back.png. Zoom crops are z_*.png. The script is `work/compare.py`.

## Calls
| Round | File | Input | Prompt | Result |
|---|---|---|---|---|
| 1 | r1_a.png | front | prompt_r1.txt | Good base, but the chest is larger than the canon. It has about 5 rips on the near thigh (the canon has 3 clusters), the hand sits further back on the seat, and the figure is about 3% taller. |
| 1 | r1_b.png | front | prompt_r1.txt | **Chosen.** Best overall: see the final check below. |
| 2 | r2_a.png | front | prompt_r2_full.txt (r1 + reworded arm "floats in front of the side seam", chest size, ear, stud, outseam, jaw) | The arm swung out backward behind the body. Rejected. |
| 2 | r2_b.png | r1_b | prompt_r2_fix.txt (5-item fix edit: hand, chest a little smaller, ear, chin dot, outseam) | Almost no change. It added a black strand behind the ear and turned the hand thumb-back. Rejected. |
| 3 | r3_a.png | front | prompt_r3.txt (r1 wording kept for the arm + "not resting on the thigh", ear, single stud, chest exact size, subtle outseam, jaw) | Subtler outseam and 3 rips. But it added a mole under his right eye (the canon has none there), the hand still rests on the thigh, and the ear still has the top hoop. Rejected. |
| 3 | r3_b.png | front | prompt_r3.txt | Subtle outseam and no eye mole. But it has 4-5 rips on the thigh, 3 ear piercings, and a deeper chest and seat. Rejected. |
| 4 | r4_a.png | r1_b | prompt_r4_fix_a.txt (hand-only fix: palm forward, thumb toward the viewer, gap to the thigh) | The fingers fan out a little with the pinky apart. Otherwise the hand is unchanged: still the back of the hand, resting on the thigh. Its silhouette is the same as r1_b, but the image is slightly softer (the face freckles blur). Not used. |
| 4 | r4_b.png | r1_b | prompt_r4_fix_b.txt (hand + thin outseam) | Same as r4_a. The outseam is unchanged. Not used. |

## What each round tried to fix
- Round 1: strict 90-degree right profile built from HIM_DETAILS.md. It has the right-side features only: black fringe on this side, no red visible, right-ear rim + lobe hoops, cold-shoulder strip at the neck base, clean right sleeve hem with one hole, 3 right-leg rip clusters, brass-button flap and belt loop at the hip. The chest is kept "as in the input". There is no crotch wording beyond "the folded-open front flap exactly as in the input".
- Round 2: hand orientation and position, chest exactly canon size, top of the ear covered by wisps, the extra dot on the chin, the outseam too bold, adult jaw cue. Rewording the arm made it worse, and the multi-fix edit barely changed anything.
- Round 3: back to the round-1 arm wording, plus "not resting on the thigh", "only two ear piercings", "a single lip stud" and "subtle outseam". These are random-variation gains only, and both outputs added new defects.
- Round 4: a single-focus fix edit on r1_b for the hand. Seedream kept the hand essentially as it was.

## Final check (r1_b vs canon front, same figure height)
- Adult reading: clearly an adult man in his twenties. He is about 7.5 heads tall, with adult proportions: narrow waist, wide rounded hips and a full seat, thick thighs, adult hands. The face has a defined jaw angle and chin in profile. It is the same face and style as the canon.
- Height and landmarks: hair tip y 80 vs 83, soles y 2454 vs 2452. The chin, shoulder, shirt hem, navel, waistband, crotch, knee hole and boot collar sit on the same rows as the canon and the back FINAL (within about 1%).
- Hair: warm off-white with a pink tint, short and spiky. The jet-black jagged fringe is on this side, over the forehead and eye, with the eye showing between the strands. No red is visible, which is correct, since the crimson lock and long strand are on his left.
- Face: plum-violet half-lidded eye, black winged liner, rose-mauve shadow, low straight brow. Dense freckles and a strong blush on the nose and cheek. No mole under this eye. Silver septum ring. Lips closed in a pout.
- Ear: flushed. It has a silver rim hoop and a thick silver lobe hoop, which matches the right ear's 2 piercings. Plain matte black choker, no hardware.
- Shirt: plain black with no print, which is right for this side. A narrow strip rises to the neck base and the right shoulder cap is bare, freckled and blushed with a white gloss spot (cold-shoulder). Short sleeve with one small hole above the hem. Raw jagged cropped hem at the bottom of the ribcage, bare midriff.
- Chest: the soft rounded shape stays. It projects about 35-45 px past the under-bust and waist line. It is not flat and not enlarged (r1_a's and r3_b's were bigger).
- Belly: skull navel barbell in profile at the front, moles at the flank, pink lower-belly blush. Freckles on the shoulder, arm and flank. Blush on the elbow.
- Jeans: glossy near-black, skin-tight and low-rise. Belt loop with a bronze tab, front scoop pocket, folded-open flap with the brass button and zipper teeth at the front of the hip (no tuft or bulge shows from this angle). Back pocket on the seat. Exactly 3 rip clusters on the front of the near thigh (high thigh with threads, lower thigh lens, big round open knee hole showing pink skin) plus a small sliver. No rips below the knee. Tucked into the boots.
- Boots: black lace-up combat boots to mid-calf, chunky lug platform, block heel, round glossy toe cap, bow at the top. The far boot is slightly visible behind the near one.
- Gloves and nails: black fingerless gloves with a thick folded cuff, bare fingers, pointed black nails.
- Background and style: plain flat grey, the same cel-shaded line art, no text, no props, no floor shadow.

## Remaining defects
1. **Hand/arm (main defect):** the arm hangs straight down, directly below the shoulder. But the gloved hand shows its back to the viewer and rests on the side of the hip and thigh, with the thumb on the top rip. The canon A-pose has the palm forward, the thumb out toward the viewer and the hand held clear of the body. Seedream ignored this in all 4 rounds (4 different wordings, including two hand-only fix edits). The fingertips are at about crotch level, as in the canon.
2. The grey outseam stripe is bolder than the canon's thin, subtle lighter line.
3. Two black dots under the lower lip: a stud at the lip corner and a second dot further back on the chin. This can pass as both vampire bites, but the back one could read as a mole.
4. The ear's rim hoop sits on the upper back rim, and the whole ear is exposed. The canon has the hoop at mid-ear height with the top third of the ear under white wisps and black strands.
5. The seat projects strongly in profile (about 100 px behind the waist line, hip depth about 0.72 of the canon hip width). This is consistent with the back FINAL's full round seat and wide hips, but it is the model's reading, since the canon front cannot show depth.
6. The head roll (6 deg toward his right shoulder) does not read in a strict profile.
7. Nape tips are white rather than the grey-mauve shadow tone.

## Update 8 Dec: vampire bites (lip studs)

The user said "his lip piercing changes between views. He has vampire bites as his lip piercing." `FINAL.png` (and the aligned `../final/clothed_hisright.png`) were patched with PIL/numpy/cv2, with no generation calls. Only pixels around the mouth changed (204 px). The originals are in `../vampire_fix/orig/`. `v3_final.png` is left as history.
- Correction to remaining-issue 3 above: a pixel check of FINAL.png found only ONE dark dot under the lip, a ball sitting ON the profile outline in the fold under the lower lip. There was no second dot on the chin and no stud at the corner. In profile that ball reads as a centre labret, and the near-side vampire bite was missing.
- Fixed: the ball is removed and the outline rebuilt from its own pixels just below. The near-side stud (his RIGHT one) is added from the canon's own pixels: about 7 px, black, a dim grey sheen only (no white glint), a pale halo, placed just under the back of the lower lip at the mouth corner. This mirrors the his-left view. The far stud is hidden, as HIM_DETAILS Never drift #15 allows.
- Details: `../vampire_fix/NOTES.md`.
