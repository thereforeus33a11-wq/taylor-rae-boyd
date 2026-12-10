# Trial B: Venice upscale at the lowest creativity (10 Dec)

## What was run
- **Endpoint:** `POST /api/v1/image/upscale`, `scale: 2`, `creativity: 0`. 0 is the lowest the API allows (range 0–0.02), and the endpoint takes no prompt.
- **Caller:** `clean/code/venice_up.py`, written new. It does not use `vimg.py`.
  - It checks the live balance (free `GET /api_keys/rate_limits`) before every call.
  - It enforces a floor of $25.30 and a cap of $0.40 for this workflow. The cap counts ledger rows tagged `clean-master`.
  - It logs every call to `new_body/spend.jsonl` in the existing format.
  - It sends the PNG as is, with no resizing, and never reads a key.
- **Inputs:** crops of `final_E2_MB.png` only.
  - c1 and c2 are below Venice's 65,536-px input minimum, so I sent a wider box of the same final and cut the result back to the trial box:
    - c1: sent 840,225 – 1100,485;
    - c2: sent 820,337 – 1100,577.
  - c3, c4 and c5 were sent exactly as cropped. The boxes are in `inputs/plan.json`.
- **Spend:** 5 calls x $0.02 = **$0.10**, all logged.
  - Balance: $28.69 at my first read. It was $128.69 one call later, before any paid call. That is a top-up from outside this job, not something I did.
  - After the trial it is **$128.61**. No result was blurred or flagged.
- **Outputs** (in `clean/trial_B/`):
  - `<crop>_2x.png` at 2x, cut to the trial box;
  - `<crop>_1x.png`, an area downscale of the 2x;
  - `raw_<crop>_2x.png`, exactly what Venice returned (RGBA, alpha all 255).
- **Code:** measurements in `clean/code/trial_B_measure.py` → `metrics.json`; views in `clean/code/trial_B_look.py` → `look/`.

## How I measured
- **Detail:** I measured luminance spectrum energy in bands, as fractions of the 2x grid's Nyquist frequency. Venice's 2x is compared with a bicubic 2x of the same crop. The band "1/2–1" is detail finer than 1x can hold.
- **Sharpness:** edge sigma (equivalent Gaussian blur, in 1x pixels; about 0.3 is as sharp as 1x allows), using the audit's method.
- **Sameness:**
  - global sub-pixel shift (phase correlation);
  - round-trip PSNR (Venice→1x against the crop);
  - Canny edge agreement at 1x, both ways: the mean distance in px and the share within 1 px;
  - the grey sticker-outline band IoU;
  - ΔE2000 for each colour region (6 k-means regions of the original) and for each pixel.
- **Ringing:** step-profile overshoot past the plateau, as a share of the step contrast.
- **New structure:** blobs where Venice's local high-pass energy is more than 3.5x that of bicubic. They are drawn in magenta in `look/<crop>_newstructure_2x.png`.
- **Views I looked at:**
  - 1x: `look/all_1x.png`;
  - 2x: `look/<crop>_bicubic_vs_venice_2x.png`;
  - 4x: `look/z4_*.png`, covering the eyes, mouth and fangs, both cheeks, both ears, the choker, cuff, navel, belt and boot toe;
  - 8x: `look/z8_*.png`, covering the brow stud, nose hoop, ear ball, choker stud and spike, cuff dome, navel balls, buckle prong, nail tips and fang.

## Numbers

| Crop | Edge sigma, 1x units (original → Venice) | Energy beyond 1x, Venice / bicubic | Energy at 1/4–1/2 | Round-trip PSNR | Shift (px) | Original edges with a Venice edge within 1 px | Venice edges with an original edge within 1 px | Mean ΔE00 of large regions | Pixels with ΔE00 > 5 | Overshoot > 10% (bicubic → Venice) |
|---|---|---|---|---|---|---|---|---|---|---|
| c1 face | 0.65 → **0.29** | 54x | 5.6x | 26.6 dB | 0.41, -0.07 | 86% | 84% | 0.14–0.41 (metal/grey 2.18) | 14.0% | 11% → **19%** |
| c2 ears and choker | 0.59 → **0.41** | 27x | 4.3x | 24.9 dB | -0.13, -0.18 | 93% | 87% | 0.14–0.53 (outline grey 1.36) | 15.9% | 18% → 22% |
| c3 hand and cuff | 0.78 → **0.26** | 10x | 1.7x | 30.8 dB | -0.09, -0.08 | 95% | 92% | 0.07–0.48 (dark line 1.12) | 4.4% | 18% → **13%** |
| c4 belt, navel and hem | 1.94 → **0.70** | 87x | **33x** | 30.7 dB | -0.04, -0.08 | 93% | **61%** (mean 3.3 px) | 0.16–0.29 (tattoo grey 1.28) | 6.7% | 12% → **21%** |
| c5 boot and jeans hem | 0.45 → **0.21** | 16x | 2.1x | 31.3 dB | -0.11, -0.23 | 95% | 83% | 0.06–0.24 (outline grey 1.72) | 1.8% | 13% → **24%** |

For comparison, from the audit's t400 face crop: Real-CUGAN conservative reaches 0.27 at 34.7 dB, and waifu2x swin 0.43 at 56.0 dB. On the face, Venice is about as crisp as CUGAN, but **8 dB less faithful**.

