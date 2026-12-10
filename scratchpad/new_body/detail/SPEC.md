# Detail pass spec: skin, freckles, flush, body lines, abdomen (Taylor Rae Boyd, T5)

Base image: `new_body/tall5/T5.png` (1936x2903, black background, grey-170 sticker outline, A-pose).
Head = 335.7 px (skull top y 159, chin y 495; head layer shifted +120 px in x, so the face centre line is x ~950).
References were studied in zoomed crops only (`new_body/detail/crops/`). They are described here in words; they
are REFERENCE ONLY and must never be fed to an image model or placed in any output.
**Eyes are out of scope** (separate job). Nothing in this spec touches the eyes, lashes, lids or brows.
Colours below are measured hex values (k-means on skin pixels), given as targets, not as paint to copy blindly.

---

## 1. Skin rendering (from ref1)

What ref1 does:
- **Base:** one flat, light, warm peach base (`#fed9c6` on the body, `#fed0bb` on the face). Clean and even, no
  texture, no noise, no pores.
- **Shading:** a single shade tone (`#fec5b0` to `#fcbeac`) laid as broad, simple shapes that follow the form: the
  underside of the jaw, the inside of the arm, the sides of the belly, the band under the shirt hem. The shapes
  have **soft, airbrushed edges** (feather about 1-2% of head height), not hard cel cuts. A few small
  deeper accents (`#e29a89`, `#de877d`) sit only in the tightest creases (armpit, nostril, the inside of the navel).
- **Shadow temperature:** shadows are **warm**: peach going to coral/rose. Nothing grey, mauve or blue-violet.
  The darker the shadow, the redder it gets.
- **Highlight/sheen:** mostly matte. Sheen is limited to a few small cream glints (`#fcf0ce` / `#f9e2c8`): an
  elongated dab with one or two tiny dots trailing after it, on the most rounded surfaces (thighs, lower belly
  under the navel). They are very small and sparse.
- **Line work** in ref1 is a warm dark ink (`#2b1018` on the face) with brushy, tapered strokes. Lines inside
  flushed or warm areas turn **red-brown** (the nose line is drawn in `#bd6763`, not black).

How it maps onto T5 (his current skin):
- T5 base is a paler, slightly cooler rose (`#f3d5c8` body, `#f9e1d5` lit face). T5 shadows are hard-edged and
  lean mauve/pink-grey (`#d29f93`, `#d5aa9d`, darkest `#ac847e` / `#a88f86`).
