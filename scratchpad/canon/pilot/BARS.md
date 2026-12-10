# Pilot pass bars (written before any pilot result)

Written 2026-12-10 at about 05:45 UTC, before any pod existed, any pilot image was made, or any number was measured. Source: CANON_PLAN §4.3 and §3.1, with DECISIONS ES 4. These bars are fixed: no bar is moved after a result is seen. If `clean/JUDGE.md` lands during the pilot, its crispness bar replaces bar 1 for every candidate, and every candidate already measured is re-checked against it; the other bars stay as written.

## Which crispness bar applies
- `clean/JUDGE.md` does **not** exist at writing time. So bar 1 is the **provisional** bar from `clean/AUDIT.md` and the clean-master trials.
- Measured on the **2× master**, in 1× pixel units (DECISIONS ES 4). The 1× atlas piece gets its own σ number, recorded and not gated.
- Measured **after FINISH** (the clean master's finish recipe, or the provisional restore plus code re-ink until A5 exists). The raw pre-FINISH number is recorded too.

## Bars for every pilot candidate

| # | Bar | Pass when | How measured |
|---|---|---|---|
| 1 | Crispness | edge σ ≤ **0.35 px** (1× units) on line work and metal edges, after FINISH, on the 2× master | `clean/code/measure.py` / `trial_B_measure.py` edge σ (10–90% rise width → Gaussian σ, calibrated), per region |
| 2 | No invented structure | new-structure share **under 1%** of the region's 2× pixels | `trial_B_measure.py` new_structure (high-pass blobs not present in the source/context), per region |
| 3 | Rows | every key row (crown, eye line, chin, shoulder tops, armpit, pec line, navel, hip swooshes, crotch, knee, ankle, sole) within **±3 px** of the front's row **after WARP** | anchor table rows against `tall5/measure.json` / A1 |
| 4 | Colour | large regions **ΔE00 under 2** against a ring of his own neighbouring skin or fabric | CIEDE2000 on region means, ring 6–20 px outside the mask |
| 5 | No invented marks | **zero** new tattoos, piercings, metal, studs or tally marks; no existing item moved, recoloured or redrawn | per-item checker (A6, or its draft) plus a reviewer look at the full figure; any model pixel inside a metal or tattoo box is discarded and re-stamped by code |
| 6 | Head untouched | diff = 0 inside the head, eye, mouth and metal boxes (pasted back) | byte compare against the source |

A candidate passes only if it passes **every** bar. Each run records its working resolution, seed, denoise, controls, seconds per image, and the numbers above.

## Extra bars for the nude-base candidates (pilot item 2)

Run on T5 pixels only (the pilot input); full figure with his head always in the frame; no headless or zoomed generative step anywhere in the explicit zone.

| # | Bar | Pass when |
|---|---|---|
| 7 | Anatomy | an independent anatomy reviewer, shown the **full figure** (any zoom only beside the full figure in the same image), finds correct **adult male** anatomy: male genitals, centred on the body's midline, **moderate** size that matches the bulge in his clothed art; correct pubic hair (dark); no female anatomy; no breasts; flat chest with soft pecs; hips, thighs and belly as in his clothed outline |
| 8 | Silhouette | the nude body lies inside the temp clothes' outline minus the fabric thickness (never pushed out to the clothed width); silhouette IoU against that target recorded |
| 9 | Explicit zone measured separately | bars 1, 2 and 4 are measured **twice**: on the whole filled region, and **separately inside the explicit zone** (genitals, pubic area) mask. Both must pass. The explicit-zone numbers are reported on their own line, never folded into the region average |
| 10 | Framing recorded | each route is run at both framings named in CANON_PLAN §4.3 (the full figure shrunk to the model's native size, and the full 1× frame with the unmasked figure fixed); the explicit-zone numbers are reported per framing. If neither framing meets bars 1, 2 and 4 in the explicit zone, the answer is code ink plus FINISH on the best full-frame result, or the lead; never a headless or zoomed crop |

Candidates are ranked by these numbers and reviewer verdicts only. No candidate is ever picked, ranked or filtered by an age read.

## What the pilot then decides
For each piece type (nude base, garment, side view, layer split, hand), one primary and one fallback route: the route with the most candidates passing every bar, ties broken by seconds per image. A piece type where no route passes on any pod stops there and goes to the fallback chain in CANON_PLAN §7.3; for the nude base that means the lead (the hosted nude fallback is dropped, DECISIONS ES 8).
