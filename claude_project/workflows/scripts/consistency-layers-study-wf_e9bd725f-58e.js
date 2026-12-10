export const meta = {
  name: 'consistency-layers-study',
  description: 'Audit past look drift, prototype 2D layers vs 3D anchor proxy vs model-side locking, judge on evidence, recommend; prototype the shirt nipple/barbell impression',
  phases: [
    { title: 'Audit', detail: 'what drifted, where, why' },
    { title: 'Prototype', detail: 'three routes, small real tests' },
    { title: 'Judge', detail: 'evidence lens + practicality lens' },
    { title: 'Write', detail: 'recommendation, user note, impression spec' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/layers'

const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy man (he/him), 5'2", cel-shaded anime style. Canon look: ${S}/venice_help/him/HIM_DETAILS.md (read it; very detailed, pixel coordinates on the 1:1 front). Decision log: ${S}/taylor/fix14/DECISIONS.md (read the history; esp. sections about drift, vampire bites, side views, fangs, proportions, head re-render in nudes, face v2, sections AK-AS).
Images (READ-ONLY):
- old clothed turnaround: ${S}/venice_help/turnaround/final/clothed_front.png, clothed_hisleft.png, clothed_hisright.png, clothed_back.png
- new face front (locked v2): ${S}/venice_help/turnaround/v2/final/clothed_front_v2.png (+ face_before_after.png)
- 2D phone rig plates: ${S}/rig_him/ (body/, face/, rig/, REVIEW.md)
- piercing detail prototype in progress: ${S}/venice_help/piercing_detail/ (PIERCING_STYLE.md etc.)
Look at images via downscaled crops you make with PIL/cv2 (python3; cv2 5.1, numpy, PIL available; no torch). Keep crops small to save context.

THE USER'S MESSAGE you are serving (verbatim): "Keep in mind with his nipples piercings, if he is wearing a shirt or some kind of top, they wont be visible. Depending on the thickness of the material and how tight the top is on him and you might be able to see a tent, an subtle outline of em (same as with his nipples, the have an impression on the top where they are at). Not sure if it would help but you can build his body, accessories and clothing as seperate layers. Everything as seperate layers might help with the inconsistency problem. Give me other ideas of they are better."
Canon facts: his nipple piercings are small horizontal silver barbells (canon in his own words; hidden in clothed art). His top is a black cropped tee in thin matte cotton jersey with a grey-violet "ERASE" print across the chest (see HIM_DETAILS Shirt). Decision AS: clothed art shows only a soft small point impression per nipple with a faint short horizontal ridge from the barbell, drawn as a soft fold/sheen catch on the black fabric: no metal colour, no glint, no hard outline; the print bends very slightly over it.

HARD RULES.
- Write ONLY under ${OUT}/ (your own subfolder named below). Every other path is READ-ONLY: never modify anything in ${S}/venice_help/ (other jobs are writing there right now), ${S}/rig_him, ${S}/taylor, ${S}/freewill, ${S}/hands, ${S}/archive912, ${S}/voice11, ${S}/phone_swap, /home/user/kyoko-agent/taylor/live.
- Do NOT touch any Runpod pod or the Runpod API (a voice job is using the pod). No GPU work.
- Venice (only if your stage allows spend): python3 ${S}/venice_help/turnaround/tools/vimg.py status | edit --model M --prompt-file P --image IMG --out OUT [--extra '{"resolution":"2K"}'] --note "...". Run status before every call; stop if last_balance < 25 (other running jobs need the rest). Models: seedream-v5-5-edit (clothed edits, short prompts, tends to add fangs), qwen-edit-uncensored (re-renders the head). Never reword a prompt to get past a content filter; switch model or drop the test.
- No nude images are generated or edited in this study. He must always read clearly as a 22-year-old adult man. Nothing sexual involving minors, ever.
- Never read, print or store API keys. No model identifiers (model names/IDs of AI systems) in any file meant for the user (FOR_THE_USER.md, RECOMMENDATION.md); internal notes may name the Venice tool models.
- Prototypes are clearly labelled NOT CANON.
- Be honest: report what failed or did not work. Do not claim a fix you did not measure.
`

const PROTO_SCHEMA = {
  type: 'object',
  properties: {
    approach: { type: 'string' },
    summary: { type: 'string' },
    evidence_files: { type: 'array', items: { type: 'string' } },
    drift_fixed: { type: 'array', items: { type: 'string' } },
    drift_not_fixed: { type: 'array', items: { type: 'string' } },
    limits: { type: 'array', items: { type: 'string' } },
    venice_spend_usd: { type: 'number' },
    effort_to_adopt: { type: 'string' },
    verdict: { type: 'string' },
  },
  required: ['approach', 'summary', 'evidence_files', 'drift_fixed', 'drift_not_fixed', 'limits', 'venice_spend_usd', 'effort_to_adopt', 'verdict'],
}

const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    lens: { type: 'string' },
    ranking: { type: 'array', items: { type: 'object', properties: { approach: { type: 'string' }, score_0_10: { type: 'number' }, reasons: { type: 'string' } }, required: ['approach', 'score_0_10', 'reasons'] } },
    refuted_claims: { type: 'array', items: { type: 'string' } },
    confirmed_claims: { type: 'array', items: { type: 'string' } },
    recommended_plan: { type: 'string' },
  },
  required: ['lens', 'ranking', 'refuted_claims', 'confirmed_claims', 'recommended_plan'],
}

phase('Audit')
const audit = await agent(`${CTX}
YOUR JOB: DRIFT AUDIT. Folder: ${OUT}/audit/.
Build an evidence-based list of every look inconsistency this project has hit across views and images (turnaround views, v2 front, rig plates, earlier rounds in DECISIONS): e.g. lip piercing changing between views (now vampire bites), fangs added by the editor, missing/moved studs on side views, proportions, hips/butt shape, hair panel shape, choker, gloves, print, head re-render in nude edits, eye/face changes, nails, moles/freckles.
For each: where it showed up, how it was caught, how it was fixed (PIL patch, re-edit, composite), what root cause in the pipeline let it happen (image models redraw the whole picture each edit; no shared geometry between views; accessories are tiny so models drop or move them; etc.).
Also check the CURRENT state yourself: measure the vampire bites / septum / brow barbell / ear hoops / choker / navel skull across the four old clothed views and the v2 front, and list any remaining mismatch with coordinates and crops.
Write ${OUT}/audit/DRIFT_AUDIT.md (table: item | views | symptom | root cause | fix used | recurred?) plus crops in ${OUT}/audit/crops/. Return a compact plain-text summary (max 40 lines) of the top drift classes ranked by how often they recurred and how much rework they caused.`, { label: 'drift-audit', phase: 'Audit' })

const auditNote = `\nDRIFT AUDIT SUMMARY (from ${OUT}/audit/DRIFT_AUDIT.md, read it too):\n${audit || '(audit failed; read DECISIONS.md yourself)'}\n`

phase('Prototype')
const PROTOS = [
  { key: 'A_layers2d', prompt: `YOUR JOB: ROUTE A, THE USER'S IDEA: SEPARATE 2D LAYERS. Folder: ${OUT}/A_layers2d/. Venice spend allowed: up to $2.00 total in this stage.
Prototype on the v2 clothed front (copy it into your folder first):
1. Split it into layers as RGBA PNGs with clean edges: body/skin, hair (back + front fringe), face features, clothing (tee, jeans), accessories (choker, gloves, boots, each piercing as its own small sprite, nails). Use colour/edge segmentation + the HIM_DETAILS coordinates; hand-fix masks with code where needed. Recomposite and prove it matches the original (pixel diff stats + image).
2. Build an ACCESSORY KIT: each piercing/choker as a sprite with an anchor point defined relative to face/body landmarks (not absolute pixels), plus how it would be placed on the three-quarter, profile and back views (write the anchor table; demonstrate stamping the vampire-bite sprites onto one side view COPY using the landmarks, and show before/after).
3. SHIRT IMPRESSION LAYER (the user's main point): make a separate soft 'fabric relief' layer for the tee: two small nipple point impressions at the anatomically right spot under the tee (estimate from chest shape and print placement; explain how), each with a faint short horizontal barbell ridge, rendered only as soft sheen/fold shading on black jersey, plus the print bending very slightly. Make 3 strengths (barely there / subtle / visible-tight-top) as overlays on a copy of the v2 front, and full-size + zoomed crops. Optionally make ONE comparison by a Venice clothed edit (seedream-v5-5-edit, short plain prompt describing the faint outline through thin black cotton, no metal visible) to compare against the layer method; report which reads better and why.
4. Say plainly what layers do NOT solve: generating a new view or pose still needs a model or an artist, the body under the clothes must exist as its own layer (the nude base from the running nude job), clothing must follow the body when pose changes, etc. Propose how the nude base + clothing layers + accessory kit would make clothed and nude match exactly.
Deliverables: ${OUT}/A_layers2d/REPORT.md, layers/, kit/, impression/ (with a contact sheet impression/SHEET.jpg), recomposite proof.` },
  { key: 'B_proxy3d', prompt: `YOUR JOB: ROUTE B, A 3D PROXY FOR ANCHORING (no GPU, no Venice spend). Folder: ${OUT}/B_proxy3d/.
Idea: build a rough 3D stand-in of his body from the four turnaround silhouettes (front, his-left, his-right, back) by silhouette carving (visual hull) on a voxel grid with numpy (pip install into a venv under your folder if you need trimesh/scikit-image for marching cubes; package registries are reachable). Scale it to his canon proportions.
Then: place 3D anchor points for every small item (each vampire-bite stud, septum, brow barbell, ear hoops/studs, navel skull, choker band, nipple positions, glove/boot edges) by picking them on the front view and lifting them onto the hull surface; project them into the three-quarter/profile/back views and compare with where the current images actually draw them (pixel error table). Show overlays on COPIES of the views.
Also test: can the proxy give the right shirt-impression spot for the nipples in every view (front + both sides), so the impression and the nude barbells always land in the same place?
Report honestly how accurate the hull is (orthographic assumption vs the drawings' perspective, pose differences between views, hair volume), what it fixes (placement of small items, proportions checks, new camera angles as a guide) and what it can't (art style, drawing new views by itself). Estimate the effort to adopt it in the pipeline and in the phone rig.
Deliverables: ${OUT}/B_proxy3d/REPORT.md, the hull (mesh or voxel npz), anchors.json, overlays/, error table.` },
  { key: 'C_modelside', prompt: `YOUR JOB: ROUTE C, MODEL-SIDE LOCKING (no pod use). Folder: ${OUT}/C_modelside/. Venice spend allowed: up to $2.00 total.
Investigate and test the ways to make the image models themselves keep him consistent:
1. Multi-reference editing: check whether the Venice edit endpoint / the edit models we use accept more than one input image (read ${S}/venice_help/turnaround/tools/vimg.py; check Venice's public API docs on the web). If yes, run one small test: make a side-view fix of the vampire bites or the face using the front v2 + a side view as references vs a single reference, and measure drift on the small items (crop and compare). If not supported, say so and test instead a 'reference sheet' input (front + accessory close-up tiled into one image) vs a plain input.
2. A character LoRA trained on his canon images on our own GPU pod later (do not use the pod now): what model family would suit cel-shaded anime with explicit adult capability, how many images we already have, captioning, expected cost/time on the pod, how it pairs with pose/depth control for new views; whether Venice can use a custom LoRA (check docs) or it would have to run on the pod.
3. Fixed-seed / prompt-only locking and why it was not enough so far (use the audit).
Report what you measured, with crops, and the honest verdict: does model-side locking alone fix the tiny accessories and piercings? (Expectation from the audit: models drop or move tiny items; verify rather than assume.)
Deliverables: ${OUT}/C_modelside/REPORT.md, tests/ with inputs, outputs, crops, a short cost table.` },
]

const protos = await parallel(PROTOS.map(p => () =>
  agent(`${CTX}${auditNote}\n${p.prompt}\nReturn the structured result; evidence_files must be absolute paths that exist.`, { label: 'proto:' + p.key, phase: 'Prototype', schema: PROTO_SCHEMA })
))
const protoOk = protos.filter(Boolean)
if (protoOk.length < PROTOS.length) log(`${PROTOS.length - protoOk.length} prototype stage(s) failed; judging the rest`)

const protoText = JSON.stringify(protoOk, null, 1)

phase('Judge')
const LENSES = [
  { key: 'evidence', text: `LENS: EVIDENCE AND QUALITY. Open the evidence files and images yourself. Try to REFUTE each route's claims (did the recomposite really match? did the stamped sprite really land right on the side view? is the hull error table honest? did the multi-reference test really reduce drift?). Score each route on how much measured drift it removes, how good the result looks in his art style, and whether the shirt impression reads as the user described (subtle outline/tent, no visible metal). Default to refuted if a claim has no evidence.` },
  { key: 'practical', text: `LENS: PRACTICALITY. Score each route on: cost (Venice money, pod hours), effort to adopt, fit with what already exists (the 2D phone rig in ${S}/rig_him is already plate-based; the nude job uses an editor that re-renders the head so heads are composited back; the piercing full pass is next), robustness for FUTURE work (new outfits, new poses, new views, the option packs of new clothes), and how well the clothed and nude versions would match. Check claims against the files; refute anything unsupported.` },
]
const judges = await parallel(LENSES.map(l => () =>
  agent(`${CTX}${auditNote}\nPROTOTYPE RESULTS (structured):\n${protoText}\n\n${l.text}\nAlso propose the best combined plan (hybrids allowed) in recommended_plan, concrete and ordered. Write your notes to ${OUT}/judge_${l.key}.md.`, { label: 'judge:' + l.key, phase: 'Judge', schema: JUDGE_SCHEMA })
))
const judgeText = JSON.stringify(judges.filter(Boolean), null, 1)

phase('Write')
const final = await agent(`${CTX}${auditNote}\nPROTOTYPE RESULTS:\n${protoText}\n\nJUDGES:\n${judgeText}\n
YOUR JOB: WRITE-UP. Folder: ${OUT}/.
1. ${OUT}/RECOMMENDATION.md: the chosen approach (likely a hybrid; decide on the evidence, not on the user's suggestion alone, but credit what works in it), ordered adoption steps, what it changes in the current pipeline (turnaround, nude set, piercing full pass, phone rig), costs, risks, and what stays unsolved. Include the refuted claims.
2. ${OUT}/IMPRESSION_SPEC.md: the exact spec lines for the clothed nipple/barbell impression (placement per view, strength for his thin black tee, how it is drawn, what must never appear), ready to merge into HIM_DETAILS and the piercing full pass. Pick the impression strength that best matches the user's words and the evidence; name the chosen file.
3. ${OUT}/FOR_THE_USER.md: short, plain, friendly, no jargon, no model names: is the layers idea good (be straight), what we tested, what worked and what didn't, the other ideas and whether they're better, what we'll do next, and one or two questions only if truly needed. Under 45 lines.
4. ${OUT}/SHEET_for_user.jpg: one contact sheet (under 5 MB) showing the key visual evidence: the layer split, stamped accessory before/after, the 3D anchor overlay, and the impression strengths with the chosen one marked.
Check that every file you reference exists. Return a plain-text summary (max 30 lines): the recommendation, the chosen impression file, the spend, and any failures.`, { label: 'write-up', phase: 'Write' })

return { audit, protos: protoOk.map(p => ({ approach: p.approach, verdict: p.verdict, spend: p.venice_spend_usd })), judges: judges.filter(Boolean).map(j => ({ lens: j.lens, ranking: j.ranking, plan: j.recommended_plan })), final }
