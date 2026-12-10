# Skull navel barbell: off

Item: p_navel_skull. Underlayer: `skin_navel_under`.

How: Procedural (`tools/navel_build.py`): a membrane fill of his belly skin over the hole, minus a navel profile taken from his own crease (a soft vertical crease into a teardrop hollow), grain matched to his skin (sd 1.91), gradient-domain seam. 7 stray jeans pixels in the barbell's area moved to the barbell layer (dressed picture unchanged), so they go with it.

Cost: $0.0000 (no image edits)

Files: under/navel/skin_navel_under.png (md5 75a1289155c74f31e6effcaa283421bc, z 11); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

A soft pink vertical crease and a small hollow in his skin tones; the freckle to the upper right kept; no outline added (his belly has none). Checked at 5x and 10x (`look_5x.png`, `off_10x.png`).

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 5
- enclosed background pockets that were not background dressed: 0 (0 px, largest 0 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [1.7, 0.19, 0.56]
- The 5 changed pixels outside the footprint are the moved jeans specks.

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: not passed

Fails (b). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
