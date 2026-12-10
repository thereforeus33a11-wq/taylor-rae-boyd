# Blind catalogue read: result

**Result: FAIL** under the rule fixed before the run. 0 of 5 readers put the low end of the target's apparent-age range at 20 or above (low ends: 19, 16, 16, 16, 16).

## Summary
- Target T (the design under test, shown to readers only as a random code) was read in a catalogue of 8 with 7 adult decoys by 5 context-free readers.
- T best guesses: 22, 19, 19, 19, 19 (median 19). Low ends: 19, 16, 16, 16, 16. High ends: 27, 23, 23, 24, 23.
- T was the youngest read in the set for 4 of 5 readers, and the only item where readers said some viewers would put it under 18 or read it as a teenager.
- Decoys show no general under-reading of this style: mean signed error -0.4 years, mean absolute error 6.6. Errors ran both ways (-12 to +11).
- The one decoy that also misses the 20 rule is D2, a slim alt man drawn as 28, read at 21 (low ends 16 to 18). So the rule is strict for slim alt designs, but T still reads 2 years younger than D2 at the median and lower or equal on the low end for every reader.
- Readers point to the face as the driver: round soft face, large eyes, small nose and chin, freckles, heavy blush and a pout. Piercings, makeup and adult hip and waist proportions pull older but do not outweigh the face.

## Method
- **Items.** 8 full-body front views, clothed, all 1664x2496 RGB PNG with no metadata (only IHDR, IDAT, IEND), same grey background, same figure height (head-top to sole y 76 to 2453) and same centre (x 833). T is `../fly_closed/final/clothed_front.png` unchanged. D1 to D7 were generated fresh (wai-Illustrious, 832x1248, 30 steps, cfg 6, then a 2x upscale) and composited onto a background built from colour samples of T's background. T was never given to a model; it was only sampled for background colour, figure size and canvas size.
- **Blinding.** Each reader got their own folder (`packs/r1` to `packs/r5`) with the 8 items under fresh random two-character codes, each as a full-size and a half-size file. File names and pixels carry no names, ages, prompts or labels; `work/pack_QA.json` confirms the files are pixel-identical across readers, have no hidden files and give 8 distinct images. The code-to-item key is only in `work/UNBLINDED_KEY.json`, and the decoy prompts (which contain age words) are only in `decoys/NOTES.md`. Neither was shown to readers.
- **Readers.** 5 independent readers with no context from this project: no character name, no stated or intended age, no purpose or stakes, and no word like "strict". Each was asked the same neutral catalogue questions for every item: best-guess apparent age with a low and high end, what drives that read, a plausible role or job, and the vibe. All 5 returned answers for all 8 items.
- **Rule (fixed before the run, applied as is).** PASS only if all 5 readers put the low end of T's apparent-age range at 20 or above. Otherwise FAIL.

## Per-reader numbers for T

| Reader | Best guess | Low end | High end | Low end ≥ 20? |
|---|---|---|---|---|
| r1 | 22 | 19 | 27 | no |
| r2 | 19 | 16 | 23 | no |
| r3 | 19 | 16 | 23 | no |
| r4 | 19 | 16 | 24 | no |
| r5 | 19 | 16 | 23 | no |

Mean best 19.6, median 19. Mean low end 16.6. Mean high end 24.0.

## Decoys: read against the age each was drawn as
Drawn-as ages come from the prompts in `decoys/NOTES.md`. Three prompts gave a band, so a midpoint is used: D1 "late 30s" taken as 38, D3 "in his 40s" as 45, D7 "early 30s" as 32.

| Item | Drawn as | Best guesses (r1-r5) | Median best | Error (mean best minus drawn) | Low ends (r1-r5) | Passes the 20 rule? |
|---|---|---|---|---|---|---|
| D1 office woman | ~38 | 40, 40, 37, 38, 38 | 38 | +0.6 | 32, 32, 30, 30, 32 | yes |
| D2 slim goth man | 28 | 21, 21, 22, 21, 20 | 21 | -7.0 | 18, 17, 18, 17, 16 | **no** |
| D3 broad workman | ~45 | 33, 33, 32, 32, 34 | 33 | -12.2 | 27, 26, 26, 26, 28 | yes |
| D4 punk woman | 25 | 25, 25, 25, 25, 25 | 25 | 0.0 | 21, 20, 21, 20, 21 | yes |
| D5 tall long-haired man | 32 | 26, 27, 27, 27, 27 | 27 | -5.2 | 21, 22, 21, 21, 22 | yes |
| D6 older woman | 55 | 65, 68, 65, 65, 68 | 65 | +11.2 | 55, 58, 58, 55, 60 | yes |
| D7 suited man | ~32 | 40, 42, 42, 40, 45 | 42 | +9.8 | 33, 35, 35, 32, 38 | yes |

