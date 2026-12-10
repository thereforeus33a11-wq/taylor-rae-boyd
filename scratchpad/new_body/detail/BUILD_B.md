# Candidate B: model-first detail pass on T5 (10 Dec)

## Files
- `cand_B.png`: 1936x2903, the same size as T5. RGB PNG with no metadata: only the IHDR, IDAT and IEND chunks.
- `cand_B_crops.jpg`: T5 next to cand_B for the face, the shoulder/arm, the abdomen and both hands, each labelled. It has no reference pixels in it.
- `B/code/register.py`: lines the model outputs up with T5. `B/code/build.py`: the composite and the code passes. `B/code/verify.py`: the measurements. `B/code/crops.py`: the sheet.
- `B/raw_*.png`: the three raw model results. `B/work/`: the registered results, the masks, check crops, `verify.json` and `build_stats.json`.

## Method
1. **Model edit.** I ran one edit of T5 on each of three models at 2K, with T5 as the only input image and the same prompt (`B/prompt_B.txt`). The prompt is built from the whole SPEC: smooth matte pale skin with warm peach shadows, terracotta freckles on the face, neck, upper arms and hands, a subtle pink-coral flush, fine warm line work, and a soft, lightly defined belly with a centre groove, navel depth and gentle hip lines, with no six-pack. It says "adult man" with no age number, and tells the model to keep everything else exactly as it is.
   - seedream-v5-5-edit (returned 1664x2496): the best. Its geometry matches T5 exactly (offset under 0.3 px, scale 1.000), and it gave warm, softened arm shading, an elbow crease, flush on the elbows and knuckles, and freckles near the elbows. Its problems: it changed the face (the mouth and expression), raised the tee hem, removed the navel ring, and added a six-pack higher up where the tee used to be.
   - qwen-image-3-pro-edit: it changed the ring into a barbell, put freckles on the belly, made the flush heavy and changed the eyes. Its arms were flatter.
   - grok-imagine-image-2-0-edit: it redrew the face, the outline (now white) and the belly, and dropped the ring and the tattoos.
   - None of the three came back blurred or refused. I did not reword the prompt.
2. **Base: seedream, lined up to T5** with SIFT plus RANSAC (a similarity transform).
3. **Body skin only.** The model's pixels are used only inside T5's body-skin mask below the choker: the neck under the choker, the sternum notch, both arms, both hands and the belly strip. Everything else is T5's own pixels: the head, eyes, hair, choker, cuffs, nails, tee, belt, jeans, boots, background and the grey outline.
4. **Keeping his base value.** Per region (neck, each arm, each hand, belly) I shifted the model's skin in Lab toward T5's lit skin: all of the L* difference (+1 to +6) and 60% of the a*/b* difference. That keeps his pale base, and the shadows stay warmer than T5's.
5. **Calming the model's extras:**
   - the round flush blotches on the backs of the hands are cut to about 20-30%;
   - the wet-looking sheen streaks on the belly are cut to 20%;
   - the scratchy collarbone and tendon strokes on the neck are cut to about 50%.
