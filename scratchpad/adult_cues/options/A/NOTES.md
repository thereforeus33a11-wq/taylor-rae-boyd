# Option A: body and neck cues, face kept

Built from the canon clothed front and his-left views. All of it is pixel work in Python: no image model was used and the spend was $0. Script: `adult_cues/tools/opt_A.py`. It uses `canon.py`, `paint.py`, `blush.py`, `warp.py` and `guards.py`.

Files: `front.png` and `hisleft.png` (both 1664x2496 RGB, same framing as the canon), `diff_front.png` and `diff_hisleft.png` (white marks a changed pixel), and `build_log.json`.

## What changed

**Face.** The face is untouched apart from the blush, which is cut to 50%. Base skin is (229,196,189) on the front and (224,187,178) on his left. Freckles, moles, lines, piercings and the lips are masked out, so they keep their detail.

| Skin R-G, face blush area | Canon (mean / p90) | Option A (mean / p90) |
|---|---|---|
| Front | 56.8 / 72 | 47.5 / 56 |
| His left | 51.9 / 72 | 45.9 / 57 |

**Front neck.**
- Two sternocleidomastoid tendon lines. On his right they run from (816,545) to (835,583); on his left from (878,539) to (861,578). Each has a soft highlight about 3 px to one side.
- A small Adam's apple: a lit bump at (853,545), about 15x13 px, with a short contour line underneath.
- Collarbones that follow the canon's own lines. On his left the line runs from (861,581) to (992,553); on his right, only the inner half, from (836,584) to (776,570). Each line is about 25% darker, with a highlight 3 px above and a soft shadow 4 px below.
- A shadow at the throat notch, at (848,587).

**Front hands and forearms.**
- Knuckle creases at 36% and 68% along each finger, and at 50% on the thumb.
- A 1 px bulge at each joint.
- Fingertip pink cut by 40%, toward the arm-skin colour.
- Two faint tendon lines on each forearm.

**Front midriff.** Everything here stops at y 996, above the protected fly box.
- The midline is extended down to y 946.
- Faint upper-ab lines at y 905 and y 950.
- Flank lines 13 px inside the outline, running from y 888 to y 992.
- Short hip lines from y 952 to y 992.

**His left.**
- An Adam's apple bump on the throat outline, from (805,539) through (800,547) to (805,557).
- A soft tendon line with a shadow, from (851,534) to (825,566).
- A stronger collarbone, from (825,567) to (860,557).
- Knuckle creases at 45% on the three visible fingers.
- An oblique line on the side of the midriff, from (712,888) to (716,990), with a rib-edge hint.

**Unchanged.** The chest, the tee, the jeans, the open fly with its pubic hair, the hair, the eyes and every proportion.

## Checks (`guards.py`, against the canon)

| | Front | His left |
|---|---|---|
| Changed pixels | 26,909 | 14,220 |
| Changed-pixel bbox (x0,y0,x1,y1) | [229, 379, 1446, 1286] | [666, 326, 930, 1449] |
| Protected box changed px | 0 (box 600,1000,1100,1340) | 0 (box 600,1000,790,1340) |
| Chest-box tee pixels changed | 0 of 85,226 | 0 of 63,315 |
| Changes outside the declared boxes | 0 | 0 |

The declared boxes are the face blush box, the neck box, the hand boxes and the midriff box, which ends at y 996. They are listed in `opt_A.py`.

Measured proportions are the same as the canon: front 5.47 heads tall and his left 5.50, with the crown, chin and soles unchanged. The figures are in `options/measurements.json`.

## Deviations from the plan, and why

- **Collarbones.** They follow the canon's existing collarbone lines, not the plan's endpoints. A new line laid beside the drawn one read as a double collarbone.
- **Front neck box.** It was widened to x 766 so that the inner end of his right collarbone fits inside it.
- **Line colour.** Lines use a warm multiply (about 24% darker, reddish) rather than a plain grey darken, so they match the canon's warm line colour.

## Visible flaws

- **Hard to see at full-body size.** At 1/3 scale only the reduced blush and the collarbones read clearly. The tendons, the Adam's apple and the knuckle creases show at 1:1.
- **Front Adam's apple.** It is deliberately small and soft. A larger one looked like a lump or bubble at this art style's level of detail.
- **His-left tendon.** It is a soft shadowed line rather than a drawn line, and it is faint.
- **Knuckle creases.** On the small fingers they are only 2-3 px long.

No other artefacts were found at 1:1.
