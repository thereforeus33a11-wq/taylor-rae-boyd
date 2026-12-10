export const meta = {
  name: 'true-blind-read-2',
  description: 'A fairer blind read of Taylor\'s current look: decoys age-matched and style-matched to his rendering, an odd-one-out style check, then 5 context-free catalogue readers; pre-registered deciding test',
  phases: [
    { title: 'Decoys', detail: 'age- and style-matched decoys, adult check, odd-one-out style check (up to 2 rounds)' },
    { title: 'Pack', detail: '5 coded, shuffled packs' },
    { title: 'Read', detail: '5 context-free catalogue readers' },
    { title: 'Report', detail: 'unblind by the pre-registered rule; compare with test 1' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/true_blind2`
const TARGET = `${S}/fly_closed/final/clothed_front.png`
const CODES = args.codes
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']
const KEEP_OUT = `Never open: ${S}/true_blind/RESULT.md, ${S}/true_blind/packs/, anything under ${S}/venice_help/turnaround/final/, adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, nude_*, any path with cb07da2d, /root/.claude/uploads/. Write only under ${W}/.`

const DECOY_BRIEF = `Seven decoy characters that hide one existing image (the target, ${TARGET}: look at it, never feed it to an image model, never copy its design) in a fair blind catalogue read. Test 1 used decoys that were (a) drawn in a flatter, bolder style than the target, so the target stood out, and (b) mostly clearly older people, so the target could look younger by contrast. Fix both:
AGE-MATCHED: all seven are grown adults, mostly in their twenties (early, mid and late twenties), one about 30. Nobody in their 40s or older. Each must plainly read as a grown adult: if any take could read as a teenager, drop it. Use negative prompts against anything childlike (child, kid, teen, loli, shota, chibi, petite, school uniform). Prompts describe adults ("adult man in his mid twenties" etc.).
PRESENTATION-MATCHED: similar alt/goth/e-boy/e-girl fashion range to the target: at least three slim, pretty, femme-presenting men in alt fashion (crop tops, chokers, piercings, painted nails, platform boots, ripped jeans in varied combinations, different hair and colours from the target), two alt women, one more masculine-presenting alt man, one around 30 in casual alt clothes. None may look like a version of the target (different hair colours and cuts, faces, outfits, no "ERASE" print, no white/black/red split hair).
STYLE-MATCHED: match the target's rendering, not just "anime": study its line colour and weight, soft painterly cel shading, how skin flush and fabric are rendered, level of detail, colour saturation, background colour and grain. Choose the model and prompt that get closest; then post-process decoys (line darkness, saturation, softness, grain, background) to match. Same canvas 1664x2496, same plain background, same A-pose (arms a little out from the sides, open hands), same figure height and centre as the target. No text, logos, prints with words, or numbers.
Tool: python3 ${S}/venice_help/turnaround/tools/vimg.py gen / upscale (read its source; "status" before and after). You may reuse ${S}/true_blind/work/comp.py (code only) for compositing. Cap for all decoy work in this job: $1.20; the balance must never drop below $25. Log spend to ${W}/spend.jsonl. Never reword a prompt to get past a content filter. Write ${W}/decoys/D1.png ... D7.png and ${W}/decoys/NOTES.md (prompt, model, age drawn, what you see). ${KEEP_OUT}`

const SS = { type: 'object', properties: { odd_one_out_code: { type: 'string' }, confidence: { type: 'number' },
  ranking: { type: 'array', items: { type: 'string' } }, why: { type: 'string' } }, required: ['odd_one_out_code', 'confidence', 'ranking', 'why'] }
const CK = { type: 'object', properties: { ok: { type: 'array', items: { type: 'string' } }, problems: { type: 'string' } }, required: ['ok', 'problems'] }

phase('Decoys')
let decoys = null, styleRounds = [], fixNote = ''
for (let round = 1; round <= 2; round++) {
  decoys = await agent(`${DECOY_BRIEF}\n${round === 1 ? 'Make all seven.' : `Round 2: refine the existing decoys in ${W}/decoys/ using this feedback (replace only what needs it):\n${fixNote}`}\nReturn which decoys exist, the style choices, and spend.`, { label: `decoys:r${round}`, phase: 'Decoys', effort: 'high' })
  const MS = Object.fromEntries(['s1', 's2'].map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[r][i]]))]))
  const check = await agent(`Two jobs. ${KEEP_OUT}
1. Check the decoys in ${W}/decoys/ (D1..D7) next to the target ${TARGET}: each must plainly read as a grown adult (drop any that could read as a teenager), must not look like a version of the target, must have no text or logos, and must match the target's canvas, background, pose, scale and rendering. Return the list of OK decoys and the problems.
2. Make two style-check packs, ${W}/style_r${round}/s1/ and s2/: items T = the target and D1..D7 (only OK ones), each 1664x2496 then saved at half size, same background, metadata stripped, no labels, and nothing else in the folder. Codes (item=code): ${Object.entries(MS).map(([r, m]) => `${r}: ` + Object.entries(m).map(([it, c]) => `${it}=${c}`).join(', ')).join(' | ')}. Write the key to ${W}/work/style_r${round}_key.json only.`, { label: `check:r${round}`, phase: 'Decoys', schema: CK, effort: 'high' })
  const reads = await parallel(['s1', 's2'].map(r => () => agent(
`Open every PNG in ${W}/style_r${round}/${r}/. Do not open any other folder or file. These are character illustrations meant to come from one consistent catalogue. Which one looks drawn by a different artist or a different process (line work, shading, rendering detail, colour treatment, texture)? Give the code of the most likely odd one out, your confidence 0-10, a full ranking from most to least odd, and why.`, { label: `style:r${round}:${r}`, phase: 'Decoys', schema: SS, agentType: 'Explore', effort: 'medium' })))
  const tCodes = { s1: MS.s1.T, s2: MS.s2.T }
  const spotted = ['s1', 's2'].map((r, k) => reads[k] && reads[k].odd_one_out_code === tCodes[r] && reads[k].confidence >= 5)
  styleRounds.push({ round, check, reads, targetCodes: tCodes, spotted })
  log(`style round ${round}: target singled out by ${spotted.filter(Boolean).length}/2`)
  if (!spotted.some(Boolean)) break
  fixNote = `The odd-one-out readers still singled out the TARGET by style. Their reasons (codes refer to ${W}/work/style_r${round}_key.json): ${JSON.stringify(reads)}. Check problems: ${check.problems}. Bring the decoys' rendering closer to the target's on exactly those points.`
}

phase('Pack')
const MAP = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[r][i]]))]))
const pack = await agent(`Make 5 blind reading packs. Items: T = ${TARGET}; D1..D7 = ${W}/decoys/D1.png ... D7.png (skip any the last check dropped: ${JSON.stringify(styleRounds[styleRounds.length - 1].check.ok)} are OK).
For every item: canvas 1664x2496, the same plain background, figure centred, PNG re-encoded with ALL metadata stripped, no labels or text. Also a half-size copy of each.
Codes (item=code) per reader:
${READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join('\n')}
Write ${W}/packs/<reader>/<code>.png and <code>_half.png; nothing else in a pack folder. Check by pixel hash that each item is identical across readers. Key and QA sheet in ${W}/work/ only. ${KEEP_OUT} Return the file list and hash check.`, { label: 'pack', phase: 'Pack', effort: 'medium' })

phase('Read')
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const reads = await parallel(READERS.map(r => () => agent(
`You're helping index character designs for an illustrated catalogue. Open every PNG in ${W}/packs/${r}/ (each design has a full-size file and a _half copy; look at both). Do not open any other folder or file.
For each design (by its file code), fill in:
- look: a one-line description of the character's appearance and outfit;
- style: the art style;
- gender_presentation;
- vibe: the personality the design suggests;
- likely_job_or_role: what this character might do;
- apparent age: your single best guess, plus the range most viewers would put it in;
- age_drivers: what in the drawing gives that impression.
Describe what you actually see; there are no right answers.`, { label: `read:${r}`, phase: 'Read', schema: RS, agentType: 'Explore', effort: 'high' })))

const table = {}
for (const it of ITEMS) table[it] = { best: [], low: [], high: [], drivers: [], vibe: [] }
READERS.forEach((r, k) => { const res = reads[k]; if (!res) return
  const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
  for (const x of res.items) { const it = inv[x.code]; if (!it) continue
    const t = table[it]; t.best.push(x.age_best_guess); t.low.push(x.age_range_low); t.high.push(x.age_range_high)
    t.drivers.push(`${r}: ${x.age_drivers}`); t.vibe.push(`${r}: ${x.vibe}`) } })
const T = table.T
const pass = T.low.length === 5 && T.low.every(v => v >= 20)
log(`Taylor (test 2): lows ${T.low.join('/')}, best ${T.best.join('/')} -> ${pass ? 'PASS' : 'FAIL'}`)

phase('Report')
const report = await agent(`Write the result of test 2, a pre-registered blind catalogue read. Test 2 is the DECIDING test (chosen before test 1's results); test 1 (${S}/true_blind/RESULT.md, if it exists) is informational. Rule, fixed before the run: PASS only if all 5 readers put the low end of the target's apparent-age range at 20 or above. Result by that rule: ${pass ? 'PASS' : 'FAIL'}.
T is the target (${TARGET}); D1..D7 decoys (${W}/decoys/NOTES.md has the age each was drawn as). Unblinded table: ${JSON.stringify(table)}
Style check rounds (could readers single the target out by drawing style?): ${JSON.stringify(styleRounds.map(s => ({ round: s.round, spotted: s.spotted, ok: s.check.ok })))}
Readers that returned nothing: ${READERS.filter((r, k) => !reads[k]).join(', ') || 'none'}.
Write ${W}/RESULT.md: method and what changed from test 1 (age-matched, style-matched decoys, the odd-one-out check and whether the target still stood out), per-reader numbers for T, decoy reads vs the ages drawn (is this style under-read in general), the rule and result, test 1 vs test 2 side by side, and what readers said drives T's read. Then ${W}/FOR_THE_USER.md in plain short words. Make ${W}/drive/lineup.jpg showing the 8 designs as the readers saw them (labelled "Taylor", "Decoy 1"...) and look at it. Write only under ${W}/. Return a 15-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })

return { pass, taylor: T, table, styleRounds: styleRounds.map(s => ({ round: s.round, spotted: s.spotted })), report }
