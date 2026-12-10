# Front v14 (re-pose, pass 2): notes

Outputs, all 1696x2528:
- `clothed_v14.png`, `bare_v14.png`
- `compare_clothed_v13_v14.png` and `compare_bare_v13_v14.png` (v13 | v14a | v14)
- `compare_details_v14a_v14.png` (detail crops)
- `regression_diffmap_{clothed,bare}_v14.png`
- `pose_check.png` (front v14 | back v14a mirrored | herleft v13, with guide lines and x=800)

The build lives in `repose2/`. Run `build2.py` to `build8.py` in order, then the shared freckle tool (command below), then `deliver.py`.

## Method
- **Torso:**
  - The torso was squared about x=800.
  - Her-left half was remapped piecewise-linearly, row by row, onto a square midline, and the arm was moved rigidly 36 px.
  - Her-right half is the exact mirror of her-left inside the torso band.
  - The head was moved 14 px as one block. The face pixels, freckles included, are byte-identical after the move (checked).
- **Neck:** rebuilt centred under the chin. The left half was drawn; the right half is its mirror, laid under the right hair curtain and the head layer.
- **Hands:**
  - Seen from the front, a hanging hand has the mirror-image outline of its back-view outline.
  - So each front hand is the back view's lit hand. It is rotated and moved rigidly onto the front forearm, matching the forearm's centre line and width, and cross-faded along the forearm axis.
  - Clothed and bare fingers come from the back view's matched pair, so they are identical.
- **Groin:**
  - The old lines and tuft were removed with a fill that keeps tan and pale separate: tan is filled only from tan and pale only from pale.
  - Form shading is multiplied in and carries across the tan line.
  - Each fold is one tapered brown stroke, the two sides mirror images. The cleft is short and soft. The tuft is made of soft wisps.
- **Tan lines:**
  - The waist tan line is re-rendered with anti-aliasing on one smooth curve.
  - The leg-opening tan line follows a smooth upper envelope of the curve and the hem.
  - Both are identical in the clothed and bare images.
- **Freckles:** the shared tool was run last: `freckles14.py apply --view repose2/freck/front_v14.json --no-erase ...`. All 30 acceptance checks pass. Her right has 16 dots drawn, 5.7 visible per 50x50 px window. Her left has 12 drawn, 3.7 visible.
- **Regression guard against v14a:**
  - Pixels changed only in rows 9-1333 (head move, torso, arms, hands, groin) and in the bare toes (rows 2333-2401).
  - About 10 clothed pixels changed at rows 2363 and 2395-2398, where the clothed toe takes the bare result.
  - Legs, knees, calves and the rest of the feet are byte-identical to v14a.
- **Sweep:**
  - Every 160 px tile that differs from v14a (44 tiles) was checked in both images at 3x (`repose2/z/sweep/`).
  - A background-ghost detector and an automated speck detector were run over the whole of both images.
  - Unchanged tiles are byte-identical to v14a.

### Found and fixed in this pass's own sweep (not in the reviews)
- Bare feet: the first ink-thinning attempt left a speckled fringe and hollow toe lines. It was redone with sub-pixel distance-field thinning, which restores the background side from the plain background plate and the skin side from skin only. Toe-line widths: median and 75th percentile 3.0 / 3.0 px, against 3.0 / 4.7 in v14a and 3.0 / 3.0 in v13.
- Ghost of the back view's forearm line just outside both forearms where they meet the hand (x≈1111 and x≈487, y 1004-1040): removed.
- Her-right shoulder-top outline had faded to grey for 35 px (x 602-637). It is restored as the mirror of her left.
- Neck/shoulder seam:
  - The hair over the trapezius ended in a flat, unlined edge (x 675-718 and its mirror). The trapezius line now continues along it.
  - Under the her-left hair curtain, the collar trim's top was tan between its two edge lines, with a light patch above. It is now red up to the curtain.
  - The bare tan edge there follows the trim.
- A pink patch broke the underbust trim's top edge (clothed, x 741-757, y 591-595): repaired.
- Bare underbust fold met the breast line with a 1.5 px jog and a jump in width (x≈881 and its mirror): now one tapered stroke.
- Waist tan line:
  - There was a 9 px step at x 680, where the old curve was clamped.
  - The centre was aliased into stair-steps.
  - A pale hump at x 880-900 came from the old fill pulling pale skin into the tan.
  - Old-tuft "puffs" and blocks sat above the line.
  - All of these are fixed (one anti-aliased curve, fills that keep tan and pale apart).
- Leg-opening tan line had a corner under the her-right lining tip: now smooth.
- Small tick at the bare armpit sleeve-tan corner (x≈972 and x≈628, y 596-600): removed.