- **Keep his base value** (he stays pale; his face is the owner's pixels and the body must keep matching it).
  Change the **shadows**: move them warmer and peachier, and keep them light. Targets: main shade about
  `#ecbfae`, deep crease about `#dc9888`. Replace any greyish/mauve shadow pixels on the body with these.
- **Soften the shadow edges** on the body (forearms, hands, belly) to the ref1 airbrush feather, while keeping the
  shape readable. On the face, leave his existing shading as it is; only add freckles and flush over it.
- Sheen: at most 3-4 tiny cream glints on the whole visible body (see section 7). Do not make him glossy.

## 2. Freckles (from ref1)

What ref1 does:
- **Colour:** warm clay / terracotta, not brown-black. Light freckles `#f0a08c`, normal `#de877d`, the darkest
  few `#bd6763`. On top of flush they look a little redder.
- **Shape and size:** round to slightly oval dots with soft but defined edges (no outline). The size range is
  about 0.8% to 2.4% of head height. On T5 that is **2.5 to 8 px across, with most at 3-5 px**. One or two per
  area are larger and irregular (8 px).
- **Density and clustering:** the face has a **horizontal band** that crosses the nose bridge and spreads onto
  both upper cheeks just under the lower lash line. It is densest over the bridge and the inner cheeks and gets
  sparser outward. In loose rows, the spacing is roughly 1-3 dot widths, and some dots sit in small groups of 2-3.
  On the shoulders and upper chest: scattered flecks, a mix of round dots and tiny irregular specks, most dense
  on top of the shoulder cap and along the collarbones.
- **Fade at the edges:** at the edges of each area the dots get **smaller, lighter and farther apart**, then stop.
  There is no hard boundary.
- No freckles on the belly or thighs in ref1.

On him:
- **Face (about 25-40 dots in all):** the band across the nose bridge, onto both upper cheeks, under the eyes
  (stop about a quarter of an eye height below the lower lash line, so the eye area stays clean). A few small
  ones on the nose tip and sides of the nose. Sparse ones out to the cheekbone, none on the forehead, chin or
  jaw. On the image-left side his hair strands fall across the cheek: the freckles go **under** the hair (they are
  cut by the strands, never painted over them). Keep a **3 px clear ring around the nostril stud** and the brow
  stud. Nothing on the lips or fangs.
- **Neck:** 3-6 small, light dots on the sides of the neck under the jaw and none on the choker.
- **Shoulders/upper arms:** the tee sleeves cover most of this. On the bare upper arm below each sleeve hem,
  put **6-10 sparse dots**, densest near the hem, fading out by mid-forearm.
- **Collarbones/upper chest:** the crew neck covers most of this. In the small bare area at the sternum notch
  above the collar, 2-4 small light dots. If a later view shows his bare shoulders or chest, use the ref1 density:
  shoulder caps and collarbones dense, thinning over the upper pecs and fading out mid-chest, and the same
  across the upper back and shoulder blades.
- **Hands:** 0-3 tiny, light dots on the back of each hand. None on the fingers.
- **Belly:** none.

## 3. Flush (from ref1)

What ref1 does:
- **Colour:** pink-coral, about `#f08a80`, laid over the base at about 25-35% so it reads `#f9ab9a` on the face
  and `#f19d86` on the arm.
- **Shape:** soft **discs and ovals** with a recognisable round shape and a feathered edge (feather about a third
  of the disc radius). It is neither a vague wash nor a hard sticker.
- **Where:** a horizontal band across both cheeks and the nose bridge (under the freckles), the nose tip, the ear
  rims, the shoulder caps, a large oval on each elbow/inner arm, the knuckles and fingertips, two discs on the
  belly to either side of the navel, the lower-belly fold, the hip points, and big ovals on the knees and thighs.

How much is right for him ("some"): **about 60% of ref1's strength, in fewer places.** Opacity is 15-22% on the
body and 18-25% on the face, with the same soft edges. He should look warm and alive, not blushing.
- **Keep:** cheeks plus the nose bridge (under the freckle band), the nose tip, the ear rim and lobe around the
  hoops, the elbows (a soft oval on the point of the elbow and a fainter one in the crook), the knuckles, the
  finger joints and fingertips (small 4-8 px discs), the wrists just below the cuffs (faint), the lower-belly fold just
  above the belt, and the hip points at the belt line.
- **Reduce:** the two belly discs beside the navel. Use one very faint wash around the navel instead (about
  12%), not two strong discs.
- **Skip for this view:** shoulders, knees and thighs (they are covered). If they are bare in a later view, use the
  same 15-22%.

## 4. Body line work and definition (from ref2)

What ref2 does:
- **Weight:** **thin, clean, confident** lines in a warm dark grey-brown (`#3d3230` to `#543633` on skin), not pure
  black. There are two weights:
  - outer contours about 0.5-0.6% of head height, with a slight swell on the shadow side and tapered ends;
  - interior form lines about a third of that, often broken, and just a hairline at the tips.
- **Shading does most of the work.** Form comes from cel-shaded colour shapes: base, a mid shadow, a deep
  shadow and warm highlight shapes, with crisp but slightly softened boundaries. Lines only hint at the form.
- **Rim light:** the lit edges have a thin cool, pale rim just inside the contour.
- **Where the lines appear:**
  - **Collarbones:** two short, slightly S-shaped strokes from the sternum notch outward, each broken in the
    middle. A small dark wedge marks the sternum notch, with a shadow shape under each collarbone.
  - **Neck:** one or two thin tendon strokes (sternocleidomastoid) running from behind the ear to the notch, with
    the shadow under the jaw.
  - **Arms:** the contour line is thicker on the underside. At the elbow there is a short crease stroke and a
    small shadow wedge in the crook. A light stroke marks the forearm muscle edge.
  - **Wrists:** one small crease line where the hand bends, plus the wrist-bone bump on the outer edge.
  - **Hands:** knuckles shown with small curved strokes and tiny shadow shapes between the tendons. The finger
    joints get one short crease each. Nails are outlined.
  - **Hip bones / iliac lines:** a curved line starting at the side of the waist and sweeping down and inward
    toward the groin (the V line). It sits on top of a narrow highlight ridge, with shadow on its outer side.
  - **Obliques:** a long soft curve from the lower ribs down to the hip bone, done mostly as a shadow shape with
    only a short line where it is deepest.
  - **Navel:** dark interior, detailed in section 5.

## 5. Belly / abdomen (from ref2)

What ref2 does (a soft-defined belly, not a six-pack):
- **Linea alba:** a soft vertical groove from below the sternum down to the navel. It is drawn as a **narrow
  elongated shadow shape** (slightly darker than the mid shadow) with a thin warm highlight band on one side,
  not as an ink line. It fades out just above the navel.
- **Upper-ab planes:** two very low-contrast flat planes either side of the groove, made by highlight shapes, with
  no horizontal ab lines.
- **Obliques:** shadow on the flanks that curves in at the waist, and a highlight ridge along the inner edge of
  the oblique.
- **Lower belly:** a soft rounded curve below the navel. A crescent highlight ("smile" arc) under the navel shows
  the roundness, and the curve rolls into the hips with shadow at the sides.
- **Navel:** a vertical oval/slit. The upper rim overhangs: a dark shadow under the top lip of the navel with a
  near-black interior. The lower rim is lighter and catches a little light. There is a warm deep-shadow halo
  around it (about 1.5x the navel size).
- **Navel jewellery:** it casts a small, soft shadow straight down onto the skin. The upper ball has a tiny
  contact shadow where it meets the skin.
- **Rim light:** a cool, pale rim along the lit flank edge.

On him (the bare strip between the tee hem and the belt: measured skin spans about x 708-1399 at y 1110 and
y 1063-1178 on the centre line; navel and ring centred about x 951, y 1121):
- **Linea alba:** only the bottom segment shows. Draw a soft vertical shadow groove from the tee hem down to
  the navel, fading above it, as in ref2.
- **Navel:** deepen it. Add the shadow under the upper lip, a near-black interior, a lighter lower rim and the
  warm halo. His ring (upper ball plus captive ring) gets a contact shadow at the upper ball and a soft drop
  shadow under the ring, offset 2-3 px down. Keep the ring's shape and metal exactly as they are.
- **Lower belly:** a soft rounded curve below the navel down to the belt, with the faint crescent highlight under
  the navel. This is where his softness should read: slightly full, not flat-hard.
- **Iliac / V lines:** one on each side, starting near the outer quarter of the strip and curving down and in
  toward the belt. Use thin interior-weight lines (section 8), broken, on top of a narrow highlight ridge. They
  are **gentle**, shorter and softer than in ref2. His hip tattoos sit at the belt line on each side: the line and
  shading go **under** the tattoo ink, so the tattoos stay unchanged and on top.
- **Obliques/flanks:** keep T5's darker flank bands but warm them (section 1). Curve them so the waist pinches
  slightly in, then rolls out into his full hips over the belt, which stresses the curve. Add a pale rim on the
  lit flank (about 25-35% opacity, 2-3 px, a cool pale `#e6eef2`, inside the grey sticker outline and not on it).
- **Flush:** a faint wash at the lower-belly fold above the belt (section 3).

## 6. How this applies to HIM

- He is an **adult man**. His chest is **flat and male**, with soft pecs under the tee: no cleavage, no breast
  shape, no chest mole. Nothing from ref2's chest or bust is taken.
- **Curvy, not muscular-bulky:** the definition is soft and shallow. There are no horizontal ab lines and no
  six-pack, no veins, and no bulging deltoids or biceps. Keep the full hips and thick thighs exactly as they are,
  and let the shading make the hips read rounder, not the lines make him harder.
- **Not taken from ref1:** her face, purple eyeshadow and lash styling, eyes, brown hair, ear jewellery, open
  mouth, the white tank, the logo text, the red shorts and the pose. Only the skin, freckles and flush are taken.
- **Not taken from ref2:** her face, lip colour, hair and ribbon, the outfit (fur trim, cropped jacket, scarf,
  shorts, thong straps, leg strap, thigh-highs, platform boots), the tail, the arm text, the ring, the fish navel
  charm, the chest mole, the cleavage and anything below the waistband line. Only the line work, the definition
  and the belly depth are taken.
- **Everything canonical stays:** his face and expression, hair, red eyes (untouched), fangs, every piercing,
  the choker and cuffs, long black nails, tattoos, outfit, A-pose, 8 heads, background and sticker outline.

## 7. Where each detail goes on T5 (visible skin only)

Coordinates are approximate (±15 px); confirm them on the pixels.
- **Face (eyes excluded, about x 845-1060, y 230-495):** freckles (section 2), cheek/nose-bridge/nose-tip flush
  and ear-rim flush. The shadows stay his. No new lines on the face.
- **Neck (above and below the choker, about y 480-560):** a light tendon stroke on each side, a shadow under the
  jaw (warm), 3-6 freckles, and the sternum notch wedge just above the tee collar with 2-4 freckles.
- **Upper arms below the sleeves and forearms (both arms):** warm, softened shadows, a crease stroke and small
  wedge at each elbow, a flush oval on each elbow, a light forearm muscle edge stroke, 6-10 freckles near the
  sleeve hem fading down, and a pale rim on the lit outer edge.
- **Wrists/hands (left hand about x 145-465, y 1160-1450; right hand about x 1450-1790, y 1160-1420):** a wrist
  crease and wrist-bone bump below the cuff, knuckle strokes plus tiny shadow shapes, one finger-joint crease
  each, and flush on the knuckles, finger joints and fingertips. Nails, cuffs and cuff spikes stay untouched.
- **Abdomen (between the tee hem and the belt):** everything in section 5.
- **Not in this view:** shoulders, collarbones, chest, back, knees and thighs (all covered). The rules in sections
  2-3 apply when they are bare in other views.

## 8. Line weights: evening the head and body

- The body was scaled ×1.215 about the neck base and the head was not, so **body lines are about 1.2x thicker**
  than the head's. They are also slightly soft from the bicubic upscale. At 1936 px wide, the head's interior
  lines measure about 3.5-4 px (warm dark `#502726`). The body's are about 4-5 px, and lighter and greyer
  (`#6d5851`, `#74423d`).
- **Fix:** bring the body to the head, never the head to the body (the head pixels are canon).
  - **Redraw the body contour lines** (arms, hands, waist strip edges) at the head's contour weight (about 3.5-4
    px at its widest, tapered to 1 px at the ends) and in the head's line colour (`#4a2624` to `#502726`). Do not
    just erode the old lines, because morphological thinning chews up the anti-aliasing and breaks tapers.
  - **New interior definition lines** (collarbone, tendons, creases, iliac lines, knuckles) use ref2's thinner
    interior weight: **1.5-2.5 px, tapered to a hairline**, in the same warm colour at 70-85% opacity.
  - Sharpen the body line edges to match the head's crispness. Check at 4x where the neck lines meet the jaw
    lines and where the cuff edges meet the wrists: there must be no visible jump in weight at the neck.
- Leave the grey-170 sticker outline as it is (5 px around the body, original on the head).

## 9. Canon text (for his look docs)

- Pale, warm skin rendered smooth and matte, with soft-edged peach shadows. No grey in the shading.
- Terracotta freckles across his nose bridge and upper cheeks, plus a light scatter on his neck, shoulders,
  collarbones and upper arms that fades out at the edges.
- A light pink-coral warmth on his cheeks, nose tip, ear rims, knuckles, fingertips, elbows and the points of his
  hips. It is subtle, never a full blush.
- Clean, fine line work with soft definition: collarbones, wrist and knuckle creases, and gentle hip lines that
  curve down toward his belt.
- A soft, lightly defined belly: a shallow centre groove to a deep navel around his ring, and a rounded lower
  belly that rolls into full hips. He is curvy and toned, never bulky.
