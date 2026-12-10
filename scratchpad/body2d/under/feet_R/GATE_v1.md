# Combat boot and black sock, his right foot: off

Items: boots_combat (`boots_R`) reveals `socks_R` + `jeans_ankles_R`; socks_black (`socks_R`) reveals `skin_feet_R`.

How: Two image-model edits in the boot mask, in order (`tools/feet_stage1.py`, `tools/feet_stage2.py`): boots off to skin-tight jeans down to the ankle and black crew socks (6 tries, last kept), then socks off to bare feet on that picture (1 try); registered, cut to the mask, colour-matched (jeans on his jeans above the collar, skin on his skin seen through the rips), edges unmixed. This job then cleared a grey band 1-3 px wide the bare-feet edit left outside the foot outline (220 px, `tools/feet_dehalo.py`). Without the platforms his feet end about 80-100 px higher; no floor is drawn, so nothing else moves.

Cost: boot off $0.2142 (6 image edits); sock off $0.0357 (1 image edit); together $0.2499.

Files: under/feet_R/jeans_ankles_R.png (md5 64cd5eab451a80a787a31e52624ec887, z 27); under/feet_R/socks_R.png (md5 01125c465dfbbddf5a7e51664e42cdd4, z 23); under/feet_R/skin_feet_R.png (md5 816f633a604595808040315bb863b554, z 15); under/feet_R/reunmixed/boots_R.png (the boot layer with its edge re-unmixed); under/feet_R/skin_feet_R_v1.png (bare foot before the fringe clean-up); GATE renders: `boot_off/` and `sock_off/` (`full_off_third.png`, `zone_2x.png`, `seam.json`)

## (a) Fidelity: Pass (boot off), Pass (sock off)

Boot off: skin-tight black jeans to a soft hem at the ankle with a fold, black crew sock, both with his light outer rim. Sock off: a bare foot in his cel style, five toes with pale nails, maroon outline at his weight, the ankle shadow continuing his leg shading, slight outward splay as drawn. Checked at 2x-6x (`zone_2x.png` in each folder).

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `boot_off/full_off_third.png` and `sock_off/full_off_third.png` (1/3 size).

## (c) Seams: Pass (boot off), Pass (sock off)

### Boot off

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 24 (48 px, largest 7 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [17.68, 18.05, 16.74]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- pockets are 1 px wide strips inside the light rim along the jeans and sock edges

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

### Sock off

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 16 (28 px, largest 10 px)
- halo pixels 1.5-6 px outside every drawn layer: 0
- colour step across the underlayer edge (in minus out, RGB): [21.01, -24.26, -28.33]; this edge runs along his outlines in most places, so the step there is his line against skin or background
- pockets are 1 px wide strips inside the light rim along the ankle edges; app note: with the boot and the sock both off, `drawState` still draws `socks_R`, because the boot's reveal `socks_R` lists it as a part

Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the 16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.

## Result: not passed

Fails (b). Both pieces stay on him (not removable yet); the underlayer statuses in `layers.json` stay as they were. Next: a full-body adult read of his figure that passes; then a fresh blind read of each off state, the `drawState` fix above, and the status flips.
