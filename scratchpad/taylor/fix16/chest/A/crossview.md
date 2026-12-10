# Artist A - crossview (front v16chest vs the side views)

Side levels are moved into front px with the chest transform: y_front = (y_side + 5.19) / 1.0004.
Front levels use the measure step's own rules (tools/measure_chest.py). levelsA.py measures them.
Raw numbers: `work/levels.json`. Picture: `levels_front_side.png`.

## Levels (front px; left and right breasts measure the same)

| level | side (side px) | side in front px | target | v14 | A | A - side |
|---|---|---|---|---|---|---|
| breast top (soft, no ink) | 530 | 535.2 | 535 +-4 | 545 | 535.0 | -0.2 |
| nipple | 576 | 581.2 | 579 kept | 579 | 579 (areola pixel-identical to v14) | -2.2 (kept by rule) |
| hem top at apex (x 708 / 892) | 600 | 605.2 | 605 +-3 | 600 | 605 | -0.2 |
| hem bottom at apex | 613 | 618.2 | 618 +-3 | 613 | 618 | -0.2 |
| bare tan line at apex | 629 | 634.2 | 627 +-2 | 623 | 628 | -6.2 (9-row strip rule) |
| lowest fold (skeleton) | 646 | 651.2 | 651 +-3 | 645 | 651 (x 707-732) | -0.2 |
| fold ink centre under apex | - | - | - | 644.3 | 650.9 (deepest 651.4) | -0.3 |

- The tan line follows RULES_V15: a 9-row pale strip under the hem (619-627). The side's strip is 14-16 rows. The target chose 627, and A follows it.
- The nipple stays at 579. The side predicts 581. The 2 px is inside the side's own tolerance, and moving the nipples was not allowed.

## Proportions

| item | side | target | v14 | A |
|---|---|---|---|---|
| top to fold | 116 | 116 | 100 | 116 |
| top to nipple | 46 | 44 | 34 | 44 |
| nipple to fold | 70 | 72 | 66 | 72 |
| upper-pole fraction | 0.40 | 0.38 | 0.34 | 0.38 |

- The front mound is now as tall as the side's. It no longer reads squat.
- The lowest point sits at x 707-732, close to the target's 716-724. The U is round, not squared.
- Width, measure convention (torso junction to medial ink end): v14 133, A 138. The ink now ends at (779.7, 621.8). The target end is about (782, 616).
- Width, mound edges: the lateral line is kept from v14 (x 656.6 at y 593; target 654, tol 3). The medial edge is the soft end near x 786.

## Shading vs the side

| place | side | target | v14 | A |
|---|---|---|---|---|
| lower pole (709,640) | #C6785E / #C2775C (core shadow) | #C67A60 | lit reveal | #C47A5F |
| under the fold (709,657) | cast shadow | #BA7256 fading to #E3A086 | #E9A38C | #BF745A |
| ribs (709,680) | - | #E3A086 | #E3A086 | #E3A086 |
| pale strip (709,623) | - | spec #E8C3A8 | #EDAD94 | #E8C2A5 |

- The lower pole now shows core shadow, like the side. The side's lower pole is full and nearly vertical, then tucks in at the fold. On the front this reads as the dark underside band plus the cast shadow under the fold.
- Pale and tan share one form shadow (DECISIONS C).

## Agreement and symmetry

- Clothed vs bare on visible skin below the hem (15,588 px in the mask): mean difference 0.15 levels. 40 px differ by more than 20. All 40 are within 5.5 px of the torso contour, where the clothed keeps v14's own anti-aliasing. v14 had a mean difference of 11.0 and 1,967 px over 20.
- Left vs right (mirror about x 800): 35 px differ by more than 8. v14 had 36. These are v14's own small asymmetries.
- The hem, strip and tan line match the side's hem at the front contour: 605/618 vs 605.2/618.2.
