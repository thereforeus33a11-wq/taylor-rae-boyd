# Skull navel barbell: off

Item: p_navel_skull. Underlayer: `skin_navel_under`.

How: Procedural (`tools/navel_build.py`): a membrane fill of his belly skin over the hole, minus a navel profile taken from his own crease (a soft vertical crease into a teardrop hollow), grain matched to his skin (sd 1.91), gradient-domain seam. 7 stray jeans pixels in the barbell's area moved to the barbell layer (dressed picture unchanged), so they go with it. Softened 9 Dec (`tools/navel_soften.py`, art review): above the lower end of his navel that shows below the barbell in body.jpg, the hollow is a small vertical slit with a rounded top that fades into his skin's vertical shading, in place of a sharp upward point. Before/after: `under/navel/soften/navel_dressed_old_new_8x.png`.

Cost: $0.0000 (no image edits)

Files: under/navel/skin_navel_under.png (md5 467c30c2a44982387b78aa65a3e96a29, z 11); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

A soft pink vertical crease and a small vertical slit with a rounded top in his skin tones; the freckle to the upper right kept; no outline added (his belly has none). Checked at 5x and 10x (`look_5x.png`, `off_10x.png`).

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 5
- enclosed background pockets that were not background dressed: 0 (0 px, largest 0 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [1.69, 0.18, 0.55]
- The 5 changed pixels outside the footprint are the moved jeans specks.

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
