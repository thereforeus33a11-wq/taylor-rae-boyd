# Clean master: audit (10 Dec)

The owner said: "Did you clean up his piercings too? Seems like all of his facial details and his body, clothes, etc looks smudged and degraded." They are right. No pass so far has touched the piercings or the metal, and the whole picture is soft.

This audit covers the four finals `new_body/detail/mouth/final_{E1,E2}_{MA,MB}.png` (1936x2903). They differ only in the eye pixels (E1/E2) and the mouth pixels (MA/MB). Every box below is in final-image pixels (x0,y0 – x1,y1) and fits all four.

Sources used:
- the art itself;
- DECISIONS.md, sections DA, DB, DC, DD, DU, EE, EH and EI;
- tall5/BUILD.md, v4/RESULT4.md and mouth/RESULT_MOUTH.md.

No reference folder was opened. No Venice image call was made ($0 spent).

Code is in `clean/code/`, measurements in `clean/work/`, and the views I looked at in `clean/look/`.

## 0. Short answer

- **Most of the softness is inherited.**
  - The head layer is 100% pixel-identical to T0 (BUILD.md). T0's head matches the owner's source 51489 to within about 2 levels on average (83% of pixels exact).
  - So the face, the hair, every head piercing, the fangs, the brows and the choker metal are exactly as soft as the owner's own picture.
  - Measured: face edges behave like a Gaussian blur of σ ≈ 0.65 px in the source, T0, T5 and the finals alike.
- **The clothes came out softer still when they were made.** The tee, jeans, belt, buckle and boots came from the image-model edit at T0. They measure σ ≈ 1.3–1.5 px there, against 0.65 for the face.
- **What we added:**
  1. The 1.215x bicubic body stretch (tall5). Every body edge is 1.215x wider in pixels, though no softer at body scale. Bicubic also leaves a few hundred 1-px light/dark fringe pixels per region, up to about 10% of the edge contrast.
  2. The T8 skin pass widened the hand edges by about 15% (σ 1.39 → 1.60 px).
  3. The redrawn outline is anti-aliased on the body. The head keeps T0's hard, stair-stepped outline, so the two don't match.
  - The eye and mouth passes made their areas a little sharper, not softer.
- **Every method can run here on CPU:** the open anime restore models (ONNX), Venice upscale (tiled) and code re-ink/rebuild. No GPU pod is needed.

## 1. Inventory of degraded elements

Class key:
- **HS** = hard-surface, rebuild as clean geometry.
- **LW** = line work, re-ink.
- **SP** = soft paint, restore only (no new texture).

All piercing counts and positions stay exactly as they are.

### Head
*The head layer is pixel-identical to T0 and matches the owner's source.*

