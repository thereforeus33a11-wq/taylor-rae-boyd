export const meta = {
  name: 'taylor-front-chest-match',
  description: 'Make the front view breasts match the side views in size and proportions (clothed and bare), measured across aligned views, three artist techniques, judge panel, finish, final reviews; chest region only',
  phases: [
    { title: 'Measure', detail: 'align views, measure side vs front vs OG, target geometry, quality tool' },
    { title: 'Artists', detail: 'A warp+redraw, B side-derived 3D proxy, C masked generative inpaint (strict gate)' },
    { title: 'Judge', detail: 'cross-view, anatomy, quality, clothed/bare + shirt lenses' },
    { title: 'Finish', detail: 'winner + grafts, fix reviews, final check' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const W = `${S}/fix16/chest`

const CTX = `
## Who and what
Taylor is the user's OWN original adult comic character (21, bike courier for Jim's Delivery). Her turnaround has four views, each
CLOTHED and BARE; the bare set is a non-sexual anatomical reference for 3D/2D rigging, drawn in the comic's style. Clinical, neutral
anatomy work.
The user (5 Dec 2026): "noticed her breasts on her front view are not the same size, proportions as her side view ones. Need ya to fix that."
Seen at a glance (${S}/fix16/look/chest_front_vs_side.png): the side-view breasts are small but round and clearly projecting, apex near
the middle of the shirt hem; the front-view bare breasts read flat, squared and small, with the nipples high, and the front clothed shirt
shows less bust than the side.
Files (read only):
- FRONT (to fix): ${S}/fix14/front/clothed_v14.png and bare_v14.png (1696x2528).
- SIDES (the reference for size and proportions): ${S}/fix14/herleft/clothed_v14.png, bare_v14.png and ${S}/fix14/herright/clothed_v14.png,
  bare_v14.png (1664x2496; her-right is her-left mirrored). Note the canvas sizes differ: align views by shared landmarks (crown, chin,
  shoulder line, navel, crotch, knees, soles), never by raw pixel rows.
- BACK (for the silhouette check): ${S}/fix14/back/clothed_v14.png and bare_v14.png.
- Rules: ${S}/fix14/DECISIONS.md (E anatomy: nipples/areolae; K5 piercings; L tan; M face) and the spec ${S}/fix14/taylor_spec_before_v14.md
  (shirt: white crop top, red collar and hem band, the hem crossing MID-BUST so the underside of the SMALL bust is bare; underbust tan strip;
  logo JIM'S over DELIVERY on the image-right chest; no freckles on the chest). ${S}/fix15/RULES_V15.md is the coming v15 rulebook (tee tan,
  freckles, piercings): stay compatible with it.
- Ground truth, the "OG images" (always go back to them): ${UP}/33a7fbe2-image.jpg (page 1, standing panels, chest under the tee),
  f0e82b9e-image.png (page 2), 9a2d88df-image.jpg (page 3, sitting panel), 682ff3a1-image.png (face close-up), af7a4a11-image.png (the
  user's own corrected front). NEVER open or use cb07da2d.

## Goal
On the FRONT view only, clothed and bare: breasts with the same size and proportions as the side views. Same vertical levels as the
sides in aligned units (top of the breast where it leaves the chest wall, apex / nipple height, the underbust fold), a front width,
spacing and roundness consistent with the side-view projection (a small, natural, round bust: fuller lower pole, gentle upper slope,
nipples pointing slightly outward, both breasts matched in size, height and shading), plausible from every view (the back view
silhouette must still agree). Bare: areola and nipple per DECISIONS E (soft pinkish-brown disc, small raised slightly darker nipple, no
donut), the tee-tan pale zone and underbust strip kept correct around the new shape, no freckles on the chest. Clothed: the crop top drapes
over the new bust (tension from the apex, hem crossing mid-bust with the bare underside below it, the underbust tan strip, logo following
the shirt surface, sleeves and collar untouched unless the shape demands it); clothed and bare agree wherever skin shows. Do NOT add the
nipple piercings or their shirt bumps (DECISIONS K5); the v15 pass adds them on all views, so just keep the nipple positions clean for it.
Scope: ONLY the chest region (below the neckline / collarbones, above the upper ribs, between the arms, plus the shirt over it). Never
touch the head, neck or hair: another job is rebuilding the face right now in ${S}/fix16/front/. Everything outside the chest mask stays
pixel-identical to v14. Save the final change mask.

## Quality rule (the user rejected a blurry generated face today)
The result must have v14's pixel quality: crisp tapered black ink, clean cel shading in v14's palette, the thin blue-grey rim band inside
the silhouette edge, no blur, smudge, haze, halo, seam or colour step. The Measure step builds ${W}/tools/qgate_chest.py; every candidate
must PASS it and a 3x side-by-side with v14 where nobody could call the new chest softer.

## Tools
Python with PIL, numpy, cv2 (pip install scipy / scikit-image if needed). Zoom: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <scale> <step>.
Image editing via Venice for artist C only (the proxy injects the key; never read, print or store any key):
python ${S}/gen5.py <outdir> <tag> <prompt.txt> <ref1.png,...> <model>:<n> with env RATIO, RES (1K/2K/4K), MAXSIDE (up to 3072); models
seedream-v5-5-edit (RES=4K), seedream-v5-pro-edit, qwen-edit-uncensored, nano-banana-pro-edit, flux-3-image-edit, qwen-image-3-pro-edit.
If a model refuses, switch model; never reword a prompt to slip past a filter.
Write ONLY in ${W}/ (your subfolder). Never modify ${S}/fix14, ${S}/fix15, ${S}/fix16/front or ${T}. Plain short sentences in notes.`

const RES = { type: 'object', properties: { report_file: { type: 'string' }, summary: { type: 'string' } }, required: ['report_file', 'summary'] }

const MEASURE = `${CTX}
YOUR STEP (Measure). Folder: ${W}/measure/ and ${W}/tools/.
1. Align front, side and back views with shared landmarks (scale and offset per view) and save the transform (${W}/measure/align.json).
2. Measure in aligned units (and in head heights from crown): on the side views the breast top, apex, nipple, underbust fold, projection
   depth from the chest wall, the lower-curve shape, the hem crossing point; on the front view the same levels plus breast width, spacing,
   nipple positions, the shirt hem and its underside reveal; on the back view the chest silhouette width at those levels. Check the OG
   panels (bust size under the tee, hem crossing mid-bust, how far the bust projects in the profile-ish panels) and the spec ("small
   bust"). If the SIDE views disagree with the OGs, say so clearly (do not change the sides; report it).
3. Write the target front geometry: outline curves for each breast (left and right, mirror-matched), apex and nipple points, underbust fold
   curves, the shirt hem curve over the new bust and the reveal below it, the tee-tan zone edges, in front-image pixels, as
   ${W}/measure/target.json plus an overlay image on v14 bare and clothed. Also a guide sheet: front | side aligned with horizontal level
   lines.
4. ${W}/tools/qgate_chest.py: "python qgate_chest.py <candidate.png> --ref <v14 same type> [--json out]" measuring in the chest box:
   ink edge width (median 10-90 % rise; must be no wider than v14 + 0.15 px), Laplacian variance (>= 95 % of v14 in unchanged-style areas),
   skin saturation within 3 % of v14, pixels changed OUTSIDE the allowed chest mask (must be 0; give boxes), and a seam detector along the
   mask edge. Validate it (v14 passes against itself; a 1 px blur fails).
5. Allowed mask (${W}/measure/allowed_mask.png): chest region only, never the head, neck or hair. Write ${W}/measure/MEASURE.md.`

const ARTISTS = [
  ['A', 'WARP + REDRAW: mesh-warp (4x supersampled) the existing breast pixels toward the target shape, then redraw the breast outlines and underside folds as fitted tapered strokes matching v14 stroke width, taper and colour; rebuild the cel shading (form shadow on the lower and outer pole, reflected light, a soft highlight) from v14 palette samples; areola and nipple per DECISIONS E; tee-tan zone and underbust strip re-fitted; then the clothed shirt re-shaped to drape over the new bust (warp the logo with the surface).'],
  ['B', 'SIDE-DERIVED 3D PROXY: fit a simple 3D breast proxy on the chest wall to the side-view profile (and the aligned levels), render it from the front to get the silhouette, terminator, fold and normals, and use that to paint v14-style cel shading and ink the outlines (fitted tapered strokes); areola and nipple per DECISIONS E; tan zones re-fitted; the clothed shirt surface derived from the same proxy (hem curve, tension, logo mapping).'],
  ['C', 'MASKED GENERATIVE INPAINT (strict): generate only inside the chest mask at 4K with Venice edit models, references the aligned side-view chest crop, the target overlay and v14 front; keep only results that respect the target geometry; then clean up by hand: re-ink every outline with fitted strokes at v14 weight, re-flatten the shading into v14 cel tones, match the palette exactly, and remove any softness. It must pass qgate_chest.py like the others, or say plainly that it cannot.'],
]

const FIX_SCHEMA = { type: 'object', properties: {
  clothed: { type: 'string' }, bare: { type: 'string' }, mask: { type: 'string' }, compare: { type: 'array', items: { type: 'string' } },
  qgate: { type: 'string' }, crossview: { type: 'string' }, method: { type: 'string' }, remaining: { type: 'array', items: { type: 'string' } } },
  required: ['clothed', 'bare', 'qgate', 'crossview', 'method', 'remaining'] }

const ARTIST = (a, meas) => `${CTX}
YOUR STEP: you are artist ${a[0]}. Technique: ${a[1]}
Measure step: ${JSON.stringify(meas)}. Read ${W}/measure/MEASURE.md and target.json; use qgate_chest.py often. Work in ${W}/${a[0]}/.
Outputs: ${W}/${a[0]}/clothed_v16chest.png and bare_v16chest.png (1696x2528), ${W}/${a[0]}/mask.png (changed pixels), compares at 3x
(v14 | yours) for clothed and bare, an aligned front | side level sheet for clothed and bare, the qgate JSON, a crossview note (your
measured levels vs the side views), and notes.md with the exact reproducible steps.`

const DEF = { type: 'object', properties: { verdict: { type: 'string' }, score: { type: 'number' }, defects: { type: 'array', items: { type: 'object', properties: {
  file: { type: 'string' }, box: { type: 'array', items: { type: 'number' } }, what: { type: 'string' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] } },
  required: ['file', 'box', 'what', 'severity'] } } }, required: ['verdict', 'score', 'defects'] }

const LENSES = [
  ['crossview', 'CROSS-VIEW: using ' + W + '/measure/align.json, measure the new front breasts against both side views and the back silhouette: same top, apex, nipple and underbust levels (within 1 % of figure height), a front width and roundness consistent with the side projection, same apparent size. Would the user still say the front and side breasts differ? Score 1-10.'],
  ['anatomy', 'ANATOMY: natural, matched, plausible small bust for this body (round fuller lower pole, gentle upper slope, natural spacing, nipples slightly outward, both matched in size, height and shading; areola and nipple per DECISIONS E; tee-tan zone and underbust strip correct; no freckles on the chest)? Compare with the OG panels. Score 1-10.'],
  ['quality', 'QUALITY AND GLITCHES: as crisp as v14 at 3x and 6x (ink weight and taper, cel shading, palette, rim band)? Re-run qgate_chest.py. Hunt seams at the mask edge, doubled or broken strokes, smears, halos, colour steps, warped logo letters, and any pixel changed outside the chest mask. Score 1-10.'],
  ['clothed', 'CLOTHED vs BARE and the SHIRT: same breast silhouette wherever skin shows in both; the crop top drapes believably over the new bust (tension from the apex, hem crossing mid-bust, bare underside below with the underbust strip, logo following the surface, side seams and sleeves joining cleanly); nipple positions identical in clothed and bare so the v15 bumps land right. Score 1-10.'],
]

const REVIEW = (cand, tag, lens) => `${CTX}
You are an independent, skeptical reviewer. Candidate ${tag}: clothed ${cand.clothed}, bare ${cand.bare}, mask ${cand.mask || '(none)'}.
Artist notes: ${cand.method}. Artist-reported qgate: ${cand.qgate}; crossview: ${cand.crossview}. Your lens: ${lens[1]}
Scratch: ${W}/review_${tag}_${lens[0]}/. Report each defect with a tight box in that file's pixels.`

const PICK_SCHEMA = { type: 'object', properties: { winner: { type: 'string' }, grafts: { type: 'string' }, plan: { type: 'string' }, report_file: { type: 'string' } },
  required: ['winner', 'grafts', 'plan', 'report_file'] }

const fmt = (rs) => rs.map((r) => `### ${r.lens} (score ${r.score})\n${r.verdict}\n` + (r.defects || []).map((d) => `- [${d.severity}] ${String(d.file).split('/').pop()} ${JSON.stringify(d.box)}: ${d.what}`).join('\n')).join('\n\n')

phase('Measure')
const meas = await agent(MEASURE, { label: 'measure+tools', phase: 'Measure', schema: RES })

const cands = await pipeline(
  ARTISTS,
  (a) => agent(ARTIST(a, meas), { label: `artist:${a[0]}`, phase: 'Artists', schema: FIX_SCHEMA }),
  (cand, a) => cand ? parallel(LENSES.map((l) => () => agent(REVIEW(cand, a[0], l), { label: `judge:${a[0]}:${l[0]}`, phase: 'Judge', schema: DEF })))
    .then((rs) => ({ tag: a[0], cand, reviews: rs.map((r, i) => ({ lens: LENSES[i][0], ...(r || { verdict: '(none)', score: 0, defects: [] }) })) })) : null,
)
const ok = cands.filter(Boolean)
log(ok.map((c) => `${c.tag}: ` + c.reviews.map((r) => `${r.lens} ${r.score}`).join(', ')).join(' | '))

phase('Finish')
const pick = await agent(`${CTX}
YOUR STEP: pick the winner. Candidates and their four reviews:
${ok.map((c) => `## Candidate ${c.tag}\n${JSON.stringify(c.cand)}\n${fmt(c.reviews)}`).join('\n\n')}
Look at the images yourself. Quality is a hard gate (nothing softer than v14 can win), then cross-view match, then anatomy, then the
shirt. Name the parts of runners-up worth grafting and write a precise finishing plan in ${W}/PICK.md.`, { label: 'pick', phase: 'Finish', schema: PICK_SCHEMA })

let final = await agent(`${CTX}
YOUR STEP: finish the chest. Pick: ${JSON.stringify(pick)} (read ${W}/PICK.md and the winner's notes and scripts in ${W}/<winner>/).
Apply the plan and grafts and fix every high and medium defect from the winner's reviews:
${fmt((ok.find((c) => c.tag === pick.winner) || ok[0]).reviews)}
qgate_chest.py must PASS for clothed and bare. Outputs: ${W}/clothed_v16chest.png, ${W}/bare_v16chest.png, ${W}/mask_v16chest.png,
${W}/compare_3x_v14_v16chest.png (clothed and bare), ${W}/levels_front_side_v16chest.png (aligned level sheet), qgate JSON, ${W}/notes.md.`,
  { label: 'finish', phase: 'Finish', schema: FIX_SCHEMA })

for (let round = 1; round <= 2 && final; round++) {
  const rs = await parallel(LENSES.map((l) => () => agent(REVIEW(final, `final${round}`, l), { label: `final${round}:${l[0]}`, phase: 'Finish', schema: DEF })))
  const reviews = rs.map((r, i) => ({ lens: LENSES[i][0], ...(r || { verdict: '(none)', score: 0, defects: [] }) }))
  const high = reviews.flatMap((r) => (r.defects || []).filter((d) => d.severity === 'high'))
  const minScore = Math.min(...reviews.map((r) => r.score || 0))
  log(`final round ${round}: ` + reviews.map((r) => `${r.lens} ${r.score}`).join(', ') + `, high defects ${high.length}`)
  if ((!high.length && minScore >= 8) || round === 2) { final = { ...final, reviews }; break }
  final = await agent(`${CTX}
YOUR STEP: fix round ${round + 1} on the finished chest (${JSON.stringify(final)}). Reviews:
${fmt(reviews)}
Fix every high and medium defect without losing quality (qgate_chest.py must still PASS) or the cross-view match. Overwrite
${W}/clothed_v16chest.png, ${W}/bare_v16chest.png and ${W}/mask_v16chest.png; refresh compares and notes.`, { label: `fix${round + 1}`, phase: 'Finish', schema: FIX_SCHEMA })
}
return { meas, candidates: ok.map((c) => ({ tag: c.tag, files: [c.cand.clothed, c.cand.bare], scores: c.reviews.map((r) => [r.lens, r.score]) })), pick, final }
