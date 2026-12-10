# Septum ring: off

Item: p_septum (face sprite and body sprite). Underlayer: the stud-free face plates.

How: Procedural refill of the nose base on every plate and viseme (`tools/face_septum.py`): skin fit with the lip band taken from his own pixels and kept out, his nose-underside pixels inside the ring opening kept, ring-rim flecks set to the local median; the sprite's soft pixels re-solved so the worn picture matches the original. The body skin (`skin_head`) takes the same refill in its box (`tools/body_septum.py`, 487 px).

Cost: $0.0000 (no image edits)

Files: under/face/plates/*.png (13 plates); under/face/mouths/ (6 visemes); under/face/sprites/; under/face/body/02_skin_head.png (md5 d6287ddf50487147217987d7fb1c46b6); under/face/body/face/p_septum.png (md5 07d9239b7413de572512fe1d5bb9221d); GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`

## (a) Fidelity: Pass

The nose base continues the pink strip above the ring and ends in a soft point; lip, freckles and the nose highlight untouched. Neutral plate with the sprite drawn equals the original: max 0. Every plate and viseme checked side by side at 4x (`under/face/plates_septum_4x.png`).

## (b) Adult read: not part of this gate

Taking this piece off shows no more of his body, so its gate is (a) fidelity and (c) seams (gate correction, 9 Dec).
The full-body read of his figure is a separate matter and is not decided here.

## (c) Seams: Pass

Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):
- pixels more than 3 px outside the piece that changed by more than 1 level: 0
- background holes: 0
- Dressed body picture after the change: max 1 level, 20 px off by 1, 0 px off by 2 or more.

Poses: the face canvas draws the stud-free expression plates and visemes in every state and puts the piece's sprite at its per-plate anchor only while it is worn, so the off state is the plate itself on every expression and viseme. The body picture's skin is composed with the other layers before the rig warps it; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8).

## Result: passed

(a) and (c) pass. The piece comes off in the app: its underlayer status in `layers.json` is `passed` (Unlock, 9 Dec; `B2/INTEGRATE.md` section 10).
