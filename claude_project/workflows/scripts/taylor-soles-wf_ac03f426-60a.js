export const meta = {
  name: 'taylor-soles',
  description: 'Survey the originals for how Taylor\'s untanned soles are drawn, and map where sole skin is visible in each turnaround view',
  phases: [
    { title: 'Survey', detail: 'originals: sole colour and extent; current views: where sole skin shows' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const COMMON = `Context: "Taylor" is an adult woman from the user's own comic, drawn with deep caramel tan skin. The user just pointed out that the SOLES of her feet are NOT tanned (pale), and that this matters whenever the bottom of her feet or the bottom edges of the sides of her feet are in view. We are finishing a turnaround (front, her left side, her right side, back) and must paint this correctly.
How to look: Read images with the Read tool. To zoom or sample colours, write short Python (PIL/numpy) scripts that crop/upscale/sample and save into ${S}/soles/<your-label>/, then Read them. Report pixel coordinates in the original image's own pixels. Do not modify any existing file outside ${S}/soles/.`

const SURVEY = {
  type: 'object',
  properties: {
    panels: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, box: { type: 'string', description: 'x0,y0,x1,y1 of the foot' },
      what_is_visible: { type: 'string' },
      sole_rgb: { type: 'string' }, top_of_foot_rgb: { type: 'string' }, shin_rgb: { type: 'string' },
      boundary: { type: 'string', description: 'where the pale/tan boundary runs on this foot and how sharp it is' } },
      required: ['file', 'box', 'what_is_visible', 'sole_rgb', 'top_of_foot_rgb', 'boundary'] } },
    rules: { type: 'array', items: { type: 'string' }, description: 'drawing rules derived from the evidence: colour relation (ratio or delta vs the local tan), how far the pale skin wraps up the heel back, the outer edge, the inner arch, the toes; edge softness; highlights' },
    sole_delta: { type: 'string', description: 'recommended colour change from local tan skin to sole skin, as per-channel multipliers and/or additive RGB, with the measurements behind it' },
  },
  required: ['panels', 'rules', 'sole_delta'],
}
const MAP = {
  type: 'object',
  properties: {
    views: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' },
      feet: { type: 'array', items: { type: 'object', properties: {
        which: { type: 'string', description: 'her left/right foot, near/far' },
        regions: { type: 'array', items: { type: 'string' }, description: 'each region where sole skin should show: name (heel back, lateral edge, arch, toe tips...), polygon or box in pixels, expected height of the pale band in px at a few x positions' } },
        required: ['which', 'regions'] } },
      notes: { type: 'string' } }, required: ['file', 'feet', 'notes'] } },
  },
  required: ['views'],
}

phase('Survey')
const [survey, map] = await parallel([
  () => agent(COMMON + `
TASK: Survey EVERY original image for evidence of how her soles are drawn. Files: list ${U} and open every image in it EXCEPT cb07da2d-* (do not open that one). Pages are large comic pages with several panels; look for every panel where her feet show (standing feet, feet on pedals, a lifted foot, heels from behind, flip-flops). The clearest known evidence is ${U}/e0ecdde0-image.png right panel (a foot lifting off a flip-flop: pale sole, and the standing foot's heel). For each foot you find, sample representative RGB values (median of a small patch, avoiding ink lines, highlights and shadows) of: the sole skin, the top of the same foot, and the shin/ankle; describe where the pale/tan boundary runs (on the heel back, along the outer edge, under the arch, at the toes) and how sharp or soft it is. Then derive drawing rules and a recommended colour change from local tan skin to sole skin.`, { label: 'survey:originals', phase: 'Survey', schema: SURVEY }),
  () => agent(COMMON + `
TASK: For each of these turnaround views, map exactly where sole skin (the untanned underside of the foot that wraps up onto the heel back, the bottom of the outer edge and the inner arch) would be visible, given the camera angle in that view (eye-level camera; the feet stand flat in dark plum flip-flops). Remember the sole skin wraps up the back of the heel (strongly), the lower outer edge of the foot (a thin band), and the inner arch (where the arch lifts off the flip-flop). Views:
- FRONT: /home/user/kyoko-agent/taylor/front_v6.png (feet seen from the front and slightly above; probably almost nothing, but check the outer edges by the soles)
- HER LEFT SIDE (faces image-left; we see the OUTER side of her left foot; the far foot is mostly hidden): ${S}/v6gen/herleft__seedream-v5-5-edit__10.png
- HER RIGHT SIDE (faces image-right; we see the OUTER side of her right foot): ${S}/v6gen/HR1.png
- BACK (heels toward the camera): ${S}/v6gen/B1f.png
For every foot, give the regions as pixel polygons/boxes in that file, with the expected height of the pale band at a few x positions (in px), based on the foot's size in that image. Be concrete and conservative: the band hugs the bottom edge of the skin just above the flip-flop.`, { label: 'map:views', phase: 'Survey', schema: MAP }),
])
return { survey, map }
