# Fingerless glove, his left hand: off

Item: gloves_L. Underlayer: `skin_hands_under_L`.

How: As the right hand (2 tries, second kept: `under/hands_L/try2.png`).

Cost: $0.0714 (two image edits)

Files: under/hands_L/t2/skin_hands_under_L.png (md5 0cb4610d0a604cbe67ebde1a089d097a, z 7); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

As the right hand, mirrored; digits and outline match his left fingers.

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 40
- enclosed background pockets that were not background dressed: 1 (26 px, largest 26 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-29.58, -33.66, -32.58]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- The enclosed background pocket is the space between two fingers, now closed by the web of the hand.

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
