export const meta = {
  name: 'face17-originals-design-v14-quality',
  description: 'Front head matching the originals (visor, hair, brows, freckles, face shape), from v15 construction at v14 quality',
  phases: [
    { title: 'Prep', detail: 'quality-gap analysis, region maps, shared toolkit' },
    { title: 'Build', detail: 'three candidates with different methods' },
    { title: 'Judge', detail: 'quality, design and on-model lenses per candidate; pick and grafts' },
    { title: 'Finish', detail: 'finisher, then three-lens review loop' },
    { title: 'Deliver', detail: 'clothed and bare, sheets, notes' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = S + '/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const OUT = T + '/fix16/face17'
const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult comic character (21). This job is the FRONT view head of her
turnaround (clothed has the red visor; bare has none). Read ${T}/fix14/DECISIONS.md first, especially M, M1c, N1, P, R,
T, U and the NEW section V (this job). V overrides U; U overrides M1c's method.

The user asked: "Why does v15 versions look better than your v16 ones?" Earlier, about v15face, they said: "We lost that
quality with her face when ya fixed it. Ya just replaced it with a poor quality one." Then, shown v14, v15 and v16 heads, they said:
"They look off." DECISIONS V lists what is off against the originals: (1) the visor is too small and too low and the
crown dome too big (originals: a TALL, WIDE visor band worn high, only a small cap of crown hair above); (2) the hair is
too smooth and helmet-like (originals: layered pointed locks, loose strands, bangs over the forehead and between the eyes
under the visor); (3) brows too heavy (originals: thin arched lines partly behind the bangs); (4) freckles too dark and
coarse (originals: fine small reddish-brown dots over a clear pink blush); (5) face shape: narrow face, pointed V chin,
slim neck; plus DECISIONS V2: the NOTCH in her LEFT eyebrow (image-right in the front view), a clean slit in the outer
third splitting the brow into a long inner arc and a short outer segment (originals 682ff3a1 and 7570699c; sheets
fix16/look/brow_682_3x.png, brow_7570.png). 7570699c is the best near-front original for the head. The goal: a square-on head that matches the ORIGINALS (sheet: fix16/look/faces_vs_originals.png), built from
v15face's front construction as a start, at v14's crisp quality (crisp as v14 at 3x).

Files:
- v15face (design source): ${T}/fix15/front_face/{clothed,bare}_v15face.png (r1) and {clothed,bare}_v15face_r2.png (r2).
  Its build notes: ${T}/fix15/front_face/notes.md.
- v14 (quality source, crisp eyes, liner, freckle dots, saturated colour): ${T}/fix14/front/{clothed,bare}_v14.png
- v16face (fallback; pixel-straightened v14; read its tools and notes, which are useful): ${T}/fix16/front/
  (tools/, measure/, notes.md, PICK.md, the qgate tool and qgate_*.json, measure/allowed_mask.png = the head region).
- Other usable tools: ${T}/fix16/outline/tools/ (reink.py: crisp vector re-inking), ${T}/fix16/defs/tools/ (defline.py).
- Sheets: ${T}/fix16/look/faces_vs_originals.png (originals vs our heads), ${T}/fix16/look/v15face_r1_r2_v16.png, face_v14_vs_v16face.png, eyes_v14_vs_v15face_3x.png.
- The ORIGINALS (the truth; DECISIONS R2): ${UP}/682ff3a1-image.png (face close-up: eye shape, star highlight, freckles,
  blush), the near-front panels in ${UP}/33a7fbe2-image.jpg (the middle "Welp, we're on American soil" panel) and
  ${UP}/f0e82b9e-image.png (bottom "My head... ugh" panel), ${UP}/0d02bfb4-image.jpg, ${UP}/7570699c-image.png,
  ${UP}/9a2d88df-image.jpg. Renders af7a4a11 and 2ce65b02 are NOT originals. Quality bar only: ${UP}/a86af2a7-image.jpg.
  Never open ${UP}/cb07da2d-image.png.
Rules: work only under ${OUT}/ (create it). Do not modify files outside it. No glob rm. No git commits. Only the head
region (the v16 job's allowed_mask, which may be widened only for the hair outline) changes; everything else in the
1696x2528 images stays byte-identical to v14. No new image-model output in the final pixels.
Neutral face (N1): closed mouth, one thin line. Square-on (M1): eye or cheek width unequal by more than 6 % = a turn.
Look at your results with Read at 1x, 2x and 3x next to v14, v15face and the originals.
`
const PREP = { type: 'object', properties: {
  gap: { type: 'string', description: 'measured quality gap v15face (r1, r2) vs v14: edge width, ink darkness, Laplacian, freckle dots and contrast, saturation; per region' },
  design_notes: { type: 'string', description: 'r1 vs r2 region by region against the originals: which is better where' },
  maps: { type: 'array', items: { type: 'string' } }, tools: { type: 'string', description: 'paths and usage' } },
  required: ['gap', 'design_notes', 'maps', 'tools'] }
const CAND = { type: 'object', properties: {
  clothed: { type: 'string' }, bare: { type: 'string' }, method: { type: 'string' }, qgate: { type: 'string' },
  self_review: { type: 'string' }, sheets: { type: 'array', items: { type: 'string' } } },
  required: ['clothed', 'bare', 'method', 'qgate', 'self_review', 'sheets'] }
const SCORE = { type: 'object', properties: {
  scores: { type: 'array', items: { type: 'object', properties: { candidate: { type: 'string' }, score: { type: 'number' }, notes: { type: 'string' } }, required: ['candidate', 'score', 'notes'] } },
  best: { type: 'string' }, grafts: { type: 'string' }, defects: { type: 'string' } },
  required: ['scores', 'best', 'grafts', 'defects'] }
const VERDICT = { type: 'object', properties: {
  pass: { type: 'boolean' },
  defects: { type: 'array', items: { type: 'object', properties: { image: { type: 'string' }, box: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' } }, required: ['image', 'box', 'problem', 'fix'] } },
  summary: { type: 'string' }, sheets: { type: 'array', items: { type: 'string' } } },
  required: ['pass', 'defects', 'summary', 'sheets'] }
const FIN = { type: 'object', properties: {
  clothed: { type: 'string' }, bare: { type: 'string' }, head_mask: { type: 'string' }, qgate: { type: 'string' },
  notes: { type: 'string' }, sheets: { type: 'array', items: { type: 'string' } } },
  required: ['clothed', 'bare', 'head_mask', 'qgate', 'notes', 'sheets'] }

phase('Prep')
const prep = await agent(`${CTX}
YOUR TASK: prepare. (1) Measure the quality gap between v15face (r1 and r2) and v14 per region (ink lines, eyes,
brows, freckles, skin, blush, hair, visor) with the v16 job's qgate tool and your own measures; write ${OUT}/prep/GAP.md.
(2) Compare r1 and r2 region by region against the originals and say which design is better where (visor, face shape,
jaw and chin, nose, mouth, hair framing, the lock). (3) Build region maps for r1 and r2 (ink lines as centrelines,
skin, hair, visor, eye whites, iris, liner, brows, mouth, blush, freckles), and the registration of v14's eyes, brows,
mouth and freckle band onto v15face's positions (affine or similarity per feature, with residuals). (4) Put a shared
toolkit in ${OUT}/tools/: a line vectorizer (centreline extraction plus curve fit from v15's soft lines, with each line's
width profile), a crisp stroke renderer using v14's measured ink profile (or reuse reink.py or defline.py), a palette
transfer that maps v15 fills to v14's colours while keeping v15's shading, a freckle-dot re-placer that uses v14's own
dots, and the qgate. Test each tool on one region and look at it.`, { label: 'prep', phase: 'Prep', schema: PREP })

phase('Build')
const METHODS = [
  { k: 'A', m: 'METHOD A, re-ink and repaint: vectorize every v15 line and re-render it crisp with v14\'s ink profile; recolour the fills to v14\'s palette with v15\'s shading; freckles are v14\'s own dots re-placed in v15\'s band; the eyes (with liner, lashes and star) are v14\'s own pixels placed rigidly or with a small supersampled warp at v15\'s eye positions.' },
  { k: 'B', m: 'METHOD B, transplant onto v15: start from v15face (the better of r1 and r2 per region, per the prep notes); transplant v14\'s crisp eyes, liner, brows, freckle dots and mouth line into v15\'s positions; re-ink only v15\'s outlines (face contour, jaw, chin shadow edge, visor, hair strands and the lock) as crisp strokes; match v15\'s fills to v14\'s saturation and contrast with edge-limited sharpening.' },
  { k: 'C', m: 'METHOD C, your own best route: any combination of the toolkit and the two methods above, chosen after looking at where A-style and B-style approaches would fail (for example, hair texture and highlights, the visor\'s shading, the blush). Aim for the best result at 1x and 3x.' },
]
const cands = (await parallel(METHODS.map(x => () => agent(`${CTX}
YOUR TASK: build candidate ${x.k} of the new front head, clothed and bare (the same face; bare has no visor).
${x.m}
Whatever the method, fix all five DECISIONS V points against the originals: a taller, wider visor worn higher with a
smaller crown cap (re-ink its outline crisp, keep its maroon underside and shading style); layered pointed hair locks,
loose strands and bangs instead of a smooth helmet (draw new locks as crisp vector strokes with fills and white streak
highlights in v14's hair colours); thinner brows; fine small freckle dots over a clear pink blush (re-place a subset of
v14's dots, smaller and lighter, as 682ff3a1 shows); a narrow face with a pointed V chin and a slim neck; and the V2 notch in her left (image-right) eyebrow, crisp.
Prep results: ${JSON.stringify(prep)}
Outputs: ${OUT}/${x.k}/clothed_v17face.png and bare_v17face.png (full 1696x2528 images), qgate results on both, and a
sheet ${OUT}/${x.k}/sheet.png (v14 | v15face | yours at 1x, 2x and 3x of the head). Run the qgate; iterate until it passes
and the head looks as good as v15face at 1x. Be honest in the self-review about any remaining fault.`, { label: `build:${x.k}`, phase: 'Build', schema: CAND })))).filter(Boolean)

phase('Judge')
const lenses = [
  { k: 'quality', p: 'LENS: pixel quality against v14 at 3x and 4x: ink crispness and blackness, freckle dots, eyes (star, liner, lashes), colour saturation, no smears, seams, halos or soft patches. Run the qgate yourself.' },
  { k: 'design', p: 'LENS: design against the ORIGINALS at matching scale (fix16/look/faces_vs_originals.png and the panels): are all five DECISIONS V points fixed (tall wide visor worn high with a small crown cap; layered pointed locks and bangs, not a smooth helmet; thin brows; fine freckles over pink blush; narrow face, pointed V chin, slim neck) and is the V2 notch in her left (image-right) eyebrow there? Is it a natural front-view face with the visor\'s depth, the nose on the axis, a chin shadow? Anything that reads flat, pasted, stretched, turned or off-model fails.' },
  { k: 'onmodel', p: 'LENS: on-model and straight against the ORIGINALS (DECISIONS R2): eye shape and star, freckle band, blush, visor, the lock over the image-left cheek, the ahoge, the chin; square-on by the M1 6 % rule; neutral closed mouth (N1); clean outline (P).' },
]
const scores = (await parallel(lenses.map(l => () => agent(`${CTX}
YOUR TASK: judge the candidates. ${l.p}
Candidates: ${JSON.stringify(cands)}
Score each 0-10 with notes, name the best, list what to graft from the others, and list the best one's defects with
pixel boxes. Make your own sheets under ${OUT}/judge_${l.k}/.`, { label: `judge:${l.k}`, phase: 'Judge', schema: SCORE })))).filter(Boolean)

phase('Finish')
const finPrompt = (extra) => `${CTX}
YOUR TASK: finish the new front head. Pick the winner from the judges' scores (quality is a hard gate: a candidate
softer than v14 cannot win), graft the best parts of the others, fix every listed defect, and produce the final pair.
Candidates: ${JSON.stringify(cands)}
Judges: ${JSON.stringify(scores)}
Outputs: ${OUT}/final/clothed_v17face.png, bare_v17face.png, head_mask.png (the changed region), qgate results, and
sheets in ${OUT}/final/: head_1x.png (v14 | v15face | v17face), head_3x.png, eyes_4x.png, whole_1x.png.
${extra || ''}`
let fin = await agent(finPrompt(''), { label: 'finish', phase: 'Finish', schema: FIN })
let verdicts = []
for (let round = 0; round < 4; round++) {
  verdicts = (await parallel(lenses.map(l => () => agent(`${CTX}
YOUR TASK: final review, round ${round}. ${l.p}
Be strict; every defect needs the image, a pixel box, the problem and the fix. Make sheets under ${OUT}/final/review_r${round}_${l.k}/.
The finisher's report: ${JSON.stringify(fin)}`, { label: `review:${l.k}:r${round}`, phase: 'Finish', schema: VERDICT })))).filter(Boolean)
  if (verdicts.length === lenses.length && verdicts.every(v => v.pass)) break
  if (round === 3) break
  const defects = verdicts.flatMap(v => v.defects)
  log(`face17 review round ${round}: ${defects.length} defects`)
  fin = await agent(finPrompt(`THIS IS FIX ROUND ${round + 1}. Previous report: ${JSON.stringify(fin)}
Fix every defect the reviewers found, re-run the qgate, re-make the sheets: ${JSON.stringify(defects)}`), { label: `fix:r${round + 1}`, phase: 'Finish', schema: FIN })
}

phase('Deliver')
const deliver = await agent(`${CTX}
YOUR TASK: deliver. Check that the final pair differs from v14 only inside head_mask (diff), that clothed and bare
share the same face pixels outside the visor and its shadow, and that the outline meets DECISIONS P. Write
${OUT}/NOTES.md (method, which v15 regions were used, the qgate numbers against v14, open items). Make
${OUT}/final/for_user.png: a clean side-by-side for the user with large labels "Your originals", "Before (v14)", "v15",
"New", the head at 1x and 2.5x, clothed and bare.
Final report: ${JSON.stringify(fin)}
Last reviews: ${JSON.stringify(verdicts)}`, { label: 'deliver', phase: 'Deliver' })
return { fin, verdicts: verdicts.map(v => ({ pass: v.pass, n: v.defects.length, summary: v.summary })), deliver }
