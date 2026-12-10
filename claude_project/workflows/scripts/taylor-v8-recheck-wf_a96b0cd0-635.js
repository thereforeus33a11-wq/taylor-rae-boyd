export const meta = {
  name: 'taylor-v8-recheck',
  description: 'Re-check the four fixed Taylor views for the targeted fixes and any remaining artifacts',
  phases: [{ title: 'Review', detail: 'one reviewer per view' }, { title: 'Verify', detail: 'refute medium findings' }],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const COMMON = `You are checking one view of an original anime-style character turnaround (adult woman, bike courier, tan with crisp pale tan lines). The image is a PNG at ${T}/<view>_v8.png (1664x2496 px). Read it with the Read tool, and zoom with: python3 ${S}/v4/grid.py <src.png> <out.png> x0 y0 x1 y1 scale [gridstep]  (writes a gridded zoom you then Read; put outputs in ${S}/v6gen/rv_<view>_*.png). The previous version for comparison is ${T}/<view>_v7.png.
Design rules: tan lines are ONE crisp, even pale band hugging every clothing edge: along the shorts waistband wrapping around the hips, along both leg openings (front of the thighs too), broad freckled pale crescents under the back of the shorts, a pale band under each red sleeve band, a thin pale strip under the red crop-top hem on the bare underside of the bust. Pale colour is about (240-246, 197-208, 167-177) lit and (210-215,165-170,136-140) in shade; tan is about (228,162,138) lit and (171-190,105-120,83-95) shade. A few unoutlined cream wisps of pubic hair at the belly front above the waistband are intended. Freckles on the butt/upper thighs are intended (also on tan just below the crescents). Cel shading (flat tones with hard steps) is intended.
Your job: (1) check each listed fixed spot really looks clean now; (2) scan the whole body for remaining defects of these kinds only: tan strips/gaps between an ink outline and a pale band, bands that narrow to wedges or end abruptly, broken or missing outlines, stray lines, ghost/dotted lines, smudges, specks, seams with flat cut-offs, leftover shirt pieces. Ignore style choices and anatomy. Report only things a viewer would notice at 100% zoom. Give a tight box [x0,y0,x1,y1] in image px for every issue and rate severity: medium (visible at 100%) or low (needs zoom). Be concrete and do not invent issues; if unsure, zoom in first.`

const VIEWS = [
  { view: 'back', fixed: 'Fixed spots: tan strips between the shorts cuff outlines and both pale crescents [636,1086,795,1210] and [876,1088,1032,1215] (also the corner at [955,1110,980,1130]); shadow under the central hair tip [793,905,840,922]; left end of the band above the shorts [655,925,750,972] (shade/lit split should be a clean diagonal); right end of that band [955,925,1012,972] (should wrap to the hip outline with a pale-shade strip and pink rim); white specks along the top of the waistband [700,940,980,955]. The lower back between the hair tips must show no shirt remnants.' },
  { view: 'herleft', fixed: 'She faces image-left. Fixed spots: belly front outline behind the cream wisps [655,1035,700,1085] (outline should be continuous); white speck at the back waist [936,995,948,1012]; band under the front shorts hem near the glove [748,1100,795,1165] (no brown strip under the hem, no ghost lines); small nub [936,696,948,710].' },
  { view: 'herright', fixed: 'She faces image-right. Fixed spots: belly front outline [965,1030,995,1090] (continuous outline restored); near-leg band under the cuff [915,1195,948,1255] (should be an even strip ~18 px parallel to the hem, with the vertical rim highlight at x 936-945 below it); far-thigh highlight [955,1240,972,1280]; stray light line removed [805,1180,820,1268]; underbust strip reaching the back outline [843,698,862,714].' },
  { view: 'front', fixed: 'Fixed spots: right-thigh highlight should run smoothly from under the band down the thigh with no flat top or seam [940,1165,995,1300]; left-thigh highlight top softened [640,1225,680,1260]; dark block at the outer cuff corner repainted [1015,1104,1033,1124]; grey scribbles removed from the cyan hair rim [1000,385,1030,435].' },
]

const REVIEW = {
  type: 'object',
  properties: {
    view: { type: 'string' },
    fixed_checks: { type: 'array', items: { type: 'object', properties: { spot: { type: 'string' }, ok: { type: 'boolean' }, note: { type: 'string' } }, required: ['spot', 'ok', 'note'] } },
    issues: { type: 'array', items: { type: 'object', properties: { box: { type: 'array', items: { type: 'number' } }, severity: { type: 'string', enum: ['medium', 'low'] }, desc: { type: 'string' } }, required: ['box', 'severity', 'desc'] } },
  },
  required: ['view', 'fixed_checks', 'issues'],
}
const VERDICT = { type: 'object', properties: { real: { type: 'boolean' }, severity: { type: 'string', enum: ['medium', 'low', 'none'] }, note: { type: 'string' } }, required: ['real', 'severity', 'note'] }

const results = await pipeline(
  VIEWS,
  v => agent(`${COMMON.replaceAll('<view>', v.view)}\n\nView: ${v.view}. ${v.fixed}`, { label: `review:${v.view}`, phase: 'Review', schema: REVIEW }),
  (r, v) => {
    if (!r) return null
    const meds = r.issues.filter(i => i.severity === 'medium')
    return parallel(meds.map(i => () => agent(
      `Independently check a claimed defect in ${T}/${v.view}_v8.png (1664x2496). Zoom with: python3 ${S}/v4/grid.py <src.png> <out.png> x0 y0 x1 y1 scale [gridstep] (write to ${S}/v6gen/vf_${v.view}_*.png, then Read it). Compare with ${T}/${v.view}_v7.png if useful. Claim: "${i.desc}" at box ${JSON.stringify(i.box)}. Context: cel-shaded anime art with crisp pale tan-line bands next to clothing; flat tones, hard shading steps and freckles are intended. Try to refute the claim. Is it a real, visible-at-100% artifact (stray line, gap, smudge, seam, broken outline, uneven band)? Default to real=false if it is intended shading or you cannot see it.`,
      { label: `verify:${v.view}`, phase: 'Verify', schema: VERDICT }).then(vd => ({ ...i, verdict: vd })))).then(vs => ({ ...r, verified: vs.filter(Boolean) }))
  }
)
return results.filter(Boolean)
