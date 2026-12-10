export const meta = {
  name: 'g1-proportions-check-r2',
  description: 'Decide the turnaround proportions (front vs spec/back/profiles) from the ORIGINAL comic art, not the renders',
  phases: [
    { title: 'Measure', detail: 'three independent measurements: the comic originals, the four v14 views, the render vs the front' },
    { title: 'Judge', detail: 'two independent judges, then a synthesis with exact targets' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = S + '/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const OUT = T + '/fix15/g1'
const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult comic character (21). Her character turnaround has four views
(front, back, her-left, her-right; clothed and bare; the bare set is a non-sexual anatomical rigging reference).
Read ${T}/fix14/DECISIONS.md section R first (and Q). The user: "Keep in mind to constantly look at the original images."
The ORIGINALS (the comic art) are the truth; they are listed in DECISIONS R2. The full-body sky fronts af7a4a11 and
2ce65b02 are RENDERS with deficiencies of their own, NOT originals (R1): never let them decide proportions against the
originals. In a turnaround, all four views must share the same heights for crown, eyes, chin, shoulders, nipples,
navel, waistband, crotch, gluteal fold, knee, ankle and ground.
Problem (RULES_V15.md §0 gate G1, §4.1 and §10 in ${T}/fix15/RULES_V15.md): the v14 front's navel, crotch and knee sit
45-80 px higher above the sole than the spec canvas (${T}/fix14/taylor_spec_before_v14.md and
/home/user/kyoko-agent/taylor/taylor_spec.md §1, which were derived from the originals) and higher than the back and the
profiles; its eye line is 28 px high. The front canvas is 1696x2528, the others 1664x2496. The v14 front was built from
the render af7a4a11.
Images (read only; never open ${UP}/cb07da2d-image.png):
- v14 views: ${T}/fix15/inputs/{front,back,herleft,herright}/{clothed,bare}_v14clean.png (the frozen clean inputs)
- the originals: ${UP}/33a7fbe2-image.jpg (page 1), ${UP}/f0e82b9e-image.png (page 2), ${UP}/9a2d88df-image.jpg (page 3),
  ${UP}/05b4bed0-image.png, and the panels listed in DECISIONS R2 (6df88b20 on the bike, 58a6821a sitting, 0d02bfb4,
  12798f63, 47a9aab9, 3401617f, de98bf99, 54c7567f, 34f934ad, e0ecdde0, 682ff3a1, 7570699c).
- the renders (secondary only): ${UP}/af7a4a11-image.png, ${UP}/2ce65b02-image.png
Write only under ${OUT}/ (create it; earlier partial files there may be overwritten). Do not edit any image.
Use Python (PIL, numpy, OpenCV). Look at crops with Read.
Define every landmark precisely (knee = centre of the patella, not the band-aid; crotch = lowest point where the thighs
meet; navel = centre of the cavity; eye line = iris centres; crown = top of the skull, not the ahoge; ground = the bare
sole bottom). Report each as height above the sole (h) AND in head heights (crown to chin).
`
const MEAS = { type: 'object', properties: {
  table: { type: 'string', description: 'markdown table of landmarks: image, h px, head heights, method, confidence' },
  findings: { type: 'string' }, sheets: { type: 'array', items: { type: 'string' } } },
  required: ['table', 'findings', 'sheets'] }
const JUDGE = { type: 'object', properties: {
  g1_choice: { type: 'string', description: 'A, B, C, or a new option D with a precise definition' },
  reasoning: { type: 'string' },
  targets: { type: 'string', description: 'exact landmark h targets per view and which views must move, by how much' },
  method: { type: 'string', description: 'how to move them with no quality loss (M1c: no generative redraw)' },
  g2_choice: { type: 'string', description: 'K5 spacing: A, B or C from §0, with the reason, from the ORIGINALS' },
  risks: { type: 'string' } }, required: ['g1_choice', 'reasoning', 'targets', 'method', 'g2_choice', 'risks'] }

phase('Measure')
const m = await parallel([
  () => agent(`${CTX}\nYOUR TASK: measure her proportions in the ORIGINAL comic art: every panel that shows enough of her body (standing, near-standing or seated, any angle) to give ratios in head heights: crown-to-chin, chin-to-nipple, navel, crotch, knee, sole; leg length vs torso; thigh vs shin. Correct for perspective where obvious, say how confident each is, and make a sheet of the panels used with the landmark lines drawn. Then compare with the spec canvas numbers.`, { label: 'measure:originals', phase: 'Measure', schema: MEAS }),
  () => agent(`${CTX}\nYOUR TASK: measure all four v14 views (bare and clothed) with the precise landmark definitions, in h and head heights, and show where the views disagree (a table plus an aligned sheet of the four bare views on a common sole line with horizontal landmark lines). Re-check the RULES_V15 §4.1 numbers; say which are right.`, { label: 'measure:v14-views', phase: 'Measure', schema: MEAS }),
  () => agent(`${CTX}\nYOUR TASK: measure the v14 front against the render af7a4a11 it was built from (register on sole and crown, and on sole and eye line). Show which of the front's proportions came from the render, and list the render's visible deficiencies in proportion and anatomy compared with the originals (for example leg length, torso length, head size, hip width, knee placement).`, { label: 'measure:front-vs-render', phase: 'Measure', schema: MEAS }),
])
const evidence = JSON.stringify(m.filter(Boolean))
phase('Judge')
const j = (await parallel([0, 1].map(i => () => agent(`${CTX}\nYOUR TASK (judge ${i + 1}, independent): decide gate G1 from the evidence. The goal is a turnaround where all four views share the same landmark heights AND match the ORIGINALS as closely as possible (the renders count for nothing against them). Options: A (the spec canvas; the profiles keep most heights, the front stays an outlier for now), B (front and back are masters), C (A now, plus re-proportion the front to the spec), or a better option D you define (for example, if the originals show the spec is wrong somewhere, say where and move the views that are wrong). Give exact targets and the move method under the M1c no-generative-redraw rule: supersampled warps of whole torso or limb segments, then the outline and definition lines re-rendered as vector strokes from the jobs' curve and stroke JSON (fix16/outline/*/curves.json, fix16/defs/*/strokes.json), so no line gets softer. Also decide gate G2 (K5 spacing, §0 and §5.2 of RULES_V15.md) from the originals (the comic panels showing the bumps on her shirt), not from the render. Evidence: ${evidence}`, { label: `judge:${i + 1}`, phase: 'Judge', schema: JUDGE })))).filter(Boolean)
const syn = await agent(`${CTX}\nYOUR TASK: synthesize the two judges into one decision for G1 and G2, with exact targets per view and the method. If they disagree, check the disputed measurements yourself on the originals and decide. Write ${OUT}/G1_DECISION.md. Judges: ${JSON.stringify(j)}\nEvidence: ${evidence}`, { label: 'synthesis', phase: 'Judge', schema: JUDGE })
return { measure: m, judges: j, decision: syn }
