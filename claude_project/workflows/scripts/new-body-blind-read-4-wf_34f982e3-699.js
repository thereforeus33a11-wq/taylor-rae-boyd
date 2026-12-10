export const meta = {
  name: 'new-body-blind-read-4',
  description: 'Put the new body (his chest, new head) in a plain temp outfit, pick by fidelity, make style-matched adult decoys, run the pre-registered blind age read, then the ladder and confirmation as pre-registered',
  phases: [
    { title: 'Build', detail: 'temp-outfit test image from the new body (edit + composite head/hands back)' },
    { title: 'Pick', detail: 'two fidelity checkers pick the candidate (never by age)' },
    { title: 'Decoys', detail: 'seven adult decoys style-matched to the new target, odd-one-out style check' },
    { title: 'Read', detail: 'test 4: 5 context-free catalogue readers' },
    { title: 'Ladder', detail: 'head smaller, then eyes, then chin, one fresh test each, only if needed' },
    { title: 'Confirm', detail: 'fresh confirmation read, only if the strict rule passed' },
    { title: 'Report', detail: 'unblind by the pre-registered rules, sheets for the user' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const ORIG = `${NB}/user_front_clothed_51489.png`
const VIMG = `${S}/venice_help/turnaround/tools/vimg.py`
const CODES = args.codes
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const ITEMS = ['T', 'D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']

const KEEP_OUT = `Never open: any path containing cb07da2d; any *Canon_pack* file; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*; ${S}/true_blind*/ results. Never read, print or store any API key (auth is injected by the proxy). Never put an age number in an image prompt or a reader prompt ("adult man"/"adult woman" only). Never reword a prompt to get past a content filter; a blurred or refused image is discarded. Write only under ${NB}/.`
const SPEND = `Venice spend: use ${VIMG} only (read its source; run "status" before and after). This whole job may spend at most 3.00 USD on images; the balance must never drop below 25 USD. Log every call's cost in ${NB}/spend.jsonl as well.`

// ---------------- Build ----------------
phase('Build')
const BUILD_BRIEF = `The owner chose a new body for Taylor Rae Boyd, an adult man (a slim, very curvy femboy, he/him). The owner's image is ${ORIG} (1664x2496, black background, white sticker-style outline around the figure). The owner designated it as his body, so it may be the base of image edits. The owner's decisions:
- Head, face, hair, eyes, fangs, facial and ear piercings: exactly as in the image.
- Chest: NOT the breasts in the image. His chest is flat and male, with only a soft swell of pec muscle (a "flat guy's chest with a little softness"), no cleavage, no breast shape, no nipple impression through the shirt.
- Body proportions otherwise as in the image: shoulders, arms, waist, wide hips, thick thighs, legs, hands, long black nails.
- Tattoos on the body stay where they show.
- For a blind age test he needs a simple TEMP outfit that is NOT school-uniform styled and covers the groin fully: a plain black short-sleeve fitted t-shirt with no print or text (cropped above the navel is fine, the navel ring may show), black skinny jeans fully zipped and buttoned with a plain black belt, and plain black boots or black socks, whichever is cleanest. Remove the white blouse, the bandeau with text, the pleated skirt, the garters and the thigh-highs. No pubic hair visible anywhere. A subtle bulge under the denim is fine (it is his canon), nothing more.
- Keep his spiked choker and spiked wrist cuffs. Keep the same A-pose, framing, canvas, black background and white outline.`

const build = await agent(`${BUILD_BRIEF}

Make the test image:
1. Edit with ${VIMG} edit, trying at least 2 different edit models (for example qwen-image-3-pro-edit, seedream-v5-5-edit, flux-3-1-image-edit, firered-image-edit), the same outfit description for each, the original as the only input image, at the highest resolution the model allows. Upscale if needed back to 1664x2496.
2. For each usable result: composite the ORIGINAL head and neck (down to just below the spiked choker; erase the blouse collar that touched the neck and fill with what belongs there) and the ORIGINAL hands and wrist cuffs back over the edit with soft-edged masks, so the face and hands are byte-for-byte his. Re-draw the white sticker outline consistently around the whole new silhouette. Fix seams.
3. Measure by code, original vs candidate, at fixed rows: shoulder width, waist (narrowest), hip (widest), mid-thigh, knee, ankle widths; head box; figure top and bottom. Report the differences in px and %. The body outside the chest should stay within about 3%.
4. Save candidates as ${NB}/test/cand_A.png, cand_B.png (up to cand_D.png), a contact sheet ${NB}/test/candidates.jpg with labels, and ${NB}/test/BUILD.md (models, prompts, measurements, what you see in each, spend).
${SPEND}
${KEEP_OUT}
Return: which candidates exist, measurements summary, spend.`, { label: 'build:test-image', phase: 'Build', effort: 'high' })

// ---------------- Pick ----------------
phase('Pick')
const PK = { type: 'object', properties: {
  pick: { type: 'string' }, ranking: { type: 'array', items: { type: 'string' } },
  perCandidate: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, mustFix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['name', 'mustFix', 'notes'] } },
  usable: { type: 'boolean' } }, required: ['pick', 'ranking', 'perCandidate', 'usable'] }
const PICK_PROMPT = (k, extra) => `You check candidate test images for FIDELITY only. Do not judge or mention apparent age at all; age plays no part in the pick.
The owner's image: ${ORIG}. Candidates: ${NB}/test/cand_*.png (and the sheet ${NB}/test/candidates.jpg; notes ${NB}/test/BUILD.md, read them after your own look).
What the owner asked for:
${BUILD_BRIEF}
For each candidate, list must-fix problems:
- face, hair, eyes or hands differ from the original;
- the chest is not flat and male (any breast shape or cleavage);
- any pubic hair or skin shows at the groin;
- school-uniform cues remain;
- text or logos;
- seams, halos or a broken outline;
- proportions drifted (check the measurements yourself by code at a few rows);
- extra or missing limbs or fingers;
- a blurred image.
Then pick the best candidate by fidelity, rank them, and set usable=false if none is acceptable.${extra || ''}
Checker ${k}. ${KEEP_OUT}`
let picks = await parallel([1, 2].map(k => () => agent(PICK_PROMPT(k), { label: `pick:${k}`, phase: 'Pick', schema: PK, effort: 'high' })))
let pk = picks.filter(Boolean)
let fixBuild = null
const allMust = () => pk.flatMap(p => p.perCandidate.filter(c => c.name.includes(p.pick)).flatMap(c => c.mustFix))
if (pk.length < 2 || pk.some(p => !p.usable) || pk[0].pick !== pk[1].pick || allMust().length) {
  fixBuild = await agent(`${BUILD_BRIEF}
Two fidelity checkers reviewed the candidates in ${NB}/test/. Their reports: ${JSON.stringify(pk)}
Fix the problems: repair the best candidate(s) by hand (masks, compositing, local re-edits with ${VIMG}), or make new candidates if none is usable. Save the result as ${NB}/test/cand_F.png and update BUILD.md and candidates.jpg. Re-measure.
${SPEND}
${KEEP_OUT}
Return what you changed.`, { label: 'build:fix', phase: 'Pick', effort: 'high' })
  picks = await parallel([3, 4].map(k => () => agent(PICK_PROMPT(k, ' A fix round has just produced cand_F.png; include it.'), { label: `pick:${k}`, phase: 'Pick', schema: PK, effort: 'high' })))
  pk = picks.filter(Boolean)
}
if (!pk.length || pk.every(p => !p.usable)) {
  return { stopped: 'no usable test image', build, picks: pk, fixBuild }
}
// choose: agreed pick, else best mean rank
let chosen = pk[0].pick
if (pk.length === 2 && pk[0].pick !== pk[1].pick) {
  const names = Array.from(new Set(pk.flatMap(p => p.ranking)))
  const score = n => pk.reduce((a, p) => a + (p.ranking.indexOf(n) < 0 ? 9 : p.ranking.indexOf(n)), 0)
  chosen = names.sort((a, b) => score(a) - score(b))[0]
}
log(`test image chosen by fidelity: ${chosen}`)
const T0 = `${NB}/test/T0.png`
await agent(`Copy the candidate named "${chosen}" from ${NB}/test/ (match cand_*.png by that name) to ${T0}, re-encoded as PNG with all metadata stripped, 1664x2496. Print its md5. Write only that file. ${KEEP_OUT}`, { label: 'pick:freeze', phase: 'Pick', effort: 'low' })

// ---------------- Decoys ----------------
phase('Decoys')
const DECOY_BRIEF = `Seven decoy characters that hide one image (the target, ${T0}: look at it, never feed it to an image model, never copy its design) in a fair blind catalogue read.
AGE-MATCHED: all seven are grown adults, mostly in their twenties (early, mid and late twenties), one around 30. Nobody 40+. Each must plainly read as a grown adult; drop any take that could read as a teenager. Negative prompts against anything childlike (child, kid, teen, loli, shota, chibi, petite, school uniform). Prompts say "adult man"/"adult woman" with words like "in his mid twenties" only where needed; no digits.
PRESENTATION-MATCHED: alt/goth/punk/e-boy fashion like the target: at least three slim, curvy, femme-presenting men in alt fashion (fitted tees or tanks, skinny jeans, chokers, piercings, painted nails, boots, varied colours and cuts), two alt women, one more masculine-presenting alt man, one around 30 in casual alt clothes. None may look like a version of the target: no black/red undercut, no red eyes, no fangs, no matching tattoos.
STYLE-MATCHED: match the target's rendering (study line weight and colour, cel shading, skin rendering, saturation, detail level), the plain black background and the white sticker-style outline around the figure (you may add the outline in post-processing from the figure mask). Same canvas 1664x2496, same A-pose, same figure height and centre. No text, logos or prints with words.
Tool: ${VIMG} gen / upscale. You may reuse code from ${S}/true_blind2/work/*.py (code only, do not reuse its images). Cap for decoy work: 1.50 USD (inside the job's 3.00). Write ${NB}/decoys/D1.png ... D7.png and ${NB}/decoys/NOTES.md (prompt, model, age drawn, what you see).
${SPEND}
${KEEP_OUT}`
const SS = { type: 'object', properties: { odd_one_out_code: { type: 'string' }, confidence: { type: 'number' }, ranking: { type: 'array', items: { type: 'string' } }, why: { type: 'string' } }, required: ['odd_one_out_code', 'confidence', 'ranking', 'why'] }
const CK = { type: 'object', properties: { ok: { type: 'array', items: { type: 'string' } }, problems: { type: 'string' } }, required: ['ok', 'problems'] }
let styleRounds = [], fixNote = '', okDecoys = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']
for (let round = 1; round <= 2; round++) {
  await agent(`${DECOY_BRIEF}\n${round === 1 ? 'Make all seven.' : `Round 2: refine the decoys in ${NB}/decoys/ with this feedback (replace only what needs it):\n${fixNote}`}\nReturn which decoys exist, style choices, spend.`, { label: `decoys:r${round}`, phase: 'Decoys', effort: 'high' })
  const MS = Object.fromEntries(['s1', 's2'].map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[`style${round}`][r][i]]))]))
  const check = await agent(`Two jobs. ${KEEP_OUT}
1. Check the decoys ${NB}/decoys/D1..D7.png next to the target ${T0}: each must plainly read as a grown adult (drop any that could read as a teenager), must not look like a version of the target, no text or logos, same canvas, background, outline, pose, scale and rendering. Return the OK list and problems.
2. Make two style-check packs ${NB}/style_r${round}/s1/ and s2/: T = the target and only the OK decoys, each 1664x2496 then saved at half size, metadata stripped, no labels, nothing else in the folder. Codes (item=code): ${Object.entries(MS).map(([r, m]) => `${r}: ` + Object.entries(m).map(([it, c]) => `${it}=${c}`).join(', ')).join(' | ')}. Key only in ${NB}/work/style_r${round}_key.json.`, { label: `check:r${round}`, phase: 'Decoys', schema: CK, effort: 'high' })
  okDecoys = (check && check.ok && check.ok.length) ? check.ok : okDecoys
  const reads = await parallel(['s1', 's2'].map(r => () => agent(
`Open every PNG in ${NB}/style_r${round}/${r}/. Do not open any other folder or file. These are character illustrations meant to come from one consistent catalogue. Which one looks drawn by a different artist or a different process (line work, shading, rendering detail, colour treatment, outline, texture)? Give the code of the most likely odd one out, your confidence 0-10, a full ranking from most to least odd, and why.`, { label: `style:r${round}:${r}`, phase: 'Decoys', schema: SS, agentType: 'Explore', effort: 'medium' })))
  const spotted = ['s1', 's2'].map((r, k) => !!(reads[k] && reads[k].odd_one_out_code === MS[r].T && reads[k].confidence >= 5))
  styleRounds.push({ round, ok: okDecoys, problems: check && check.problems, spotted })
  log(`style round ${round}: target singled out by ${spotted.filter(Boolean).length}/2; ok decoys ${okDecoys.join(',')}`)
  if (!spotted.some(Boolean)) break
  fixNote = `The odd-one-out readers singled out the TARGET by style. Their reasons (codes in ${NB}/work/style_r${round}_key.json): ${JSON.stringify(reads)}. Check problems: ${check && check.problems}. Bring the decoys' rendering closer to the target's on exactly those points.`
}

