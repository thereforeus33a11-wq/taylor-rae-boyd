export const meta = {
  name: 'taylor-front-face-quality',
  description: 'Rebuild the straight-ahead front face from v14 ORIGINAL pixels (no generative redraw): quality gate tool, three artists with different pixel-preserving techniques, judge panel, graft and finish, final reviews, apply to clothed and bare',
  phases: [
    { title: 'Measure', detail: 'quality gate + straightness tools, v14 landmarks and masks' },
    { title: 'Artists', detail: 'A rotate+mirror, B landmark warp, C feature transplant' },
    { title: 'Judge', detail: 'quality, straightness, on-model + glitch lenses per candidate' },
    { title: 'Finish', detail: 'winner + grafts, fix reviews, final check' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const W = `${S}/fix16/front`

const CTX = `
## Who and what
Taylor is the user's OWN original adult comic character (21, bike courier for Jim's Delivery). Her turnaround has four views, each
CLOTHED and BARE (the bare one is a non-sexual anatomical reference for rigging). This job is ONLY the FRONT view's head.
History:
- v14 front (${S}/fix14/front/clothed_v14.png and bare_v14.png, 1696x2528) has a high-quality face (crisp bold tapered ink, crisp
  freckle dots, saturated colour) but it is NOT straight: the head rolls about -5 deg (tilts toward image-left), turns slightly toward
  image-right, irises unequal, nose and mouth off the centre line, eyes looking sideways, a black wedge under the image-right jaw and an
  uneven jaw/chin line. The user: "her face seems off. Like its orientated wrong. I see it glitching. Should be facing straight ahead
  towards us." (markup: ${S}/fix14/user_markup_front_face.jpg).
- v15face (${S}/fix15/front_face/clothed_v15face.png) fixed the direction with an image model, and the user rejected it: "We lost that
  quality with her face when ya fixed it. Ya just replaced it with a poor quality one." At 3x it is soft, thin grey lines, smudged
  freckles, washed-out colour: ${S}/fix16/look/eyes_v14_vs_v15face_3x.png.
READ ${S}/fix14/DECISIONS.md sections M, M1b and M1c (M1c is the rule for this job: QUALITY FIRST, original pixels only).

## Goal
A square-on head: upright (eye line horizontal within 1 deg), facing straight at us (nose and mouth on the centre line, both eyes the
same size and height within 5 %, both cheek widths equal within 5 %), irises centred so she looks at the viewer, a clean symmetric jaw
and chin with no black wedge, the neck centred over the collarbone notch, AND v14's pixel quality everywhere. Allowed asymmetries
only where the originals have them: the hair lock crossing the image-left cheek from between the eyes, the ahoge. Keep her design
exactly: glowing aqua eyes with the white four-point star, black winged upper lid, thick tapered brows, small wedge-shaded nose,
neutral CLOSED mouth (one thin tapered line, no teeth, no fang), face freckles densest in a band under the eyes and lighter on the nose,
long straight sun-bleached blonde hair, the red visor in the clothed image (make its brim read frontal too). Everything outside the head,
neck and the hair framing them stays pixel-identical to v14. The same face in clothed and bare (the bare head has no visor; check how
v14 differs between the two and keep that).

## Hard rules (M1c)
- NO generative model output anywhere in the face, eyes, brows, nose, mouth, freckles or jaw. Do not call any image model. Use only
  v14's own pixels (and, if useful, pixels from the OG images for reference only).
- Allowed operations: rigid rotation with 4x supersampling (Lanczos) and careful downsampling; mirroring a half or a feature; small local
  translations; small warps resampled at 4x followed by edge-limited re-sharpening (never sharpen beyond each pixel's local input range,
  no halos); fitted vector strokes (anti-aliased, tapered, matched to the original stroke profile and colour) only where a line must be
  redrawn, e.g. the jaw.
- Freckles: keep v14's own dots; never mirror freckles into an identical pattern; re-place original dots so the band looks natural and
  matches the originals' density.
- Quality gate (the Measure step builds the tool ${W}/tools/qgate.py): ink edge width no wider than v14 + 0.15 px, face-region
  Laplacian variance at least 95 % of v14, freckle dot count and contrast at least v14, skin and iris saturation within 3 % of v14.
- Ground truth (the "OG images"): ${UP}/682ff3a1-image.png (face close-up), 33a7fbe2-image.jpg (page 1; middle panel "Welp, we're on
  American soil..." is near-frontal), f0e82b9e-image.png (page 2; bottom panel "My head... ugh" near-frontal, tilted), 9a2d88df-image.jpg
  (page 3), af7a4a11-image.png (the user's own corrected front, the source of v14's quality). NEVER open or use cb07da2d.
- Quality bar references from the user (read only): ${UP}/a86af2a7-image.jpg (another artist's character: crisp bold ink, sharp eyes and
  lashes, distinct irregular freckle dots, soft blush; use ONLY as a quality bar, never copy its design) and ${UP}/5c2650c6-image.png
  (her smile teeth; NOT used now, the turnaround mouth stays closed).
- Tools: Python with PIL, numpy, cv2 (install scipy / scikit-image with pip if needed). Zoom: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <scale> <step>.
- Write ONLY in ${W}/ (your subfolder). Never modify ${S}/fix14, ${S}/fix15 or ${T}. Plain short sentences in notes.`

const RES = { type: 'object', properties: { report_file: { type: 'string' }, summary: { type: 'string' } }, required: ['report_file', 'summary'] }

const MEASURE = `${CTX}
YOUR STEP (Measure): build the shared tools and the v14 measurements that the artists and reviewers will use. Folder: ${W}/tools/ and ${W}/measure/.
1. ${W}/tools/qgate.py: usage "python qgate.py <candidate.png> [--ref ${S}/fix14/front/clothed_v14.png] [--json out.json]". In the face region
   (eyes, brows, nose, mouth, cheeks, jaw; define the box from v14 landmarks and allow for the move), measure against the reference:
   (a) ink edge width: median 10-90 % rise distance across dark-ink edges along the gradient; (b) Laplacian variance; (c) freckle dots:
   count and mean contrast in the cheek band; (d) mean saturation of skin and of the irises; (e) any pixel changed outside the allowed
   head/neck/hair mask (count and bounding boxes). Print PASS/FAIL per check with the M1c thresholds. Validate it: v14 against itself
   passes; v15face fails on (a)-(c); a 1 px Gaussian blur of v14 fails.
2. ${W}/tools/straight.py: usage "python straight.py <candidate.png> [--json out.json]": finds (or takes from a landmarks json) iris centres
   and widths, eye corners, brow ends, nose tip, mouth ends, jaw points at several heights, chin, neck edges, collarbone notch; reports eye
   line angle, iris width ratio, eye width ratio, cheek width ratio, nose and mouth offset from the figure axis, jaw mirror error, gaze
   offset (iris centre vs eye-white centre), and PASS/FAIL against the goal. Allow a hand-annotated landmarks json override
   (--landmarks file) because automatic detection on anime art can fail; document the format.
3. Annotate v14 (clothed and bare) by hand-checked landmarks (${W}/measure/v14_landmarks.json), run both tools on v14 and v15face, and
   write ${W}/measure/MEASURE.md: the figure axis x, the exact roll and yaw cues, what differs between clothed and bare heads, which half
   of the face is cleaner (eye, cheek, jaw), where the lock covers the face, the allowed-change mask (${W}/measure/allowed_mask.png), and
   suggested target landmark positions for a square-on face at v14's scale.`

const ARTISTS = [
  ['A', 'ROTATE + MIRROR: de-roll the whole head (4x supersampled) about a pivot at the neck, then build a symmetric face by mirroring the cleaner half of the face (eye, brow, cheek, jaw) across the face centre line; lay the original lock and hair strands back on top; re-place original freckle dots so the band is natural (not mirror-identical); fix the visor brim by mirroring its better half; re-join neck and hair to the untouched body with invisible seams.'],
  ['B', 'LANDMARK WARP: de-roll, then a thin-plate-spline (or piecewise-affine) warp at 4x moving v14 landmarks to symmetric square-on targets (from MEASURE.md), keeping displacements small; where an eye would distort, replace it with a mirrored copy of the better eye; then restore ink crispness with edge-limited re-sharpening and re-inking of any widened lines; keep freckles as original dots re-placed after the warp.'],
  ['C', 'FEATURE TRANSPLANT: keep v14 skin and hair de-rolled as the base; cut out the eyes (with lashes and highlights), brows, nose and mouth as clean layers and place them at symmetric square-on positions (the better eye mirrored for the other side if needed); redraw the jaw and chin as fitted tapered vector strokes matched to v14 stroke width, taper and colour, mirror-symmetric, with the comic black under-chin V; rebuild the cheek shading and blush under the moved features from v14 skin; re-place original freckle dots.'],
]

const FIX_SCHEMA = { type: 'object', properties: {
  clothed: { type: 'string' }, bare: { type: 'string' }, compare: { type: 'array', items: { type: 'string' } },
  qgate: { type: 'string' }, straight: { type: 'string' }, method: { type: 'string' }, remaining: { type: 'array', items: { type: 'string' } } },
  required: ['clothed', 'bare', 'qgate', 'straight', 'method', 'remaining'] }

const ARTIST = (a, meas) => `${CTX}
YOUR STEP: you are artist ${a[0]}. Technique: ${a[1]}
Measure step result: ${JSON.stringify(meas)}. Read ${W}/measure/MEASURE.md and use ${W}/tools/qgate.py and straight.py often.
Work in ${W}/${a[0]}/. Iterate until BOTH tools pass, or as close as your technique allows (say which checks still fail). Outputs:
${W}/${a[0]}/clothed_v16face.png and ${W}/${a[0]}/bare_v16face.png (1696x2528), a head close-up compare at 3x (v14 | yours | v15face),
a whole-figure compare, a guides overlay (centre line, eye line, jaw mirror), the qgate and straight JSON outputs, and notes.md with the
exact steps (scripts kept so the result is reproducible).`

const DEF = { type: 'object', properties: { verdict: { type: 'string' }, score: { type: 'number' }, defects: { type: 'array', items: { type: 'object', properties: {
  file: { type: 'string' }, box: { type: 'array', items: { type: 'number' } }, what: { type: 'string' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] } },
  required: ['file', 'box', 'what', 'severity'] } } }, required: ['verdict', 'score', 'defects'] }

const LENSES = [
  ['quality', 'QUALITY: is the face at least as crisp as v14 everywhere (ink weight and taper, eye detail and highlights, freckle dots, colour)? Look at 3x and 6x side by side with v14 and with the user quality bar a86af2a7. Re-run qgate.py yourself. Anything softer, greyer, smudged, warped, jaggy, haloed or mushy is a defect. Score 1-10 (10 = indistinguishable from the original artist).'],
  ['straight', 'STRAIGHT AHEAD: re-measure with straight.py (and by hand with guides): upright, not turned, eyes equal, nose and mouth on the centre line, gaze at the viewer, jaw mirror-symmetric, neck centred, visor brim frontal. Score 1-10.'],
  ['onmodel', 'ON-MODEL AND GLITCHES: unmistakably the same girl as the OG close-up 682ff3a1 and the user front af7a4a11? Natural freckle band (not mirror-identical)? Any seams, doubled or broken strokes, patch edges, colour steps, mismatched hair strands, lock problems, clothed vs bare differences? Any pixel changed outside the allowed mask? Score 1-10.'],
]

const REVIEW = (cand, tag, lens) => `${CTX}
You are an independent, skeptical reviewer. Candidate ${tag}: clothed ${cand.clothed}, bare ${cand.bare}. Artist notes: ${cand.method}
Artist-reported tool results: qgate ${cand.qgate}; straight ${cand.straight}. Your lens: ${lens[1]}
Scratch: ${W}/review_${tag}_${lens[0]}/. Report each defect with a tight box in that file's pixels.`

const PICK_SCHEMA = { type: 'object', properties: { winner: { type: 'string' }, grafts: { type: 'string' }, plan: { type: 'string' }, report_file: { type: 'string' } },
  required: ['winner', 'grafts', 'plan', 'report_file'] }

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

const fmt = (rs) => rs.map((r) => `### ${r.lens} (score ${r.score})\n${r.verdict}\n` + (r.defects || []).map((d) => `- [${d.severity}] ${String(d.file).split('/').pop()} ${JSON.stringify(d.box)}: ${d.what}`).join('\n')).join('\n\n')

phase('Finish')
const pick = await agent(`${CTX}
YOUR STEP: pick the winner. Candidates and their three reviews:
${ok.map((c) => `## Candidate ${c.tag}\n${JSON.stringify(c.cand)}\n${fmt(c.reviews)}`).join('\n\n')}
Look at the images yourself (3x head compares). Quality is a hard gate: a candidate softer than v14 cannot win. Then straightness, then
on-model. Say which parts of the runners-up are better and should be grafted (for example A's eyes with C's jaw), and write a precise
finishing plan. Write ${W}/PICK.md.`, { label: 'pick', phase: 'Finish', schema: PICK_SCHEMA })

let final = await agent(`${CTX}
YOUR STEP: finish the face. Pick: ${JSON.stringify(pick)} (read ${W}/PICK.md and the winner's notes and scripts in ${W}/<winner>/).
Apply the plan and grafts and fix every high and medium defect from the winner's reviews:
${fmt((ok.find((c) => c.tag === pick.winner) || ok[0]).reviews)}
Both tools must PASS. Outputs: ${W}/clothed_v16face.png, ${W}/bare_v16face.png, ${W}/compare_head_3x_v14_v16face_v15face.png,
${W}/compare_whole_v14_v16face.png, ${W}/guides_v16face.png, qgate and straight JSON, ${W}/notes.md.`, { label: 'finish', phase: 'Finish', schema: FIX_SCHEMA })

for (let round = 1; round <= 2 && final; round++) {
  const rs = await parallel(LENSES.map((l) => () => agent(REVIEW(final, `final${round}`, l), { label: `final${round}:${l[0]}`, phase: 'Finish', schema: DEF })))
  const reviews = rs.map((r, i) => ({ lens: LENSES[i][0], ...(r || { verdict: '(none)', score: 0, defects: [] }) }))
  const high = reviews.flatMap((r) => (r.defects || []).filter((d) => d.severity === 'high'))
  const minScore = Math.min(...reviews.map((r) => r.score || 0))
  log(`final round ${round}: ` + reviews.map((r) => `${r.lens} ${r.score}`).join(', ') + `, high defects ${high.length}`)
  if (!high.length && minScore >= 8) { final = { ...final, reviews }; break }
  if (round === 2) { final = { ...final, reviews }; break }
  final = await agent(`${CTX}
YOUR STEP: fix round ${round + 1} on the finished face (${JSON.stringify(final)}). Reviews:
${fmt(reviews)}
Fix every high and medium defect without losing quality (qgate must still PASS) or straightness. Overwrite ${W}/clothed_v16face.png and
${W}/bare_v16face.png, refresh the compares and notes.`, { label: `fix${round + 1}`, phase: 'Finish', schema: FIX_SCHEMA })
}
return { meas, candidates: ok.map((c) => ({ tag: c.tag, files: [c.cand.clothed, c.cand.bare], scores: c.reviews.map((r) => [r.lens, r.score]) })), pick, final }
