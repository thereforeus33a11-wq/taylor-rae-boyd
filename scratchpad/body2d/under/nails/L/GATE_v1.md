# Black polish, his left hand: off

Item: nails_L. Underlayer: `skin_tips_L`.

How: Procedural, as the right hand (`tools/nails_build.py --side L`).

Cost: $0.0000 (no image edits)

Files: under/nails/L/skin_tips_L.png (md5 e6682092bb61c1fd6cff377de56b9264, z 9); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Fail

As the right hand: 1 px aliased outline, and a notch on the thumb nail's free edge. Same fix.

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 4 (4 px, largest 1 px)
- halo pixels 1.5-6 px outside every drawn layer: 132
- colour step across the underlayer edge (in minus out, RGB): [-30.84, -33.88, -34.58]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- The fringe pixels are the polish layer's own light soft edge, kept as drawn.

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: not passed

Fails (b) and (a). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: the fix named in (a); a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
