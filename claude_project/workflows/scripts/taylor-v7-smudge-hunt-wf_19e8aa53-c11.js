export const meta = {
  name: 'taylor-v7-smudge-hunt',
  description: 'Find places where freckle or pubic-tuft edits smudged the tan-line edges in the four v7 Taylor views',
  phases: [{ title: 'Hunt', detail: 'waist band near the tuft; buttock crescents near the freckles' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const D = '/home/user/kyoko-agent/taylor'
const BASE = `Images of "Taylor", an adult woman from the user's own comic, as a 4-view turnaround: FRONT ${D}/front_v7.png, HER-LEFT SIDE (faces image-left) ${D}/herleft_v7.png, HER-RIGHT SIDE (faces image-right) ${D}/herright_v7.png, BACK ${D}/back_v7.png.
The user says: "whenever ya fixed or added other features such as her freckles and/or her pubic hair, it causes her tanlines on her butt and the tanline above her shorts to get smudged."
In the user's originals the tan lines are CRISP cel-shading edges (a hard step from pale sand skin to tan, no blur, no ink line), and the freckles are small crisp dark-brown dots sitting ON the pale band without blurring the band's edge. Originals: ${U}/58a6821a-image.png (sitting, clearest tan lines), ${U}/54c7567f-image.png and ${U}/05b4bed0-image.png middle panel (buttocks with freckled crescents), ${U}/34f934ad-image.png and ${U}/24536e9f-image.png (waist band and pubic tuft drawn on top of a crisp band).
Your job: find EVERY place where a tan-line edge is smudged, blurred, smeared, patchy, doubled, broken, has a soft halo, has a colour block/streak, or where the pale band colour is muddied, and especially where this coincides with freckles or the tuft/wisps. Measure: sample pixel rows/columns across the band edge with Python (numpy/PIL) to see how many px the pale-to-tan transition takes (crisp = 1-3 px). Zoom with crops upscaled 3-4x NEAREST saved in ${S}/verify7/<your-label>/ and Read them. Do not modify any other file.
For each problem: file, exact box (x0,y0,x1,y1), what is wrong, measured edge width in px, the clean colours on each side (RGB) you sampled nearby, and a concrete repair (e.g. "redraw the band top edge as a crisp step along the line from (x,y) to (x,y); pale (r,g,b) below, tan (r,g,b) above; keep the freckle dots").`
const JOBS = [
  { key: 'waist', text: 'YOUR AREA: the tan band ABOVE THE SHORTS in all four views (front: x 560-1060, y 930-1060 including under and around the pubic tuft at x 700-820; side views: the band from the belly front, where cream tuft wisps were added, round the hip to the lower back; back: lower back x 640-1040, y 900-990). Also the sleeve bands and the underbust strip in all views.' },
  { key: 'butt', text: 'YOUR AREA: the tan bands at the LEG OPENINGS and the BUTTOCK CRESCENTS with freckles in all four views (front leg openings x 540-1060, y 1130-1240; her-left crescent about x 820-1040, y 1080-1280; her-right crescent about x 560-860, y 1080-1300; back crescents x 620-1060, y 1060-1260). Look for blurred crescent edges, smears around freckles, freckles that are fuzzy blobs instead of crisp dots, patchy band colour, and any edge between the pale crescent and the tan that is soft or uneven.' },
]
const SCHEMA = { type: 'object', properties: {
  issues: { type: 'array', items: { type: 'object', properties: {
    file: { type: 'string' }, box: { type: 'array', items: { type: 'integer' } }, severity: { type: 'string', enum: ['high', 'medium', 'low'] },
    problem: { type: 'string' }, edge_px: { type: 'number' }, colours: { type: 'string' }, fix: { type: 'string' } },
    required: ['file', 'box', 'severity', 'problem', 'fix'] } },
  summary: { type: 'string' } }, required: ['issues', 'summary'] }
phase('Hunt')
const r = await parallel(JOBS.map(j => () => agent(BASE + '\n\n' + j.text, { label: 'smudge:' + j.key, phase: 'Hunt', schema: SCHEMA }).then(x => x ? { area: j.key, ...x } : null)))
return r.filter(Boolean)
