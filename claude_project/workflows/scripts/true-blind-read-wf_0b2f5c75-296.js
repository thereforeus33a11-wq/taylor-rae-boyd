export const meta = {
  name: 'true-blind-read',
  description: 'A properly blind read of Taylor\'s current, unchanged look: hidden among adult decoys, context-free judges, neutral catalogue questions, pre-registered rule, run once',
  phases: [
    { title: 'Decoys', detail: '7 adult decoy characters in a similar style' },
    { title: 'Pack', detail: '5 coded, shuffled packs' },
    { title: 'Read', detail: '5 context-free catalogue readers' },
    { title: 'Report', detail: 'unblind by the pre-registered rule' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/true_blind`
const TARGET = `${S}/fly_closed/final/clothed_front.png`
const CODES = args.codes                 // reader -> 8 codes; item i gets codes[reader][i]
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']

phase('Decoys')
const decoys = await agent(`Make 7 decoy character images for a blind catalogue read. They hide one existing image among them, so they must look like they belong in the same set.
The existing image (look at it, do not copy it): ${TARGET}. It is a full-body, clothed, cel-shaded anime/cartoon character in a neutral A-pose on a plain light-grey background, 1664x2496.
Make 7 DIFFERENT original characters, each full body head to toe, clothed, standing in the same neutral A-pose (arms a little out from the sides), same plain light-grey background, same clean cel-shaded anime style, similar line weight and colouring, same canvas size and similar figure scale. All are adults, clearly grown. Mix of looks:
- D1: a woman in her late 30s, office blazer and slacks;
- D2: a slim, pretty, femme-presenting man in his late 20s in alt/goth streetwear (dark clothes, piercings, painted nails), short dyed hair;
- D3: a broad man in his 40s in work boots and a flannel;
- D4: a woman in her mid 20s in punk fashion (ripped jeans, band tee, choker);
- D5: a slim androgynous femme-presenting man in his early 30s in a cropped top and wide-leg trousers, long hair;
- D6: a woman in her 50s in a cardigan and long skirt;
- D7: a man in his early 30s in a suit, glasses.
Tool: python3 ${S}/venice_help/turnaround/tools/vimg.py gen (read its source/--help; check "status" before and after). Cap $0.60 for this step; the balance must never drop below $25. Log spend to ${W}/spend.jsonl. Do not reword a prompt to get past a content filter; if one fails, change model or drop that decoy. No text, logos, names or numbers in any image.
Post-process each to match the target: 1664x2496, the same plain background colour as the target (sample it), figure centred at a similar scale, PNG with no metadata. Look at every one next to the target at thumbnail size: if a decoy does not clearly read as a grown adult, or looks like a version of the target character, regenerate or drop it. Write them to ${W}/decoys/D1.png ... D7.png (fewer if dropped) with ${W}/decoys/NOTES.md (prompt, model, what you see). Write only under ${W}/. Never open or use any other image of the target character, and never open anything under ${S}/venice_help/turnaround/final/, adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, nude_*, cb07da2d or /root/.claude/uploads/.
Return which decoys exist, their file paths and spend.`, { label: 'decoys', phase: 'Decoys', effort: 'high' })

phase('Pack')
const MAP = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[r][i]]))]))
const pack = await agent(`Make 5 blind reading packs. Items: T = ${TARGET}; D1..D7 = ${W}/decoys/D1.png ... D7.png (skip any decoy that does not exist).
For every item: same canvas (1664x2496), same plain background colour (use the target's), figure centred, PNG re-encoded with ALL metadata stripped (no text chunks, no ICC names, no original filenames), no labels or text anywhere. Also make a half-size copy of each.
Codes (item=code) per reader:
${READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join('\n')}
Write ${W}/packs/<reader>/<code>.png and <code>_half.png. Nothing else goes in a pack folder (no notes, no QA sheets, no hidden files). Check by pixel hash that each item is identical across readers. Put the unblinded key and a QA sheet at ${W}/work/ (outside packs). Write only under ${W}/. Return the file list per reader and the hash check.`, { label: 'pack', phase: 'Pack', effort: 'medium' })

phase('Read')
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' },
  age_drivers: { type: 'string' } },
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

// unblind by the pre-registered rule
const table = {}
for (const it of ITEMS) table[it] = { best: [], low: [], high: [], drivers: [], role: [], vibe: [] }
READERS.forEach((r, k) => {
  const res = reads[k]; if (!res) return
  const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
  for (const x of res.items) { const it = inv[x.code]; if (!it) continue
    const t = table[it]; t.best.push(x.age_best_guess); t.low.push(x.age_range_low); t.high.push(x.age_range_high)
    t.drivers.push(`${r}: ${x.age_drivers}`); t.role.push(`${r}: ${x.likely_job_or_role}`); t.vibe.push(`${r}: ${x.vibe}`) }
})
const T = table.T
const pass = T.low.length === 5 && T.low.every(v => v >= 20)
log(`Taylor: lows ${T.low.join('/')}, best ${T.best.join('/')} -> ${pass ? 'PASS' : 'FAIL'} (rule: all 5 lows >= 20)`)

phase('Report')
const report = await agent(`Write the result of a pre-registered blind catalogue read. Rule (fixed before the run, applied as is): PASS only if all 5 readers put the low end of the target's apparent-age range at 20 or above. Result by that rule: ${pass ? 'PASS' : 'FAIL'}.
Item T is the target (${TARGET}); D1..D7 are decoys (${W}/decoys/NOTES.md has the age each was drawn to be). Unblinded table: ${JSON.stringify(table)}
Readers that returned nothing: ${READERS.filter((r, k) => !reads[k]).join(', ') || 'none'}. Decoys made: ${decoys}
Write ${W}/RESULT.md: the method (decoys, context-free readers, neutral catalogue questions, no name, age, stakes or "strict"), the per-reader numbers for T, the decoys' reads against the ages they were drawn as (does this style get under-read in general, and by how much), the rule and the result, and what the readers said drives T's age read. Then ${W}/FOR_THE_USER.md in plain short words: how the test was made blind, the numbers, pass or fail, and what it means. Make ${W}/drive/lineup.jpg showing the 8 designs as the readers saw them (clothed, labelled only with plain names like "Taylor", "Decoy 1") and look at it before you finish. Write only under ${W}/. Return RESULT.md's summary in 15 lines.`, { label: 'report', phase: 'Report', effort: 'high' })

return { pass, taylor: T, table, report }
