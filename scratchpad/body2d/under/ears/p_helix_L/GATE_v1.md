# Helix stud, his left ear: off

Item: p_helix_L (ears). Underlayer: `skin_ear_under_helix_L`.

How: One image-model edit of his left ear with all three pieces out (`under/ears_edit/try1_L.png`), registered, colour-matched on his ear skin, kept inside this piece's mask grown 2 px, carried onto his pixels by a gradient-domain pass; the model's dark lines take his nearest line colour (`tools/ears_build.py`).

Cost: $0.0119 (one third of the $0.0357 left-ear edit)

Files: under/ears/p_helix_L/skin_ear_under_helix_L.png (md5 3f1804861305b4d44107bf534dd5eec7, z 17); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The rim outline runs through in his maroon line; the pierce point stays as a small dark dot like his other ear holes; the inner-ridge dashes are his own pixels. Checked at 4x-8x (`zone_2x.png`, `compare_4x.png`, `look_6x.png`).

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 0 (0 px, largest 0 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-35.33, -26.29, -22.57]; this edge runs along his outlines in most places, so the step there is his line against skin or background

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: not passed

Fails (b). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
