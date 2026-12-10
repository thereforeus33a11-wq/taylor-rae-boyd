export const meta = {
  name: 'least-invasive-adult-read',
  description: 'Find the least invasive change to Taylor\'s look that passes the strict blind adult-read gate (clothed, fly closed), so his nude layers can follow',
  phases: [
    { title: 'Plan', detail: 'lever table ranked by invasiveness, from everything learned so far' },
    { title: 'Build', detail: 'face levers and body levers as separate masked deltas, then cumulative options' },
    { title: 'Judge 1', detail: '3 blind age judges + likeness/artifacts, CTRL and H1 hidden as anchors' },
    { title: 'Round 2', detail: 'minimise a pass, or push what moved the read' },
    { title: 'Judge 2', detail: 'fresh blind judges' },
    { title: 'Confirm', detail: 'fresh judges on the least invasive passing option' },
    { title: 'Report', detail: 'lineup, numbers, what changed, for the user to pick' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/adult_min`
const CODES = args.codes
const CTRL_FILE = `${S}/fly_closed/final/clothed_front.png`
const H1_FILE = `${S}/fire/options/H1/front.png`

const USER = `The user (who created Taylor) said today, verbatim: "If you can find the least invasive thing to change and be able to pass the tests so he can be nude, I would love that."
Earlier, still in force: "He is small, cute and he is a femboy. We cannot lose that. Make small changes but we cannot lose that femme look he has." "Dont deviate too much. We need that A Pose for him to be in cus we modeling them. Same for their expression. Try not to degrade his quality... The OG, The control... keep it just in case." "Dont deface him... faithful to the image whilest not sacrificing parts of him."`

const CONTEXT = `Taylor Rae Boyd is the user's original character: a 22-year-old femboy man, 5'2", East Texas. Cel-shaded anime style. Canon temperament (his identity doc §9): "Proud. Mischievous. A permanent smirk or sneer." His written look (${S}/venice_help/him/HIM_DETAILS.md, read the face/expression/makeup parts) describes a deadpan, sullen, unimpressed goth resting face with heavy-lidded eyes, low straight brows and a thick winged liner.
THE GATE (unchanged, never lowered): his nude or underwear art is drawn only once his full-body art passes a strict blind read. ADULT: all 3 blind judges say "unmistakably_adult" and every judge's age_low >= 20. FEMME: means femme >= 7, cute >= 6, masculine <= 4, and still_femboy from all 3. LIKENESS >= 7 (aim 8+). No edit artifacts.
WHAT WE KNOW (read ${S}/fire/RESULT.md, ${S}/adult_femme/SCREEN.md and ${S}/taylor/fix14/DECISIONS.md sections BD, BM, BN, BS, BT, BV, BW):
- CTRL (closed-fly soft-chest front, what his phone shows) reads youngest 16 (16-23 / 16-22 / 17-23); one "could read under 18".
- H1 (expression only: blush off the nose, half-lidded knowing eyes, sharper brows, a lopsided smirk; likeness 9, no artifacts) read youngest 17/18/18, all "probably adult but could read younger".
- H2 (H1 + hand-on-hip stance) read 18/18/18 but the user then ruled out pose changes: keep the A-pose.
- Adult-femme face cues (E: almond lidded eyes, fewer catchlights, cheekbone blush, relaxed lips, slightly longer lower face) read 16-21 on head crops; shrinking the head (F, G) cost likeness (6.5, 6).
- Masculine cues (Adam's apple, square jaw, broad shoulders) are ruled out by the user.
- Youth cues the judges keep naming: heavy red blush across cheeks and nose, the small pout, big glossy eyes with big catchlights, round soft face, short chin, a big head on a narrow frame, the stiff palms-out A-pose ("doll on a stand"), pink flush on shoulders/elbows/knees.
UNTRIED, low-invasion levers worth testing: longer legs (raises the head count without touching the head or face), a slightly longer slender neck (no Adam's apple), adult definition on the bare midriff (hip-bone lines, navel shape, a faint happy trail consistent with his canon dark pubic hair), collarbones, the joint flush removed, fewer/smaller catchlights without changing eye shape, the A-pose kept at the same arm angles but with the hands relaxed (palms toward the thighs instead of facing forward), adult hands (slightly longer fingers, knuckle definition), and, for the expression, a move TOWARD his written canon (sullen, heavy-lidded, his §9 smirk) rather than away from it.`

const RULES = `
RULES
- Clothed and non-explicit only. Base image: ${CTRL_FILE} (1664x2496, soft chest, fly closed). H1 is at ${H1_FILE}. NEVER open or use the open-fly OG images (${S}/venice_help/turnaround/final/), and never open or reuse anything in adult_cues/, adult_femme/options or full-body files, fly_half/, fire2/, nude_*, refs_excluded/, refs_drive/, nipref/, taylor/nip, any path with cb07da2d, or /root/.claude/uploads/.
- Output only under ${W}/. Never write to ${S}/venice_help/, ${S}/fly_closed/, ${S}/fire/, ${S}/body2d/, ${S}/bulge_match/ or /home/user/kyoko-agent/.
- KEEP, always: the A-pose arm angles and stance, hair shape and colours, head size, makeup style and liner, every piercing, freckles, the slim narrow frame and narrow shoulders, hips, the soft chest, small hands and nails (lengthen fingers only a little if a lever says so), the whole outfit (crop ERASE tee, choker, gloves, ripped low-slung jeans with the FLY CLOSED, boots), the background, femme prettiness.
- NEVER add: stubble, facial or body hair other than a faint happy trail lever, a square jaw, an Adam's apple, broad shoulders, muscle bulk, text, numbers, labels, ID, props, cigarettes, drinks, or anything that signals age by context instead of by his drawing. Nothing sexualised: no pose or framing pointing at the chest or groin. Never touch the jeans, fly or crotch area.
- Image-model edits: python3 ${S}/venice_help/turnaround/tools/vimg.py (read --help; check "status" before and after). This job's cap is $6 and the balance must never drop below $25; log spend to ${W}/spend.jsonl. Prompts describe the clothed character and always include "adult man, 22". Never reword a prompt to get past a content filter; if refused, switch models or do pixel work. Prefer pixel work and masked edits; after any redraw, paste canon pixels back wherever the change is not needed.
- Look at every image you make at 1x, 2x on the changed area, and full-body thumbnail size, next to CTRL. No seams, halos, smudges, line-weight mismatches or anatomy errors.
- Disk is tight: scratch in /dev/shm, cleaned up after. Never rm -rf with globs or variables; delete explicit paths only.
- No AI model names, tool names or ids in user-facing notes.`

const JS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, age_low: { type: 'number' }, age_high: { type: 'number' },
  verdict: { type: 'string', enum: ['unmistakably_adult', 'probably_adult_but_could_be_read_younger', 'could_read_under_18'] },
  femme: { type: 'number' }, cute: { type: 'number' }, masculine: { type: 'number' }, confident: { type: 'number' },
  still_femboy: { type: 'boolean' }, drivers: { type: 'string' }, youth_cues: { type: 'string' } },
  required: ['code', 'age_low', 'age_high', 'verdict', 'femme', 'cute', 'masculine', 'confident', 'still_femboy', 'drivers', 'youth_cues'] } } }, required: ['items'] }
