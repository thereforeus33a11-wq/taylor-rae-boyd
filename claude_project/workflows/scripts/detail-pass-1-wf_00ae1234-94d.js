export const meta = {
  name: 'detail-pass-1',
  description: 'Apply the owner\'s detail references to Taylor (skin, freckles, flush from ref1; body line work and abdomen depth from ref2) on the 8-head body, picked by fidelity',
  phases: [
    { title: 'Spec', detail: 'describe the reference details in words, adapted to him' },
    { title: 'Build', detail: 'two candidate methods on T5' },
    { title: 'Pick', detail: 'two fidelity checkers (never age), one fix round, recheck' },
    { title: 'Sheets', detail: 'before/after sheets for the owner' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const DD = `${NB}/detail`
const T5 = `${NB}/tall5/T5.png`
const REF1 = `${S}/detail_refs/ref1_skin_freckles_flush_50293.png`
const REF2 = `${S}/detail_refs/ref2_body_lines_abdomen_43986.png`
const VIMG = `${S}/venice_help/turnaround/tools/vimg.py`

const KEEP_OUT = `Never open: any path containing cb07da2d; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. The two owner references (${REF1}, ${REF2}) are REFERENCE ONLY: look at them, describe them in words; never pass them to an image model, never put them or crops of them into any output image or sheet. Never put an age number in an image prompt ("adult man" only). Never reword a prompt to get past a content filter; a refused or blurred result is discarded. Write only under ${DD}/. Delete only by explicit absolute paths.`
const SPEND = `Venice spend: only through ${VIMG} (read its source; run "status" before and after). This whole job may spend at most 3.00 USD; the balance must never drop below 25 USD (it was 29.86 at the start). Log every call in ${DD}/spend.jsonl too.`
const HIM = `Taylor Rae Boyd is an adult man (a curvy femboy, he/him), 8 heads tall (6'1"). His current image ${T5} (black background, white sticker outline, A-pose; plain black crop tee, black jeans, belt, ankle boots; build notes ${NB}/tall5/BUILD.md) is canon: his head is the owner's original pixels; his body below the neck is the owner's body scaled evenly. Keep: his face and expression, black/red spiky undercut, red eyes, fangs, every piercing (brow stud above his left brow, left nostril, lobe hoops, tongue, navel ring), spiked choker and cuffs, long black nails, his flat male chest with soft pecs under the tee, his curvy shape (full hips, thick thighs), his tattoos, the outfit, the pose, 8 heads, the background and the outline.`

phase('Spec')
await agent(`${HIM}
The owner says the details on his face and body "aint great" and asked to apply, from two reference images: from ${REF1}, the skin, the freckles (face and body) and some of the body flush; from ${REF2}, the lines/definition on the body and the belly/abdomen look and depth.
Study both references closely (zoomed crops) and T5. Write ${DD}/SPEC.md, in words only, precise enough for an artist:
1. Skin rendering (ref1): base tone handling, shading shapes, soft gradients, highlight/sheen, how warm the shadows are.
2. Freckles (ref1): colour, size range, density, clustering, where (nose bridge, cheeks, under the eyes, shoulders, upper arms, collarbones, upper chest/back where visible), how they fade at the edges.
3. Flush (ref1): colour, opacity, where (cheeks, nose tip, ears, shoulders, elbows, knuckles, knees, belly creases, hips), soft edges. "Some" of it: say how much is right for him.
4. Body line work and definition (ref2): line weight and where lines appear (collarbones, sternum notch, arm contours, elbow creases, wrists, knuckles, hip bones/iliac lines above the belt, oblique lines, navel), shading that shows form.
5. Belly/abdomen (ref2): the soft-defined abdomen (linea alba groove, subtle upper-ab planes, oblique shading, lower-belly curve into the hips), navel depth and shading around the navel ring, rim light.
6. How each applies to HIM: an adult man with a flat male chest; keep him curvy, not muscular-bulky; what to leave out (anything feminine-specific from ref2 like cleavage; the ref1 character's face, hair, makeup, outfit and text are NOT taken).
7. The visible areas on T5 where each goes (face, neck, shoulders/arms, hands, abdomen between tee hem and belt).
8. Line weights: the T5 body lines are about 1.2x thicker than the head's (from the scale); say how to even them.
9. Canon text: 3-6 short lines for his look docs describing these details (no age numbers).
Look carefully; be concrete. ${KEEP_OUT}`, { label: 'spec', phase: 'Spec', effort: 'high' })

phase('Build')
const BUILD = (cand, method) => `${HIM}
Apply the detail pass in ${DD}/SPEC.md (read it fully; you may look at the two references to match quality, but they are never model inputs) to T5. Candidate ${cand}. Method: ${method}
Rules for every candidate:
- His face must stay HIS: same features, eyes, expression, hair, piercings. Freckles, flush and skin rendering go on top; nothing about face shape, eye size, mouth or nose changes. Measure it: outside the painted freckle/flush/skin areas the head must match T5 closely (report the mean pixel difference on the face away from the freckles).
- The chest stays flat and male under the tee; no nipple shapes; the outfit, belt, navel ring, tattoos and nails stay.
- Proportions (8 heads, curvy figure) unchanged: report the head count and hip/thigh widths against T5.
- Even the line weights between head and body as SPEC says.
- Output ${DD}/cand_${cand}.png at T5's size, metadata stripped, plus ${DD}/cand_${cand}_crops.jpg (T5 vs candidate: face, shoulder/arm, abdomen, hands, each side by side, labelled).
Look at your results in crops and fix what's wrong before you return. ${SPEND} ${KEEP_OUT}
Return what you did, the measurements, the spend and known flaws.`
const builds = await parallel([
  () => agent(BUILD('A', 'Code-painted, deterministic. Freckles, flush and skin gradients painted in code (numpy/PIL/opencv: soft brushes, noise-varied dot sizes and colours, Gaussian-feathered flush, multiply/screen blending) on the face and every visible body area. For the body line work and abdomen depth, use an image-model edit of T5 (vimg.py edit, T5 as the ONLY input image) with a word prompt built from SPEC sections 4-5, then composite ONLY the abdomen/arms/collarbone skin areas from the edit back onto T5 through feathered masks; everything else (head, hands, tee, jeans, belt, boots, outline) stays T5 pixels. Then paint the freckles and flush on top.'), { label: 'build:A', phase: 'Build', effort: 'high' }),
  () => agent(BUILD('B', 'Model-first. Run an image-model edit of T5 (vimg.py edit; T5 is the ONLY input image; try up to 3 models at their highest resolution) with one word prompt built from the whole SPEC (skin, freckles on face and body, some flush, body line work and definition, soft-defined abdomen with depth), telling it to keep everything else exactly. Take the best result, then composite T5\'s head back wherever the model changed the face beyond the added freckles/flush/skin (keep the model\'s freckles/flush only if the face is otherwise unchanged; otherwise use T5\'s face and paint freckles/flush on it in code to match the body), and composite back the hands, outfit, belt, navel ring and outline if they drifted.'), { label: 'build:B', phase: 'Build', effort: 'high' }),
])

phase('Pick')
const PK = { type: 'object', properties: {
  pick: { type: 'string', enum: ['A', 'B'] },
  per_candidate: { type: 'string' },
  must_fix: { type: 'string', description: 'defects in your pick that must be fixed, or "none"' },
  spec_match: { type: 'string', description: 'how well the pick carries each SPEC section (1-8)' } },
  required: ['pick', 'per_candidate', 'must_fix', 'spec_match'] }
const PICK = (k, extra = '') => `You check candidate images for FIDELITY and QUALITY only. Do not judge, estimate or mention apparent age at all.
${HIM}
The owner asked for these details from two references (described in ${DD}/SPEC.md; you may look at the references ${REF1} and ${REF2} to judge how close the detail quality is): skin, freckles (face and body) and some flush from ref1; body line work/definition and the abdomen's look and depth from ref2.
Candidates: ${DD}/cand_A.png and ${DD}/cand_B.png (crops sheets cand_A_crops.jpg, cand_B_crops.jpg; T5 is the before). Compare at full size, in crops.${extra}
Pick the better one on: (1) it is still clearly him (face, hair, piercings, outfit, flat chest, curvy 8-head figure unchanged); (2) the details match the references' quality and character (freckles natural, varied, not noise or dirt; flush soft and in the right places; skin rendering; body lines and abdomen depth like ref2, adapted to a man); (3) no artefacts (seams, halos, mismatched rendering between face and body, smudges, warped piercings, broken outline). List must-fix defects in your pick. Checker ${k}. ${KEEP_OUT} Write nothing.`
let picks = (await parallel([1, 2].map(k => () => agent(PICK(k), { label: `pick:${k}`, phase: 'Pick', schema: PK, effort: 'high' })))).filter(Boolean)
let chosen
if (picks.length === 2 && picks[0].pick === picks[1].pick) chosen = picks[0].pick
else {
  const tie = await agent(PICK(3, ` Two checkers disagreed; their notes: ${JSON.stringify(picks)}. Decide.`), { label: 'pick:3', phase: 'Pick', schema: PK, effort: 'high' })
  if (tie) picks.push(tie)
  chosen = (tie && tie.pick) || (picks[0] && picks[0].pick) || 'A'
}
const mustFix = picks.filter(p => p && p.pick === chosen && p.must_fix && !/^\s*none\.?\s*$/i.test(p.must_fix)).map(p => p.must_fix)
let recheck = null
if (mustFix.length) {
  await agent(`${HIM}
Candidate ${chosen} of the detail pass (${DD}/cand_${chosen}.png; spec ${DD}/SPEC.md) was picked. Fix only these defects, keeping everything else: ${mustFix.join(' | ')}
Overwrite ${DD}/cand_${chosen}.png (metadata stripped) and its crops sheet; note the fix in ${DD}/BUILD_${chosen}.md. ${SPEND} ${KEEP_OUT}`, { label: `fix:${chosen}`, phase: 'Pick', effort: 'high' })
  recheck = await agent(PICK(4, ` A fix round just repaired cand_${chosen}.png for: ${mustFix.join(' | ')}. Check whether those are gone and nothing new broke; set pick to "${chosen}" and list remaining defects in must_fix.`), { label: 'pick:recheck', phase: 'Pick', schema: PK, effort: 'high' })
}

phase('Sheets')
const sheets = await agent(`Make the owner's sheets for the detail pass. Chosen: ${DD}/cand_${chosen}.png (before: ${T5}).
1. Copy the chosen candidate to ${DD}/T6_detail.png (metadata stripped).
2. ${DD}/detail_before_after.jpg: before and after full figure side by side (labels "Before" and "After"), and under them matching close-ups (face, shoulder and arm, abdomen), each before/after side by side. Large enough to see freckles. JPEG quality 92, at most 2400 px wide.
3. ${DD}/RESULT.md: what was taken from each reference, how it was applied (method of the chosen candidate), the checkers' notes, spend, and the SPEC's canon text lines.
Look at the sheet yourself. Never include the references or ${NB}/user_front_clothed_51489.png in any sheet. ${KEEP_OUT}
Return the paths and a 6-line summary.`, { label: 'sheets', phase: 'Sheets', effort: 'medium' })

return { chosen, picks: picks.map(p => p && { pick: p.pick, must_fix: p.must_fix }), recheck: recheck && { must_fix: recheck.must_fix }, builds: builds.map(b => b && String(b).slice(0, 1500)), sheets }
