# Lead decisions for v14 (read before you start; these settle the open questions from the v13 reviews)

v13 fixed a lot, but three independent reviewers per view found it is not ready to show the user. Every view's full
review list is in fix14/<view>/review13_findings.md. These decisions apply to all four views so they stay consistent.

## A. Start from v13, never go backwards
- Start from your view's v13 images (fix13/<view>/clothed_v13.png and bare_v13.png). Keep everything v13 improved.
- Where v13 made something WORSE than v12 (the reviews name these: outlines blurred, beaded or broken by the
  background-cleaning re-antialias pass; grey holes punched into the hair by a dehalo fill; ink lines eaten by fills),
  restore the v12 pixels there (v12 files: /home/user/kyoko-agent/taylor/<view>_v12.png and bare_v12/<view>_bare.png;
  v13 did not move geometry except the herright rescale, so v12 pixels line up for front, herleft and back. For herright,
  use herleft v14 mirrored, see K).
- Background/halo cleaning must never change an ink pixel or blur an outline. Remove a halo by repainting only the light
  pixels OUTSIDE the black line with the background grey, keeping the line's own anti-aliased edge.
- Regression guard (required): before you finish, make a difference map of v14 against v13 for both images, look at every
  changed region at 3x, and confirm each change is intended. Also confirm no outline got lighter, thinner or softer.

## B. Freckles (the user's actual complaint), one shared tool
- The user: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans,
  naturally it doesnt do that." Spec section 8 (revised for v14) is the rule. The v13 attempt went too far the other way:
  the canon crescent lost its dense stipple, the bare fields read as sparse dust or pepper specks, and the shoulder dots
  formed dotted arcs along the outline. All three are wrong.
- Use the shared, calibrated freckle tool in fix14/freckles/ (read its README.md). It is being built and checked in
  parallel with your work; it is ready when fix14/freckles/READY exists. Do the freckles as your LAST main step. If
  READY is not there yet when you get to them, do your other fixes and sweeps first and check again; it will be ready
  long before you finish. Do not write your own freckle renderer.
- Map: the buttocks carry one natural field per cheek. It is DENSE (comic-canon sandy stipple) over the lower and outer
  curve, which is what the clothed crescent shows. It thins gradually and irregularly upward and toward the cleft to a light
  sprinkle at the top, carries on faintly a short way onto the tan below, and stops before the gluteal fold. No density
  edge lines up with a hem or a tan line. The same field is used in the clothed and bare images (the clothed one shows
  only what the shorts leave visible, so the clothed crescent looks as densely freckled as in the comic).
- Shoulders: a light, irregular dusting centred on the shoulder tops and upper back that carries on across the sleeve tan
  line onto the outer/back upper arm (fainter on tan). Never a row, an arc or a band along an outline or tan line.
- Face: unchanged (approved canon).
- First remove the v13 body freckles cleanly (inpaint the skin, keep its shading), then apply the tool's field.