## Review items

### front / realism
1. [high] Clothed, her right sleeve and upper arm squeezed into a sliver: **fixed.** The torso is square and her right is the mirror of her left, so the sleeves, upper arms, armpits and elbow gaps are identical on both sides. Sleeve hems are a mirror pair.
2. [high] Bare, same sliver and no axilla: **fixed** (same rebuild). Both armpits are drawn and the arm and torso lines split cleanly.
3. [high] Bare torso not square over the pelvis: **fixed.** The V-neck, sternum, navel, waist and shoulder span are all centred on x=800 (crotch ≈ 800). The shoulder span is ≈478 px (back ≈462).
4. [high] Clothed, same: **fixed.**
5. [medium] Pubic hair is a broom/fountain shape with a density edge: **fixed.**
   - The old tuft was removed with the tan/pale-separated fill.
   - The new tuft is 300 soft wisps growing down and in, with density ramping in over about 55 px, so there is no horizontal edge.
   - This pass also refilled the leftover puffs above the waist line.
6. [medium] Fold bends at the tan line, the two sides are not mirrored, wedges end flat, pale halo: **fixed.** Each fold is one continuous tapered stroke and the two sides are mirror images. The old wedges were removed by filling tan from tan, so there is no hump or halo, and the fold shading runs across the tan line.
7. [medium] Crotch trident/keyhole: **fixed in part.** The spike is gone; there is now a short tapered cleft with soft labial pad shading, and the folds fade out with no hooked ends. **Still open:** the top of the thigh gap is still a rounded arch, now thinner and tapered.
8. [medium] Her-left hand: thumb gap and claw fingers: **fixed.** The hand is the back view's hand, with the thumb resting beside the index finger and the fingers loosely together.
9. [medium] Calves narrower than the back's, and asymmetric: **not changed.** This is the H1 lead decision, and the legs are byte-identical to v14a.
10. [low] Her-right hand: little finger longest, a fingertip past the thumb: **fixed** (new hand).
11. [low] Her-right shoulder freckles look like sparse pepper: **fixed through the shared tool** (I may not write my own renderer). 16 dots drawn, 5.7 visible per 50x50 window, and the tool's checks pass.
12. [low] Her-left shoulder freckles look like faint dust: **fixed through the tool.** 12 drawn, 3.7 visible per 50x50 window; the two shoulders are now 16 vs 12, against 30 vs 14 before.
13. [low] Covered skin form is flat: **fixed in part.**
    - A form-shading map now covers the bikini zone and runs across the tan line: sides -7.5%, mound +3%, shadows along the folds, pads.
    - The flank highlight streak was not extended below the waist line.
14. [low] Clothed smudge on her-left leg-opening band: **fixed.** The band is re-rendered and identical in both images.
15. [low] Clothed vs bare mismatch at the outer ankles: **not changed.** I measured it: the outlines agree within 1.5 px. The ankles are byte-identical to v14a.
16. [low] Leg-opening tan line echoes the cuff tip: **fixed.** It is a smooth curve, and this pass also removed the remaining corner.
17. [low] Head tilt of about 5°: **not changed.** The face, freckles included, must keep its pixels, and rotating would resample them. The head was only moved, by 14 px, so that it sits centred on the neck.

