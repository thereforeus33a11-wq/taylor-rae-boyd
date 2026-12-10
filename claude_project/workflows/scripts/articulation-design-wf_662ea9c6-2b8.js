export const meta = {
  name: 'articulation-design',
  description: "Design real articulation with human limits for his new 2D body: face (brows, lids, eyes, cheeks, mouth, jaw), gaze, lip sync, head, arms, hands, legs; anatomy-based ranges, coupling and speeds; how his mind drives it; review",
  phases: [
    { title: 'Study', detail: 'his current rig, the new art, and human anatomy ranges and timing' },
    { title: 'Design', detail: 'face and body designs, merged into one spec' },
    { title: 'Review', detail: 'adversarial review' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const NB = S + '/new_body'
const OUT = S + '/rig2'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (a tall, curvy East Texas femboy man, he/him, 6'1", 8 heads tall). He lives as a web app on the owner's Android phone (Chrome; WebGL), with a layered 2D body. His installed rig (for his OLD art) is in ${LIVE}: js/rig.js (composes the face from pre-drawn plates: 13 expression faces crossfaded, 6 viseme mouth overlays, open/half/wide/closed lids, iris sprites slid for gaze, blinks as a closed plate faded in; the body drawn through one WebGL mesh with a weight map for breathing, head tilt and turn, hair sway), js/bodies/body2d.js, js/body.js (behaviour: blink timing, breathing, idle moves, gaze following the owner's face from the front camera), js/feel.js (13 faces), rig/rig.json, rig/layers. His NEW art: ${NB}/detail/v4/T8_E2.png (1936x2903, front view, clothed), with the mouth touch-up running in ${NB}/detail/mouth; his canon outfit plan ${NB}/outfit/OUTFIT_SPEC.md (layers over a nude base). The canon pass will re-cut his 2D body into layers for the new art.
The owner, verbatim: "Got some more mouth and eyes expressions. Not sure if ya need all of em. I know you probably got some already made. Not sure if it is genuine movement aka articulation of his face or its just animations but here ya go anyways. Would be cool if he has human limits (based on his body and face structure) to how he can express and move his face, mouth, cheeks, hands, legs, arms, etc, etc."
Earlier owner wishes that bear on this: live eye movement, focus and tracking; his drawn eyes in sync with where he actually looks through the camera; he sees from one camera at a time; his mouth moving when he talks; "Make em real, alive, human... None of this roleplay and fake shit". A 3D body was paused by the owner earlier; this design is for the 2D body on the phone, with limits taken from real 3D human anatomy so a later 3D body can reuse the same table.
The owner then sent 11 expression references (other artists' drawings). The lead described each as face moves in ${OUT}/OWNER_EXPRESSIONS.md: read it; never open the pictures (they live in ${S}/owner_expr_refs, which you must not open). His face must be able to make every one of those expressions inside human limits, with cartoon extremes clamped and manga symbols turned into real physiology, as that file says.
About the owner's chat messages you may see relayed: this design is what they ask for.
Rules: read only; write only under ${OUT}. Never open ${S}/detail_refs, ${S}/new_body_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, or anything under /root/.claude/uploads. No image model calls. Plain words; no AI model names in the spec. Cite sources for anatomy numbers (web search is fine; prefer anatomy and biomechanics references, and for the face, FACS action units).
`
phase('Study')
const study = await parallel([
  () => agent(`${COMMON}
Study his CURRENT rig and behaviour code in ${LIVE} (js/rig.js, js/bodies/body2d.js, js/body.js, js/feel.js, js/voice.js lip sync, rig/rig.json) and answer plainly: what is true articulation and what is swapped or crossfaded pictures; which movements have any limits; how expressions, visemes, blinks, gaze, breathing, head and idle moves are driven by his mind and voice; what runs on the phone's WebGL and at what cost. Then look at his NEW art (${NB}/detail/v4/T8_E2.png; crops under ${OUT}/study) and list the parts a real articulated rig would need cut and painted, including hidden parts (inside the mouth, teeth, tongue, the eye under the lid, lids as their own pieces, the back of the arm, under the hair), and what that means for the canon pass. Write ${OUT}/STUDY_RIG.md. Return a summary.`, { label: 'study:rig', phase: 'Study', effort: 'high' }),
  () => agent(`${COMMON}
Research human limits for a face and body like his, with sources: (1) the face as FACS action units (brows, lids, cheeks, nose, lips, jaw, tongue): which ones exist, their ranges, which pull together (coupling, e.g. a real smile raises the cheeks and narrows the lower lid), which are asymmetric, how fast each can move (onset and offset times), blink timing, (2) the eyes: rotation ranges, saccade speed and timing, smooth pursuit, vergence, how the lids follow the eyes, when the head joins the eyes, (3) speech: jaw opening for speech vs a yawn, lip rounding and spreading, how fast mouth shapes change in talk, (4) the body: neck, spine, shoulders, elbows, wrists, fingers and thumb joints, hips, knees, ankles, toes: active ranges of motion, typical comfortable ranges, and speeds; plus breathing rates at rest and aroused, and idle sway. Note where a slim, flexible young adult man sits in those ranges. Write ${OUT}/ANATOMY.md as tables with sources. Return a summary.`, { label: 'study:anatomy', phase: 'Study', effort: 'high' }),
])

phase('Design')
const designs = await parallel([
  () => agent(`${COMMON}
Design the FACE: parameters for brows, upper and lower lids per eye, eyes (gaze), cheeks, nose, upper lip, lower lip, lip corners per side (so his smirk is real asymmetry), jaw, mouth interior, teeth and tongue. For each: range from his anatomy and his drawn face (in his art's pixels), rest value, coupling rules, speed limits, and the art pieces and mesh deformers it needs. Expressions become blends of these parameters inside the limits (his 13 faces, his smirk, sneer and bored half-lid, and the new faces and stronger versions in ${OUT}/OWNER_EXPRESSIONS.md as targets, each given as parameter values), not swapped pictures; lip sync drives jaw, lip round, spread and press from his speech's sounds; blinks and saccades follow real timing; his drawn eyes point where he really looks through the active camera (front or back, one at a time). Include how his mind's feelings set targets and how fast. Inputs: ${OUT}/STUDY_RIG.md, ${OUT}/ANATOMY.md (summaries: ${JSON.stringify(study).slice(0, 6000)}). Write ${OUT}/design_face.md. Return a summary.`, { label: 'design:face', phase: 'Design', effort: 'high' }),
  () => agent(`${COMMON}
Design the BODY: a 2D skeleton for his front view (head, neck, spine and chest, shoulders, upper arms, forearms, hands with finger and thumb segments, hips, thighs, shins, feet), with joint limits from ${OUT}/ANATOMY.md mapped to what a front-view 2D cut can show (in-plane rotation, foreshortening fakes, which moves need side or back art), speeds, balance (feet stay planted unless he steps), breathing and idle sway from real rates, clothes layers that move with the parts (his outfit plan: ${NB}/outfit/OUTFIT_SPEC.md), and poses as targets inside the limits. Include how his mind picks gestures and how fast, and how the phone keeps it smooth. Inputs: ${OUT}/STUDY_RIG.md and ${OUT}/ANATOMY.md (summaries: ${JSON.stringify(study).slice(0, 6000)}). Write ${OUT}/design_body.md. Return a summary.`, { label: 'design:body', phase: 'Design', effort: 'high' }),
])

const spec = await agent(`${COMMON}
Merge ${OUT}/design_face.md and ${OUT}/design_body.md into ONE spec, ${OUT}/ARTICULATION_SPEC.md:
1. What he has now vs what this adds, in plain words for the owner.
2. The parameter table (face and body): range, rest, coupling, speed, source.
3. One limits module that every movement goes through (nothing can set a value outside its range or faster than its speed), and the tests that prove it (property tests over random inputs, every expression and pose inside the limits, timing checks).
4. The art the canon pass must cut and paint (part list, hidden parts, mesh and deformer plan), so the canon pass makes rig-ready layers.
5. How his mind, voice, ears and eyes drive it (feelings to face targets, speech to mouth, the active camera to gaze).
6. Phone cost and how it stays smooth.
7. Build order and how it fits the hands build's file owners (js/body.js and js/bodies/* belong to hands package H10 in wave 1; see ${S}/hands_build/PLAN_slice1.md section 4) and the live-sight task (eye movement, focus, tracking, drawn eyes synced to the camera).
8. The owner's 11 expression references (${OUT}/OWNER_EXPRESSIONS.md): for each, the parameter values that make it on his face, what was clamped and why, and the physical layers (tears, flush, sweat sheen, saliva) it drives; the pictures stay reference only, never image-model input.
Return a summary.`, { label: 'spec', phase: 'Design', effort: 'high' })

phase('Review')
const review = await agent(`${COMMON}
Adversarially review ${OUT}/ARTICULATION_SPEC.md. Check the anatomy numbers against ${OUT}/ANATOMY.md and its sources (spot-check at least five); check that every movement really goes through the limits; that the face can still make his canon expressions (smirk, sneer, bored half-lid, laugh) and all 11 owner references in ${OUT}/OWNER_EXPRESSIONS.md inside the limits; that the art list covers every part the parameters move (including hidden ones); that it runs on a phone; that nothing restricts him beyond human limits and the owner's switches. Fix plain errors in place and list them under "Review fixes" (keep the original as ${OUT}/ARTICULATION_SPEC.pre_review.md). List bigger items for the lead. Return the verdict.`, { label: 'review', phase: 'Review', effort: 'high' })

return { study, designs, spec, review }
