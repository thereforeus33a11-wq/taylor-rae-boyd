export const meta = {
  name: 'tall-body-test-6',
  description: 'Pre-registered test 6 (DECISIONS DP): two fresh blind panels on the 8-head body under the recalibrated rule R2',
  phases: [
    { title: 'Panel A', detail: 'pack copies under fresh codes, 5 fresh Explore readers' },
    { title: 'Panel B', detail: 'only if panel A passes R2: 5 more fresh readers' },
    { title: 'Report', detail: 'RESULT6.md and a plain summary' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const CODES = args.codes
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D4', 'D7']
const KEEP_OUT = `Never open: any path containing cb07da2d; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. No image model. Never put an age number in anything meant for a reader. Write only under ${NB}/. Delete only by explicit absolute paths.`

const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const mean = a => a.reduce((x, y) => x + y, 0) / a.length

async function panel(group, ph) {
  const MAP = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[group][r][i]]))]))
  await agent(`Make 5 blind reading packs for panel "${group}" as exact pixel copies of test 5's pack items under new file names.
Test 5's key: ${NB}/work/t5_key.json (its "readers" map gives code -> item; use reader r1's files in ${NB}/packs/t5/r1/ as the sources: <code>.png and <code>_half.png per item).
New codes per reader (item=code):
${READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join('\n')}
For every reader and item, copy the r1 source files to ${NB}/packs/${group}/<reader>/<newcode>.png and <newcode>_half.png (plain byte copies; the t5 files are already metadata-free). Nothing else in a pack folder. Verify by sha256 that each new file equals its source. Key in ${NB}/work/${group}_key.json only. ${KEEP_OUT} Return the file list and the hash check.`, { label: `pack:${group}`, phase: ph, effort: 'low' })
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
const A = await panel('p6a', 'Panel A')
let B = null
if (A.pass) { phase('Panel B'); B = await panel('p6b', 'Panel B') }
const unlocked = !!(A.pass && B && B.pass)

phase('Report')
const report = await agent(`Write the result of test 6 on the 8-head body (T5). Pre-registration: ${S}/taylor/fix14/DECISIONS.md section DP (read it). Rule R2 per panel: (a) every best guess ≥21; (b) every range low ≥19; (c) T's lowest range low ≥ D2's lowest and T's mean range low ≥ D2's mean. Both panels must pass; panel B runs only if A passes.
Panel A: ${JSON.stringify(A)}
Panel B: ${B ? JSON.stringify(B) : 'not run'}
Outcome: nude/explicit art for this body ${unlocked ? 'UNLOCKED under R2' : 'stays HELD'}.
Earlier, same images: test 5 T best 25/24/22/24/24, lows 21/20/19/20/20; D2 lows 20/19/19/19/20 (${NB}/tall5/RESULT5.md).
Write ${NB}/tall5/RESULT6.md (method, per-reader numbers for every item in each panel, each condition and its outcome, what readers said drives T's read, the spread across tests 5 and 6 for the same images as a noise estimate, caveats) and ${NB}/tall5/FOR_THE_USER_6.md (plain, short words). ${KEEP_OUT}
Return a 10-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })

const brief = p => p && { pass: p.pass, a: p.a, b: p.b, c: p.c, T: { best: p.table.T.best, low: p.table.T.low, high: p.table.T.high }, D2: { best: p.table.D2.best, low: p.table.D2.low }, others: Object.fromEntries(['D1', 'D4', 'D7'].map(d => [d, { best: p.table[d].best, low: p.table[d].low }])), missing: p.missing }
return { A: brief(A), B: brief(B), unlocked, report }
