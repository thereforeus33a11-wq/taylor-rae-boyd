# Option C: option B plus small face cues (head 0.865)

Built on option B's approach. Everything is pixel work in Python. The image tool was not used, so the spend for this step is $0. Scripts are in `adult_cues/tools/`: `opt_C.py`, `facecues.py` and `headscale_cd.py`.

Files:
- `front.png` and `hisleft.png`: 1664x2496 RGB, same framing as the canon.
- `diff_front.png` and `diff_hisleft.png`: changed pixels against the canon.
- `build_log.json`.

Comparison sheets (canon | A | B | C | D) are in `options/`:
- `sheet_CD_front.png` and `sheet_CD_hisleft.png`: full body at 1/3 size.
- `sheet_CD_front_head.png` and `sheet_CD_hisleft_head.png`: head and neck at 1:1.

Measurements are in `options/measurements_CD.json`.

## What changed, beyond option B

All face changes are made at canon size, before the head is scaled, so they go through a single resample.

**Mouth**

| Change | Front | His left |
|---|---|---|
| Lower lip, vertical squash | 0.75 | Lips pulled back 4 px |
| Mouth width | 44 to 48 px (x1.09) | |
| Centre shine on the lower lip | Removed (44 px) | |

The mouth corners keep their height, so his slight head tilt stays.

**Lower face**
- The chin is 7 px lower at canon size: 507 to 514 on the front.
- The chin has a soft flat base about 14 px wide.
- Mouth to chin goes from 50 to 56.5 px at canon size.
- The jaw corners are not pushed in C.

**Eyes**
- The iris is scaled to 0.89 as its own layer, over a rebuilt white of the eye. The catchlight is put back on top.
- The upper lid is 2 px lower in both views.
- The inner corner of his left eye moves 3 px in.
- On his left profile, the lid is lowered with a smooth 2 px field. That also shortens the visible iris.

**Blush**
- The smooth face blush is cut to 30% of the canon (70% removed). Freckles keep their detail.
- The shoulder and elbow blush is cut to 70% of the canon (30% removed). This applies to skin only and never to the tee.

| Measured redness index, vs canon | Front | His left |
|---|---|---|
| Face | 0.38 | 0.44 |
| Shoulders | 0.87 | 0.74 |
| Elbows | 0.78 | 0.70 |

The index also counts freckles and shading, so it drops less than the smooth blush does.

**Head**
- The head is scaled to 0.865 in one Lanczos step.
- Front: the scale is about an effective anchor of (842, 462.2), so the new, longer chin lands at y 507, where the canon chin is. The choker does not move.
- His left: the anchor is (834.9, 473.1), so the under-jaw corner lands where B put it, at (799.5, 492.6).
- The round piercings (labrets and the lip bites) are re-stamped round at their new centres, so the warp does not stretch them.

**Clean-up the smaller head needed**
- Front chin band: the head layer's bottom edge in the neck columns is a smooth sub-pixel cut, so the flat chin base has no stair-steps.
- Front neck plate: the neck plate under the new jaw is made by stretching the top 10 canon neck rows. It is capped 2 px above the choker.
- Right side of the neck: the canon outline and its light rim, between the choker and the shoulder, are restored (486 px). B's background fill had clipped a small notch there.
- His-left nape: a small box behind the nape is refilled with background before the head goes on (178 px). This is where the canon strand lay over the choker's back end. The choker's slanted back end is redrawn with a clean anti-aliased edge.

**Unchanged**
- Body, clothes and soles (y 2453).
- The chest/tee area.
- The protected boxes, which are byte-identical to the canon.

## Proportions (`options/measurements_CD.json`)

| | Canon | B | C |
|---|---|---|---|
| Front: crown / chin | 72 / 507 | 124 / 507 | 124 / 507 |
| Front: head height | 435 px | 383 px | 383 px |
| Front: heads tall | 5.47 | 6.08 | 6.08 |
| Front: hair mass / shoulders | 0.89 | 0.79 | 0.78 |
| Front: face width / shoulders | 0.47 | 0.42 | 0.41 |
| Front: neck / face width | 0.45 | 0.51 | 0.52 |
| His left: crown / chin | 67 / 501 | 118 / 499.7 | 122 / 502.8 |
| His left: heads tall | 5.50 | 6.12 | 6.12 |

The head is smaller than B's, but the lower face is 7 px longer, so crown to chin stays at 383 px.

## Checks (`guards.py`, against the canon)

| | Front | His left |
|---|---|---|
| Changed pixels | 194,851 | 189,899 |
| Changed-pixel bbox (x0,y0,x1,y1) | [229, 58, 1446, 1286] | [576, 59, 1093, 1449] |
| Changed against B | 134,128 px, bbox [463, 117, 1210, 983] | 129,896 px, bbox [612, 113, 1060, 1043] |
| Protected box changed px | 0 (byte-identical) | 0 (byte-identical) |
| Chest-box tee pixels changed | 0 of 85,226 | 0 of 63,315 |
| Changes outside the declared boxes | 0 | 0 |

The declared boxes are B's boxes plus the four front and two his-left shoulder/elbow blush boxes.

## Deviations from the plan, and why

- **No iris shrink on his left profile.** In profile the iris borders the eyeliner, not the white of the eye. Scaling it as a layer left a white ring. Only the lid is lowered there, which makes the visible iris shorter.
- **His right eye's inner corner is not moved.** A hair strand crosses that corner. Only his left eye's inner corner moves the 3 px.
- **Mouth corners are not levelled.** This keeps his head tilt.
- **The jaw outline is not re-stroked.** It is warped with the face, so the line weight stays the canon's.
- **Extra clean-up.** The chin band, neck plate, neck rim and nape fixes above were not in the plan. The smaller head and the longer chin exposed those spots.

## Visible flaws

- **Paler face.** With the face blush down to 30%, the cheeks read paler and the freckles stand out more than in the canon.
- **Thinner lower lip.** The lower lip is thinner and the centre shine is gone. The mouth reads relaxed and a little flat.
- **Small changes overall.** The face cues are small: he still reads as his OG face. Heads-tall stays at B's 6.08, because the longer chin offsets the smaller head.
- **Inherited from B.**
  - The background behind the old, larger head is rebuilt.
  - On his left, the back hair covers less of the choker, so its back end shows. It now has a clean slanted end.
- **Checked at 6-8x and found clean.** The nape, the choker ends, the right neck outline, the chin band and the strand joins. The thin hair wisp next to the white strand on the front is canon art (it is in B too).
