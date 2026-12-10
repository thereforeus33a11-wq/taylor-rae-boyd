# Septum ring: off

Item: p_septum (face sprite and body sprite). Underlayer: the stud-free face plates.

How: Procedural refill of the nose base on every plate and viseme (`tools/face_septum.py`): skin fit with the lip band taken from his own pixels and kept out, his nose-underside pixels inside the ring opening kept, ring-rim flecks set to the local median; the sprite's soft pixels re-solved so the worn picture matches the original. The body skin (`skin_head`) takes the same refill in its box (`tools/body_septum.py`, 487 px).

Cost: $0.0000 (no image edits)

Files: under/face/plates/*.png (13 plates); under/face/mouths/ (6 visemes); under/face/sprites/; under/face/body/02_skin_head.png (md5 d6287ddf50487147217987d7fb1c46b6); under/face/body/face/p_septum.png (md5 07d9239b7413de572512fe1d5bb9221d); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The nose base continues the pink strip above the ring and ends in a soft point; lip, freckles and the nose highlight untouched. Neutral plate with the sprite drawn equals the original: max 0. Every plate and viseme checked side by side at 4x (`under/face/plates_septum_4x.png`).

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- background holes: 0
- Dressed body picture after the change: max 1 level, 20 px off by 1, 0 px off by 2 or more.

Poses: the face canvas draws the stud-free expression plates and visemes in every state and puts the piece's sprite at its per-plate anchor only while it is worn, so the off state is the plate itself on every expression and viseme. The body picture's skin is composed with the other layers before the rig warps it; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8).

## Result: not passed

Fails (b). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
