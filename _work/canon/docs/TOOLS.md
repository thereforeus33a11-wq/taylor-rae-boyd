# Canon pass: tools study (10 Dec 2026)

What can make each piece of the canon pass fastest and crispest without losing him: the hosted image service (Venice), open-weight models on our GPU pods, and code. It ends with a toolchain per piece type, the fallbacks, a first pilot, and what can run in parallel.

It uses the method codes and piece letters of `canon/STUDY.md` (C1 code cut, C2 code paint, C3 code transform, H1 hosted edit in a mask, P1 pod inpainting with guidance, P2 pod new views, P3 a small style adapter, CL crispness finish, G gates; pieces A–N).

Evidence comes from the art notes, the spend ledgers, live API reads made today, and model cards read today. Raw material is in `canon/tools_study/`: the live model lists `models_*.json`, the Venice endpoint docs `doc_*.md`, and the model cards `cards/`. The cards are third-party text: they were read as data, and every claim taken from them is marked **unmeasured** until our pilot measures it.

No reference folder was opened. No image call was made, no pod was started, $0 was spent.

---

## 0. Short answer

- **Pods do the heavy painting, code does the finishing, Venice is a cheap side tool.**
  - Venice has no mask channel, no seed, and soft output.
  - On his art, Venice redrew eyes, piercings and fabric texture, drew wrong anatomy in nude edits, and sometimes refused.
  - Our pods have 96 GB GPUs. They can run seeded, masked, line- and depth-guided anime inpainting with no outside content filter.
