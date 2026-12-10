# Black polish, his left hand: off

Item: nails_L (art item `nails_black`, wardrobe item `nails_black`). Underlayer: `skin_tips_L`.

How: Procedural (`tools/nails_build2.py --side L`, 9 Dec, Unlock). Each nail of the polish layer (alpha 200+, luma under 200, 12+ px) is hole-filled and closed with a 5 px ellipse (the thumb nail with a 7 px ellipse, which closes its notch, then opened with a 3 px ellipse, which takes off the drip under its tip), drawn at 8x, smoothed (Gaussian, sigma 1.1 px; thumb 1.4 px) and cut at one half. At 8x each pixel inside gets his maroon line colour within 1.9 px (thumb) or 1.5 px (free edges past the fingertips) of an edge facing the background, within 1.3 / 1.1 px of an edge facing his skin, and the pale nail plate elsewhere (thumb: his fingertip skin with 45 % white and a short soft highlight under its top edge; free edges 62 % white). The 8x picture is averaged back to 1x, so every edge carries real coverage. The polish layer's dark pixels (the nails and their dark soft edge within 2.5 px) are taken out under them; its light rim and the faint split pixels around the hand are kept as drawn. The first build (1 px aliased outline, thumb notch) is kept as `skin_tips_L_v1.png`, `build_v1.json`, `compare_5x_v1.png`, `GATE_v1.md`.

Cost: $0.0000 (no image edits)

Files: under/nails/L/skin_tips_L.png (md5 1d77f1b974e925c55cdce59f705ba966, z 9); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `compare_5x.png`, `seam.json`; 10x crops in `B2/work/nails2/try3_L.png`

## (a) Fidelity: Pass

Looked at 1x, 2x (`zone_2x.png`), 5x (`compare_5x.png`) and 10x. The outline is smooth along every curve, with no stair steps: anti-aliased, about 2 px on the silhouette and about 1.5 px against the fingertips, which is his finger line weight (his finger outlines measure a 1 px core with soft neighbours, about 1.8 px of coverage). The line colour is the median of his own finger outline. The thumb nail is one smooth lens with no notch that bends down round the tip of his thumb, as the polish did; its highlight is a short soft streak under the top edge. The free edges past the fingertips are small pale crescents outlined in his line, joining the fingertip outlines. At 1x and 2x the hand reads as his hand with bare, natural nails; nothing else of the hand changed.

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`, both rerun for this build):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- enclosed background pockets that were not background dressed: 7 (8 px, largest 2 px); single pixels between a free edge and the fingertip line, where the bare nail is a little smaller than the polish was
- isolated background pixels inside the polish footprint: 26; 13 of them were background in the dressed picture too, the rest sit among the faint split pixels outside his outline
- halo pixels 1.5-6 px outside every drawn layer: 119; these are the polish layer's faint pixels around the hand, kept exactly as in the dressed picture (at most 21 levels from the background)
- colour step across the underlayer edge (in minus out, RGB): [-40.14, -42.39, -42.59]; this edge runs along his outlines, so the step is his line against skin or background

Poses: the rig composes the drawn layers into one body-size picture and warps that picture with the 16 px mesh and `weights.png`, so a still with no seams stays seam-free in every pose; the revealed pixels lie inside the polish footprint and carry its weights. App frames with the polish off, at rest and head turned: `B2/shots/unlock_*` (INTEGRATE section 10).

## Result: passed

(a) and (c) pass. The polish comes off in the app: the underlayer status in `layers.json` is `passed` and `nails_black` is in his wardrobe (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
