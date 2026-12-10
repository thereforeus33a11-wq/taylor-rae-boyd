export const meta = {
  name: 'taylor-front-repose-14',
  description: 'Re-pose Taylor\'s front view (clothed + bare) to match the other views, apply the v14 fixes, review through four lenses, fix again, review again',
  phases: [
    { title: 'Fix', detail: 'artist agent re-poses the front arms and hands and applies the v14 fixes' },
    { title: 'Review', detail: 'four independent reviewers: natural body, linework, on-model, pose consistency' },
    { title: 'Fix2', detail: 'artist addresses the reviews' },
    { title: 'Final review', detail: 'three reviewers per view on the final images' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const F = `${S}/fix14`

const VIEWS = {
  front: { size: '1696x2528', v12c: `${T}/front_v12.png`, v12b: `${T}/bare_v12/front_bare.png`,
    orient: 'Front view. Image-left is HER RIGHT side. The face lock crosses the image-left cheek, the JIM\'S DELIVERY logo is on the image-right chest, the band-aid is on the image-right knee (her left), the ahoge tip falls to image-right.',
    geom: 'Keep the canvas, the head (face pixels), crown and sole heights, torso, hips and legs of v13 (overlay within about 3 px). The ARMS AND HANDS change: re-pose them per DECISIONS H1/H2. Square the torso/hips only if they read as turned against the square back view (H4).' },
  herleft: { size: '1664x2496', v12c: `${T}/herleft_v12.png`, v12b: `${T}/bare_v12/herleft_bare.png`,
    orient: 'Strict 90-degree profile facing IMAGE-LEFT, showing HER LEFT side. The band-aid is on the near knee (her left).',
    geom: 'This is the MASTER side view: keep its geometry (crown about y 97, soles about y 2399). Do not rescale it.' },
  herright: { size: '1664x2496', v12c: `${T}/herright_v12.png`, v12b: `${T}/bare_v12/herright_bare.png`,
    orient: 'Strict 90-degree profile facing IMAGE-RIGHT, showing HER RIGHT side. It must mirror the her-left view (the master side view) in proportions, heights, silhouette and leg shapes. The band-aid is on the FAR knee (her left).',
    geom: 'v13 already rescaled this view to match her-left (it is close to an exact mirror of her-left v13). Keep that geometry. NOTE: v12 pixels do NOT line up with v13 here (v13 was rescaled); to restore lost line quality use her-left (mirrored) or redraw.' },
  back: { size: '1664x2496', v12c: `${T}/back_v12.png`, v12b: `${T}/bare_v12/back_bare.png`,
    orient: 'Seen from directly behind. HER LEFT is image-left. The ahoge tip falls toward image-left.',
    geom: 'Keep the pose, silhouette, size and position of v13 (overlay within about 3 px) unless a defect needs a change.' },
}

const COMMON = `
## Who and what
Taylor is the user's OWN original adult comic character (a woman in her early twenties, a bike courier for Jim's Delivery,
lean and fit). You are working on her character turnaround: four views (front, her-left side, her-right side, back), each in
a CLOTHED version and a BARE-SKIN version. The user asked for the bare version as an anatomically correct, non-sexual
reference for building a 3D/2D model and rigging her, so the pose must stay consistent across views and between clothed and bare.

## The user's words
"You've fragmentated. Look at her body. Alot is glitchy, smudged, etc. Look over it. I aint gonna tell you whats wrong. There
is alot of small things that are incorrect aka problems (uneven and unsmooth things and some of it is just a few pixels while
others involve bigger areas of issues). Always go back to the OG images for help."
Newest: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans, naturally it doesnt
do that. Do your research and fix said discrepencies, not including what I said." So beyond the freckles, everything that would
not happen on a real human body must be fixed too.
Earlier about the bare front: "Glitches, smudges, unsmooth lines". The goal is ONE clean, professionally drawn comic
illustration per image, faithful to the original comic art, with no visible seams or patches.

## READ FIRST: lead decisions
${F}/DECISIONS.md settles the open questions from the v13 reviews (start from v13 and never go backwards, the shared freckle
tool, covered-skin form, tan lines, linework standard, feet, hands, nipples, tuft, crotch, side-view far leg, out-of-scope
items, process). Follow it. It overrides older notes where they differ.

## Ground truth: the original comic art (the "OG images")
Folder: ${UP}
- Full pages: 9a2d88df-image.jpg (page 1), 33a7fbe2-image.jpg (page 2), f0e82b9e-image.png (page 3).
- Close-ups: 12798f63 (waist strip, pubic tuft, abs), e588cf40 / 47a9aab9 (from below), 7570699c, 3401617f / e7c77282
  (side-back, butt), dbcb6747 / 54c7567f (buttocks from behind), eb06e4b5 / de98bf99 (rear, lower-back band), 682ff3a1 (face),
  c59e6b45 / 58a6821a (sitting), 6df88b20 (on the bike), e0ecdde0, 34f934ad (crotch close-up on the bike), 90a10867,
  8cf32e8e (page 2 waist panel). Files are named <id>-image.png or .jpg.
- af7a4a11-image.png is the user's own partly corrected front (proportions and style).
- 049d8a50-image.jpg and b3e1c231-image.jpg are the user's markups of older views.
- NEVER open or use cb07da2d-image.png.
The written spec is ${T}/taylor_spec.md (sections 7, 7-USER, 7a-7e tan lines and tuft; 8 freckles, revised for v14; 8b natural
skin; 9 legs and feet; 10 per-view visibility; 12 checklists).

## Standing decisions (do not change)
glowing aqua eyes with a white four-point star; NO fang; neutral closed mouth; band-aid on HER LEFT knee; strict 90-degree side
profiles; no backpack; dry matte skin; plain light-grey background; dark plum flip-flops (clothed); crisp, even pale tan bands
hugging every clothing edge; small cream-blonde pubic tuft; pale freckled buttock crescents under the high cheeky cut; navel
piercing (silver ball above, red gem below); the comic style of the originals: tapered black brush outlines, cel shading, and
the thin blue-grey rim band INSIDE the silhouette edge. Bare version: no clothing or accessories; the band-aid and navel piercing
stay. Tan lines show where clothing covered her: crop top with short sleeves and V-neck, shorts (waist strip continuing under the
tuft), fingerless gloves (pale wrist to just past the base knuckles, fingers tan), flip-flop Y-straps (toes tan to the tips).

## Tools
- Image editing via Venice (the session's network proxy injects the API key; never read, print, or store any key):
  python ${S}/gen5.py <outdir> <tag> <prompt.txt> <ref1.png,ref2.png,...> <model>:<n>
  Env: RATIO (2:3, 1:1, 3:4, auto), RES (1K, 2K, 4K), MAXSIDE (longest side of references sent, default 1536, up to 3072).
  Output: <outdir>/<tag>__<model>__<k>.png and <outdir>/log.jsonl. Up to 12 calls run in parallel.
  Edit models: seedream-v5-5-edit (best so far, RES=4K), seedream-v5-pro-edit, qwen-edit-uncensored, nano-banana-pro-edit,
  flux-3-image-edit, gpt-image-2-edit, kling-v4-image-edit, qwen-image-3-pro-edit. If a model refuses content, switch model;
  never reword a prompt just to slip past a content filter. ${S}/gen.py has an OUTDATED description (fang, band-aid on the
  right knee): ignore it and write your own prompts.
- Zoom helper: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <integer scale> <grid step>
- Python 3 with PIL, numpy, cv2.
- The shared freckle tool: ${F}/freckles/ (README.md, freckles14.py, maps/). Ready when ${F}/freckles/READY exists (see DECISIONS B).
- v13 artists' tools you may reuse (read only, copy into your folder to modify): ${S}/fix13/<view>/tools/ and the .py files in
  ${S}/fix13/<view>/ (tan bands, ankles, tuft, erase-and-stroke helpers). Beware: herleft's bg_clean re-antialias pass and the
  back view's dehalo fill caused regressions; do not reuse them as they were.

## Rules
- Write ONLY inside your own folder(s) given below. Read anything else; do not modify files elsewhere (especially not ${T}).
- Keep each image at its original canvas size. Take the time you need; quality is what matters.
`

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    outputs: { type: 'array', items: { type: 'object', properties: {
      view: { type: 'string' }, clothed: { type: 'string' }, bare: { type: 'string' } },
      required: ['view', 'clothed', 'bare'] } },
    compare_images: { type: 'array', items: { type: 'string' } },
    fixed: { type: 'array', items: { type: 'string' } },
    not_changed: { type: 'array', items: { type: 'string' }, description: 'review items deliberately not changed, with the reason' },
    remaining: { type: 'array', items: { type: 'string' }, description: 'problems still open, with boxes' },
    method: { type: 'string' },
  },
  required: ['outputs', 'fixed', 'remaining', 'method'],
}

const DEFECTS = {
  type: 'object',
  properties: {
    verdict: { type: 'string', description: 'would the user accept these two images now? why or why not, 2-4 sentences' },
    defects: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' },
      box: { type: 'array', items: { type: 'number' }, description: '[x0,y0,x1,y1] in that file\'s pixels' },
      what: { type: 'string' },
      severity: { type: 'string', enum: ['high', 'medium', 'low'] },
    }, required: ['file', 'box', 'what', 'severity'] } },
  },
  required: ['verdict', 'defects'],
}

