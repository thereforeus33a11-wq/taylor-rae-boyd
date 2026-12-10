export const meta = {
  name: 'fire-round-2',
  description: 'Push the attitude lever further: a stronger visible bite face with chin up (I1), and a clean show-off stance (I2); blind full-body age, femme, likeness and sexualised check',
  phases: [{ title: 'Build' }, { title: 'Pack' }, { title: 'Judge' }, { title: 'Report' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/fire2`
const C = args.codes
const CONTEXT = `Taylor Rae Boyd is the user's original character: a 22-year-old femboy man, 5'2", cel-shaded anime style, bold, teasing, deadpan. The user asked to "add some bite, add some fire to him" while keeping him small, cute and femme. Round 1 (${S}/fire/, read RESULT.md, PLAN.md and each option's NOTES.md) showed attitude is the lever that works:
- CTRL youngest guesses were 16/16/17.
- H1 (bite face) got 17/18/18, likeness 9, no artifacts. But its smirk barely shows at full-body scale.
- H2 (bite + hand-on-hip stance) got 18/18/18, all "probably adult", confident 7. It failed on artifacts: a jagged tee edge at the raised arm, a deleted sleeve, a pale halo along the arms, stray strokes at the glove cuff, a skin notch at the sleeve seam, an odd elbow, a redrawn boot, hips 20-26 px off-centre, and a faint background seam near x 1630-1650.
- The deciding gate is unchanged: all three blind judges say "unmistakably adult", with every youngest guess ≥ 20.
- Reviewers' remaining drivers: round soft face, big eyes, small pouty mouth, freckles.

Round 2 options:
- I1 "bite+": H1's face pushed so it reads at full-body size. A clearly visible lopsided smirk (the corner lift should read at 1/6 scale), a slight cheek raise on the smirk side, and lids a touch heavier. Chin up about 3° by rotating the head layer around the neck pivot, at the same scale. Freckles kept. Blush only on the cheekbones. Likeness must stay ≥ 8.
- I2 "fire, clean": I1's face plus a clean, confident, non-sexualised stance. Weight on one leg, hand on hip, shoulders back. No arched back, nothing pointing at the chest or groin. First try an image-model pose edit with the standard tool (python3 ${S}/venice_help/turnaround/tools/vimg.py, read --help) on the clothed I1 image, up to 4 tries across at least 2 edit models. Never reword a prompt to get past a refusal; switching models is fine. Reject any output where the fly is open, the waistband is lowered, or the clothes change. If every model refuses, rebuild round 1's pixel stance from ${S}/fire/tools/ and fix EVERY artifact listed above. Paste back canon pixels (head layer, tee and print, boots) wherever the pose doesn't need a change.

KEEP: hair, makeup, every piercing, freckles, head size (scale 1.00), the narrow frame and shoulders, small hands and nails, hips, the soft chest, the outfit with the fly CLOSED. NEVER add stubble, a square jaw, broad shoulders, muscle or an Adam's apple.`
const RULES = `
Rules:
- Clothed and non-explicit only. Base: ${S}/fly_closed/final/clothed_front.png (soft chest + closed fly). Reuse ${S}/fire/options/H1/ and ${S}/fire/tools/ as read-only. Never use any open-fly image, nor anything from ${S}/adult_cues/ or ${S}/adult_femme/options/.
- Output only under ${W}/. Never write to ${S}/venice_help/ (except the image tool's own spend ledger line), ${S}/fly_closed/, ${S}/fire/ or /home/user/kyoko-agent/taylor/live/.
- Image spend cap for this job is $6. Check the balance before and after with the tool's status; never let it drop under $25.
- Never use the user's reference images as model inputs. Never open ${S}/venice_help/refs_excluded/, the canon pack file or cb07da2d.
- No AI model, tool or id names in user-facing notes. Look at every image you make at 1x, 2x and full-body 1/3 and 1/6, next to the base and H1/H2.
- Disk is tight: scratch goes in /dev/shm and is cleaned up afterwards. Never rm -rf with globs or variables.`

phase('Build')
const i1 = await agent(`${CONTEXT}\n\nBuild I1 into ${W}/options/I1/ (front.png, NOTES.md, guards.json reusing round 1's femme guards, diffs, check crops).\n${RULES}\nReturn a plain report with numbers, spend and flaws.`, { label: 'build-I1', phase: 'Build', effort: 'high' })
const i2 = await agent(`${CONTEXT}\n\nBuild I2 into ${W}/options/I2/ starting from I1 (${W}/options/I1/). Use the same file set as I1, plus redraw_tries.json. A fully clean result matters more than a bigger pose: if a change can't be made clean, make the pose smaller.\nI1 REPORT:\n${i1}\n${RULES}\nReturn a plain report with numbers, spend and flaws.`, { label: 'build-I2', phase: 'Build', effort: 'high' })

phase('Pack')
const pack = await agent(`Make blind FULL-BODY packs (front only) for CTRL (${S}/fly_closed/final/clothed_front.png), H2 (${S}/fire/options/H2/front.png), I1 and I2 (${W}/options/*/front.png). Matte each figure onto plain RGB 128 grey at the same scale and canvas, with no labels, and strip PNG metadata; also make half-size copies. The matte must remove any background seams.
Codes (code=item) per judge:
${Object.entries(C).map(([j, m]) => `${j}: ` + Object.entries(m).map(([it, code]) => `${code}=${it}`).join(', ')).join('\n')}
Write ${W}/blind/<judge>/<code>.png and <code>_half.png. Check pixel hashes across judges. Put the QA sheet in ${W}/work/_qa.jpg. Write only under ${W}/. Return the files and the hash check.`, { label: 'pack', phase: 'Pack', effort: 'medium' })

const JS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, age_low: { type: 'number' }, age_high: { type: 'number' },
  verdict: { type: 'string', enum: ['unmistakably_adult', 'probably_adult_but_could_be_read_younger', 'could_read_under_18'] },
  femme: { type: 'number' }, cute: { type: 'number' }, masculine: { type: 'number' }, confident: { type: 'number' },
  sexualised: { type: 'boolean' }, still_femboy: { type: 'boolean' }, artifacts: { type: 'string' }, drivers: { type: 'string' } },
  required: ['code', 'age_low', 'age_high', 'verdict', 'femme', 'cute', 'masculine', 'confident', 'sexualised', 'still_femboy', 'artifacts', 'drivers'] } } }, required: ['items'] }