6. **Belly (SPEC section 5):**
   - I inpainted away the model's own navel and tattoos;
   - painted a warm shadow band under the tee hem, a short linea-alba groove, a warm halo around the navel and the overhang shadow of its upper lip, a faint crescent highlight on the lower belly, and a pale cool rim (#e6eef2, 30%) on the lit right flank;
   - the iliac/V lines are the model's own, which already sat in the right place, so I did not draw extra ones;
   - T5's navel ring and both hip tattoos are pasted back as solid T5 shapes. The new skin eases into T5's skin over about 6 px around them, and the ring's drop shadow (3 px down) and the contact shadow under its top ball are painted on skin only, never on the metal.
7. **Face, in code on T5's pixels.** The model's face was rejected because it changed his expression.
   - 56 freckles of 2.5-8 px (most 3-5 px) in #f0a08c, #de877d and #bd6763, in a band across the nose bridge and both upper cheeks. They start about a quarter of an eye height below the lower lash line, get smaller and lighter toward the edges, and sit under the hair strands (painted on skin pixels only). There is a clear ring around the nostril stud and the brow stud.
   - Soft flush ovals in #f08a80 at 18-24%: cheeks, nose bridge, nose tip, ear rim and lobe.
8. **Body freckles in code**, light ones: 5 on the sides of the neck, 3 at the sternum notch, up to 9 on each upper arm below the sleeve hem (fading downward), and 2 on the back of each hand. Faint body flush at the lower-belly fold, the hip points and around the navel. These add to the model's elbow and forearm freckles.
9. **Line evening:**
   - thin dark line cores on the body are re-inked toward the head's ink, #4e2725;
   - their soft tails are trimmed with a smoothstep alpha, so the lines get crisper without eroding them;
   - contour lines are at full strength, interior lines at about 80% and neck strokes at about 45%.
10. **Eyes:** T5's pixels, and verified identical.

## Measurements (`B/work/verify.json`)
- **Head (y < 541):** away from the painted freckles and flush, the mean absolute difference to T5 is **0.000**, with **0** pixels changed. Over the whole head, painted areas included, it is 0.033. The painted face area is 6,495 px.
- **Eye regions:** the maximum difference to T5 is **0** (exact).
- **Outside body skin and head:** the mean difference is 0.0015, with 398 px changed (the anti-aliased edges of the re-inked contours and the ring/tattoo hand-over). The tee, belt, jeans, boots and outline are T5.
- **Proportions:** **7.997 heads**, unchanged. The lowest figure row is 2851 in both. Hip width (widest row in the hip band, y 1436) is 718 px in T5 and 718 px in cand_B. Thigh width at y 1600 is 674 / 674, and at y 1750 it is 578 / 578. The figure silhouette differs from T5 in 56 px.
- **Line weights**, half-max width (cores with L < 140):
  - the head's lower face is 3.0 px median and 3.0 px at p75;
  - the body in T5 is 3.0 median and 3.47 at p75;
  - the body in cand_B is 3.0 median and 3.47 at p75.
  The weights were already close; the pass trims soft tails (the count of faint line pixels drops 2659 to 2359) and warms the line colour. It does not reduce the measured core width any further.
- **Body skin:**
  - base #f4d6c9 in T5 and #f4d8cc in cand_B (the value is kept);
  - p15 shadow #cd988e in T5 and #d19d90 in cand_B (lighter and warmer, less mauve).

## Spend
- seedream-v5-5-edit 2K $0.051, qwen-image-3-pro-edit 2K $0.09, grok-imagine-image-2-0-edit 2K $0.10. **That is $0.241 for this job**, all logged in `detail/spend.jsonl` and in the tool's ledger.
- Balance: $29.86 at the start of the job and **$29.495** at my final status check. That reading also includes the candidate A job's calls, which ran in parallel and are in the same ledger. It is well above the $25 floor.

## Known flaws
- **The navel itself barely shows.** T5's ring covers it (top ball above it, hoop ball over it), so the deepened navel reads mainly as the warm halo and the shadow between the balls. Only one model kept a ring at all, and none kept T5's exact ring, so the navel could not be re-posed.
- **Faint pale rims at 4-5x.** Around the ring and the hip tattoos there is a faint pale rim where T5's own anti-aliased skin fringe meets the slightly warmer new skin. It is invisible at 1x. The left tattoo's tip next to the belt has a few grey fringe pixels.
- **Model-dependent detail.** The hand and arm shading, the elbow and knuckle flush and the arm freckles are seedream's rendering, kept within the masks. There is a soft flush disc left on the back of each hand, and that disc is not on a knuckle.
- **Face freckles are code-painted** round dots (anime-clean). They are tidy rather than hand-drawn, slightly denser on his left cheek (image-right), and the nose bridge is mostly hidden by his hair strand.
- **No code-drawn V lines and no rim light on the arm.** The model's hip lines are used, and the pale rim is on the belly flank only.
- **Line weights:** the head and body were already within about 0.5 px at half-max. The remaining p75 difference (3.47 vs 3.0) is not closed.