const LENSES = [
  { key: 'realism', text: 'NATURAL HUMAN BODY. The user said: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans, naturally it doesnt do that. Do your research and fix said discrepencies." Read spec sections 8 (revised for v14) and 8b and DECISIONS.md. Check everything a real body would not do: freckles in bands, rows, arcs or stencils, following a hem, tan line or outline, evenly spaced, too sparse or too faint to read as freckles (dust or pepper), hard square specks, or a clothed crescent that lost the comic\'s dense stipple; covered (untanned) skin that is flat or has sticker highlights or shading that stops at a tan line; tan lines that do not match the clothed garment, that step around cuff corners, or that stack into two bands; hands and feet (glove and flip-flop tan shapes, palms, five fingers, five toes, joints, ankle bones, thumb side); pubic hair shape; breast, nipple, navel, butt, gluteal fold, crotch and vulva anatomy; collarbones and hip folds; left/right consistency; consistency between the clothed and the bare image and with the other views. Explain for each defect why it is not natural.' },
  { key: 'linework', text: 'LINEWORK AND CLEANLINESS. Hunt for every glitch: smudges, blotches, ghost lines (removed clothing, visor, old strokes), doubled, forked, broken, beaded or stair-stepped outlines, blobs at line joins, halos outside the black line, holes in hair, jagged tan-band edges, stray marks and specks, visible seams or patch edges, colour bleed, leftover clothing pixels in the bare image, sudden line-weight changes, areas blurrier or softer than the rest of the art. Compare against the previous version for REGRESSIONS (lines that got softer, lighter or broken). Sweep the whole figure in overlapping tiles at 3-4x zoom; problems of a few pixels count.' },
  { key: 'onmodel', text: 'ON-MODEL AND ANATOMY. Compare against the original comic art and the spec: proportions and landmarks, anatomy, tan-line placement and width (spec 7-USER, 7a-7e), the freckled crescents and the bare freckle field (spec 8 v14), the pubic tuft (7c, 8b), hair, the standing decisions, DECISIONS.md, and consistency between the clothed and bare image (same pose and silhouette outside the clothing, feet included). For the side views, compare with the other side view flipped (heights, leg widths, butt shape, shorts height, tan layout, tuft, nipple); for every view, cross-check with the other views.' },
]

