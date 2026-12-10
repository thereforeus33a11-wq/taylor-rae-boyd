export const meta = {
  name: 'bulge-match-sides',
  description: 'Make his bulge match between his-left and his-right side views (display set, fly closed); minimal edit; verify; deliver to Drive',
  phases: [
    { title: 'Measure', detail: 'profiles of both side views + front; OG numbers only' },
    { title: 'Spec', detail: 'target profile, which side changes, edit method' },
    { title: 'Edit', detail: 'minimal masked edit on copies' },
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

phase('Spec')
const spec = await agent(`${CTX}
YOUR JOB: write ${OUT}/SPEC.md. Measurements: ${OUT}/measure/MEASURE.md (read fully). ${JSON.stringify(meas).slice(0, 4000)}
Decide: which view changes (the one off from the canon front), the target profile row by row (from the matching side, mirrored and
registered), the exact mask (tight, inside the jeans crotch/upper thigh front only; list what must stay untouched nearby: rips, seams,
hand, pocket, waistband), the method (procedural steps; image model only as a fallback with the prompt you'd use), and the pass bars: after
the edit, mirrored profiles within 3 px per row over the bulge rows; bulge projection within 10% of the matching side; nothing outside the
mask changed (diff = 0); same line/sheen/shading. Return the decisions.`, { label: 'spec', phase: 'Spec', schema: J })

phase('Edit')
const edit = await agent(`${CTX}
YOUR JOB: do the edit per ${OUT}/SPEC.md (read fully). ${JSON.stringify(spec).slice(0, 3000)}
Work on copies in ${OUT}/work; write the result to ${OUT}/final/clothed_<side>.png (the changed view) and copy the unchanged three views
byte-for-byte into ${OUT}/final/ so the set is complete. Keep your tool in ${OUT}/tools (reusable: inputs/outputs as arguments). Self-check
against the pass bars; iterate until they pass or say plainly why not. Write ${OUT}/EDIT.md (method, numbers before/after, diff mask
size and box, spend). Save before/after crops (display set only) in ${OUT}/check/. Return results.`, { label: 'edit', phase: 'Edit', schema: J })

phase('Verify')
const VS = { type: 'object', properties: { pass: { type: 'boolean' }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'must_fix', 'should_fix', 'notes'] }
const ver = await parallel([
  () => agent(`${CTX}
YOU ARE AN ADVERSARIAL CONSISTENCY VERIFIER (don't edit; temp work in ${OUT}/verify_c). Editor: ${JSON.stringify(edit).slice(0, 3000)}
Re-measure from scratch with your own code: the edited side vs the other side mirrored (per-row front edge over the bulge rows), the bulge
projection, top/peak/bottom rows, vs the front view's bulge; recompute the diff between ${OUT}/final and ${CTRL} (only the planned view may
differ, only inside the mask; the other three byte-identical). Check the pass bars in ${OUT}/SPEC.md. must_fix = any bar missed.`,
    { label: 'verify:consistency', phase: 'Verify', schema: VS }),
  () => agent(`${CTX}
YOU ARE AN ADVERSARIAL FAITHFULNESS VERIFIER (don't edit; temp work in ${OUT}/verify_f). Editor: ${JSON.stringify(edit).slice(0, 3000)}
Look at the before/after crops and the full edited view next to the other side view and the front (display set only). Assume he was
damaged. Is it the same artist (line weight, denim sheen, cel shading, the seam)? Any halo, smear, wrong texture, doubled line, or
change to rips/hand/pocket/waistband? Is the bulge moderate as canon — not bigger or smaller than the other side and the front — and
does the whole figure still read the same (same him, adult, same A-pose and expression)? must_fix = anything that changes or defaces him.`,
    { label: 'verify:faithful', phase: 'Verify', schema: VS }),
])
const vOk = ver.map((v, i) => v || { failed: true, i })
log('Verify: ' + vOk.map(v => v.failed ? 'FAILED' : (v.pass ? 'pass' : 'must ' + v.must_fix.length)).join(', '))

phase('Deliver')
const del = await agent(`${CTX}
YOUR JOB: finish and deliver. Findings: ${JSON.stringify(vOk).slice(0, 8000)}
1. Apply every must_fix/should_fix (re-run the pass bars). If a must_fix can't be resolved, don't deliver the edited view; say why.
2. Build the turnaround sheet from ${OUT}/final the same way ${S}/chest_swell/SHEET_clothed_soft.png was built (find its tool in
   ${S}/chest_swell or ${S}/fly_closed/sheet; same layout, labels, title "Taylor Rae Boyd — turnaround (clothed, soft chest)"), and Drive
   JPEGs (max 2000 px long side) in ${OUT}/drive: the changed view, the sheet, and a before/after crop pair of the crotch area.
3. Write ${OUT}/NOTES.md (plain, short, for the user: what was off, what changed, numbers, what stayed identical, the OG numbers result,
   other left/right mismatches found but not changed).
4. Add the side-view bulge numbers to his look spec: write ${OUT}/HIM_DETAILS_bulge_section.md (a section to append: "Bulge in the side
   views (9 Dec)": the matched profile numbers for both sides). Don't edit ${HD} itself.
5. Drive (load the Google Drive tools with ToolSearch): in 08 Turnaround (folder 1pZ6b2Xg0O8oKqyh-_25WOpO-DMRBWDt6) create the subfolder
   "Display set - bulge matched (9 Dec)" and upload the JPEGs (create_file with disableConversionToGoogleType true) plus NOTES as a Google
   Doc and the full-size changed PNG if under 7 MB. Upload the HIM_DETAILS section as a Google Doc "HIM_DETAILS - bulge in the side views
   (9 Dec)" into 06 > notes (folder 1sKmD4TCzFADaeG6c0soWExOtUuZ4Uq3L). Never touch the OG keep folder 1nMQ6wvSwJH3ZDcPixTsqJmd0SdTOtawS or its
   Control subfolder; never trash anything; never share.
Return: delivered or not, the numbers before/after, Drive links, other mismatches found.`, { label: 'deliver', phase: 'Deliver' })

return { meas, spec, edit, verify: vOk, deliver: del }
