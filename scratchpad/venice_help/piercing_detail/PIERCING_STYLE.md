# His piercings: style spec for dimensional jewellery (Taylor Rae Boyd)

Goal (user, 8 Dec): the vampire bites should read as piercings, not two black dots, and the same for every other
piercing: "Shouldn't look flat 'cause they aren't."

Every piercing must read as a small, real, three-dimensional piece of jewellery, drawn in HIS style: clean cel shading,
crisp line art, a few flat tone steps and one hard-edged highlight. Never photoreal, never airbrushed blobs. Place,
count (10), colour or metal, gauge and orientation stay exactly as the canon has them.

- Canon: `venice_help/him/him_front_Apose.png` (1664 x 2496). Coordinates below are canon pixels (x right, y down).
- Facts: `venice_help/him/HIM_DETAILS.md`, "Piercings" table, "How the silver is drawn", Never drift #14-#19.
- Before crops (x6, labelled, with 1x and 2x insets): `piercing_detail/spec/crops_before.png`.
- Sheet builder: `piercing_detail/spec/tools/crops_sheet.py`. Measuring notes: `piercing_detail/spec/work/`.
- Recipe swatch (a 7 px black ball and the tube band order at x6, 2x, 1x; not canon): `piercing_detail/spec/recipe_swatch.png`.
- **Image-left = HIS RIGHT. Image-right = HIS LEFT.**

---

## 1. The canon's light (worked out from the image)

**Key light: soft, from the front and above (about 35-45 deg up), a little from image-left (his right), about
10-15 deg off vertical toward image-left. Fill is high, so shadows stay light and warm. No floor shadow.**

Evidence (pixel sampling on the canon):
- Jewellery glints sit at the top or upper-left of almost every piece: the navel skull's brightest point is up-left of
  its centre (-3, -12 px), both navel balls up and a touch left (-1, -3 / -1, -4), the upper helix ball up (0, -2),
  his right lobe hoop upper-left (-4, -7). The septum's white stripe is brightest on its image-left arm.
- The nose-tip glint (834, 413) sits about 4 px image-left of the nose midline (septum centre x 838).
- Body contours: a pale rim just inside the outline on the image-left flank (inner-edge luma 208-234 against a 190
  interior, rows 930-1005), while the image-right flank edge is in form shadow (143-149).
- Arms and face are shaded almost symmetrically (both arms lit on the outer side, shaded toward the body), so the
  bias is small: this is a frontal key, nudged to his right, not a side light.
- The shadow under the chin falls straight down onto the neck, offset image-left only because the head rolls about
  6 deg toward his right shoulder.