| # | Element | Box | What it is (from the art and the notes) | Clean target | Class |
|---|---|---|---|---|---|
| H1 | Brow stud | 1028,277 – 1041,290 | One round stud above his LEFT brow (image right). DC: "brow/temple stud above his left eye", and the art agrees. About 10 px across. | A small metal ball with a dark rim, mid-grey body and one small specular dot where the current light spot is (about 1032,281), plus a faint contact shadow on the skin. Same centre (1034,283), same size. | HS |
| H2 | **The "grey smear" on the nose** | 921,384 – 942,408 | His **nose piercing**, a small hoop hugging his RIGHT nostril wing (image left). Reasons are listed below this table. | The same silhouette, rebuilt as clean metal: a crisp dark rim, a neutral grey body (no skin-pink cast) and one small highlight where the pale patch is now (about 925–930, 388–396). The nose-wing ink line down its right edge (x ≈ 932–934) is drawn separately and cleanly. Same place, same size. | HS (+ LW for the nose-wing line) |
| H3 | Ear hoop, his right ear (image left, mostly behind the red lock) | 840,408 – 868,462 | One hoop seen nearly edge-on: a tall oval with a dark grey body, a pale rim along its left inner edge and a highlight at its top (846–851, 415–421). The bottom of the hoop runs into the sticker outline. | A clean elliptical ring with an even tube, one pale rim line, one small top highlight, and a clean separation from the outline and the hair lock. | HS |
| H4 | Ear ball + hoop, his left ear (image right) | ball 1050,388 – 1062,400; hoop 1047,392 – 1070,446 | A bead or ball where the hoop goes through the lobe, and one hoop hanging from it, seen edge-on. The hoop has a pale rim on its left and a hot spot at about 1063,422. | A clean sphere, and a clean ring with the same pale rim and one small highlight. | HS |
| H5 | Fangs | left about 914,434 – 930,456; right about 970,428 – 990,450 | His two fangs (DB, EH). There is no lip metal. **MB shears both fangs**, so take these from each variant's own pixels. | Crisp tapered outline and a flat pale fill, with the same shape, length and tip position. | LW |
| H6 | Mouth line and lips | 905,415 – 998,462 (the mouth box) | The variant's own line and lips (MA or MB). | Re-ink the line at the same path and weight; restore the lip paint and keep it matte. | LW + SP |
| H7 | Eyes: lids, lash flicks, irises, catchlights | his right eye 878,325 – 930,360; his left eye 962,315 – 1060,356 | The E1/E2 variant's own eyes. Red irises, dark pupils and white catchlight dots (for example about 1006,341). Thick upper lid line with lash flicks at the outer corners (his left at 1030–1058, 318–335). | Re-ink the lids and lashes as clean tapered strokes on the same paths and keep the flick count. Iris: keep the gradient and give the pupil and catchlights a crisp edge. No new lashes. | LW (lids, lashes) + SP (iris) |
| H8 | Brows | his right brow 885,300 – 928,315 (partly under hair); his left 965,288 – 1042,318 | Solid dark brow shapes. | Crisp edges, same shapes. | LW |
| H9 | Freckles and flush | cheeks 875,355 – 945,395 and 978,352 – 1045,385, plus the nose bridge | 47 painted dots and soft flush (v4 item 5). | Keep them as soft dots. Don't sharpen them into rings or recolour them (APISR does both; see §3). | SP |
| H10 | Face contour, jaw, ear | jaw 880,380 – 1075,495; ear 1040,330 – 1095,410 | Ink contour lines. | Re-ink at the same weight. | LW |
| H11 | Hair | 730,55 – 1100,560 | Black and red undercut: strand lines, spike tips, the red locks on image left (760–860, 300–560), the shaved side. | Crisp strand edges and tips with the same shapes, and no new strands. | LW + flat fills |
| H12 | Neck V lines above the choker | 870,470 – 1040,495 | Ink lines. | Re-ink. | LW |

### Choker
*T0 metal pasted rigid; strap warped.*

| # | Element | Box | What it is | Clean target | Class |
|---|---|---|---|---|---|
| C1 | Strap | 865,490 – 1045,530 | Black band, slightly trapezoid (BUILD known imperfection; keep the shape). | Clean edges, flat black, a soft top sheen. | SP |
| C2 | Outer spikes (2) | left 866,494 – 898,522; right 1018,494 – 1048,528 | Cones pointing sideways. | Clean cones: a sharp tip, one light facet, one dark facet, a small highlight. Same size, angle and position. | HS |
| C3 | Inner spikes (2) | 902,498 – 924,516 and 990,498 – 1014,516 | Cones seen three-quarter on. | As C2. | HS |
| C4 | Centre stud (1) | 943,500 – 962,520 | Dome with a highlight at about 952,508. | Clean dome with one highlight. | HS |
| C5 | Stray grey and dark bits under the outer spikes | about 872,515 – 900,532 and 1020,518 – 1048,534 | Leftover T0 line fragments (BUILD "busy at 4x"). | Remove them, leaving the strap edge and neck contour clean. This is cleanup, not new design. | LW cleanup |

### Arms and hands

