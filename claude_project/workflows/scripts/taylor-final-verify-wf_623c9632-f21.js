export const meta = {
  name: 'taylor-final-verify',
  description: 'Adversarially verify the final Taylor turnaround: spec checklist, cross-view consistency, and edit-artifact hunt',
  phases: [
    { title: 'Verify', detail: 'three independent reviewers with different lenses' },
  ],
}
const T = '/home/user/kyoko-agent/taylor/v3'
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const BASE = `
You are reviewing a finished character turnaround of "Taylor", an adult woman in her early twenties from the user's own comic. Review only her appearance and the image quality.
Final views (each 1696x2528, same scale, ground line at y~2505, flat grey background 204,204,204):
- ${T}/front.png (approved by the user; it is the reference for every other view)
- ${T}/her_left_side.png (she faces IMAGE-LEFT, strict profile, we see HER LEFT side)
- ${T}/back.png (HER LEFT is image-left)
- ${T}/her_right_side.png (she faces IMAGE-RIGHT, strict profile, we see HER RIGHT side)
- ${T}/taylor_turnaround.png (the four assembled, 4784x2698)
Written spec: /home/user/kyoko-agent/taylor/taylor_spec.md — read the "Turnaround rules (per view)", "Your choices" and "Approved front: Nano 2.1 base" sections; later sections win. Original comic art for ground truth: ${U}/9a2d88df-image.jpg, ${U}/f0e82b9e-image.png, ${U}/682ff3a1-image.png (face, glowing eyes), ${U}/dbcb6747-image.png (shorts from behind).
Deliberate edits already made (do not report these as problems): the profile visor brims were shortened to a short brim; the ahoge in the profiles is a compact upright loop; white four-point concave stars were painted into the irises; the red band across the back of the hair was removed; the her-left torso hem was raised to show the lower bust curve like the front; the her-left navel piercing and back pocket were fixed; the her-right far foot was removed; the her-right visor end tab was painted over with hair; pale tan bands were painted under the front cuffs; the band-aid was recoloured beige. The user explicitly WANTS: rust-brown face freckles with pink blush, freckles on the upper thighs, the V-shaped bikini-string tan stripes on the abdomen, the thigh definition lines.
How to look: Read images with the Read tool. Zoom by writing short Python (PIL) scripts that crop and upscale 2-4x into ${S}/verify/<your-label>/, then Read them. Look at full resolution systematically, region by region (head, face, eye, visor, ahoge, hair, chest/logo, hem, arms, gloves, belly/piercing/tuft/tan stripes, shorts/cuffs, thighs/freckles, knees/band-aid, calves, feet/flip-flops), in every view. Do not edit any image or file outside your verify folder.
Report only REAL problems you have verified by zooming, each with the view file, approximate pixel box (x0,y0,x1,y1) in that view's own coordinates, what is wrong, severity (high = a viewer would notice at normal size or it breaks the design; medium = visible when zoomed; low = nitpick), and a concrete fix. If something is fine, do not list it. Be adversarial: assume there are still problems and hunt for them, but do not invent any.`
const LENSES = [
  { key: 'spec', text: 'YOUR LENS: spec and orientation compliance per view (logo side, fang side, face lock side, ahoge direction, band-aid knee and visibility, no back pockets, no backpack, eye style, visor, tan lines, piercing, tuft, freckles, flip-flops, dry skin, single figure, strict profiles).' },
  { key: 'consistency', text: 'YOUR LENS: cross-view consistency against the approved front: same hair length and colour, same skin colour, same body proportions (bust size, waist, hips, thighs), same outfit details (sleeve bands, hem height, shorts rise and cuff width, glove cuffs), same tan lines and freckles, same line weight, same height/scale and ground line. Compare matching features view against view with measurements where useful.' },
  { key: 'artifacts', text: 'YOUR LENS: editing artifacts. The side and back views were locally edited with pastes and pixel fills. Hunt for seams, rectangular patches, ghost outlines, stray dark or coloured specks, smeared or streaky areas, broken or doubled outlines, colour mismatches at paste edges, halos, and background unevenness, especially around the visors, ahoge, irises, the back of the head, the her-left torso (hem, navel, seat of the shorts), the her-right feet, the her-right side hair behind the face, and the front cuffs/band-aid.' },
]
const SCHEMA = { type: 'object', properties: { issues: { type: 'array', items: { type: 'object', properties: {
  view: { type: 'string' }, box: { type: 'string' }, problem: { type: 'string' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] }, fix: { type: 'string' } },
  required: ['view', 'box', 'problem', 'severity', 'fix'] } }, overall: { type: 'string' } }, required: ['issues', 'overall'] }
phase('Verify')
const res = await parallel(LENSES.map(l => () => agent(BASE + '\n' + l.text, { label: `verify:${l.key}`, phase: 'Verify', schema: SCHEMA }).then(r => r ? { lens: l.key, ...r } : null)))
return res.filter(Boolean)