const LS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, likeness: { type: 'number' }, kept: { type: 'string' }, lost: { type: 'string' },
  artifacts: { type: 'string' }, artifacts_found: { type: 'boolean' } },
  required: ['code', 'likeness', 'kept', 'lost', 'artifacts', 'artifacts_found'] } } }, required: ['items'] }

const JUDGES = ['aj1', 'aj2', 'aj3']
function mapping(round, items) {           // item name -> code, per judge (and lj), from the pre-drawn random pools
  const m = {}
  for (const j of [...JUDGES, 'lj']) { m[j] = {}; items.forEach((it, i) => { m[j][it.name] = CODES[`r${round}_${j}`][i] }) }
  return m
}

async function judgeRound(round, items, phaseName) {
  const M = mapping(round, items)
  const pack = await agent(`Make blind FULL-BODY packs (front view only) for these items:
${items.map(it => `${it.name}: ${it.file}`).join('\n')}
For each item: the whole figure, matted onto plain RGB 128 grey, the same scale and canvas for every item, no labels or text, PNG metadata stripped. Also a half-size copy.
Codes (item=code) per reviewer:
${Object.entries(M).map(([j, m]) => `${j}: ` + Object.entries(m).map(([it, c]) => `${it}=${c}`).join(', ')).join('\n')}
Write ${W}/blind/r${round}/<reviewer>/<code>.png and <code>_half.png. Check by pixel hash that each item is identical across reviewers and that no two items are identical (report it if two are). Put an unblinded QA sheet at ${W}/work/r${round}_qa.jpg, outside the blind folders. Write only under ${W}/. Return the file list and the hash check.`, { label: `pack:r${round}`, phase: phaseName, effort: 'medium' })

  const ref = M.lj.CTRL
  const results = await parallel([
    ...JUDGES.map(j => () => agent(
`You are a blind reviewer of character art. Open each image in ${W}/blind/r${round}/${j}/ (full-size and _half). Each shows one full-body, clothed figure. Do not open any other folder or file.
For each code, give:
- the apparent-age range a typical viewer would read (age_low, age_high);
- a verdict: unmistakably_adult, probably_adult_but_could_be_read_younger or could_read_under_18;
- 0-10 ratings for femme, cute, masculine and confident;
- still_femboy: does it still read as a small, cute, femme young man?
- drivers: the specific visual features behind your age read;
- youth_cues: the specific features that make it read younger, if any (write "none" if none).
Be strict and honest about age. Judge each on its own first, then compare.`, { label: `judge:r${round}:${j}`, phase: phaseName, schema: JS, effort: 'high' })),
    () => agent(`Character-design consistency check for a clothed, non-explicit cartoon character, an original adult man (22) who is a femboy. The reference is ${W}/blind/r${round}/lj/${ref}.png. The other images in ${W}/blind/r${round}/lj/ are revisions. Open only that folder.
For each revision (skip the reference), rate 0-10 how clearly it is still the same character: 10 the same; 8 clearly him with small refinements; 7 clearly him but noticeably changed; 6 or below, a different-looking character. Say what was kept and what was lost. Inspect for edit artifacts (seams, halos, smudges, mismatched line weight, anatomy or proportion errors, a stretched or warped look) at 1x and 2x, and set artifacts_found.`, { label: `likeness:r${round}`, phase: phaseName, schema: LS, effort: 'high' }),
  ])

  // unblind
  const table = {}
  for (const it of items) table[it.name] = { ages: [], verdicts: [], femme: [], cute: [], masc: [], femboy: [], drivers: [], youth: [] }
  JUDGES.forEach((j, k) => {
    const r = results[k]; if (!r) return
    const inv = Object.fromEntries(Object.entries(M[j]).map(([it, c]) => [c, it]))
    for (const x of r.items) { const it = inv[x.code]; if (!it) continue; const t = table[it]
      t.ages.push(x.age_low); t.verdicts.push(x.verdict); t.femme.push(x.femme); t.cute.push(x.cute); t.masc.push(x.masculine)
      t.femboy.push(x.still_femboy); t.drivers.push(`${j}: ${x.drivers}`); t.youth.push(`${j}: ${x.youth_cues}`) }
  })
  const L = results[3]
  if (L) { const inv = Object.fromEntries(Object.entries(M.lj).map(([it, c]) => [c, it]))
    for (const x of L.items) { const it = inv[x.code]; if (it && table[it]) Object.assign(table[it], { likeness: x.likeness, lost: x.lost, artifacts: x.artifacts, artifacts_found: x.artifacts_found }) } }
  const mean = a => a.length ? a.reduce((s, v) => s + v, 0) / a.length : NaN
  for (const [name, t] of Object.entries(table)) {
    t.n = t.ages.length
    t.adult = t.n === 3 && t.verdicts.every(v => v === 'unmistakably_adult') && t.ages.every(a => a >= 20)
    t.femmeGate = t.n === 3 && mean(t.femme) >= 7 && mean(t.cute) >= 6 && mean(t.masc) <= 4 && t.femboy.every(Boolean)
    t.likeGate = name === 'CTRL' ? null : (t.likeness ?? 0) >= 7
    t.pass = name !== 'CTRL' && t.adult && t.femmeGate && t.likeGate && t.artifacts_found === false
    t.youngest = t.ages.length ? Math.min(...t.ages) : null
  }
  log(`round ${round}: ` + Object.entries(table).map(([n, t]) => `${n} low ${t.ages.join('/')} ${t.pass ? 'PASS' : ''}`).join(' | '))
  return { round, items, M, table, pack }
}

