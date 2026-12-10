# rig2 core snapshot

A copy of the rig2 core build tree (R0: the limits table and governor), taken 10 Dec while R0 is in its fix round. Read it for names only; the live tree moves on.

- Channel names are R0's: camelCase joint and motion, with an `_L`/`_R` suffix for his left and right (`elbowFlex_R`, `fingerMCP_index_L`, `shoulderAbd_L`). Face channels are `AU<n>_L/_R` and named physiology (`flush`, `tears`).
- Bone names are ARTICULATION_SPEC §2.14's (`pelvis`, `lumbar`, `chest`, `neckLow`, `head`, `clav`, `upperArm`, `forearm`, `hand`, `palmArch`, `index1..3`, ..., `thigh`, ...), with `_L`/`_R` for paired bones.
- `js/rig2/limits.json` top level: meta, channels, derived, constraints, checks, levels, clothes, units.