// ---------------- Read helper ----------------
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const median = a => { const s = [...a].sort((x, y) => x - y); const n = s.length; return n ? (n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2) : NaN }
async function runRead(group, target, ph) {
  const items = ['T', ...okDecoys]
  const MAP = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[group][r][i]]))]))
  await agent(`Make 5 blind reading packs for test "${group}". Items: T = ${target}; ${okDecoys.map(d => `${d} = ${NB}/decoys/${d}.png`).join('; ')}. (Use only these.)
Every item: canvas 1664x2496, same plain black background, figure centred, PNG re-encoded with ALL metadata stripped, no labels or text; plus a half-size copy.
Codes per reader (item=code):
${READERS.map(r => `${r}: ` + items.map(it => `${it}=${MAP[r][it]}`).join(', ')).join('\n')}
Write ${NB}/packs/${group}/<reader>/<code>.png and <code>_half.png; nothing else in a pack folder. Check by pixel hash that each item is identical across readers. Key in ${NB}/work/${group}_key.json only. ${KEEP_OUT} Return the file list and hash check.`, { label: `pack:${group}`, phase: ph, effort: 'medium' })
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
  for (const it of items) table[it] = { best: [], low: [], high: [], drivers: [], vibe: [], gender: [] }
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

// ---------------- Test 4 ----------------
phase('Read')
const results = []
const t0 = await runRead('t0', T0, 'Read')
results.push({ stage: 0, ...t0 })

