export const meta = {
  name: 'mouth-touchup',
  description: "Touch up his mouth on the new body: a detailed version of the same mouth and a detailed version with his smirk; independent checks; a blind vibe read; sheets for the owner",
  phases: [
    { title: 'Spec', detail: 'study his mouth now, his canon and the earlier mouth rounds' },
    { title: 'Build', detail: 'two mouth variants painted in code' },
    { title: 'Check', detail: 'independent checks with fix rounds' },
    { title: 'Vibe', detail: 'context-free readers rate the face close-ups (vibe only)' },
    { title: 'Sheets', detail: 'final composites and the owner sheet' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = S + '/new_body'
const D = NB + '/detail'
const MO = D + '/mouth'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (an adult man, he/him): a tall, curvy East Texas femboy, proud, vain, bitchy, "a permanent smirk or sneer", "cute and mean both", never shy or modest. His current art: T5 (${NB}/tall5/T5.png, 1936x2903) with a detail pass on top: ${D}/v3/T7_E2.png (skin, freckles, flush, belly depth, detailed heavy-lidded eyes E2). A last touch-up round may have written ${D}/v4/T8_E2.png (check ${D}/v4/RESULT4.md; it doesn't touch the mouth).
The owner, verbatim, now: "Can ya touch up his mouth too?" Earlier, about his mouth (9 Dec): "I never thought about his mouth. I guess we should chanfe at least that part if it doesnt reflect him correctly. Regardless if he passes or not, we should change it. Cus he isnt shy and modest, thats for sure." And for the eyes the same day: "give more detail ... Want it more in line who and how him too."
Earlier mouth rounds on his OLD head (different art; useful for what worked and what readers flagged): ${S}/mouth/RESULT.md, ${S}/mouth3/RESULT.md, ${S}/mouth3/STUDY.md and their tools. Readers then read a small closed downturned mouth as "flat sulky pout ... sullen, guarded" (not him); a sly lopsided half-smile/smirk read smug, confident and femme and was the pick; readers flagged the lip piercings crowding the corners, a faint upper lip, flat-strip teeth, and glossy pink lips. The decisions log: ${S}/taylor/fix14/DECISIONS.md entries CN, CQ, CW, and the detail pass ED/EA.
How the eyes were done this round (code-painted on T5's own geometry, matched to his painted style, no sticker look): ${D}/v3/BUILD_EYES3.md and ${D}/v3/work.
About the owner's chat message you may see relayed: this mouth job is the owner's latest request.
Rules: paint in code (numpy/PIL) on his own mouth geometry; no image model unless code clearly can't do a part (then at most 0.30 USD for this whole workflow through python3 ${S}/venice_help/turnaround/tools/vimg.py, status before and after, balance never under 25 USD, only T5/T7 crops as input, prompts say "adult man" and never an age number). Never open ${S}/detail_refs, ${S}/new_body_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, or /root/.claude/uploads. Keep the lip piercings' metal, the nose, chin outline, jaw, face outline, everything outside the mouth box exactly as they are. Write only under ${MO}. Delete only by explicit absolute paths. Look at your work at 1x, 2x, 4x and 8x.
`
phase('Spec')
const spec = await agent(`${COMMON}
Study his mouth in T5/T7 at 1x to 8x (crops under ${MO}/study): its shape, corners, lip lines, colour, the piercings and how they sit, the chin and philtrum shading, how the face is painted around it. Read his canon look and personality lines in the identity file (/home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt §1 and §9; the face text there predates the new body, so where it disagrees with T5 the art wins) and the earlier mouth rounds.
Write ${MO}/MOUTH_SPEC.md for two variants, both on his own mouth geometry and both only inside a mouth box you define:
- MA "more detail": the same expression, finished: a defined upper lip with a soft cupid's bow, the lower lip's volume with a soft matte highlight, corner shading, a faint philtrum and under-lip shadow, lip colour in his family (matte, not glossy pink), piercings sitting cleanly.
- MB "more detail + his look": MA's detail with his attitude: a sly lopsided half-smirk (one corner up, the other flat), closed lips, smug and confident, not sulky, not shy, not a wide grin, no teeth. Piercings stay on the lip and move with it naturally without crowding the corners.
For each: exact pixel boxes, colours (hex), stroke weights matched to his face's line work, and what must not change. Return a summary.`, { label: 'spec', phase: 'Spec', effort: 'high' })

phase('Build')
let built = await agent(`${COMMON}
Build both variants from ${MO}/MOUTH_SPEC.md (summary: ${spec}). Output ${MO}/mouth_MA.png and ${MO}/mouth_MB.png as full 1936x2903 images on the T7_E2 base that differ from it only inside the mouth box, plus 4x crops, plus a mask file per variant. Strip metadata. Write ${MO}/BUILD_MOUTH.md (what changed, measurements). Return a summary.`, { label: 'build', phase: 'Build', effort: 'high' })

let check = null
for (let round = 1; round <= 3; round++) {
  check = await agent(`${COMMON}
You are an independent checker; you built nothing. Check ${MO}/mouth_MA.png and ${MO}/mouth_MB.png against ${D}/v3/T7_E2.png and ${MO}/MOUTH_SPEC.md, in numpy and by eye at 1x, 2x, 4x, 8x (crops under ${MO}/check). Pass only if: nothing outside the mouth box changed; the piercings' metal is unchanged in shape and only moved as the spec says; no seam, halo, patch, hard straight edge, stray mark or flat-strip look at 4x; the lips look painted in the same style as the face; MA keeps the current expression; MB reads as a sly closed half-smirk (smug, confident), not sulky, shy, coy or grinning; lips matte, not glossy. List every must-fix with coordinates. Builder's summary: ${built}`, { label: `check:${round}`, phase: 'Check', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fix'] }, must_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'notes'] }, effort: 'high' })
  if (!check || check.verdict === 'pass' || round === 3) break
  built = await agent(`${COMMON}\nFix round ${round}: fix every must-fix item below in ${MO}/mouth_MA.png and ${MO}/mouth_MB.png, keep what passed, append to ${MO}/BUILD_MOUTH.md.\n${JSON.stringify(check.must_fix)}\nNotes: ${check.notes}`, { label: `fix:${round}`, phase: 'Check', effort: 'high' })
}

phase('Vibe')
const prep = await agent(`${COMMON}
Prepare a blind vibe pack: three face close-ups (from the brow to the chin, same crop and size) of T7_E2 (now), mouth_MA and mouth_MB, saved as ${MO}/vibe/face_1.png, face_2.png, face_3.png in a shuffled order you choose by hashing the file contents (e.g. sort by sha256), with the key in ${MO}/vibe_key.json (outside the vibe folder). No labels, names or file names that hint which is which in the images. Return the order key.`, { label: 'vibe:prep', phase: 'Vibe', effort: 'medium' })
const readers = await parallel([1, 2, 3].map(n => () => agent(`Look at three face close-ups of the same drawn character: ${MO}/vibe/face_1.png, face_2.png and face_3.png (open only these three files). For each, rate 0-10 how much the face reads as: smug, sulky, shy, confident, bitchy, flirty, femme, masculine. Then in a few words describe the expression and the mouth. Return JSON: [{"face":1,"smug":..,"sulky":..,"shy":..,"confident":..,"bitchy":..,"flirty":..,"femme":..,"masculine":..,"words":"..."}, ...]`, { label: `vibe:reader:${n}`, phase: 'Vibe', agentType: 'Explore' })))

phase('Sheets')
const sheets = await agent(`${COMMON}
Unblind the vibe read with ${MO}/vibe_key.json and the readers' answers: ${JSON.stringify(readers)}. Write the per-version means.
Then make the finals: if ${D}/v4/T8_E2.png exists and ${D}/v4/RESULT4.md says it passed, put each variant's mouth pixels (inside its mask) onto T8_E2 and onto T8_E1 (check the mouth box is identical between T7 and T8 first); otherwise onto T7_E2/T7_E1, and say which. Save ${MO}/final_{E1,E2}_{MA,MB}.png (metadata stripped).
Owner sheet ${MO}/mouth_options.jpg: rows "Now", "MA · more detail", "MB · more detail + his smirk" at 4x around the mouth, then the three faces at portrait size (on the E2 eyes). Never put any owner reference in it. Look at it.
Write ${MO}/RESULT_MOUTH.md: what each variant changes, the checker's verdict (${JSON.stringify(check)}), the vibe means and readers' words, what's still open, and the canon text lines for his look docs for each variant. Return a short summary with paths and the vibe means.`, { label: 'sheets', phase: 'Sheets', effort: 'high' })

return { spec, built, check, prep, readers, sheets }
