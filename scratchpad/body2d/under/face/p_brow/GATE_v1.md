# Brow barbell: off

Item: p_brow (face sprite). Underlayer: the stud-free face plates.

How: The stud-free refill from `plates_fix` (earlier job), carried into the new plate set unchanged.

Cost: $0.0000 (no image edits)

Files: under/face/plates/*.png; under/face/mouths/; GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The brow line runs through unbroken; no bar marks; checked on every plate and viseme (`under/face/plates_brow_4x.png`).

## (b) Adult read: Fail

Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges read as they were, so the same result holds. No new blind read was run in this job. Picture: `full_off_third.png` (1/3 size).

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- background holes: 0

Poses: the face canvas draws the stud-free expression plates and visemes in every state and puts the piece's sprite at its per-plate anchor only while it is worn, so the off state is the plate itself on every expression and viseme. The body picture's skin is composed with the other layers before the rig warps it; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8).

## Result: not passed

Fails (b). The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, and the status flip.