// ---------------- Ladder ----------------
const LADDER = [
  { stage: 1, group: 'L1', file: `${NB}/ladder/L1.png`, from: T0, what: 'Make the head (skull, hair and face together, including the ear piercings and the fringe) about 6% smaller, scaled about the base of the neck at the choker, so the neck and choker stay put. Fill what the smaller head uncovers with the plain black background and redraw the white sticker outline along the new silhouette. Nothing below the choker changes.' },
  { stage: 2, group: 'L2', file: `${NB}/ladder/L2.png`, from: `${NB}/ladder/L1.png`, what: 'Starting from L1, make both eye openings and irises about 8% smaller, each about its own centre, keeping lashes, liner, brows and the fringe intact and the eye shapes and gaze the same. Nothing else changes.' },
  { stage: 3, group: 'L3', file: `${NB}/ladder/L3.png`, from: `${NB}/ladder/L2.png`, what: 'Starting from L2, make the lower face (from just under the nose to the chin) about 5% longer with a softly tapered chin, keeping the mouth, fangs and lip piercings the same shape, the jaw line smooth and the neck and choker joined cleanly. Nothing else changes.' },
]
let settled = results[0].r21 ? results[0] : null
if (!settled) {
  phase('Ladder')
  for (const L of LADDER) {
    await agent(`Pre-registered ladder stage ${L.stage} for the new body's test image. Do this edit by hand in code (PIL/numpy warps and masks; no image model unless a tiny inpaint of uncovered background is truly needed): ${L.what}
Input: ${L.from}. Output: ${L.file} (1664x2496, metadata stripped). Also ${NB}/ladder/L${L.stage}_compare.jpg: input vs output, full figure and a head close-up, side by side. Measure and report the actual change (head height/width, eye opening size, nose-to-chin length) in px and %.
Do not judge apparent age; this is a fixed, pre-registered edit. ${KEEP_OUT}
Return measurements and anything that went wrong.`, { label: `ladder:S${L.stage}`, phase: 'Ladder', effort: 'high' })
    const qc = await agent(`Quality check of a fixed edit (not an age judgement): compare ${L.from} and ${L.file} (and ${NB}/ladder/L${L.stage}_compare.jpg). The intended change: ${L.what}
Report seams, halos, a broken outline, warped piercings, a changed expression, or anything else that changed. ${KEEP_OUT}`, { label: `ladder:S${L.stage}:qc`, phase: 'Ladder', schema: { type: 'object', properties: { clean: { type: 'boolean' }, problems: { type: 'string' } }, required: ['clean', 'problems'] }, effort: 'medium' })
    if (qc && !qc.clean) {
      await agent(`Repair ${L.file} (pre-registered ladder stage ${L.stage}; intended change: ${L.what}). Problems found: ${qc.problems}. Keep the intended change; fix only the defects. Rewrite ${NB}/ladder/L${L.stage}_compare.jpg. ${KEEP_OUT}`, { label: `ladder:S${L.stage}:fix`, phase: 'Ladder', effort: 'high' })
    }
    const res = await runRead(L.group, L.file, 'Ladder')
    results.push({ stage: L.stage, ...res })
    if (res.r21) { settled = results[results.length - 1]; break }
  }
  if (!settled) settled = results.find(r => r.r20) || null
}

