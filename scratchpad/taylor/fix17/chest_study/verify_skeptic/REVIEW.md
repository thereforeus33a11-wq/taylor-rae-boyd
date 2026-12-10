# REVIEW (adversarial): fix17 chest target

**Verdict: FAIL (not ready to paint).**

- **Front:** mostly sound. The geometry matches the frontal original 7570699c (S) on the gap, the medial closure, the lowest point, the ink and the lateral extent. But the hem barely moves at the nipple, the bumps float above it, and the shirt stays flat.
- **Side view:** the default fails. Its depth numbers come from a turned 3/4 silhouette, and with P1 the bust (bare and clothed) projects no further than the belly. No original looks like that.

What I did:
- Measured our v14 art and 7570699c myself.
- Re-ran `target/tools/geom17.py checks()`; it reproduces every number in CHEST_TARGET.md.
- Opened every single-panel original that no study cites.
- cb07da2d was never opened. No render or markup was used as truth. 8f87779f was viewed only to see what the user circled.

The disk was full (0-1 MB free) for part of this review. That is why there are only two small sheets.

## Problems, worst first

### 1. HIGH: the side view default P1 leaves the bust level with the belly, and the target makes the clothed side flatter than v14

My trace of the front contour of `fix14/herleft/bare_v14.png` (first non-background pixel per row):

| y | 576 | 600 | 648 | 704 | 736-752 | 790 |
|---|---|---|---|---|---|---|
| x | 663 (apex) | 666 | 676 (fold) | 663 | **660** | 662 |

- The belly is 3 px **ahead** of the bare nipple apex.
- The target keeps this (P1). It also moves the fold from x 676 back to 690. The notch under the breast gets 14 px deeper, and the ribs then run forward to x 661. The belly reads as a second bump as far forward as the breast (`side_check.jpg`).
- **Clothed:**
  - v14's shirt flares forward to x 653 at y 608, which is 7 px ahead of the belly.
  - The target's correct "tuck under the tip" moves the most-forward clothed point to the knob tip at x 659, which is **1 px** ahead of the belly.
  - So the target's clothed side bust projects **less** than v14's. That is the opposite of "fuller".
- In every 3/4 original the bust clearly projects past the flank and belly (TR far breast 20-26 @333).
- **Fix:**
  - Do not ship P1.
  - Make P2 (bust +12) or P3 (belly back 10-15), or half of each, the default, so the clothed bust leads the belly by at least 12 px.
  - Show a painted side view next to 9a2d88df TR before asking Q2.

### 2. MEDIUM-HIGH (method): the profile depth is read off a turned silhouette

- The profile lower pole (apex to fold 27 px, the "hem end +5", the tuck) and the fuller upper pole are the **image-x offsets of the far-breast edge in 9a2d88df**, which is turned about 18°. They are used directly as profile depths.
- At 18°, image x = 0.95 × lateral + 0.31 × depth. That edge is mostly the breast's **side**, not its forward projection.
- The three-quarter study's own profile estimate is a projection of 43-70 @333 (mid 55). Its advice was to raise ours from 43 to 50-57. The target sets that aside; nothing in the originals supports "apex to fold 27".
- **Fix:**
  - Label the profile shape as a guess.
  - Set the projection from the study's 50-57 (this is the same decision as #1).
  - Do not import x-offsets from a turned view as depth.

### 3. MEDIUM: at the nipple the hem barely moves, and the bumps float above it

v14 clothed front, my scan at the nipple column x 709:
- hem top ink 599 (red 601-609);
- bottom ink to 613;
- under-curve 644-645.

| At the nipple column | v14 | Target | Change |
|---|---|---|---|
| Hem top | 599 | 596 | 3 px |
| Hem bottom | 613 | 608 | 5 px |
| Fold | 644-645 | 643 | 1-2 px |
| Exposed | 31 | 35 | +4 px |
| Lune area | 2783 | 2735 | about the same |

- The lead's cue (a) said "rides HIGH; the bumps sit just above the hem". In 7570699c (my column scans, raw px, HH 410):
  - **x 849 (nipple):** the bump shadow ends at y 718 and the hem ink starts at 724, a gap of 6 raw = **4.5 @333**. Nipple to hem top is 18 raw = **14.6 @333**.
  - **x 818 (inner ball):** the gap is 5 raw = 4 @333.
  - **x 877 (outer ball):** the ball shadow (y 723-728) runs into the hem ink at 729, so the gap is **0**.
- The target has gaps of **7.5** (nipple), **12** (inner ball) and **14.3** (outer ball). That is a white band under the bumps that the frontal drawing does not have.
- **Fix:**
  - Put the hem top at N+14-15 (y 593-594), as in S. Move the band and the tan line with it.
  - Keep NF 64. The exposed height becomes 37-38 (0.58-0.59 NF, inside 0.51-0.71), and more underboob shows.

### 4. MEDIUM: Q3 understates the evidence for the ball height

- Q3 says the side balls are "2 to 6 px lower". In S the **outer ball is 9-11 @333 lower**; all three readings agree:
  - verify_originals: 13 raw;
  - near-front study: 11 @333;
  - three-quarter study: 11 raw.