const OUT_OF_SCOPE = 'Out of scope by lead decision (do not report): the face itself including the face freckles; the visor brim length. The front POSE is in scope (DECISIONS H1-H4).'
const POSE_LENS = { key: 'pose', text: 'POSE CONSISTENCY (DECISIONS H1, H2, H4). The user: "Her front pose isnt consistent with the rest of her views." Put the front next to the back view mirrored and the her-left side view at the same scale (scale each figure crown-to-sole to the same height) with horizontal guide lines, and compare: arm angle from the body, elbow bend, gap between inner arm and waist, wrist and hand height, hand orientation (what part of the hand shows, which side the thumb is on, finger curl), shoulder height and slope, torso and hip turn, stance and foot spacing, head position on the neck. Report every mismatch a viewer of the four-view sheet would notice. Then check the clothed and bare images agree exactly outside the clothing (overlay them). Also check the new arms read as natural anatomy: shoulder joint and deltoid, armpit, elbow, forearm taper, wrist, hand size (a hand is about the length of the face), five fingers with joints, sleeve and glove fit on the new arm angle, and tan lines (sleeve and glove) matching the clothed garments on the new arms.' }

function reviewPrompt(view, imgs, prev, notes, lens, round) {
  const v = VIEWS[view]
  return `You are an independent reviewer of Taylor's ${view.toUpperCase()} view, after an artist reworked it. Be skeptical and thorough; the user has rejected earlier versions for glitches, smudges, unsmooth lines, a patchwork look and unnatural freckles, and said "Always go back to the OG images".

Images to review:
- clothed: ${imgs.clothed}
- bare: ${imgs.bare}
Previous version for comparison and regression checks (read only): ${prev.clothed} and ${prev.bare}
Orientation: ${v.orient}
Other views for cross-checks: the latest files in ${F}/<view>/ (if present) or ${S}/fix13/<view>/*_v13.png.
The artist's notes: ${notes}
The lead decisions: ${F}/DECISIONS.md. ${OUT_OF_SCOPE}

Your lens: ${lens.text}

Original comic art (ground truth) is in ${UP} (pages 9a2d88df, 33a7fbe2, f0e82b9e; close-ups 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20, e0ecdde0, 34f934ad; the user's front af7a4a11). NEVER open cb07da2d. The spec is ${T}/taylor_spec.md. Taylor is the user's own adult original character and the bare image is a non-sexual anatomical reference the user requested for modelling.

Tools: python3 with PIL/numpy/cv2; zoom helper: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <int scale> <grid step>. Put scratch files in ${S}/review14/${view}_${lens.key}_r${round}/ and modify nothing else.

Report every defect with a tight box in that file's own pixel coordinates and a severity, and give an honest verdict.`
}

