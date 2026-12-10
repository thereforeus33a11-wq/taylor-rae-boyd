---
license: other
license_name: qwen-research
license_link: LICENSE
base_model:
  - Qwen/Qwen-Image-2.1
  - Qwen/Qwen-Image-2.1-Turbo
base_model_relation: adapter
library_name: diffusers
pipeline_tag: image-to-image
tags:
  - text-to-image
  - image-to-image
  - multi-reference
  - qwen-image-2.1
  - qwen-image-2.1-turbo
  - lora
  - comfyui
  - anime
  - illustration
widget:
  - output:
      url: images/example-prompt.png
  - output:
      url: images/Fusal-T2I.png
  - output:
      url: images/Fusal-R2I.png
---

# Qwen Image 2.1 Anime FUSAL

[![Try in Spaces](https://img.shields.io/badge/%F0%9F%A4%97%20Try%20in%20Spaces-FUSAL%20Anime%20Playground-blue)](https://huggingface.co/spaces/MicksHF/Qwen-Image-2.1-Anime-Fusal-Playground)

> [!TIP]
> **Update — Original (Non-Turbo) V3 Released (`fusal-qwen-image-2.1-v3-exact-r80.safetensors`)!**
> - **Cardboard / rough paper texture fixed:** V3 eliminates the unintended toothy cardboard/sandpaper grain ("cardboard smudge") that previously leaked onto smooth skin and cel-shaded surfaces in V2 by locking late text-blind pixel-decoder `img_mlp` blocks and routing style adaptation through front/mid text-aware attention layers.
> - **Five controllable anime rendering styles:** V3 now supports **5 distinct style trigger phrases** — **Flat Cel**, **Clean Modern Cel**, **Polished Semi-Impasto**, **Heavy Painterly / Gouache**, and **Watercolor Wash & Ink Sketch** (see [Five style triggers in V3](#five-style-triggers-in-v3) below).
> - **Early V4 Preview available (`fusal-qwen-image-2.1-v4-preview-r80.safetensors` — In Testing):** An early **V4 Preview** built on V3 is now uploaded for testing. V4 focuses primarily on **pose reference image control** while preserving V3's 5-style quality; this checkpoint is still under testing and dedicated examples will be added soon.
> - **Standard (Non-Turbo) vs. Turbo notice:** **All showcase and comparison images in this README are generated with the Standard (Non-Turbo / Original) model (`Qwen/Qwen-Image-2.1`).** The **Turbo LoRA is an experimental preview only** and incurs **significant quality and capability loss** because step-distilled Turbo models struggle to learn nuanced art styles and domain knowledge. Use **Original R80 V3** for full style fidelity and control (see [Standard (Non-Turbo) vs. Turbo — why they differ](#standard-non-turbo-vs-turbo--why-they-differ)).

[![Original R80 V2 example — view prompt and inference parameters](images/example-prompt.png)](#example-prompt-and-inference-parameters)

[View this image’s prompt and inference parameters ↓](#example-prompt-and-inference-parameters)

### Please read before generating

> **Prompt format:** Please follow the structured [Prompt format](#prompt-format) and examples below rather than using only a free-form, chat-style instruction. Start with `fusal style.`, then organize your description under `[TASK: ...]`, `[Subject]`, `[Appearance]`, `[Pose]`, `[Composition]`, `[Environment]`, `[Lighting]`, and `[Style]` as appropriate. Natural-language descriptions belong inside these sections; omit sections that are not relevant.
>
> **LoRA strength: start at 0.7.** For either FUSAL adapter on its matching base model, start at **0.7** (also the public Playground default), then adjust within **0.7–1.0** according to the result. Increase toward **1.0** if you want a stronger effect (or crisp 5-style separation on V3). This is the **LoRA/model strength**, not CFG.
>
> **CFG / `true_cfg_scale`: 1.5–2.0 recommended (Original Non-Turbo Base).** Recommending `1.0` earlier can reduce prompt adherence; setting **`true_cfg_scale` (CFG) to 1.5–2.0** yields noticeably better instruction following, at the cost of roughly **2× slower generation speed**. Keep **`1.0`** only for the separate **Turbo** preview (or when prioritizing maximum speed).
>
> **Sampling steps:** Start with **25 steps** for the Original (non-Turbo) base + LoRA; this is also the public Playground default. In the author's testing, **20 steps** can already give good results for anime illustrations with simple layouts. For complex compositions or reference-heavy scenes, try **30–40** if needed and compare results. More steps are not a guarantee of better quality. **Turbo remains fixed at 8 steps** with its matching base and sampling schedule.

**Built with Qwen. For adults and research use only.**

This repository publishes **two separate FUSAL Anime LoRA families for two different base checkpoints**. Choose the adapter that matches your base model; they are not interchangeable.

| LoRA | Required base model | Status |
|---|---|---|
| **Original Base: Exact R80 V3 (Recommended)** | [`Qwen/Qwen-Image-2.1`](https://huggingface.co/Qwen/Qwen-Image-2.1) | **Latest primary Original-Base release — cardboard texture fixed + 5 style triggers** |
| **Original Base: V4 Preview R80 (Testing)** | [`Qwen/Qwen-Image-2.1`](https://huggingface.co/Qwen/Qwen-Image-2.1) | **In testing — adds pose reference image support on top of V3 (examples coming soon)** |
| Original Base: Exact R80 V2 (Legacy) | [`Qwen/Qwen-Image-2.1`](https://huggingface.co/Qwen/Qwen-Image-2.1) | Retained earlier Original-Base release for existing workflows |
| **Turbo E6 Preview R128** | [`Qwen/Qwen-Image-2.1-Turbo`](https://huggingface.co/Qwen/Qwen-Image-2.1-Turbo) | **Experimental preview only — significant style & knowledge loss vs. Original** |

**Do not load an original-Base LoRA on Turbo, and do not load the Turbo LoRA on the original Base. Do not stack V4 Preview, V3, V2, or Turbo together.** Use one adapter at a time on its matching base model.

The matching BF16 Heretic text encoder **is included**, because training cached prompt and reference embeddings with that encoder. **All showcase images, Base-vs-LoRA comparisons, and examples in this README were generated using the Standard (non-Turbo) Original Base model — never the Turbo preview.**


## Standard (Non-Turbo) vs. Turbo — why they differ

There has been some community discussion about how the **Standard (Original Non-Turbo)** LoRA compares against the **Turbo** LoRA:

1. **All images in this README come from the Standard (Non-Turbo) model (`Qwen/Qwen-Image-2.1`).** None of the showcase or comparison images on this page were generated with Turbo (existing showcase galleries below were rendered on Original R80 V2 prior to the V3 update, and the public Playground now defaults to **Original R80 V3**).
2. **Why Turbo LoRAs suffer heavy performance loss:** `Qwen/Qwen-Image-2.1-Turbo` is an aggressively step- and guidance-distilled 8-step model. Because its denoising trajectory is tightly compressed by distillation, **fine-tuning a LoRA on Turbo incurs a major loss in learning capacity — the model fails to absorb fine-grained rendering styles, clean surface textures, and deeper character/composition knowledge**.
3. **Preview status & roadmap note:** `fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors` is provided solely as a lightweight speed preview and cannot match the Standard model's visual quality or style fidelity. Earlier style-calibration experiments on the Turbo branch (such as `E6 + Style3000`) were shelved for this exact reason; instead, full 5-style calibration and surface de-graining were completed on the non-Turbo **Original R80 V3** release.
4. **Recommendation:** Always choose **Original R80 V3 (`fusal-qwen-image-2.1-v3-exact-r80.safetensors`)** on `Qwen/Qwen-Image-2.1` (20–30 steps) whenever style accuracy, porcelain-clean cel surfaces, controllable brushwork, and anatomical/reference fidelity matter.


## Original Base vs. FUSAL Anime LoRA

The comparisons below use the same prompts, seeds, and inference settings on the **Standard (Non-Turbo) Original Base**; only the LoRA strength changes from **0.0 (official Base)** to **1.0 (FUSAL Anime)**.

![Official Qwen Image 2.1 Base compared with FUSAL Anime LoRA — Original R80 V2](images/Fusal-Base-vs-LoRA.png)

**Comparison settings (all four pairs):** Standard (Non-Turbo) Original **R80 V2**, **2400 × 1792**, seed **1171135727**, **25 steps**, FUSAL LoRA strength **1.0**. The official Base column uses LoRA strength **0.0**; each pair shares the same prompt and all other listed settings.

**Full-resolution originals and original prompts:** the eight unmodified PNGs are in [`images/comparison-originals/`](https://huggingface.co/MicksHF/Qwen-Image-2.1-Anime-Fusal/tree/main/images/comparison-originals), and the four original prompt files are in [`prompts/comparison/`](https://huggingface.co/MicksHF/Qwen-Image-2.1-Anime-Fusal/tree/main/prompts/comparison).

| Sample | Base original (LoRA 0.0) | FUSAL original (LoRA 1.0) | Original prompt |
|---|---|---|---|
| 1 — Sofa | [`str0-exp1.png`](images/comparison-originals/str0-exp1.png) | [`str1-exp1.png`](images/comparison-originals/str1-exp1.png) | [`exp1.txt`](prompts/comparison/exp1.txt) |
| 2 — Blue-haired girl | [`str0-exp2.png`](images/comparison-originals/str0-exp2.png) | [`str1-exp2.png`](images/comparison-originals/str1-exp2.png) | [`exp2.txt`](prompts/comparison/exp2.txt) |
| 3 — Presents | [`str0-exp3.png`](images/comparison-originals/str0-exp3.png) | [`str1-exp3.png`](images/comparison-originals/str1-exp3.png) | [`exp3.txt`](prompts/comparison/exp3.txt) |
| 4 — Flying sleigh | [`str0-exp4.png`](images/comparison-originals/str0-exp4.png) | [`str1-exp4.png`](images/comparison-originals/str1-exp4.png) | [`exp4.txt`](prompts/comparison/exp4.txt) |

Machine-readable inference settings: [`prompts/comparison/parameters.json`](prompts/comparison/parameters.json).

These are controlled comparisons, not a claim of universal superiority: different prompts and visual styles may still favor the Base model.

[View more text-to-image and reference-to-image examples](#more-examples)

## What “FUSAL” means

**FUSAL** is a coined name for a fusion of the Base model's broad semantic and generative capabilities with human aesthetic curation. Its over 100,000 text-to-image and reference-conditioned training records were manually selected by me from a much larger candidate pool.

At this scale, the purpose is visual-domain adaptation rather than broad knowledge expansion. Many depicted concepts were already within the Base model's capabilities; FUSAL instead guides how those capabilities are expressed—toward a wider anime-style distribution, stronger composition, anatomy and character interaction, and fewer repetitive or generic AI-like visual traits.

The model received dedicated training for **nsfw anime image generation** and **reference-to-image generation from IP character design sheets**, including single-character, multi-reference, and multi-character scenes. 


## Download

| File | Rank | Size | Recommended use |
|---|---:|---:|---|
| [`fusal-qwen-image-2.1-v3-exact-r80.safetensors`](https://huggingface.co/MicksHF/Qwen-Image-2.1-Anime-Fusal/resolve/main/fusal-qwen-image-2.1-v3-exact-r80.safetensors?download=true) | 80 | ~400 MiB | **Recommended primary Original-Base V3 LoRA** (cardboard grain fixed + 5 style triggers) |
| [`fusal-qwen-image-2.1-v4-preview-r80.safetensors`](https://huggingface.co/MicksHF/Qwen-Image-2.1-Anime-Fusal/resolve/main/fusal-qwen-image-2.1-v4-preview-r80.safetensors?download=true) | 80 | ~400 MiB | **V4 Preview (In Testing)** — adds pose reference image support on top of V3; examples coming soon |
| [`fusal-qwen-image-2.1-v2-exact-r80.safetensors`](https://huggingface.co/MicksHF/Qwen-Image-2.1-Anime-Fusal/resolve/main/fusal-qwen-image-2.1-v2-exact-r80.safetensors?download=true) | 80 | ~400 MiB | Legacy Original-Base V2 LoRA (retained for backward compatibility) |
| [`fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors`](https://huggingface.co/MicksHF/Qwen-Image-2.1-Anime-Fusal/resolve/main/fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors?download=true) | 128 | ~640 MiB | **Turbo-only E6 preview; degraded style/knowledge fidelity vs. Original** |
| `text_encoders/qwen3-vl-8b-heretic-1.3.0_bf16.safetensors` | — | ~16.3 GiB | Matching frozen text encoder used to create the training embeddings |

The root-level LoRA files above are the recommended downloads. Identical copies under `loras/` remain available for compatibility with existing links and integrations. SHA-256 checksums are in [`SHA256SUMS`](SHA256SUMS).

All Original-Base **R80** adapters (`v4-preview`, `v3`, and `v2`) are Transformer-only, Diffusers-native alpha-less LoRAs stored as native BF16 factors. **V3 (`fusal-qwen-image-2.1-v3-exact-r80.safetensors`) is the current primary stable release** and directly supersedes V2, while **`v4-preview` (`fusal-qwen-image-2.1-v4-preview-r80.safetensors`) is an early test release focusing on pose reference image control** (do not stack V4 Preview, V3, and V2 together). Load on `Qwen/Qwen-Image-2.1` at strength **0.7–1.0** (start at **0.7**) and prepend `fusal style.` to your prompt. The separate **Turbo E6 R128** export contains per-module alpha scalars; see its loading notes below.

## Original-Base LoRA: recommended settings

- Base model: `Qwen/Qwen-Image-2.1` (Standard Non-Turbo)
- Adapter: `fusal-qwen-image-2.1-v3-exact-r80.safetensors`
- Steps: **25 by default**; try **20** for simple-layout anime illustrations, or **30–40** for complex compositions / reference-heavy scenes if needed
- CFG / `true_cfg_scale`: **1.5–2.0** recommended for better prompt and instruction following (note: roughly **2× slower** than `1.0`; in Diffusers pass `negative_prompt=" "` so true CFG is enabled)
- LoRA strength: **0.7–1.0** (start at **0.7**, or raise toward **0.85–1.0** for maximum 5-style separation)
- Text encoder: use the bundled BF16 Heretic encoder for the closest match to training
- VAE, processor, and tokenizer: use the official Base components
- Reference images: keep `<imageN>` order consistent with the prompt

The training stack used **official Qwen Image 2.1 processor/tokenizer files with the Heretic model weights**. Do not substitute tokenizer or processor files from the Heretic repository. The stock text encoder can still generate images, but it does not reproduce the conditioning distribution used during training.

The encoder is redistributed without weight modification from [`DreamFast/Qwen3-VL-8B-Heretic-1.3.0`](https://huggingface.co/DreamFast/Qwen3-VL-8B-Heretic-1.3.0), pinned at revision `28dc0129b4c7c16304bc2ed3697c9437ae8ac2f3`. See `text_encoders/ORIGIN.md` and `text_encoders/LICENSE-APACHE-2.0`.

> **Separate base checkpoints:** the Original-Base Exact R80 LoRAs (`v3` / `v2`) are not supported on Turbo. Use only the dedicated `fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors` on `Qwen/Qwen-Image-2.1-Turbo`. The Turbo preview has substantial style and knowledge limitations and is not a replacement for the Original-Base adapter.

## Diffusers: original-Base LoRA

Qwen Image 2.1 requires a recent Diffusers build:

```bash
pip install git+https://github.com/huggingface/diffusers.git
pip install "transformers>=5.17.0" accelerate peft safetensors
```

```python
import torch
from diffusers import QwenImage21Pipeline

pipe = QwenImage21Pipeline.from_pretrained(
    "Qwen/Qwen-Image-2.1",
    dtype=torch.bfloat16,
).to("cuda")

weight_name = "fusal-qwen-image-2.1-v3-exact-r80.safetensors"

pipe.load_lora_weights(
    "MicksHF/Qwen-Image-2.1-Anime-Fusal",
    weight_name=weight_name,
    adapter_name="fusal_anime",
)
pipe.set_adapters(["fusal_anime"], adapter_weights=[0.7])

image = pipe(
    prompt="fusal style.\n[TASK: TEXT_TO_IMAGE]\n[Subject] Luminous clean cel-shaded anime illustration; ...",
    negative_prompt=" ",
    width=1024,
    height=1024,
    num_inference_steps=25,
    true_cfg_scale=1.5,  # 1.5–2.0 recommended for better instruction following (~2x slower than 1.0)
    generator=torch.Generator("cpu").manual_seed(20261010),
).images[0]
image.save("fusal-anime.png")
```

## Turbo E6 preview — preview status & limitations

**The Turbo LoRA is strictly an experimental preview, not a final or full-fidelity release.** Because `Qwen/Qwen-Image-2.1-Turbo` is distilled down to 8 steps, LoRA training on it incurs **heavy style-learning and knowledge degradation** compared to the Standard (Non-Turbo) Base model. None of the showcase images in this README use Turbo; expect noticeably flatter style range and reduced concept accuracy when running Turbo.

- File: [`fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors`](fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors)
- **Required base:** `Qwen/Qwen-Image-2.1-Turbo`, not `Qwen/Qwen-Image-2.1`.
- **8 steps, CFG / true CFG 1.0**, LoRA strength **0.7–1.0** (start at **0.7**), prompt prefix `fusal style.`.
- Use the official Turbo sampling schedule. Use the matching BF16 Heretic text encoder for training-matched conditioning, with official Turbo processor/tokenizer and stock VAE.
- Rank / alpha **128 / 128**, 224 Transformer LoRA modules. The training-only helper is **not** part of this inference adapter and must remain disabled.
- Activate this adapter alone: do not add an original-Base FUSAL LoRA, another E6 adapter, or the training helper.
- This is the original **Turbo E6** preview checkpoint (later Turbo style experiments such as `E6 + Style3000` were shelved due to Turbo distillation bottlenecks, and 5-style calibration was instead released as **Original R80 V3**).

The BF16 file preserves its original weights and alpha metadata. Its SHA-256 is:

```text
7f915e874a44d8ca7650b660d38216ba1b2c4ded881dd17582811b6b3e619e48
```

For Diffusers, construct a separate `QwenImage21Pipeline` from `Qwen/Qwen-Image-2.1-Turbo`. Load the Turbo adapter as follows. Its 224 explicit alpha scalars are all 128; removing only those scalars lets PEFT use its equivalent alpha = rank scaling without changing any A/B weights.

```python
from huggingface_hub import hf_hub_download
from safetensors.torch import load_file

# pipe must use Qwen/Qwen-Image-2.1-Turbo, not the original Base.
path = hf_hub_download(
    "MicksHF/Qwen-Image-2.1-Anime-Fusal",
    "fusal-qwen-image-2.1-turbo-e6-preview-r128.safetensors",
)
state = load_file(path, device="cpu")
alpha_keys = [key for key in state if key.endswith(".alpha")]
assert len(alpha_keys) == 224
for key in alpha_keys:
    assert float(state.pop(key)) == 128.0

pipe.load_lora_weights(state, adapter_name="fusal_turbo_e6")
pipe.set_adapters(["fusal_turbo_e6"], adapter_weights=[0.7])
# Generate with num_inference_steps=8 and true_cfg_scale=1.0.
```

For ComfyUI, select the **Turbo** diffusion model and **E6 Preview R128** LoRA, use the official Turbo 8-step sampling workflow and CFG 1.0, and keep the training helper off. Do not reuse the original-Base workflow (25 steps by default) unchanged.

## ComfyUI: original-Base LoRA

Current ComfyUI has native Qwen Image 2.1 support and directly recognizes the LoRAs' Diffusers `transformer.*.lora_A.weight` / `lora_B.weight` keys, including the Qwen Image 2.1 fused MLP mapping.

1. Use an up-to-date ComfyUI checkout.
2. Put `fusal-qwen-image-2.1-v3-exact-r80.safetensors` under `ComfyUI/models/loras/`.
3. Load the official Qwen Image 2.1 diffusion model and VAE. Put the bundled Heretic file under `ComfyUI/models/text_encoders/` and load it with `CLIPLoader`, type `qwen_image`.
4. Add **Load LoRA (Model Only)** between the diffusion-model loader and sampler.
5. Select `fusal-qwen-image-2.1-v3-exact-r80.safetensors` and set `strength_model` to `0.7–1.0` (start at `0.7`, then adjust toward `1.0` for stronger style separation).
6. Start with **25 sampling steps** and CFG **1.5–2.0** (improves prompt and instruction following compared to `1.0`, at roughly **2× slower** generation speed). For simple-layout anime illustrations, **20 steps** is a useful faster option; try **30–40** for more complex scenes only if needed.

The LoRA does not modify the text encoder, so the model-only loader is preferred. Detailed provenance and checksums are in [`loras/README.md`](loras/README.md).

## Prompt format

Please use this structured format instead of only a free-form, chat-style instruction. Write natural-language descriptions within the sections and keep the `fusal style.` prefix. Sections may be omitted when irrelevant.

### Five style triggers in V3

**Original R80 V3** was calibrated on 3,119 curated artworks re-annotated into **five distinct rendering categories** using a dual-anchor structure:
1. Prepend a short **style trigger phrase** at the start of `[Subject]` (`[Subject] <Style Trigger>; <subject description>`).
2. Describe matching linework, shadow-edge behavior, and surface finish inside `[Style]` at the end of the prompt.

| Rendering style | Recommended `[Subject]` style trigger phrase | Matching `[Style]` cues |
|---|---|---|
| **1. Pure Flat Cel** (`cel_flat`) | `Crisp flat cel-shaded anime illustration;` *(or `Vibrant` / `Graphic flat cel-shaded anime illustration;`)* | Bold continuous outlines, solid unblended color fills, sharply stepped hard-edged shadows, smooth textureless digital surface. |
| **2. Clean Modern Cel** (`cel_clean`) | `Luminous clean cel-shaded anime illustration;` *(or `Glossy` / `Smooth clean cel-shaded anime illustration;`)* | Crisp dark and colored linework, clear cel shadow boundaries paired with smooth airbrush gradients, luminous rim highlights, brushstroke-free digital finish. |
| **3. Polished Semi-Impasto** (`semi_impasto`) | `Luminous semi-impasto anime illustration;` *(or `Polished semi-impasto anime illustration;`)* | Fine delicate linework on focal contours softening into continuous 3D volumetric tonal sculpting, smooth polished digital paint, soft shadow transitions. |
| **4. Heavy Painterly / Gouache** (`heavy_painterly`) | `Sunlit painterly gouache anime illustration;` *(or `Moody` / `Textured painterly gouache anime illustration;`)* | Contours dissolving into expressive color masses, clearly visible directional opaque brushstrokes, gouache/impasto patches, sculpted chiaroscuro Planes. |
| **5. Watercolor Wash & Sketch** (`wash_sketch`) | `Delicate ink-and-wash anime illustration;` *(or `Delicate watercolor wash anime illustration;`)* | Organic hand-drawn ink/pencil linework with varied stroke weight, translucent watercolor washes, softly diffused edges, airy negative space. |

> **Tip for ultra-clean skin/cel surfaces:** Avoid writing words like `paper grain` or `rough canvas` unless you specifically want Style 5 (`wash_sketch`) or textured gouache. In V3, Clean Cel and Flat Cel prompts render smooth, grain-free surfaces out of the box.

### Example prompt and inference parameters

The hero example at the top of this model card was generated on the Standard (Non-Turbo) Original Base with the following prompt and settings.

| Parameter | Value |
|---|---|
| Model / LoRA | Standard Non-Turbo (`Qwen/Qwen-Image-2.1`) + Original R80 V2 (`fusal-qwen-image-2.1-v2-exact-r80.safetensors`; drop-in compatible with V3) |
| Resolution | 2400 × 1792 |
| Seed | `1171135727` |
| Steps | 25 |
| LoRA strength | 1.0 |

```text
fusal style.
[TASK: TEXT_TO_IMAGE]

[Subject] One young woman lounging back on a dark gray couch, viewed from a floor-level low angle.

[Appearance] Purplish-brown hair in twin buns with long ribbons and one yellow-green butterfly clip on the right. Blue eyes. She wears a sleeveless black high-slit cheongsam (no chest cutout) with gold embroidery on the collar and hanging inner hem, an oversized tan pinstripe blazer draped loosely over both elbows off her shoulders, black elbow-length gloves with a silver bracelet on her left wrist, and sheer black thigh-high stockings with a garter strap visible on her hip.

[Pose] Slouching back deeply into the couch. Her legs are asymmetrically extended into the bottom foreground: one leg stretches straight diagonally to the bottom-left corner with toes touching the floor, while the other leg extends forward underneath with the stockinged sole facing directly into the bottom-center camera lens in extreme foreshortening. Her right arm extends along the couch backrest, and her gloved left hand rests flat on the right armrest.

[Expression] Half-closed eyes, soft blush, and a faint, smug, relaxed smile, looking down at the viewer from above.

[Composition] Full body shot, extreme low-angle floor-level perspective, wide horizontal framing. Prominent foreshortened foot in the bottom-center foreground, framed by a pedestal table on the left and oversized high heels in the bottom-right foreground.

[Environment] Warm, dimly lit room with vertical wood paneling. Two floor lamps with glowing trapezoidal lampshades are fully visible flanking the couch. A dark round single-pedestal table on the left holds two empty stemmed wine glasses and two wine bottles labeled "ARGENTO". A pair of glossy black Mary Jane high heels sits in the bottom-right foreground.

[Lighting] Rich warm golden-brown ambient lighting, soft overhead glow, and bright warm illumination radiating from the two lampshades. Floating golden dust particles fill the air.

[Style] Anime-style illustration; painterly soft shading, rich warm color palette, detailed sheer fabric and stocking rendering, and atmospheric cinematic lighting.
```

For adult content, declare the content class near the beginning:

```text
[Content] R18; fictional adult character(s); consensual adult scene.
```

For reference generation, describe what each ordered image contributes:

```text
[TASK: REFERENCE_TO_IMAGE]
[Reference guidance] Preserve the recognizable identity and defining visual features of the character in <image1>. Use <image2> for the second character. Follow the target scene description below for clothing, pose, interaction, framing, environment, lighting, and rendering.
```

### Prompting skill (optional)

A `fusal-prompt` skill ships in this repo at [`skills/fusal-prompt/SKILL.md`](skills/fusal-prompt/SKILL.md). It covers both ways of driving these adapters: writing a full structured prompt, and editing a supplied image with plain instructions.

| Part | Covers |
|---|---|
| Part I: structured blocks | `[TASK: TEXT_TO_IMAGE]`, `IDENTITY_STRICT`, `IDENTITY_VARIATION`; SFW and R18 variants; FULL / MEDIUM / STYLE_ONLY tiers; exact block names and per-tier length bands measured on the training set |
| Part II: instruction editing | removing clothing to a clean base, dressing a base without old-clothing ghosting, repose with the face and outfit held, localised proportion fixes, multi-reference style unification; the aspect-ratio padding rule and the `0.65–0.70` strength range these rely on |

Two things the skill settles that are easy to get wrong:

- `fusal style.` is the **trigger phrase** for the FUSAL anime style. Include it in your prompt to activate the learned style.
- Structured `[TASK: IDENTITY_*]` prompts draw the whole frame again, so they are the wrong tool for editing one region of an existing image while keeping its geometry. Use the Part II instruction form at strength `0.65–0.70` for that.

To install the skill, ask your agent to install `fusal-prompt` from this repository: [`skills/fusal-prompt/SKILL.md`](skills/fusal-prompt/SKILL.md).

## Training outline

1. Broad-domain anime pretraining on roughly **100,000** image records.
2. Boutique training on approximately **8,000** manually selected and aesthetically annotated images.
3. A high-resolution stage for native high-resolution output and structural stability.
4. Reference-conditioned character-design-sheet training, followed by multi-character and multi-reference training.
5. **V3 5-style calibration & pixel-decoder surface fix** on **3,119** elite curated SFW + NSFW illustrations across 5 orthogonal rendering categories.

The Original-Base R80 releases carry the style and high-resolution work of the earlier stages inside a single rank-80 file. The separate reference/I2I and multi-character adapters are not included. The Heretic text encoder and VAE were frozen; prompt and reference conditioning was cached from the Heretic encoder during training.

## Rank-80 v4 preview, v3 & v2 lineage

### Rank-80 v4 preview (In Testing)

**`fusal-qwen-image-2.1-v4-preview-r80.safetensors`** (BF16, ~400 MiB, SHA-256 `3af45756f84862fccaba595889c6d62cf44eea0117d81816f5302a43955ef217`) is an early preview currently in testing on `Qwen/Qwen-Image-2.1`. Continuing directly from V3 while keeping late attention and all `img_mlp` blocks locked, V4 focuses primarily on **pose reference image control** (supporting 3D pose references alongside single/multi-character references) without degrading V3's 5-style fidelity. Dedicated pose-reference examples and prompt templates are still being prepared and will be added soon. Format matches V3 (`transformer.*.lora_A.weight` / `lora_B.weight`, alpha-less BF16, rank/alpha 80/80, 224 modules, 448 tensors; see `loras/fusal-qwen-image-2.1-v4-preview-r80-audit.json`).

### Rank-80 v3 (Current Primary Release)

The recommended Original-Base adapter is **`fusal-qwen-image-2.1-v3-exact-r80.safetensors`** (BF16, ~400 MiB, SHA-256 `f5de464f68c4498b9766753d78c9b9492fddd30a1cef3a59fd2ed1545f5aff31`).

Micro-ablation of V2 and intermediate style checkpoints revealed that unconditional `img_mlp` blocks in the late DiT layers (`blocks 22..31`, especially `28..31`) act as text-blind pixel decoders that stamp rough cardboard/paper grain across every image regardless of prompt. V3 resolves this structurally:
- Initialized from Helper-stabilized 5-style calibration (`E1..E3`) with `blocks 28..31` zeroed, `blocks 22..27 img_mlp` zeroed, and `blocks 22..27 attn` damped (`0.50` / `0.30`).
- Trained for **3 additional full natural epochs (`E4..E6`, 1,167 optimizer updates, 9,336 exposures)** on 3,119 non-heldout curated artworks across all 5 rendering styles, keeping `blocks 18..31 img_mlp` and `blocks 28..31` strictly frozen (`0.0000` tail MLP leakage) while driving style differentiation through front/mid attention layers (`blocks 0..21` + quasi-frozen `22..27 attn`).
- Format: Diffusers-native alpha-less (`transformer.*.lora_A.weight` / `lora_B.weight`), rank/alpha **80 / 80**, 224 modules, 448 BF16 tensors (`loras/fusal-qwen-image-2.1-v3-exact-r80-audit.json`).

### Rank-80 v2 (Retained Legacy Release)

The earlier Original-Base adapter `fusal-qwen-image-2.1-v2-exact-r80.safetensors` (BF16, ~400 MiB, SHA-256 `4f73da215cf1d18d99882548302b658002600c09b69e992f9fd8199ab8816337`) remains available in the repository for reproducibility. It continued from the rank-80 hires stage at step 2500 for two epochs on the curated v32 set (24,448 exposures, 3,056 updates). Audit details are in `loras/fusal-qwen-image-2.1-v2-exact-r80-audit.json`. Do not stack V2 and V3 together.

## Risks, data provenance, and responsibility

This is a personally trained research model shared as model weights for individual use. Training data was collected from multiple image-board sources. Copyright in original illustrations, character designs, and associated intellectual property remains with the respective owners and rightsholders. This release grants no rights to third-party artwork, characters, trademarks, or datasets.

Approximately **30% of the training images are NSFW**. Most content identified as illegal or presenting serious legal risk was manually filtered, but review cannot guarantee that every problematic example was detected. Outputs are stochastic. Do not use the model to depict minors, real persons without authorization, or illegal content. You are responsible for prompts, outputs, publication, distribution, and compliance with local law and platform policy.

## License

The LoRA weights are derivatives of Qwen Image 2.1 and are governed by the included **Qwen RESEARCH LICENSE AGREEMENT**. They are for non-commercial research/evaluation use unless separate commercial authorization is obtained from Qwen. See `LICENSE` and `NOTICE`.

The bundled Heretic text encoder retains its source Apache 2.0 license and attribution under `text_encoders/`. Bundling it does not change the license governing the LoRA weights.

Qwen is licensed under the Qwen RESEARCH LICENSE AGREEMENT, Copyright (c) 2026 Hangzhou Tongyi Laboratory Technology Co., Ltd. All Rights Reserved.

## More Examples

*(All examples below were generated with the Standard Non-Turbo `Qwen/Qwen-Image-2.1` + Original R80 adapter, not the Turbo preview.)*

### Text to image

![FUSAL text-to-image examples](images/Fusal-T2I.png)

### Reference to image

![FUSAL reference-to-image examples](images/Fusal-R2I.png)
