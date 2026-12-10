# Mid hoop, his left ear: off

Item: p_midhoop_L (ears). Underlayer: `skin_ear_under_midhoop_L`.

How: Same left-ear edit as the helix stud, kept inside this piece's mask (`tools/ears_build.py`). Mended 9 Dec (`tools/ear_mend.py`, art review): the patch on the rim takes the rim's tone (harmonic fill from the skin around it, its fine texture kept), and the ear's outline through it is one smooth curve with the profile it has above and below. Before/after: `under/ears/mend_v3/mid_dressed_old_new_10x.png`.

Cost: $0.0119 (one third of the $0.0357 left-ear edit); the mend cost nothing

Files: under/ears/p_midhoop_L/skin_ear_under_midhoop_L.png (md5 b571dd4a49a220543a137ecb725efdf9, z 18); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The rim highlight and the inner-ridge dashes continue through the gap. The refilled skin's mean colour is RGB [211.5, 162.8, 158.7] against [213.8, 162.2, 156.9] in the skin around it (it was [215.1, 164.4, 159.7]); the outline follows a smooth curve (fit to his own outline above and below, 0.13 px rms). No smudge ring or notch at 10x.

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 0 (0 px, largest 0 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [-15.55, -5.6, -4.13]; this edge runs along his outlines in most places, so the step there is his line against skin or background

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
