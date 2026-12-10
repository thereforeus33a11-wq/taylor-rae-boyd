export const meta = {
  name: 'g1-proportions-check',
  description: 'Decide which proportions are right for the turnaround (front vs spec/back/profiles), from the originals',
  phases: [
    { title: 'Measure', detail: 'three independent measurements: the user\'s own front, the comic pages, the four v14 views' },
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
The user's standing rule: "Always go back to the OG images." In a turnaround, all four views must share the same
heights for crown, eyes, chin, shoulders, nipples, navel, waistband, crotch, gluteal fold, knee, ankle and ground.
Problem (RULES_V15.md §0 gate G1 and §4.1, §10 in ${T}/fix15/RULES_V15.md): the v14 front's navel, crotch and knee sit
45-80 px higher above the sole than the spec canvas (${T}/fix14/taylor_spec_before_v14.md and
/home/user/kyoko-agent/taylor/taylor_spec.md §1), and higher than the back and the profiles; the eye line is 28 px high.
The front canvas is 1696x2528, the others 1664x2496. The front was built from the user's own corrected front image.
Images (read only; never open ${UP}/cb07da2d-image.png):
- v14 views: ${T}/fix15/inputs/{front,back,herleft,herright}/{clothed,bare}_v14clean.png (the frozen clean inputs)
- the user's own corrected full-body front: ${UP}/af7a4a11-image.png (1664x2496)
- the OG comic pages: ${UP}/33a7fbe2-image.jpg, ${UP}/f0e82b9e-image.png, ${UP}/9a2d88df-image.jpg; ${UP}/05b4bed0-image.png
Write only under ${OUT}/ (create it). Do not edit any image. Use Python (PIL, numpy, OpenCV). Look at crops with Read.
Define every landmark precisely (for example: knee = centre of the patella, not the band-aid; crotch = lowest point of
the crotch where the thighs meet; navel = centre of the cavity; eye line = iris centres; crown = top of the skull, not
the ahoge; ground = the bare sole bottom). Report each as height above the sole (h) AND in head heights (crown to chin).
`
const MEAS = { type: 'object', properties: {
  table: { type: 'string', description: 'markdown table of landmarks: image, h px, head heights, method' },
  findings: { type: 'string' }, sheets: { type: 'array', items: { type: 'string' } } },
  required: ['table', 'findings', 'sheets'] }
const JUDGE = { type: 'object', properties: {
  g1_choice: { type: 'string', description: 'A, B, C, or a new option D with a precise definition' },
  reasoning: { type: 'string' },
  targets: { type: 'string', description: 'exact landmark h targets per view and which views must move, by how much' },
  method: { type: 'string', description: 'how to move them with no quality loss (the M1c rule: no generative redraw)' },
  g2_choice: { type: 'string', description: 'K5 spacing: A, B or C from §0, with the reason' },
  risks: { type: 'string' } }, required: ['g1_choice', 'reasoning', 'targets', 'method', 'g2_choice', 'risks'] }

phase('Measure')
const m = await parallel([
  () => agent(`${CTX}\nYOUR TASK: measure the user's own front (af7a4a11) and the v14 front at the same scale. Register them (scale and translate so the soles and crown match, and separately so the soles and the eye line match), and report every landmark for both. Make an overlay sheet with horizontal lines at each landmark. Is the v14 front faithful to af7a4a11's proportions?`, { label: 'measure:af7-vs-front', phase: 'Measure', schema: MEAS }),
  () => agent(`${CTX}\nYOUR TASK: measure her proportions in the OG comic pages: every panel that shows enough of her body (standing or near-standing, any angle) to give ratios in head heights: crown-to-chin, chin-to-nipple, navel, crotch, knee, sole; leg length vs torso. Correct for perspective where obvious and say how confident each is. Then compare with the spec canvas numbers and with af7a4a11.`, { label: 'measure:og-pages', phase: 'Measure', schema: MEAS }),
  () => agent(`${CTX}\nYOUR TASK: measure all four v14 views (bare and clothed) with the precise landmark definitions, in h and head heights, and show where the views disagree (a table plus an aligned sheet of the four bare views on a common sole line with horizontal landmark lines). Re-check the RULES_V15 §4.1 numbers; say which are right.`, { label: 'measure:v14-views', phase: 'Measure', schema: MEAS }),
])
const evidence = JSON.stringify(m.filter(Boolean))
phase('Judge')
const j = (await parallel([0, 1].map(i => () => agent(`${CTX}\nYOUR TASK (judge ${i + 1}, independent): decide gate G1 from the evidence. The goal is a turnaround where all four views share the same landmark heights AND match the originals (the user's own af7a4a11 and the comic) as closely as possible. Options: A (spec canvas; profiles keep most heights, the front stays an outlier for now), B (front and back are masters), C (A now, plus re-proportion the front to the spec), or a better option D you define (for example, if af7a4a11 shows the spec is wrong, move the back and profiles instead). Give exact targets and the move method under the M1c no-generative-redraw rule (supersampled warps of whole limbs or torso segments, then re-inking the outline as vector strokes). Also decide gate G2 (K5 spacing, §0 and §5.2 of RULES_V15.md) from af7a4a11 and the comic. Evidence: ${evidence}`, { label: `judge:${i + 1}`, phase: 'Judge', schema: JUDGE })))).filter(Boolean)
const syn = await agent(`${CTX}\nYOUR TASK: synthesize the two judges into one decision for G1 and G2, with exact targets per view and the method. If they disagree, check the disputed measurements yourself on the images and decide. Write ${OUT}/G1_DECISION.md. Judges: ${JSON.stringify(j)}\nEvidence: ${evidence}`, { label: 'synthesis', phase: 'Judge', schema: JUDGE })
return { measure: m, judges: j, decision: syn }