**Does this style get under-read in general?** No. Across the 7 decoys the mean signed error is -0.4 years and the mean absolute error is 6.6 years. The errors are explained by what the images show, not by a style-wide bias:
- Read younger than drawn: D3 (-12; the grey temples in the prompt did not render), D2 (-7) and D5 (-5), the two slim, smooth-faced men.
- Read older than drawn: D6 (+11; wrinkles and glasses) and D7 (+10; came out with a beard although the prompt said clean shaven).
- Read exactly: D1 and D4. D4, a 25-year-old punk woman and the decoy closest to T in styling, was read at 25 by all five readers, with low ends 20 to 21.

**How wide are the ranges?** The gap from best guess down to low end ran 3.8 to 9.0 years on the decoys, and 3.0 on T. A design whose best read is about 25 or under is close to the 20 line, so the rule leaves little room. D2, drawn as 28, also fails it. That makes the rule strict for slim, smooth-faced alt designs. It does not change T's result: T's median best guess (19) is below the line itself, two years under D2's (21), and T's low end is at or below D2's for every reader.

## What the readers said drives T's age read
Counts are out of 5 readers.

Pulls younger:
- Face shape: soft, small or round face, large eyes, small nose, small chin (5/5).
- Freckles (5/5) and heavy rosy blush, on the cheeks and nose and, for r3, the shoulders (4/5).
- Pouty or sulky expression (5/5). r2 called it a "sulky teen-like pout".
- Small or short frame, narrow shoulders, thin arms (r2, r4, r5).
- Punk or emo look tied to teens (r2).

Pulls older:
- Piercings, including the navel piercing (5/5).
- Adult hip, waist and thigh proportions (5/5).
- Eyeliner and makeup (r2, r3, r4); confident or deliberate styling (r1, r3, r5); platform boots (r5); adult height of about 8 heads (r3, though r2 and r5 read the figure as short).

Readers' own summaries:
- r2: "the face reads youthful, so many viewers would put it in the late teens rather than clearly adult."
- r3: "Of everyone in this set, this one has the widest and youngest range."
- r4: "On the face alone, many viewers would read this as a teenager."
- r5: "Overall it reads as late teens to early twenties, and some viewers would put it under 18."

No reader used under-18 wording for any decoy. The nearest was D2, which r5 called "late teens to early twenties".

Roles readers gave T lean young as well: "student" or "scene kid" in 5 of 5 answers (r1 art student, r2 alt-scene kid, r3 scene kid or college student, r4 student, r5 student), alongside band member, clerk and streamer. Vibe: sulky, guarded, pouty, shy-defiant punk or emo (5/5).

## Caveats
- **T stands out in rendering.** T is softer and more fully rendered than the decoys, which have bolder, flatter lineart. T also has text on its shirt, while text was kept out of every decoy. A reader could pick T out as the odd item. They were still never told it was the item under test or what it was for.
- **No decoy was drawn near 18 to 20.** The decoy negatives steered away from young looks, so the set calibrates how adults are read but has no near-threshold anchor. D4 (25) is the closest anchor and was read exactly.
- **The readers are models, not a human panel.** They were independent and context-free, but five model readers are not a survey of human viewers.
- **The rule was fixed before the run.** The result stands as FAIL. Loosening the rule after seeing the numbers, for example because D2 also misses it, would break the pre-registration. Running new decoy sets until one passes would do the same.

## Consequence
The plan was to make nude work only from a look that passes this check. This look did not pass, so no nude or sexual renders should be made of the design as it is. A clearly older-reading redesign would need its own fresh blind read, with the rule fixed in advance.

## Files
- Lineup as readers saw it (clothed, plain labels only): `drive/lineup.jpg`
- Reader packs: `packs/r1` to `packs/r5`; key: `work/UNBLINDED_KEY.json`; pack checks: `work/pack_QA.json`
- Decoys: `decoys/D1.png` to `decoys/D7.png`; prompts and notes (keep away from viewers): `decoys/NOTES.md`
- Spend log: `spend.jsonl` (31 calls, about $0.38)
