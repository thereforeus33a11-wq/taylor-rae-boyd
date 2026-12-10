# Trial G3: G2 with a stronger redraw on the face only (10 Dec)

G3 is the smallest fix that `clean/JUDGE_G.md` names. Everywhere outside a face/head window it is G2, byte for byte. Inside the window, the redraw is stronger and the lock lets more of it through.

## Options built

| Option | Inside the window | Outside the window |
|---|---|---|
| G3a | redraw strength 0.50, tile control 0.6, line-art control 1.0 (the original's own line art, as in G), style adapter 0.6 on the original crop (as in G2). Lock: band split at σ 1.0 at 2x | G2's pixels |
| G3b | the same, with redraw strength 0.55 | G2's pixels |

**G3E was not built.** It was only needed if either option showed an invention at 8x, and neither did (see "What I saw at 8x").

## Outputs

- `G3a/<crop>_2x.png` and `_1x.png`, and the same under `G3b/`, for all five crops. The 1x is an area downscale of the 2x, as in G.
- c1 (face) and c2 (ears and choker) are rebuilt.
- **c3 (hand and cuff), c4 (belt and navel) and c5 (boot) are G2's files, copied unchanged.** The window does not reach them, and their sha256 matches G2's.
- `lock_info.json` in each option folder gives the parameters, the window and the nose-colour numbers.
- Stages and maps are in `stages/<option>/`:
  - `head_redraw_2x`, `head_split_2x`, `head_metal_2x`, `head_lock_2x`;
  - the gate, agreement, redraw-weight, flat-weight, band, metal-zone and hoop-zone maps;
  - each crop's window weight (`<crop>_map_window.png`).

## The window (`code/window_G3.py`)

Coordinates are in the final image at 1x (1936x2903).

| Zone | Box (x0, y0, x1, y1) | What it is |
|---|---|---|
| Core | (850, 232, 1086, 470) | Full strength. It covers the face, lashes, lids, brows, freckles, nose, lips, fangs, both ear hoops, and the hair line around the face: the bangs over the forehead and eyes, the side hair at the cheeks, and the edge of the shaved side. |
| Feather | 16 px at 1x = 32 px at 2x, outward from the core | Smoothstep from 1 to 0. The outer box, core plus feather, is (834, 216, 1102, 486). |
| Redraw and lock grid | (810, 192, 1126, 510) | The outer box plus 24 px of context, so the lock's filters never reach past it. One grid covers the whole head, so c1 and c2 get the same face pixels, and so will the master. |

- **c1** (box 860–1080 × 240–470) lies wholly inside the core, so the whole c1 crop is G3.
- **c2** (box 820–1100 × 370–545): the window covers its upper part (lower face, mouth, fangs, both hoops) and feathers out by y 486. The choker, the neck below it and the part left of x 834 stay G2.

## Pod side

- **Pod used: A, not B.**
  - Pod B's start was refused from 08:06:39: its host had no free GPU.
  - I waited 10 minutes, then took a hold on A as the brief allows. A was also refused at first, then started at 08:23:29.
  - B's own start went through at 08:23:51, about the time I released B's hold. With no job, the daemon stopped it at 08:34:39.
- **No reinstall, no download.**
  - Pod A already holds every weight G uses: the same painting model, line-art and tile control nets, style adapter and image encoder.
  - A's art disk had no room for a second 28 GB copy.
  - So `code/setup_G3_A.sh` builds `/root/art/clean_G` on A from:
    - a code-only copy of A's own ComfyUI with the style-adapter nodes (266 MB);
    - model folders that only hold symlinks to A's weight files;
    - a link to A's existing venv.
  - Nothing outside `/root/art/clean_G` was changed.
- **Inputs** (`code/prep_G3.py`, which calls trial G's `prep_G.lineart` unchanged):
  - `in2x_head.png`, a Lanczos 2x of the grid;
  - `line4x_head.png`, the original's own line art at the work scale (a filter of its pixels);
  - `ref_head.png`, the original grid at 1x, which is the style reference;
  - `prompts.json` (G's, using its face prompt).
- **Runner:** `code/run_G3_pod.py` is trial G's `run_G_pod.py` with only these changed: the two options, the paths (`in_G3`, `out_G3`) and the single key `head`.
  - The same 4x work scale, 1024 px tiles with at least 256 px overlap, a feather on shared sides, the seeds 1210 + 100·row + col, 30 steps, cfg 5 and the same sampler.
  - The grid is 1264×1272 at work scale, so 4 tiles per option.
- **Workflow:** the template is `code/workflow_G3_api.json` (G's, unchanged). The filled examples are `code/G3a_workflow_example.json` and `code/G3b_workflow_example.json`.
- **Jobs (track clean-G3):**
  - `1210082506_clean-G3_2a3acc` failed in 34 s, because the log directory did not exist yet (the same slip as trial G's first job).
  - `1210082602_clean-G3_873ada` ran 08:26:29–08:32:17 (348 s): setup, then G3a (101 s, including the model load) and G3b (57 s).
  - The redraws were downloaded, and every download's sha256 was checked.
- **GPU time and cost** (at $2.69/h, recorded in `canon/ledger.md` under clean-G3):

  | Item | Time | Cost |
  |---|---|---|
  | Job time | 382 s | about $0.29 |
  | Pod A up | 08:23:29 to its idle stop at 08:42:26, 0.32 h | about $0.85 |
  | Pod B up, idle (started by my hold as I released it) | 08:23:51 to 08:34:39, 0.18 h | about $0.48 |
  | **Total** | | **about $1.33** |

  All holds were released and nothing is pending.

## Local lock (`code/lock_G3.py`)

Trial G's lock (`lock_G.py`, imported) with these changes, and only inside the window:

1. **Band split at σ 1.0 at 2x** (G2: 1.6). Below σ 1.0 the original is kept. Above it, the redraw comes in through the gate.
2. **Kept unchanged from G:**
   - the edge gate (the original has a faint edge within 1 px at 1x, Canny 10/30);
   - the flat-paint clean;
   - the 7×7 range clamp;
   - the metal step: C's geometry, the original's own interiors through the bilateral clean, and the art's own highlight shapes with a crisp edge;
   - the crisp outer outline.
3. **Fix for G's flag, nose stud colour.**
   - C's "neutral" desaturation is turned off for the nose stud, so its body takes the original's own dark purple-grey shading.
   - A per-channel hold to the original's mean body colour is also applied. It measured gain ≈ 1.00, so it changed nothing.
   - Sheet: `look/z12_nose_stud.png`.
4. **Fix for G's flag, band under the ear hoops.**
   - The band itself was not wider. Under the hoop, the original runs: hoop rim, then a thin dark ink line, then the grey band. C's fitted ring and the metal step's 2 px inpainted halo reached about 1 px into that dark line and lightened it, so the grey read wider.
   - On each ear hoop's edge ramp and halo, wherever the original is dark ink, the locked pixels from before the metal step are now kept.
   - Inside each hoop zone, the outline's edge-zone grey fill is also dropped, so the band fills only where the original is band.
   - This also removed the doubled inner rim line G2 drew inside both hoops.
   - Sheets: `look/t_hoop8b.png`, `look/t_hoops_c2.png`, `look/t_rhoop_c2.png`.
5. **Compose:** `out = G2 × (1 − a) + lock × a`, where `a` is the window weight. Wherever `a` is 0, the pixel is G2's own byte, copied.

## Proof that the outside is G2 (`code/diff_outside_G3.py` → `measure/diff_outside_window.json`)

| Option | Crop | Pixels outside window + feather (2x / 1x) | Differing from G2 | Pixels with weight 0 that differ (2x) | File sha256 = G2 |
|---|---|---|---|---|---|
| G3a, G3b | c1 face | 0 / 0 (the whole crop is inside) | – | 0 | no (rebuilt) |
| G3a, G3b | c2 ears and choker | 72,576 / 18,144 | **0 / 0** (max abs diff 0) | 0 | no (rebuilt) |
| G3a, G3b | c3, c4, c5 | all | **0** | 0 | **yes** |

A 1x pixel counts as "inside" if its footprint touches the outer box at all.

## What I saw at 8x (before any judging)

Sheets are in `look/`. Each shows orig (Lanczos 2x), G2, G3a and G3b, nearest neighbour:
- `z8_eyeR_lowerlid`, `z8_eyeL_lowerlid`;
- `z8_lashesR`, `z8_lashesL`;
- `z8_browR`, `z8_browL`;
- `z8_freckR`, `z8_freckL`;
- `z8_mouth`, `z12_fangR`, `z12_fangL`, `z12_mouth_corner`;
- `z12_nose_stud`, `z12_brow_stud`;
- `z6_bangs`, `z6_hair_side`;
- `z8_ear_hoop`;
- plus `z2_face`, `t_eyeR_inner`, `t_jaw_L`, `t_jaw_R` and the hoop sheets.

I also mapped where G3 differs most from G2 (`diff_*_vs_G2.png`) and where its fine detail differs most from the original (`hpdiff_*_vs_orig.png`), and looked at every peak.
- The largest changes from G2 are at the two ear hoops, which is fix 4.
- Next come the jaw line at x 887–900, y 460–469, where the original's own small dark specks along the jaw are kept as they are, and one spot on his right eye.
- Nothing there is new.

**G3a: no invention seen.**
- **Lips:** no drawn lip line, and the lip shape is unchanged.
- **Lids:** the lower lid on each eye is the same weight, and there is no new lid crease. The pink crease above his right eye is the original's, unchanged.
- **Lashes:** the count, shapes and spikes are unchanged.
- **Hair:** no extra strands in the bangs or the side hair.
- **Lip and fang lines:** not doubled.
- **Freckles:** the same count and positions.
- **Nose stud:** C's traced shape as in G2, now in the original's purple-grey.

**G3b: no invention seen.** The same list holds.
- The lip, lid and fang lines and the lashes are a touch firmer than in G3a, and one lash spike on his right eye is a little thinner.
- Nothing is added, moved or doubled.

**What did not change much: crispness.** The face is only a little crisper than G2, and at 8x the lashes, lid lines, brows and freckle edges are still close to the original's softness.
- A rough proxy (`code/acutance_G3.py` → `measure/acutance_c1.json`; not part of the bar): high-frequency energy on the original's own edges in c1.

  | Version | Energy | vs original |
  |---|---|---|
  | original | 5.01 | – |
  | G2 | 5.77 | +15 % |
  | G3a | 5.84 | +17 % |
  | G3b | 6.13 | +22 % |

  The flat-skin noise is unchanged: 0.41 to 0.42 for all four.
- The raw redraw is clearly crisper (`look/t_raw_lashesL.png`). Most of that crispness is held back by design: σ 1.0 still keeps the original's low band, and the edge gate and 7×7 clamp limit the rest.
- So G3 may still miss bar (a) on the face. The panel will tell.

## (d), with the judge's own script

`code/measure_d_G3.py` and `code/regmean_G3.py` are copies of `clean/judge_G/score/measure_d.py` and `regmean.py`. Only the method list (G3a, G3b, G2, original_lanczos2x) and the output paths (`measure/metrics_d_G3.json`, `measure/look/diag_*`) are changed; the diff is three lines and three lines.

G2's numbers reproduce `JUDGE_G.md` exactly (c1 0.126 / 2.00, c2 0.164 / 2.65), which checks the copy.

| Option | Crop | IoU 1x / 2x | Edge shift px (p95) | dE00 worst region: per pixel / of region means | New chains / blobs | (d) |
|---|---|---|---|---|---|---|
| G3a | c1 face | 0.9999 / 0.9999 | 0.109 (1.0) | 1.73 / 0.20 | 0 / 0 | pass |
| G3a | c2 ears and choker | 0.9992 / 0.9998 | 0.144 (1.0) | 2.34 / 0.88 | 0 / 0 | pass |
| G3a | c3 hand and cuff | 0.9979 / 0.9998 | 0.113 (1.0) | 2.02 / 0.95 | 0 / 0 | pass |
| G3a | c4 belt and navel | 0.9991 / 1.0 | 0.204 (1.0) | 1.68 / 0.44 | 0 / 0 | pass |
| G3a | c5 boot | 0.9986 / 0.9999 | 0.120 (1.0) | 1.26 / 0.51 | 0 / 0 | pass |
| G3b | c1 face | 0.9999 / 0.9999 | 0.120 (1.0) | 1.78 / 0.26 | 0 / 0 | pass |
| G3b | c2 ears and choker | 0.9992 / 0.9998 | 0.148 (1.0) | 2.36 / 0.87 | 0 / 0 | pass |
| G3b | c3 to c5 | as G3a (G2's files) | | | | pass |
| G2 (reference) | c1 face | 0.9999 / 1.0 | 0.126 (1.0) | 2.00 / 0.39 | 0 / 0 | pass |
| G2 (reference) | c2 ears and choker | 0.9992 / 0.9999 | 0.164 (1.0) | 2.65 / 1.02 | 0 / 0 | pass |
| original Lanczos 2x | all | 0.9986+ | 0.054 or less | 0.94 or less | 0 / 0 | pass |

Both options pass (d) on all five crops under both colour readings. Colour on the face and ears is closer to the original than G2's, mostly because of the nose and hoop fixes.

## Other things to know

- **The redraw ran on pod A's copy of the same weights, not on B's.** The files come from the same sources trial G fetched onto B, and the code and seeds are the same. A different GPU host can still shift the noise very slightly. G3 is compared with G2 only through the lock, and outside the window it is G2's bytes.
- **Inherited from G2, unchanged:** C's traced nose-stud silhouette, which is crisper and more wedge-like than the original's soft shape, and the brow stud's crisp highlight dot.
- **Next:** the blind panel, on all five crops, with G3a and G3b against the original and G2. If one passes, the full master comes from it: the same window box, the same lock, and G2 outside.