What that means for every piece of jewellery:
- **Specular highlight at about 10:30-11 o'clock** on balls and on the lit side of every tube.
- **Form shadow on the lower-right (4:30-5 o'clock).**
- **Contact shadow below and slightly to image-right** of each piece (offset about 1 px down, 0.5 px right at 1x).
- **"Rim light" on the shadow side = reflected light from the skin**: a thin, dim, warm crescent inside the outline at
  about 4-7 o'clock. It is not a second white light.
- Pieces that hang out past his silhouette over the grey background cast nothing onto the background.

Other views: keep the light **camera-relative** (key from the front-above, a touch from image-left), as the turnaround
views were drawn. Before you paint into a view, check that view's own shoulder gloss spots and hair sheen; if they
clearly sit on another side, follow the view.

---

## 2. Shared rules (all 10 pieces)

**The cel recipe for jewellery (what makes it read 3D without leaving his style):**
1. **Outline**: thin, dark, warm near-black, the same family as his skin line art (#1A0C0C, at most #240A08). About
   1 px at 1x (one sixth to one fifth of a ball's width). It is never thicker than the line art around it.
2. **Body**: 2 or 3 flat tone steps with a narrow soft blend (1 px at 1x) between them: lit side (upper-left), core,
   shadow side (lower-right). No noise, no texture, no gradient mush.
3. **Specular**: one crisp, hard-edged near-white shape (#FFFFFF core, #E9E4E8 edge) at 10:30-11 o'clock. On a ball,
   a small oval or teardrop about 25-30% of the ball's width, set in about 1/6 of the width from the outline. On a tube,
   a stripe along the lit side of the tube. At most one tiny secondary dot (soft, 50% grey) on the opposite side.
4. **Reflected light (the shadow-side rim)**: one thin crescent just inside the outline at 4-7 o'clock, warm and dim
   (see palettes). It never touches the outline at its ends and never outshines the specular.
5. **Contact shadow**: a small, soft, warm skin shadow tucked under the piece on the lower-right side, about 1-1.5 px
   wide at 1x, fading out over 1 px. It uses the local skin hue made darker (skin x about 0.82, 25-40 luma darker),
   never grey and never black.
6. **Skin entry**: show where the metal goes in. For a stud seen front-on: the seat, a 1-px darker pink crescent at
   the ball's base (merged with the contact shadow at 1x, visible at 2x). For a hoop or bar: the tube darkens to its
   core tone over about one tube-width before it enters, plus a 1-px skin shadow arc beside the hole. Where the angle
   shows it (three-quarter, profile, the helix ball), a short visible post: silver-grey, 1-1.5 px thick at 1x, with a
   1-px light line on top.
7. **No pale halo.** The canon has a 1-px pale ring around several pieces (an upscale/sharpen artefact; it makes them
   look like stickers). Replace it with the contact shadow on the lower-right and plain skin on the upper-left.
8. Paint only the jewellery and skin within about 3 px (1x) of it. Do not retouch freckles, moles, lips, hair or line
   art around it.

**Must NOT become (any piece):** a flat dot or flat stroke; a blurry airbrushed blob; photoreal chrome with
environment or window reflections, rainbow sheen, bloom or lens glare; a sticker with a pale halo; a different
jewellery type (a ring where there is a stud, a stud where there is a ring, a spike, a cone, a gem); a different metal
or colour (black pieces stay black, silver stays silver, no gold); bigger than about 25% over the canon size; moved
more than 1 px (1x) from the canon centre. No new piercings anywhere (nude set included): exactly 10.

### Palettes

**Black gloss (vampire bites #3 #4, brow balls #2, upper helix ball #5).** Canon body #221717.

| Role | Hex | Where |
|---|---|---|
| Outline | #120707 | 1 px all round |
| Lit side | #4A3D42 | upper-left third, blended into the core |
| Core | #221717 | the canon black-stud colour, middle of the ball |
| Shadow side | #0B0607 | lower-right third |
| Specular | #FFFFFF core, #E9E4E8 edge | 10:30-11 o'clock, crisp |
| Reflected light (rim) | #6E4F54 on the face, #6A5258 on the ear | thin crescent at 4-7 o'clock |

**Bright silver (septum #1, navel #10).** Canon silver #C8C3C8, shadow #9F9B9F, glint #F0EFF2.

| Role | Hex |
|---|---|
| Outline | #1A1012 |
| Dark core / environment band | #3E373C |
| Shadow body | #8C868C |
| Lit body | #C8C3C8 |
| Highlight stripe / specular | #F6F4F7 to #FFFFFF |
| Reflected light (warm, from skin) | #A68E91 |

**Dark chrome (ear hoops #6 #7 #8 #9).** The canon ear hoops read darker, close to gunmetal (body medians #2B2221 to
#7B7173). Keep them darker than the septum, but give them the full tube recipe.

| Role | Hex |
|---|---|
| Outline | #140C0D |
| Dark core | #2A2225 |
| Mid body | #5F575C |
| Lit body | #9C959B |
| Highlight stripe | #F2F0F3 |
| Reflected light (warm, from ear skin) | #7E686B |

**Contact shadows (local skin made darker, warm).** Face (lip, brow, philtrum; skin about #E3C2B9): #C69891 core
fading to #D6AAA2. Ear (skin about #C88E85): #A16860. Belly (skin about #E4B5AE): #C08F88; the navel hollow under the
skull may go as deep as the canon's #82413C.

**Tube shading (every hoop and bar), across the tube from the lit edge to the shadow edge:**
outline, then lit body, then the **highlight stripe** (crisp, about 1/4 of the tube width), then the **dark core**
(about 1/3), then shadow body, then the **reflected light** (thin, warm), then outline. Along the ring the stripe is
widest and brightest where the tube faces the upper-left, thins where the ring turns away, and breaks into one or two
short dashes on the lower-right part, where the dark core and reflected light take over.

---

## 3. The 10 pieces

Measured on the canon. Sizes are half-coverage, outline included. "1x" = canon scale.

### #1 Septum ring (centre), bright silver

- **Canon now:** horseshoe/circular ring, a U about 28 x 20 px (x 824-851, y 424-443), centre (838, 434). The tube
  is 5-6 px: a near-white core stripe between two black lines, so it reads as a flat white stroke with a black border.
  Both ends show as small dark rounded tips at the top (about 825-829, 425-428 and 845-851, 424-428), the image-right
  end curling slightly inward. The bottom of the ring hangs about 8 px above the upper lip; the nose-tip glint sits
  above it. Brightest point on the image-left arm.
- **Target, front:** a round, polished tube bent into a U. Lit body on the outer upper-left of the left arm and along
  the top of the bottom curve; a crisp highlight stripe running down the image-left arm and around the bottom, thinning
  as it climbs the image-right arm and ending in one short dash; a dark core band along the inner side of the
  image-right arm and the lower-right of the curve; a thin warm reflected line just inside the outer edge at the bottom
  right. **Ends:** the ring climbs into the nostrils on each side of the columella. Each end darkens into the nostril
  shadow and finishes in a small rounded cap (about the tube width, 5 px), dark, with a 1-px pin highlight on its
  upper-left; keep the image-right end's slight inward curl. The pass through the septum itself is hidden inside the
  nose (it is behind the columella in the front view); do not draw the top of the ring across the nose.
  **Contact shadow:** a faint soft shadow on the philtrum and upper-lip skin, offset about 2 px down and 1 px right of
  the bottom curve (the ring hangs a little away from the skin), plus a 1-px shadow on the nostril rims where the ends
  go in.
- **Size:** keep 28 x 20 px. The tube may go from 5 to 6 px (up to +20%) if the stripe/core/reflected sequence needs
  room.
- **Must NOT:** a flat white line with black edges; a closed ring with a bead or a big ball (none in the canon); a
  clicker or segment ring; a nostril stud; gold; a ring drawn across the front of the nose; much bigger than the nose
  base.
- **Three-quarter:** the U turns into a narrower ellipse; the far arm goes partly behind the columella; the bottom
  curve still hangs below the nose.
- **Profile:** the ring is seen nearly edge-on: a narrow hanging arc (a slim U or a J) dropping from under the nose,
  just behind the nose tip, its lowest point about 20 px below the nostril at 1x and 2-4 px in front of the upper lip,
  with a small soft cast shadow on the upper lip. The highlight becomes a short vertical stripe on the front (lit) side.
- **From behind:** not visible.

### #2 Eyebrow barbell (his left = image-right), black gloss

- **Canon now:** vertical barbell in the outer fifth of his left brow, about 15 px before the tail. 2 black balls,
  top (920, 312) and bottom (921, 326), 14 px apart, each about 6 px (top 6 x 6, bottom 7 x 5, a little squashed). The
  brow line passes between them. Body almost one flat tone (upper-left and lower-right halves within 6 luma of each
  other), only a faint grey centre, pale halo of +4 to +9 luma, no bar, no shadow.
- **Target, front:** two glossy black beads, each with the black-gloss recipe: lit upper-left, deep lower-right, crisp
  white specular at 10:30-11, warm reflected crescent at 4-7, thin outline, small contact shadow under the lower-right.
  The bar runs under the skin between them and is not drawn, but the skin may show it: at 2x and above, a very faint
  vertical ridge between the balls (one lighter skin line with a soft shadow on its right) that the brow hairs cross.
  Each ball's post goes into the skin toward the other ball, so the seat (darker pink crescent) is on the top ball's
  lower side and on the bottom ball's upper side, in addition to the contact shadow.
- **Size:** 6 to 7 px each (up to +17%). Keep the 14 px spacing and the vertical line.
- **Must NOT:** flat dots; one ball; a ring; a horizontal bar; on his right brow; spikes or cones; a visible straight
  bar drawn on top of the skin.
- **Three-quarter / profile (his-left side views):** both balls visible stacked at the outer brow near the temple;
  they read as spheres sitting on the brow's curve, each with a short visible post neck (1 px at 1x) between ball and
  skin on the side away from the viewer.
- **His-right profile:** hidden behind the brow ridge (at most a sliver of the top ball past the brow silhouette in a
  three-quarter).
- **From behind:** not visible.

### #3 and #4 Vampire bites (the user's name for his lip piercing), black gloss

The pair the user asked about first.

- **Canon now:**
  - #3, his right (image-left): ball stud about 5-6 px at (823, 472), 1-2 px under the lower lip, 4 px inside the
    mouth corner. Almost uniform black (max luma 65), only a dim centre sheen.
  - #4, his left (image-right): ball stud about 6 px at (857, 469), 1-2 px under the lower lip, 6 px inside the
    corner, about 3 px higher than #3 (head tilt). A small grey glint at centre-top (max luma 164).
  - Both: a pale 1-px halo (brighter than the skin on the lower-right side for #4, the opposite of a shadow). No
    gradient, no seat, no contact shadow. At 1x and at 2x they read as two black dots.
- **Target, front (both studs the same, mirrored place, same light):** a small glossy black ball sitting on the skin
  just under the lower lip:
  - lit upper-left third #4A3D42 blending into the #221717 core, lower-right third #0B0607;
  - one crisp white specular oval at 10:30-11 o'clock, about 2 px at 1x (4 px at 2x), set in 1 px from the outline;
  - a thin warm reflected crescent (#6E4F54) at 4-7 o'clock, the bounce from the lip and chin skin;
  - a 1-px #120707 outline;
  - a soft contact shadow (#C69891 to #D6AAA2) tucked under the lower-right, 1-1.5 px, fading out; none on the
    upper-left;
  - the seat: a 1-px darker pink crescent at the base, visible at 2x, merged into the contact shadow at 1x;
  - the lower lip's own soft shadow line stays above the stud; the stud does not overlap the lip's vermilion edge.
- **Size:** 7 px (from about 6, +17%; this matches the detail sheet's "about 7 px"). Never above 7.5 px. Both studs the
  same size. Centres stay at (823, 472) and (857, 469) +/- 1 px.
- **Must NOT:** flat dots; dull matte black; pale halos; skin-coloured or silver; rings or hoops; spikes or fangs;
  on the chin; touching or overlapping the lower lip; one bigger than the other; glints on different sides of the two
  studs (they share one light: both at upper-left).
- **Mouth shapes (phone rig, expressions):** the studs ride with the lower lip in every mouth shape, but their shading
  is fixed to the light: the glint stays at upper-left, the shadow at lower-right, whatever the lip does.
- **Three-quarter:** both visible; the far one partly behind the curve of the lower lip/chin, drawn as a partial
  sphere (glint still upper-left, the near-side outline cut by the lip contour).
- **Profile:** the near-side stud is clearly visible just under the lower lip near the corner, inside the face (not on
  the silhouette): a sphere on the skin with a 1-px post neck on its back side and its contact shadow below-back. The
  far stud is hidden (or just peeks past the chin contour).
- **From behind:** not visible.

### #5 Upper helix ball (his left = image-right), black gloss

- **Canon now:** a black ball about 8-9 px at (1001, 361) on the top-outer rim of his left ear, half past the ear
  outline. Already the best of the black pieces: a white glint at the top. A short pale post shows at its left, where
  it enters the rim. No contact shadow.
- **Target, front:** the black-gloss recipe at a larger size: lit upper-left, crisp white specular at 10:30-11
  (about 2.5 px at 1x), warm reflected crescent at 4-7 (#6A5258, from the ear skin). Keep and sharpen the short visible
  post on its left: silver-grey, 1-1.5 px thick, 2-3 px long, a 1-px light line on top, and a tiny dark entry dimple
  where it meets the rim. Contact shadow only where the ball overlaps the ear skin (lower-left of the ball onto the
  rim); none on the grey background.
- **Size:** keep 8-9 px.
- **Must NOT:** silver; a hoop; a cone or spike; floating off the ear with no post; a flat dot; bigger than the
  mid-helix hoop's width.
- **His-left profile:** the ear is face-on; the ball sits on the front of the helix rim at its upper-back curve, with
  the post going into the rim; its contact shadow falls on the rim below it.
- **From behind:** the ball still shows on the rim edge at the top of his left ear, poking a little past the rim
  outline, with the short post. Do not add a second visible ball unless the back surface of the rim is clearly in
  view; if it is, the back end is a small black ball the same size.
- **His-right profile:** not visible.

### #6 Mid-helix hoop (his left = image-right), dark chrome

- **Canon now:** a small hoop through the outer rim below #5, seen nearly edge-on as a short thick curved bar, 18 x 22
  px box (x 987-1004, y 376-397), centre (996, 387). It wraps over the rim and sticks out about 7 px past the ear
  outline, angled down and outward. Drawn as a dark chrome bar with a white stripe and a black outline: decent, but the
  tube is flat.
- **Target, front:** the tube recipe in dark chrome along the curved bar: highlight stripe along its upper-left
  (lit) edge, dark core below it, a thin warm reflected line just inside the lower-right outline. Where the hoop goes
  through the rim, the tube darkens to the core over one tube-width and the ear skin gets a 1-px shadow arc beside the
  hole (on the lower side). The outer part hangs over the background with no shadow.
- **Size:** keep 18 x 22 px box, tube about 5 px.
- **Must NOT:** a ball stud; a flat grey bar; flush against the ear edge (it sticks out about 7 px); a full ring
  drawn face-on in the front view; silver so bright it outshines the septum.
- **His-left profile:** seen more face-on: a small full ring (about 14-16 px across at 1x) wrapping the helix rim,
  the part behind the rim hidden, the front arc fully shaded, skin entry shadows at both holes.
- **From behind:** edge-on again, the back arc wrapping the rim.

### #7 Lobe hoop (his left = image-right), dark chrome, thick gauge

- **Canon now:** a thick hoop through the lobe, an upright oval about 16 x 23 px, tube 5-6 px (about a third of the
  ring's width), C-shaped with the back part hidden by the lobe; centre about (960, 429). Gunmetal body with one white
  stripe on the top-left. The long white strand of hair passes just in front of its image-left side. No inner-edge
  darkening, no skin entry, no shadow.
- **Target, front:** a heavy, polished ring. Highlight stripe along the outer upper-left of the arc, widest near the
  top-left, thinning toward the bottom and breaking into one dash at about 5 o'clock; a dark core band inside it; the
  **inner edge of the ring darker** (it faces away from the light and toward the lobe); a warm reflected line along the
  inside of the outer edge at the bottom right. **Skin entry:** where the ring goes into the lobe (top) the tube
  darkens to the core over one tube-width and the lobe gets a small soft shadow arc just below/right of the hole; a
  slight pink pucker ring at 2x. Contact shadow on the lobe only where the ring touches it; none on the background.
- **Size:** keep 16 x 23 px, tube 5-6 px.
- **Must NOT:** thin wire hoop; flat grey or flat white stroke; a closed ring with a captive bead; gold; hanging
  from the helix instead of the lobe; changed by the hair strand (the strand stays in front of it).
- **Profile (his left):** the hoop is seen more face-on, a near-full circle (aspect about 0.8-1.0, about 20-23 px at
  1x) hanging from the lobe; its top passes behind the lobe; same thick tube shading.
- **From behind:** the back arc hangs below and behind the lobe, an upright oval like the front, same gauge, the hole
  hidden by the lobe.

### #8 Rim hoop (his right = image-left), dark chrome

- **Canon now:** a small hoop on the outer rim at about mid-ear height (the upper ear is hidden by white wisps and
  black strands), seen edge-on as a short thick banded ring about 13 x 14 px (box x 686-699, y 403-422 with its
  shadow), centre about (693, 412), half on the ear and half past the outline. Banded dark/white/dark: it reads as a
  stub, not a ring.
- **Target, front:** an edge-on ring that shows its curvature: a slightly curved band, the highlight stripe on its
  upper-left face bending with the ring, the dark core below, and a sliver of the ring's far side visible as a thin
  dark arc (so the eye reads "ring seen from the side"). Skin entry: the tube darkens where it enters the rim and the
  rim skin gets a 1-px shadow on the lower side of the hole. The part past the outline sits on the background with no
  shadow.
- **Size:** may grow from about 13 to 15 px (+15%) so the curvature and the far-side sliver can show. Keep the centre.
- **Must NOT:** a short straight stub or a rivet; a ball stud; a ring drawn face-on; moved up into the hidden part
  of the ear; more ear piercings added on his right ear (the canon shows only 2 there).
- **His-right profile:** seen more face-on: a small full ring wrapping the outer rim at mid-ear, front arc shaded,
  entry shadows at both holes. (The turnaround's his-right view shows it as a small ring on the rim; keep that place.)
- **From behind:** edge-on, the back arc wrapping the rim at mid-ear height.

### #9 Lobe hoop (his right = image-left), dark chrome, thick gauge

- **Canon now:** thick hoop through the lobe, about 18 x 24 px (x about 724-744, y about 435-458), tube 5-6 px,
  centre about (732, 449). Dark chrome with a white stripe on the left inner arc. No contact shadow on the lobe.
- **Target, front:** mirror the treatment of #7 (same gauge, same dark chrome, same light from the upper-left, so the
  stripe is on the upper-left of this ring too, not mirrored): highlight stripe on the outer upper-left of the arc,
  dark core, darker inner edge, warm reflected line on the lower right, skin entry darkening and a soft shadow arc on
  the lobe.
- **Size:** keep about 18 x 24 px, tube 5-6 px. #7 and #9 must read as a matching pair (same thickness and finish).
- **Must NOT:** as #7; and never thinner or brighter than #7.
- **Profile (his right) / from behind:** as #7.

### #10 Navel barbell with skull (centre), bright silver

- **Canon now:** a horizontal straight bar about 2 px thick, 75 px end to end (x 802-876, sloping about 2 px down to
  image-right), 2 silver balls about 12 px at (809, 983) and (868, 985), a front-facing skull charm about 33 x 38 px
  centred at (837, 984): round cranium, 2 big black oval eye sockets (about 9 x 9 px each), a small dark inverted-heart
  nose hole (about 837, 989), a squared jaw with exactly 4 teeth separated by 3 dark gaps. The cranium already has a
  soft grey gradient and an upper-left glint, the balls have a top glint, and a soft pink-brown shadow sits under the
  skull. The eye sockets are flat black and the teeth flat, so the charm reads as a stamped flat shape.
- **Target, front:** a small sculpted silver skull:
  - **Cranium:** a dome. Lit body upper-left, a crisp highlight shape on the upper-left of the dome (a curved
    crescent, not a round dot), shadow body toward the lower-right edge, a thin warm reflected line inside the
    lower-right outline.
  - **Brow and cheekbones:** a slight darker band above each socket (the brow overhang) and a small lit bump under
    the outer lower edge of each socket (cheekbones) with a short shadow under it.
  - **Eye sockets:** deep, not flat: near-black, with the upper rim darkest (overhang) and a thin lighter rim on the
    lower-inner edge of each socket (the socket floor catching light). Same 2 big ovals, same size.
  - **Nose hole:** small inverted heart/triangle, near-black, a 1-px light edge on its lower side.
  - **Jaw and teeth:** a short shadow band under the cheekbones; exactly 4 teeth, each a light silver block with a
    1-px highlight at its top-left and a darker bottom edge; 3 dark gaps between them.
  - **Balls:** bright-silver balls with the ball recipe: lit upper-left, crisp white specular at 10:30-11 (about 3 px),
    shadow lower-right, warm reflected crescent (#A68E91) at 4-7, 1-px outline.
  - **Bar:** a 2-px tube: a 1-px light line on top, a darker line below; where it meets the skull and the balls, a
    1-px dark occlusion.
  - **Skin:** each ball sits over its hole: a seat crescent and a soft contact shadow under the lower-right of each
    ball; the bar and skull float a little in front of the navel, so a soft cast shadow (#C08F88, deepening to the
    canon's #82413C inside the navel hollow) falls just below and a touch right of the skull and the bar.
- **Size:** keep (balls 12 px, skull 33 x 38 px, 75 px end to end). Up to about +10% on the skull only if the
  sockets/teeth need room at 1x.
- **Must NOT:** a dangling ring or dangling charm; a vertical bar; flat cut-out skull; cartoon "cute" skull with a
  smile or round eyes; a skull with more or fewer than 4 teeth; gold; photoreal chrome with reflections of a room;
  gems.
- **Three-quarter:** the skull turns with the belly (narrower, the far cheek closer to the far socket); the far ball
  partly behind the skull.
- **Profile:** the skull is seen nearly edge-on: a thin charm (about 4-5 px thick at 1x) with the rounded cranium
  silhouette, standing 3-5 px in front of the belly contour at the navel, the near ball on the belly beside the navel,
  the bar running into the skin; cast shadow into the navel below it.
- **From behind:** not visible. Nude set: unchanged, and no other body piercings are added.

---

## 4. Scales

### Full-body images (canon and turnaround, 1664 x 2496): pieces about 5-12 px

Paint at 8x (or at least 6x) and downsample with an area/Lanczos filter, then check at 1x. At this size each piece gets
only a few pixels per role, so use exactly these budgets:

| Piece | Size at 1x | Budget at 1x |
|---|---|---|
| Vampire bites, brow balls (7 px) | 7 px ball | 1 px outline; lit and shadow sides 2 px each; specular 2 px (at least 1 px reaching luma 220+); reflected light 1 px (a few AA pixels); contact shadow 1 px under the lower-right |
| Helix ball (8-9 px) | 9 px ball | as above, specular 2-3 px, post 1 px x 2-3 px |
| Navel balls (12 px) | 12 px ball | outline 1 px, specular 3 px, reflected 1-2 px, contact shadow 1-2 px |
| Hoops, septum (tube 5-6 px) | 5-6 px tube | outline 1, lit/stripe 1-2, dark core 1-2, reflected 1, outline 1 |
| Skull (33 x 38 px) | | every feature above fits; teeth 3 px wide with 1-px gaps |

### Phone rig face plates: about 2x

The face plates are built at 2x (the aligned 1280 x 1280 head images; `canon = 525 + x/2, 40 + y/2`) and shown at
about 1.9 device px per canon px. Every budget above doubles: a vampire bite is a 14 px ball with a 2 px outline, a
4 x 3 px specular oval, a 2 px reflected crescent and a 2-3 px contact shadow; the seat crescent and the post necks
become visible. The lobe hoops are about 32 x 46 px with 10-12 px tubes: the full stripe / core / reflected sequence
and the entry darkening must show. The studs ride with the lower lip in every mouth plate; their light stays fixed.

### Check crops

Judge every piece at x6 (like `spec/crops_before.png`), then at 2x and 1x side by side. A piece passes only if it
reads as a 3D object at 1x and 2x, not only at 6x.

---

## 5. Measurable checks (1x canon scale)

Baseline from the canon today, for the black balls (luma, 0-255):

| Ball | Brightest pixel | Upper-left minus lower-right half (inside) | Pale halo (ring vs skin) | Lower-right ring minus upper-left ring |
|---|---|---|---|---|
| #3 vamp, his R | 65 | -8 | +2 | -1 |
| #4 vamp, his L | 164 | +11 | +2 | +13 (brighter: the opposite of a shadow) |
| #2 brow top | 153 | -6 | +9 | 0 |
| #2 brow bottom | 74 | 0 | +4 | +6 |

Targets after the change (for every black ball, rings measured 0.5-2.2 px outside the ball edge):
- brightest pixel inside the ball at least 210, and it lies in the upper-left quadrant;
- upper-left half at least 12 luma brighter than the lower-right half;
- no halo: ring mean no more than skin + 3;
- contact shadow: the lower-right ring at least 10 luma darker than the upper-left ring;
- diameter 6.5-7.5 px (vamp bites and brow balls), 8-9 px (helix ball); centre within 1 px of the canon centre;
- #3 and #4 within 0.5 px of each other in size.

These are reachable: `spec/recipe_swatch.png` (built by `spec/tools/recipe_swatch.py`, a 7 px ball painted at 8x
with the black-gloss palette and box-downsampled) measures at 1x: brightest 217, upper-left minus lower-right +32,
ring vs skin -11 (no halo), lower-right ring minus upper-left ring -17 (a real contact shadow).

For every hoop and the septum: a profile taken across the tube at its upper-left must show outline, light (stripe,
luma 220+), dark core (luma under 80), then a lighter reflected band, then the outline. The silver pieces keep their
value order: septum and navel brighter than the ear hoops; #7 and #9 matching.

---

## 6. Keep exactly as the canon

- Places, count (10), colours (black: #2 #3 #4 #5; silver: #1 #6 #7 #8 #9 #10), gauge and orientation.
- The small dark dashes inside the helix fold of his left ear (about 992, 372 and 969, 410) are line art, not holes.
- His right ear shows only 2 pieces (its top is under hair). No nostril, bridge, tongue, cheek, nipple or other body
  piercings, in any view or in the nude set.
- Everything around the jewellery: lips, freckles, the 2 moles under his left eye, the navel moles, hair, line art.
