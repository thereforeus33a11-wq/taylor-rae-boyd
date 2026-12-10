# Venice call log, route A (internal note; names the edit model)

| # | When (UTC) | Model | Input | Prompt file | Output | Cost (vimg estimate) | Balance after |
|---|---|---|---|---|---|---|---|
| 1 | 2026-12-08 19:11 | seedream-v5-5-edit, resolution 2K | src/clothed_front_v2.png (copy of the v2 clothed front) | prompt1.txt (325 chars) | seedream_impression_1.png (+ _1664 copy, same size) | $0.051 | $46.06 |

Status was checked before the call: last_balance $46.15 (above the $25 stop line). Only this one call was made; the stage
allowed $2.00. Total spend for route A: about $0.05.

Result (measured in drift_measure.json, NOT CANON, comparison only):
- It drew a silver bar (27 px, bright metal pixels centred at about (742, 726)) with two dark balls ON the shirt over
  his right chest, and a dark round disc over his left chest (strongest change at about (957, 745)). Metal is visible
  and the two sides do not match (different shapes; 101 px vs about 114 px from the midline; rows differ by about
  19 px). That breaks decision AS (no metal, no glint). The layer method's points are at (765, 747) and (921, 747).
- It redrew the whole frame although only the shirt was asked: face mean change 10.0 levels (32% of face pixels >8),
  4.3% of all pixels >8 levels; the septum ring went from silver to dark; the print letterforms changed.
- No prompt rewording was tried (no filter was hit; the stage allowed one comparison).
