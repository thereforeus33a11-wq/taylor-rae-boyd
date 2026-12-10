# Rim hoop, his right ear: off

Item: p_rim_R (ears). Underlayer: `skin_ear_under_rim_R`.

How: One image-model edit of his right ear with both pieces out (`under/ears_edit/try1_R.png`), kept inside this piece's mask grown 2 px (`tools/ears_build.py`).

Cost: $0.0179 (half of the $0.0357 right-ear edit)

Files: under/ears/p_rim_R/skin_ear_under_rim_R.png (md5 067f7536c97b6b53407b26d3bbc6d59e, z 20); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

Rim outline and its light inner band run through; a small dot marks the pierce point.

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 0 (0 px, largest 0 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-10.54, -5.38, -3.38]; this edge runs along his outlines in most places, so the step there is his line against skin or background

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
