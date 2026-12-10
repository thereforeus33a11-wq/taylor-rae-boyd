# Fingerless glove, his right hand: off

Item: gloves_R. Underlayer: `skin_hands_under_R`.

How: One image-model edit per try (2 tries, second kept: `under/hands_R/try2.png`), registered, kept inside the glove mask grown 4 px, colour-matched on his own finger skin, edges re-unmixed (`tools/hands_build.py`).

Cost: $0.0714 (two image edits)

Files: under/hands_R/t2/skin_hands_under_R.png (md5 794a1670dd1634ad1324439b8e9f704c, z 6); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

A bare palm-forward hand: pinker palm with cel shading, thenar pad and palm crease, wrist tendon lines, five digits joining the fingers he already shows, maroon outline at his weight.

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 27
- enclosed background pockets that were not background dressed: 2 (29 px, largest 24 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-31.52, -31.64, -29.95]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- The enclosed background pocket is the space between two fingers, now closed by the web of the hand.

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: not passed

Fails (b). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
