# Artist C: front chest vs side views

All numbers are in front px (the v14 frame).
Side levels use the chest transform: y_side = y_front - 5.19.
The numbers come from levels.py and are stored in crossview.json.
The picture is levels_front_side.png. It shows front C on the left and her-left side v14 on the right. Bare is on top and clothed below.

| level | artist C | side (front px) | target | tol | C - side |
|---|---|---|---|---|---|
| breast top (soft) | 535 | 535.2 | 535 | 4 | -0.2 |
| nipple | 579 | 581.2 | 579 | 0 | -2.2 |
| hem top at apex | 605 | 605.2 | 605 | 3 | -0.2 |
| hem bottom at apex | 618 | 618.2 | 618 | 3 | -0.2 |
| bare tan line at apex | 627 | n/a | 627 | 2 | n/a |
| lowest fold (ink centre) | 650 | 651.2 | 651 | 3 | -1.2 |

All six levels are inside the target tolerance.

## How each level was read

- Breast top. The top has no ink, so it is read as an iso-luma crossing. For each column, it is the first row where C reaches the luma v14 has at row 545. I used ten columns, five per breast. The rows were 534 to 536, with a median of 535.
- Nipple. The nipples were kept at 579 on purpose. The areola discs (r = 14 around x 709 and 891) are pixel-identical to v14 in both images. The side nipple is 2.2 px lower. The target keeps the front at 579 (DECISIONS E).
- Hem. This is the first and last dark row of the red hem band at the apex column (x 713, mirrored at 887). Both sides read 605 and 618.
- Tan line. This is the first row below 600 with G/R < 0.745 at the apex column. Bare and clothed both read 627 on both sides.
- Fold. The lowest ink row over x 700-740 (mirrored at 860-900) is 651, so the ink centre is about 650.

## Size and proportion

- Width. The lateral ink centre at y 593 is x 653.5 on her right and 945.5 on her left. These are pixel indices. With pixel centres at index + 0.5, the two edges mirror each other exactly about x = 800. Measured to the medial edge at 786, the width is 132.5 px. The target is about 132.
- Height. From the top (535) to the fold ink centre (650), the height is 115 px. The side base height is 116 px.
- Shape. The bust is small and round, with the fuller part in the lower pole. The lower pole sits in tan core shadow below the tan line. The ink paths, mound shapes, hem and tan line are mirrored about x 800. The shading under them keeps v14's small left/right differences.
- For reference, v14 read: top about 545, hem 598/612, tan line 622, lowest fold ink row 646, lateral ink x 656.5 and 943.5. So v14's top was 10 px too low, and its hem and tan line were 5-7 px too high against the side view. The mound was only about 100 px tall.

## Clothed vs bare

- Clothed and bare agree below the tan line. Inside the mask, the mean luma difference there is 0.1. 0.8 % of pixels differ by more than 2, all at the hem ink and the lateral joint.
- In the strip between the hem and the tan line, the clothed image keeps v14's flat clothed strip colour. Its mean luma difference from bare is 8.6. In v14 the same difference was 12.3.