function reviewView(view, imgs, prev, notes, round, ph) {
  return parallel(LENSES.map(L => () => agent(reviewPrompt(view, imgs, prev, notes, L, round),
    { label: `review${round}:${view}:${L.key}`, phase: ph, schema: DEFECTS })))
    .then(rs => rs.map((r, i) => ({ lens: LENSES[i].key, ...(r || { verdict: '(no result)', defects: [] }) })))
}

function fmtReviews(view, revs) {
  return revs.map(r => `### ${view} / ${r.lens}\nVerdict: ${r.verdict}\n` +
    ['high', 'medium', 'low'].map(sev => (r.defects || []).filter(d => d.severity === sev)
      .map(d => `- [${sev}] ${String(d.file).split('/').pop()} box ${JSON.stringify(d.box)}: ${d.what}`).join('\n')).filter(Boolean).join('\n')).join('\n\n')
}

function pick(fix, view, fallbackC, fallbackB) {
  const o = fix && (fix.outputs || []).find(x => x.view === view)
  return o ? { clothed: o.clothed, bare: o.bare } : { clothed: fallbackC, bare: fallbackB }
}

function fixPrompt(view, extra) {
  const v = VIEWS[view]
  return `You are the artist agent for Taylor's ${view.toUpperCase()} view, round v14.

Your inputs:
- v13 (start here): ${S}/fix13/${view}/clothed_v13.png and ${S}/fix13/${view}/bare_v13.png, with the v13 artist's notes ${S}/fix13/${view}/notes.md
- v12 (for restoring anything v13 made worse): ${v.v12c} and ${v.v12b}
- canvas ${v.size}
- the full v13 review (three independent reviewers): ${F}/${view}/review13_findings.md. Work through EVERY item.
Orientation: ${v.orient}
Geometry: ${v.geom}
${extra || ''}
Your folder (write only here): ${F}/${view}/
Final outputs of this round: ${F}/${view}/clothed_v14a.png and ${F}/${view}/bare_v14a.png (same canvas size), compare images (v13 vs v14a, whole figure and detail crops), and notes.md (each review item: fixed / not changed with reason / still open).
${COMMON}`
}

