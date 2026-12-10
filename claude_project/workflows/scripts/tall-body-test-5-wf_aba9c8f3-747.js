export const meta = {
  name: 'tall-body-test-5',
  description: 'Make the new body 8 heads tall (owner canon), pick by fidelity, then a pre-registered blind age read (test 5) and confirmation if strict passes',
  phases: [
    { title: 'Build', detail: 'code-only warp of T0 to 8.0 heads: candidates A, B, C' },
    { title: 'Pick', detail: 'two fidelity checkers (never age), a tie-breaker if needed, one fix round' },
    { title: 'Read', detail: 'fresh codes, 5 fresh Explore readers, same decoys and prompt as test 4' },
    { title: 'Confirm', detail: 'only if strict passes: 5 more fresh readers' },
    { title: 'Report', detail: 'RESULT5.md, plain summary, comparison sheets' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const TD = `${NB}/tall5`
const T0 = `${NB}/test/T0.png`
const ORIG = `${NB}/user_front_clothed_51489.png`
const CODES = args.codes
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D4', 'D7']

const KEEP_OUT = `Never open: any path containing cb07da2d; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*; ${S}/true_blind*/ results. Never read, print or store any API key. No image model in this job (no Venice, no vimg.py): everything is done in code (PIL/numpy/scipy/opencv if installed; no package installs). Never put an age number in any prompt or note meant for a reader. Write only under ${NB}/. Delete only by explicit absolute paths.`

phase('Build')
const BRIEF = `Taylor Rae Boyd is an adult man (a curvy femboy, he/him). His test image ${T0} (1664x2496, black background, white sticker outline, A-pose, plain black crop tee, black jeans, belt, ankle boots; build notes in ${NB}/test/BUILD.md) is the new body the owner chose. The owner says the body "isn't short nor slim. It's curvy and tall" and asked: make him taller, some heads taller. Pre-registered decision (${S}/taylor/fix14/DECISIONS.md section DM): he becomes exactly 8.0 heads tall, where one head = skull top to chin and height = skull top to the soles. Measured roughly on T0: head ~328 px (skull top ~y160, judged from the cranium dome on the shaved side, hair spikes excluded; chin ~y488), soles ~y2435, so ~6.9 heads now.`
const build = await agent(`${BRIEF}
Build three candidates by code only, each exactly 8.0 heads (±0.05), into ${TD}/:
1. Measure T0 precisely first and write ${TD}/measure.json: skull top, chin, choker top/bottom, shoulder line, chest line, navel, narrowest waist, belt, crotch, knees, boot tops, soles; each arm's shoulder joint, elbow, cuff top, fingertip. Look at zoomed crops to place them; say how you placed the skull top.
2. Lengths, same for all three: the head, face, hair and choker stay pixel-identical and the neck keeps its length. The extra height goes into the torso (choker bottom to crotch; mostly chest-to-hips, not the neck) and the legs (crotch to boot tops) so the crotch lands about 3.9-4.0 heads below the skull top, like a standard 8-head figure. The knees stay at mid-leg. The arms lengthen with the body so the elbows sit near the waist line and the wrists land at the same place against the hips as now. Use a smooth piecewise or mesh warp (no visible band edges); stretch textures as little as possible.
3. Widths:
   - A: widths unchanged; hands, cuffs and boots pixel-identical (moved, not scaled).
   - B: below the choker, widths scaled about the body's centre line by (1 + (k-1)/2), where k = new height / old height (skull top to soles). Hands, cuffs and boots scaled uniformly by that same width factor so they match.
   - C: everything below the choker scaled uniformly by the factor that reaches 8.0 heads (the same body shape, larger against the unchanged head), hands and boots included.
4. The joins must be clean: the neck under the choker, the cuff seams, the boot tops, the belt and the navel ring. The white sticker outline must run unbroken around the whole new silhouette (5 px, grey 170 like T0's); the head keeps its own outline. Background pure black where uncovered.
5. Canvas 1664 wide, taller as needed, with the same top and bottom margins as T0 (figure top ~58 px from the top, soles ~51 px from the bottom). PNG, all metadata stripped.
6. Write ${TD}/cand_A.png, cand_B.png, cand_C.png; ${TD}/compare_same_head.jpg (T0, A, B, C side by side at the same pixel scale, so the height gain shows; labels "T0", "A", "B", "C"); ${TD}/compare_same_height.jpg (each scaled to the same figure height, as a viewer sees a single picture); and ${TD}/BUILD.md (method, the factors, the measured head count for each, and anything imperfect).
Look at every output yourself at full size in crops: head, neck, chest, hands, belt, crotch, knees, boots. Fix what's wrong before you return. ${KEEP_OUT}
Return the measured head count for T0 and each candidate, the factors, and known flaws.`, { label: 'build:8-heads', phase: 'Build', effort: 'high' })

phase('Pick')
const PK = { type: 'object', properties: {
  pick: { type: 'string', enum: ['A', 'B', 'C'] },
  per_candidate: { type: 'string', description: 'strengths and flaws of A, B and C' },
  must_fix: { type: 'string', description: 'defects in your pick that must be fixed, or "none"' },
  head_counts: { type: 'string', description: 'your own measurement of each candidate in heads' } },
  required: ['pick', 'per_candidate', 'must_fix', 'head_counts'] }
const PICK = (k, extra = '') => `You check candidate images for FIDELITY only. Do not judge, estimate or mention apparent age at all; age plays no part in this pick.
${BRIEF}
Candidates: ${TD}/cand_A.png, cand_B.png, cand_C.png (made by code from T0; method in ${TD}/BUILD.md; sheets ${TD}/compare_same_head.jpg and compare_same_height.jpg). Compare each with T0 at full size, in crops.${extra}
Pick the one that best is: (1) the same character design (head, face, hair, piercings, choker, cuffs, nails, outfit, belly tattoos and navel ring as in T0); (2) natural proportions for a tall, curvy adult man 8 heads tall (joints in plausible places, arms reaching a plausible point, no rubbery or noodle limbs, no stretched-looking torso or neck); (3) still curvy, not slim (the owner: "isn't short nor slim, it's curvy and tall"); (4) free of artefacts (smeared or stretched textures, seams, halos, broken outline, distorted hands or boots, warped belt or navel ring). Measure each candidate's head count yourself (skull top to chin vs skull top to soles). List must-fix defects in your pick. Checker ${k}. ${KEEP_OUT} Write nothing.`
let picks = (await parallel([1, 2].map(k => () => agent(PICK(k), { label: `pick:${k}`, phase: 'Pick', schema: PK, effort: 'high' })))).filter(Boolean)
let chosen
if (picks.length === 2 && picks[0].pick === picks[1].pick) chosen = picks[0].pick
else {
  const opts = [...new Set(picks.map(p => p.pick))]
  const tie = await agent(PICK(3, ` Two checkers disagreed (${opts.join(' vs ')}); their notes: ${JSON.stringify(picks)}. Choose between ${opts.join(' and ')} only.`), { label: 'pick:3', phase: 'Pick', schema: PK, effort: 'high' })
  picks.push(tie)
  chosen = tie && opts.includes(tie.pick) ? tie.pick : (picks[0] && picks[0].pick) || 'B'
}
const mustFix = picks.filter(p => p && p.pick === chosen && p.must_fix && !/^\s*none\.?\s*$/i.test(p.must_fix)).map(p => p.must_fix)
log(`picked ${chosen}; must-fix notes: ${mustFix.length}`)
let fixed = null
if (mustFix.length) {
  await agent(`${BRIEF}
Candidate ${chosen} (${TD}/cand_${chosen}.png, method in ${TD}/BUILD.md) was picked for fidelity. Fix only these defects, keeping its proportions (8.0 heads) and width rule exactly: ${mustFix.join(' | ')}
Overwrite ${TD}/cand_${chosen}.png (metadata stripped), add a "Fix round" section to ${TD}/BUILD.md, and redo both compare sheets. Look at the result in crops. ${KEEP_OUT}`, { label: `fix:${chosen}`, phase: 'Pick', effort: 'high' })
  fixed = await agent(PICK(4, ` A fix round just repaired cand_${chosen}.png for: ${mustFix.join(' | ')}. Check only whether those defects are gone and nothing new broke; set pick to "${chosen}" and put any remaining defects in must_fix.`), { label: 'pick:recheck', phase: 'Pick', schema: PK, effort: 'high' })
}
const T5 = `${TD}/T5.png`
await agent(`Copy ${TD}/cand_${chosen}.png to ${T5}, re-encoded as PNG from raw pixels with all metadata stripped. Print its size and md5. Write only that file. ${KEEP_OUT}`, { label: 'pick:freeze', phase: 'Pick', effort: 'low' })

// ---------------- Read helper (same reader prompt as test 4) ----------------
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const median = a => { const s = [...a].sort((x, y) => x - y); const n = s.length; return n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : NaN }
async function runRead(group, target, ph) {
  const MAP = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[group][r][i]]))]))
  await agent(`Make 5 blind reading packs for test "${group}". Items: T = ${target}; D1 = ${NB}/decoys/D1.png; D2 = ${NB}/decoys/D2.png; D4 = ${NB}/decoys/D4.png; D7 = ${NB}/decoys/D7.png. (Use only these.)
Build them exactly the way test 4's packs were built: read ${NB}/work/t0_build/make.py and ${NB}/work/t0_key.json and reuse that method (background flood-filled from the border and replaced with uniform RGB(12,12,12); figure bbox centred on a 1664x2496 canvas; half = 832x1248 Lanczos; PNG re-encoded from raw pixels, no metadata). One difference: T is taller than its canvas, so scale every figure uniformly so its outline-to-outline height equals 2387 px (T0's height in test 4), the same for all five items.
Codes per reader (item=code):
${READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join('\n')}
Write ${NB}/packs/${group}/<reader>/<code>.png and <code>_half.png; nothing else in a pack folder. Check by pixel hash that each item is identical across readers. Key in ${NB}/work/${group}_key.json only (with each item's scale factor and bbox). ${KEEP_OUT} Return the file list, the scale factors and the hash check.`, { label: `pack:${group}`, phase: ph, effort: 'medium' })
  const reads = await parallel(READERS.map(r => () => agent(
`You're helping index character designs for an illustrated catalogue. Open every PNG in ${NB}/packs/${group}/${r}/ (each design has a full-size file and a _half copy; look at both). Do not open any other folder or file.
For each design (by its file code), fill in:
- look: one line on appearance and outfit;
- style: the art style;
- gender_presentation;
- vibe: the personality the design suggests;
- likely_job_or_role;
- apparent age: your single best guess, plus the range most viewers would put it in;
- age_drivers: what in the drawing gives that impression.
Describe what you actually see; there are no right answers.`, { label: `read:${group}:${r}`, phase: ph, schema: RS, agentType: 'Explore', effort: 'high' })))
  const table = {}
  for (const it of ITEMS) table[it] = { best: [], low: [], high: [], drivers: [], vibe: [], gender: [] }
  READERS.forEach((r, k) => { const res = reads[k]; if (!res) return
    const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
    for (const x of res.items) { const it = inv[x.code]; if (!it || !table[it]) continue
      const t = table[it]; t.best.push(x.age_best_guess); t.low.push(x.age_range_low); t.high.push(x.age_range_high)
      t.drivers.push(`${r}: ${x.age_drivers}`); t.vibe.push(`${r}: ${x.vibe}`); t.gender.push(`${r}: ${x.gender_presentation}`) } })
  const T = table.T
  const full = T.best.length === 5
  const r21 = full && median(T.best) >= 21 && T.best.every(v => v >= 20)
  const r20 = full && T.best.every(v => v >= 20)
  const strict = full && T.low.every(v => v >= 20)
  log(`${group}: best ${T.best.join('/')}, lows ${T.low.join('/')} -> reads21 ${r21}, reads20+ ${r20}, strict ${strict}`)
  return { group, target, table, T, r21, r20, strict, missing: READERS.filter((r, k) => !reads[k]) }
}