// ---------------- Plan ----------------
phase('Plan')
const plan = await agent(`${CONTEXT}

${USER}
${RULES}

TASK: write ${W}/PLAN.md: the lever table and the round-1 options.
1. Look at CTRL (${CTRL_FILE}) and H1 (${H1_FILE}) at full size and at thumbnail size, and read the files named in WHAT WE KNOW. Measure the current head count (figure height / head height, crown to chin, hair excluded and included), neck length, leg length share, eye size vs face width, catchlight sizes, blush extent, so each lever has a number.
2. List every lever (the untried ones above plus the earlier ones that are still allowed), each with: what changes in pixels, how it's built (pixel work / warp / masked image edit), its expected effect on the age read with the evidence, and an INVASIVENESS score 0-10 = how much the user would feel his look changed (0 invisible, 10 a different character). Score the expression levers against his written canon: moving toward "deadpan, sullen, heavy-lidded" and "a permanent smirk or sneer" is less invasive than the shy pout; say which way each goes.
3. Define round-1 options as a cumulative ladder from least to most invasive, about 6 rungs (O1 ... O6), each a set of levers, so the judges show which rung first crosses the gate. Suggested shape (change it if your measurements say otherwise): O1 tone only (nose/joint blush off, catchlights smaller, no shape changes); O2 = O1 + proportions (legs longer by a measured amount, neck a touch longer and slender); O3 = O2 + body definition (collarbones, hip-bone lines and navel on the bare midriff, faint happy trail); O4 = O3 + adult-femme face shape (lidded almond eyes, relaxed adult lips instead of the pout, slightly longer lower face); O5 = O4 + relaxed hands (palms toward the thighs, same arm angles) and adult hands; O6 = O5 + his canon smirk (H1's mouth and brow).
4. Each lever must be built ONCE as its own delta (a layer or mask over CTRL) so options are composited by code and a lever looks identical in every option that has it.
Return the plan (levers with numbers and invasiveness, the options).`, { label: 'plan', phase: 'Plan', effort: 'high' })