const mode = (args && args.mode) || 'single'

if (mode === 'repose') {
  const view = 'front'
  const W = `${F}/front`
  const LENSES4 = [...LENSES, POSE_LENS]
  const rv = (imgs, prev, notes, round, ph) => parallel(LENSES4.map(L => () => agent(reviewPrompt(view, imgs, prev, notes, L, round),
    { label: `review${round}:${view}:${L.key}`, phase: ph, schema: DEFECTS })))
    .then(rs => rs.map((r, i) => ({ lens: LENSES4[i].key, ...(r || { verdict: '(no result)', defects: [] }) })))
  phase('Fix')
  const fix1 = await agent(`You are the artist agent for Taylor's FRONT view, round v14 (re-pose). READ ${F}/DECISIONS.md FIRST, especially the new section H.

The user just looked at the v13 sheet and said: "Her front pose isnt consistent with the rest of her views. Also her butt has smudges and parts where it isnt soft, its uneven, jagged." Their markup circles the whole front view (clothed and bare): ${UP}/75dcaad8-image.jpg. The back and both side views stand with the arms hanging relaxed close to the body; the front alone is in an A-pose with the arms about 30 degrees out and the palms forward with splayed fingers.

Your inputs:
- v13 (base geometry): ${S}/fix13/front/clothed_v13.png and ${S}/fix13/front/bare_v13.png (canvas ${VIEWS.front.size}), v13 notes ${S}/fix13/front/notes.md
- v12 (for restoring anything v13 made worse): ${VIEWS.front.v12c} and ${VIEWS.front.v12b}
- The full v13 review of the front: ${W}/review13_findings.md. Work through EVERY item (items about the old arms and hands are superseded by the re-pose; say so in your notes).
- Partial v14 work by an earlier artist on this view, stopped when the pose decision changed and NOT reviewed: ${W}/work/c_s10.png (clothed after stages s1-s10: ankles, knees, thighs, seams, top, waist, leg band, tuft, arm) and ${W}/work/b_s4.png (bare after b1 head, b2 chest, b3 hips, b4 hands), scripts in ${W}/tools/ (read them to see what each stage did). Compare them with v13 at 3x. Keep what is genuinely better for the head, torso, hips and legs (no regressions per DECISIONS A); drop anything on the old arms and hands.
- Pose references: the back view (mirror it; the newest of ${F}/back/clothed_v14a.png / ${F}/back/stages/C_s20c.png and B_s20c.png, else ${S}/fix13/back/*_v13.png) and the her-left side view ${S}/fix13/herleft/clothed_v13.png and bare_v13.png.
Orientation: ${VIEWS.front.orient}
Geometry: ${VIEWS.front.geom}

Your job, in order:
1. RE-POSE THE ARMS AND HANDS in BOTH images per DECISIONS H1 and H2: arms hanging relaxed about 8-10 degrees out from the body with a small gap at the waist, elbows nearly straight, wrists at about the shorts-hem/crotch height (match the back view's hand height when both figures are scaled to the same crown-to-sole height), hands beside the upper thighs, palms toward the thighs and turned slightly back, so the front shows the backs of the hands at an angle with the thumbs on the inner/front side, fingers loosely together and gently curled. Clothed: short sleeves with the red trim follow the new upper-arm angle; red fingerless gloves (back of the glove visible, fingers out from the glove). Bare: the same arms and hands with exactly the same contours as clothed, minus sleeves and gloves; sleeve tan line on the upper arm, glove tan (pale wrist to just past the base knuckles, fingers tan to the tips), the backs of the hands as tan as the forearm outside the glove area.
   Suggested method: generate the re-posed arms with an image-edit model (gen5.py; seedream-v5-5-edit at RES=4K first, others if needed), giving it the front image plus the mirrored back view as references and asking to change ONLY the arms and hands. Make several candidates, pick the best, register it to the original (ECC/optical flow), and composite ONLY the arms, hands, armpits and shoulder caps, the background the old arms vacate, and whatever hair or torso edge the new arms cover or uncover. Keep the head/face pixels, torso and legs. Then redraw any line that is not to the D standard (tapered black brush outline, one thin blue-grey rim band inside the silhouette, crisp, no seams). Do the clothed image first, then build the bare arms on the SAME contours (overlay them to prove it).
   Hair: decide where the long side hair falls relative to the new arms so it is consistent with the back and side views, and draw any newly visible hair cleanly.
2. Everything else in DECISIONS A-H for the front, and every item in review13_findings.md.
3. Freckles LAST with the shared tool (${F}/freckles/, README.md; it is ready when ${F}/freckles/READY exists). The front map's shoulder and upper-arm zones were made for the old arm position: copy the map into your folder and move/redraw those zones onto the new arms (do not edit the shared files). The shoulder dusting crosses the sleeve tan line onto the outer upper arm (fainter on tan); never a row or arc along an outline.
4. Make a pose check image ${W}/pose_check.png: front clothed, back clothed mirrored and her-left clothed side by side, each scaled to the same crown-to-sole height, with horizontal guide lines; and the same for bare. Fix any mismatch you see.
5. Regression guard (DECISIONS A) against v13 outside the re-posed region, and a full tile sweep of both images at 3x.
Note: the live 2D rig on the user's phone was built from the clothed front; it will be rebuilt from your result later, so a clean, consistent clothed front matters.

Your folder (write only here): ${W}/ (put new work in ${W}/repose/ so the earlier artist's files stay as they are)
Final outputs of this round: ${W}/clothed_v14a.png and ${W}/bare_v14a.png (same canvas size), compare images (v13 vs v14a, whole figure and detail crops), ${W}/pose_check.png, and ${W}/notes.md (each review item: fixed / not changed with reason / still open; plus the re-pose method).
${COMMON}`, { label: 'fix:front-repose', phase: 'Fix', schema: FIX_SCHEMA })
  const a = pick(fix1, view, `${W}/clothed_v14a.png`, `${W}/bare_v14a.png`)
  const v13 = { clothed: `${S}/fix13/front/clothed_v13.png`, bare: `${S}/fix13/front/bare_v13.png` }
  phase('Review')
  const r1 = await rv(a, v13, `${W}/notes.md`, 1, 'Review')
  phase('Fix2')
  const fix2 = await agent(`You are the artist agent for Taylor's FRONT view, round v14 (re-pose), second pass. You (or a previous artist) re-posed the front and made v14a; four independent reviewers then checked it. Read ${F}/DECISIONS.md (especially section H) first.

Current images: ${a.clothed} and ${a.bare}. Notes so far: ${W}/notes.md. Pose check: ${W}/pose_check.png.
Orientation: ${VIEWS.front.orient}
Pose references: the back view mirrored (newest in ${F}/back/, else ${S}/fix13/back/) and ${S}/fix13/herleft/.

The reviews of v14a:
${fmtReviews(view, r1)}

Fix every high and medium defect, and every low one you can fix cleanly. Check each claim on the image first (reviewers can be wrong or out of scope; say why in your notes). Do not regress anything (regression guard in DECISIONS A against v14a). Remake pose_check.png. Do a final full tile sweep of both images at 3x.
Your folder (write only here): ${W}/ (new work in ${W}/repose/)
Final outputs: ${W}/clothed_v14.png and ${W}/bare_v14.png, compare images (v13 vs v14), ${W}/pose_check.png, and ${W}/notes2.md (each review item: fixed / not changed with reason / still open).
${COMMON}`, { label: 'fix2:front-repose', phase: 'Fix2', schema: FIX_SCHEMA })
  const b = pick(fix2, view, `${W}/clothed_v14.png`, `${W}/bare_v14.png`)
  phase('Final review')
  const r2 = await rv(b, a, `${W}/notes2.md`, 2, 'Final review')
  return { mode, view, fix1, r1, fix2, final: b, r2 }
}