| # | Element | Box | What it is | Clean target | Class |
|---|---|---|---|---|---|
| A1 | Cuff on his right wrist (image left) | band 312,1140 – 470,1270 (rotated) | **2 side spikes** (tips about 310,1160 and about 465,1262) and **3 studs** along the band: cone 335–360,1165–1195; dome 365–395,1195–1222; cone 400–425,1225–1250. | Clean band edges, plus clean cones and dome with one highlight each. Same count and spacing. | HS (+ SP band) |
| A2 | Cuff on his left wrist (image right) | band 1448,1150 – 1580,1268 | **2 side spikes** (1545–1570,1165–1195 and 1450–1470,1235–1265) and **2 domes** (1527–1545,1188–1207 and 1484–1503,1220–1240). | As A1. | HS (+ SP band) |
| A3 | Hands | left 130,1230 – 400,1460; right 1500,1230 – 1800,1440 | Contour ink, knuckle creases, pink tips and knuckle flush (v4). | Re-ink the contours and creases on the same paths and restore the skin paint. Undo the 15% extra edge softness from T8. | LW + SP |
| A4 | Nails | tips on each finger, for example 145–160,1405–1420 and 205–215,1435–1450; one face-on nail per curled finger (left about 225–245,1360–1395; right about 1620–1645,1370–1400) | Black pointed nails (DC "black fingernails"). The edge-on tips are smeared into the contour ink. | Crisp glossy black pointed shapes with a clean skin/nail edge. Keep the existing light streak on the face-on nails and add no new highlights. | HS-ish (flat shapes) |
| A5 | Arm contours and elbow ticks | arms about 300–600 / 1300–1600, y 540–1150 | Ink contours and the soft tick hairlines (v4). | Re-ink the contours; keep the ticks soft. | LW |

### Torso, belt and jeans

| # | Element | Box | What it is | Clean target | Class |
|---|---|---|---|---|---|
| T1 | Tee | 600,540 – 1340,1062 | Plain black crop tee. Collar rib 860–1050, 545–585. Sleeve hems about 600–720, 820–860 and 1250–1340, 830–870. Bottom hem 700–1220, 1030–1062. | Crisp collar, sleeve and hem edges and seam lines. Restore the existing folds and add none. | SP + LW (seams) |
| T2 | Navel piercing | top ball 936,1068 – 952,1084; ring bead 939,1092 – 955,1108; ring 919,1102 – 973,1143 | **1 top ball + 1 ring with 1 bead** (DC "navel ring with a bead"). The ring's outer size is about 54x41 px with a tube about 8 px thick. | Clean torus and two spheres, one small highlight each where the current light spots are, and a faint contact shadow. | HS |
| T3 | Hip crescent tattoos | 765,1138 – 795,1168 and 1095,1135 – 1132,1170 (partly under the belt) | Grey crescent swooshes (DC). | Restore the edges and keep the tone. Not metal. | SP |
| T4 | Belly and flank shading | 700–1220, 1060–1180 | v4 paint. | Restore only. | SP |
| B1 | Belt strap | 670,1160 – 1235,1262 | Black leather belt. Holes at about 870,1212, 980,1220 and 1040,1212. The tail end is on image right. | Clean straight edges and crisp round holes. No stitching, because there is none now. | SP + LW |
| B2 | Buckle + prong | frame 902,1180 – 985,1258; prong 905,1214 – 935,1226 | A square **black** metal frame (not silver in this temp outfit) with a prong. | A clean rectangular frame with straight inner and outer edges, a thin bevel highlight on its top and left edges, and a clean prong. Same colour. | HS |
| B3 | Belt loops (3) | 812,1168 – 834,1258; 1004,1172 – 1028,1256; 1052,1168 – 1078,1258 | Jeans belt loops. | Clean edges. | LW |
| J1 | Jeans | 610,1240 – 1310,2470 | Black skinny jeans: waistband, front pocket seams (650–730 and 1180–1250, y 1230–1290), fly seam with stitching (935–960, 1260–1460), crotch, knee creases, side seams, hems (about y 2420–2470). | Crisp seam and stitch lines where they exist; restore the folds. | LW + SP |

### Boots, outline and background

