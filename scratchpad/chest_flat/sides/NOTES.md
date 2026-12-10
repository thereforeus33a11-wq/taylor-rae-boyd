# Flat chest: side views and back (8 Dec)

## Result
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_flat/final/clothed_hisleft.png  (1664x2496, same as the original)
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_flat/final/clothed_hisright.png (1664x2496, same as the original)
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/chest_flat/final/clothed_back.png     (byte-identical copy of the original)
- The originals were not changed. Working copies are in sides/orig/.

## Method
I edited the pixels directly with a deterministic per-row liquify (sides/warp.py, warp3.py, warp4.py, build_final.py). No image model was used, so the spend is $0.
- In each row from the top of the pec to just above the hem, the front of the torso is pushed back. The new front line runs from the top of the pec, on the original outline, straight to the original hem front, with a soft pec swell of 8 px. This happens in rows y 598-846 on his left and y 572-817 on his right.
- The front edge keeps its own outline, rim light and halo, because the warp has slope 1 at the edge. The compression is spread through the black tee interior up to a protected limit, so the sleeve, arm, shoulder and hair strand are untouched.
- The neckline, slits and upper-chest skin on his left move back with the chest surface.
- The background exposed where the bust used to be is rebuilt from the local background level and an unsheared copy of the grain, so no ghost of the old bust outline is left.
- The hem rows (torn teeth) and everything below them are unchanged.

## Changed area (diff masks in proof/diffmask_*.png)
| View | Changed box x0,y0,x1,y1 | Pixels changed | Box of changes > 8 levels |
|---|---|---|---|
| his left | 593,594,833,842 | 39,367 | 626,595,825,841 |
| his right | 843,569,1056,815 | 34,431 | 854,570,1024,814 |
| back | none | 0 | none |

These crops are byte-identical before and after (sha in proof/report.json):
- the head, face, hair, ears, all face/ear piercings and the choker (rows 0 to the box top, full width);
- everything below the box: navel skull, waist, hips, butt, jeans, boots;
- everything behind the box: shoulder, sleeve, arm, glove.

## Chest projection (front outline vs the chord from the neck base to the lower ribcage)
A is the neck base front: (803,565) on his left, (851,532) on his right. B is the stomach skin just under the hem: (669,864) on his left, (974,852) on his right.

| View | Before (perp. px) | After (perp. px) | Swell vs neck-to-hem line, before / after |
|---|---|---|---|
| his left | 91.2 (at y 719) | 29.4 (at y 676) | 88.0 / 23.9 |
| his right | 96.3 (at y 685) | 31.2 (at y 635) | 88.7 / 24.3 |

The two sides match within 2 px. Most of the remaining ~30 px is not pec: the torso front leans forward in these poses, and the original hem stands about 12-16 px off the stomach. The actual pec bow on the new tee line is about 8 px. Outline overlays are in proof/outline_overlay_*.png: red is before, green is after, blue is the chord.

## Back view
I measured the tee's side edges under the sleeves (y 760-850). They taper straight inward, from 679 to 698 on the image-left side and from 960 to 945 on the image-right side, with no outward bulge. No bust curve shows, so the file was copied unchanged.

## Honest flaws
- The hem was kept exactly, so the torn hem still stands about 12-16 px in front of the stomach. With the forward-leaning pose, the tee reads as a slightly boxy tee resting on the lower ribcage rather than hugging the stomach. I tried pulling the hem in (v2), but compositing the hem tooth over the stomach outline left artifacts, so I dropped it.
- The pec softness is subtle (8 px). The chest reads flat; the softness is only a gentle curve near the top. It can be tuned with B in build_final.py.
- The neckline slits on his left are compressed sideways by about 30-40% where the chest surface moved back. They are still recognisable.
- A faint lighter rim band stays inside the tee along the new front edge. It comes from the old bust rim light and reads as the tee's lit edge.
- Within about 18-30 px of the new edge, the background grain is slightly sheared. This only shows at roughly 10x contrast.
- No "ERASE" print is visible in profile, so no print work was needed here.

## Proof files (sides/proof/)
- chest_before_after_*.png
- outline_overlay_*.png
- diffmask_*.png
- sheet_before_after.png
- report.json