if (mode === 'single') {
  const view = args.view
  phase('Fix')
  const fix1 = await agent(fixPrompt(view), { label: `fix:${view}`, phase: 'Fix', schema: FIX_SCHEMA })
  const a = pick(fix1, view, `${F}/${view}/clothed_v14a.png`, `${F}/${view}/bare_v14a.png`)
  const v13 = { clothed: `${S}/fix13/${view}/clothed_v13.png`, bare: `${S}/fix13/${view}/bare_v13.png` }
  phase('Review')
  const r1 = await reviewView(view, a, v13, `${F}/${view}/notes.md`, 1, 'Review')
  phase('Fix2')
  const fix2 = await agent(`You are the artist agent for Taylor's ${view.toUpperCase()} view, round v14, second pass. You (or a previous artist) made v14a; three independent reviewers then checked it.

Current images: ${a.clothed} and ${a.bare}. Notes so far: ${F}/${view}/notes.md.
Orientation: ${VIEWS[view].orient}

The reviews of v14a:
${fmtReviews(view, r1)}

Fix every high and medium defect, and every low one you can fix cleanly. Check each claim on the image first (reviewers can be wrong or out of scope; say why in your notes). Do not regress anything (run the regression guard in DECISIONS A against v14a). Do a final full tile sweep of both images at 3x.
Your folder (write only here): ${F}/${view}/
Final outputs: ${F}/${view}/clothed_v14.png and ${F}/${view}/bare_v14.png, compare images (v13 vs v14), and notes2.md (each review item: fixed / not changed with reason / still open).
${COMMON}`, { label: `fix2:${view}`, phase: 'Fix2', schema: FIX_SCHEMA })
  const b = pick(fix2, view, `${F}/${view}/clothed_v14.png`, `${F}/${view}/bare_v14.png`)
  phase('Final review')
  const r2 = await reviewView(view, b, a, `${F}/${view}/notes2.md`, 2, 'Final review')
  return { mode, view, fix1, r1, fix2, final: b, r2 }
}

