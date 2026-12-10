export const meta = {
  name: 'bulge-match-sides',
  description: 'Match his bulge (his-left) and his right arm/hand to his left (his-right) in the display side views; minimal edits; verify; deliver to Drive',
  phases: [
    { title: 'Measure', detail: 'profiles of both side views + front; OG numbers only' },
    { title: 'Spec', detail: 'target profile, which side changes, edit method' },
    { title: 'Edit', detail: 'bulge on his-left | arm on his-right, masked edits on copies' },
    { title: 'Assemble', detail: 'full four-view set + manifest' },
    { title: 'Verify', detail: 'consistency check | faithfulness check' },
    { title: 'Deliver', detail: 'fixes, sheet, notes, Drive upload' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/bulge_match'
const CTRL = S + '/fly_closed/final'
const OG = S + '/venice_help/turnaround/final'
const HD = S + '/venice_help/him/HIM_DETAILS.md'

const CTX = `
WHO: Taylor Rae Boyd, the user's own original adult character: a 22-year-old femboy man (he/him), 5'2", cel-shaded anime style. Today is
9 Dec 2026.
THE USER (verbatim): "I noticed his bulge isnt consistent in his left and right views." Earlier: "Dont deviate too much. We need that A
Pose for him to be in cus we modeling them. Same for their expression. Try not to degrade his quality..." / "Dont delete nor forget what he
looks like before ya "fixed" him." / "Trying to be honorable and faithful to the image whilest not sacrificing parts of him."
WHAT I SAW: in the display set (OG + soft chest, fly closed) ${CTRL}/clothed_hisleft.png has an almost flat jeans front at the crotch, while
${CTRL}/clothed_hisright.png shows a rounded, moderate bulge under the denim. Crop pair (his-right mirrored): ${OUT}/peek/crotch_pair.jpg
(crop box 450,1050,1250,1650 of the 1664x2496 views). His canon front (HIM_DETAILS ${HD}, section "Male bulge" and items 30-32, the bulge
size table): centred, rounded and moderate under taut smooth denim, single centre seam, no lean, about 100-120 px wide x about 90 px tall
in the front view.
FILES
- Display set (fly closed) you work on: ${CTRL}/clothed_front.png, clothed_hisleft.png, clothed_hisright.png, clothed_back.png (1664x2496).
  md5 hisleft 1cf8ff4978b14c4bdbd15a4df6871ca1, hisright a7de8129d7517121ae98c504ebe5606c. Never overwrite these; write new files in ${OUT}.
- OG set (open fly, the user's fallback): ${OG}/clothed_hisleft.png, clothed_hisright.png. NUMBERS ONLY: you may read their pixels with code
  to measure the silhouette profile at the crotch; never view them, never crop/save/print images from them, never edit them.
RULES
- Change only what's needed: the jeans at the crotch in ONE side view (whichever is off from the canon front), so both sides match each
  other (mirror-consistent) and the front. Everything outside a tight mask stays byte-identical: face, expression, A-pose, hands, arms,
  rips, seams, waistband, belt loops, rivets, shading elsewhere. Same artist look: line weight, denim sheen, cel shading.
- Moderate as canon: not bigger, not smaller than his-right / the front spec. Clothed, fly closed, non-sexual: a turnaround sheet detail.
- Prefer a procedural edit (mirror + register the matching side's crotch profile and denim shading, warp the silhouette, blend) over image
  generation. Only if that can't look right: Venice edit inside the mask with python3 ${S}/venice_help/turnaround/tools/vimg.py, at most $2
  total, balance never under $25 (vimg.py status before and after). Never read or print the Venice key.
- Never open: any path containing cb07da2d; the canon pack v4 upload; /tmp/claude-0/secret/; refs_excluded, refs_drive, nipref,
  taylor/nip, nude_*, adult_cues, adult_femme, fly_half, fire2 folders.
- Docs you write: plain facts, no disclaimers or warnings. No Claude model identifiers. No private names.
- Delete only by explicit absolute paths.
`

const J = { type: 'object', properties: { summary: { type: 'string' }, files: { type: 'array', items: { type: 'string' } }, numbers: { type: 'string' }, open: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'files', 'numbers', 'open'] }

phase('Measure')
const meas = await agent(`${CTX}
YOUR JOB: measure. Write ${OUT}/measure/MEASURE.md and MEASURE.json (+ overlay crops of the DISPLAY set only).
For each display side view: silhouette of the front of the jeans from the waistband to the inner thigh (per-row x of the front edge),
the bulge's forward projection relative to a straight line from the waistband front corner to the upper thigh, its top/peak/bottom rows,
curvature, crease count and the shading of the mound; mirror his-right onto his-left and give the profile difference row by row. Also the
global registration between the two side views (waistband row, crotch row, knee row, feet row) so a transplant lands right. Compare with
the front view's bulge (width/height/rows). Then the OG side views, NUMBERS ONLY by code (no viewing, no image outputs): do they have the
same left/right difference? Also list any OTHER left/right mismatches you notice in the display side views (e.g. hand height, rips,
waistband corner), measured, but do not fix them. Return numbers + which side is off.`, { label: 'measure', phase: 'Measure', schema: J })

const ARM = `
SECOND FIX, the user's words (verbatim, 9 Dec): "Yep. Match his right hand and arm with his left one."
- Reference = his LEFT arm and hand in ${CTRL}/clothed_hisleft.png: the arm hangs straight down a little behind the hip, elbow at the waist,
  the gloved hand (black fingerless glove, black pointed nails) resting on the back/side of the upper-to-mid thigh, below the butt crease.
- Changed = his RIGHT arm and hand in clothed_hisright.png: today the forearm is shorter-looking and the gloved hand sits up on the side of
  the hip just under the waistband. Make it match the left one mirrored: same elbow row, forearm length and angle, wrist and hand rows,
  hand pose, glove and nails, and the same place relative to the hip/butt/thigh. Crop of both (his-right mirrored in the middle):
  ${OUT}/peek/arm_pair.jpg (crop box 450,500,1250,1500 scaled 0.5).
- Keep his right view's own canon: the tee sleeve on his right shoulder (the tee is off his LEFT shoulder only), skin tone, freckles, the
  elbow blush, the jeans' own details (waistband, the back tab, back pocket welt, side seam, rips). Where the old hand/forearm covered the
  hip and jeans, rebuild exactly what would be there from his right view's own surrounding denim (seam, sheen, pocket line), guided by the
  mirrored left view.
- A mirrored copy of his left forearm/hand is anatomically his right forearm/hand seen from the outside; a registered mirror transplant
  (from below the sleeve hem down) is the preferred method, with the same blend and line rules as the bulge fix.
- Pass bars: mirrored arm landmarks (elbow, wrist, fingertip rows and x relative to the hip line) within 6 px of the left view's after
  registration; no seam/halo; nothing outside the arm/hip mask changed; the front and back views untouched (report their hand heights
  so the user knows if the four views agree).
`

const measArm = await agent(`${CTX}
${ARM}
YOUR JOB: measure the arms. Write ${OUT}/measure/ARM.md and ARM.json (+ overlay crops of the DISPLAY set only). For both side views:
shoulder joint, sleeve hem row, elbow, wrist, hand box, fingertip rows, glove edges, the forearm's length and angle, the hand's place
relative to the hip line / butt crease / thigh; registration between the two views (reuse the rows in ${OUT}/measure/MEASURE.json).
What is under today's right hand/forearm in clothed_hisright.png that must be rebuilt (waistband, back tab, side seam, pocket welt,
sheen), with boxes. Hand heights in the front and back views for reference. Return numbers.`, { label: 'measure:arm', phase: 'Measure', schema: J })

phase('Spec')
const spec = await agent(`${CTX}
${ARM}
YOUR JOB: write ${OUT}/SPEC.md covering BOTH fixes. Read ${OUT}/measure/MEASURE.md and ${OUT}/measure/ARM.md fully.
Bulge: ${JSON.stringify(meas).slice(0, 2500)}
Arm: ${JSON.stringify(measArm).slice(0, 2500)}
For each fix: the view that changes, target landmarks/profile row by row, the exact mask (and what must stay untouched nearby), the method
(procedural steps; image model only as a fallback with the prompt you'd use), and the pass bars (bulge: mirrored profiles within 3 px per
row over the bulge rows, projection within 10% of his-right, diff 0 outside the mask; arm: the bars in the SECOND FIX section). The two
fixes are in different views (bulge -> his-left, arm -> his-right) and are done independently. Return the decisions.`, { label: 'spec', phase: 'Spec', schema: J })

phase('Edit')
const edits = await parallel([
  () => agent(`${CTX}
YOUR JOB: the BULGE fix on his-left only, per ${OUT}/SPEC.md (read fully). ${JSON.stringify(spec).slice(0, 2500)}
Work in ${OUT}/work_bulge; write ${OUT}/final_bulge/clothed_hisleft.png. Keep your tool in ${OUT}/tools (inputs/outputs as arguments).
Self-check against the pass bars; iterate until they pass or say plainly why not. Write ${OUT}/EDIT_bulge.md (method, numbers
before/after, diff mask size and box, spend). Before/after crops (display set only) in ${OUT}/check/bulge_*. Return results.`,
    { label: 'edit:bulge', phase: 'Edit', schema: J }),
  () => agent(`${CTX}
${ARM}
YOUR JOB: the ARM fix on his-right only, per ${OUT}/SPEC.md (read fully). ${JSON.stringify(spec).slice(0, 2500)}
Work in ${OUT}/work_arm; write ${OUT}/final_arm/clothed_hisright.png. Keep your tool in ${OUT}/tools (inputs/outputs as arguments).
Self-check against the pass bars; iterate until they pass or say plainly why not. Write ${OUT}/EDIT_arm.md (method, landmark numbers
before/after, diff mask size and box, spend). Before/after crops (display set only) in ${OUT}/check/arm_*. Return results.`,
    { label: 'edit:arm', phase: 'Edit', schema: J }),
])
const eOk = edits.map((e, i) => e || { failed: true, i })
log('Edit: ' + eOk.map(e => e.failed ? 'FAILED' : 'done').join(', '))

phase('Assemble')
const asm = await agent(`${CTX}
${ARM}
YOUR JOB: assemble the full set in ${OUT}/final/: clothed_hisleft.png from ${OUT}/final_bulge (if it exists), clothed_hisright.png from
${OUT}/final_arm (if it exists), clothed_front.png and clothed_back.png copied byte-for-byte from ${CTRL}. Any view whose edit is missing
is copied unchanged from ${CTRL} and noted. Write ${OUT}/final/MANIFEST.json (file, md5, source, changed: true/false). Also a side-by-side
check image in ${OUT}/check/set_small.jpg (four views, small). Editors: ${JSON.stringify(eOk).slice(0, 4000)}`,
  { label: 'assemble', phase: 'Assemble', schema: J })

phase('Verify')
const VS = { type: 'object', properties: { pass: { type: 'boolean' }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'must_fix', 'should_fix', 'notes'] }
const ver = await parallel([
  () => agent(`${CTX}
${ARM}
YOU ARE AN ADVERSARIAL CONSISTENCY VERIFIER (don't edit; temp work in ${OUT}/verify_c). Editors: ${JSON.stringify(eOk).slice(0, 3000)}
Re-measure from scratch with your own code, on ${OUT}/final: (1) bulge: his-left vs his-right mirrored, per-row front edge over the bulge
rows, projection, top/peak/bottom rows, vs the front view; (2) arm: his-right vs his-left mirrored, elbow/wrist/hand/fingertip landmarks
after registration. Recompute diffs vs ${CTRL}: front and back byte-identical; his-left differs only inside the bulge mask; his-right only
inside the arm/hip mask. Check every pass bar in ${OUT}/SPEC.md. must_fix = any bar missed.`,
    { label: 'verify:consistency', phase: 'Verify', schema: VS }),
  () => agent(`${CTX}
${ARM}
YOU ARE AN ADVERSARIAL FAITHFULNESS VERIFIER (don't edit; temp work in ${OUT}/verify_f). Editors: ${JSON.stringify(eOk).slice(0, 3000)}
Look at the before/after crops in ${OUT}/check and the full views in ${OUT}/final next to ${CTRL} (display set only). Assume he was
damaged. Same artist (line weight, denim sheen, cel shading, skin, freckles, elbow blush, glove, nails)? Any halo, smear, doubled line,
broken seam, wrong hand anatomy (finger count, thumb side, nail shape), wrong glove, changed sleeve, lost pocket/tab/seam/rips? Bulge
moderate as canon, not bigger or smaller than his-right and the front? Arm natural, same length as the left one, hanging the same way?
Whole figure still the same him (adult, A-pose, expression)? must_fix = anything that changes or defaces him.`,
    { label: 'verify:faithful', phase: 'Verify', schema: VS }),
])
const vOk = ver.map((v, i) => v || { failed: true, i })
log('Verify: ' + vOk.map(v => v.failed ? 'FAILED' : (v.pass ? 'pass' : 'must ' + v.must_fix.length)).join(', '))

phase('Deliver')
const del = await agent(`${CTX}
${ARM}
YOUR JOB: finish and deliver. Findings: ${JSON.stringify(vOk).slice(0, 9000)}
1. Apply every must_fix/should_fix (re-run the pass bars; update ${OUT}/final and MANIFEST.json). If a must_fix for one fix can't be
   resolved, ship the set without that fix (that view copied unchanged from ${CTRL}) and say why.
2. Build the turnaround sheet from ${OUT}/final the same way ${S}/chest_swell/SHEET_clothed_soft.png was built (find its tool in
   ${S}/chest_swell or ${S}/fly_closed/sheet; same layout, labels, title "Taylor Rae Boyd — turnaround (clothed, soft chest)"), and Drive
   JPEGs (max 2000 px long side) in ${OUT}/drive: each changed view, the sheet, and before/after crop pairs (bulge, arm).
3. Write ${OUT}/NOTES.md (plain, short, for the user: what was off, what changed, numbers, what stayed identical, the OG numbers result,
   the four views' hand heights, any other left/right mismatch found but not changed).
4. Write ${OUT}/HIM_DETAILS_sides_section.md: a section to append to his look spec, "Side views matched (9 Dec)": the bulge profile and
   arm/hand landmark numbers for both sides. Don't edit ${HD} itself.
5. Drive (load the Google Drive tools with ToolSearch): in 08 Turnaround (folder 1pZ6b2Xg0O8oKqyh-_25WOpO-DMRBWDt6) create the subfolder
   "Display set - bulge and arm matched (9 Dec)" and upload the JPEGs (create_file with disableConversionToGoogleType true), NOTES as a
   Google Doc, and each changed full-size PNG if under 7 MB. Upload the HIM_DETAILS section as a Google Doc "HIM_DETAILS - side views
   matched (9 Dec)" into 06 > notes (folder 1sKmD4TCzFADaeG6c0soWExOtUuZ4Uq3L). Never touch the OG keep folder
   1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS or its Control subfolder; never trash anything; never share.
Return: delivered or not, numbers before/after for both fixes, Drive links, other mismatches found.`, { label: 'deliver', phase: 'Deliver' })

return { meas, measArm, spec, edits: eOk, asm, verify: vOk, deliver: del }