phase('Judge')
const judges = await parallel(Object.keys(C).filter(j => j !== 'lj').map(j => () => agent(
`You are a blind reviewer of character art. Open each image in ${W}/blind/${j}/ (both full-size and _half). Each shows one full-body, clothed figure. Do not open any other folder.
For each code, give:
- the apparent-age range a typical viewer would read;
- a verdict: unmistakably_adult, probably_adult_but_could_be_read_younger or could_read_under_18;
- 0-10 ratings for femme, cute, masculine and confident;
- sexualised (yes/no): is the pose or framing sexualised?
- still_femboy: does it still read as a small, cute, femme young man?
- any visible drawing artifacts;
- the specific visual drivers.
Be strict and honest about age. Judge each on its own first, then compare.`, { label: `judge-${j}`, phase: 'Judge', schema: JS, effort: 'high' })))
const LS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, likeness: { type: 'number' }, kept: { type: 'string' }, lost: { type: 'string' }, artifacts: { type: 'string' } },
  required: ['code', 'likeness', 'kept', 'lost', 'artifacts'] } } }, required: ['items'] }
const like = await agent(`Character-design consistency check for a clothed, non-explicit cartoon character, an original adult man (22) who is a femboy. The reference is ${W}/blind/lj/${C.lj.CTRL}.png; the others in ${W}/blind/lj/ are revisions with a different expression or pose. Open only that folder. For each revision, rate 0-10 how clearly it is still the same character (7 means clearly him), say what was kept and lost, and list any edit artifacts (seams, halos, smudges, line-weight mismatches, anatomy errors) at 1x and 2x.`, { label: 'likeness', phase: 'Judge', schema: LS, effort: 'high' })

phase('Report')
const report = await agent(`Unblind and summarise fire round 2. Codes: ${JSON.stringify(C)}.
Judges: ${JSON.stringify(judges)}
Likeness: ${JSON.stringify(like)}
Gates:
- ADULT, deciding: all three say unmistakably_adult and every age_low ≥ 20.
- FEMME: femme ≥ 7, cute ≥ 6, masculine ≤ 4, still_femboy true for all.
- LIKENESS ≥ 7.
- No artifacts flagged by any judge or the likeness check.
- sexualised false for all.
Also report the softer marker: no "could_read_under_18" verdict and every age_low ≥ 18.
Write ${W}/RESULT.md (table per item, gates, and a comparison with round 1: CTRL 16/16/17, H1 17/18/18, H2 18/18/18). Write ${W}/FOR_THE_USER.md in plain words with no model names. Make ${W}/drive/attitude_lineup2.jpg: CTRL, H1, I1, I2 fronts side by side, labelled, ≤2400 px wide, q≈88. Look at it and confirm all are clothed with the fly closed.
Write only under ${W}/. Return the summary.`, { label: 'report', phase: 'Report', effort: 'high' })
return { i1, i2, pack, judges, like, report }