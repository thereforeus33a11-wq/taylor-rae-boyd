export const meta = {
  name: 'tall-body-test-5c',
  description: 'Make the new body 8 heads tall with his body shape unchanged (owner canon), fidelity check, then the pre-registered blind age read (test 5) and confirmation if strict passes',
  phases: [
    { title: 'Build', detail: 'code-only: body below the neck scaled evenly so he is 8.0 heads; head unchanged' },
    { title: 'Check', detail: 'two fidelity checkers (never age), one fix round, recheck' },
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
const BRIEF = `Taylor Rae Boyd is an adult man (a curvy femboy, he/him). His test image ${T0} (1664x2496, black background, white sticker outline, A-pose, plain black crop tee, black jeans, belt, ankle boots; build notes in ${NB}/test/BUILD.md) is the new body the owner chose. The owner: the body "isn't short nor slim. It's curvy and tall"; make him taller in heads, and "don't change his dimensions. Just the 'heads' measurement." Pre-registered decision (${S}/taylor/fix14/DECISIONS.md section DM and its amendment): he becomes exactly 8.0 heads tall (one head = skull top to chin; height = skull top to the soles) with every body proportion unchanged: the head stays exactly as it is and the whole body below the neck is scaled evenly by one factor, so his shape is identical and only the head count changes. Measured roughly on T0: head ~328 px (skull top ~y160, judged from the cranium dome on the shaved side, hair spikes excluded; chin ~y488), soles ~y2435, so ~6.9 heads now.`
await agent(`${BRIEF}
Build it by code only into ${TD}/ (a ${TD}/work/ folder may hold leftovers from a stopped earlier run; ignore or reuse it):
1. Measure T0 precisely and write ${TD}/measure.json: skull top, chin, jaw corners, choker top and bottom, neck base, shoulder line, soles, and the figure's centre line. Look at zoomed crops; say how you placed the skull top.
2. Scale: one uniform factor k for everything below the neck (shoulders, tee, arms, cuffs, hands, nails, belly, navel ring, tattoos, belt, jeans, boots), about the neck base on the centre line, chosen so skull top to soles = 8.0 × head (±0.05 heads). Same factor horizontally and vertically: no stretching, no change of shape.
3. The head (hair including the locks that fall past the chin, face, ears, piercings) stays pixel-identical and in place, layered on top as in T0. The neck blends smoothly from its own width under the jaw to the scaled width at its base; the choker sits on the neck where it was and is fitted to the neck's width there (keep its spikes and studs round and evenly spaced).
4. Clean joins: neck, choker, the hair locks over the shoulder, the outline. The white sticker outline runs unbroken around the whole new silhouette (5 px, grey 170 like T0's; the scaled body's outline is redrawn at 5 px, not scaled); the head keeps its own outline. Pure black background where uncovered.
5. Canvas: taller and, if needed, wider than 1664x2496, keeping at least T0's margins (figure top ~58 px from the top, soles ~51 px from the bottom, at least 30 px at the sides). PNG, all metadata stripped.
6. Write ${TD}/cand_C.png; ${TD}/compare_same_head.jpg (T0 and C side by side at the same pixel scale, labelled "T0" and "8 heads"); ${TD}/compare_same_height.jpg (both scaled to the same figure height, as a viewer sees a single picture); ${TD}/BUILD.md (method, k, the measured head count, anything imperfect).
Look at every output yourself at full size in crops: head and neck, choker, shoulders, hands, belt and navel ring, crotch, knees, boots. Fix what's wrong before you return. ${KEEP_OUT}
Return k, the measured head counts (T0 and the new one), the canvas size and known flaws.`, { label: 'build:8-heads', phase: 'Build', effort: 'high' })

phase('Check')
const CK = { type: 'object', properties: {
  clean: { type: 'boolean' },
  must_fix: { type: 'string', description: 'defects that must be fixed, or "none"' },
  notes: { type: 'string' },
  head_count: { type: 'string', description: 'your own measurement of T0 and the new image in heads' },
  shape_same: { type: 'string', description: 'is the body below the neck the same shape as T0, only larger against the head? evidence' } },
  required: ['clean', 'must_fix', 'notes', 'head_count', 'shape_same'] }
const CHECK = (k, extra = '') => `You check an edited image for FIDELITY only. Do not judge, estimate or mention apparent age at all.
${BRIEF}
The edit: ${TD}/cand_C.png (made by code from T0; method in ${TD}/BUILD.md; sheets ${TD}/compare_same_head.jpg and compare_same_height.jpg). Compare it with T0 at full size, in crops.${extra}
Check: (1) the head is unchanged; (2) the body below the neck is the same shape as T0, only larger against the head (compare width-to-length ratios: shoulders, waist, hips, thighs, arms; nothing slimmed or stretched); (3) he is 8.0 heads tall (measure it yourself); (4) no artefacts: seams or halos at the neck and choker, a thick or pinched neck, broken outline, hair locks cut off or doubled, blurry scaled textures, warped navel ring, belt, hands or boots. Checker ${k}. ${KEEP_OUT} Write nothing.`
const checks = (await parallel([1, 2].map(k => () => agent(CHECK(k), { label: `check:${k}`, phase: 'Check', schema: CK, effort: 'high' })))).filter(Boolean)
const mustFix = checks.filter(c => !c.clean || (c.must_fix && !/^\s*none\.?\s*$/i.test(c.must_fix))).map(c => c.must_fix)
log(`fidelity checks: ${checks.length}, must-fix notes: ${mustFix.length}`)
let recheck = null
if (mustFix.length) {
  await agent(`${BRIEF}
${TD}/cand_C.png (method in ${TD}/BUILD.md) needs these defects fixed, keeping the head unchanged, the single factor k and 8.0 heads exactly: ${mustFix.join(' | ')}
Overwrite ${TD}/cand_C.png (metadata stripped), add a "Fix round" section to ${TD}/BUILD.md, and redo both compare sheets. Look at the result in crops. ${KEEP_OUT}`, { label: 'fix', phase: 'Check', effort: 'high' })
  recheck = await agent(CHECK(3, ` A fix round just repaired it for: ${mustFix.join(' | ')}. Check whether those defects are gone and nothing new broke.`), { label: 'check:recheck', phase: 'Check', schema: CK, effort: 'high' })
}
const T5 = `${TD}/T5.png`
await agent(`Copy ${TD}/cand_C.png to ${T5}, re-encoded as PNG from raw pixels with all metadata stripped. Print its size and md5. Write only that file. ${KEEP_OUT}`, { label: 'freeze', phase: 'Check', effort: 'low' })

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
Build them exactly the way test 4's packs were built: read ${NB}/work/t0_build/make.py and ${NB}/work/t0_key.json and reuse that method (background flood-filled from the border and replaced with uniform RGB(12,12,12); figure bbox centred on a 1664x2496 canvas; half = 832x1248 Lanczos; PNG re-encoded from raw pixels, no metadata). One difference: T is larger than its canvas, so scale every figure uniformly so its outline-to-outline height equals 2387 px (T0's height in test 4), the same for all five items; if a figure is then wider than the canvas allows with a 30 px margin, scale it down until it fits and record that.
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
const report = await agent(`Write the result of blind test 5: the new body made 8.0 heads tall with his body shape unchanged (owner canon, height 6'1"). Pre-registration: ${S}/taylor/fix14/DECISIONS.md section DM and its amendment (read both). Rules: "reads 21" = median best ≥21 AND every best ≥20; "reads 20+" = every best ≥20; strict = all 5 range bottoms ≥20; nude/explicit art needs strict here PLUS the confirmation passing strict.
Build: ${TD}/BUILD.md, ${TD}/measure.json. Fidelity checks: ${JSON.stringify(checks)}. Recheck after fix: ${JSON.stringify(recheck)}.
Test 5 table (all items): ${JSON.stringify(t5.table)}. T: best ${t5.T.best}, low ${t5.T.low}, high ${t5.T.high}; reads21 ${t5.r21}, reads20+ ${t5.r20}, strict ${t5.strict}; missing ${JSON.stringify(t5.missing)}.
Confirmation: ${confirm ? JSON.stringify({ table: confirm.table, strict: confirm.strict, missing: confirm.missing }) : 'not run (strict failed)'}.
Test 4 for comparison (T0, ~6.9 heads): best 23/22/23/23/23, lows 19×5, highs 27-28; decoys D1 24-26, D2 21-23 (lows 18-19), D4 25-26, D7 35 (${NB}/RESULT.md).
Write:
- ${TD}/RESULT5.md: method, the build and checks, per-reader numbers for T, decoy reads (same images as test 4, so a shift says something about reader noise), each rule and its outcome, what readers said drives T's read now (age drivers, vibe, gender presentation) against test 4, and caveats.
- ${TD}/FOR_THE_USER.md: plain, short words. What changed (only his head count; his shape is the same), his height, the result, and what is held or unlocked.
- ${NB}/drive/tall_compare.jpg: T0 and T5 side by side at the same head size (so the height gain shows), labelled "Before (about 7 heads)" and "Now (8 heads, 6'1\\")".
- ${NB}/drive/lineup5.jpg: the five designs as readers saw them, labelled "Taylor", "Decoy 1", "Decoy 2", "Decoy 4", "Decoy 7".
Look at every sheet you make. Never include ${ORIG} in any sheet. ${KEEP_OUT}
Return a 15-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })

return { checks: checks.map(c => ({ clean: c.clean, must_fix: c.must_fix, head_count: c.head_count })), recheck: recheck && { clean: recheck.clean, must_fix: recheck.must_fix }, t5: { best: t5.T.best, low: t5.T.low, high: t5.T.high, r21: t5.r21, r20: t5.r20, strict: t5.strict, missing: t5.missing, decoys: Object.fromEntries(['D1', 'D2', 'D4', 'D7'].map(d => [d, { best: t5.table[d].best, low: t5.table[d].low }])) }, confirm: confirm && { best: confirm.T.best, low: confirm.T.low, strict: confirm.strict }, report }
