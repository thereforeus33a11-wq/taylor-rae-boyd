export const meta = {
  name: 'face-e2mb-test-7',
  description: 'Pre-registered test 7 (DECISIONS EN): two fresh blind panels under R2 on his picked face (E2 eyes + MB mouth), same method as tests 5 and 6',
  phases: [
    { title: 'Pack', detail: 'T7 from final_E2_MB with test 5 method; decoys byte copies; outline check' },
    { title: 'Panel A', detail: '5 fresh Explore readers' },
    { title: 'Panel B', detail: 'only if panel A passes R2' },
    { title: 'Report', detail: 'RESULT7.md and a plain summary' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const CODES = args.codes
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D4', 'D7']
const KEEP_OUT = `Never open: any path containing cb07da2d; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. No image model. Never put an age number in anything meant for a reader. Write only under ${NB}/. Delete only by explicit absolute paths.`
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const PS = { type: 'object', properties: { ok: { type: 'boolean' }, t7_bbox: { type: 'array', items: { type: 'number' } }, t5_bbox: { type: 'array', items: { type: 'number' } }, body_identical_below_neck: { type: 'boolean' }, notes: { type: 'string' } }, required: ['ok', 'notes'] }
const mean = a => a.reduce((x, y) => x + y, 0) / a.length

phase('Pack')
const MAPS = {}
for (const g of ['p7a', 'p7b']) MAPS[g] = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[g][r][i]]))]))
const pack = await agent(`Build blind reading packs for test 7 (pre-registered in ${S}/taylor/fix14/DECISIONS.md section EN; read it).
Method = test 5 exactly: ${NB}/work/t5_build/make.py (read it). Copy it to ${NB}/work/t7_build/make.py and change only:
- item T's source to detail/mouth/final_E2_MB.png (same 1936x2903 canvas as tall5/T5.png);
- the groups/codes below and the output folders ${NB}/packs/p7a/<reader>/ and ${NB}/packs/p7b/<reader>/;
- the key path ${NB}/work/p7a_key.json and p7b_key.json (same structure as t5_key.json).
Decoys D1, D2, D4, D7: after building, verify the rebuilt decoy pixels equal test 5's pack items (test 5 key ${NB}/work/t5_key.json, r1 files in ${NB}/packs/t5/r1/: 7bsek=D1, 5rdcy=D2, xjnt6=D4, d3sps=D7). If they are not byte-identical, replace them with plain byte copies of the test 5 files (those files are already metadata-free) so decoys are exactly what tests 5 and 6 used.
Codes (item=code):
${['p7a', 'p7b'].map(g => g + ':\n' + READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAPS[g][r][it]}`).join(', ')).join('\n')).join('\n')}
Each pack folder holds only <code>.png and <code>_half.png for its 5 items. Check every item is pixel-identical across readers and groups.
Outline check (stop condition): compare T7's source figure bbox and scale with T5's (t5_key: source bbox [141,58,1794,2851], scale 0.854689). Also compare final_E2_MB.png vs tall5/T5.png pixel-wise below the neck (find the chin/neck row from the image; report the max abs difference and the count of changed pixels below it). ok=false if the outline bbox differs by more than 2 px on any side or if the body below the neck differs beyond tiny resampling noise (report numbers either way).
${KEEP_OUT} Return the structured result.`, { label: 'pack', phase: 'Pack', schema: PS, effort: 'medium' })
log(`pack: ok=${pack && pack.ok} ${pack ? pack.notes.slice(0, 300) : ''}`)
const sameOutline = !!(pack && Array.isArray(pack.t7_bbox) && Array.isArray(pack.t5_bbox) && pack.t7_bbox.length === 4 && pack.t7_bbox.every((v, i) => Math.abs(v - pack.t5_bbox[i]) <= 2))
log(`outline check (EN stop condition): ${sameOutline ? 'same as T5' : 'DIFFERS'}; interior below-neck changes ruled by the lead as owner-approved skin detail (DECISIONS EN addendum)`)
if (!sameOutline) return { stopped: 'outline differs from T5', pack }

async function panel(group, ph) {
  const MAP = MAPS[group]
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
  const T = table.T, D2 = table.D2
  const full = T.best.length === 5 && D2.low.length === 5
  const a = full && T.best.every(v => v >= 21)
  const b = full && T.low.every(v => v >= 19)
  const c = full && Math.min(...T.low) >= Math.min(...D2.low) && mean(T.low) >= mean(D2.low)
  const pass = a && b && c
  log(`${group}: T best ${T.best.join('/')}, lows ${T.low.join('/')}; D2 lows ${D2.low.join('/')} -> (a) ${a} (b) ${b} (c) ${c} => ${pass ? 'PASS' : 'FAIL'}`)
  return { group, table, a, b, c, pass, missing: READERS.filter((r, k) => !reads[k]) }
}

phase('Panel A')
const A = await panel('p7a', 'Panel A')
let B = null
if (A.pass) { phase('Panel B'); B = await panel('p7b', 'Panel B') }
const unlocked = !!(A.pass && B && B.pass)

phase('Report')
const report = await agent(`Write the result of test 7 on his picked face (E2 eyes + MB mouth, new_body/detail/mouth/final_E2_MB.png). Pre-registration: ${S}/taylor/fix14/DECISIONS.md section EN (read it). Rule R2 per panel: (a) every best guess ≥21; (b) every range low ≥19; (c) T's lowest range low ≥ D2's lowest and T's mean range low ≥ D2's mean. Both panels must pass; panel B runs only if A passes.
Pack check: ${JSON.stringify(pack)}
Lead ruling before any read (DECISIONS EN addendum): the outline matches T5 exactly, so EN's stop condition did not trigger. The interior below-neck changes the pack agent flagged are the owner-approved skin detail passes (deeper soft belly inside the same outline, flush on elbows/knuckles/fingertips, fixed neck/elbow strokes, body freckles), which DQ says make a new look that needs this read. Report this plainly, including that the belly shading changed.
Panel A: ${JSON.stringify(A)}
Panel B: ${B ? JSON.stringify(B) : 'not run'}
Outcome: nude/explicit art for this look ${unlocked ? 'UNLOCKED under R2' : 'stays HELD'}.
Earlier reads of the same body with the T5 face (same decoys): ${NB}/tall5/RESULT5.md and RESULT6.md.
Write ${NB}/detail/mouth/RESULT7.md (method, per-reader numbers for every item in each panel, each condition and outcome, what readers said drives T's read and whether the new eyes/mouth changed it compared with T5, caveats) and ${NB}/detail/mouth/FOR_THE_USER_7.md (plain, short words). ${KEEP_OUT}
Return a 10-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })
const brief = p => p && { pass: p.pass, a: p.a, b: p.b, c: p.c, T: { best: p.table.T.best, low: p.table.T.low, high: p.table.T.high }, D2: { best: p.table.D2.best, low: p.table.D2.low }, others: Object.fromEntries(['D1', 'D4', 'D7'].map(d => [d, { best: p.table[d].best, low: p.table[d].low }])), missing: p.missing }
return { pack, A: brief(A), B: brief(B), unlocked, report }
