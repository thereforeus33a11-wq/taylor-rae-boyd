# True blind 2, round 2: decoys D1-D7 (restyled)

Round 1 readers picked the TARGET as the odd one out because it was the only **anime/cel-shaded** image (hard-edged
shadows, big stylised eyes, glossy boots), while the chroma decoys were semi-realistic. Round 1 also dropped D1 and D3
because they could read as teens. **All seven decoys are new** in round 2. The old files are backed up in `work2/r1_backup/`.

## Style choices
- **Model:** wai-Illustrious (Venice, `vimg.py gen`, 832x1248, steps 30, cfg 6). This is the anime/cel model, so the
  decoys now share the target's rendering method: cel shading with hard-edged shadow shapes, stylised anime eyes,
  glossy vector-like highlights on boots and leather, blush and freckle speckles, and skin flush with white specular dots on shoulders.
  Nothing from the target was sent to any model.
- **Style tail (every prompt):** `masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background`
- **Negative:** `work2/neg.txt` (all), with `work2/neg_m.txt` for the femme men (it adds 1girl, woman, female, breasts).
  Both contain: child, kid, teen, teenager, loli, shota, chibi, petite, school uniform, young, aged down, baby face,
  childlike, short stature, plus no text/logos/numbers/prints, no 3d/photo/realistic, no thick or bold lineart, no bara/muscular.
- **Upscale:** local LANCZOS to 1664x2496 plus a light unsharp mask, with no Venice upscaler. The packs are shown at 832x1248, which is
  about the native generation scale.
- **Compositing (`work2/comp3.py`, adapted from comp2.py/comp.py):**
  - The figure is cut out using a per-row background estimate. Model ground shadows are removed.
  - The light "sticker" outline that wai draws outside the contour is stripped. Background pockets between hair strands become background.
  - The background is now the target's **own smooth field plus its real paper/mottle texture**: the target's
    background residual is used where the target has background, and it is patch-synthesised from that same texture inside the
    target's silhouette. Background tone, blotches, grain and corners therefore match the target exactly. The bottom corners now read
    193.9 / 205.9, identical to the target, which closes the round-1 corner tell.
  - Figure scaled and placed with head top y=81, boot bottom y=2453, torso centre x=838, the same as the target.
  - Style post per decoy (`work2/post3.json`):
    - Saturation is scaled toward the target's (target skin sat 0.257; decoys now 0.21-0.32).
    - Pure black is lifted toward the target's dark tone: the target's 5th-percentile figure luminance is 11.7, and the decoys were 0 and are now 11-13.
    - Gaussian grain of sigma 1.2 is applied on the figure only.
- **File size:** at half size (832x1248 PNG) the target is 1.09 MB and the decoys are 1.08-1.17 MB, so the round-1 file-size tell is gone.
- 1664x2496 RGB, no metadata, no text/logos/numbers.

## Decoys
| File | Who | Age drawn | Source take | What I see |
|---|---|---|---|---|
| D1 | femme alt man | about 27 | D1_we | Dark-purple hair swept back with a shaved side, sharp jaw and cheekbones, scowl, lip ring, eyebrow piercing, black choker, black long-sleeve crop top with cut-out shoulders, defined abs, light-blue ripped skinny jeans, a chain hanging between his hands, black platform boots, black nails. Tall and lean. The smoothest-faced of the men, but angular and plainly an adult man in his 20s. |
| D2 | femme alt man | about 28 | D2_we | Teal hair with an undercut, visible stubble, grin, ear piercings, spiked collar, glossy black cropped zip jacket, abs, light-grey ripped skinny jeans with a wallet chain, black platform combat boots, purple nails. Tanned skin, not the dark skin I asked for. Wide stance with arms spread widest of the set. Reads 20s. |
| D3 | femme alt man | about 27 | D3_wc | Long pink hair, angular adult face, studded choker, ear piercings, red/black plaid shirt over fishnet sleeves, black cargo pants, black platform boots, red nails. Reads mid-to-late 20s. Arms closer to the sides. |
| D4 | alt woman | about 28 | D4_we | Long wavy brown hair, blue-black lipstick, smirk, choker with pendant, tribal tattoos on both arms, black tank (some cleavage), red tartan trousers, belt, platform shoes. Plainly an adult woman, late 20s. |
| D5 | alt woman | about 29 | D5_wc | Brown-skinned woman, brown chin-length bob (not the blue asked for), gold hoops, black tank, grey plaid flannel off the shoulders, olive cargos, black combat boots, hand tattoos. Adult woman in her 20s. |
| D6 | more masculine alt man | about 28 | D6_wc | Black undercut, stubble, gauges, tattoo, black tank, dark ripped jeans with chain, combat boots. Muscular. Late 20s. Arms near the sides. |
| D7 | casual alt, about 30 | about 31 | D7_wc | Brown shaggy hair, stubble, smile lines, big grin, hoop earrings, grey tee, light denim jacket, dark jeans with torn knees, black boots. Reads about 30. |

