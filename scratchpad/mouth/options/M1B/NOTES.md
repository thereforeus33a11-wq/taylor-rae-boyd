# M1B: M1 smirk, with a faint flush on the nose

Front view only, 1664 x 2496. Built from `options/M1/front.png` (the smug lopsided smirk). The only change from M1 is the blush across the bridge of his nose, cut back to a faint flush. Readers had called the heavy nose blush shy.

`face_2x.png`: M1 (left) and M1B (right), face at 2x.

## What changed
- **Nose-bridge blush:** cut to about a quarter of its strength. Bridge median colour went from #D38E89 to #DEADA8. His bare skin is about #E3BAB4 to #E7C1BB, so a light pink flush still shows.
- **Freckles:** all kept, in the same places and with the same contrast. Before and after I counted 46 vs 45 detected specks, and the mean contrast was 34.6 vs 34.3. The lift scales each pixel by its local background, so every freckle stays exactly as dark against the skin around it.
- **Cheekbone blush:** kept. Both cores are unchanged: at x 790 #CA8886 became #CA8987, and at x 886 #C6827E became #C78480. Only their inner edges, where they met the nose, fade a little lighter: at x 800 #D89E9A became #DCA8A3, and at x 876 #CF908D became #D59F9B.
- **Kept untouched:** the nose glint, septum ring, hair points over the bridge, eyes, liner, under-eye shadow, moles and the soft shading under the nose tip. Dark lines, hair and metal were masked out of the lift. The mouth is M1's.

## Method
Pixel work only, with no image-model calls ($0.00, logged in `mouth/spend.jsonl`).
1. The smooth blush layer was estimated with a 9 px median filter and a small blur, so the freckles are not part of it.
2. Inside a feathered oval on the nose bridge (centre (838, 402), about 30 x 17 px core), that layer was moved 75% of the way toward his bare skin tone (#E3BAB4). The effect fades out toward the cheeks and over the nose tip, above the septum ring.
3. Each pixel was scaled by the same ratio as the smooth layer under it. Only lightening is allowed (ratio 1.0 to 1.3).

## Checks
| Check | Result |
|---|---|
| Pixels changed vs M1 | 3686, all inside x 789-887, y 376-427 (nose and inner cheeks) |
| Largest single change | 50 levels (centre of the bridge) |
| Mouth, eyes, hair, body, outfit | identical to M1 |
| Freckles on the bridge | 45 of 46 detected after; contrast unchanged |

I compared it with M1 at 1x, at 6x on the nose and as a full-body thumbnail. I found no seams, rings or halos. The glint is a little cleaner because the pink ring around it is gone. At thumbnail size, the face reads less flushed through the middle and the cheeks still read blushed.

## Rebuild
`python3 mouth/tools/nose_blush_lift.py 0.75 <out.png>` (reads `options/M1/front.png`; the result matches `front.png` byte for byte).