- **Primary stack on the pods:**
  1. An anime checkpoint of the Illustrious family (the same family as Venice's "Anime (WAI)") with line-art, depth, tile and inpaint control nets and a reference adapter. This makes the nude base, the hidden parts, the hands, the clothes and the posed views.
  2. Qwen-Image-2.1, a new open 7B edit model released in Sept 2026. It takes real masks and up to 10 reference images, keeps identity and writes transparent layers. Its "AnyAngle" adapter turns a rough 3D render into a matching view, for the side, back and three-quarter views.
  3. See-through, a SIGGRAPH 2026 tool. It splits one anime picture into up to 23 layers with the hidden parts already filled, plus depth and draw order. It gives the first draft of the cut and of the hidden paint.
  4. A posable proxy body, fitted to his numbers and rendered from any side as depth and silhouette guides. It drives every new view and pose.
  5. Code, for everything the clean master settles: geometry metal, re-ink, the outline, tattoos, unmixing, mesh, pivots, atlas and gates.
- **Venice keeps three jobs:**
  - quick clothed drafts (`seedream-v5-5-edit`, $0.051 at 2K);
  - a fallback for clothed views and garments;
  - cheap text-only style tests (`wai-Illustrious`, $0.01).
  - It is never used for a final pixel without the CL finish, never for metal, eyes or the head, and never for explicit art except the one fallback in §4.B.
- **Cost guess for the whole pass:**
  - 15–25 pod-hours at $2.69 each, about $40–70;
  - under $10 of Venice.
  - Live Venice balance today is **$128.59** (read free from `/api_keys/rate_limits`), well above the $25 floor.
- **First step:** a one-hour pod pilot (§6) that measures the time and quality numbers below on his own art before any track commits to a tool.

---

## 1. Venice, the hosted service (live today)

### 1.1 What it offers now
Live lists read today: 55 generate models, 40 edit models and 1 upscaler (`tools_study/models_*.json`, summary in `tools_study/summary.txt`).

| Endpoint | What it does | Limits that matter | Price |
|---|---|---|---|
| `POST /image/generate` | Text to image. `wai-Illustrious` is the anime checkpoint. | No image input for the anime models: the old `inpaint` field was switched off in May 2025. Max 4096 px a side. Style references work only on 4 non-anime models. | `wai-Illustrious` $0.01; others $0.01–0.98 |
| `POST /image/edit` | One image plus an instruction | **No mask** (a `mask` field returns 400). **No seed**. Input 16,384–33,177,600 px, under 25 MB. Output tiers are 1K/2K/4K by model, and the aspect snaps to the model's list. Output is a JPEG at 2K/4K unless PNG is asked for. | $0.02–0.34 per edit |
| `POST /image/multi-edit` | Several input images (up to 10–14 on some models); extra images are references, not region maps | Whole request under 32 MiB. Same "no mask" rule. Has a `quality` tier on some models. | per model |
| `POST /image/upscale` | 2x or 4x, `creativity` 0–0.02, no prompt | Input at least 65,536 px; output at most 16,777,216 px; so a 2x master (22.5 MP) needs at least 2 tiles with 32+ px overlap. | $0.02 (2x), $0.08 (4x) |
| `POST /image/background-remove` | Transparent PNG cut-out | Whole-subject only, not per garment | (not priced in the list) |

**Flags that matter for this pass:**
- `safe_mode` must be sent as false for nude art, or the result is blurred.
- `transparent_background` exists on `seedream-v5-5-edit`, `gpt-image-2.x` and `mai-image-2-7`. It is untried for "this garment only" layers.
- Privacy differs by model:
  - **private** (Venice-run): `wai-Illustrious`, `lustify-*`, `qwen-edit-uncensored`, `firered-image-edit`, `grok-imagine-edit`, the upscaler;
  - **anonymized** (sent on to the outside provider, whose content rules apply): `seedream-*`, `qwen-image-3*`, `flux-3-1-*`, `nano-banana-*`.
  - Explicit work never goes to an anonymized model.

### 1.2 How it behaved on his art (our ledgers)

| Model (price) | Job | What happened | Source |
|---|---|---|---|
| `seedream-v5-5-edit` ($0.051 at 2K) | outfit, chest, belt edits (T0) | Kept proportions best. Flattened the chest. Twice drew an open fly with pubic hair that was not asked for. Broadened the shoulders and waist 3–16% (a per-row fit put them back). Fabric came out soft (σ 1.3–1.5 px against 0.65 on the face). | `new_body/test/BUILD.md`, `clean/AUDIT.md` §2 |
| `seedream-v5-5-edit` | old-body side and back views | Usable clothed views. Rows held within 2%, but the two sides didn't mirror each other (seat 50 px, elbow 60 px apart). Wrong hands, extra ear dot, metal recoloured. 8–14 calls per view. | `venice_help/turnaround/TURNAROUND.md` |
| `seedream-v5-5-edit` | 48 expression plates (old body) | 32 kept. Pointed canines appear on grins. | DECISIONS (sheets) |
| `qwen-image-3-pro-edit` ($0.09) | outfit | Body very close, but the breasts kept; another pass cut the hips by 25%; it changes the aspect ratio. | BUILD.md |
| `grok-imagine-image-2-0-edit` ($0.10) | outfit | Hips and thighs good, but it **invented belly tattoos**. | BUILD.md |
| `firered-image-edit` ($0.04) | outfit | Legs 14–37% too thin, abs added. | BUILD.md |
| `flux-3-1-image-edit` | outfit | Refused by the content filter (422, no charge). | spend.jsonl |
| seedream, qwen-3-pro, grok | his eyes E1/E2 | **None kept his eye shape or gaze**: eyes enlarged, pupils turned to slits. All eye work went to code. | `new_body/detail/BUILD_EYES.md` |
| `qwen-edit-uncensored` | old-body nude back and side | **8/8 back views drew female genitals**; the side views drifted the face and enlarged the seat. Nothing kept. | TURNAROUND.md |
| `upscaler`, creativity 0 | clean-master trial | Crisp (σ 0.21–0.41), but **redraws**: belt stitching, leather grain, a mesh tattoo, a lip highlight, a bevelled outline, reshaped piercings. 25–31 dB round trip against 34.7 for the open anime restorer. Rejected as the base. | `clean/trial_B/TRIAL.md` |
| any edit model | piercings, a head re-render | 0/15 correct stud fixes; the model drew metal through the shirt. Rule since then: never let a model draw a piercing or re-render the head. | `layers/RECOMMENDATION.md` |

### 1.3 Rules for using Venice in this pass
1. **Use it for clothed drafts and fallbacks only.** That means garments over the nude base, clothed side, back and three-quarter drafts, and hand drafts in clothes.
2. **Treat every call as a mask edit by hand:**
   - send the full figure, or a crop with context;
   - register the result to the source (ECC, `new_body/work/tools/align.py`);
   - keep pixels only inside our own mask plus 2 px;
   - paste back the approved head and hands;
   - fit rows (`fit_body.py`);
   - run CL and G.
3. **Never use it for:**
   - eyes, mouth, brows or the head;
   - metal, tattoos or the tally;
   - finals without CL;
   - explicit regions, except the single fallback in §4.B, on a private model only.
4. **Use the money guard.** Use `clean/code/venice_up.py`'s pattern, not `venice_help/.../vimg.py` (its floor is $5, its cap is 1000, and it shrinks inputs):
   - a live balance check before every call;
   - a floor of $25.30 and a per-workflow cap;
   - every call logged to `new_body/spend.jsonl`.
   - Prompts say "adult man", never a number. `safe_mode:false` only for this body under R2.
5. **Inputs:** only his own T5/T8/clean art and `new_body/user_front_clothed_51489.png`. Never a reference file.

---

## 2. GPU pods (open-weight models)

### 2.1 What we have (read today, no pod started)
- **Hardware:**
  - Pods `30uguitjn0lb2h`, `mcqzj38h4ilxc9` and `8qzmd1xtpmuebs` are all EXITED.
  - Each has 1× RTX PRO 6000 Blackwell with 96 GB VRAM, 21–32 vCPU and 188–241 GB RAM, a 120 GB container disk, and runs `runpod/pytorch` (torch 2.8, CUDA 13.2). They are in EUR-IS-1 and cost $2.69/h.
- **Warning:** all three mount the voice volume **`pzgwdzite9` at `/workspace`**, and that volume must never be touched.
  - If one of them is used for art, everything goes under `/root/art` on the container disk. Nothing reads or writes `/workspace`, and no `rm` runs outside `/root/art`.
- **Better: create new art pods with no network volume.** The owner approved adding pods.
  - Give each its own disk (about 200 GB) mounted somewhere other than the voice volume.
  - The container disk is wiped on stop, so either:
    - a local pod volume (kept while the pod exists; a restart can fail when the host is full, as in DECISIONS AQ: "not enough free GPUs"); or
    - a new network volume just for art, in a data centre with RTX PRO 6000 stock. It has a small monthly fee, and pods can be recreated next to it.
- **Access:**
  - Only through `taylor/voice_pod/podio.py` (API exec; no SSH, no open ports; the key file is never printed).
  - Upload is about 70 KB of file per exec call, download 720 KB per call, both run in parallel. A 20 MB 2x master is about 300 upload calls.
  - So send crops and 1x/2x pieces, not whole stacks. Pods fetch model weights straight from Hugging Face.
  - `podwait.sh` shows the waiting pattern.
- **Licences:**
  - Most weights below are open and ungated.
  - **Gated** (they need a signed-in account, which we don't have on pods): the FLUX.2-klein-9B and flux-3-klein families, the official SAM 3/3.1 and SAM-3D-Body.
  - Use the ungated mirrors and alternatives named below.

### 2.2 The open-weight tools that fit this pass

| Job | Tool (Hugging Face repo) | Why | Size | Time per image on one RTX PRO 6000 (**unmeasured estimate**) |
|---|---|---|---|---|
| Anime base for inpaint, hidden parts, clothes, poses | **WAI-Illustrious SDXL v15** (`John6666/wai-nsfw-illustrious-sdxl-v150-sdxl`); alternative NoobAI-XL 1.1 (`Laxhar/noobai-XL-1.1`) | Same family as Venice's anime model, whose decoys matched his style. Trained on tagged anime art, including adult male anatomy. Large control-net ecosystem. | 6.9 GB | 1024² at 30 steps with 2 control nets: 4–6 s; 8 seeded candidates in about 40 s |
| Line and structure control (SDXL) | `Eugeoter/noob-sdxl-controlnet-lineart_anime`, `-depth`, `-tile`, `-canny`; `xinsir/controlnet-union-sdxl-1.0` (depth, pose, line in one) | Keeps our silhouette, line art and depth exactly, so new paint lands on his drawn contours | 2.5 GB each (one file per repo) | +20–30% per net |
| Inpaint control (SDXL) | `Wenaka/NoobAI_XL_Inpainting_ControlNet_Full` | Context-aware masked fill for the NoobAI/Illustrious family. Plain masked inpaint with "whole picture" context also works. | 2.5 GB | as above |
| Style from his own pixels | NoobAI reference adapter (`subby2006/noob-ipa`) | Pulls colour and line style from his own crops (skin, ink) into new paint. **Never a reference file.** | about 1 GB | small |
| Second anime base | **Anima** (`circlestone-labs/Anima`, 2B, Jan 2026, 2.26 M downloads) with `kawaimasa/Anima_Kawai_Inpaint_ControlNet-LLLite`, `toyxyz/Anima_ControlNet-LLLite`, `LAXMAYDAY/Anima_Tile_and_Repair_ControlNet-LLLite` | Newer anime base with sharp flat-colour lines (the "er_sde" sampler), tagged training incl. explicit, 512²–1536² native. Non-commercial licence (fine for personal use). | about 5 GB for the files needed (the repo holds 47 GB of versions) | 30 steps: 5–10 s; Turbo (8–12 steps) 2–3 s |
| Masked edit, multi-reference, transparent layers | **Qwen-Image-2.1** (`Qwen/Qwen-Image-2.1`, Sept 2026, 7B, ungated, research licence) | Edits by real **masks**, circles or annotations. Up to 10 reference images. Keeps people's identity. Makes and edits **transparent RGBA layers** (a garment as its own layer). Native 2K. Anime looks via LoRAs such as `MicksHF/Qwen-Image-2.1-Anime-Fusal`. Base model weak on explicit anatomy (uncensored community fine-tunes exist). | 33 GB | about 1.7K×2.5K at 40 steps: 30–60 s; with a turbo LoRA 8–15 s |
| New angle from a rough 3D render | `lilylilith/QI_2.1_AnyAngle` (Qwen-Image-2.1 LoRA, Apache) | Made for this job: "change the camera angle from image 2 to image 1", style-aligned. Input is his front plus our proxy render at the wanted angle. Fails where the proxy is coarse (faces): our proxy is fitted, and the head is handled separately. | 0.1 GB | as Qwen-Image-2.1 |
| New angle with no proxy (drafts) | `Qwen/Qwen-Image-Edit-2511` + `fal/Qwen-Image-Edit-2511-Multiple-Angles-LoRA` (96 camera positions) | Quick side, back and three-quarter drafts and head turns. Apache licence. | 58 GB (use an FP8 copy, about 20 GB, to save disk) | 1 MP at 40 steps: 30–50 s; 4–8-step lightning LoRA: 6–10 s |
| Layer split with hidden parts filled | **See-through** (`layerdifforg/seethroughv0.0.2_layerdiff3d` + `layerdifforg/seethroughv0.0.1_marigold`, code at github.com/shitagaki-lab/see-through, SIGGRAPH 2026) | One anime picture → up to 23 semantic layers (hair, face, eyes, clothes, limbs…), **occluded parts inpainted**, a depth map and draw order, saved as a PSD. Community tools auto-rig its PSD. | 10 GB + depth model | 12–16 GB VRAM at 1280 px; 1–3 min per picture |
| 3D proxy from a picture | `microsoft/TRELLIS.2-4B` (MIT) | A mesh from his front, for silhouette and depth of the hair mass, boots and baggy jeans from other angles | 16 GB | about 1 min per mesh |
| Posable proxy body | MakeHuman/MPFB base mesh (CC0 assets) in headless Blender (`pip install bpy` or the Blender tarball) | One body fitted to his numbers (8 heads, the hip, thigh and calf widths in `tall5/measure.json`) and posed seated, lying, walking, hand poses. Rendered orthographic at the front's rows as depth, normal and silhouette for the control nets. | under 1 GB | renders in seconds |
| Masks | `Comfy-Org/sam3.1` (ungated mirror), `ZhengPeng7/BiRefNet` (silhouette alpha), `skytnt/anime-seg` | Region masks for the cut and for edits | 0.3–1.7 GB | under 1 s |
| Upscale/restore (CL) | Real-CUGAN pro conservative and waifu2x swin (ONNX, already in `clean/models/`) | Clean-master trial winners on fidelity. Seconds on GPU, about 3 min per full image on our CPU. | 160 MB | seconds |
| Optional SR to try | `kandinskylab/Kandinsky-ImageSR-2.0` (MIT, Nov 2026) | Diffusion SR. Probably redraws like Venice's upscaler, so test only on the clean-master crops with the trial_B measures. | 8 GB | unmeasured |
| Not recommended now | MiniMax-H3-Image (66 GB model + 67 GB encoder, over one GPU; realism-leaning); MV-Adapter, StdGEN, CharacterGen (older multi-view research, weaker than the angle LoRAs on illustration); a FLUX.2-klein-9B character-sheet LoRA (gated base); any character LoRA trained on reference images (forbidden) | | | |

**Pod roles:** to fit a 120–200 GB disk, run two kinds of pods.
- **Pod A, "paint":** SDXL anime + nets + adapter + Anima + See-through + restorers, about 40 GB.
- **Pod B, "views":** Qwen-Image-2.1 + AnyAngle + Qwen-Image-Edit-2511 FP8 + angles LoRA + TRELLIS.2 + Blender/MPFB, about 80 GB.
- One setup script per role, run once per fresh disk: ComfyUI headless (or plain diffusers scripts) plus downloads from Hugging Face, about 10–20 min.
- Jobs run as queued scripts through exec, so a pod can be stopped the moment its queue empties.
- An idle watchdog on our side stops any pod with no job for 10 min.

**Per-piece GPU time** (estimate, measured in the pilot):
- A masked region of the full figure, done as 4–8 seeded candidates at 1x context and then a 2x tiled refine: about 1–3 min.
- A whole new view (proxy render → angle model → anime refine at 2x): about 5–10 min of GPU, plus code and review time.

### 2.3 How to keep his identity and line style on pods
- **Paste, never redraw.**
  - The approved head (2x master), hands and metal are pasted back.
  - The model only fills masks with his drawn contours as line-art control.
  - The front owns every row (consistency study).
- **Low noise inside, real context around.**
  - Inpaint with the whole figure (or a crop at least 1.5× the mask) as context.
  - Use denoise 0.55–0.8 for new skin and 0.25–0.35 for the 2x refine with the tile net.
  - Seed every call, so a good candidate can be redone at 2x.
- **Style from his own pixels only.**
  - The reference adapter takes crops of his own skin and ink.
  - Then code matches colour per region (LAB mean and spread against a ring of his neighbouring T8 skin, as cand_F did) and line weight (re-ink to T8's weight with the clean master's tracer).
- **Prompts:**
  - plain tags, "1boy, solo, adult man, male focus, femboy, tall, curvy, wide hips, thick thighs, flat chest, pale skin, black nails" plus the region's content;
  - the negative always has child-related and school-uniform tags, "female, breasts", and "extra piercings, tattoo" (tattoos are drawn by code);
  - never an age number;
  - full-figure context for every explicit region. Work tiles stay internal. **Nothing explicit is output, reviewed or kept as a headless close-up.**
- **Check numbers on every result** (code, from `clean/code/measure.py` and `trial_B_measure.py`):
  - edge σ;
  - new-structure blobs;
  - edge agreement;
  - ΔE per region;
  - silhouette IoU;
  - row positions against the anchor table;
  - the per-item checker for metal and tattoos.

---

## 3. Code-side tools

**The machine here:**
- 4 CPUs, 15 GB RAM, and only **3 GB free disk** on `/`. No torch (blocked).
- The venv `clean/venv` has numpy, scipy, OpenCV 5.1 (no contrib), scikit-image 0.26, PIL, onnxruntime 1.29 and potracer.
- Node 22 with Playwright is installed for browser sweep tests.
- Nothing big gets made here. Models run on pods; here we keep the code, small pieces and gates.

**Reuse:**

| Need | Existing code |
|---|---|
| Registration, per-row width fit, compositing, byte-exact restore | `new_body/work/tools/align.py`, `fit_body.py`, `composite.py`, `exact_restore.py`, `measure2.py` |
| Background and edge regeneration | `new_body/test/` → `work/F/fix_F.py` (normalized convolution, grain) |
| Stretch, masks, verify on the T5 frame | `new_body/tall5/code/` |
| Cut, soft-edge unmix, recomposite proof, kit stamping, impression | `layers/A_layers2d/tools/` (`seg.py`, `build_layers.py`, `proof.py`, `kit.py`, `impression.py`) and `body2d/tools/` (`seg2.py`, `split.py`, `proof2.py`, `under_fill.py`, `edit_in_mask.py`, `atlas.py`, `gate_render.py`, `vguard.py`) |
| Sharpness and faithfulness measures, the ONNX restorers, potrace re-ink | `clean/code/` (`measure.py`, `run_models.py`, `demo_trace.py`), `clean/trial_B` measures |
| Eye and mouth painting in his style | `new_body/detail/` (eyes) and `new_body/detail/mouth/` code |
| Rig runtime modules | `rig2_build/js/rig2` |

**To add (code-only):**
- **Hidden paint by extension**, for skin under hair, under the choker, joint overlaps, the full iris disc and the sclera ball:
  - circle and ellipse fits for the iris and ball;
  - colour fields by normalized convolution or `skimage` biharmonic inpaint (multi-scale for big areas);
  - limb overlaps by sweeping the limb's own cross-section profile past the pivot along its axis;
  - lines continued by spline.
  - It handles about half of the hidden list with no model.
- **Mesh builder** per spec §4:
  - strip meshes (lids, lips, brows) and 4×4 lattices (cheeks, forehead) as numpy grids;
  - skinned grids for limbs: OpenCV contour → simplify → constrained triangulation (`triangle` or `mapbox_earcut`, both tiny wheels, or scipy Delaunay filtered by the alpha);
  - bone weights from distance falloff inside each overlap, at most 2 bones.
- **Pivots:**
  - joint centres from the anchor table (limb width midpoints at the joint rows);
  - face pivots (eye centres, TMJ) from spec §2.2 landmarks re-measured on the picked face.
- **Rig file and atlas:** `rig2.json` writer; atlas packer (extend `body2d/tools/atlas.py`: 2048² pages, 32 px tiles, md5).
- **Gates, in a Playwright sweep:**
  - art match at P_art within 1 level;
  - hidden parts fully covered at rest;
  - every joint swept to its carry with no gap;
  - both outfits with no skin poking through.
- **Anchor table v2** for the new body (front owns rows; side depth from the proxy; mirrored twins), plus the per-item checker for metal, tattoos and the tally.

---

## 4. Toolchain per piece (STUDY.md letters): primary → fallback

Every piece then goes through **CL** (whatever `clean/RESULT.md` settles; the trials point to restorer plus code re-ink, code metal and the regenerated outline) and **G**.

| Piece | Primary | Fallback 1 | Fallback 2 | Notes |
|---|---|---|---|---|
| **A. Foundations**: anchor table v2, proxy body, masks, mesh, atlas, gates | Code (§3), plus a pod for the MPFB proxy fit and renders | TRELLIS.2 mesh for the clothed silhouettes | — | Code-only parts can go to cloud sessions; no art leaves this machine for them |
| **B. Front nude base** (everything under the temp outfit: chest, sides, hips, groin, seat, thighs, knees, calves, feet) | **P1 on Pod A.** Illustrious inpaint in the clothing mask with the full figure as context. Controls: lineart_anime from his outer contours and the T5 skin contours that exist, depth from the proxy body fitted to his widths, the inpaint net, and the adapter on his own skin crops. 8 seeded candidates; pick by numbers and reviewers; 2x refine with the tile net. | **P1 on Anima** with its inpaint and tile LLLite nets; or **Qwen-Image-2.1** masked edit (real masks) with an anime LoRA for the non-explicit areas (chest, legs, feet) | Venice `qwen-edit-uncensored` (private), composited in the mask only. It failed on anatomy before, so this is the last resort. | Tattoos (rose and vine, hip crescents, heart outline, 正 tally) and the navel and nipple metal are **drawn by code** after. Per DECISIONS DQ the unlock covers the T5 body; a changed skin (T8 freckles and flush, the cleaned face) needs its R2 read before the nude path carries to it. So the pilot can run on T5 pixels; the final goes onto the clean, picked look once its R2 passes. |
| **C. Body pieces + hidden body paint** (backs of arms, palms, armpits, inner thighs, back of knee, toes, overlaps) | **See-through** on the clean front for the first split and filled hidden parts (1280 px draft), then C1 cut at full size and C2 extension painting | P1 on Pod A per hidden region (arm back, palm, armpit) with lineart and depth control from the proxy limb | H1 Venice seedream on a clothed crop (palm, foot) | See-through output is a guide and draft. Final pixels are at 1x/2x and pass the recomposite gate within 1 level. |
| **D. Face pieces at 2x** (lids to closed, whole eyeballs, irises, mouth interior, teeth, tongue, gums, skin maps, physiology) | **C2 code**: eyes and mouth are only ever code-painted (no model kept his eyes). Eyeball, iris disc, sclera, catchlights, lid skin to closed, lash flip, incisors, gums and tongue are painted from his own colours and the spec's sizes. | P1 Pod A at 2x for the soft organic parts only (mouth interior shading, tongue body, lid skin) with lineart control drawn by code, then re-ink | See-through face layers as a draft for skin under the fringe and hair | Variant-specific parts follow the pick. The task list now shows **E2 + MB picked**, R2 test 7 running, and test 8 on the cleaned face after the clean master. |
| **E. Canon outfit layers** (bandeau, straps, baggy ripped grey-blue jeans, studded belt, socks, platform boots) | **Code silhouettes** from OUTFIT_SPEC numbers, **code** for the hard parts (studs, buckle, spikes, rivets, 17 px straps, rip windows as alpha holes, the tally showing through), **P1** fabric fill inside each silhouette over the nude base (lineart and depth control, prompt from the spec text only), then the alpha cut by unmixing against the known base | **Qwen-Image-2.1** making the garment as its own RGBA layer from the base plus a code-drawn guide | **H1** `seedream-v5-5-edit` ($0.051) inside the mask, plus CL to remove its softness | The owner's outfit picture is reference only: never an input. Fabric must meet the crispness bar (T0's model fabric was the softest part of his art). |
| **F. Temp outfit layers** (tee, skinny jeans, plain belt, ankle boots) | **C1 cut** from the clean master (they already exist), and the hidden skin comes from B | — | — | No generation needed |
| **G. Hand variants** (in order: hand on hip, fist, palm up, pinch, pointing aside, curled fingers, interlaced overhead, back of the hand over the face) | **P1 on Pod A.** MPFB hand posed in Blender → depth, normal and contour renders at his hand scale → Illustrious with depth and lineart control and the adapter on his own hand crop → code nails (black, pointed), cuffs, ink and knuckle flush | **Qwen-Image-2.1** with his hand crop as reference and a code pose guide | H1 Venice seedream on a hand crop | Hands from text alone failed before (TURNAROUND). Left-handed changes habit, not drawing. |
| **H. Three-quarter face rigs** (his left and right, 25–50°) | **P2 on Pod B.** Qwen-Image-Edit-2511 + multiple-angles LoRA (drafts at 30°/45°), or AnyAngle with a fitted head proxy render, to get the head mass, hair and ear placement. Then **C2** re-paints the eyes, lids, mouth and fangs from his front pieces, warped with the face depth map (spec §4.2), and **code** draws the metal. | Venice `nano-banana-pro-edit` or `seedream-v5-5-edit` drafts (clothed head only, anonymized), then the same C2 repaint | Hand paint over the proxy render | A new view of his face is a changed face: it gets its own R2 two-panel read before any nude stack uses it. |
| **I/J. Side and back views** (nude base + both outfits) | **P2 on Pod B → Pod A.** MPFB body fitted to his front widths and 8-head rows → orthographic depth, silhouette and normal at 90°/180°/270° → **AnyAngle** with his front for a style-aligned view → Illustrious refine at 2x with depth and lineart control and the adapter → **C3** register and fit to the front's rows. His left side comes from his right by mirroring the body only; tattoos, tally, rips, hair, piercings and the nose ring are re-stamped from the kit on their true sides. | **Qwen-Image-Edit-2511 + angles LoRA** with no proxy, then the same C3 fit | **H1** Venice seedream (clothed only), as the old turnaround did (8–14 calls per view) | Nude side and back: Pod A only. The hosted model drew the wrong anatomy 8/8. The profile and back heads are new drawings: R2 per the rule. |
| **K. Seated and lying views** (sleep) | **P2**: MPFB posed seated and lying, rendered at his scale → AnyAngle / Illustrious depth-guided → head pieces pasted and rotated with closed lids from D | Qwen-Image-Edit-2511 drafts from the front | Venice seedream (clothed) | After the front cut and the side view (spec §12.8) |
| **L. Side walk art** | **Code rig**: walk frames come from the side-view pieces moving on the bones; paint only the variants the rig can't fake (knee-bent jeans leg, rolled foot, swinging arm overlaps) with P1 | P2 key poses (contact, passing) from the posed proxy | — | One painted side "stand" plus a few variants beats painting frames |
| **M. Rig file, atlas, checks** | Code (§3) and the Playwright sweep | — | — | |
| **N. Review material** | Code sheets (full figure plus crops beside it) | — | — | Reviewers see full figures; explicit zooms only beside the full figure |

---

## 5. Speed: tracks that can run at once (each workflow at most 2 agents)

**Start now, before anything else lands:**
1. **Pod bring-up and pilot** (§6). Create the two art pods without the voice volume, write the setup scripts, run the pilot. About 2 h wall time, about $6–10.
2. **Code foundations, code only.** These suit cloud sessions, since they need no art:
   - the mesh builder, rig2.json writer and atlas extension;
   - the extension painters;
   - the Playwright joint sweep;
   - the per-item checker;
   - anchor table v2 tooling.
3. **Temp-outfit cut (F)** and the **front body cut (C1)** of what already exists, on the clean master's shared base as soon as it lands. Neither touches the eye or mouth boxes.

**Start after the pilot picks the tools (about +2 h):**
4. **Nude base front (B)**, piloted on T5 pixels. It is promoted onto the clean, picked look after that look's R2 passes.
5. **Hands (G)**, in the owner's order. Independent of the face.
6. **Canon outfit (E)**: the code silhouettes and hard parts can start at once; the fabric fill needs B's base.
7. **Proxy body and side/back drafts (I/J)**, clothed first.

**Gated by the face:**
8. **Face pieces (D).** Shared hidden parts (eyeballs, iris discs, teeth, tongue, skin under the fringe) start now; E2/MB-specific lids and lips once the clean master's face is final.
9. **Three-quarter heads (H), then K and L**, after the front cut and the R2 reads they need.

**Pods:**
- Two pods running together cut wall time roughly in half for B/E/G against H/I/J.
- A third pod is worth it only while the side, back, seated and lying views are all in flight.
- Stop each pod when its queue empties.

---

## 6. The first pilot (about 1 hour of GPU, about $3–6)

Run on his own T5 and clean art only. Each item records seconds per image and the §2.3 numbers.

1. **Setup timing:** fresh disk to the first image for Pod A and Pod B.
2. **Nude-base candidates (B):**
   - the region from the tee hem to the knees on T5, full figure as context;
   - 8 seeded candidates each from Illustrious + nets + adapter, Anima + LLLite, and Qwen-Image-2.1 masked (with the anime LoRA);
   - measure edge σ, ΔE against his ring skin, silhouette IoU and row drift;
   - independent anatomy and likeness reviewers see the full figures.
3. **Garment (E):**
   - the bandeau and one jeans leg inside code silhouettes;
   - P1 against Qwen-Image-2.1 RGBA against Venice seedream (2 calls, $0.10);
   - measure crispness and new-structure blobs.
4. **Side view (I):**
   - MPFB fitted body render at 90° → AnyAngle against edit-2511 + angles LoRA, both clothed;
   - row drift against the front after C3 fit, and the mirror check.
5. **See-through:** one run on the clean front (time, number of usable layers, quality of the hidden fills at 1280 px).
6. **Hand:** hand-on-hip from an MPFB pose, 4 candidates.

**Pass bars** are fixed before the results:
- crispness per `clean/JUDGE.md` (provisional σ ≤ 0.35 in 1x units after CL);
- new-structure share under 1%;
- rows within 1% of the front;
- ΔE00 of large regions under 2;
- no invented tattoo or metal.

---

## 7. Risks and unknowns

- **Times and qualities in §2.2 are not measured on his art yet.** The model cards are third-party claims. The pilot measures them.
- **Style gap.** His source is soft and painterly with a grey sticker outline; the anime checkpoints draw flatter and crisper. That is expected to blend after the colour match, re-ink and CL, but the pilot must show it at 1x and 2x beside his own skin.
- **Pod capacity.** EUR-IS-1 had no free RTX PRO 6000 for hours on 8 Dec. New pods can go to another data centre (their own disk, not the voice volume). Check the Runpod balance before starting.
- **Disk here is 3 GB.** Keep big files on pods; bring back only pieces and sheets, and clear work folders after each track.
- **Gated weights:** no FLUX klein 9B or flux-3-klein family, no official SAM 3/3.1 or SAM-3D-Body. Ungated mirrors and alternatives are listed.
- **Qwen-Image-2.1's research licence** and Anima's non-commercial licence fit a personal project. Note them if the art is ever sold.
- **Every new face drawing** (profile, back of the head, three-quarter, sleeping) needs R2 before nude art uses it. That is a schedule cost to plan around, not to shortcut.

## Sources read
- **Notes:** `taylor/fix14/DECISIONS.md` (AS, AZ, AT–AF turnaround, DB–EL); `clean/AUDIT.md`; `clean/trial_B/TRIAL.md`; `new_body/test/BUILD.md`; `new_body/RESULT.md`; `new_body/detail/BUILD_EYES.md`; `venice_help/turnaround/TURNAROUND.md`; `layers/RECOMMENDATION.md`; `body2d/PLAN.md`; `rig2/ARTICULATION_SPEC.md` §4, §12, §13; `new_body/outfit/OUTFIT_SPEC.md` §4; `canon/STUDY.md`.
- **Ledgers:** `new_body/spend.jsonl` (76 rows), `new_body/detail/spend.jsonl`.
- **Live reads:** Venice `GET /models?type=image|inpaint|upscale`, `GET /api_keys/rate_limits`; docs for `/image/edit`, `/image/multi-edit`, `/image/generate`, `/image/upscale`, `/image/background-remove` and the image-editing guide; Runpod `GET /pods` (no secret fields kept); Hugging Face model API and cards for every repo named above.
