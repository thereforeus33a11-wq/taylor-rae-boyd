export const meta = {
  name: 'taylor-v15-prep',
  description: 'Prepare the v15 art pass: one final per-view rulebook (tan two-step, pale strip, pinker pale, nipple barbells and bumps, side-view heights) and freckle tool v15 (real butt patch + light body scatter), each reviewed and fixed',
  phases: [
    { title: 'Build', detail: 'rulebook writer and freckle-tool builder in parallel' },
    { title: 'Review', detail: 'independent reviewers: user-intent + originals, realism, tool correctness' },
    { title: 'Fix', detail: 'each builder addresses its reviews' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const F14 = `${S}/fix14`, F15 = `${S}/fix15`

const CTX = `
## Who and what
Taylor is the user's OWN original adult comic character (21, a bike courier for Jim's Delivery, lean and fit). We are making her
character turnaround: four views (front, herleft = her left side, herright = her right side, back), each CLOTHED and BARE. The
bare version is a non-sexual anatomical reference for building and rigging a 3D/2D model of her. v14 is being finished right now
by other workers in ${F14}/<view>/ (latest files: clothed_v14*.png, bare_v14*.png, *_clean_* = before freckles). The next pass,
v15, applies the user's newest answers. YOUR job is to PREPARE v15 so the v15 artists can work from one clear source and one tool.
Do NOT modify anything under ${F14}, ${T}, or ${S}/research: copy what you need into your own folder under ${F15}.

## The user's newest answers (all in ${F14}/DECISIONS.md, sections K and L; read ALL of DECISIONS.md first)
- K1 T-shirt tan (not sports bra). K2 the red gem belly-button piercing exactly as in the originals. K3 band-aid on HER LEFT knee.
  K4 hair exactly as the originals, no darker crown. K5 NIPPLE PIERCINGS: a horizontal silver barbell through each nipple. Clothed:
  three bumps per breast in the shirt, the NIPPLE the BIGGEST (about 1.7x a ball bump's width, taller), between two smaller ball
  bumps. Bare: the nipples with the barbells. Evidence: ${S}/nip/ crops (p2_chest, p3_chest, p3_pierce_zoom...) of pages 2 and 3.
- L1-L6: real butt freckles (on the TANNED lower butt below the shorts' pale strip, carrying down the backs of the thighs as one
  patch, thinning toward the tan line, almost none under the shorts); light body scatter (L6 sets the numbers); real two-step
  T-shirt tan (dark forearms, neck V and stomach; MEDIUM tan in the T-shirt shape with SOFT edges at the sleeves, neckline and crop
  hem; pale under the denim shorts with CRISP lines); keep the even pale strip along the shorts' edges; untanned skin a touch
  pinker (PALE_R). L5 maps these onto the research questions Q1-Q7 (every HOLD is now NOW).
- Hands are fully tan (DECISIONS I). Face, face freckles, eyes: unchanged.

## Sources
- Research: ${S}/research/RULES_J.md (rev 2: per-view rules J1-J5b, colour tokens, widths, ramps, zone map J4.3, landmark check
  J1.5 with the side views' shorts and butt 45-80 px lower than front/back), TAN_FRECKLES.md, USER_SUMMARY.md, audit/tools/landmarks.py.
- The spec: ${T}/taylor_spec.md. The freckle tool v14b: ${F14}/freckles/ (README.md, freckles14.py, make_views.py, maps/,
  calibration.json/md), READY.
- Original comic art (ground truth, "always go back to the OG images"): ${UP}: pages 9a2d88df-image.jpg, 33a7fbe2-image.jpg,
  f0e82b9e-image.png; close-ups 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20,
  e0ecdde0, 34f934ad (files <id>-image.png or .jpg); af7a4a11 = the user's own corrected front. NEVER open or use cb07da2d.
- Tools: python3 with PIL, numpy, cv2. Zoom helper: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <int scale> <grid step>.
`

const RULES = `${CTX}
## Your task: the v15 rulebook
Write ${F15}/RULES_V15.md (folder ${F15}/rules/ for scratch): ONE final, unambiguous rulebook the v15 artists follow, built from
RULES_J rev 2 with every HOLD resolved per DECISIONS L5/L6 and K. No options left open, no "if the user...". Plain short sentences,
numbers in the views' own pixels (canvas sizes: front 1696x2528, the others 1664x2496).
It must cover, per view (front, herleft, herright, back) and for both the clothed and bare images:
1. Colour tokens: TAN, MED (the under-tee medium tan; give RGB/Lab values derived from the art's current TAN and PALE and the
   research's ~1/5 transmission), PALE_R (pinker untanned), shading rules (keep her full shading; no flat patches, no rims).
2. Every garment line with its width, edge type and ramp: shorts waistband, leg openings, rear crescent (crisp, 7-14 px freckle
   ramp, even pale strip kept); sleeves, V-neck, crop hem (soft: the J1.3 R ramp widths, MED under the tee); flip-flop straps;
   soles/palms; hands fully tan; band-aid her left knee. What the CLOTHED images show of each (the sleeve band, lower-breast strip).
3. Geometry: J1.5 landmark check and the side views' shorts/butt height fix (front and back are the master for heights);
   exact target y values per view, measured from the v14 images now present (use v14a if no later version exists, and say which).
4. K5 nipple piercings, per view: measure the nipple position and size on the v14 bare images; specify the barbell (silver,
   horizontal, ball size and bar length relative to the nipple, as the originals' bumps show), how it reads in each view (front:
   both; profiles: the near breast's barbell end-on/side-on; back: not visible), and the clothed version: the three bumps per
   breast in the shirt (nipple biggest, ~1.7x a ball bump's width, taller, in the middle), drawn in the comic's style (as in
   ${S}/nip/ crops), soft shirt folds around them. Also the navel ring (K2) unchanged.
5. Freckles: the L6 density plan as a zone list per view (where, density as map dots per 50x50 px, ramps), noting the face is
   unchanged and freckles go LAST via the v15 freckle tool (${F15}/freckles/, being built in parallel by another worker).
6. A per-view task list in order (what changes from v14 to v15), and an acceptance checklist the reviewers will use.
Cite the source rule (RULES_J section or DECISIONS item) for each rule. Write ${F15}/RULES_V15.md and return a short summary.`

const FRK = `${CTX}
## Your task: freckle tool v15
Build ${F15}/freckles/ from a COPY of ${F14}/freckles/ (copy the whole folder, then work only in the copy). Make TOOL_VERSION "15".
Change it to DECISIONS L1, L2, L5, L6 (and RULES_J J4.1-J4.4, J4.3 for zone order and transitions, where L6 does not override):
- Butt: the patch moves onto the TANNED lower buttock below the pale strip (the bare image's tan step / the clothed hem tell you
  where), densest at the calibrated comic crescent density, carrying down the backs of the thighs as ONE patch fading to the
  scatter level by about mid-thigh; it thins toward the tan line (crisp shorts edge: freckle ramp W 7-14 px, g(d) of J4.3);
  under the denim only the "spots on covered skin" of J4.3 (one or two faint spots per buttock); no cleft-end lobes; 0 within
  3 px of the gluteal fold crease, x0.5 within 10 px. The pale strip itself: none (it is unexposed skin).
- Body scatter (new areas, all four views where visible): forearms, upper arms below the sleeve (back/outer more), shoulders
  and chest under the tee (very light, J4.3 factors), fronts and sides of the thighs, outer hips below the cuff, shins, knees,
  tops of the feet, lower back below the hair, flanks, midriff, bare lower breast below the crop hem (light). Scaled per L6 so
  the densest scatter zone is about 1/3 of the butt peak. Zero on: the band-aid (her left knee), strap marks, palms, soles,
  nipples and areolae, the navel ring, the pubic tuft, the face (face untouched, byte-identical), hair, ink lines.
- Soft T-shirt edges: at tee lines (TAN -> MED) the field ramps down to the under-tee value, not to zero (J4.3 W soft values).
- Same field in the clothed and bare image of each view (one layer, garments hide part of it), deterministic seeds, the
  existing acceptance checks plus new ones: no density step parallel to any line except the one ramp; no rows/arcs; no dots on
  zero zones; face and everything outside the supports byte-identical; clothed/bare agreement where both show skin.
- Views share the same body: the her-right side is the her-left mirrored (except band-aid, logo, face lock, ahoge), and front/back
  scatter must agree with the profiles where the same skin shows.
- The tool must keep working when the v15 artists repaint the tan (MED under the tee, PALE_R) before running it: it finds the
  lines in the images; check that on a quick simulated repaint (e.g. tint a copy's under-tee skin toward MED) and say how.
- Demo it on the latest v14 images of all four views (clean, before-freckle versions where they exist: *_clean_v14*.png; else
  say what you used). Write ${F15}/freckles/demo/<view>_{clothed,bare}_v15demo.png, close-up crops (butt + backs of thighs, an
  arm, a thigh front, a shin) at 1x and 3x, side by side with the comic's crops, and the measured densities per zone.
- Update README.md and calibration.md for v15. Write ${F15}/freckles/READY only when every acceptance check passes.
Return a short summary with the CLI usage the v15 artists must run and the demo file list.`

const SUMMARY = { type: 'object', properties: {
  summary: { type: 'string' }, files: { type: 'array', items: { type: 'string' } },
  open_issues: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'files'] }
const DEFECTS = { type: 'object', properties: {
  verdict: { type: 'string' },
  defects: { type: 'array', items: { type: 'object', properties: {
    where: { type: 'string', description: 'file + section or box [x0,y0,x1,y1]' }, what: { type: 'string' },
    severity: { type: 'string', enum: ['high', 'medium', 'low'] } }, required: ['where', 'what', 'severity'] } } },
  required: ['verdict', 'defects'] }

const fmt = (rs) => rs.filter(Boolean).map(r => `Verdict: ${r.verdict}\n` + (r.defects || []).map(d => `- [${d.severity}] ${d.where}: ${d.what}`).join('\n')).join('\n\n')

const RULES_REVIEW = (built) => `${CTX}
## Your task: independent review of the v15 rulebook ${F15}/RULES_V15.md
The writer's summary: ${JSON.stringify(built)}
Be skeptical. Check: (1) every user answer in DECISIONS K and L (L1-L6) is applied exactly, with nothing left as an option, and
nothing contradicts them (e.g. no sports-bra tan, no glove tan, no freckles on the pale strip, shorts lines crisp, tee lines soft,
strip kept, PALE_R used); (2) against the original comic art: nipple bump layout (open ${S}/nip/ crops and the pages), navel ring,
band-aid side, hair; (3) numbers are measured, internally consistent and possible on the v14 images (spot-check a few landmark y
values yourself); (4) clear enough that an artist can follow it without guessing. Put scratch files in ${F15}/review/rules/.`

const FRK_REVIEW = (built, lens) => `${CTX}
## Your task: independent review of freckle tool v15, lens: ${lens}
The builder's summary: ${JSON.stringify(built)}
Tool: ${F15}/freckles/ (README.md, demo/). ${lens === 'realism'
  ? 'REALISM: open the demo images and crops at 1x and 3x next to the comic crops and real-skin facts in research/TAN_FRECKLES.md. Does the butt patch sit on the tanned lower butt and run down the backs of the thighs as one patch, thinning toward the tan line, with almost none under the shorts and none on the pale strip? Is the body scatter light, irregular, clumped, where the sun really hits, about 1/3 of the butt peak at most? Any rows, arcs, bands, stencil look, dots following an outline, evenly spaced dots, dots on zero zones (band-aid, nipples, navel ring, tuft, face, palms, soles, strap marks)? Do clothed and bare agree? Do the four views agree (same body)? Would the user, who said the old freckles looked unnatural, accept this?'
  : 'TOOL CORRECTNESS: run the CLI yourself on one view into ' + F15 + '/review/frk_tool/ (never write into the tool folder), check determinism (byte-identical reruns), that pixels outside the supports and the whole face are byte-identical, that the acceptance checks really test what they claim, that it adapts to a repainted tan (MED under the tee) and that the README usage works as written.'}
Report defects with exact file + box. Put scratch files in ${F15}/review/frk_${lens}/.`

const FIX = (what, reviews) => `${CTX}
## Your task: fix round for ${what}
Independent reviewers found the issues below. Address EVERY item (fix it, or say why not with evidence). Keep READY / the
rulebook consistent with the fix. Reviews:
${reviews}
Return a summary of what you changed and what remains open.`

phase('Build')
const [rules, frk] = await parallel([
  () => agent(RULES, { label: 'build:rulebook', phase: 'Build', schema: SUMMARY }),
  () => agent(FRK, { label: 'build:freckles15', phase: 'Build', schema: SUMMARY }),
])
phase('Review')
const [rr, fr1, fr2] = await parallel([
  () => agent(RULES_REVIEW(rules), { label: 'review:rulebook', phase: 'Review', schema: DEFECTS }),
  () => agent(FRK_REVIEW(frk, 'realism'), { label: 'review:freckles-realism', phase: 'Review', schema: DEFECTS }),
  () => agent(FRK_REVIEW(frk, 'tool'), { label: 'review:freckles-tool', phase: 'Review', schema: DEFECTS }),
])
phase('Fix')
const [rulesFix, frkFix] = await parallel([
  () => agent(FIX('the rulebook ' + F15 + '/RULES_V15.md', fmt([rr])), { label: 'fix:rulebook', phase: 'Fix', schema: SUMMARY }),
  () => agent(FIX('freckle tool v15 in ' + F15 + '/freckles/', fmt([fr1, fr2])), { label: 'fix:freckles15', phase: 'Fix', schema: SUMMARY }),
])
return { rules, frk, reviews: { rr, fr1, fr2 }, rulesFix, frkFix }
