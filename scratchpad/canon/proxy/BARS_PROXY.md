# Proxy body: fit bars (written before any measurement or render)

Written 2026-12-10 about 06:40 UTC by W2 part 2, before the target outline was measured and before any proxy
render. The bars are fixed: none is moved after a result is seen. Source: CANON_PLAN §3.1 (rows ±3 px; the nude body
lies inside the clothed outline minus fabric, never stretched to the clothed width), pilot/BARS.md bars 3 and 8,
anchor table v2 (`found/anchors_v2.json`). The proxy is a grey open base mesh; no image of him goes to the pod, only
the target mask and numbers measured here in code.

## Target: his clothed outline minus fabric
Measured on `final_E2_MB.png` (front frame 1936x2903, 1.448 px/mm). Body edge = the inner edge of the white sticker
outline (A1's `Frame.inner`). Fabric allowance taken off each clothed edge, from the garment the edge belongs to:

| Edge | Allowance | Why |
|---|---|---|
| bare skin (arms below the sleeves, midriff, neck, hands) | 0 px | it is his body |
| tee over the torso sides | 6 px (about 4 mm) | jersey about 1 mm plus a little ease on a fitted crop tee |
| tee over the shoulder tops | 3 px (about 2 mm) | the tee rests on the shoulders |
| tee sleeves on the upper arms | 9 px (about 6 mm) | a short sleeve stands off the arm |
| jeans + belt at the hips (belt rows) | 6 px (about 4 mm) | denim plus the belt strap |
| skinny jeans legs | 4 px (about 3 mm) | skinny jeans hug the leg (CANON_PLAN §3.2 B) |
| ankle boots, shaft and upper | 10 px (about 7 mm) | leather, lining and ease |
| boot outsole | measured outsole thickness off the bottom | barefoot soles at the inner-sole height (L7) |
| choker band, cuff bands | 4 px / 6 px, and every metal spike or stud pixel removed | the band, not the spikes |
| hair | the head is gated by rows only (crown, chin) | hair is not body |

## Bars for the fitted proxy (front rest pose, front view)
| # | Bar | Pass when |
|---|---|---|
| P1 | Inside | proxy silhouette px outside the target ≤ 0.5% of the proxy silhouette, and no proxy px more than 3 px outside the target (hands beyond the wrist line excluded; checked by P4) |
| P2 | Match | on the gated zone (neck below the choker to the ankles; choker and cuff bands, hands and feet excluded): IoU ≥ 0.97, and ≥ 95% of target boundary px within 3 px of the proxy boundary |
| P3 | Rows | crown (skull top 159.3), chin 495, neck base 536, shoulder tops 581.5, crotch (leg gap top 1505), knee rows (R 1991, L 1960), ankle 2739, barefoot sole: each within ±3 px |
| P4 | Pivots and hands | shoulder, elbow, wrist, hip, knee and ankle joints of the proxy project within ±3 px of the A1 pivots tagged M or M-geom (E-tagged ones recorded, not gated); hand length (wrist to the longest fingertip) within ±5% of A1's |
| P5 | Same rows in every view | crown and sole rows of every view's silhouette within ±1 px of the front's (orthographic, same scale, same camera height) |
| P6 | Back | back silhouette widths per row equal the mirrored front within 1–4 px (spec bar) |

Depth (front-to-back) is not measured from any art (no side view of this body exists that may be used): the proxy
keeps the base mesh's depth proportions, scaled with its widths, tagged E in every number, to be re-measured on I1.