## C. Covered skin keeps its form
- In the bare image, untanned skin has the same form shading as the tan skin around it (light side, core shadow,
  reflected light, the roundness of each buttock and breast), just lighter and a little pinker (spec 8b). No flat beige
  panels, no hard-edged "sticker" highlight ovals, no shading that starts or stops exactly at a tan line (a core shadow
  crosses the tan line continuously; only the skin's base tone changes there).
- Tan lines: one crisp, natural 1-2 px step, one tone change only (never a second parallel band or a three-tone stack),
  smooth curves (no stair-steps, no blocky corners), following the clothed garment edge exactly.
- Spec 7-USER: the leg-opening band is ONE smooth even band. The folded cuff flap lies over it; the tan line never
  steps or zig-zags around the cuff flap's corner (no "boy-short tab", no vertical jog at the side of the hip).

## D. Linework standard
- Tapered black brush outlines as crisp as v12's best lines; the thin blue-grey rim band inside the silhouette, one clean
  band. No doubled, forked, broken, beaded or stair-stepped lines, no blobs where lines meet (joins are clean tapered
  junctions), no ghost lines from removed clothing (sleeve hems, collar, cuffs, visor), no specks, no smudges, no halos,
  no patch seams (front: the faint horizontal seams at y~958 and y~1241 must go), no areas softer or blurrier than the
  rest of the art (regenerated hands, feet, hair ends must match the crisp line weight).

## E. Anatomy decisions
- Feet (bare): the bare foot is the clothed foot with the flip-flop removed: same silhouette, same toe outlines, its sole
  contour on the clothed footbed line. Not longer, not lower. Y-strap pale mark, tan toes to the tips.
- Hands: the front view shows palm-forward hands with thumbs on the outer side (away from the body). Seen from behind,
  those same hands show their BACKS with the thumbs on the OUTER side and all four fingers. The back view currently has
  the thumbs on the body side: redraw both back hands (clothed glove and bare) as backs of hands with the thumbs on the
  outer side. Tip: a horizontally flipped front hand gives the silhouette seen from behind; draw the back of the hand
  inside it (knuckles, tendons, nails; glove back in the clothed image). The palm side of the fingers on the front's
  palm-forward hands is paler than the backs (palmar skin hardly tans); the glove tan line still shows on the backs.
- Nipples/areolae: a soft pinkish-brown areola disc with a slightly darker, small raised nipple. Never a dark or black
  ring around a pale centre (donut). Both sides match in size, tone and height. In profile the areola reads as a pinker
  cap at the breast apex. Both breasts get matching form shading and a natural curved underside (fold) on both sides.
- Front: the collarbones continue out to the shoulders (they don't stop at the old collar). On each side the hip V-line
  and groin crease are ONE continuous tapered fold, mirror-symmetric left and right.
- Pubic tuft (spec 7c and 8b): fine, anti-aliased, wavy cream-blonde wisps (cores #E4D0AA, edges #C4A886) growing down
  and in, a soft inverted triangle over the mons reaching down to just above the top of the cleft, sparse ragged edges,
  skin showing between strands, never a broom, fountain, block, haze or pixel sprite. Clothed front: the fringe above the
  waistband is spec 7c size (about 4.3-4.5 button widths wide, 2-3 tall) and rises past the pale waist strip into the tan
  (hair does not stop at a tan line). Profiles: in bare, soft cream wisps visibly at and slightly past the mons contour;
  in clothed, a few wisps at the belly contour just above the waistband. Same colour and density in every view.
- Back bare crotch: below the end of the buttock cleft the body closes with skin (a small soft rounded closure as in
  v12 bare), never background showing where the shorts' crotch was. Inner-thigh rim bands taper in; no hooks left over
  from the shorts.
- Navel in profile: a small notch in the belly contour with the piercing through its upper rim.
- Side views: no nostril stroke (spec: no nostrils). The far leg must not show as a thin parallel sliver along the near
  thigh, knee and shin (that reads as a doubled outline): hide it behind the near leg there; it may show only where it
  truly separates (lower shin, ankle and far foot).

## F. Out of scope (do not change; reviewers will be told the same)
- The face, including the face freckles (approved canon, also used by the live 2D rig).
- The front torso's slight turn (inherited from the user's own front af7a4a11).
- The far foot's height and placement in the side views, and the visor brim length.

## G. Process
- Fix coherently (regenerate or redraw a region with context, register, blend in a low-detail area), never paste
  visible patches. Verify every fix at 3-4x.
- Work through review13_findings.md item by item. In notes.md list every item as fixed / not changed (with the reason,
  e.g. out of scope or the reviewer was wrong, with evidence) / still open.
- Final full tile sweep of both images at 3x, plus the regression guard in A, before you return.

## H. NEW user feedback (2026-12-04, night). Overrides anything above where they differ.
The user, on the v13 sheet: "Her front pose isnt consistent with the rest of her views. Also her butt has smudges and parts
where it isnt soft, its uneven, jagged." Their markups: /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/75dcaad8-image.jpg
(the whole front view circled, clothed and bare) and .../f8a1848e-image.jpg (v13 bare back butt: both outer hips/flanks and the
lower-outer tan line of both cheeks circled). They re-sent the comic pages for reference: .../d177380e-image.jpg,
.../3e750ecf-image.png, .../cedb4680-image.jpg (same pages as 9a2d88df / 33a7fbe2 / f0e82b9e).

H1. ONE pose in all four views (turnaround standard). She stands relaxed and square to each view, weight even, feet about
hip-width apart (as in the back view). Arms hang relaxed close to her sides: about 8-10 degrees out from the body, elbows
nearly straight with a slight natural bend, a small gap between inner arm and waist, wrists at about the shorts-hem/crotch
height, hands beside the upper thighs. The back and side views already show this. The FRONT is the odd one out (A-pose: arms
about 30 degrees out, hands far from the hips, palms forward with splayed fingers) and is being re-posed to match.
Measured: the front's body widths already match the back's (hips 19.5 vs 19.7 % of height; thighs within 8 %); keep them.
The back's calves are about 10 % wider than the front's at 80 % height: check which is right against the side views.

H2. Hands, all views (replaces the hand part of E). Relaxed hands, palms toward the thighs and turned slightly backward,
fingers loosely together and gently curled, thumb relaxed beside the index finger.
- Front: the backs of the hands seen at an angle, thumbs on the inner/front side (toward the midline), little finger on the
  outer edge. Clothed: the back of the red fingerless glove. Bare: the glove tan pattern on the back of the hand.
- Back: the little-finger edge and part of the PALM; thumbs in front of the hands, mostly hidden, on the body side; curled
  fingertips visible. Bare: palm skin is paler (palms hardly tan); the glove tan line shows on the outer edge. Clothed: the
  palm side of the glove. (The back's v14a hands, backs facing the viewer with thumbs outward, matched the old palms-forward
  front and must be redrawn to this.)
- Sides: the near hand shows its back (outer side) with the thumb toward the front, as now.

H3. Butt (back view, and the butt in the side views): soft, smooth and even at 1x as well as at 3x. No smudges, mottling,
blotches, muddy or greyish patches, no noisy texture. The tan line is one smooth continuous curve with an even, crisp
edge (no stair-steps, wobbles or jags), the same quality as the shorts' leg opening, mirror-symmetric left and right.
Outer hips/flanks: smooth edges, no doubled bands or blotchy transitions. Light and shadow follow the round form like the
comic's butt close-ups (dbcb6747, 54c7567f, 3401617f): no perfect circles or ellipses of light (no "discs"), no shapes that
read as pasted on. Shading crosses the tan line continuously; only the base tone changes there.

H4. Out of scope, updated: the front's pose is now IN scope. If the front torso or hips read as turned compared with the
square back view, square them. The face itself stays out of scope (keep its pixels and the face freckles).

## I. NEW user correction (2026-12-04, night, after H). Overrides E, spec 8b "Hands" and anything else above.
The user: "Another thing.... her hands are tan. Not untanned cus her gloves."
- BARE images: the hands are fully tan, the same tan as the forearms, from the wrist to the fingertips, backs of the
  hands and fingers alike. NO glove tan: no pale wrist band, no pale back of the hand, no pale thumb, no tan line at the
  base knuckles or anywhere on the hand or wrist. Remove every glove-shaped pale area and glove tan line, repaint as
  continuous tanned skin with the hand's normal form shading, and keep the outline untouched.
- Palms (only where a palm shows) are a little lighter and pinker than the back of the hand, as on every person, with a
  soft natural transition along the side of the hand, never a hard glove-shaped edge.
- CLOTHED images are unchanged (red fingerless gloves; the fingers outside the glove are tan, as before).
- Reviewers: report any remaining glove tan in a bare image as a HIGH defect.
- Other points from the user's new canon documents (tan pattern of the upper body, feet, freckles on hips and thighs,
  hair, piercing) are being confirmed with the user and will be handled in a dedicated later pass. Do NOT change them
  in v14, and reviewers do not report them in v14.

## K. User answers on the canon conflicts (2026-12-04, late night). For the v15 pass (tan lines, freckles, piercings).
v14 workers: do NOT change these items in v14; they are applied in v15 on top of your results. Researchers and the v15
pass: these are settled, follow them. The ORIGINAL COMIC IMAGES win over the text documents wherever they differ.
K1. Upper-body tan: the comic's T-SHIRT tan (short-sleeve crop tee), not a sports-bra tan. (Research variant A.)
K2. Navel: the red gem belly-button piercing exactly as in the original images. No change to type or size.
K3. Band-aid: on HER LEFT knee (the viewer's right in the front view), as now. Not on the thigh.
K4. Hair: exactly as in the original images. Do NOT add a darker crown or any other colour change.
K5. NEW: NIPPLE PIERCINGS. The user: "If you look closely at the original images... look at all the parts of the images that
    have her chest visible. You can see the nipple piercings tenting her shirt with their outline." Seen in p3 f0e82b9e (sitting
    panel, crop ~ x 1100-1360, y 3180-3320 at full size: on HER LEFT breast a row of three bumps under the shirt, small ball,
    nipple, small ball; on her right breast the same, partly hidden at the edge) and p2 33a7fbe2 (standing panel, both breasts;
    bike panel, same). Crops: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/nip/.
    So: a HORIZONTAL straight barbell through EACH nipple, a small ball on each side of the nipple (each ball about half to
    two thirds of the nipple's width), the bar itself hidden in the nipple. Metal: polished silver (surgical steel), matching
    the silver ball of the navel piercing.
    - The user (follow-up): "Dont forget her nipples bumps that are also visible on her shirt. They the bigger ones inbetween
      the piercing bumps." The NIPPLE itself tents the shirt as the BIGGEST, most visible bump, in the middle; the two ball
      bumps either side are smaller. Measured on p3 (zoom): nipple bump about 1.7x the width of a ball bump and clearly taller
      (rounder, more raised); the balls sit close beside it, level with it. Never draw only the balls, and never make the
      three bumps the same size.
    - Clothed front and profiles: the comic's tenting, drawn the comic's way: three soft bumps in the white shirt at each
      nipple (small ball, BIG nipple, small ball), each with a thin dark ink arc on its lower side, a soft grey-blue shadow beneath and a light
      top; subtle, small, symmetric left and right. In profile only the near breast's bumps show, at the apex.
    - Bare front: both nipples pierced horizontally, two silver balls each, with a tiny specular highlight; the barbells
      level and mirror-symmetric; the areola/nipple rules of E still apply.
    - Bare profiles: on the near breast, the near ball shows at the side of the nipple; on the far breast nothing unless the
      apex shows.
    - Back views: not visible.
    - Check every original image with her chest visible (p1 9a2d88df, p2 33a7fbe2, p3 f0e82b9e and the close-ups) to confirm
      size and spacing before drawing; report what you measured.

## L. User answers on the tan and freckle research (2026-12-04, night). Apply in v15, with research/RULES_J.md.
Research: /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/research/
(TAN_FRECKLES.md findings, RULES_J.md rules, USER_SUMMARY.md). Where RULES_J offers options, these answers pick:
L1. BUTT FRECKLES = REAL: freckles sit on the TANNED lower buttock below the shorts and carry on down the backs of the
    thighs as one patch (lighter toward the inner thigh), thinning as they approach the tan line; almost none on the skin
    the shorts cover (at most one or two faint spots). Not a band on the pale strip, not over the whole cheek.
L2. BODY FRECKLES = LIGHT SCATTER where the sun really hits: forearms and upper arms, shoulders (through the tee, faint),
    fronts and backs of the thighs, shins, about a third as dense as the butt patch, irregular, never along an outline.
    Face unchanged.
L3. TEE TAN = REAL TWO-STEP (K1 still: T-shirt tan, not sports bra): dark tan on the forearms, neck V and the bare
    stomach; a MEDIUM tan in the T-shirt's shape (shoulders, upper arms under the sleeves, chest and back under the tee),
    with soft edges where the sleeves and hem move (riding); the skin under the denim shorts stays pale with crisp lines.
L4. Keep the even pale strip along the shorts' edges (7-USER), and make all untanned skin a touch pinker (less yellow)
    than the comic's.
L5. How L1-L4 answer research/RULES_J.md J6 (every HOLD below is now NOW in v15):
    Q1 tee zone = REAL (tee-covered skin -> MED; sleeve band and lower-breast strip in the clothed images -> MED).
    Q2 butt freckles = (c) REAL (J4.3 R map on the butt and backs of the thighs; back view and both profiles; clothed
       images through the shared layer). Q3 rest of body = SCATTERED, light (about 1/3 of the butt patch's density; J4.3
       zone map at that L). Q4 pale band = KEEP (w > 0 at every garment edge, as 7-USER). Q5 edges = REAL: crisp shorts
       lines, soft T-shirt lines (J1.3 R ramps on the sleeves, neckline and crop hem only; freckle ramp widths per J4.3).
    Q6 hue = PALE_R (a touch pinker). Q7 upper body = J3-A T-shirt tan (K1); no sports-bra tan.
    K5 (nipple barbells and bumps) and K1-K4 are also NOW. Face freckles unchanged.
L6. DENSITY, read literally from the options the user picked (where this differs from J4.3's one-knob physics, L6 wins):
    the butt patch is the densest body freckling. Its peak = the v14b tool's calibrated comic crescent density, but it sits
    on the TANNED lower buttock (below the pale strip) and carries down the backs of the thighs as ONE patch that fades to
    the scatter level by about mid-thigh. It thins toward the tan line (freckle ramp at the shorts edges: crisp, W 7-14 px).
    Under denim: spots only (J4.3). Body scatter: J4.3's zone order (forearms and fronts of thighs most, then upper arms
    below the sleeve, shins, lower back, flanks, midriff; under the tee 0.05-0.4x), scaled so the densest scatter zone is
    about 1/3 of the butt peak. Irregular, clumped, never along an outline, never an all-over spray. Face unchanged.

## M. User note on the front face (2026-12-05, 01:05): "her face seems off. Like its orientated wrong. I see it glitching.
## Should be facing straight ahead towards us." (marked on the v14 front, head and neck)
M1. FRONT VIEW HEAD = SQUARE-ON: head upright (no tilt), facing straight at the viewer (no turn), eyes looking straight at the
    viewer, features symmetric about the face's centre line (nose on the centre line, both eyes the same size and height, mouth
    centred), neck straight and centred over the collarbones. Fix the glitches: the black wedge under the image-right jaw, the broken
    jaw/chin line, any doubled or smeared strokes in the face and hair. Keep her on-model: the comic face (682ff3a1 close-up, the pages,
    the user's front af7a4a11), glowing aqua eyes with a white four-point star, neutral closed mouth, no fang, face freckles densest
    in a band under the eyes and lighter across the nose, the ahoge, the red visor, the hair lock crossing the image-left cheek, hair
    as in the originals (K4). Same head in the clothed and bare front images. This overrides the v14 "face is out of scope" note.
M2. v15 must also check the side views' heads against the standing "strict 90-degree profile" decision (the current her-left and
    her-right heads turn toward the viewer) and the back view's head; report, and fix in v15 if they break it.

### M1b. User note (2026-12-05): no original is square-on
- The user: "I dont think a single original image has her face completely facing forward." So the square-on head is CONSTRUCTED. Nothing in the originals can be copied as-is.
- Primary references are the two near-front panels:
  - page 1 (33a7fbe2-image.jpg), the middle panel, "Welp, we're on American soil...": near-frontal, both eyes, visor, ahoge, the lock over the image-left cheek;
  - page 2 (f0e82b9e-image.png), the bottom panel, "My head... ugh": near-frontal but tilted and hand-on-head. Un-tilt it, take the face only.
- Eye shape, the star highlight and the freckle band come from the close-up 682ff3a1.
- Then rotate to a true 0° yaw and roll and symmetrise:
  - nose on the centre line;
  - both eyes the same size and height;
  - a symmetric jaw with a clean line on both sides;
  - head upright, eyes on the viewer.
- Asymmetry is allowed only where the originals show it: the lock over the image-left cheek, and the ahoge.
- A reviewer must fail any head that still has a 3/4 turn: an unequal eye width or cheek width over 6% counts as a turn.

### M1c. User verdict on the regenerated front face (2026-12-05, 02:39). Overrides M1 and M1b where they differ.
- The user, on v15face (the generated square-on head): "We lost that quality with her face when ya fixed it. Ya just replaced it with a poor quality one."
- Measured at 3x (fix16/look/eyes_v14_vs_v15face_3x.png): v15face is soft and blurry. Its ink lines are thinner and grey, the freckles are smudged instead of crisp dots, the colours are washed out, and the eye detail is lost. v14 had crisp bold ink, crisp dots and saturated colour.
- **Rule: QUALITY FIRST.** The front face must keep v14's pixel quality: the same crisp tapered black ink, crisp freckle dots and saturated colour. NO generative redraw of the face or its features (no image model output anywhere in the face, eyes, brows, nose, mouth, freckles or jaw).
- Straightening is done with ORIGINAL pixels only:
  - rigid de-roll, supersampled;
  - mirroring the better half or feature (allowed asymmetries kept: the lock, the ahoge);
  - small local moves of features;
  - small warps resampled at 4x, then edge-limited re-sharpening;
  - fitted vector strokes matching the original stroke profile, only where a line must be redrawn (for example the jaw).
- Freckles keep v14's own dots. Never mirror freckles into an identical pattern: re-place original dots so the band looks natural.
- Quality gate (must pass):
  - ink edge width (10-90 % rise) no wider than v14 + 0.15 px;
  - Laplacian variance of the face region at least 95 % of v14's;
  - freckle dot count and contrast at least v14's;
  - skin and iris saturation within 3 % of v14;
  - a 3x side-by-side with v14 where nobody could call the new face softer.
- Quality references the user sent with the complaint (read only):
  - uploads a86af2a7-image.jpg: another artist's character, used ONLY as a quality bar: crisp bold ink, sharp eyes and lashes, distinct irregular freckle dots, soft blush. Do NOT copy its design (hair, eye colour, makeup, clothes).
  - uploads 5c2650c6-image.png (= 6791624c): her smile teeth, the two slightly prominent front teeth with a small gap. The neutral turnaround keeps the closed mouth (spec), so this applies only if the user asks for an open smile on the front view.

## N. User notes (2026-12-05, about 02:50)
- N1. Front face stays NEUTRAL: closed mouth, one thin line. "Just the smile (her teeth for expressions that need em)." The smile teeth (5c2650c6 = 6791624c: two slightly prominent front teeth with a small gap) are used only on expression sheets and smiling panels.
- N2. "Her breasts on her front view are not the same size, proportions as her side view ones." Fix the FRONT view (clothed and bare) to match the side views:
  - the same levels in aligned units (breast top, apex/nipple, underbust fold);
  - a width and roundness consistent with the side projection;
  - a small, natural, round bust, matched left and right.
  The side views are the reference. Report any side-vs-OG conflict instead of changing the sides. Job: fix16/chest (chest region only; the face job owns the head and neck). The v15 pass adds the K5 piercings and bumps on top.

## O. User notes (2026-12-05, about 03:10): lost body definition and the missing vulva. Overrides anything above where they differ.
- The user: "what happened to some of her features like her lines that gave detail and definition to her buttocks? To her
  back, abdomen? Plus the rest? Another thing is you completely removed a essential part of her anatomy that makes her a
  female in her naked front view."
- What was measured (fix16/look/bare_back_versions.png, bare_front_versions.png, full_v12_v14_fb.png, full_v12_v14_sides.png):
  - The v13 and v14 cleanup passes smoothed away interior definition lines and form shading.
  - Back: v12 had spine and lumbar lines, lower-back dimples, form shading on each buttock and the gluteal folds (the
    crease where buttock meets thigh), plus the small crotch closure. v14 keeps only a tiny sacral V and weak folds.
  - Front bare: the vulva cleft is a clear ink line in v12, v13 and v14a. In v14 it has shrunk to a faint mark under the
    tuft. This is a regression: restore it.
  - "The rest": compare against the originals (OG pages 33a7fbe2, f0e82b9e, 9a2d88df; the user's own front af7a4a11; the
    page 05b4bed0). The OG style has bold interior definition everywhere skin shows:
    - the ribcage line under each breast and the rib or serratus hints on the flanks;
    - the ab centre line and ab separations;
    - the obliques and the hip V;
    - the navel;
    - the collarbones and the sternal notch;
    - knee shapes (kneecap and the lines around it), thigh muscle lines, the shin and calf lines, and the ankle bones;
    - from behind: shoulder blades, spine, lumbar dimples, both buttock forms with their folds, and the backs of the knees.
- **O1. Restore every definition line the OG style and the earlier versions had, on all views.**
  - Bare: front, back, her-left and her-right.
  - Clothed: wherever that skin shows (abdomen under the crop top, legs, back of the thighs below the shorts, arms).
  - Same line in the same place in clothed and bare.
  - Cross-view consistency: a feature at a given height in one view sits at the same height in the others (knees,
    gluteal folds, navel, ribcage line).
- **O2. Front bare: restore the vulva.** A simple, clean, non-explicit comic anatomical cleft: one short tapered ink line
  down the centre from just below the tuft's lower tip to the crotch, with the soft contour of the mons. The size and
  placement follow v14a and v13, which the user had not objected to. Spec E applies: the tuft ends just above the top of
  the cleft. Back bare: keep the small crotch closure (E). Profiles: the mons contour and the tuft as in E; no cleft
  visible in profile.
- **O3. Quality: the M1c rules apply to the body.**
  - No generative redraw: lines are fitted vector strokes in v14's own ink style (the same colour, tapered ends and peak
    width as v14's existing interior lines), rendered supersampled.
  - Form shading is a soft multiply tone matching v14's existing shading.
  - Every pixel outside the stroke and shade mask stays byte-identical to the base.
  - Lines may be traced from v12, v13 or v14a after registering that version to the v14 body. Copying pixels from those
    versions is not allowed: they are softer, or the pose differs.
- **O4. Masks.** Do not touch the head and neck (job fix16/front, the face) or the chest region (job fix16/chest): the
  breasts, areolae and underbust fold, top of the bust to 12 px below the underbust fold.
  - The ribcage line under the bust starts below the chest mask.
  - Output a separate RGBA definition layer per image, so it composites on top of v14 + v16face + v16chest in v15.
- **O5. Review.** A reviewer compares every view with the OG at matching scale and fails it if any feature listed above
  is missing, misplaced or softer than v14's crisp ink, or if the vulva cleft is missing or exaggerated.

## P. User note (2026-12-05, about 03:25): the body outline. Overrides anything above where they differ.
- The user: "You gotta also look at the outline of her body. I notice alot of errors, cuts, smudges and uneven jagged
  lines or features. Doesnt seem natural."
- What was measured on v14 at 2x (fix16/look/outline/*.png):
  - the black outline wobbles and has bumps, notches and kinks where the anatomy has none: ankles, wrists, elbows,
    thighs, the buttock contour;
  - its width jumps irregularly; there are cuts and steps (for example the front torso and arm near the hair, and the hair strands);
  - the blue-grey rim band has a jagged, stair-stepped inner edge, and in the profiles it sits OUTSIDE the black line,
    which reads as a halo;
  - feet and toes are blobby and smudged: the front toes, and the back heels, which are bulbous and unnatural;
  - hand and glove outlines are lumpy;
  - there are smudges and blotches on the skin (for example a purple-grey smear at the front hip tan line).
- **P1. One clean outline.** Every silhouette and contour line is one continuous, crisp, tapered black brush line:
  - this covers the body, the clothing and the hair below the head, and the internal contours (limb overlaps, fingers,
    toes, clothing edges, hair strands, the crotch and thigh gap);
  - no cuts or gaps, no jaggies or stair-steps, no wobble, bumps, notches or kinks the anatomy does not have, no doubled
    lines, no blobs at joins, no halos.
  - Width is a natural brush profile matching the OG: a little heavier on the shadow side and under curves, lighter on
    the lit side, changing smoothly; tapered where lines end or tuck in.
- **P2. Rim band.** One thin, clean blue-grey band INSIDE the black line, of steady width with a smooth anti-aliased
  inner edge, in every view. Never outside the line, never doubled.
- **P3. Clean-up.** Remove smudges, specks, stray marks, blotches and colour bleeds on the skin, clothing and background.
  Keep every real feature: freckles, tan lines, definition lines, shading, the band-aid, piercings, the tuft, the
  logo and the shorts' stitching.
- **P4. Natural shapes.** Fix shapes that look wrong against real anatomy and the OG, with small local reshapes only:
  feet and toes (front toes, back heels and soles), ankles, wrists, hands and gloves, elbows, knees, the crotch and
  thigh gap, hips and the buttock contour. Global geometry stays with the v15 pass and is not done here: height,
  proportions, landmark positions, the front arm asymmetry, shorts length.
- **P5. Quality and masks (as M1c and O3/O4).**
  - No generative redraw: outlines are re-inked as fitted vector strokes rendered supersampled; filled areas next to a
    moved line are extended from the neighbouring original colours.
  - Pixels outside the change mask stay byte-identical.
  - Do not touch the front head and neck (fix16/front), the front chest box (fix16/chest), or the profile heads
    (rebuilt in v15). Those jobs must meet P1 and P2 on their own regions.
- **P6. Merge order for v15:** v14, then the outline job (fix16/outline), the face (fix16/front), the chest (fix16/chest),
  the definition layer (fix16/defs, clipped to the new skin mask, inside the outline), then the v15 items.
- **P7. Standing rule (the user, 2026-12-05, about 03:35: "This applies to all versions and all views.").** Sections O
  (definition lines and anatomy) and P (clean, natural outline and rim band, no smudges, natural shapes) apply to EVERY
  image of Taylor, now and in every later version, not only this repair:
  - all four views, clothed and bare;
  - v15 and every version after it;
  - the front face job (fix16/front) and the chest job (fix16/chest) in their own regions: both started before P was
    written, so the merge step re-checks their outlines and band against P1 and P2 and fixes them there;
  - the profile heads rebuilt in v15;
  - everything derived from the turnaround: the expression, viseme, blink and gaze sheets; the live app rig
    (taylor/live/rig: body.jpg, the 55 face plates and 6 mouth plates, hair_front.png). The rig was built on an older
    front, so it is rebuilt from the final front (new face, outline and definition lines) and must meet O and P too;
  - any future pose, panel or sheet.
  - Every reviewer from now on checks O and P on every image it reviews, whatever else it is reviewing.
  - The archived versions in Drive "02 Art - every version" stay as history, unchanged.

## Q. Lead answers to the RULES_V15 rev 2 gates (2026-12-05, about 03:45)
- G3: (b). Tan ramp R 80 and freckle W 80 at the crop hem (L5 literally).
- G4: (c). Hand backs 1.4 L; palms 0.
- G6: (a). The rear crescent is a lens, as the comic draws it (K: the comic wins).
- G7: move the logo off the bump cluster, as in the comic and af7.
- G1 (profile and front heights) and G2 (K5 spacing): pending an independent check of the originals
  (workflow g1-proportions-check, output fix15/g1/G1_DECISION.md). Rule: the originals win, then the spec; all four views
  must end up sharing landmark heights.
- G5 (pale tone): the user is shown fix16/look/pale_skin_options.png. Until they answer, the default is PALE_R (their
  earlier answer was "pinker"). Only the full retone waits on this.

## R. User notes (2026-12-05, about 04:00): pale tone chosen, and which images are ORIGINALS. Overrides every earlier section and every job prompt where they differ.
- **G5 answered by the user: Option 3, PALE_R (248,197,181) / (212,156,138).** "Yeah. Option 3 is good." (sheet:
  fix16/look/pale_skin_options.png). The full retone may run once the repair jobs are merged.
- The user: "Keep in mind to constantly look at the original images." They also sent uploads 2ce65b02-image.png (a
  full-body front floating in the sky, choker, fang smile, black flip-flops) and said: "it has deficiencies of its own.
  Not an original. Its a render of em. The rest of the images you can still use tho."
- **R1. af7a4a11-image.png and 2ce65b02-image.png are RENDERS, not originals.** They are the same render family: the same
  1664x2496 canvas, the same sky, the same pose. Earlier sections and job prompts called af7a4a11 "the user's own
  corrected front" and "the best line reference". That is WRONG from now on.
  - Never use either render as the truth for line style, anatomy, proportions, colours or details.
  - Use them only for what the originals do not show (for example, the overall standing pose of a full-body front), and
    never against an original.
  - Where a render and an original disagree, the original wins.
  - The v14 front was built from af7a4a11, so its proportions and details are suspect wherever the originals or the spec
    (which was derived from the originals) disagree. This bears on G1 (fix15/g1).
- **R2. The ORIGINALS: the comic art, the truth for everything.** One id per unique image; duplicates are listed in brackets.
  - Pages: 33a7fbe2 page 1 [8cf32e8e a79e8729 b79e8701 cedb4680]; f0e82b9e page 2 [3e750ecf 51a623d1 9be6ed5d];
    9a2d88df page 3 [52eda1e5 c7f59bf5 d177380e]; 05b4bed0 (the page with her from behind in shorts).
  - Panels and crops:
    - 682ff3a1 face close-up;
    - 90a10867 eye;
    - 7570699c;
    - e0ecdde0 [fb855a25] feet and bike;
    - 47a9aab9 [5d0cc2a9 e588cf40] abdomen from below;
    - de98bf99 [eb06e4b5 f95292aa] buttocks;
    - 54c7567f [dbcb6747 f7755fe7] buttocks;
    - 12798f63 [24536e9f c3531d4f] abdomen and hands;
    - 3401617f [e7c77282] side-back buttock;
    - 6df88b20 on the bike;
    - 58a6821a [bb4be775 c59e6b45] sitting;
    - 34f934ad shorts front;
    - 0d02bfb4 the "You sir, are very very annoying!" panel;
    - 5c2650c6 [6791624c] her smile teeth.
  - All uploads are in /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/<id>-image.<ext>. Never open cb07da2d.
- **R3. Not references (feedback only):** our own outputs with the user's red markups (1d805ead, c49980d5, 7b667c00,
  7f9a648c, b3e1c231, 049d8a50, f8a1848e, 75dcaad8, 8fc4c1b2). They show WHERE the user saw a problem, not what is right.
  a86af2a7 is another artist's character, a quality bar only (M1c).
- **R4. Every job, artist and reviewer compares its work against the ORIGINALS (R2) at matching scale.** This covers line
  style and weight, definition lines, outline, anatomy, proportions, colours, freckles and details, and runs
  continuously, not once at the start. A reviewer fails work that follows a render where an original shows otherwise.
- R5. Page numbers differ between documents: taylor_spec.md calls 9a2d88df p1, 33a7fbe2 p2 and f0e82b9e p3, while some
  job notes number them differently. Always cite pages by id. taylor_spec.md now marks af7a4a11 as a render (a backup of
  the old spec is at fix15/g1_spec_backup_before_R.md).

## S. Lead answers to G1 and G2 (2026-12-05, about 05:40), from the originals-only check (fix15/g1/G1_DECISION.md)
- **G1 = D-final, the crown-anchored originals canvas** (G1_DECISION.md §0, §3 targets, §4 per-view moves, §5 method).
  - 1 HH = 333 px; crown to bare sole 2291 px (6.88 HH).
  - Torso targets from the originals: eye 0.58, nipple 1.50, navel 2.40, CF waistband 2.97, button 3.03, crotch 3.29 HH.
  - The legs keep the knee joint the three views already share.
  - Front: the navel, shorts and foot move; the foot is 32 px too tall, left over from the render's hanging foot.
  - Back: the crotch, buttocks and fold, rear hem, sleeve band, lower leg and foot move.
  - Profiles: the bust level (+14.5 px down to the originals' and the front's level), the rear waistband, rear hem,
    buttock and fold (−89 px) move.
  - Common frame afterwards: crown y 89, sole y 2380 in every file.
  - The spec's eye 0.54 and crotch 3.48 came from the render and are superseded; G1-C is NOT used.
  - Runs in v15 as the first geometry step on the merged base (v14 + outline + face + chest + defs), with the identical
    field for clothed and bare. Ink is re-rendered from the jobs' vector JSON, so lines stay crisp.
  - The herleft and herright outline curves.json must exist first.
- **G2 = B.**
  - Clothed: three separate bumps per breast at nipple x ±23 (every original shows clear gaps).
  - Bare: 4 px balls at ±11, with about 5 px of a 1.5 px silver bar visible between nipple and ball (§5.2 amended).
  - The 12 px clothed/bare offset goes in the rig notes.
- **N2 conflict, reported to the user:** the profile bust moves down 14.5 px. Under R the originals win over the side
  view; only its level changes, not its shape or size.
- **de98bf99** [eb06e4b5 f95292aa] carries an "AI-generated content" label (fix15/g1/dec/crops/de98_label.png). It is
  probably an app-enhanced copy of the 05b4bed0 panel. Until the user answers, it is treated as secondary like the
  renders: use 05b4bed0 for that panel. No other original carries such a label (fix16/look/originals_corners.png).
- Logged for a later silhouette pass (G1_DECISION §7.4): the front waist width and level against the back, the back's
  wider hips and thighs, the front calves' asymmetry, and the back fingertips.

## T. User notes (2026-12-05, about 05:50)
- de98bf99 [eb06e4b5 f95292aa] IS an original. The user: "the ai generated thing is just cus I cleaned it up. Its fine."
  The label comes from the user's own clean-up tool. It goes back on the originals list (R2); ignore the label.
- The user circled the front heads (bare and clothed) on the G1 check sheet: "I see you still have the face orientated
  wrong. I thought you fixed that?" That sheet was built from the frozen v14 inputs, which still had the old 3/4 head;
  the straightened head (fix16/front, v16face) was still in final review.
  - **T1. Every sheet shown to the user uses the newest parts** (v16face, v16chest, outline, definition lines), or says
    in large type on the sheet which parts are old.
  - **T2. Lead's look at v16face against the originals** (fix16/look/face_v14_vs_v16face.png). The face reads square-on
    now (eyes level, V chin on the axis, visor centred). Still to check and fix in the face job's finish:
    - the visor reads as a flat headband with a heavy outline; it needs the bill's depth from the front as in the
      originals, symmetric;
    - the nose is still an angled 3/4 stroke slightly left of the axis; in a straight-ahead view it sits on the centre
      line, drawn the way the near-front original panels draw it;
    - the soft shadow under the chin onto the neck should be symmetric, as in the originals.

## U. User question (2026-12-05, about 06:00): "Why does v15 versions look better than your v16 ones?" Overrides M1c's method and M3/T2 where they differ.
- The lead's answer (fix16/look/v15face_r1_r2_v16.png):
  - v15face (r1 and r2) is a real front-view drawing: a natural round face, the visor bill with depth, the nose on the
    axis with soft shading, a chin shadow, soft blush, and the hair framing the face.
  - v16face is the old 3/4 drawing pushed toward the front. Moving pixels cannot create what a 3/4 view hides, so it
    reads flat and pasted: a flat headband visor, a turned nose, a wide hexagonal jaw, no chin shadow.
  - M1c's "original pixels only" method fixed the quality and lost the design.
  - v15face's only fault was pixel quality: soft greyish ink, smudged freckles, washed-out colour.
- **U1. The front head = v15face's DESIGN at v14's QUALITY** (job fix16/face17, output v17face).
  - The geometry, construction, visor, nose, mouth, jaw, chin shadow, blush and hair framing come from v15face (r1 or
    r2, per region, whichever is better against the originals).
  - The pixel quality must meet or beat v14 on M1c's gate: crisp bold black tapered ink, crisp distinct freckle dots,
    v14's saturated colour, and crisp eyes with v14's star, liner and lashes.
  - Allowed: re-ink v15's lines as crisp vector strokes; transplant v14's own crisp features (eyes, liner, brows,
    freckle dots, mouth line) into v15's positions by rigid moves or small supersampled warps; recolour fills to v14's
    palette, keeping v15's shading; edge-limited sharpening.
  - No new image-model output in the final pixels. v15face is the design source; its soft pixels must not survive
    where a line or a dot is.
  - N1 (neutral, closed mouth), M1 (square-on, the 6 % rule), R (the originals win) and P (clean outline) all apply.
- v16face (fix16/front) is kept as a fallback only. Its job was stopped.

## V. User note (2026-12-05, about 06:10): "They look off." (about the front heads: v14, v15 r1/r2, v16). Overrides U where they differ.
- Lead's comparison against the originals (fix16/look/faces_vs_originals.png: 33a7fbe2 middle panel, f0e82b9e bottom
  panel, 682ff3a1, then v14, v15 r1, v15 r2, v16). What is off in ALL our heads, worst first:
  1. **Visor too small and sitting too low; crown dome too big.** In the originals the visor is a TALL, WIDE band (about
     1/5 of the head height, nearly the full head width) worn high, with only a small cap of crown hair above it. Ours
     is a thin band with a big smooth helmet-like dome of hair above it.
  2. **Hair too smooth and helmet-like.** The originals have layered, pointed locks and loose strands, bangs falling over
     the forehead and between the eyes under the visor, and side locks that flare a little. Ours is a smooth curtain
     with a hard outline.
  3. **Brows too heavy** (v14, v16). The originals' brows are thin dark arched lines, partly hidden behind the bangs.
  4. **Freckles too dark and coarse** (v14, v16). The originals have fine, small reddish-brown dots over a clear pink
     blush (with light diagonal hatching in 682ff3a1). v15 is closer.
  5. **Face shape:** the originals have a narrow face with a pointed V chin and a slim neck. v16's wide hexagonal jaw is
     off; v15 is closer.
- **V1. The design target is the ORIGINALS, not v15.** v15face is only the starting construction for a square-on head.
  Fix 1-5 against the originals at matching scale. Eyes keep v14's crisp pixels (the shape matches 682ff3a1).
  N1 neutral and M1 square-on still apply. U's quality rule still applies: v14-level crispness.
- The user is asked to confirm this list and add anything missed.
- **V2. The eyebrow notch** (the user: "Dont forget that notch in one of her eyebrows. You can see it in the originals").
  - It is on her LEFT eyebrow: image-right in the front view and in 682ff3a1 and 7570699c.
  - It is a clean slit in the outer third, splitting the brow into a long inner arc and a short outer segment, with a
    narrow skin gap between them. Evidence: fix16/look/brow_682_3x.png (682ff3a1) and fix16/look/brow_7570.png
    (7570699c, a near-front panel).
  - Every view where that brow shows: front, and the her-left profile (the near brow). Not her right brow. Also every
    expression plate, rig plate and sheet (P7).
  - It is missing from v14, v15 and v16. A reviewer fails any head where her left brow is visible and unnotched.
- **7570699c is the best near-front original for the head**: the tall wide visor worn high with a small crown cap, the
  thin arched brows with the notch, and bangs between the eyes. Use it first for the front head.

## W. Front chest pick (fix16/chest, 5 Dec)
- W1: CLOTHED front chest = fix16/chest/clothed_v16chest_shade0.png (no shirt form shadow). The shadow build (clothed_v16chest.png) adds a flat lavender slab with a peak between the breasts; it is not in the originals (33a7fbe2 / 9a2d88df show a plain white shirt over the bust, grey only at the side wedges). Reject it.
- W2: BARE front chest = fix16/chest/bare_v16chest.png. Mask for the clothed pick: fix16/chest/mask_clothed_v16chest_shade0.png; bare: mask_bare_v16chest.png.
- W3: Levels held: top 535, nipple 579, hem 605/618, tan line 627, fold 651, width ~130. Logo, head, neck and hair untouched. K5 bumps and the G7 logo move remain v15 work (the right nipple sits on the E of DELIVERY until G7).
- W4: Merge order stays P6 (v14 -> outline -> face -> chest -> defs).