| # | Element | Box | What it is | Clean target | Class |
|---|---|---|---|---|---|
| K1 | Boots | left 735,2440 – 905,2835; right 955,2440 – 1150,2835 | Black ankle boots: shaft folds, toe highlights (845–865, 2780–2795 and 1000–1020, 2785–2800), sole edges. | Clean silhouettes and sole lines, the same highlight shapes but crisp, and the same folds. | SP + LW |
| O1 | Sticker outline | around the whole figure | Grey 170, about 5 px wide. On the head it is T0's original: stair-stepped, about 4 px, with stray grey bits (for example near the jaw at 1015–1035, 455–475). On the body it is the tall5 redraw: anti-aliased, 5 px. | One outline everywhere: 10 px at 2x (5 px at 1x), anti-aliased, uniform grey 170, re-derived from the cleaned silhouette, with the stray bits gone. | LW (regenerate) |
| BG | Background | everything outside the outline | Near-black, mean 12.7, fine grain. | Regenerate the same grain at 2x. | – |

### The nose: settled

The grey object at 921,384 – 942,408 is his **nose piercing**. It is not a nostril shadow and not dirt. The evidence:

1. **The notes say the source has a nose piercing.** DA describes this exact source image as having "brow, nose and ear piercings". This blob is the only object on the nose, and the other nostril has nothing.
2. **It is inherited.** It is identical in the owner's source (`look/nose_8x_fin_vs_src.png`), so it is the source's own drawing, not damage from our edits.
3. **Its colour matches the metal.**
   - Its dark core is a neutral-to-mauve grey (RGB about 97,76,76; a* 9, b* 3), with a pale grey patch at the upper left (L* 62–80).
   - The brow stud is C* 8 and the ear hoop is C* 3.5, while the skin shadow beside it is C* 24.
   - Nostril shading everywhere else in this art is warm brown-pink, not grey.
4. **It is drawn like the ear hoops.** It has a dark filled body with a pale rim or patch, and it is elongated along the nostril wing. That is how this art draws a hoop seen edge-on.
5. **About which side.** DC notes a "left nostril stud/ring" from the OG nude. In this art it is on his RIGHT nostril (image left). The master keeps it exactly where the art has it. Only the warm skin cast and the mush are removed.
   - If the owner says it is a stud rather than a hoop, the same silhouette and highlight still read as a stud.

## 2. Softness by region: what is inherited and what we added

Code: `code/measure.py`; numbers in `work/softness.json`. How it was measured:
- Edge pixels are found from gradient peaks. For each one, the profile across the edge is sampled to ±6 px.
- **σ** is the 10–90% rise width of step-like edges, turned into the Gaussian blur sigma that gives the same width on an ideal pixel step (calibrated in the code). Lower is crisper; σ ≈ 0.3 is about as sharp as 1x pixels allow.
- **Body regions** in T5 and the finals are also given in brackets in T0 pixels (divided by 1.215), so they compare at the same body scale.
- **"HF share"** is the part of a region's luminance power above 0.125 cycles/px.
- Each region's box is mapped back to T0 and source coordinates: x −120 for the head, and the tall5 inverse warp for the body.

| Region | Owner's source | T0 | T5 | Finals (all four alike outside face) | Verdict |
|---|---|---|---|---|---|
| Face (skin, eyes, nose, mouth) | σ 0.65, HF 3.8% | σ 0.65, HF 3.8% | σ 0.65, HF 3.8% | σ 0.65–0.66, HF 4.3% | **Inherited.** Our eye and mouth paint added a little detail (+13% HF); it did not soften. |
| Hair | σ 0.58, HF 15.3% | σ 0.60 | σ 0.59 | σ 0.59, HF 15.0% | **Inherited, untouched.** |
| Head metal (brow stud, nose hoop, ear hoops) | σ 0.59, HF 26.9% | same | same | same | **Inherited, untouched.** No pass ever touched the piercings. |
| Choker | σ 0.60 | σ 0.59 | σ 0.57 (0.47) | σ 0.58 (0.48) | **Inherited.** The spikes were pasted rigid. |
| Body metal (navel, buckle, cuffs) | σ 0.92 (cuffs; the navel and buckle did not exist yet) | σ 1.08 | σ 0.78 (0.64) | σ 0.78 (0.64) | **Made soft at T0.** The stretch did not add to it at body scale. |
| Hands | σ 1.36 | σ 1.21 | σ 1.39 (1.15) | **σ 1.60 (1.32)** | **Inherited soft.** The T8 skin pass added about 15% (flush discs and contour repaint). |
| Tee | – (blouse in source) | σ 1.32, HF 4.0% | σ 0.97 (0.80), HF 5.6% | same as T5 | **Made soft at T0.** No measurable extra blur from the stretch. The sample of edges differs between scales, so read this as "no worse", not "better". |
| Jeans | – | σ 1.48, HF 12.7% | too few clear steps (dark on dark); HF 11.7% | same as T5 | **Made soft at T0.** The stretch spreads the same detail over 1.215x the pixels. |
| Boots | – | σ 1.47, HF 10.6% | too few clear steps; HF 11.4% | same as T5 | **Made soft at T0.** |
| Belt and buckle | – | σ 0.71 | σ 0.93 (0.76) | σ 0.96 (0.79) | **Made at T0.** Slightly wider after the stretch. |
| Sticker outline | σ 0.59 | σ 0.60 | σ 0.50 | σ 0.50 | The body outline was redrawn anti-aliased and is crisper than the head's. They don't match. |

