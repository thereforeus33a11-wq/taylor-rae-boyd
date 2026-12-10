# Request to R0 (`js/rig2/limits.js`, `limits.json`): aging rows, condition channels, nail length

> **Status (aging cross-check, 10 Dec):** stands. `AGING15_R0.md` adds to it and wins where they differ (life-factor maxima × 1.15, condition ids, the §15 rates).

From the owner's aging answers (DECISIONS ET/EU) and the cross-check (`rig2/amend/DELTAS.md` part B). The `forwardOnly` support itself is already asked in ARTICULATION_SPEC §12.13; this adds what the owner's answers change.

1. **`hairlineMature` is on.** Its row (group `aging`, `forwardOnly`, `vDown` 0, `min` 0, `rest` 0, `art` 0, `max` 10 mm, `vUp` = max/60 per second) comes with the other aging rows from AG2. Curve `ramp(26, 44) → 10 mm`.
2. **Range of motion from 30** (§12.14): forward-only aging rows, unchanged by the owner's answers.
3. **Condition channels are not forward-only.** Body condition follows his health either way (owner Q5). New group `condition` (waist, belly, thighs, face fullness outlines): ordinary channels with `vUp` and `vDown` both > 0, small caps (catch-up over about a minute, as the aging rows). They must never be put in group `aging`, and the group step must not tie them to aging members.
4. **Nail length per finger and toe**, a rig value on the tip piece (free-edge length along the finger axis, mm), `vUp`/`vDown` > 0 (he trims and files). Collision (§2.17) uses it.
5. Tests: a `forwardOnly` member refuses any decrease while a `condition` member in the same frame moves both ways; nail length changes the collision radius; loading `limits.json` with all three kinds.
