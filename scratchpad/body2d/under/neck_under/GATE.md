# Choker: off

Item: choker (choker_plain). Underlayer: `skin_neck_under`.

How: One image-model edit (`under/neck_under/try1.png`), kept inside the choker mask plus the band of the choker's cast shadow on his neck; the old shadow edge line replaced by the local median; 79 choker pixels the split had put on `hair_front` moved to the choker layer (`tools/neck_build.py`).

Cost: $0.0357 (one image edit)

Files: under/neck_under/skin_neck_under.png (md5 c7810762e3729600328f19dfa26eacc9, z 4); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The chin shadow continues down the neck as one cel shadow, the lit base below it; the neck outlines run through; the mole at the lower left kept. Checked at 3x-10x (`compare_3x.png`, `vnotch_8x.png`).

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 606
- enclosed background pockets that were not background dressed: 1 (1 px, largest 1 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-5.34, -5.12, -5.22]
- The 606 changed pixels below the band are the choker's cast shadow on his neck, which goes with it (PLAN 3 row 5).

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
