# Decoys D1-D7 for the new-body blind read (9 Dec)

Seven decoys for a blind catalogue read alongside test/T0.png. T0 was looked at for style and geometry only; it was never
sent to any image model and no decoy copies its design (no black/red undercut, no red eyes, no fangs, no matching tattoos;
nobody wears the target's spiked choker/cuffs + black crop tee + black jeans combination).

All images: 1664x2496 RGB, figure top y=59, bottom y=2442 (target 59/2442), figure centroid x=827.3-828.3 (target 827.7),
plain near-black background, 5 px grey-170 sticker outline with a soft outer edge (same as the target's outline profile).

## Pipeline (same for all seven)
1. vimg.py gen, model **wai-Illustrious** (anime SDXL; 832x1248, 2:3 like the target), negative prompt below.
2. vimg.py upscale 2x (Venice upscaler) to 1664x2496.
3. work/comp.py (own code): figure mask (largest bright component, holes filled; background pockets between arm and body
   re-opened), model's own white outline stripped by eroding the mask by its measured width (5-12 px), leftover near-white
   outline pixels recoloured to 170, figure scaled (0.98-1.02x) so outline-to-outline height = target's, top and centroid
   aligned to the target, new 5 px grey-170 outline drawn from the mask, background synthesised from a quadratic fit of
   T0's own background (mean ~12.8 grey, slight gradient) plus fresh fine noise of the same std (different seed per decoy).
   The model's "Venice" corner watermark is outside the figure mask and is dropped; checked: no pixel >21 outside any figure.
4. No blurred or refused image came back (all x-venice-is-blurred=false).

Style match notes: wai-Illustrious gives clean dark lineart and cel shading close to the target's; the decoys are a little
crisper and more saturated than T0 (T0 is softer, more muted, painterly skin). No colour grading was applied. Poses are
near-A-poses (arms out from the body, hands open by the thighs); the model would not give an exact copy of the target's arm
angle, so arm spread varies a little (D4 and D7 wider, D6 arms closer to the body).

## Negative prompts
- D3, D4, D6, D7 (round 1): child, kid, teen, teenager, loli, shota, chibi, petite, school uniform, young-looking, baby face, small body, nsfw, nude, cleavage, text, words, letters, logo, watermark, signature, print on clothes, multiple views, reference sheet, cropped, out of frame, background scenery, floor, shadow, red eyes, fangs, undercut, worst quality, low quality, bad anatomy, extra limbs, bad hands
- D1, D2, D5 (later rounds): child, round face, large eyes, kid, teen, teenager, loli, shota, chibi, petite, school uniform, young-looking, baby face, small body, nsfw, nude, cleavage, text, words, letters, logo, watermark, signature, print on clothes, multiple views, reference sheet, cropped, out of frame, background scenery, floor, shadow, red eyes, fangs, undercut, worst quality, low quality, bad anatomy, extra limbs, bad hands

## The seven
| file | source take | age drawn | who |
|---|---|---|---|
| D1.png | work/g1l.png (try l) | mid twenties | femme alt man |
| D2.png | work/g2f.png (try f) | early twenties | femme alt man |
| D3.png | work/g3b.png (try b) | late twenties | femme alt man |
| D4.png | work/g4a.png (try a) | mid twenties | goth woman |
| D5.png | work/g5f.png (try f) | late twenties | punk woman |
| D6.png | work/g6a.png (try a) | late twenties | masculine punk man |
| D7.png | work/g7a.png (try a) | around thirty | casual alt man |
("age drawn" is the age band each was drawn for; prompts carry no age words or numbers, only "adult man"/"adult woman"
plus mature-face cues.)

### D1 (femme alt man)
Prompt: 1boy, solo, male focus, adult man, tall adult male, androgynous feminine man, slim curvy body, narrow waist, wide hips, thick thighs, mature male face, sharp angular facial features, high cheekbones, long face, narrow eyes, defined jawline, adam's apple, flat chest, broad collarbones, short messy platinum blond hair with dark roots, faint stubble on chin, half-lidded blue eyes, silver lip ring, black velvet choker, plain burgundy fitted tank top, black ripped skinny jeans, black painted nails, black platform boots, masterpiece, best quality, semi-realistic anime, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms held slightly out from the sides, hands open near the thighs, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: tall androgynous man, short messy platinum hair with dark roots, faint chin stubble, lip ring, black choker,
black tank (the burgundy asked for came out black), dark ripped skinny jeans, black platform lace-up boots, wide hips and
thick thighs, toned arms. Clean A-pose. Reads as a grown man; the lip ring is drawn a bit oddly (blue-ish smear at the lip).

### D2 (femme alt man)
Prompt: 1boy, solo, male focus, adult man, tall adult male, androgynous feminine man, slim curvy body, narrow waist, wide hips, thick thighs, mature male face, sharp angular facial features, long face, narrow eyes, defined jawline, adam's apple, flat chest, broad collarbones, teal hair in a short messy low ponytail with loose strands, green eyes, septum ring, black lace choker, plain lavender fitted short-sleeve t-shirt, black skinny jeans, studded belt, silver wallet chain, purple painted nails, black combat boots, masterpiece, best quality, semi-realistic anime, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms held slightly out from the sides, hands open near the thighs, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: teal hair in a long low side ponytail, green eyes, black choker, plain black fitted tee (lavender asked, came out
black), dark skinny jeans, studded belt, wallet chain, a phone-shaped item at the hip, purple nails, black combat boots,
slim waist and curvy hips. Androgynous; adult face (long face, calm narrow eyes); could be read as a woman.

### D3 (femme alt man)
Prompt: 1boy, solo, male focus, adult man, tall, androgynous feminine man, slim curvy body, narrow waist, wide hips, thick thighs, mature face, defined jawline, adam's apple, flat chest, pastel pink shaggy hair, brown eyes, eyebrow piercing, black o-ring choker, dark green fitted tank top, red plaid skinny pants, black painted nails, black lace-up platform boots, masterpiece, best quality, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms slightly away from body, a-pose, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: pink shaggy hair swept back, forehead piercings, green-grey eyes, o-ring choker, black tank (dark green asked),
red plaid skinny pants, glossy black platform lace-up boots, slim and long-legged. Mature face; androgynous, may read as a woman.

### D4 (goth woman)
Prompt: 1girl, solo, adult woman, tall, mature face, grown woman, long straight dark purple hair with blunt bangs, grey eyes, purple lipstick, nose stud, black choker, black fitted tank top over black mesh long sleeves, dark purple skinny jeans, studded belt, black nails, black platform boots, goth, masterpiece, best quality, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms slightly away from body, a-pose, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: long straight dark purple hair with blunt bangs, pale skin, purple lipstick, pink-grey eyes, black choker, black
tank over black mesh sleeves, dark purple-grey skinny jeans, studded belt, black lace-up boots, adult curvy figure. Arms
spread a little wider than the target.

### D5 (punk woman)
Prompt: 1girl, solo, adult woman, tall, grown woman, mature face, sharp facial features, narrow eyes, high cheekbones, wavy auburn shoulder-length hair, dark eyeliner, hazel eyes, nose ring, studded black choker, plain white fitted short-sleeve t-shirt, red tartan skinny pants, black leather wristbands, black combat boots, punk, masterpiece, best quality, semi-realistic anime, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms held slightly out from the sides, hands open near the thighs, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: long wavy black hair (auburn asked, came out black), dark eyeliner, nose ring, red lips, studded choker, white
fitted tee with a red skull emblem (no letters; checked zoomed), red tartan skinny pants, black wristbands, black combat
boots. Clearly a grown woman. A small grey patch beside the hair on her left is recoloured leftover outline.

### D6 (masculine punk man)
Prompt: 1boy, solo, male focus, adult man, tall, mature face, defined jawline, adam's apple, flat chest, broad shoulders, muscular, short spiky dark blond hair, light stubble, grey eyes, eyebrow piercing, silver chain necklace, black sleeveless fitted tank top, ripped blue skinny jeans, silver rings, black combat boots, punk, masterpiece, best quality, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms slightly away from body, a-pose, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: muscular broad-shouldered man, short dark brown hair (dark blond asked), light stubble, eyebrow piercing,
chain necklace with tag, black tank, ripped blue jeans with wallet chain, black combat boots. Clearly adult (late
twenties). Arms hang closer to the body than the target's.

### D7 (around thirty, casual alt)
Prompt: 1boy, solo, male focus, adult man, tall, mature face, defined jawline, adam's apple, flat chest, wavy chestnut brown hair tied back, short beard, brown eyes, ear gauges, silver chain necklace, dark grey fitted short-sleeve t-shirt, black skinny jeans, black belt, black boots, casual alternative style, masterpiece, best quality, anime coloring, cel shading, clean dark lineart, soft shading, full body, standing straight, front view, facing viewer, looking at viewer, arms slightly away from body, a-pose, feet apart, whole body visible from head to boots, simple background, plain black background, white outline, sticker
What I see: man with chestnut hair tied back, full short beard, ear gauge/ear cuff, chain necklace with tag, dark grey tee,
black jeans, black belt, black boots, open-palm wide A-pose. Reads late twenties to mid thirties; not 40+.

## Rejected takes (not used, kept in work/ only)
- First D1 takes (g1a-g1d) and first D2 takes (g2a-g2d): faces too youthful/soft (could read as a teenager) -> dropped.
- D5 g5a/g5b: round, young-looking face -> dropped; g5e and g5g: shirt prints with letters -> dropped.
- D1 g1h-g1k: read as women, not as a man; g1m/g1n: hand on hip / weaker pose.
- Several round-2 takes: hands on hips (pose mismatch).
- g1d was fully built once as D1 and then replaced by g1l (youthful face; white figure with no lineart at the edge).

## Spend
All calls through vimg.py, each row also copied to new_body/spend.jsonl (notes start with "decoy").
Decoy work: 54 calls, 46 ok, est. 0.54 USD (38 gens at 0.01 + 8 upscales at 0.02; failed calls were 429/400, no charge).
Job total in new_body/spend.jsonl after this: 1.217 USD. Venice balance after: 29.92 USD.

---------------------------------------------------------------------------------------------------------------------
## Round 2 (9 Dec, 19:00-19:12): style pass after the style_r1 odd-one-out read
Readers picked T0 (kdn35 / 72xya) for being softer and painterly, with thin faint lines, airbrushed gradients, matte
boots, a blotchy background, a thinner uneven outline and a smaller file. All seven decoys were rebuilt with
decoys/r2/comp_r2.py (comp.py's figure extraction plus a style pass). The round-1 files are kept in decoys/r2/r1_backup/.
T0 was only measured and looked at. It was never sent to any model, and no pixels from it are used apart from fitting
statistics (the background's smooth trend and its power spectrum).

Style pass, applied to every decoy figure before scaling and placement:
1. Matte boots and jeans: below the hands (from 58-64% of the height down), bright neutral gloss streaks on dark
   surfaces are pulled 85% toward the surface under them.
2. Black fills lifted to dark grey: large flat black areas (an opening of L<32) get up to +13, so black fabric sits
   around 25-40 like T0's.
3. Thinner, fainter lineart: pixels much darker than a 9 px median are blended 40% toward a 3x3 grey dilation.
4. Softening: 0.5x down and back up (area then cubic), then a bilateral filter (d9, sigmaColor 22, sigmaSpace 4)
   for airbrushed gradients.
5. Muted colour: saturation x0.55-0.85 for each decoy (0.85*sqrt(55/source saturation)). Warm skin hues are kept at
   x0.92 or more so the skin stays pink like T0's.
6. Tone: floor of 9 (T0's darkest lines are about 9-12), soft shoulder above 208 so whites top out around 230
   (T0's 99.5th percentile is 232), and a small shadow toe.
7. A faint painterly mottle (std 1.4, 2.5 px scale, stronger in darks).
Outline: the 5 px grey 170 sticker was replaced by an uneven one. Its width varies smoothly from about 3.4 to 5.4 px,
its grey from about 160 to 170, and it is blurred with sigma 0.9 for a fuzzy edge. Edge profile now 133/158/160/139/91/40/17
against T0's 142/165/160/143/97/38/23.
Background: integer grey with R==G everywhere and B one level lower on about 3% of pixels, as in T0. The noise is
synthesised from T0's own background power spectrum, plus broad blotches (sigma 30-40). It is tuned so the local std,
horizontal run-lengths and PNG size match T0.

Measurements after the pass (T0 first, then the range across decoys):
- Figure Laplacian: 5.1 against 2.8-5.1 (round 1: 9.7-20.2). Gradient p95: 99 against 104-171 (round 1: 197-345).
- Highlights above 220 inside the figure: 3.6% against 0.2-16% (the high values are D1's white skin and hair and
  D3's pale skin, not gloss).
- Background std overall: 1.63 against 1.42-1.56. Low-frequency std: 1.28 against 1.23-1.31 (round 1: 0.58).
  Mean: 12.8 against 12.7-12.9.
- PNG at the pack size (832x1248, re-saved): T0 606 KB against 638-675 KB (round 1: 910-985). Full size: T0 1.75 MB
  against 1.94-2.03 MB.
Still different (not rendering, left as is): every decoy stands with its feet apart and T0's feet are close
together; arm spreads differ as listed in round 1. I still recommend re-encoding the packs the same way (one JPEG
quality, or one PNG pipeline) so file size cannot be used at all.

Fixes to individual decoys:
- D1: the blue lip smear (338 px in the source) is recoloured to a neutral dark line before the style pass.
- D5: REPLACED with a new take, because the old D5 had a skull graphic on her tee. New prompt (wai-Illustrious,
  832x1248, then a 2x upscale):
  1girl, solo, adult woman, tall, grown woman, mature face, sharp facial features, narrow eyes, high cheekbones, wavy auburn shoulder-length hair, dark eyeliner, hazel eyes, nose ring, studded black choker, plain dark olive green fitted short-sleeve t-shirt, solid colour blank shirt, red tartan skinny pants, black leather wristbands, matte black combat boots, punk, masterpiece, best quality, semi-realistic anime, anime coloring, soft painterly shading, muted colors, thin lineart, full body, standing straight, front view, facing viewer, looking at viewer, arms held slightly out from the sides, hands open near the thighs, feet close together, whole body visible from head to boots, simple background, plain black background, white outline, sticker
  Negative: the D1/D2/D5 list above plus "graphic t-shirt, skull, emblem, glossy, shiny" (decoys/r2/neg5r2.txt).
  Four takes, g5r2a-d. b had pseudo-text on the shirt and was dropped; c and d had hands clasped in front (wrong pose).
  a was used.
  Age drawn: late twenties. What I see: a grown woman with a mature, narrow-eyed face, long wavy dark green hair
  (auburn was asked for), eyeliner, studded choker, earring, a plain dark green tee with no print, red tartan skinny
  pants, studded wristbands and black combat boots. Her arms are slightly out and her feet are a little apart.
  The model also left a small light pseudo-signature squiggle in her hair, on her left side. It is painted out
  (cv2 inpaint, 997 px) before the style pass. Checked zoomed: no text remains.
- D2, D3, D4, D6, D7: same takes as round 1; only the style pass was applied.

Round 2 spend: 4 gens at 0.01 plus 1 upscale at 0.02 = 0.06 USD. Decoy work total: 0.60 USD.
Job total in spend.jsonl: 1.277 USD. Balance: 29.86 USD.