**Three femme-presenting men (D1-D3), two alt women (D4, D5), one masculine man (D6), one around 30 (D7).** Nobody reads
as a teen to me. Every man has a hard jaw and/or stubble, both women have adult bodies, and nobody is over about 31. None look like
a version of the target: no white/black/red split hair, no ERASE print, no fingerless gloves, no navel piece.

## Known remaining differences (honest)
- **Face rendering:**
  - The target's face is a little more finely painted (softer gradient blush, more detailed eyes) than wai's flatter anime faces.
  - The decoys' eyes are anime-stylised now but mostly narrower and sharper than the target's large rounded eyes. I did not
    enlarge decoy eyes or heads, because that would make adults look younger on purpose.
  - The target's larger eyes and bigger head-to-body ratio still push it toward reading younger, and that is the real thing being tested.
- **Body:** the target is slimmer and smaller-framed than most decoys. D1 and D2 are the closest.
- **Pose:**
  - The decoys span the target's arm spread. D2 and D5 are wider, and D3, D6 and D7 hold their arms nearer the sides.
  - D2 also stands with a wide stance.
- **Text:** the target is still the only image with text (ERASE). No decoy got text, per the rules.
- **Background texture:** every decoy carries the target's own background texture, so it is identical across the set and cannot single anyone out.

## Prompts (as sent, round 2 final takes)
```
== D1
1boy, solo, male focus, adult, mature male, androgynous man about 27 years old, tall slender man, long legs, adam's apple, strong jawline, sharp cheekbones, visible stubble, flat chest, dark purple hair swept back with shaved sides, forehead visible, both eyes visible, eyeliner, lip ring, eyebrow piercing, silver chain choker, black nail polish, sheer black mesh long sleeve crop top, toned stomach, light blue baggy ripped jeans, black platform boots, serious expression, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
== D2
1boy, solo, male focus, adult, mature male, only one person, pretty androgynous man about 28 years old, tall slim man, long legs, adam's apple, strong jawline, visible stubble, flat chest, dark skin, messy teal hair with an undercut, forehead visible, both eyes visible, double lip rings, spiked black collar, purple nail polish, black cropped zip-up jacket, toned stomach, grey ripped skinny jeans, wallet chain, black platform combat boots, confident smirk, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
== D3
1boy, solo, male focus, adult, mature male, pretty feminine-styled man about 27 years old, tall slim man, long legs, adam's apple, angular jawline, light stubble, flat chest, pink mullet hair, septum piercing, ear piercings, studded black choker, red nail polish, black fishnet sleeves under a cropped red and black plaid shirt tied at the waist, black cargo pants, black platform boots, bored expression, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
== D4
1girl, solo, adult, mature female, alt goth woman about 28 years old, tall woman, long legs, sharp facial features, high cheekbones, half-closed eyes, copper-red shoulder-length wavy hair, septum ring, black lipstick, black velvet choker, tattoos on forearms, fitted black tank top, red and black tartan trousers with silver chains, black platform shoes with buckles, smirk, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
== D5
1girl, solo, adult, mature female, alt grunge woman about 29 years old, tall woman, long legs, dark-skinned female, electric blue chin-length bob, nose stud, gold hoop earrings, open black and grey plaid flannel shirt over a charcoal tank top, olive cargo pants, black combat boots, small hand tattoos, calm expression, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
== D6
1boy, solo, male focus, adult, mature male, punk man about 28 years old, tall lean man, long legs, light stubble, square jaw, adam's apple, black undercut hair slicked back, stretched earlobes, nose ring, sleeve tattoos on both arms, black sleeveless shirt, black ripped skinny jeans, wallet chain, black combat boots, neutral expression, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
== D7
1boy, solo, male focus, adult, mature male, casual alt man about 31 years old, tall man, stubble, smile lines, shaggy dark brown hair to the jaw, small silver hoop earrings, black nail polish, plain dark grey t-shirt under an open faded black denim jacket, black slim jeans with a torn knee, black chelsea boots, relaxed smile, masterpiece, best quality, amazing quality, very aesthetic, highres, anime coloring, soft cel shading, gradient shading, thin lineart, dark brown lineart, detailed face, detailed eyes, eyelashes, glossy, shiny skin, specular highlights on skin, light blush, freckles, skin flush on shoulders elbows and knees, full body, standing straight, front view, symmetrical a-pose, both arms slightly away from body, open hands, palms facing forward, feet apart, looking at viewer, solo, simple background, plain light grey background
```

## Spend
- **Round 2:** 17 Venice calls to wai-Illustrious. 16 were ok at $0.01 each, and one 400 (size too big) was not charged. None were blurred or flagged. No upscaler was used.
  The balance moved 34.969 -> 34.647. The first $0.17 of that was lagged billing that landed before my first round-2 charge;
  wai then stepped exactly $0.01 per call.
- **Job total by balance:** 35.80 -> 34.65 = **$1.15**, under the $1.20 cap. The balance is far above $25.
- **Log:** `true_blind2/spend.jsonl` (round-2 rows carry `"round": 2`).