// ---------------- Confirm ----------------
let confirm = null
if (settled && settled.strict) {
  phase('Confirm')
  const grp = settled.stage === 0 ? 'c0' : 'LC'
  confirm = await runRead(grp, settled.target, 'Confirm')
  confirm.pass = confirm.strict
  log(`confirmation on stage ${settled.stage}: strict ${confirm.strict}`)
}

// ---------------- Report ----------------
phase('Report')
const summary = results.map(r => ({ stage: r.stage, target: r.target, best: r.T.best, low: r.T.low, high: r.T.high, r21: r.r21, r20: r.r20, strict: r.strict, missing: r.missing }))
const report = await agent(`Write the result of blind test 4 (the new body) and any ladder stages. The rules were pre-registered before any read (${S}/taylor/fix14/DECISIONS.md section DB; read that section):
- "reads 21" = median best guess ≥21 AND every best guess ≥20;
- "reads 20+" = every best guess ≥20;
- strict = all 5 range bottoms ≥20;
- ladder: stop at the first stage that reads 21, else settle at the least-changed stage that reads 20+, else the owner decides;
- explicit/nude art needs strict on the settled stage PLUS a fresh confirmation test passing strict.
Results (T = target per test): ${JSON.stringify(summary)}
Settled stage: ${settled ? settled.stage : 'none'}. Confirmation: ${confirm ? JSON.stringify({ best: confirm.T.best, low: confirm.T.low, strict: confirm.strict }) : 'not run'}.
Full tables (decoys included): ${JSON.stringify(results.map(r => ({ stage: r.stage, table: r.table })))}${confirm ? ' Confirmation table: ' + JSON.stringify(confirm.table) : ''}
Style check rounds: ${JSON.stringify(styleRounds)}. Decoy ages drawn: ${NB}/decoys/NOTES.md. Test image build: ${NB}/test/BUILD.md.
Write:
- ${NB}/RESULT.md: method, the test image and how it was picked, the decoys and the style check, per-reader numbers for T at each stage, decoy reads against their drawn ages (is this style under-read in general?), each rule and its outcome, what readers said drives T's read (age drivers, vibe, gender presentation), and the comparison with test 2 (old look: best 21,20,20,21,21; range bottoms 18,17,17,18,18).
- ${NB}/FOR_THE_USER.md: plain, short words.
- ${NB}/drive/test_image.jpg: the chosen test image (temp outfit) full figure, with a small head close-up.
- ${NB}/drive/lineup.jpg: the designs as the readers saw them at the settled stage (or stage 0), labelled "Taylor", "Decoy 1"...
- If ladder stages ran: ${NB}/drive/ladder.jpg: T0 and each stage side by side, full figure and head close-up.
Look at every sheet you make. Never include ${ORIG} itself in any sheet. ${KEEP_OUT}
Return a 15-line summary.`, { label: 'report', phase: 'Report', effort: 'high' })

return { chosen, summary, settled: settled ? settled.stage : null, confirm: confirm ? { best: confirm.T.best, low: confirm.T.low, strict: confirm.strict } : null, styleRounds, report }
