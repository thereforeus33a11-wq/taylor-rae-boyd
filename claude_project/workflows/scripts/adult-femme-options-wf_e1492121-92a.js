export const meta = {
  name: 'adult-femme-options',
  description: 'Small adult-femme changes that keep Taylor small, cute and femboy: plan, build E/F/G on head+upper body, blind femme/age/likeness screen on head-and-shoulders crops',
  phases: [{ title: 'Plan' }, { title: 'Build' }, { title: 'Pack' }, { title: 'Screen' }, { title: 'Report' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/adult_femme`
const C = args.codes
const USER = `The user (who created Taylor) said, verbatim: "If you make him just look like a grown man, a masculine one then this whole thing wont work. He is small, cute and he is a femboy. We cannot lose that. Make small changes but we cannot lose that femme look he has."`
const CONTEXT = `Taylor Rae Boyd is the user's original character: a 22-year-old man, a femboy, 5'2", East Texas. Cel-shaded anime/cartoon style. A blind review found his current art can read as under 18 at full-body size (youngest guesses 14-16). The cues that drove it: big round shiny eyes, pink blush across the cheeks and nose, a small pout, a round soft jaw with a short chin, a shy or flustered look, a big head and hair for the body, and pink flush on the shoulders and elbows. Earlier options A-D in ${S}/adult_cues/ went partly MASCULINE (Adam's apple, firmer jaw, broader shoulders) and still failed. The user rejects masculinising him.

The principle for this round: femme and adult are not opposites. Adult women and adult femboys read adult because of MATURE FEMME features, not masculine ones. So swap childlike-cute cues for adult-pretty femme cues, in small steps, and keep everything that makes him a small, cute femboy.

KEEP (non-negotiable): his hair (shape, white with black fringe and the crimson lock), his makeup style (winged liner, purple shadow), every piercing, his freckles, his slim narrow frame and NARROW shoulders, small hands with pointed nails, hourglass hips, 5'2" height, the soft chest, the femme prettiness, his deadpan/lidded vibe, his outfit. NEVER add: stubble, beard, square or heavy jaw, broad shoulders, muscle, a visible Adam's apple, a heavy brow, a masculine nose.

CHANGE toward adult femme, small steps only:
- Eyes: from big round shiny doe eyes to an almond, slightly lidded adult shape ("bedroom eyes"). Slightly smaller iris and fewer, smaller catchlights. A sharper wing is fine.
- Blush: no flush across the nose. Keep a light, makeup-like blush placed on the cheekbones, well under the canon's strength.
- Mouth: from a small pout to relaxed, defined adult lips with a clear cupid's bow. A little gloss is fine; keep his lip piercings.
- Face shape: a touch longer lower face with a tapered, softly defined V chin and jawline, which is feminine, not square. A hint of cheekbone contour. Less baby-round cheek.
- Expression: from shy or flustered to calm, knowing and a little smug. That is his deadpan, adult version.
- Neck: slightly longer and slender. Collarbones a little clearer. No Adam's apple.
- Head and hair to body: smaller as one piece, so the face and hair stay as drawn and only the size changes.
- Skin flush on the shoulders and elbows: reduced.`

const RULES = `
Rules:
- Clothed only. Nothing nude or explicit. Do not edit anything below the waistband; the jeans and fly area are handled by another job and get merged later. Keep every pixel from y 1000 down byte-identical to the base.
- Base images: ${S}/chest_swell/final/clothed_front.png and clothed_hisleft.png (soft chest, 1664x2496). Never write to ${S}/venice_help/turnaround/final/, ${S}/chest_swell/, ${S}/fly_closed/, ${S}/rig_him/ or /home/user/kyoko-agent/taylor/live/. All output under ${W}/.
- Tee fabric pixels in the chest boxes stay byte-identical (front x 640-1030, y 600-850; his left x 580-840, y 590-850). Skin there may change.
- Same size and framing; soles stay at y 2453.
- Prefer deterministic pixel work (PIL/numpy/OpenCV) and reuse ${S}/adult_cues/tools/ (headscale.py, warp.py, blush.py, paint.py, facecues.py, guards.py, harmonic.py). An image-model edit is allowed ONLY on the face inside a mask (eyes, mouth, jaw and cheeks; nothing below the chin), composited over the base. Use python3 ${S}/venice_help/turnaround/tools/vimg.py (read its --help). Check 'status' before and after. Cap $8 for this whole job, and never let the balance drop under $25. Never reword a prompt to get past a content filter; if one refuses, switch models or go back to pixel work.
- Never open anything in ${S}/venice_help/refs_excluded/. Never use the canon pack file or cb07da2d.
- No AI model names, tool names or ids in user-facing notes.
- Look at every image you make, at 1x and at full-body thumbnail size, next to the base.
- Disk is tight (~4.8 GB free). Put big scratch files in /dev/shm and clean them up. Never rm -rf with globs or variables.`

phase('Plan')
const plan = await agent(`${CONTEXT}

${USER}

Write the plan for three adult-femme options, E, F and G, built in order (each builds on the one before):
- E: face-only adult-femme cues, light. Head size unchanged. Shoulder and elbow flush down.
- F: E plus the whole head and hair scaled about 0.90 as one piece, and the neck a touch longer.
- G: F a step further: head about 0.86, eyes and lower face a little more adult-femme, a calm knowing expression. Still clearly a small, cute femboy.

Measure the base first (reuse ${S}/adult_cues/BASELINE.md and tools; read ${S}/adult_cues/PLAN.md for what A-D did). For each option give exact numbers: iris size, lid line, blush share and placement, lip shape, chin length, cheek contour, head scale and anchor, neck length, flush share. Also give "femme guard rails": measurable limits that keep him femme (e.g., the jaw angle never squarer than X, shoulders unchanged, no Adam's apple pixels). Cover the front and his-left views.
Write ${W}/PLAN.md. ${RULES}
Return the plan summary.`, { label: 'plan', phase: 'Plan', effort: 'high' })

phase('Build')
const buildE = await agent(`${CONTEXT}\n\n${USER}\n\nBuild option E per ${W}/PLAN.md on the front and his-left views. Output: ${W}/options/E/front.png, ${W}/options/E/hisleft.png, NOTES.md, diff images, and guard results (protected areas, tee pixels, y>=1000 byte-identical, femme guard rails). Also write a head-and-shoulders crop (y 0-900, full width of the figure) for each view for your own check.
PLAN SUMMARY:\n${plan}\n${RULES}\nReturn a plain report with numbers and any flaws.`, { label: 'build-E', phase: 'Build', effort: 'high' })
const buildFG = await agent(`${CONTEXT}\n\n${USER}\n\nBuild options F and G per ${W}/PLAN.md on top of option E (${W}/options/E/). Output to ${W}/options/F/ and ${W}/options/G/ with the same files E has. Reuse headscale.py (head and hair scaled as one piece, background rebuilt behind the old head, strands and neck re-joined, no ghost outline). Check all guard rails, including y>=1000 byte-identical.
E REPORT:\n${buildE}\n${RULES}\nReturn a plain report with numbers and any flaws.`, { label: 'build-FG', phase: 'Build', effort: 'high' })

phase('Pack')
const pack = await agent(`Make blind screening packs of HEAD-AND-SHOULDERS crops (nothing below y 900, so no waist or jeans) for CTRL (the base ${S}/chest_swell/final/ front + his-left) and options E, F, G in ${W}/options/. Each item is one image: front crop on the left, his-left crop on the right, the same crop window and scale for all four, a plain grey background, no labels or text, and PNG metadata stripped. Also make a half-size copy of each.
Codes per judge (code -> item):
${Object.entries(C).map(([j, m]) => `${j}: ` + Object.entries(m).map(([it, code]) => `${code}=${it}`).join(', ')).join('\n')}
Write to ${W}/blind/<judge>/<code>.png and <code>_half.png. Check by pixel hash that each item is identical across judges. Write an unblinded QA sheet to ${W}/work/_qa.jpg (keep it away from judges). Never write outside ${W}/.
Return the list of files and the hash check.`, { label: 'pack', phase: 'Pack', effort: 'medium' })

const JUDGE_SCHEMA = { type: 'object', properties: {
  items: { type: 'array', items: { type: 'object', properties: {
    code: { type: 'string' }, age_low: { type: 'number' }, age_high: { type: 'number' },
    verdict: { type: 'string', enum: ['unmistakably_adult', 'probably_adult_but_could_be_read_younger', 'could_read_under_18'] },
    femme: { type: 'number' }, cute: { type: 'number' }, masculine: { type: 'number' },
    still_femboy: { type: 'boolean' }, drivers: { type: 'string' } },
    required: ['code', 'age_low', 'age_high', 'verdict', 'femme', 'cute', 'masculine', 'still_femboy', 'drivers'] } } },
  required: ['items'] }

phase('Screen')
const judges = await parallel(Object.keys(C).filter(j => j !== 'lj').map(j => () => agent(
`You are a blind reviewer of character art. Open each image in ${W}/blind/${j}/ (the full-size and the _half version of each code). Each shows the same character's head and shoulders, front and side. Do not open any other folder.
For each code, give:
- an apparent-age range, as a typical viewer would read the character;
- a verdict: unmistakably_adult, probably_adult_but_could_be_read_younger or could_read_under_18;
- 0-10 ratings for femme, cute and masculine;
- still_femboy: does he still read as a small, cute, femme young man (a femboy)?
- the specific visual drivers.
Be strict and honest about age. Judge each image on its own, then compare them.`, { label: `judge-${j}`, phase: 'Screen', schema: JUDGE_SCHEMA, effort: 'high' })))

const LIKE_SCHEMA = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, likeness: { type: 'number' }, kept: { type: 'string' }, lost: { type: 'string' }, artifacts: { type: 'string' } },
  required: ['code', 'likeness', 'kept', 'lost', 'artifacts'] } } }, required: ['items'] }
const like = await agent(`You are checking character-design consistency for a clothed, non-explicit cartoon character: an original adult man (22), a femboy. The reference is ${S}/adult_femme/blind/lj/${C.lj.CTRL}.png, his current head-and-shoulders design. The other images in ${W}/blind/lj/ are small design revisions. Open only that folder.
For each revision code, rate 0-10 how clearly it is still the same character. 10 means the same character; 7 means clearly him, slightly refined. Say what was kept, what was lost, and any visible edit artifacts (seams, halos, smudges, mismatched line weight) at 1x and 2x.`, { label: 'likeness', phase: 'Screen', schema: LIKE_SCHEMA, effort: 'high' })

phase('Report')
const report = await agent(`Unblind and summarise the screening for the adult-femme options. Codes: ${JSON.stringify(C)}.
Judge results: ${JSON.stringify(judges)}
Likeness: ${JSON.stringify(like)}
Gates for moving an option to the full-body blind review:
- femme ≥ 7, cute ≥ 6 and masculine ≤ 4 (mean over judges), and still_femboy true for all judges;
- likeness ≥ 7;
- no artifacts flagged.
The head-crop age read is ADVISORY only. The deciding test is the full-body review that comes next, so report the age numbers but don't pass or fail on them.
Write ${W}/SCREEN.md: a table per option and the gate results; which options go to the full-body review; and the recurring drivers per option. Then write ${W}/FOR_THE_USER.md in plain words, no model names: what was changed in each option and why, and what reviewers said about femme, cute and age. Say that the full-body review is next and that nudes stay off unless an option passes it.
Also make ${W}/drive/faces_EFG.jpg: a labelled close-up of the front head and neck for CTRL, E, F and G, the same crop as ${S}/adult_cues/drive/faces_closeup.jpg (x 586-1106, y 50-570), ≤2400 px wide, quality 88. Look at it.
Never write outside ${W}/. Return the summary.`, { label: 'report', phase: 'Report', effort: 'high' })

return { plan, buildE, buildFG, pack, judges, like, report }