export const meta = {
  name: 'taylor-v8-verify',
  description: 'Independent visual review of the four v8 Taylor views for tan-line and smudge defects',
  phases: [{ title: 'Review', detail: 'one reviewer per view' }],
}
const G = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/v4/grid.py'
const SCHEMA = {
  type: 'object',
  properties: {
    issues: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' },
      box: { type: 'array', items: { type: 'number' } },
      severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      problem: { type: 'string' },
      fix: { type: 'string' } },
      required: ['file', 'box', 'severity', 'problem', 'fix'] } },
    checked_ok: { type: 'array', items: { type: 'string' } },
  },
  required: ['issues', 'checked_ok'],
}
const COMMON = `You are reviewing one view of an original comic character turnaround (Taylor, an adult bike courier, cel-shaded, tanned with crisp pale tan lines). Image files are PNG; look at them with the Read tool on crops you make. Make zoomed crops with: python3 ${G} SRC OUT x0 y0 x1 y1 SCALE [STEP]  (nearest-neighbour zoom with a labelled pixel grid; write OUT under /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/review/ and mkdir it first). You can also use python3 with PIL/numpy/cv2 to sample pixels. Do not modify the source images.
House rules for the tan lines: one crisp, even pale band hugging every edge of the clothing: along the shorts' waistband (wrapping round the hips), along both leg openings (front of the thighs too), broad pale freckled crescents under the back of the shorts on the buttocks, a pale band directly under each red sleeve band, and a thin pale strip directly under the red crop-top hem on the bare underside of the bust. Pale tone ~(243,204,172) lit / ~(210,168,136) shade; tan ~(228,162,138) lit / ~(188,116,90) shade. Bands must have crisp edges, even width, no smudges, no doubled lines, no leftover pale patches outside the band, no tan wedges inside it. Mouth closed is a thin line with NO fang. Face freckles are fine. The back view: the cropped tee ends under the hair, so between the hair tips only bare lower-back skin (shade tone under the hair) shows: no white shirt, no red hem, no leftover outline segments, no smudges, smooth single torso contours.
Report only defects a viewer would notice at 100% zoom; give each a tight box in SOURCE pixel coordinates, a severity (high = obvious at normal viewing size, medium = visible when looking closely, low = nitpick), the problem and a concrete fix. Also list what you checked and found fine in checked_ok. Be skeptical and thorough, but do not invent problems: confirm each by zooming in.`
const VIEWS = [
  { key: 'back', file: '/home/user/kyoko-agent/taylor/back_v8.png', focus: 'Back view (her left = image-left). Priority: the lower back between the hair tips (x 670-1000, y 690-930): any trace of the removed shirt (white, red hem, ink stubs, ghost lines, flat blocks with straight edges, smudges), the torso side contours there; then the buttock crescents, the waist band above the shorts, both sleeve bands (x 590-690 and 1000-1090, y 570-660), heel caps on the soles.' },
  { key: 'front', file: '/home/user/kyoko-agent/taylor/front_v8.png', focus: 'Front view (her left = image-right). Priority: the mouth (no fang), the waist band above the shorts and whether it wraps to both hip outlines, the pubic tuft above the waistband (fine cream strands), both leg-opening bands on the front of the thighs (should be an even ~17 px all along the cuff edges), the underbust strip under the red crop-top hem (x 680-990, y 600-660), sleeve bands, any smudges.' },
  { key: 'herleft', file: '/home/user/kyoko-agent/taylor/herleft_v8.png', focus: 'Side view facing image-left (her left side). Priority: mouth (no fang), belly band above the shorts front, back band and the buttock crescent with freckles, the NEW band under the shorts front leg opening on the front of the thigh (x 680-790, y 1100-1250), the sleeve band (x 830-960, y 585-665), the underbust strip under the red hem (x 645-850, y 640-720), sole band.' },
  { key: 'herright', file: '/home/user/kyoko-agent/taylor/herright_v8.png', focus: 'Side view facing image-right (her right side). Priority: belly band, back band, the buttock crescent, the NEW bands under the front leg openings (x 900-985, y 1180-1270), the sleeve band, the underbust strip (x 840-1030, y 640-715), sole band.' },
]
phase('Review')
const res = await parallel(VIEWS.map(v => () => agent(`${COMMON}\n\nFile: ${v.file}\n${v.focus}\nStart with a downscaled overview of the whole figure, then zoom on each priority area.`, { label: `review:${v.key}`, phase: 'Review', schema: SCHEMA })))
return res.map((r, i) => ({ view: VIEWS[i].key, ...(r || { issues: [], checked_ok: ['(agent failed)'] }) }))