More findings:
- **The source is natively soft.** Its luminance power sits 87% in the lowest 1/8 of the frequency range on the face, and about 0.6% is above half-Nyquist.
  - It is **not** a plain 2x upscale: a round trip through half size loses 31.6 dB on the head, so it has more than half-size detail.
  - The mush looks like image-model decoding: blotchy, uneven edges rather than a clean blur. The edge widths themselves are moderate (σ about 0.6 px).
  - So what reads as "smudged" is mostly lumpy edges and smeared small shapes (metal, nails, the nose hoop), not one global blur.
- **Bicubic fringes from the stretch** (tall5 used OpenCV INTER_CUBIC, which overshoots by about 10% of a step's contrast):
  - I compared T0 remapped with cubic against linear interpolation.
  - Per region, about 300–700 px overshoot the local linear range by more than 8 levels (hands about 280–390, tee about 700, boots about 1,600).
  - They are thin 1-px light/dark fringes on internal edges. The silhouette had none, because tall5 extended the colours before scaling and redrew the outline after.
- **Body ink is thicker than head ink.** It is 1.215x thicker in pixels (BUILD known imperfection). A re-ink can set one consistent line weight at body scale. This is a choice for the orchestrator. Leaving it scaled is the faithful default.

## 3. Tools that actually run here

### 3a. Open-weight anime restore/upscale models

- **Torch is not installable here.**
  - download.pytorch.org is blocked by the network policy.
  - The disk holding /tmp has only **about 2.2 GB free**, too little for the CUDA wheels from PyPI.
- **The ONNX route works.** onnxruntime 1.29 is already installed, and Hugging Face downloads through the proxy.
- **Weights are in `clean/models/`** (about 160 MB, all from Hugging Face):
  - waifu2x swin_unet and cunet "art" (deepghs/waifu2x_onnx);
  - Real-CUGAN pro (Hoshino-Yumetsuki/Real-CUGAN-ONNX);
  - APISR RRDB 2x (Xenova);
  - 2x-AnimeSharpV4 RCAN (Kim2091);
  - 4x-AnimeSharp (yuvraj108c/ComfyUI-Upscaler-Onnx).
- **Test setup:**
  - Runner: `code/run_models.py`. It pads with reflection, crops back, and handles CUGAN's 0–255 output.
  - CPU, 4 threads, on the 400x400 crop `work/t400.png`, which is final x 800–1200, y 150–550 (face, ears, choker).
  - Outputs are in `work/models_t400/` and metrics in `work/models_t400/metrics.json`.
  - "Fidelity" is the PSNR of the 2x output scaled back to 1x against the input (higher = closer to the original design).
  - σ is in 1x pixel units, so it compares directly with the input's 0.59.
  - The full image is 5.6 Mpx, about 35 of these crops.

| Model | CPU time per 400x400 | Full-image estimate | Edge σ (1x units) | Fidelity (PSNR) | What I saw at 2x zoom (`look/models_nose.png`, `look/models_metal.png`) | Verdict |
|---|---|---|---|---|---|---|
| bicubic 2x (baseline) | – | – | 0.56 | – | Same mush, just bigger. | – |
| Real-CUGAN pro conservative 2x | 4.7 s | about 3 min | **0.27** | 34.7 dB | Crisp edges, faithful shapes, hoops and spikes clean-edged. The freckles stay dots but get a bit smoothed. The nose hoop stays a blob, only crisper. | **Best general candidate** |
| Real-CUGAN pro no-denoise 2x | 5.2 s | about 3 min | 0.26 | 33.0 dB | Like conservative, slightly more grain kept. | Candidate |
| waifu2x swin_unet art 2x | 12.5 s | about 7 min | 0.43 | **56.0 dB** | Very faithful, mild clean-up, still softish. | Safe base for skin and paint areas |
| waifu2x swin_unet art noise0 2x | 11.8 s | about 7 min | 0.44 | 53.1 dB | Same. | Safe base |
| waifu2x cunet art noise0 2x | 5.3 s | about 3 min | 0.45 | 49.1 dB | Same, slightly less clean. | Fallback |
| 2x-AnimeSharpV4 RCAN | 77 s | about 45 min | 0.47 | 44.9 dB | Barely different from the input. | Not worth the time |
| APISR RRDB 2x | 7.9 s | about 5 min | 0.23 | 24.1 dB | The crispest, but it **changes the design**: freckles become bright red rings, the nose hoop turns black and faceted, lines thicken to pure black, and the face flattens to cel. | Rejected for the whole image |
| 4x-AnimeSharp (ESRGAN), scaled to 2x | 92 s | about 55 min | 0.26 | 34.3 dB | **Invents things**: the nose hoop becomes a faceted gem, extra lines appear on the lips, the nose edge warps. | Rejected |

Conclusion: CUGAN conservative is the best whole-image candidate. waifu2x swin is the safest base for soft paint. Neither model rebuilds the smeared metal into real geometry: they sharpen the blob they are given. So metal (H1–H4, C2–C4, A1–A2, T2, B2) needs code rebuilds whatever model is used.

### 3b. Venice upscale (not called)

- **Endpoint:** `POST https://api.venice.ai/api/v1/image/upscale` (docs saved at `work/venice_upscale_doc.html`). Parameters:
  - `image`: base64 or a file;
  - `scale`: 2 or 4;
  - `creativity`: default 0.01, **clamped to 0–0.02**, described as "how much detail and texture the upscaler adds".
  - There is no prompt parameter now, so it is low-creativity by design. How faithful it is on this art is unknown until a trial.
- **Limits:**
  - input at least 65,536 px; output at most **16,777,216 px**; file under 25 MB.
  - A full 2x master (3872x5806 = 22.5 Mpx) is **over the cap**, so it must be tiled. Use at least 2 tiles; 3 with overlap is safer.
- **Price:** $0.02 for 2x and $0.08 for 4x (pricing page; the ledger holds 9 earlier 2x calls at $0.02 each).
- **Budget fit, within the $0.40 cap:**
  - trials: 5 crops x $0.02 = $0.10;
  - a full base master: 3 tiles = $0.06;
  - the four face variants: 4 x $0.02 = $0.08.
  - The total is about $0.24.
- **Balance now: $28.69.**
  - I read it from the free `GET /api/v1/api_keys/rate_limits`; the proxy adds the key, and I never read it.
  - That leaves $3.39 of headroom above the $25.30 floor.
- **Warning for the trial step:** the existing helper `venice_help/turnaround/tools/vimg.py` is not safe for this job as it stands.
  - It has `FLOOR = 5.00` and `CAP = 1000`.
  - It writes to its own `spend.jsonl`.
  - Its upscale path downsizes inputs to a maximum side of 4096 px.
  - Write a small caller under `clean/code/` instead. It should use floor 25.30 and job cap 0.40, log each call to `new_body/spend.jsonl` in the existing line format, and check the balance first.

### 3c. Code methods (all runnable)

Available: numpy, scipy, OpenCV 5.1, scikit-image 0.26, PIL, and pure-Python **potracer**, installed into a local venv at `clean/venv`.

- **Centre-line tracing and re-rendering line work at 2x** (`code/demo_trace.py`, feasibility only):
  - On the face crop, the skeleton plus distance-transform widths take 0.01 s, and potrace bézier tracing plus a 4x-supersampled anti-aliased render at 2x takes 0.2 s.
  - Output: `work/code_demo/face_ink_potrace_2x.png` and `look/code_demo_face.png`. The lids, brows and mouth line come out as clean curves.
  - **Lesson:** a global dark threshold merges the line work with the black hair, tee, jeans and background. Re-inking has to be done per region with masks: ink bounded by skin or light paint, plus the edges of black fills against skin, not "all dark pixels".
- **Geometry rebuilds of metal:**
  - circle and ellipse fits to the current silhouettes, then supersampled rendering of spheres, tori, cones, domes and a rectangular frame, with one highlight each at the existing light spot;
  - all numpy/OpenCV. A disc demo is in `work/code_demo/stud_disc_2x.png`.
  - No new jewellery, and the counts match §1.
- **Outline:** regenerate from the cleaned silhouette with a 2x supersampled distance map, as tall5 already does.

### 3d. GPU pods
Not needed. The slowest useful model (waifu2x swin) takes about 7 minutes for the whole image on CPU. No pod was started.

## 4. Trial crops
All are 1x and come from `final_E2_MB.png` unless a suffix says otherwise. The boxes are in `crops/crops.json`.

| File | Box | Contents |
|---|---|---|
| `crops/c1_face.png` | 860,240 – 1080,470 | Brow stud, nose hoop, fangs, both eyes, brows, freckles, his left ear ball and hoop |
| `crops/c1_face_E1_MA.png`, `c1_face_E1_MB.png`, `c1_face_E2_MA.png` | same box | The same face crop from the other three finals |
| `crops/c2_ears_choker.png` | 820,370 – 1100,545 | Both ear hoops, the ear ball, the full choker (4 spikes + stud), fangs, the jaw and head outline |
| `crops/c3_hand_cuff.png` | 130,1130 – 480,1460 | Left-image hand with nails, the cuff (2 spikes + 3 studs), forearm, outline |
| `crops/c4_belt_navel_hem.png` | 760,990 – 1140,1270 | Tee hem, navel ball + ring + bead, hip tattoos, belt, buckle and prong, loops, holes, jeans waistband |
| `crops/c5_boot_jeanshem.png` | 940,2380 – 1220,2850 | Image-right jeans hem, boot shaft folds, toe highlight, sole, outline |

Extra: `work/t400.png` (800,150 – 1200,550) is the timing crop.

## 5. Notes for the trial and build steps
- **Variants.** The four finals differ only in the eye box and the mouth box (RESULT_MOUTH: 0 px outside its mask). The plan is to clean one shared base once and then clean the face per variant: E1/E2 eyes, and MA/MB mouth plus fangs (MB shears the fangs).
- **Suggested hybrid** (to be tested, not assumed):
  - waifu2x swin or CUGAN conservative for the base at 2x;
  - code re-ink of the line work, masked per region;
  - code geometry for all metal;
  - regenerated outline and background.
- **Identity checks worth fixing before results:**
  - the 2x→1x round trip PSNR against the final, per region;
  - the freckle count and positions;
  - metal count, centres within ±1 px at 1x, and radii within ±10%;
  - the silhouette IoU;
  - eye and mouth landmark positions;
  - colour means per region within ΔE 2.
- **Look views produced** (in `clean/look/`):
  - 1x: `full_small.png`, `head_1x.png`, `crops_1x.png`;
  - 2x: `head_2x.png`, `tee_2x.png`, `belt_2x.png`, `lcuff_2x.png`, `rhand_2x.png`, and the model sheets;
  - 4x: `ears_4x.png`, `choker_4x.png`, `eyes_4x.png`, `navel_4x.png`, `lcuff_4x.png`;
  - 6–8x: `brow_8x.png`, `rear_8x.png`, `lear_8x.png`, `nose_8x_fin_vs_src.png`, `ltips_6x.png`, `outline_head_8x.png`.
- **Disk:** about 2.2 GB free on the volume. The `clean/` folder is 188 MB, mostly model weights and the venv.