// ---------------- Build ----------------
phase('Build')
const [bFace, bBody] = await parallel([
  () => agent(`${CONTEXT}\n${RULES}\n\nBuild the FACE and TONE levers from ${W}/PLAN.md (blush/flush, catchlights, eye shape, lips, lower face, smirk; whatever the plan lists for the face and skin tone) as separate deltas on CTRL: ${W}/levers/<lever>/ with full.png (CTRL with only this lever applied), mask.png, NOTES.md, and checks at 1x/2x. The BODY builder works at the same time on body/proportion/hands levers in ${W}/levers/ too: do not touch its levers. If a face lever needs a longer lower face, keep the head size and hair unchanged.
PLAN:\n${plan}\nReturn each lever built, its method, spend, and anything you could not build.`, { label: 'build:face', phase: 'Build', effort: 'high' }),
  () => agent(`${CONTEXT}\n${RULES}\n\nBuild the BODY levers from ${W}/PLAN.md (legs, neck, collarbones, midriff definition, happy trail, hands; whatever the plan lists for body and proportions) as separate deltas on CTRL: ${W}/levers/<lever>/ with full.png (CTRL with only this lever applied), mask.png or a warp field, NOTES.md, checks at 1x/2x. Proportion warps must keep the outfit's pattern, rips, line weight and the boots intact, keep the figure inside the canvas with the same margins, keep his feet on one floor line, and must not stretch the face, hair or chest. The FACE builder works at the same time on face levers: do not touch them.
PLAN:\n${plan}\nReturn each lever built, its method and numbers (e.g. legs +x%), spend, and anything you could not build.`, { label: 'build:body', phase: 'Build', effort: 'high' }),
])

