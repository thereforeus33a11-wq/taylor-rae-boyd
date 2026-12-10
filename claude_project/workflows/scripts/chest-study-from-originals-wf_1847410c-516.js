export const meta = {
  name: 'chest-study-from-originals',
  description: "Study how Taylor's breasts and crop top are drawn in every original panel, compare with our art, and produce a measured chest target for the front and side views",
  phases: [
    { title: 'Study', detail: 'parallel study of the originals by panel group, plus our own art measured the same way' },
    { title: 'Target', detail: 'synthesize one measured chest target and target overlays on our canvases' },
    { title: 'Verify', detail: 'independent checks of the target against the originals and the other decisions' },
    { title: 'Revise', detail: 'fix the target where the checks found problems' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = S + '/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const OUT = T + '/fix17/chest_study'

const CTX = `
PROJECT CONTEXT (read carefully)
- Taylor Rae Boyd is the user's own original adult comic character (21, bike courier). We are building a clean turnaround (front, her-left profile, her-right profile, back; each clothed and bare; the bare set is a neutral anatomical rigging reference). All work is on the user's own art for their own project.
- The user just rejected our new front chest. Their words, on a sheet showing Before (v14) / New / Side view with the New clothed and New bare circled: "Still doesnt look like her original breasts." Markup: ${UP}/8f87779f-image.jpg.
  The cause: the last chest job matched the FRONT to OUR side view (herleft v14) instead of to the user's ORIGINAL comic art. Our side view is not the truth either.
- What the lead saw in the originals at a glance (verify, measure and correct it; do not just repeat it):
  (a) the crop top rides HIGH: the red hem crosses just under the nipples (the barbell bumps sit just above the hem), so the whole lower half of each breast is exposed below the hem as a full round curve (underboob). Ours shows only a thin sliver below a low hem.
  (b) the breasts are fuller and rounder than ours, perky, clearly separate, with a gap under the hem between them; the hem bridges almost straight across instead of hugging each breast.
  (c) the shirt is taut over the bust; the barbell piercings show as small bumps on the shirt near the hem.
- ORIGINALS (the only truth for design). Files are ${UP}/<id>-image.png or .jpg (use ls ${UP}/<id>*):
  pages: 33a7fbe2 [same page re-uploads 8cf32e8e a79e8729 b79e8701 cedb4680]; f0e82b9e [3e750ecf 51a623d1 9be6ed5d]; 9a2d88df [52eda1e5 c7f59bf5 d177380e]; 05b4bed0.
  panels: 682ff3a1, 90a10867, 7570699c, e0ecdde0 [fb855a25], 47a9aab9 [5d0cc2a9 e588cf40], de98bf99 [eb06e4b5 f95292aa] (de98bf99 IS an original; the user cleaned it up), 54c7567f [dbcb6747 f7755fe7], 12798f63 [24536e9f c3531d4f], 3401617f [e7c77282], 6df88b20, 58a6821a [bb4be775 c59e6b45], 34f934ad, 0d02bfb4, 5c2650c6 [6791624c].
  Panels that show her chest best: 58a6821a (sitting, near-front, crop top and underboob very clear), 6df88b20 (on the bike, near-front), 9a2d88df page top-right panel (standing, 3/4, roughly x 1500-2459 y 350-1150), 0d02bfb4 (standing, 3/4, close), 7570699c (chest at the bottom edge), 12798f63 (torso from below, underside of the bust at the top), 33a7fbe2 page (bike panel and others), f0e82b9e page (lying panel lower left).
- NOT originals, never use as truth: af7a4a11 and 2ce65b02 are RENDERS. Feedback-only markups: 1d805ead c49980d5 7b667c00 7f9a648c b3e1c231 049d8a50 f8a1848e 75dcaad8 8fc4c1b2 91721b66 8f87779f. NEVER open or use cb07da2d in any way.
- OUR ART (1664x2496 or 1696x2528 PNGs):
  front: ${T}/fix14/front/clothed_v14.png and bare_v14.png (frame 1696x2528; nipples at (709,579) and (891,579); crop-hem apex 605/618; tan line ~627; fold ~651; 1 head height = 333 px).
  herleft (her left side, facing image-left): ${T}/fix14/herleft/clothed_v14.png and bare_v14.png. herright is the mirror of herleft (u = 1663 - x): ${T}/fix14/herright/clothed_v14a.png, bare_v14a.png.
  back: ${T}/fix14/back/clothed_v14.png, bare_v14.png (silhouette check only).
  rejected attempt: ${T}/fix16/chest/clothed_v16chest_shade0.png, bare_v16chest.png; its measurements ${T}/fix16/chest/measure/MEASURE.md and align.json (front<->side alignment: chest transform y_side = y_front - 5.19), target.json. Useful for alignment math only, NOT as a design target.
- DECISIONS that still bind: ${T}/fix14/DECISIONS.md sections R (originals vs renders), S and ${T}/fix15/g1/G1_DECISION.md (body proportions; nipple at 1.50 head heights below the crown; the profile nipple bump later moves +14.5 px, 575.5 -> 590, in the v15 geometry pass), G2 = B in G1_DECISION section 6 (K5 barbells: clothed shows three bumps per breast at nipple x +-23; bare shows 4 px balls at +-11 with ~5 px of silver bar), X (this rejection). Also ${T}/fix15/RULES_V15.md (tan lines, PALE_R tone). Pale skin tone PALE_R was chosen by the user.
- Image tools: python3 with PIL and numpy are available. Crop, scale, annotate, overlay, measure in pixels. Look at images with the Read tool. Make the comparisons you show readable at 1x.
- Write files only under ${OUT}/ (create subfolders). Never modify anything outside it.
`

const STUDY_ITEMS = [
  { key: 'near_front', title: 'Near-front originals',
    focus: `58a6821a (also its re-uploads bb4be775 c59e6b45) and 6df88b20. These are the closest to a front view. Measure everything listed below. Correct for the slight tilt and the seated pose.` },
  { key: 'three_quarter', title: 'Three-quarter originals',
    focus: `9a2d88df page (top-right standing panel), 0d02bfb4, 7570699c. These show the bust turned partly to the side. Use them for projection and the side shape, and for how the hem and underboob read when turned. Estimate the turn angle and what a true 90-degree profile and a true front would show.` },
  { key: 'other_angles', title: 'Other originals (from below, bike, lying)',
    focus: `12798f63 (and 24536e9f c3531d4f), the 33a7fbe2 page (the bike panel and every other panel showing the chest), the f0e82b9e page (every panel showing the chest), 05b4bed0, and any other original panel in the list where her chest is visible. Check the contact sheet ${T}/fix17/chest_og/originals_contact.jpg to find them (it contains only originals). Use them to confirm or contradict the near-front findings: size, roundness, hem height, underboob, tan on the underboob, nipple bumps.` },
  { key: 'ours', title: 'Our art measured the same way',
    focus: `Our front v14, herleft v14, herright v14a, back v14, and the rejected v16 chest. Measure the SAME quantities as the originals study (normalized the same way) so the numbers can be compared directly. Also list exactly how ours differs from the originals visually, judged side by side at the same scale against crops from 58a6821a, 6df88b20, 9a2d88df and 0d02bfb4.` },
]

const MEASURE_LIST = `
MEASURE AND DESCRIBE (normalize lengths by her head height crown-to-chin where the head is visible, and also by the nipple-to-nipple distance and the shoulder width, so different panels can be compared; state the panel, crop box and method for every number; give ranges across panels):
1. Breast size: width of each breast, height (top of the upper slope to the lowest point of the under-curve), projection where judgeable; relative to head height, shoulder width, rib cage width and nipple spacing.
2. Shape: round vs teardrop, fullness of the lower pole, perkiness (nipple height within the breast), outward pointing, the gap between the breasts, the shape of the under-curve (how round, how deep the crease).
3. Crop top: where the hem crosses the breast relative to the nipple (above/at/below, how many px or % of breast height), how much of the breast is exposed below the hem (% of breast height and area), the hem path across the bust (straight bridge, follows each breast, dips in the middle), hem band thickness, how the shirt sits on the upper bust (taut, folds, tension lines), sleeve and neckline as context.
4. Nipple barbells (K5): where the bumps appear on the shirt relative to the hem and nipple, size, how many.
5. Skin and tan on the exposed underboob and just under the hem: pale or tan, any strip, any crease shadow; colours sampled (RGB) from the originals.
6. Ink and shading style for the bust: outline weight on the under-curve, whether the under-curve is inked or only shaded, the crease line, cel shadow shapes, highlights (glossy spots), sweat drops.
7. Anything else that makes her breasts read as hers (e.g. how high they sit on the rib cage, how wide-set).
`

phase('Study')
const studies = await parallel(STUDY_ITEMS.map(it => () => agent(
  `${CTX}\nYOUR TASK: study group "${it.title}".\nFocus: ${it.focus}\n${MEASURE_LIST}\nDeliverables in ${OUT}/study_${it.key}/: STUDY.md (all numbers with method, observations, confidence, and contradictions between panels), annotated crop sheets (PNG, labelled, readable at 1x; mark the hem, nipples, breast outline and measurement lines on the crops), and a measurements.json. Be precise and honest: say when a panel is foreshortened or ambiguous. Return the summary.`,
  { label: `study:${it.key}`, phase: 'Study', schema: {
    type: 'object',
    properties: {
      summary: { type: 'string', description: 'key findings with numbers and ranges' },
      report_file: { type: 'string' },
      sheet_files: { type: 'array', items: { type: 'string' } },
      contradictions: { type: 'array', items: { type: 'string' } },
    },
    required: ['summary', 'report_file', 'sheet_files'],
  } })))

const studyText = studies.map((s, i) => s ? `### ${STUDY_ITEMS[i].title}\nreport: ${s.report_file}\nsheets: ${(s.sheet_files||[]).join(', ')}\n${s.summary}\ncontradictions: ${(s.contradictions||[]).join(' | ')}` : `### ${STUDY_ITEMS[i].title}: FAILED (no result)`).join('\n\n')
log(`Studies done: ${studies.filter(Boolean).length}/${STUDY_ITEMS.length}`)

const TARGET_TASK = `
Produce ONE measured chest target for our turnaround, derived from the ORIGINALS (the study reports below), for the FRONT and the HER-LEFT profile (herright is its mirror) and a silhouette note for the BACK. Clothed and bare.
Rules:
- Keep each view's nipple positions where they are now (front (709,579)/(891,579); herleft as in v14). G1 shifts the profile vertically later; do not fight it. Breast volume, shape, outline, under-curve, crease, hem path, hem height, exposed underboob, tan, shirt tension and the K5 bump positions change to match the originals.
- Respect K5/G2 = B for the bumps, PALE_R for the pale tone, and RULES_V15 tan logic, unless the originals clearly contradict them; then flag the contradiction for the user instead of silently changing the rule.
- The bare front/profile must agree with the clothed: the tan pattern on the bare follows where the shirt covers in the clothed.
- Front and profile must describe the same 3D bust (same size, height, projection).
Deliverables in ${OUT}/target/:
1. CHEST_TARGET.md: plain numbers in each view's pixel coordinates (outline control points or a clear parametric description for each breast; under-curve and crease; hem top and bottom path with control points; exposed underboob region; tan regions for the bare; K5 bump positions; shading/ink style notes with RGB values from the originals), with the evidence for each number (which panels, which measurement).
2. target.json: the same, machine readable.
3. Overlays: the target drawn as coloured lines over our current front and herleft (clothed and bare), at 1x and 2x, labelled.
4. EVIDENCE SHEET for the user (the most important file): ${OUT}/target/evidence_sheet.png. Rows: Your originals (crops from 58a6821a, 6df88b20, 9a2d88df, 0d02bfb4, scaled so her head is about the same size as in ours) | Ours now (front and herleft, clothed) | Target outlines over ours. Clear plain-English labels at the top of each tile, readable at 1x, no jargon, under about 2400 px wide.
5. An honest list of uncertainties and of anything the user should decide.
`

phase('Target')
let target = await agent(`${CTX}\nSTUDY REPORTS:\n${studyText}\n\nYOUR TASK:\n${TARGET_TASK}\nRead the study reports and their sheets yourself, and look at the originals yourself to settle contradictions. Return the summary.`,
  { label: 'target:synthesize', phase: 'Target', schema: {
    type: 'object',
    properties: {
      summary: { type: 'string' },
      target_md: { type: 'string' },
      target_json: { type: 'string' },
      evidence_sheet: { type: 'string' },
      overlays: { type: 'array', items: { type: 'string' } },
      uncertainties: { type: 'array', items: { type: 'string' } },
      user_decisions: { type: 'array', items: { type: 'string' } },
    },
    required: ['summary', 'target_md', 'evidence_sheet', 'overlays'],
  } })

const VERIFY_LENSES = [
  { key: 'originals', prompt: `Lens: DOES THE TARGET LOOK LIKE HER ORIGINAL BREASTS? Look at the originals yourself first (58a6821a, 6df88b20, 9a2d88df top-right panel, 0d02bfb4, 12798f63, the 33a7fbe2 bike panel), form your own view of size, shape, hem height, underboob, tan and style, THEN open the target overlays and the evidence sheet. Judge at 1x and at the same head scale, the way the user would glance at it. Would the user say "yes, those are her breasts"? List every mismatch with numbers.` },
  { key: 'consistency', prompt: `Lens: CONSISTENCY AND FEASIBILITY. Check front vs herleft describe the same 3D bust (size, height, projection), clothed vs bare agree (tan follows the shirt), the K5/G2 bumps, PALE_R, RULES_V15 tan logic, G1 (nipple 1.50 HH; profile +14.5 px later), the back silhouette, and that the target stays inside each view's torso outline and does not touch the head, neck, hair or logo unnecessarily. Check the numbers in CHEST_TARGET.md and target.json agree with the overlays. List every problem with numbers.` },
  { key: 'skeptic', prompt: `Lens: ADVERSARIAL. Try to show the target is wrong: that it repeats the lead's first impressions without measuring, misreads a foreshortened panel, uses a render or a markup as truth, exaggerates or understates size, puts the hem at the wrong height, or would again produce something the user rejects as "not her original breasts". Default to finding fault; report only real, evidenced problems with numbers.` },
]

phase('Verify')
const verdicts = await parallel(VERIFY_LENSES.map(l => () => agent(
  `${CTX}\nTARGET TO CHECK:\n${target ? JSON.stringify(target) : 'FAILED'}\nTarget files are in ${OUT}/target/. Study reports: ${studies.filter(Boolean).map(s => s.report_file).join(', ')}.\n${l.prompt}\nWrite your review to ${OUT}/verify_${l.key}/REVIEW.md with any sheets you make. Return the verdict.`,
  { label: `verify:${l.key}`, phase: 'Verify', schema: {
    type: 'object',
    properties: {
      pass: { type: 'boolean' },
      problems: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['high', 'medium', 'low'] }, issue: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'issue', 'fix'] } },
      review_file: { type: 'string' },
    },
    required: ['pass', 'problems', 'review_file'],
  } })))

