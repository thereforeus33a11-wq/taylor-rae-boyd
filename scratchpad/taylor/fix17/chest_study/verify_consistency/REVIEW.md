# fix17 chest target: consistency and feasibility review

Verdict: **FAIL (fixable).** The front geometry, the overlays, K5/G2, the tokens and the G1 nipple level all check out. Four problems would break the plan if it were painted as written: the tan tones, the herright build, the G1 order, and the P1 rib carve. These need fixing first. Coordinates are in each view's own v14 pixels. dy is measured from the nipple (front 579, herleft 576).

No sheet was made: the volume holding /tmp/claude-0 hit 0 MB free during this review. I measured everything with python reads only; nothing else was written.

## Checks that pass

- **Overlays match target.json.** I sampled the expected colour at each JSON point in the overlays (1x and 2x).
  - Front hem: 45/46 points hit.
  - Front under-curves: 22/22.
  - Front tan line: 14/14.
  - Front bare outlines: 34/34.
  - K5 balls: 4/4.
  - Herleft: the hem, both poles, ribs, crease, tan line and the P2 offset all hit wherever they are drawn. The misses are dash gaps, or segments not drawn on purpose (the hem top in the bare view, the pole under the knob).
- **K5 / G2 = B.**
  - Clothed: 686/709/732 and 868/891/914 at y 579, sizes 22x19 and 12x10.
  - Bare: 698/720/880/902, 4 px balls.
  - Profile: knob tip 659, near-ball bump (668,577), bare ball (667,577). Herright: 1004 / 995 / 996.
  - All of these match G1_DECISION section 6 and RULES section 5.3.
- **Tokens.** PALE_R (248,197,181)/(212,156,138), MED (239,181,161) and TAN (227,160,136) all match RULES section 2.1. MED recomputes to (239.4,181.3,161.4).
- **G1 nipple level.**
  - Front: 579 − crown 78 = 501, which is 1.504 HH.
  - Profile: 576 + 14.5 − crown 89 = 501.5.
- **Crop tan line position.** The 50 % line is at w 9 on the breasts and w 4 between them (x 770-830), as RULES section 3.2 requires.
  - Front: 617 at the nipple column, 615 at the centre.
  - Profile: hem bottom + 9 (dy 38), the same as the front's dy 38.
- **Shared heights.** Hem top +17, hem bottom +29 and fold +64 hold in both views.
- **Mirrors.** Front x → 1600 − x and herright u = 1663 − x both check, point for point.
- **Back.**
  - Front bare widest point: x 649.8 / 950.2. Torso outline ink: 637-640 / 960-963 (y 590-600).
  - In the back view the arms lie against the torso at bust level: at y 560-620 there is skin, not background, between the arm and torso lines.
  - No breast can show from behind, so "no change" holds.
- **Logo, head, neck, hair (front).**
  - Nothing is drawn inside the G7 box in the clothed image.
  - The logo bottom at 564 sits 5.5 px above the nipple bump top (569.5).
  - The top element is at y 543, below the V tan line at (800,543) and clear of the neck.

## Problems

### High

