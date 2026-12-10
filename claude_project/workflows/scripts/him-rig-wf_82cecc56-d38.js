export const meta = {
  name: 'him-rig',
  description: 'Build his 2D phone rig (expressions, eyes, mouths, body, regions) from the canon front, in scratch only',
  phases: [
    { title: 'Make', detail: 'body base + expression/eye/mouth variants in parallel' },
    { title: 'Build', detail: 'assemble rig.json, plates, irises, weights, previews' },
    { title: 'Review', detail: 'independent check against the canon and the app format' },
    { title: 'Repair', detail: 'fix what the review found, then re-check' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/rig_him'
const COMMON = `
CONTEXT. Taylor Rae Boyd is the user's original adult character: a 22-year-old femboy MAN (he/him), 5'2". We are building HIS 2D face/body rig for the user's phone app (a living companion). The phone app hides his body until a rig whose rig.json says "subject": "taylor-him" exists.

SOURCE OF TRUTH: ${S}/venice_help/him/him_front_Apose.png (the canon front, 1664x2496). Read ${S}/venice_help/him/HIM_DETAILS.md FIRST, all of it, and use its "Never drift" checklist: side placement (his right = image-left in a front view), the black jagged fringe over his RIGHT eye, crimson lock above his LEFT temple, plum-violet heavy-lidded eyes, 2 moles under his left eye, freckles, blush, every piercing (septum ring, 2 black snake-bite studs, black vertical barbell in his left brow, ear counts), closed pouting lips at rest. Superseded images (anything named superseded_* or in _superseded_*) and the old female rig art are NEVER inputs.

HARD RULES.
- Work ONLY inside ${OUT}/ (create it). /home/user/kyoko-agent/taylor/live is being edited by another job right now: you may READ its files (js/rig.js, js/body.js, js/main.js, rig/rig.json) to learn the format, but NEVER write, move or delete anything under /home/user/kyoko-agent/. Do not commit anything to git.
- Venice image calls ONLY through: python3 ${S}/venice_help/turnaround/tools/vimg.py edit --model M --prompt-file P --image IMG --out OUT.png [--extra '{"resolution":"2K"}'] (run "vimg.py status" for the balance). Auth is injected by the proxy: never add, read or print a key. The tool enforces a $5 balance floor; never work around it.
- If a model refuses (422 / content policy), do NOT reword the prompt to get past the filter. Either switch to another edit model, or stop that item and report it.
- He must read clearly as an adult man in every image. No child-like or chibi expressions, no exaggerated baby tears, no shrinking of the jaw. Expressions are a grown man's.
- Everything is clothed. No nudity of any kind in anything you make.
- Old rig pipeline for reference (it was for a different, older character design, so its colour thresholds are wrong for him): ${S}/taylor/face/build_rig.py, post_rig.py, register.py, register2.py, preview_rig.py, run_gen2.sh, and the old output format in /home/user/kyoko-agent/taylor/live/rig/rig.json. Copy and adapt into ${OUT}/tools/; never edit the originals.
- Write a NOTES.md in your own subfolder: what you did, every Venice call (model, cost, kept or not), and anything uncertain.`

const RESULT = {
  type: 'object',
  properties: {
    ok: { type: 'boolean' },
    summary: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
    calls_used: { type: 'number' },
    balance_after: { type: 'string' },
    problems: { type: 'array', items: { type: 'string' } },
  },
  required: ['ok', 'summary', 'files', 'calls_used', 'problems'],
}
const VERDICT = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    adult_reading: { type: 'string', enum: ['clearly adult', 'borderline', 'young'] },
    must_fix: { type: 'array', items: { type: 'string' } },
    nice_to_fix: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['pass', 'adult_reading', 'must_fix', 'nice_to_fix', 'summary'],
}

phase('Make')
const [bodyRes, exprRes] = await parallel([
  () => agent(`${COMMON}

YOUR JOB: the rig BODY base and touch regions. Output folder: ${OUT}/body/.

1. body.png: the canon front at full size, with ONE change, decided by the lead: the jeans fly is CLOSED for the phone avatar (zipped and buttoned, brass button on his right flap kept, no skin or hair showing in the V below the navel; the navel skull barbell stays). The open fly with pubic hair stays in the canon art itself; the always-on-screen phone avatar gets it closed. Everything outside the fly region must stay pixel-identical to the canon (composite only the edited region back, with a feathered mask).
   Method: first cover the open V locally (OpenCV/PIL) with denim matching the surrounding glossy near-black jeans, so no explicit content is ever sent anywhere. Then either finish it locally (seam line, zipper placket, subtle denim highlights) or send that already-covered image to seedream-v5-5-edit (2K) asking only to render a clean closed zipper fly in the same glossy black denim, and composite the result back. At most 3 Venice calls. Show your before/after crops in ${OUT}/body/review/.
2. regions.json: touch regions in body.png pixels, same schema and check order as the old rig.json "regions" (navel {x,y,r}, stomach, face, chest, arm {r, lines, hands}, hair, hairSides, hips, leg), measured on HIS body (A-pose arms ~30 deg, gloved hands, his hair silhouette). Draw them over a downscaled body as ${OUT}/body/review/regions_overlay.png and check every box sits on the right part.
3. masks: hair mask (white + black + crimson hair, his silhouette), skin mask, and the head/neck/chest column, saved as PNGs in ${OUT}/body/masks/ for the weights map later. Explain thresholds in NOTES.md.
Return the structured result.`, { label: 'make:body', phase: 'Make', schema: RESULT }),

  () => agent(`${COMMON}

YOUR JOB: the face variants. Output folder: ${OUT}/face/.

1. Cut a head crop from the canon (whole head with hair, roughly the top 600-700 px region around the face, square), record its origin in the canon in ${OUT}/face/crop.json, and upscale it if that helps the model (keep the scale factor in crop.json).
2. Generate edits of that head crop with seedream-v5-5-edit, each changing ONLY the expression and keeping hair, fringe, piercings, moles, freckles, blush, makeup, head angle, framing and lighting identical:
   - 12 expressions (eyes open): smile, grin, laugh, angry, annoyed, sad, shy, smug, surprised, think, worried, pout. (neutral = the canon itself, no call). His character: a mouthy, smug, sharp-tongued East Texas young man; smug is a lazy half-smirk, shy is looking aside with a small closed smile, not childish.
   - 11 closed-eye versions of: angry, annoyed, grin, pout, sad, shy, smile, smug, surprised, think, worried (same expression, eyes gently shut).
   - 3 eye states on the neutral face: half (heavy-lidded, half shut), wide, closed.
   - 6 mouth shapes on the neutral face for lip-sync: talk (slightly open), A (open "ah"), E (wide "ee"), F (lower lip under upper teeth), O (round), U (small round pucker).
   Budget: at most 48 Venice calls in total; one try per item first, retry only failures (identity drift, piercing lost, fringe on the wrong side, adult reading lost). Write each prompt to a file. Mention in every prompt that he is a 22-year-old adult man.
3. Register (align) every kept variant to the neutral crop (feature-based or ECC, like the old register.py) so the eyes, nose and mouth line up to within ~2 px, and save the aligned versions in ${OUT}/face/aligned/ with names x_<expr>.png, c_<expr>.png, e_<state>.png, v_<mouth>.png, plus picks.json mapping each slot to its file.
4. Contact sheet of all aligned variants next to the neutral: ${OUT}/face/contact.png. Look at it yourself and reject anything off-model.
Return the structured result (list anything that failed and was left empty).`, { label: 'make:face', phase: 'Make', schema: RESULT }),
])
log(`Make: body ok=${bodyRes && bodyRes.ok}, face ok=${exprRes && exprRes.ok}`)

phase('Build')
const build = await agent(`${COMMON}

YOUR JOB: assemble the rig. Inputs: ${OUT}/body/ (body.png, regions.json, masks) and ${OUT}/face/ (crop.json, aligned/, picks.json). Earlier step reports:
BODY: ${JSON.stringify(bodyRes)}
FACE: ${JSON.stringify(exprRes)}

1. Read /home/user/kyoko-agent/taylor/live/js/rig.js and js/body.js (read only) and the old rig/rig.json, and match EXACTLY the keys and semantics the app reads: image/size/head_origin/plate_box/mouth_box/iris/plates/eyes/mouths/closed/weights/body/regions, file names (plates/<name>.png, plates/<name>_open.png, plates/closed_<name>.png, plates/eye_*.png, plates/eye_region.png, mouths/<X>.png, iris_L.png, iris_R.png, hair_front.png, weights.png, body.jpg). Add "subject": "taylor-him" at top level.
2. Adapt build_rig.py and post_rig.py into ${OUT}/tools/build_rig_him.py and ${OUT}/tools/post_rig_him.py for HIS colours: plum-violet irises (detect them, remove them from plates by filling sclera, cut iris sprites), white/black/crimson hair (hair_front must include the black fringe over his right eye, so the eye under it is correctly covered), his skin. Plate box and mouth box from his face. Weights map: head, breathing chest, hair sway, face centre, same channel meaning as the old one.
3. Build into ${OUT}/rig/ (this folder must be drop-in ready to replace live/rig/). body.jpg quality ~90.
4. Previews: render every plate, every closed variant, every eye state and every mouth composited onto the body (python, like preview_rig.py) into ${OUT}/preview/contact_*.png, plus 6 gaze directions (irises moved) to check the iris sprites sit inside the eye openings and never over skin or hair. Then run a real load test: extract ${S}/phone_swap/live_backup_before_him.tgz into ${OUT}/apptest/ (scratch copy), replace its rig/ with yours, serve it with python -m http.server on a free port, open it with Playwright (chromium.launch()), and screenshot the body drawn with a few expressions if the app allows (console errors must be zero for rig loading). If the backup's app cannot be driven without its server/keys, say so and rely on the python previews.
5. Icons: from the neutral plate, make a head-and-shoulders icon at 512 and 192 px into ${OUT}/icons/ (icon-512.png, icon-192.png).
Return the structured result.`, { label: 'build', phase: 'Build', schema: RESULT })

phase('Review')
const reviewPrompt = (extra) => `${COMMON}

YOUR JOB: independent review of the rig in ${OUT}/rig/ and its previews in ${OUT}/preview/ (and ${OUT}/apptest/ screenshots if any). Do not trust the builders' notes; look at the images yourself, zoomed. Make NO Venice calls and change NO files except writing ${OUT}/REVIEW.md (append a new section each time).
Check:
- Identity on every plate vs the canon: fringe side, crimson lock, moles, freckles, every piercing present and on the right side, eye colour, brows, blush.
- Adult reading of every expression (a grown 22-year-old man). Flag any plate that reads young or childish.
- Registration: does any plate jump (eyes, mouth, jaw edge) when swapped against neutral? Seams around the plate edge?
- Irises: inside the eye openings in every gaze direction, hidden correctly under the fringe on his right eye, correct colour.
- Mouth sprites: blend in, right shapes for lip-sync.
- Body: fly closed cleanly, no leftover skin/hair in the V, the rest pixel-identical to the canon; touch regions on the right body parts.
- Format: rig.json has "subject": "taylor-him" and every file it names exists; keys match what live/js/rig.js and js/body.js read.
${extra}
Return the verdict. must_fix only for things that would look wrong on the phone or break loading.`
let review = await agent(reviewPrompt(''), { label: 'review', phase: 'Review', schema: VERDICT })

phase('Repair')
let repair = null, review2 = null
if (review && (!review.pass || review.must_fix.length)) {
  repair = await agent(`${COMMON}

YOUR JOB: fix the review's must_fix items in the rig. Build report: ${JSON.stringify(build)}
REVIEW: ${JSON.stringify(review)}
Use the tools in ${OUT}/tools/ (edit them, re-run them); regenerate a variant with Venice only when nothing else works (at most 12 calls). Rebuild ${OUT}/rig/ and the previews, update NOTES.md in ${OUT}/repair/. Return the structured result.`, { label: 'repair', phase: 'Repair', schema: RESULT })
  review2 = await agent(reviewPrompt(`This is the RE-CHECK after a repair. Earlier review: ${JSON.stringify(review)}. Repair report: ${JSON.stringify(repair)}`), { label: 're-review', phase: 'Repair', schema: VERDICT })
}
return { bodyRes, exprRes, build, review, repair, review2 }