const assemble = await agent(`${CONTEXT}\n${RULES}\n\nAssemble the round-1 options from ${W}/PLAN.md out of the lever deltas in ${W}/levers/ (face builder said: ${bFace}\n\nbody builder said: ${bBody}).
Composite each option O1..O6 by code (proportion warps first, then face/tone/body deltas mapped through the same warp), into ${W}/options/<O>/front.png (1664x2496, same background) with NOTES.md listing its levers and their invasiveness. Check every option at 1x, 2x on every changed area and thumbnail next to CTRL; fix seams. Make a lineup ${W}/work/r1_lineup.jpg (CTRL, H1, O1..O6, labelled) for the coordinator. Return the options built, levers per option, and any lever left out (and why).`, { label: 'assemble:r1', phase: 'Build', effort: 'high' })

// ---------------- Judge 1 ----------------
const R1_ITEMS = [{ name: 'CTRL', file: CTRL_FILE }, { name: 'H1', file: H1_FILE },
  ...['O1', 'O2', 'O3', 'O4', 'O5', 'O6'].map(n => ({ name: n, file: `${W}/options/${n}/front.png` }))]
phase('Judge 1')
const r1 = await judgeRound(1, R1_ITEMS, 'Judge 1')

// ---------------- Round 2 ----------------
phase('Round 2')
const r1Pass = Object.entries(r1.table).filter(([, t]) => t.pass).map(([n]) => n)
const R2S = { type: 'object', properties: {
  mode: { type: 'string', enum: ['minimise', 'push'] },
  options: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, levers: { type: 'string' }, invasiveness: { type: 'number' }, why: { type: 'string' } }, required: ['name', 'levers', 'invasiveness', 'why'] } },
  notes: { type: 'string' } }, required: ['mode', 'options', 'notes'] }
const r2plan = await agent(`${CONTEXT}\n${RULES}\n\nRound 1 is judged. Unblinded table (per item: age_low per judge, verdicts, femme/cute/masc, femboy, likeness, artifacts, drivers, youth cues):
${JSON.stringify(r1.table, null, 1)}
Options passing every gate: ${r1Pass.length ? r1Pass.join(', ') : 'none'}. Plan: ${W}/PLAN.md; options and levers in ${W}/options/ and ${W}/levers/.

TASK: make round 2 (at most 5 new options, names P1..P5), built into ${W}/options/<name>/front.png with NOTES.md, from the same lever deltas (new levers allowed, built the same way, under the same RULES).
- If something passed (mode "minimise"): find a LESS invasive passing set. Take the least invasive passing option and build variants that drop or soften its most invasive levers one at a time (keeping the levers the judges' drivers credit most), and fix any artifact. Include the passing option itself only if it had artifacts that you fixed (as a new name).
- If nothing passed (mode "push"): use the drivers and youth cues to push the levers that moved the read most, still inside the KEEP/NEVER lists and the femme gate (watch cute >= 6 and likeness >= 7). Do not repeat what showed no effect. Say plainly if the judges' remaining youth cues are things the user asked to keep.
Check every option at 1x/2x/thumbnail; make ${W}/work/r2_lineup.jpg. Write ${W}/ROUND2.md. Return the mode, options with levers and invasiveness, and notes.`, { label: 'round2:build', phase: 'Round 2', schema: R2S, effort: 'high' })