Other checks:
- **Sticker outline IoU:**
  - c3 0.89 and c5 0.90: the band stays put.
  - c2 0.69: it shifted about 1.2 px, and its inside was redrawn; see below.
  - c1 0.46 and c4 0.26: small samples. The c4 one is the crop's right edge, which Venice garbled.
- **New-structure area:**
  - c4: **10.2%** of pixels, 50 blobs (the belt, jeans, loops and hip tattoo);
  - c1 and c2: about 0.5%, at the nose hoop, ear ball, fang tips and outline;
  - c3 and c5: 0.1% or less.
- **Freckle dots:**
  - The automatic dot count is not reliable here: it finds about 111 in the original against the 47 in the notes, because it also counts flush blobs.
  - By eye at 4x, the dot positions are kept and no clusters are added. But every dot gets a darker rim and a harder edge.

## What it did, item by item (from the 4x and 8x views)

**Better and faithful:**
- **Choker spikes and centre stud:** clean cones and a clean dome, with one highlight each, at the same size, angle and place. This is the best result in the trial.
- **Cuff:** 2 spikes, 2 cones and 1 dome are all kept and clean, and the band edges are clean.
- **Ear hoops:** clean ellipses with the same pale rim and top highlight. The left hoop gains a thin dark outer line and a brighter highlight strip.
- **Fangs:** crisp, the same shape and tip positions. The fill is a little whiter.
- **Irises and catchlights:** a crisp pupil and catchlight, with the iris gradient kept.
- **Lash flicks:** the count is kept.
- **Brows:** crisp edges, same shapes.
- **Hand and nails:** contours and tips crisp and the same shape. The background grain is cleaned to flat black.
- **Boot:** the toe highlight is the same shape and crisp, and the sole line is clean.

**Changed or invented (each one is a design change the brief does not allow):**
1. **Belt:** a **stitch line added** along the strap, which AUDIT B1 says has none. The belt loops get a **leather-grain texture**, and the buckle prong gets a dark rim and a speckled highlight.
2. **Jeans and tee:** new fold and texture strokes. Of Venice's edges in c4, 39% are more than 1 px from any original edge.
3. **Hip crescent tattoo:** a grey swoosh becomes a **mesh or dotted texture**, like scales.
4. **Navel:**
   - The ring and both balls are sharper but get a heavy dark outline.
   - The bead highlight breaks into blotches.
   - **Painterly pink strokes are added around the ring.**
5. **Nose hoop:** **re-shaped into a faceted object** with a dark inner slot, a hard dark outline and a white dot highlight. It is crisper, but no longer the same simple hoop. This matches how ESRGAN failed in the audit.
6. **Ear ball (his left ear):** becomes a **small loop with a hole**, not a ball.
7. **Brow stud:** reads as a ring (dark rim, light centre) instead of a ball.
8. **Sticker outline:**
   - It is redrawn as a **bevelled tube**: a white core line plus a dark line on each side, where it was one flat grey band.
   - It also adds a dark separating line between the hair lock or chin and the outline.
   - It is most visible on c2 (chin, red lock, under the choker spikes).
9. **Red hair lock:** a **speckle texture** is added inside the flat red.
10. **Ear inside, image left:** new ridge stripes.
11. **Neck shadow under the jaw:** **scratchy light flecks** added.
12. **Eyes:**
    - a new crease line above both lids;
    - a new drawn lower-lid line;
    - a white sclera wedge under his right iris (image left).
    - The eyes read slightly more made-up than in the original.
13. **Mouth:** the lip line is reshaped and joined differently near the image-left fang. A **white highlight streak is added to the lower lip**, which was matte. That breaks AUDIT H6, "keep it matte".
14. **Freckles:** a harder edge and a darker rim, a mild version of APISR's "rings".
15. **Nose:** the bridge or wing contour becomes a new crisp highlight line.
16. **Crop edges:** Venice garbles a band of about 5–10 px at the image border. On the c4 right edge the outline is broken.

**Halos and ringing:** overshoot over 10% rises from 11–18% (bicubic) to 19–24% on c1, c2, c4 and c5. Up close this shows as thin dark contour lines next to light shapes (metal, outline, chin). Only c3 gets less.

**Silhouette and pose:** no warping found.
- The outline band and edges stay within about 1 px.
- The global shift is 0.41 px or less.
- The large-region colour means hold within ΔE00 0.5.
- Only the small grey regions (metal, outline, tattoo) move by 1.1–2.2.

## Verdict
- **Rejected as the whole-image base.** At creativity 0, Venice is crisp (edge sigma 0.21–0.41 in 1x units, and 0.70 on the very soft belt crop). It also really adds fine detail: 10–87x the bicubic energy beyond 1x.
- **It does that by redrawing.** It adds texture and lines that are not in the art: belt stitching, leather grain, denim and fold strokes, a mesh tattoo, hair speckle, neck flecks, lid creases, a lip highlight and a bevelled outline. It also re-shapes small metal: the nose hoop, the ear ball and the brow stud.
- **It is less faithful than Real-CUGAN conservative** at the same crispness: round trip 25–31 dB against CUGAN's 34.7 dB on the face.
- **Possible narrow use:** as a masked donor or visual reference only for the choker spikes and stud, the cuff spikes and studs, the ear hoops and the fangs. Those came out faithful and clean.
  - Even there, the AUDIT plan (code geometry for metal) gives exact control. Venice would only save drawing the highlight shapes.
- **If it is ever used on tiles:** every tile needs at least 32 px of overlap, because of the border garbling.
- **Cost for any further use:** $0.02 per 2x tile. $0.30 of this workflow's $0.40 is left.
