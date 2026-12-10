export const meta = {
  name: 'taylor-bare-review',
  description: 'Independent visual review of the v12 clothed and bare turnaround views for glitches',
  phases: [{ title: 'Review' }],
}
const DIR = '/home/user/kyoko-agent/taylor'
const COMMON = `You are reviewing character reference art for an adult (early twenties) original comic character, Taylor, drawn in a cel-shaded comic style with black outlines, on a plain light-grey background. These are model-sheet views for 3D/2D modelling and rigging. The bare versions are a neutral anatomical reference (non-sexual). The owner's design rules: crisp, smooth pale untanned areas exactly where clothes (crop T-shirt with sleeves, short denim shorts, red fingerless gloves, flip-flop Y-straps, visor) were, with smooth (not jagged or notched) tan-line edges; one clean continuous black outline everywhere (no doubled, broken, dotted or smudged lines); no leftover clothing pixels (denim blue, white/blue pocket lining, red/maroon glove scraps, plum flip-flop bits); no smudges or blotches; consistent proportions between views; band-aid on her LEFT knee (image-right in the front view); her-left and her-right side views should match in butt/hip/leg shape (mirror-consistent).
Tools: use Python (PIL, numpy) via Bash to crop and zoom regions (e.g. 2x-4x) into PNGs in your own scratch folder /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review12/<your-label>/ and look at them with the Read tool. Work systematically: head, chest, arms, hands, pelvis/hips, butt, legs, knees, feet. Be concrete and skeptical; report only real visible defects a viewer would notice, each with the file, approximate pixel box (x0,y0,x1,y1 in the full-resolution file), what is wrong and how severe (high/medium/low). Do not modify any files outside your scratch folder.`
const SCHEMA = { type: 'object', properties: { defects: { type: 'array', items: { type: 'object', properties: {
  file: { type: 'string' }, box: { type: 'array', items: { type: 'number' } }, what: { type: 'string' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] } },
  required: ['file', 'box', 'what', 'severity'] } }, summary: { type: 'string' } }, required: ['defects', 'summary'] }
const JOBS = [
  { label: 'bare-front', files: [`${DIR}/bare_v12/front_bare.png`], extra: 'Front view (image-left is HER RIGHT). Compare against the clothed front for silhouette: ' + DIR + '/front_v12.png' },
  { label: 'bare-sides', files: [`${DIR}/bare_v12/herleft_bare.png`, `${DIR}/bare_v12/herright_bare.png`], extra: 'Side views. Her left side faces image-left; her right side faces image-right. Also check mirror consistency between them (mirror one to compare).' },
  { label: 'bare-back', files: [`${DIR}/bare_v12/back_bare.png`], extra: 'Back view (HER LEFT is image-left).' },
  { label: 'clothed-sides', files: [`${DIR}/herleft_v12.png`, `${DIR}/herright_v12.png`], extra: 'Clothed side views. The owner complained that her right side had line and proportion errors around the lower back, butt and upper thigh compared with her left side; check whether that is now fixed and list anything still off.' },
]
phase('Review')
const res = await parallel(JOBS.map(j => () => agent(`${COMMON}\n\nYour job (${j.label}): review ${j.files.join(' and ')}. ${j.extra}`, { label: j.label, phase: 'Review', schema: SCHEMA })))
return JOBS.map((j, i) => ({ label: j.label, result: res[i] }))