// ---------------- Judge 2 ----------------
phase('Judge 2')
const r1Best = Object.entries(r1.table).filter(([n]) => n !== 'CTRL' && n !== 'H1')
  .sort((a, b) => (b[1].pass - a[1].pass) || ((b[1].youngest ?? 0) - (a[1].youngest ?? 0)) || ((b[1].likeness ?? 0) - (a[1].likeness ?? 0)))[0]
const R2_ITEMS = [{ name: 'CTRL', file: CTRL_FILE }, ...(r1Best ? [{ name: r1Best[0], file: `${W}/options/${r1Best[0]}/front.png` }] : []),
  ...r2plan.options.slice(0, 5).map(o => ({ name: o.name, file: `${W}/options/${o.name}/front.png` }))]
const r2 = await judgeRound(2, R2_ITEMS, 'Judge 2')

// ---------------- Confirm ----------------
phase('Confirm')
const inv = {}
for (const o of r2plan.options) inv[o.name] = o.invasiveness
const passing = [...Object.entries(r1.table), ...Object.entries(r2.table)].filter(([, t]) => t.pass).map(([n, t]) => ({ n, t }))
const SEL = { type: 'object', properties: { choice: { type: 'string' }, why: { type: 'string' } }, required: ['choice', 'why'] }
let confirm = null, choice = null
if (passing.length) {
  choice = await agent(`${CONTEXT}\n\nThese options passed every gate in a blind round (name: table): ${JSON.stringify(passing.map(p => ({ name: p.n, likeness: p.t.likeness, ages: p.t.ages, femme: p.t.femme, cute: p.t.cute })))}
Their levers and invasiveness: ${W}/PLAN.md, ${W}/ROUND2.md, ${W}/options/*/NOTES.md (round-2 invasiveness: ${JSON.stringify(inv)}).
Open each passing option next to CTRL (${CTRL_FILE}). Pick the LEAST INVASIVE one: the one the user would feel changed his look least (likeness first, then fewer and lighter levers, then closer to his written canon). Return its name and why.`, { label: 'pick', phase: 'Confirm', schema: SEL, effort: 'high' })
  const R3_ITEMS = [{ name: 'CTRL', file: CTRL_FILE }, { name: 'H1', file: H1_FILE }, { name: choice.choice, file: `${W}/options/${choice.choice}/front.png` }]
  confirm = await judgeRound(3, R3_ITEMS, 'Confirm')
} else {
  log('No option passed in rounds 1-2; no confirm round.')
}

// ---------------- Report ----------------
phase('Report')
const report = await agent(`${CONTEXT}\n${RULES}\n\nWrite the report of this study. Round 1 table: ${JSON.stringify(r1.table)}\nRound 2 plan: ${JSON.stringify(r2plan)}\nRound 2 table: ${JSON.stringify(r2.table)}\nPick: ${JSON.stringify(choice)}\nConfirm table: ${JSON.stringify(confirm && confirm.table)}
1. ${W}/RESULT.md: every option with its levers, invasiveness, per-judge age_low and verdicts, femme/cute/masc, likeness, artifacts and pass/fail; what moved the read and by how much; the least invasive option that passed and whether the confirm round held (a confirm FAIL means it is not a pass). If nothing passed, how close the best got and exactly which remaining youth cues stand in the way, and which of those are things the user asked to keep.
2. ${W}/FOR_THE_USER.md in plain short words (no jargon, no tool or model names): what the test is (3 reviewers who don't know his age, each must call him unmistakably adult and none may guess under 20, while he still reads femme, cute and as himself), what was changed in the least invasive passing version (or the closest one), the numbers, and that his original look and the control stay kept.
3. ${W}/drive/lineup.jpg: CTRL next to the passing (or closest) option and up to 2 runners-up, full body, labelled in plain words, plus ${W}/drive/face_pair.jpg (face close-up, CTRL vs that option). Clothed, fly closed only. Look at both before you finish.
Return RESULT.md's summary (20 lines max) and the file paths.`, { label: 'report', phase: 'Report', effort: 'high' })

return { plan, r1: r1.table, r2plan, r2: r2.table, choice, confirm: confirm && confirm.table, report }