### front / linework
1. [high] Her-right glove/hand (clothed): heavy uniform marker outline: **fixed.** It is the back view's own drawing, with thin tapered lines and anti-aliased edges.
2. [high] Her-left glove/hand (clothed): heavy, boxy cuff, knots: **fixed** (same).
3. [high] Bare her-right hand: heavy, with knots: **fixed** (same).
4. [high] Bare her-left hand: blob at the thumb web, stray stroke, scribbles: **fixed** (same).
5. [medium] Seam at the bikini tan line in the groin: **fixed** (see realism 6). The waist tan line is now one anti-aliased smooth curve.
6. [medium] Arms asymmetric (15° vs 9°): **fixed.** The arms are now a mirror pair.
7. [medium] Clothed arm-hip Y-fork: **fixed.** The arms moved out, leaving a clear background gap between forearm and hip on both sides.
8. [medium] Bare arm-hip Y-fork: **fixed** (same).
9. [medium] Bare feet re-inked heavy: **fixed.** Thinning brings the 75th-percentile toe-line width from 4.7 px (v14a) to 3.0 px (the same as v13). The scalloped band under the toes is now smooth, with no fringe.
10. [low] Doubled glove edge on the knuckle side: **fixed** (new hands).
11. [low] Glove speck and notch: **fixed** (new hands).
12. [low] Black nub on the cuff, doubled rib lines: **fixed** (new hands).
13. [low] Clothed tuft looks twiggy: **fixed** (soft wisps, drawn only on skin).
14. [low] Bare tuft looks like a broom: **fixed.**
15. [low] Pocket lining has an aliased stair-step edge: **fixed** (this pass). It is redrawn with anti-aliasing on a fitted curve.
16. [low] Doubled line or grey stripe at the her-right hip (x≈563-572): **not changed.** The stripe is the light-blue rim light that runs inside the outline along the whole figure. The inner dark line is the edge of the pocket lining running down to the opening. It is pre-existing and not a doubled outline.
17. [low] Clothed crotch ledge pixels (778-812, 1199-1216): **still open.**
18. [low] Underbust trim end at the armpit: pixel stair and small fork (her left; now mirrored to her right): **still open.**
19. [low] Underbust trim centre: jog, notch, pale specks: **fixed.** The trim is a mirror pair meeting in a clean chevron at x=800. This pass also repaired the pink patch on its top edge.
20. [low] Pale pink speck at her-right sleeve trim end: **fixed.** That side is now the mirror of the clean side.
21. [low] Hair strands behind her-left waist all end at the same row: **still open** (pre-existing hair strokes; not touched).
22. [low] Hair tip lands tangent on the image-right arm outline: **still open.** The arm moved, but a hair tip still touches its outline near (1083,868).
23. [low] Bare her-left sleeve tan edge stair-steps with a blue fringe: **not specifically changed.** The torso remap re-sampled it and it reads as a smooth diagonal at 3x. The "blue fringe" is the arm's rim light.
24. [low] Bare image-right forearm rim starts abruptly, grey fringe: **fixed.** The forearm and hand junction is rebuilt, the rim runs on to the wrist, and the ghost fringe is removed.
25. [low] V-lines stop short of the crotch cap: **fixed.** The folds taper out into the cleft area, with no hooked near-miss ends.
26. [low] Underbust fold meets the arm line with a blob and a grey wedge: **fixed.** It is the mirror of the cleaned her-left armpit junction.

### front / onmodel
1. [high] Torso turned and shifted: **fixed** (see realism 3).
2. [medium] Bare V-lines are uniform near-black and read as a thong: **fixed.** They are brown multiplied strokes, tapered at both ends (half-width 0.15 → 1.2 → 0.25 px), and continuous across the tan line. The clothed shows the same strokes where skin is visible.
3. [low] Her-right shoulder freckles too faint: **fixed through the tool** (see realism 11).
4. [low] Her-left shoulder freckles too faint: **fixed through the tool** (see realism 12).
5. [low] Navel higher than in the profiles: **not changed.** Moving it about 40 px needs a vertical remap of the whole abdomen and waist, which is outside this pass. Logged for the lead.
6. [low] Calves differ from the back (H1): **not changed** (lead decision).
7. [low] Bare her-right wrist has a lumpy S-curve: **fixed.** The wrist and hand are rebuilt as the mirror of her-left forearm plus the back-view hand.

### front / pose
1. [high] Torso not squared: **fixed.** The shoulder span is centred on the crotch, like the back's.
2. [medium] Clothed and bare disagree on her-right fingers: **fixed.** Both come from the back view's matched pair and are identical outside the glove.
3. [low] Hands hang lower, longer, and differ left vs right: **fixed.** Cuff top is at 1043 on both sides (back ≈1030-1040) and fingertips at 1299 (back ≈1285-1290).
4. [low] Gloves darker maroon than the other views: **fixed.** The front gloves are the back view's own glove pixels, so both are now the same tone. Median over the whole glove is 145/42/43; the back's hand they were copied from is 144/43/43 by the same mask.
5. [low] Her-left sleeve hem keeps its A-pose slope of about 32°: **still open.** The two sleeves are now a mirror pair with the same slope. Levelling the hems means redrawing both sleeves and the bare sleeve tan line.
6. [low] Hand rotation can't be true in both the front and side views: **not changed.** The front hand is now the orthographic mirror of the back's. Whether the side views should be narrower is a side-view question for the lead.
7. [low] Calf check (H1): **not changed** (lead decision).
8. [low] Pale blue line outside the clothed forearm above her-left cuff: **fixed** (junction rebuilt, ghosts removed).

## Still open (summary)
- Thigh-gap apex is still a rounded arch (thinner).
- Clothed crotch ledge pixels.
- Underbust trim end stair/fork at the armpit (both sides).
- Hair strand ends behind her-left waist; one hair tip tangent to the image-right arm.
- Sleeve hems keep their slope.
- Lead decisions: calves (H1), navel height, head tilt (face pixels must be kept), side-view hand width.
- Hand interiors are the back view's drawing, which shows the back of the hand. From the front the outline is right, but the inner lines show back-of-hand detail.
