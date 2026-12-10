# Option D: option C pushed further (head 0.81, longer neck, wider shoulders)

Built the same way as option C, with stronger settings, then a neck lift and, on the front, a shoulder widening. Everything is pixel work in Python. The image tool was not used, so the spend for this step is $0. Scripts are in `adult_cues/tools/`: `opt_D.py` (which runs `opt_C.py` with D's settings), `harmonic.py`, `facecues.py` and `headscale_cd.py`.

Files:
- `front.png` and `hisleft.png`: 1664x2496 RGB, same framing as the canon.
- `diff_front.png` and `diff_hisleft.png`: changed pixels against the canon.
- `build_log.json`.

The comparison sheets are `options/sheet_CD_*.png`, and the measurements are in `options/measurements_CD.json`.

## What changed, beyond the canon

**Face**

| | C | D |
|---|---|---|
| Lower lip squash / mouth width | 0.75 / 44 to 48 px | same |
| Profile lips pulled back | 4 px | same |
| Chin lower, at canon size | 7 px | 10 px (507 to 517) |
| Flat chin base | about 14 px | about 22 px |
| Mouth to chin, at canon size (canon 50) | 56.5 px | 60 px |
| Jaw corners pushed out and down | none | 5 px, at (775,468) and (912,462) |
| Iris scale | 0.89 | 0.85 |
| Upper lid lower | 2 px | 3 px (both views) |
| His-left inner eye corner in | 3 px | 3 px |
| Face blush kept | 30% | 15% |
| Shoulder and elbow blush kept | 70% | 50% |

| Measured redness index, vs canon | Front | His left |
|---|---|---|
| Face | 0.28 | 0.34 |
| Shoulders | 0.76 | 0.57 |
| Elbows | 0.63 | 0.54 |

The index also counts freckles and shading, so it drops less than the smooth blush does.

**Head**
- The head is scaled to 0.81 in one Lanczos step.
- Front: the effective anchor is (842, 464.4), so the chin lands at y 507 before the lift.
- His left: the effective anchor is (819.4, 467.9), so the under-jaw corner lands where B put it.
- The piercings are re-stamped round, as in C.

**Neck lift: 12 px**
- The head and choker move up 12 px together.
- Everything from the trapezius and shoulder line down is fixed, so the neck below the choker is stretched.
- It is a smooth harmonic field. The head and choker are exactly -12 px and the fixed body is exactly 0. Black tee pixels and the guard's tee mask are held fixed.

| | Front | His left |
|---|---|---|
| Field area (ROI) | (540,0,1130,662) | (560,0,1100,700) |
| Choker bottom | 536 to 524 | 506-541 to 494-529 |
| Chin on the sheet | 507 to 495 | |

**Front shoulders: 443 to 467 px at y 635 (+12 per side)**
- A harmonic field over (450,520,1250,820).
- The left and right shoulder caps (y 575-690) move out 12 px.
- The field fades to 0 at y 800 and at the neck.
- The tee pixels in the chest box stay fixed.
- The small tear in the right sleeve, at x 1025-1043, y 665, crosses the chest-box edge. It stays put, and the push starts 16 px away from it.

**His left.** No width change, as planned.

**Clean-up.** The same as C: the smooth chin-band cut, the stretched neck plate, the right neck outline restored (478 px), and the nape refill with the anti-aliased choker back end (178 px).

**Unchanged**
- Body below the shoulders, clothes and soles (y 2453).
- The chest/tee area.
- The protected boxes, which are byte-identical to the canon.

## Proportions (`options/measurements_CD.json`)

| | Canon | B | C | D |
|---|---|---|---|---|
| Front: crown / chin | 72 / 507 | 124 / 507 | 124 / 507 | 134 / 495 |
| Front: head height | 435 px | 383 px | 383 px | 361 px |
| Front: heads tall | 5.47 | 6.08 | 6.08 | 6.42 |
| Front: shoulder width at y 635 | 443 | 443 | 443 | 467 |
| Front: hair mass / shoulders | 0.89 | 0.79 | 0.78 | 0.69 |
| Front: face width / shoulders | 0.47 | 0.42 | 0.41 | 0.36 |
| Front: neck / face width | 0.45 | 0.51 | 0.52 | 0.56 |
| His left: crown / chin | 67 / 501 | 118 / 499.7 | 122 / 502.8 | 133 / 490.2 |
| His left: heads tall | 5.50 | 6.12 | 6.12 | 6.50 |

## Checks (`guards.py`, against the canon)

| | Front | His left |
|---|---|---|
| Changed pixels | 433,723 | 300,082 |
| Changed-pixel bbox (x0,y0,x1,y1) | [229, 0, 1446, 1286] | [561, 2, 1099, 1449] |
| Changed against C | 415,077 px, bbox [454, 0, 1244, 985] | 286,577 px, bbox [561, 2, 1099, 1044] |
| Protected box changed px | 0 (byte-identical) | 0 (byte-identical) |
| Chest-box tee pixels changed | 0 of 85,226 | 0 of 63,315 |
| Changes outside the declared boxes | 0 | 0 |

The declared boxes are C's boxes plus the lift area and, on the front, the shoulder area. The number of changed pixels is large because the lift moves the whole head and neck by 12 px. Every moved pixel counts, even where the picture looks the same.

## Deviations from the plan, and why

- **The upper arms do not move as a block.** The chest-box guard holds every tee pixel from y 600 down. The widening therefore fades out by y 800, instead of moving the whole arm.
- **The right sleeve tear stays fixed.** It crosses the chest-box edge. Moving only its outer half split it in two.
- **The same deviations as C.** No iris shrink in profile (only the lid), his right eye's inner corner is not moved (a hair strand crosses it), the mouth corners are not levelled, and the jaw is not re-stroked.
- **Extra clean-up.** As in C.

## Visible flaws

- **Jaw corners.** The 5 px push reads as a firmer, more adult jaw at full size. At 2x, the cheek line bends at a visible angle where it meets the jaw on both sides, so it is more angular than his canon face. This is the strongest face change. It still reads as him, so I kept it. Dropping `jaw` to 0 in `opt_D.py` removes it.
- **Eyes look hooded.** The 3 px lid drop and the 0.85 iris make his eyes read sleepy or bored, most of all his left eye.
- **Neck.** The neck is long and slim against the wider shoulders. On his left, the small throat bump from A, under the choker, is stretched taller by the lift.
- **Small head.** Hair mass / shoulders drops to 0.69 (canon 0.89), so the silhouette changes a lot from the canon.
- **Sleeves.** Because of the guard, the sleeve tops widen while the lower sleeve and the tee body stay put. The sleeves flare a little more at the shoulder than in the canon.
- **His-left nape.** The back hair sits clearly above the choker, and the choker's back end is a clean slanted cut that the canon hid under hair.
- **Checked and found clean.** At 6-8x: the nape, the choker ends, the right neck outline, the right sleeve tear and the strand joins. At 2x: the shoulders.