const problems = verdicts.filter(Boolean).flatMap((v, i) => (v.problems || []).map(p => ({ lens: VERIFY_LENSES[i].key, ...p })))
const serious = problems.filter(p => p.severity !== 'low')
log(`Verify: ${verdicts.filter(Boolean).filter(v => v.pass).length}/${verdicts.filter(Boolean).length} pass; ${serious.length} high/medium problems`)

let revised = null
if (serious.length) {
  phase('Revise')
  revised = await agent(`${CTX}\nSTUDY REPORTS:\n${studyText}\n\nCURRENT TARGET:\n${JSON.stringify(target)}\n\nREVIEW PROBLEMS (fix every high and medium one, or explain with evidence why it is wrong; also fix low ones where cheap):\n${JSON.stringify(problems, null, 1)}\nReviews: ${verdicts.filter(Boolean).map(v => v.review_file).join(', ')}.\n\nYOUR TASK: revise the target in place in ${OUT}/target/ (keep the previous version as ${OUT}/target/prev/). Re-make the overlays and the evidence sheet. Same deliverables and rules as before:\n${TARGET_TASK}\nReturn the summary of the revised target and a per-problem resolution list.`,
    { label: 'target:revise', phase: 'Revise', schema: {
      type: 'object',
      properties: {
        summary: { type: 'string' },
        target_md: { type: 'string' },
        evidence_sheet: { type: 'string' },
        overlays: { type: 'array', items: { type: 'string' } },
        resolutions: { type: 'array', items: { type: 'string' } },
        uncertainties: { type: 'array', items: { type: 'string' } },
        user_decisions: { type: 'array', items: { type: 'string' } },
      },
      required: ['summary', 'target_md', 'evidence_sheet', 'overlays', 'resolutions'],
    } })
}

return { studies, target, verdicts, problems, revised }
