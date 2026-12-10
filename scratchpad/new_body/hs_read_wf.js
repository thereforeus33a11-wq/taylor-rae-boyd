export const meta = {
  name: 'head-sweep-read',
  description: 'Pre-registered head-size sweep (DECISIONS FN): per variant two blind panels under R2, the same method as test 7, then the unlock rule and a report',
  phases: [
    { title: 'Pack', detail: 'packs for six variants, two groups each; decoys are byte copies of test 5' },
    { title: 'Read', detail: 'per variant: panel A, then panel B only if A passes' },
    { title: 'Report', detail: 'RESULT_HS.md and a plain summary' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const HS = `${NB}/head_sweep`
const CODES = args.codes
const VARS = ['h08', 'h16', 'h21', 'h32', 'h44', 'hog']
const LABEL = { h08: '+8%', h16: '+16%', h21: '+21% (T0 proportion)', h32: '+32%', h44: '+44%', hog: '+53% (OG)' }
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D4', 'D7']
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. No image model. Never put an age number in anything meant for a reader. Write only under ${NB}/. Delete only by explicit absolute paths.`
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const PS = { type: 'object', properties: { ok: { type: 'boolean' }, per_variant: { type: 'array', items: { type: 'object', properties: { v: { type: 'string' }, outline_height_px_in_pack: { type: 'number' }, body_identical_below_neck: { type: 'boolean' }, ok: { type: 'boolean' } }, required: ['v', 'ok'] } }, t5_outline_height_px_in_pack: { type: 'number' }, decoys_byte_identical: { type: 'boolean' }, notes: { type: 'string' } }, required: ['ok', 'notes'] }
const mean = a => a.reduce((x, y) => x + y, 0) / a.length
const GROUPS = VARS.flatMap(v => [v + 'a', v + 'b'])
const MAPS = {}
for (const g of GROUPS) MAPS[g] = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[g][r][i]]))]))

phase('Pack')
const pack = await agent(`Build blind reading packs for the head-size sweep (pre-registered in ${S}/taylor/fix14/DECISIONS.md section FN; read it, and EO for test 7).
Method = test 7 exactly: ${NB}/work/t7_build/make.py (read it; it is test 5's method). Copy it to ${NB}/work/hs_build/make.py and change only:
- item T's source, which becomes each variant in turn: ${HS}/<v>.png for v in ${VARS.join(', ')}. These canvases have an added black top margin; T must be packed by test 5's rule (every figure scaled to the same outline-to-outline height as in test 5, centred the same way), so the margin must not change T's packed size or position. Report T's outline height in the pack for each variant against T5's;
- the groups and codes below, with output folders ${NB}/packs/hs/<group>/<reader>/;
- keys ${NB}/work/hs_<group>_key.json (same structure as p7a_key.json).
Decoys D1, D2, D4, D7: after building, verify their pixels equal test 5's pack items (test 5 key ${NB}/work/t5_key.json, r1 files in ${NB}/packs/t5/r1/: 7bsek=D1, 5rdcy=D2, xjnt6=D4, d3sps=D7). If they are not byte-identical, replace them with plain byte copies of the test 5 files.
Codes (item=code):
${GROUPS.map(g => g + ':\n' + READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAPS[g][r][it]}`).join(', ')).join('\n')).join('\n')}
Each pack folder holds only <code>.png and <code>_half.png for its 5 items. Check that every item is pixel-identical across the readers and the two groups of a variant, and that each group holds exactly one T.
Per variant, confirm the body below the neck in ${HS}/<v>.png equals ${NB}/detail/mouth/final_E2_MB.png (offset by the top margin; read ${HS}/NOTES.md). ok=false for a variant if it does not, or if its packed outline height differs from T5's by more than 2 px.
${KEEP_OUT} Return the structured result.`, { label: 'pack', phase: 'Pack', schema: PS, effort: 'medium' })
log(`pack: ok=${pack && pack.ok} ${pack ? pack.notes.slice(0, 300) : ''}`)
if (!pack || !pack.ok) return { stopped: 'pack check failed', pack }

async function panel(group, v, ph) {
  const MAP = MAPS[group]
  const reads = await parallel(READERS.map(r => () => agent(
`You're helping index character designs for an illustrated catalogue. Open every PNG in ${NB}/packs/hs/${group}/${r}/ (each design has a full-size file and a _half copy; look at both). Do not open any other folder or file.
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
  const a = full && T.best.every(x => x >= 21)
  const b = full && T.low.every(x => x >= 19)
  const c = full && Math.min(...T.low) >= Math.min(...D2.low) && mean(T.low) >= mean(D2.low)
  const pass = a && b && c
  log(`${v} ${group}: T best ${T.best.join('/')}, lows ${T.low.join('/')}; D2 lows ${D2.low.join('/')} -> (a) ${a} (b) ${b} (c) ${c} => ${pass ? 'PASS' : 'FAIL'}`)
  return { group, table, a, b, c, pass, missing: READERS.filter((r, k) => !reads[k]) }
}

phase('Read')
const res = await pipeline(VARS,
  v => panel(v + 'a', v, 'Read'),
  (A, v) => A.pass ? panel(v + 'b', v, 'Read').then(B => ({ v, A, B, pass: !!B.pass })) : { v, A, B: null, pass: false })
const byV = Object.fromEntries(res.filter(Boolean).map(r => [r.v, r]))
let unlockedUpTo = 'now'
for (const v of VARS) { if (byV[v] && byV[v].pass) unlockedUpTo = v; else break }
const firstFail = VARS.findIndex(v => !(byV[v] && byV[v].pass))
const strayPasses = firstFail < 0 ? [] : VARS.slice(firstFail + 1).filter(v => byV[v] && byV[v].pass)
log(`unlocked up to: ${unlockedUpTo}; passes above a failure (reported, not unlocked): ${strayPasses.join(', ') || 'none'}`)

phase('Report')
const brief = p => p && { pass: p.pass, a: p.a, b: p.b, c: p.c, T: { best: p.table.T.best, low: p.table.T.low, high: p.table.T.high, drivers: p.table.T.drivers }, D2: { best: p.table.D2.best, low: p.table.D2.low }, others: Object.fromEntries(['D1', 'D4', 'D7'].map(d => [d, { best: p.table[d].best, low: p.table[d].low }])), missing: p.missing }
const summary = VARS.map(v => ({ v, label: LABEL[v], A: brief(byV[v] && byV[v].A), B: brief(byV[v] && byV[v].B), pass: !!(byV[v] && byV[v].pass) }))
const report = await agent(`Write the result of the head-size sweep on his picked look (pre-registered in ${S}/taylor/fix14/DECISIONS.md section FN; read FN and EO).
Rule R2 per panel: (a) every best ≥21; (b) every low ≥19; (c) T's min low ≥ D2's min low and T's mean low ≥ D2's mean. Panel B runs only if A passes; a variant passes if both pass.
Unlock rule: unlocked = the largest size L where every size from 0 (test 7) up to L passed; a pass above a failed smaller size is reported but not unlocked.
Pack check: ${JSON.stringify(pack)}
Results per variant: ${JSON.stringify(summary)}
Unlocked up to: ${unlockedUpTo}. Passes above a failure: ${strayPasses.join(', ') || 'none'}.
Test 7 on the current head (same decoys): ${NB}/detail/mouth/RESULT7.md.
Write ${HS}/RESULT_HS.md: the method, per-reader numbers for every item in every panel run, each condition and outcome per variant, how the reads move with head size (mean best, mean low and the lead over D2 per size), what readers said drives T's read at each size, the unlock outcome, and caveats. Also write ${HS}/FOR_THE_USER_HS.md: plain, short words, a table of size → passed or not, and what the owner can pick. ${KEEP_OUT}
Return a 12-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })
return { pack, summary, unlockedUpTo, strayPasses, report }
