# Option B: option A plus a smaller head (0.88)

Built on option A. The head layer (hair, face, ears and piercings) is scaled to 0.88 as one piece, about the chin/neck join. All of it is pixel work in Python: no image model was used and the spend was $0. Scripts: `adult_cues/tools/opt_B.py` and `headscale.py`.

Files: `front.png` and `hisleft.png` (both 1664x2496 RGB, same framing as the canon), `diff_front.png` and `diff_hisleft.png` (changed pixels against the canon), and `build_log.json`.

## What changed, beyond option A

**Head.** The head is scaled to 0.88 in one Lanczos resample, so the face, hair and piercings keep their look.

| | Front | His left |
|---|---|---|
| Anchor | (842,507), the chin centre | (840,490), the under-jaw/neck join |
| Effect at the chin | Chin stays at y 507 | Chin moves from y 501 to y 499.7 |

**Background.** The background behind the old, larger head is rebuilt. It uses a smooth fill plus grain taken from clean background strips in the same rows.

**Front neck.** The canon neck column (x 800-897) is extended up to the smaller jaw. It is drawn under the head layer at the seam, and over the back hair where that hair would show below the jaw. The choker and everything below it are unchanged.

**Front strand.** The long white/red strand is re-joined between rows 472 and 541, so the scaled upper part flows into the unchanged lower part. The horizontal shift is 12 px at the top and eases to 0.

**His left: throat.** The throat outline is re-drawn so it starts at the new under-jaw corner, (799.5,492.6), and still meets the choker where it did. The shift is 5.5 px at the top and eases to 0 at the choker.

**His left: strand.** The strand is re-joined between rows 470 and 512, with a 2.5 px shift.

**His left: nape.**
- The thin strand tip under the ear moves with the head. The neck skin and shadow under it are repainted, an area of about 8x40 px.
- The back hair now sits higher, so the choker's back end shows clean below it.

**Unchanged.** Body, clothes, soles (y 2453), the chest/tee area and the protected boxes.

## Proportions (`options/measurements.json`)

| | Canon / A | B |
|---|---|---|
| Front: crown | 72 | 124 |
| Front: head height, crown to chin | 435 px | 383 px |
| Front: heads tall | 5.47 | 6.08 |
| Front: hair mass / shoulders | 0.89 | 0.79 |
| Front: face width / shoulders | 0.47 | 0.42 |
| Front: neck / face width | 0.45 | 0.51 |
| His left: crown | 67 | 118 |
| His left: heads tall | 5.50 | 6.12 |

## Checks (`guards.py`, against the canon)

| | Front | His left |
|---|---|---|
| Changed pixels against the canon | 170,755 | 165,584 |
| Changed-pixel bbox (x0,y0,x1,y1) | [229, 58, 1446, 1286] | [576, 59, 1093, 1449] |
| Head step against A: changed px | 154,064 | 160,937 |
| Head step against A: bbox | [585, 58, 1072, 541] | [576, 59, 1093, 539] |
| Protected box changed px | 0 | 0 |
| Chest-box tee pixels changed | 0 of 85,226 | 0 of 63,315 |
| Changes outside the declared boxes | 0 | 0 |

The declared boxes are option A's boxes plus a head box: (540,20,1130,560) on the front and (540,20,1130,600) on his left.

## Deviations from the plan, and why

- **His-left anchor.** It is at x 840, not x 860. That keeps the head centred on the neck and halves the shifts needed: the strand shift drops from 4.9 to 2.5 px and the throat shift from 8 to 5.5 px.
- **Front anchor.** It is (842,507), the measured chin centre, so the chin and choker do not move.
- **Strand joins.** They run over rows 472-541 on the front and 470-512 on his left. A shorter join on the front gave the strand an S-kink.
- **His-left nape.** The neck plate under the ear is split from the hair by colour: the hair is violet, while the neck skin and its shadow are warm. That stops the neck shadow from moving with the hair.

## Visible flaws

- **Head now small against the hair.** The hair now reads narrower than the shoulders (hair mass / shoulders drops from 0.89 to 0.79). The neck looks a little wider against the smaller face (neck / face width goes from 0.45 to 0.51). This is what the option is meant to do, but it changes the silhouette.
- **His-left choker.** The back hair now covers less of the choker. The choker's back end shows as a short squared end where the canon hid it under hair.
- **His-left repaint under the ear.** The repainted neck patch is slightly softer than hand-drawn cel shading at 1:1. It is not noticeable at full-body size.
- **Rebuilt background.** Checked at 2x where the old hair spikes were. The grain matches the canon and there is no ghost of the old hair outline. No flaw found.
- **Front strand.** The strand bends very gently over the join rows. It reads as natural hair flow.

There are no seams, halos or leftover old-hair fragments at 1:1. I checked the jaw seam, the strand joins, the hair tips, the nape and the choker end.
