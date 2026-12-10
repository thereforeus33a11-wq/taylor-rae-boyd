# Combat boot and black sock, his left foot: off

Items: boots_combat (`boots_L`) reveals `socks_L` + `jeans_ankles_L`; socks_black (`socks_L`) reveals `skin_feet_L`.

How: Two image-model edits in the boot mask, in order (`tools/feet_stage1.py`, `tools/feet_stage2.py`): boots off to skin-tight jeans down to the ankle and black crew socks (5 tries, last kept), then socks off to bare feet on that picture (1 try); registered, cut to the mask, colour-matched (jeans on his jeans above the collar, skin on his skin seen through the rips), edges unmixed. This job then cleared a grey band 1-3 px wide the bare-feet edit left outside the foot outline (620 px, `tools/feet_dehalo.py`). Without the platforms his feet end about 80-100 px higher; no floor is drawn, so nothing else moves.

Cost: boot off $0.1785 (5 image edits); sock off $0.0357 (1 image edit); together $0.2142.

Files: under/feet_L/jeans_ankles_L.png (md5 40e9abcbdd3d71033a353eaceae36ddb, z 28); under/feet_L/socks_L.png (md5 4db17062131f0cae5c5899b60b1f390f, z 24); under/feet_L/skin_feet_L.png (md5 2c5b0319404aed36c7597f5002a03b6c, z 16); under/feet_L/reunmixed/boots_L.png (the boot layer with its edge re-unmixed); under/feet_L/skin_feet_L_v1.png (bare foot before the fringe clean-up); GATE renders: `boot_off/` and `sock_off/` (`full_off_third.png`, `zone_2x.png`, `seam.json`)

## (a) Fidelity: Pass (boot off), Pass (sock off)

Boot off: skin-tight black jeans to a soft hem at the ankle with a fold, black crew sock, both with his light outer rim. Sock off: a bare foot in his cel style, five toes with pale nails, maroon outline at his weight, the ankle shadow continuing his leg shading, slight outward splay as drawn. Checked at 2x-6x (`zone_2x.png` in each folder).

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass (boot off), Pass (sock off)

### Boot off

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 50 (120 px, largest 15 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [28.03, 28.21, 26.38]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- pockets are 1 px wide strips inside the light rim along the jeans and sock edges

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

### Sock off

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 27 (48 px, largest 6 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [37.18, -12.02, -15.56]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- pockets are 1 px wide strips inside the light rim along the ankle edges; app note: with the boot and the sock both off, `drawState` still draws `socks_L`, because the boot's reveal `socks_L` lists it as a part

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: passed

(a) and (c) pass for both pieces. Both come off in the app: the underlayer statuses in `layers.json` are `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
