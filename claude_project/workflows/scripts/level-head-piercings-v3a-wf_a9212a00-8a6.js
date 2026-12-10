export const meta = {
  name: 'level-head-piercings-v3a',
  description: 'Front view: level his head and face him straight ahead (two methods, judged), detailed piercings from the locked recipe, leftover fixes, a readable soft-chest swell on the front; back view head and piercings; reusable pipeline for the mouth pick',
  phases: [
    { title: 'Measure', detail: 'head roll, yaw and gaze on front and back; pivots; what moves with the head' },
    { title: 'Level', detail: 'method A rigid roll, method B roll + face recentred; two independent checks; pick' },
    { title: 'Detail', detail: 'piercing recipe on the levelled front and the back, leftover fixes, front chest swell shading' },
    { title: 'Verify', detail: 'two independent adversarial checks of the finished front and back' },
    { title: 'Report', detail: 'before/after sheets, pipeline notes for the mouth pick and the side views' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/v3`
const FRONT = `${S}/fly_closed/final/clothed_front.png`
const BACK = `${S}/fly_closed/final/clothed_back.png`
const PD = `${S}/venice_help/piercing_detail`

const CONTEXT = `Taylor Rae Boyd is the user's original character, an adult man: a small bitchy femboy from East Texas, cel-shaded anime style. His look record: ${S}/venice_help/him/HIM_DETAILS.md (read it; it is the spec). The display set we work on (soft chest, fly closed): ${FRONT}, ${BACK}; side views come later from another job.
The user's new requests, verbatim:
- "can ya fix it so he is standing up right? His front views has his head slightly to one side, its not level nor is it looking straight ahead."
- Earlier, on piercings: "I want you to give some detail to the vamp bites also. Id like because it reads better as piercings instead of two black dots. Same applies to his other piercings. Shouldnt look flat cys they arent." A recipe for that was locked but never applied to the pictures he ships with.
- Earlier, on the chest: flat with "a slight swell, a touch of softness ... a touch of femininty". The swell is in the side views (22 px bow) but is nearly invisible from the front on his black tee, so the user thinks it isn't there.
What HIM_DETAILS says now: the head "tilts about 6 deg toward his right shoulder (image-left side lower), so his left eye sits about 13-14 px higher than his right (pupil centroids: his right y 375.4, his left y 362.7)". The features also look slightly off the centre of the face oval (a small turn), which reads as not looking straight ahead.`

const RULES = `
RULES
- Write only under ${W}/. Never write to ${S}/fly_closed/, ${S}/venice_help/, ${S}/body2d/, ${S}/bulge_match/, ${S}/mouth/, ${S}/mouth2/, ${S}/true_blind*/, ${S}/chest_swell/, /home/user/kyoko-agent/. Copy any tool you reuse into ${W}/tools/ first.
- Never open: the open-fly OG images (${S}/venice_help/turnaround/final/ and its backups final_*), adult_cues/ or adult_femme/ images, fly_half/, fire2/, refs_excluded/, refs_drive/, nipref/, nude_*, any path with cb07da2d, /root/.claude/uploads/.
- Pixel and vector work first. Image-model edits only through python3 ${S}/venice_help/turnaround/tools/vimg.py (read its source; "status" before and after), masked to one small region, composited, then canon pixels pasted back outside the mask. Cap $3 for this whole job; the balance must never drop below $25; log spend to ${W}/spend.jsonl. Prompts describe the clothed character and say "adult man"; never write an age number. Never reword a prompt to get past a content filter.
- Keep his identity exactly: face, eyes, liner, brows, nose, mouth (the mouth is being redesigned in another job; leave it as is here), freckles, moles, blush, hair shapes and colours, makeup, choker, outfit, body, A-pose, background. No nipple impression or anything else on the tee beyond the chest swell shading.
- Rotating or warping resamples line art: work at 2x or more and come back down, and check line crispness at 4x against the base. No seams, halos, smudges, ghost lines, doubled strands or background mismatch.
- Scratch in /dev/shm, cleaned after; delete explicit paths only. No AI model or tool names in user-facing notes.`

phase('Measure')
const measure = await agent(`${CONTEXT}\n${RULES}\n\nWrite ${W}/MEASURE.md and ${W}/measure.json for the front (and the back where it applies).
1. Head roll: the pupil line, the eye-corner line, the brow line, the face-oval axis (fit an ellipse to the jaw/cheek outline), the nose-mouth-chin axis; give the roll angle from each and a best value.
2. Turn (yaw): where the feature cluster (eyes, nose tip, mouth, chin point) sits against the face oval's centre, left/right cheek widths, ear visibility on each side. Say how big the turn is in px and degrees and which way.
3. Gaze: where each iris sits in its eye opening; does he look at the viewer?
4. The neck and choker axis (is the neck itself tilted?), the shoulder line, and the pivot to rotate the head about (where head meets neck).
5. What moves with the head and what doesn't: hair (crown, fringe, nape tips), ears and earrings, the long white-crimson strand that hangs free beside his neck (after levelling it must still hang straight down with gravity), the choker (stays with the neck), and hair lying on the shoulder.
6. The back view: is the head rolled there too (hair mass axis, nape, ear positions)? Give its angle.
7. The piercing recipe (${PD}/RECIPE.md, ${PD}/SPEC_LINES.md, ${PD}/PIERCING_STYLE.md, tools in ${PD}/tools/, prototype output ${PD}/final_proto/ incl. front_detailed_report.json and views/): list what it needs as input, and whether it can run on a levelled front (piece positions move with the head).
8. The chest: from ${S}/chest_swell/final/MEASURE.md and measure.json and the side views in ${S}/fly_closed/final/, the swell's depth and its height on the body; how a front view of a slim soft-chested man in a thin black cotton tee shows that (light catching across each pec, a soft shadow under it, the print bending slightly). Measure the front tee area.
Return the numbers and a short plan for levelling.`, { label: 'measure', phase: 'Measure', effort: 'high' })

phase('Level')
const METHODS = {
  A: 'Method A, rigid roll: separate the head (with all its hair, ears, earrings, face) from the neck at the pivot, rotate it level about that pivot, rebuild the neck/jaw seam, the hair edges and the background behind, and re-hang the long strand straight down. Do not change the face itself.',
  B: 'Method B, roll plus straight ahead: do method A, then remove the small turn: move the feature cluster to the centre of the face oval with a gentle smooth warp (the eyes, nose, mouth and their surroundings, never their shapes), balance the cheek widths, and set the gaze straight at the viewer if it is off. Keep every feature\'s shape, size and colour. Pixel warp first; a masked image-model touch-up only for seams, cut back to the mask.',
}
const levels = await parallel(Object.entries(METHODS).map(([k, m]) => () => agent(`${CONTEXT}\n${RULES}\n\nMeasurements and plan:\n${measure}\n\n${m}
Write ${W}/level/${k}/front.png, NOTES.md (method, angle, pivot, warp amounts, spend) and a reusable script ${W}/tools/level_${k}.py (input png -> output png, same steps, so the same levelling can be re-run after the mouth changes). Also face_2x.png (base vs result) and full_thumb.png. Measure the result the same way as the measure step (roll, turn, gaze) and report the numbers. Look at it at 1x, 4x on the neck, hair edges and strand, and as a full-body thumbnail.`, { label: `level:${k}`, phase: 'Level', effort: 'high' })))

const CS = { type: 'object', properties: {
  results: { type: 'array', items: { type: 'object', properties: {
    method: { type: 'string' }, level_ok: { type: 'boolean' }, straight_ahead_ok: { type: 'boolean' }, still_him: { type: 'number' },
    natural: { type: 'number' }, artifacts: { type: 'array', items: { type: 'string' } }, fixes: { type: 'string' } },
    required: ['method', 'level_ok', 'straight_ahead_ok', 'still_him', 'natural', 'artifacts', 'fixes'] } },
  pick: { type: 'string' }, why: { type: 'string' } }, required: ['results', 'pick', 'why'] }
const LENS = {
  geometry: 'Your lens: is he really level and looking straight ahead? Measure by code yourself (pupil line, eye corners, face-oval axis, feature cluster vs oval centre, iris positions) on the base and on both results, and also look. Then check the neck, the choker, the shoulder line and the long strand still make physical sense.',
  likeness: 'Your lens: likeness and craft. Is it still exactly him (face shape, features, expression, hair)? Hunt for resampling blur, softened lines, seams at the neck and hair edges, background patches, doubled or cut strands, halos. Compare at 1x, 4x and 8x with the base.',
}
const checks = await parallel(Object.entries(LENS).map(([k, lens]) => () => agent(`${CONTEXT}\n\nCompare the base ${FRONT} with method A ${W}/level/A/front.png and method B ${W}/level/B/front.png (notes beside each). You did not make them. ${lens}
For each: level_ok, straight_ahead_ok, still_him 0-10, natural 0-10, every artifact you find (with coordinates), exact fixes. Pick one (A or B): it must be level, still_him >= 8, and as straight-ahead as possible without changing his face.`, { label: `check:${k}`, phase: 'Level', schema: CS, effort: 'high' })))
const votes = checks.filter(Boolean).map(c => c.pick)
let pick = votes.length && votes.every(v => v === votes[0]) ? votes[0] : null
if (!pick) {
  const sc = { A: 0, B: 0 }
  checks.filter(Boolean).forEach(c => c.results.forEach(r => { if (sc[r.method] === undefined) return
    sc[r.method] += (r.level_ok ? 10 : 0) + (r.straight_ahead_ok ? 5 : 0) + r.still_him + r.natural - r.artifacts.length }))
  pick = sc.B > sc.A ? 'B' : 'A'
}
log(`level pick ${pick} (votes ${JSON.stringify(votes)})`)

phase('Detail')
const front = await agent(`${CONTEXT}\n${RULES}\n\nThe checkers picked method ${pick}. Their notes: ${JSON.stringify(checks)}
On ${W}/level/${pick}/front.png, in this order, writing each stage to ${W}/front/:
1. Apply every fix the checkers listed (also fold them into ${W}/tools/level_${pick}.py so a re-run includes them). -> 1_level.png
2. Detailed piercings: run the locked recipe (${PD}/RECIPE.md, ${PD}/tools/) for all front-visible pieces at their new, levelled positions (septum, brow barbell, both vampire bites, helix ball, mid-helix hoop, lobe hoops, rim hoop, navel skull barbell; whatever the front shows). Run the recipe's per-item checker; 0 px changed outside the piece boxes. Write ${W}/tools/pierce_front.py (input png + piece positions json -> output png) so it can re-run after the mouth changes (the bites follow the mouth corners). -> 2_pierce.png
3. The front soft-chest swell: make the 22 px swell the side views show readable from the front on the black tee, subtly: a soft light catch across the top of each pec, a soft shadow under each that rises toward the armpits, the ERASE print bending very slightly over the curve. Flat male chest with a touch of softness: no cleavage, no breast mounds, no nipple marks. Write two strengths (subtle, clear) and pick the one that reads at full-body thumbnail size without looking like breasts; keep the other. -> 3_chest.png (picked) and 3_chest_alt.png
Save the final as ${W}/front/front_v3a.png with NOTES.md (every step, spend) and face_2x.png, chest_2x.png, full_thumb.png. Return what you did and the numbers.`, { label: 'detail:front', phase: 'Detail', effort: 'high' })
const back = await agent(`${CONTEXT}\n${RULES}\n\nThe back view ${BACK}. Measurements: ${measure}
1. If the head is rolled in the back view, level it to match the levelled front (same angle and pivot logic, mirrored), with the same care for the nape, hair edges, ears and the strand. If it is already level, leave it and say so.
2. Detailed piercings on every back-visible piece via the locked recipe (${PD}/RECIPE.md; note the leftover slip: the back view's helix ball is silver but must be black). Per-item checker; 0 px changed outside the piece boxes.
3. The head and choker rows must match the levelled front's rows (front ${W}/level/${pick}/front.png owns the rows); report the row differences and fix any above 3 px.
Write ${W}/back/back_v3a.png, NOTES.md, head_2x.png, full_thumb.png, and ${W}/tools/back.py. Return what you did and the numbers.`, { label: 'detail:back', phase: 'Detail', effort: 'high' })

phase('Verify')
const VS = { type: 'object', properties: { pass: { type: 'boolean' }, must_fix: { type: 'array', items: { type: 'string' } },
  should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'must_fix', 'should_fix', 'notes'] }
const VL = {
  fidelity: 'Lens: fidelity and craft. Everything except the head angle, the piercings and the front chest shading must be pixel-identical or visually identical to the base; the piercings must read as real 3D jewelry in his cel style (body gradient, highlight on the light side, outline, contact shadow, skin entry) at the same place, count, side and gauge; no artifacts anywhere (check 1x, 4x, 8x).',
  read: 'Lens: how it reads to a person. At full-body thumbnail and at 1x: is he standing upright with his head level and looking straight ahead? Does the chest show a touch of softness from the front without reading as breasts? Do the piercings read as jewelry instead of dots? Is it still clearly the same character?',
}
const verify = await parallel(Object.entries(VL).map(([k, lens]) => () => agent(`${CONTEXT}\n\nVerify the finished front ${W}/front/front_v3a.png against the base ${FRONT}, and the back ${W}/back/back_v3a.png against ${BACK}. Notes: ${W}/front/NOTES.md, ${W}/back/NOTES.md. You did not make them; try to find what is wrong. ${lens}
pass only if there are no must-fix items.`, { label: `verify:${k}`, phase: 'Verify', schema: VS, effort: 'high' })))
let fixRound = null
const mustFix = verify.filter(Boolean).flatMap(v => v.must_fix)
if (mustFix.length) {
  fixRound = await agent(`${CONTEXT}\n${RULES}\n\nFix every must-fix item on ${W}/front/front_v3a.png and ${W}/back/back_v3a.png (in place; keep copies of the previous versions as *_prefix.png). Fold each fix into the tools in ${W}/tools/ so a re-run reproduces it. Items: ${JSON.stringify(mustFix)}. Also handle these should-fix items where cheap: ${JSON.stringify(verify.filter(Boolean).flatMap(v => v.should_fix))}. Re-check each item yourself and return what you fixed and anything you could not.`, { label: 'fix', phase: 'Verify', effort: 'high' })
}

phase('Report')
const report = await agent(`${CONTEXT}\n\nWrite the report for this job.
Measure: ${measure}\nLevel: ${JSON.stringify(levels)}\nChecks: ${JSON.stringify(checks)}; pick ${pick}\nFront: ${front}\nBack: ${back}\nVerify: ${JSON.stringify(verify)}\nFix round: ${fixRound || 'none needed'}
1. ${W}/RESULT.md: what was measured, both methods and the pick, the piercing pass, the chest shading, the back, verify results, open items.
2. ${W}/PIPELINE.md: the exact commands to rebuild the front after the user picks a mouth (mouth patch on the unlevelled front -> level_${pick}.py -> pierce_front.py with the bites at the new mouth corners -> chest step), and what the side views need when they arrive from the bulge/arm job (piercing recipe, rows matched to the front, head upright).
3. ${W}/FOR_THE_USER.md in plain short words: what was off (numbers), what changed, what the checkers said, and that the mouth they pick and the side views get folded in next, then it all goes to his phone and Drive.
4. ${W}/drive/front_before_after.jpg: full body and face close-up, "Before" vs "After" (head level, detailed piercings, chest), plus a piercing close-up row; ${W}/drive/back_before_after.jpg. Clothed only. Look at both.
Return a 15-line summary and the file paths.`, { label: 'report', phase: 'Report', effort: 'high' })

return { pick, votes, verify: verify.map(v => v && { pass: v.pass, must_fix: v.must_fix.length }), report }
