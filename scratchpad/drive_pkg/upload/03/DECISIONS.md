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
