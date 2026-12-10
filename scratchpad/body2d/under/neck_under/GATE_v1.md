# Choker: off

Item: choker (choker_plain). Underlayer: `skin_neck_under`.

How: One image-model edit (`under/neck_under/try1.png`), kept inside the choker mask plus the band of the choker's cast shadow on his neck; the old shadow edge line replaced by the local median; 79 choker pixels the split had put on `hair_front` moved to the choker layer (`tools/neck_build.py`).

Cost: $0.0357 (one image edit)

Files: under/neck_under/skin_neck_under.png (md5 c7810762e3729600328f19dfa26eacc9, z 4); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The chin shadow continues down the neck as one cel shadow, the lit base below it; the neck outlines run through; the mole at the lower left kept. Checked at 3x-10x (`compare_3x.png`, `vnotch_8x.png`).

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 606
- enclosed background pockets that were not background dressed: 1 (1 px, largest 1 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-5.34, -5.12, -5.22]
- The 606 changed pixels below the band are the choker's cast shadow on his neck, which goes with it (PLAN 3 row 5).

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: not passed

Fails (b). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