- The inner ball is about 2 lower, TR 5-6 lower, and R 4 lower.
- The offered option "drop 3 px" still leaves the outer ball about 11 px above the hem, where S has it **on** the hem.
- **Fix:** restate Q3 with the real values. Offer "inner about 2 lower, outer follows the curve down to touch the hem (about 8-10 lower)".

### 5. MEDIUM: the front shirt has no form over the bust, the same as both rejected versions

- The target allows only side wedges, following S.
- But A, B and TR, the panels the lead names as showing her chest best, all show a grey crescent or form shadow 18-30 px wide @333. It starts 19-27 px above the nipple and runs into the hem.
- v14 and v16 both had a flat white shirt, and both were rejected ("still").
- **Fix:** on the painted preview, show a faint crescent (lighter than 6df88b20's, following the bare outline, never a slab) as option F.

### 6. LOW-MEDIUM: option O (crisp strip) inverts the tan in the bare art, and Q1 hides a tone change

- Under option O, the bare art gets:
  - MED (239,181,161) above the hem bottom;
  - then a PALE_R (248,197,181) strip;
  - then TAN.
- That is a strip **lighter than the shirt-covered skin above it**, which is impossible for a tan line. The three-quarter study notes that the comic's strip is partly sheen.
- CHEST_TARGET says "Only the edge differs". The tone differs too.
- **Fix:**
  - In Q1, say that the tone changes as well as the edge.
  - For O in the bare art, use MED for the strip, or treat the pale strip as a clothed-only highlight.

### 7. LOW: the bare front's outer outline moves outward and keeps a double contour

v14 bare (my row scans) has two ink lines on her right side:
- the torso side at x 633-641;
- the breast line at x 651-660 for y 566-610, which then curves in (662-689 at y 620-640).

The target moves the breast line **out** to x 649.8-650.8 (y 583-603), 5-7 px wider than v14. The three-quarter study says v14's mounds are already too wide. That leaves two parallel ink lines only 10-13 px apart from y 566 to 610. Nothing says what happens to the torso line.

**Fix:** keep the lateral line at 655 or more, or merge it into the torso contour above y ~595. State which in the target.

### 8. LOW: two evidence statements are wrong

- **"None of the five originals shows the v14 arch over each breast" and "A, B and R also run level":**
  - The near-front study reads A as arching +25 px over the near breast, and B as having a step. Both are probably caused by the camera angle, but the claim as written is false.
- **The target's diagnosis of v14 is also off:**
  - v14's hem is highest at x 750 (red top 596), 41 px medial of the nipple.
  - At the nipple it is 599, and the centre dip is 7.
  - v14's real faults are the lateral fall (red top 614 at x 680, i.e. 13 px within 29 px of the nipple) and the 14 px band.
- The user-facing sheet promises a hem "straight across ... just under the nipples". At the nipple it moves 3 px.
- **Fix:** correct the wording, and tell the user plainly what changes and what does not.

### 9. LOW: the torso-width excuse leaves out the frontal drawing

- Uncertainty 5 says "0.84-0.90 HH in the originals, so the bust reads 7-17 % smaller". This uses only A and B. A 10-20° turn cannot explain that much narrowing: an elliptical torso loses only about 2 % of its width at 15°.
- The only frontal drawing, S, measures 0.976 HH at fold level (three-quarter study: 400 px at HH 410). Ours is 1.02 there, about 4 % wider, not 7-17 %.
- **Fix:** qualify the statement. Do not use the torso to explain a bust that reads small.

## Checked and passed

- **Sources:**
  - Only originals were used: A 58a6821a, B 6df88b20, S 7570699c, TR 9a2d88df (= 0d02bfb4) and R 12798f63.
  - I opened the nine single-panel originals that no study cites: 682ff3a1, 90a10867, e0ecdde0, 47a9aab9, de98bf99, 54c7567f, 3401617f, 34f934ad and 5c2650c6. None shows the bust (682ff3a1 stops at the collar), so no chest drawing or side view was missed (`contact_unchecked_panels.jpg`).
- **Front lune against S:**

  | | Target | S |
  |---|---|---|
  | Gap | 56 | 52-58.5 |
  | Medial end from the midline | 28 | 28 |
  | Lateral end from the midline | 139 | 130 ± 6 |
  | Lowest point, medial of the nipple | 6.5 | 4-5 |

  The closed medial end and the red-brown tapered ink with one lost section also match. The NF of 64 is deeper than S's 51 but inside the five-drawing range, in the "fuller" direction.
- **Hem fall, band and centre dip:** they match S and TR.
- **Herright:** rebuilding it as an exact mirror is correct.
- **Back:** leaving it unchanged is correct.

## Files

All in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix17/chest_study/verify_skeptic/`:
- `REVIEW.md`: this file.
- `side_check.jpg`: our herleft bare with the v14 contour (blue), the target P1 (pink) and the apex and belly lines, beside TR levelled at HH 333.
- `contact_unchecked_panels.jpg`: seven of the nine panels no study cites. I opened 54c7567f and 3401617f directly; both show the butt and thigh only.
- `tools/side_sheet.py`: makes the side sheet.
