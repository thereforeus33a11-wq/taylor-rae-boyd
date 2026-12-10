export const meta = {
  name: 'detail-pass-2',
  description: 'Owner detail pass on the 8-head body: skin, freckles, flush (ref1) and body lines, abdomen depth (ref2), plus more detailed eyes that fit who he is (no reference); picked by fidelity',
  phases: [
    { title: 'Spec', detail: 'skin/body spec from the refs; eye spec from his own image and who he is' },
    { title: 'Build', detail: 'two body/skin candidates; two eye variants' },
    { title: 'Pick', detail: 'fidelity checkers (never age), one fix round each' },
    { title: 'Sheets', detail: 'before/after and eye sheets for the owner' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const DD = `${NB}/detail`
const T5 = `${NB}/tall5/T5.png`
const REF1 = `${S}/detail_refs/ref1_skin_freckles_flush_50293.png`
const REF2 = `${S}/detail_refs/ref2_body_lines_abdomen_43986.png`
const VIMG = `${S}/venice_help/turnaround/tools/vimg.py`
const PERSONA = '/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt'

const KEEP_OUT = `Never open: any path containing cb07da2d; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. The two owner references (${REF1}, ${REF2}) are REFERENCE ONLY: look at them, describe them in words; never pass them to an image model, never put them or crops of them into any output image or sheet. Never put an age number in an image prompt ("adult man" only). Never reword a prompt to get past a content filter; a refused or blurred result is discarded. Write only under ${DD}/ (an interrupted earlier run left ${DD}/crops/; reuse or ignore it). Delete only by explicit absolute paths.`
const SPEND = `Venice spend: only through ${VIMG} (read its source; run "status" before and after). This whole job may spend at most 3.00 USD; the balance must never drop below 25 USD (it was 29.86 at the start). Log every call in ${DD}/spend.jsonl too.`
const HIM = `Taylor Rae Boyd is an adult man (a curvy femboy, he/him), 8 heads tall (6'1"). His current image ${T5} (black background, white sticker outline, A-pose; plain black crop tee, black jeans, belt, ankle boots; build notes ${NB}/tall5/BUILD.md) is canon: his head is the owner's original pixels; his body below the neck is the owner's body scaled evenly. Keep: his face and expression, black/red spiky undercut, red eyes, fangs, every piercing (brow stud above his left brow, left nostril, lobe hoops, tongue, navel ring), spiked choker and cuffs, long black nails, his flat male chest with soft pecs under the tee, his curvy shape (full hips, thick thighs), his tattoos, the outfit, the pose, 8 heads, the background and the outline.`

phase('Spec')
await parallel([
  () => agent(`${HIM}
The owner says the details on his face and body "aint great" and asked to apply, from two reference images: from ${REF1}, the skin, the freckles (face and body) and some of the body flush; from ${REF2}, the lines/definition on the body and the belly/abdomen look and depth. (His EYES are a separate job; leave them out of this spec.)
Study both references closely (zoomed crops) and T5. Write ${DD}/SPEC.md, in words only, precise enough for an artist:
1. Skin rendering (ref1): base tone handling, shading shapes, soft gradients, highlight/sheen, how warm the shadows are.
2. Freckles (ref1): colour, size range, density, clustering, where (nose bridge, cheeks, under the eyes, shoulders, upper arms, collarbones, upper chest/back where visible), how they fade at the edges.
3. Flush (ref1): colour, opacity, where (cheeks, nose tip, ears, shoulders, elbows, knuckles, knees, belly creases, hips), soft edges. "Some" of it: say how much is right for him.
4. Body line work and definition (ref2): line weight and where lines appear (collarbones, sternum notch, arm contours, elbow creases, wrists, knuckles, hip bones/iliac lines above the belt, oblique lines, navel), shading that shows form.
5. Belly/abdomen (ref2): the soft-defined abdomen (linea alba groove, subtle upper-ab planes, oblique shading, lower-belly curve into the hips), navel depth and shading around the navel ring, rim light.
6. How each applies to HIM: an adult man with a flat male chest; keep him curvy, not muscular-bulky; what to leave out (anything feminine-specific from ref2 like cleavage; the ref1 character's face, hair, makeup, outfit and text are NOT taken).
7. The visible areas on T5 where each goes (face except the eyes, neck, shoulders/arms, hands, abdomen between tee hem and belt).
8. Line weights: the T5 body lines are about 1.2x thicker than the head's (from the scale); say how to even them.
9. Canon text: 3-6 short lines for his look docs describing these details (no age numbers).
Be concrete. ${KEEP_OUT}`, { label: 'spec:skin-body', phase: 'Spec', effort: 'high' }),
  () => agent(`${HIM}
The owner: "can you give more detail to his eyes? ... Want it more in line [with] who and how [he is] too." No reference image for the eyes: design from his own eyes and from who he is.
1. Study his eyes in T5 at high zoom (crop and upscale the head 4x for viewing): iris colour and layers, pupil, catchlights, sclera, upper and lower lash lines, lids, creases, brows, the fringe over his right eye, and what is flat or missing.
2. Read who he is in ${PERSONA} (his own identity doc; read only; skim for personality, attitude, how he carries himself, his look section). Summarise in 5 lines what his eyes should say (e.g. sly, confident, deadpan, bratty, warm underneath) — your words from the doc, not a guess.
3. Write ${DD}/EYES_SPEC.md, words only, precise enough for an artist, for two variants:
   - E1 "detail": same eye shape, size, lid line, gaze and expression as now; add detail only: layered red iris (darker limbal ring, mid-tone body, brighter inner ring or flecks, fine radial fibres), a crisp pupil, a sharp main catchlight plus a soft secondary one, soft sclera shading under the upper lid, a defined upper lash line with lash clumps and whatever liner suits him, a subtle lower lash line, lid crease, a little wetness at the waterline. Say colours (hex), sizes relative to the iris, placement.
   - E2 "his look": everything in E1 plus a small change in the lids that carries his attitude per the doc (for example slightly heavier, hooded or half-lidded upper lids, a sharper outer corner or a touch of wing in the liner). The eyes must NOT get bigger or rounder; the iris size stays; the gaze direction stays; his face stays his.
   - For both: what must not change (eye size, spacing, colour family red, fringe, brow piercing, face shape), and how each looks at full-figure scale (the eye is small there: say which details survive and which are close-up only).
   - Canon text: 2-4 short lines for his look docs per variant (no age numbers).
${KEEP_OUT}`, { label: 'spec:eyes', phase: 'Spec', effort: 'high' }),
])

phase('Build')
const BUILD = (cand, method) => `${HIM}
Apply the skin/body detail pass in ${DD}/SPEC.md (read it fully; you may look at the two references to match quality, but they are never model inputs) to T5. Candidate ${cand}. Method: ${method}
Rules for every candidate:
- Do NOT change the eyes (a separate job does them): the eye regions stay T5 pixels exactly.
- His face must stay HIS: freckles, flush and skin rendering go on top; nothing about face shape, eyes, mouth or nose changes. Measure it: outside the painted freckle/flush/skin areas the head must match T5 closely (report the mean pixel difference on the face away from the freckles).
- The chest stays flat and male under the tee; no nipple shapes; the outfit, belt, navel ring, tattoos and nails stay.
- Proportions (8 heads, curvy figure) unchanged: report the head count and hip/thigh widths against T5.
- Even the line weights between head and body as SPEC says.
- Output ${DD}/cand_${cand}.png at T5's size, metadata stripped, plus ${DD}/cand_${cand}_crops.jpg (T5 vs candidate: face, shoulder/arm, abdomen, hands, each side by side, labelled), and ${DD}/BUILD_${cand}.md (method, prompts, models, measurements, spend, known flaws).
Look at your results in crops and fix what's wrong before you return. ${SPEND} ${KEEP_OUT}
Return what you did, the measurements, the spend and known flaws.`
await parallel([
  () => agent(BUILD('A', 'Code-painted, deterministic. Freckles, flush and skin gradients painted in code (numpy/PIL/opencv: soft brushes, noise-varied dot sizes and colours, Gaussian-feathered flush, multiply/screen blending) on the face (not the eyes) and every visible body area. For the body line work and abdomen depth, use an image-model edit of T5 (vimg.py edit, T5 as the ONLY input image) with a word prompt built from SPEC sections 4-5, then composite ONLY the abdomen/arms/collarbone skin areas from the edit back onto T5 through feathered masks; everything else (head, hands, tee, jeans, belt, boots, outline) stays T5 pixels. Then paint the freckles and flush on top.'), { label: 'build:A', phase: 'Build', effort: 'high' }),
  () => agent(BUILD('B', 'Model-first. Run an image-model edit of T5 (vimg.py edit; T5 is the ONLY input image; try up to 3 models at their highest resolution) with one word prompt built from the whole SPEC (skin, freckles on face and body, some flush, body line work and definition, soft-defined abdomen with depth), telling it to keep everything else exactly. Take the best result, then composite T5\'s head back wherever the model changed the face beyond the added freckles/flush/skin (keep the model\'s freckles/flush only if the face is otherwise unchanged; otherwise use T5\'s face and paint freckles/flush on it in code to match the body), always keep T5\'s eyes, and composite back the hands, outfit, belt, navel ring and outline if they drifted.'), { label: 'build:B', phase: 'Build', effort: 'high' }),
])
await agent(`${HIM}
Build two eye variants per ${DD}/EYES_SPEC.md (read it fully) on T5's head. Work at 4x: crop T5's head, upscale it (Lanczos), do the eye work there, downscale back and composite ONLY the two eye regions onto T5 through feathered masks that stop at the lids and brows (the fringe over his right eye stays on top exactly as in T5).
Method: an image-model edit of the upscaled T5 head crop (vimg.py edit; the crop of T5 is the ONLY input image; up to 3 models, highest resolution) with a word prompt from EYES_SPEC for each variant, then take only the eyes from the best result; touch up in code where needed (catchlights, limbal ring, lash clumps) so both eyes match each other. If no model keeps his eyes' shape and gaze, paint the detail in code on the upscaled crop instead.
Hard limits: eye size, spacing, iris size, gaze direction and red colour family unchanged (E2 changes only the lids/liner as EYES_SPEC says, never bigger or rounder eyes); everything outside the eye masks is T5's pixels. Measure and report eye-opening height/width and iris diameter for T5, E1 and E2.
Output: ${DD}/eyes_E1.png and ${DD}/eyes_E2.png (full T5-size images, metadata stripped), ${DD}/eyes_E1_head4x.png and eyes_E2_head4x.png (the 4x head crops after the work), ${DD}/eyes_sheet_draft.jpg (T5 / E1 / E2 eyes side by side at 4x and at full-figure scale, labelled), ${DD}/BUILD_EYES.md (method, prompts, models, measurements, spend, flaws).
Look at the results closely and fix what's wrong before you return. ${SPEND} ${KEEP_OUT}
Return the measurements, the spend and known flaws.`, { label: 'build:eyes', phase: 'Build', effort: 'high' })

phase('Pick')
const PK = { type: 'object', properties: {
  pick: { type: 'string', enum: ['A', 'B'] },
  per_candidate: { type: 'string' },
  must_fix: { type: 'string', description: 'defects in your pick that must be fixed, or "none"' },
  spec_match: { type: 'string' } },
  required: ['pick', 'per_candidate', 'must_fix', 'spec_match'] }
const PICK = (k, extra = '') => `You check candidate images for FIDELITY and QUALITY only. Do not judge, estimate or mention apparent age at all.
${HIM}
The owner asked for these details from two references (described in ${DD}/SPEC.md; you may look at ${REF1} and ${REF2} to judge how close the detail quality is): skin, freckles (face and body) and some flush from ref1; body line work/definition and the abdomen's look and depth from ref2. (Eyes are judged separately; here they must be unchanged from T5.)
Candidates: ${DD}/cand_A.png and ${DD}/cand_B.png (crops sheets cand_A_crops.jpg, cand_B_crops.jpg; T5 is the before). Compare at full size, in crops.${extra}
Pick the better one on: (1) it is still clearly him (face, eyes unchanged, hair, piercings, outfit, flat chest, curvy 8-head figure); (2) the details match the references' quality and character (freckles natural, varied, not noise or dirt; flush soft and in the right places; skin rendering; body lines and abdomen depth like ref2, adapted to a man); (3) no artefacts (seams, halos, mismatched rendering between face and body, smudges, warped piercings, broken outline). List must-fix defects in your pick. Checker ${k}. ${KEEP_OUT} Write nothing.`
const EK = { type: 'object', properties: {
  E1: { type: 'string', description: 'quality and fidelity notes for E1' }, E2: { type: 'string', description: 'quality and fidelity notes for E2' },
  must_fix: { type: 'string', description: 'defects in E1 or E2 that must be fixed (say which), or "none"' } },
  required: ['E1', 'E2', 'must_fix'] }
const ECHECK = (k, extra = '') => `You check two eye variants for FIDELITY and QUALITY only. Do not judge, estimate or mention apparent age at all.
${HIM}
The owner asked for more detail in his eyes, more in line with who he is; spec ${DD}/EYES_SPEC.md (E1 = detail only; E2 = detail plus a small lid/liner change for his attitude). Files: ${DD}/eyes_E1.png, eyes_E2.png, their 4x head crops eyes_E1_head4x.png, eyes_E2_head4x.png, the draft sheet eyes_sheet_draft.jpg; T5 is the before.${extra}
Check each: still his eyes (size, spacing, iris size, gaze, red colour family, fringe and brow piercing unchanged; E2 only changes lids/liner and never makes the eyes bigger or rounder); the detail is real and well drawn (layered iris, limbal ring, fibres, pupil, catchlights consistent between both eyes and with the light; clean lash lines; no smudges, halos, mismatched eyes, seams at the mask edges); it fits the face's art style at full-figure scale. Measure eye openings and iris diameters yourself against T5. Checker ${k}. ${KEEP_OUT} Write nothing.`
const [picksRaw, echecks] = await Promise.all([
  parallel([1, 2].map(k => () => agent(PICK(k), { label: `pick:${k}`, phase: 'Pick', schema: PK, effort: 'high' }))),
  parallel([1].map(k => () => agent(ECHECK(k), { label: `eyes:check:${k}`, phase: 'Pick', schema: EK, effort: 'high' }))),
])
let picks = picksRaw.filter(Boolean)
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
Candidate ${chosen} of the skin/body detail pass (${DD}/cand_${chosen}.png; spec ${DD}/SPEC.md) was picked. Fix only these defects, keeping everything else (eyes stay T5 pixels): ${mustFix.join(' | ')}
Overwrite ${DD}/cand_${chosen}.png (metadata stripped) and its crops sheet; note the fix in ${DD}/BUILD_${chosen}.md. ${SPEND} ${KEEP_OUT}`, { label: `fix:${chosen}`, phase: 'Pick', effort: 'high' })
  recheck = await agent(PICK(4, ` A fix round just repaired cand_${chosen}.png for: ${mustFix.join(' | ')}. Check whether those are gone and nothing new broke; set pick to "${chosen}" and list remaining defects in must_fix.`), { label: 'pick:recheck', phase: 'Pick', schema: PK, effort: 'high' })
}
const eFix = echecks.filter(Boolean).map(e => e.must_fix).filter(m => m && !/^\s*none\.?\s*$/i.test(m))
let erecheck = null
if (eFix.length) {
  await agent(`${HIM}
The eye variants (${DD}/eyes_E1.png, eyes_E2.png; spec ${DD}/EYES_SPEC.md; method ${DD}/BUILD_EYES.md) need these defects fixed, keeping each variant's intent and every hard limit (size, spacing, iris size, gaze, red, everything outside the eye masks = T5): ${eFix.join(' | ')}
Overwrite the affected files (full images, 4x crops, draft sheet); add a "Fix round" section to BUILD_EYES.md. ${SPEND} ${KEEP_OUT}`, { label: 'fix:eyes', phase: 'Pick', effort: 'high' })
  erecheck = await agent(ECHECK(2, ` A fix round just repaired: ${eFix.join(' | ')}. Check those are gone and nothing new broke.`), { label: 'eyes:recheck', phase: 'Pick', schema: EK, effort: 'high' })
}

phase('Sheets')
const sheets = await agent(`Make the owner's sheets for the detail pass.
Inputs: the picked skin/body candidate ${DD}/cand_${chosen}.png; the eye variants ${DD}/eyes_E1.png and eyes_E2.png (only their eye regions differ from T5; masks/method in ${DD}/BUILD_EYES.md); before = ${T5}.
1. Compose ${DD}/T6_E1.png and ${DD}/T6_E2.png: the picked candidate with E1's / E2's eye regions composited in through the same feathered eye masks (the eye regions of cand_${chosen} are T5 pixels, so this is a clean swap; check the freckles/flush near the eyes join cleanly). Metadata stripped.
2. ${DD}/detail_before_after.jpg: Before (T5) and After (T6_E1) full figure side by side, and under them matching close-ups (face, shoulder and arm, abdomen), each before/after side by side. Large enough to see freckles. JPEG quality 92, at most 2400 px wide.
3. ${DD}/eyes_options.jpg: his eyes large (from the 4x crops): "Now", "E1 · more detail", "E2 · more detail + his look"; and below, the three faces at a normal face-portrait size.
4. ${DD}/RESULT.md: what was taken from each reference and how it was applied, the eye variants and what each changes, the checkers' notes, spend, and the canon text lines from SPEC.md and EYES_SPEC.md.
Look at every sheet yourself. Never include the references or ${NB}/user_front_clothed_51489.png in any sheet. ${KEEP_OUT}
Return the paths and a 6-line summary.`, { label: 'sheets', phase: 'Sheets', effort: 'medium' })

return { chosen, picks: picks.map(p => p && { pick: p.pick, must_fix: p.must_fix }), recheck: recheck && { must_fix: recheck.must_fix }, echecks, erecheck, sheets }