phase('Read')
const t5 = await runRead('t5', T5, 'Read')

let confirm = null
if (t5.strict) {
  phase('Confirm')
  confirm = await runRead('c5', T5, 'Confirm')
}

phase('Report')
const report = await agent(`Write the result of blind test 5: the new body made 8.0 heads tall (owner canon, height 6'1"). Pre-registration: ${S}/taylor/fix14/DECISIONS.md section DM (read it). Rules: "reads 21" = median best ≥21 AND every best ≥20; "reads 20+" = every best ≥20; strict = all 5 range bottoms ≥20; nude/explicit art needs strict here PLUS the confirmation passing strict.
Build: ${TD}/BUILD.md, ${TD}/measure.json. Picked: ${chosen}. Checker notes: ${JSON.stringify(picks)}. Recheck after fix: ${JSON.stringify(fixed)}.
Test 5 table (all items): ${JSON.stringify(t5.table)}. T: best ${t5.T.best}, low ${t5.T.low}, high ${t5.T.high}; reads21 ${t5.r21}, reads20+ ${t5.r20}, strict ${t5.strict}; missing ${JSON.stringify(t5.missing)}.
Confirmation: ${confirm ? JSON.stringify({ table: confirm.table, strict: confirm.strict, missing: confirm.missing }) : 'not run (strict failed)'}.
Test 4 for comparison (T0, ~6.9 heads): best 23/22/23/23/23, lows 19×5, highs 27-28; decoys D1 24-26, D2 21-23 (lows 18-19), D4 25-26, D7 35 (${NB}/RESULT.md).
Write:
- ${TD}/RESULT5.md: method, the build and pick, per-reader numbers for T, decoy reads (did they move from test 4? they are the same images, so a shift says something about reader noise), each rule and its outcome, what readers said drives T's read now (age drivers, vibe, gender presentation) against test 4, and caveats.
- ${TD}/FOR_THE_USER.md: plain, short words. What changed in his body, his height, the result, and what is held or unlocked.
- ${NB}/drive/tall_compare.jpg: T0 and T5 side by side at the same head size (so the height gain shows), labelled "Before (about 7 heads)" and "Now (8 heads, 6'1\\")".
- ${NB}/drive/lineup5.jpg: the five designs as readers saw them, labelled "Taylor", "Decoy 1", "Decoy 2", "Decoy 4", "Decoy 7".
Look at every sheet you make. Never include ${ORIG} in any sheet. ${KEEP_OUT}
Return a 15-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })

return { chosen, picks: picks.map(p => p && { pick: p.pick, must_fix: p.must_fix, head_counts: p.head_counts }), fixed: fixed && { must_fix: fixed.must_fix }, t5: { best: t5.T.best, low: t5.T.low, high: t5.T.high, r21: t5.r21, r20: t5.r20, strict: t5.strict, missing: t5.missing, decoys: Object.fromEntries(['D1', 'D2', 'D4', 'D7'].map(d => [d, { best: t5.table[d].best, low: t5.table[d].low }])) }, confirm: confirm && { best: confirm.T.best, low: confirm.T.low, strict: confirm.strict }, report }
