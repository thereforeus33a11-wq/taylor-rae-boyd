# Fingerless glove, his right hand: off

Item: gloves_R. Underlayer: `skin_hands_under_R`.

How: One image-model edit per try (2 tries, second kept: `under/hands_R/try2.png`), registered, kept inside the glove mask grown 4 px, colour-matched on his own finger skin, edges re-unmixed (`tools/hands_build.py`).

Cost: $0.0714 (two image edits)

Files: under/hands_R/t2/skin_hands_under_R.png (md5 794a1670dd1634ad1324439b8e9f704c, z 6); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

A bare palm-forward hand: pinker palm with cel shading, thenar pad and palm crease, wrist tendon lines, five digits joining the fingers he already shows, maroon outline at his weight.

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 27
- enclosed background pockets that were not background dressed: 2 (29 px, largest 24 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-31.52, -31.64, -29.95]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- The enclosed background pocket is the space between two fingers, now closed by the web of the hand.

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
