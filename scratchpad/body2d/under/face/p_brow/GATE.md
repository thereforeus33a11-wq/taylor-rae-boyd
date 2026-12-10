# Brow barbell: off

Item: p_brow (face sprite). Underlayer: the stud-free face plates.

How: The stud-free refill from `plates_fix` (earlier job), carried into the new plate set unchanged.

Cost: $0.0000 (no image edits)

Files: under/face/plates/*.png; under/face/mouths/; GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The brow line runs through unbroken; no bar marks; checked on every plate and viseme (`under/face/plates_brow_4x.png`).

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- background holes: 0

Poses: the face canvas draws the stud-free expression plates and visemes in every state and puts the piece's sprite at its per-plate anchor only while it is worn, so the off state is the plate itself on every expression and viseme. The body picture's skin is composed with the other layers before the rig warps it; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8).

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