**H1. Q1 option O contradicts a user decision, and the bare result would be physically wrong.**
- Option O paints the strip under the hem PALE_R (248,197,181).
- DECISIONS L5 Q1 (the user's answer) and the RULES appendix say the lower-breast strip in the clothed images is MED.
- In the bare image, option O would put a PALE_R strip *below* the MED shirt-covered breast. The strip would be lighter than the skin the shirt covers, by (9,16,20).
- Q1 asks the user only "crisp or soft", so this tone change is hidden from them.
- **Fix:** under option O the strip is MED with a crisp edge, or Q1 states the tone change explicitly.

**H2. Section 1c's lune colour contradicts the target's own default.**
- Section 1c and `style_colours.underboob_mid_tone` set the lune mid tone to TAN lit (227,160,136), which is e = 1.
- The default kept by section 1e (RULES soft ramp, w 9, R 80) gives e 0.63 at the hem bottom, 0.70 at +9, 0.78 at +19 (the lit-oval centre) and 0.89 at the fold (+35).
  - In colour that is (235,173,151) → (233,170,148) → (231,167,145) → (229,164,141).
- RULES section 2.2 says "the 10-30 px of lower breast never becomes full TAN".
- **Fix:** give the lit oval, core shadow and light line as shading relative to the RULES base map. Or state that the 1c absolute colours apply only under option O.

**H3. The herright build would undo the target.**
- RULES section 4.5 restores the clothed chest box (herright x 895-1015, y 520-600, widened to 610 by G1) from the herright **frozen v14 input**.
- That box mirrors to herleft x 648-768, which contains every clothed change in the target: the knob, the shirt tuck (v14 655-658 → 662.5-665.5), the hem front corner (y 593-605) and the upper-pole change.
- After G1 the new hem front corner lies at y 607.5-619.5, so a box ending at 610 would cut through it.
- The target says only "rebuild herright as the mirror".
- **Fix:** take the restore content from a logo-free copy of the *new* herleft clothed chest (print painted out), mirrored. Extend the box to about y 625, or to wherever the hem actually ends after G1.

**H4. The target conflicts with G1's order and gate.**
- DECISIONS S and G1 section 5.1 run G1 on the merged base (v14 + outline + face + **chest** + defs). The target instead says "place by nipple offsets after G1".
- Applying G1's literal profile field (PCHIP 451→451, 575.5→590, 614→626, 888→888) to the target gives:
  - hem top dy 16.2 (target 17) and hem bottom 27.2 (target 29);
  - band 11.0 against the front's 12;
  - fold 60.0 against the front's 64. The target says 61; the actual shortfall is 4.0 px;
  - exposed lower pole 32.9 against 35.
- The profile hem bottom at the front lands at 617.65, which is 528.7 below the crown. G1's crop-hem row is 537 ± 8, so it **fails by 0.3**.
- Placed by offsets instead, it is 530 (−7) and the front centre is 533 (−4). Both pass, at the edge.
- **Fix:** the lead amends G1 so the profile chest field is a rigid +14.5 over about y 540-650 (e.g. knots 451→451, 540→554.5, 650→664.5, 888→888), and records the new crop-hem values in the G1 table.

### Medium

**M1. P1 is not "chest only".**
- The P1 rib line runs inside the v14 profile outline (outer ink edge):

  | y | v14 ink x | P1 rib x | Inside by |
  |---|---|---|---|
  | 640 | 675 | 690 | 15 |
  | 650 | 676 | 689 | 13 |
  | 660 | 673 | 687 | 14 |
  | 670 | 670 | 684.5 | 14.5 |
  | 680 | 668 | 681 | 13 |
  | 690 | 666 | 677 | 11 |
  | 700 | 664 | 673 | 9 |
  | 720 | 662 | 666 | 4 |
  | 740 | 661 | 661.5 | 0.5 |

- The lower pole recedes 2.6 / 5.5 / 9.8 / 14 px at y 610 / 620 / 630 / 638.
- In total, about 1200 px² of body is removed in the profile: 950 px² of ribs and 250 px² of lower pole. That is a torso-silhouette edit in both the clothed and bare images.
- It also replaces the fix16 outline strokes that G1 re-renders from JSON: herleft `bellyF` (y 611-759), `lowBreastB`, `nippleB` and `chestB`, plus the `underbust` hand stroke, whose fold is at (690, **643.4**) against the target's 640.
- **Fix:** label it as a silhouette change, get the lead to sign it off, and rewrite those strokes in `fix16/outline/herleft/*_curves.json`.

**M2. Front and profile disagree where the crease meets the hem.**
- The front lateral end is at dy 38.9.
- The profile crease end is at dy 43.3, and the profile hem bottom at that x is at dy 41.1.
- So in the profile the crease stops 2.2 px *below* the hem: it does not close into the hem as the front's does.
- **Fix:** end the crease at (≈758, ≈616), on the hem bottom, and align the two dy values within 1-2 px.

**M3. The breast top disagrees between views.**
- The front puts the breast top at dy −36.
- The profile change runs up to s 50, and its largest change is at s 40-45, above that top.
- **Fix:** either raise the front's soft top to about −45 or stop the profile change by s 36.

**M4. The profile shirt sits inside the skin.**
- The hem front edge is 0.3 px (y 593), 0.8 px (y 599) and 1.0 px (y 605) *behind* the target's own bare contour.
- Above the knob the target uses bare + 1.
- **Fix:** set the front edge to the bare contour − 1, i.e. about (664.2,593) to (667.6,605).

**M5. The profile upper-pole change reaches the collar trim.**
- The red trim meets the clothed contour at y ≈ 520-534 (red at x 744, 739, 734 and 727 at y 520, 524, 528 and 532).
- The target moves the contour 2.5-5.5 px at s 45-50 (y 526-531).
- **Fix:** move the trim's front end with the contour, or limit the change to s ≤ 40.

**M6. Risk that the user sees little change at the nipple column.** This is for the design reviewer.

| | Hem top / bottom at the nipple column | Fold | Exposed | Lune area |
|---|---|---|---|---|
| v14 | 599.5 / 612.5 | 645.5 | 33 | 2783 |
| Target | 596 / 608 | 643.3 | 35 | 2735 |
| Rejected fix16 | 605.5 / 617 | 650.5 | 33.5 | — |

- The visible change comes from elsewhere:
  - the lateral hem: 12 px higher at x 680 (612 → 599.7);
  - the medial closure: v14's under-curve ink stops at (770,626), 18 px below the hem;
  - the new medial line;
  - the bare lateral bulge.
- The task context's "front v14" levels (605/618, 627, 651) are actually fix16's levels (DECISIONS W3).

### Low

- **L1. The upper-pole gain is overstated.**
  - The v14 table uses the ink midline, but the apex (663) is the outer ink edge.
  - Against the outer edge the gain is 5.5, 6.5, 6.5, 5.5 and 2.5 px at s 10, 20, 40, 45 and 50. The target claims 6.5, 7.5, 8.5, 7.5 and 4.5.
  - Measured the same way, the belly is 3 px ahead of the apex, not 2.
- **L2. The herright v14a offset is understated.** Its lower pole is 5-7 px forward (y 595-635), not 4-5, and it is 9 px forward at y 560-565.
- **L3. The MD and JSON disagree on small numbers.**
  - Lowest point: 715.5 vs 715.0 (her left 884.5 vs 885.0).
  - Lit oval: 713.5 vs 713.0.
  - Centre tan line: 614.6 vs 615.0.
  - "Ball bump 14.3 px above the hem" is true only of the lateral balls; the medial balls (732 / 868) are 12.0 px above.
- **L4. The line ends miss the outlines.**
  - The front hem and tan line end at x 640 / 960. The side outline ink is at 634-637 / 963-966 (y 613-625), which leaves a 3-6 px gap.
  - The profile hem and tan line end at x 840, overlapping the arm's outline ink (835-838) by 2-5 px.
- **L5. The legends describe option O.** The clothed overlay and the evidence-sheet legend call the blue line "where the light strip ends / tan starts". Under the default soft ramp there is no visible edge there.
- **L6. The front bare lateral line crosses v14's, and this is not stated.**
  - It sits 5-7 px further out at y 590-610 and about 6 px further in at y 562-566.
  - v14's junction ink into the armpit (y 546-566, x 638-652) has to be removed.