// ---- sides: herleft and herright ----
phase('Fix')
const herrightExtra = `
SIDE VIEW PAIRING: her-left is the master side view and is being reworked in parallel by another artist (folder ${F}/herleft/, outputs clothed_v14a.png and bare_v14a.png). Your view must stay the mirror of it. A later pass will sync the two views, so focus on your view's own problems (face lock, buttock contour, waist smudge, hair/arm join, sleeve ghosts, freckles, tuft, feet, linework) while following DECISIONS.md exactly, so both artists make the same choices. Where your view shares a defect with her-left (far-leg sliver, nostril, beaded outlines, cuff stair-step tan line, tuft, feet), fix it the way DECISIONS.md says.`
const herleftExtra = `
SIDE VIEW PAIRING: you own the MASTER side view. The her-right view is being reworked in parallel by another artist (folder ${F}/herright/) and must mirror yours; a later pass syncs them. Follow DECISIONS.md exactly so both make the same choices.`
const [hl1, hr1] = await parallel([
  () => agent(fixPrompt('herleft', herleftExtra), { label: 'fix:herleft', phase: 'Fix', schema: FIX_SCHEMA }),
  () => agent(fixPrompt('herright', herrightExtra), { label: 'fix:herright', phase: 'Fix', schema: FIX_SCHEMA }),
])
const hlA = pick(hl1, 'herleft', `${F}/herleft/clothed_v14a.png`, `${F}/herleft/bare_v14a.png`)
const hrA = pick(hr1, 'herright', `${F}/herright/clothed_v14a.png`, `${F}/herright/bare_v14a.png`)
phase('Review')
const hlR = await reviewView('herleft', hlA, { clothed: `${S}/fix13/herleft/clothed_v13.png`, bare: `${S}/fix13/herleft/bare_v13.png` }, `${F}/herleft/notes.md`, 1, 'Review')
const hrR = await reviewView('herright', hrA, { clothed: `${S}/fix13/herright/clothed_v13.png`, bare: `${S}/fix13/herright/bare_v13.png` }, `${F}/herright/notes.md`, 1, 'Review')
phase('Fix2')
const sync = await agent(`You are the artist agent who finishes BOTH of Taylor's side views (her-left and her-right) in round v14, and makes them agree.

Current images (v14a, made by two artists in parallel):
- her-left (MASTER side view): ${hlA.clothed} and ${hlA.bare}; notes ${F}/herleft/notes.md
- her-right: ${hrA.clothed} and ${hrA.bare}; notes ${F}/herright/notes.md
Orientation: her-left: ${VIEWS.herleft.orient} her-right: ${VIEWS.herright.orient}
Geometry: her-left keeps crown about y 97 and soles about y 2399; her-right is its mirror at the same heights.

Independent reviews of v14a:
${fmtReviews('herleft', hlR)}

${fmtReviews('herright', hrR)}

Your job:
1. Fix every high and medium defect in both views, and every low one you can fix cleanly. Check each claim first (reviewers can be wrong or out of scope; say why in your notes).
2. Make the two views agree: same proportions, heights, silhouette, butt shape, shorts height, tan layout and band widths, tuft, nipple and areola, navel, far-leg treatment, feet, line quality and freckle density pattern. Only the side-specific features differ (check v12/v13 for which: face lock on the near cheek of her-right, band-aid on the near knee in her-left and the far knee in her-right, logo, ahoge direction, and the freckle dots themselves since each profile shows a different cheek). Where one view has the better solution for a shared element, carry it over (mirror it) to the other and blend it in cleanly. Compare with a horizontally flipped copy of the other view as you go.
3. No regressions (DECISIONS A regression guard against v14a for all four images). Final full tile sweep of all four images at 3x.
Your folders (write only here): ${F}/herleft/ and ${F}/herright/
Final outputs: ${F}/herleft/clothed_v14.png, ${F}/herleft/bare_v14.png, ${F}/herright/clothed_v14.png, ${F}/herright/bare_v14.png, compare images (v13 vs v14 for each, and a flipped side-by-side of the two views), and notes2.md in each folder.
${COMMON}`, { label: 'fix2:sides-sync', phase: 'Fix2', schema: FIX_SCHEMA })
const hlB = pick(sync, 'herleft', `${F}/herleft/clothed_v14.png`, `${F}/herleft/bare_v14.png`)
const hrB = pick(sync, 'herright', `${F}/herright/clothed_v14.png`, `${F}/herright/bare_v14.png`)
phase('Final review')
const hlR2 = await reviewView('herleft', hlB, hlA, `${F}/herleft/notes2.md`, 2, 'Final review')
const hrR2 = await reviewView('herright', hrB, hrA, `${F}/herright/notes2.md`, 2, 'Final review')
return { mode, hl1, hr1, hlR, hrR, sync, final: { herleft: hlB, herright: hrB }, hlR2, hrR2 }
