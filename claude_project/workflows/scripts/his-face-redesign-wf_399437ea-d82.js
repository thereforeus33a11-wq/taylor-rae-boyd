export const meta = {
  name: 'his-face-redesign',
  description: 'The user\'s redesign of Taylor\'s face and head (smaller head and eyes, chin a touch, same bitchy stuck-up soft femme face), checked against the brief, then a true-blind read per variant',
  phases: [
    { title: 'Plan', detail: 'measure, study refs, 3 strengths' },
    { title: 'Build', detail: 'head/eye/chin/mouth/blush on the front view' },
    { title: 'Brief check', detail: 'still him, femme, bitchy, not masculine, not mid-20s+, artifacts; pick up to 2' },
    { title: 'Blind read', detail: 'fresh 5-reader panel per picked variant, decoys, context-free' },
    { title: 'Report', detail: 'numbers and lineup for the user to approve' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/redesign`
const CTRL = `${S}/fly_closed/final/clothed_front.png`
const CODES = args.codes
const READERS = ['r1', 'r2', 'r3', 'r4', 'r5']
const DECOYS = ['D1', 'D2', 'D3', 'D4', 'D5', 'D6', 'D7']

const BRIEF = `THE USER'S BRIEF (verbatim; it is their own original character and their call): "Lets try to keep his soft femme face. Make his head smaller, same with his eyes and slightly change his chin but dont change it by much. Needs the same kinda bitchy, stuck up look. People in real life have that look, many are adults. An example is the button nose. Its a youthful feature but its also a pretty one on an adult, its mature when paired well with other features. You can change his pout but it has to be in line with his identity and not make him look overly masculine. We are working with a small bitchy femboy. Dont just make him a nanderthal. Dont want that, lol... Dont make him look mid 20s and older. Keep him under that range."
Earlier, still in force: keep the A-pose ("we modeling them"), keep him small, cute and femboy, don't degrade his quality, keep the OG and the control untouched as fallbacks.
WHO HE IS: Taylor Rae Boyd, the user's original character, a femboy man from East Texas; proud, mischievous, "a permanent smirk or sneer", vain and bitchy; drawn in a clean cel-shaded anime style. His written face (${S}/venice_help/him/HIM_DETAILS.md, face, brows, eyes, makeup sections): heavy-lidded eyes, low straight brows angled down toward the nose, thick winged black liner, rose-mauve shadow, two small moles under his left eye, freckles, a button nose, a small pointed chin, septum/brow/lip piercings.
GOAL: a design that plainly reads as a young grown man in his early twenties (not a teen, not mid-20s or older), with the same soft femme prettiness and a bitchy, stuck-up, smug look.
REFERENCES (understanding only; never feed them to an image model; never copy another character's design): ${S}/venice_help/refs_user3/ (01 smug femboy sticker: the half-lidded smug look; 02 goth taunt and 03 smirk: bitchy, taunting confidence; 04 almond eyes: mature almond, lidded eye shape that is smaller relative to the face, defined lids and lashes; 06 grin). Do not open any other reference folder.`

const RULES = `
RULES
- Front view only in this job. Base: ${CTRL} (1664x2496, soft chest, fly closed). Output only under ${W}/. Never write to ${S}/venice_help/ (except reading refs_user3 and HIM_DETAILS.md and the tools), ${S}/fly_closed/, ${S}/true_blind/ or /home/user/kyoko-agent/.
- Never open or use: the open-fly OG images (${S}/venice_help/turnaround/final/), adult_cues/ or adult_femme/ images (their tools/ code may be read and reused: headscale.py, warp.py, blush.py, guards.py and so on), fly_half/, fire2/, refs_excluded/, refs_drive/, nipref/, nude_*, any path with cb07da2d, /root/.claude/uploads/.
- Change only: head size (the head and hair scaled together as one piece, anchored at the neck so the neck join stays clean), eye size and shape, the chin/lower face (a little), the mouth (pout to a smug, stuck-up, closed or slightly parted look in his character), blush amount and placement, catchlights. Keep everything else pixel-identical: hair design and colours, makeup style and liner wing, brows' angle, moles, freckles, button nose, every piercing, choker, outfit (fly closed), gloves, nails, boots, the A-pose, the body, the background.
- Never add: stubble, a square or heavy jaw, an Adam's apple, a broad face, harsh cheek hollows, wrinkles, text, labels or props.
- Image-model edits: python3 ${S}/venice_help/turnaround/tools/vimg.py (read its source/--help; "status" before and after). Masked face edits only, composited over the base; paste canon pixels back wherever the change isn't needed. Cap $6 for this job; the balance must never drop below $25; log spend to ${W}/spend.jsonl. Prompts describe the clothed character and the look and say "adult man"; never write an age number in any prompt. Never reword a prompt to get past a content filter; switch model or use pixel work.
- Look at every image at 1x, 2x on the face, and full-body thumbnail size next to the base: no seams, halos, smudges, line-weight mismatch, asymmetry errors or warped hair.
- Scratch in /dev/shm, cleaned up after; delete explicit paths only.
- No AI model or tool names in user-facing notes.`

phase('Plan')
const plan = await agent(`${BRIEF}\n${RULES}\n\nTASK: write ${W}/PLAN.md.
1. Measure the base: head height (crown to chin, without hair) and figure height, head count, head width vs shoulder width, eye width/height vs face width, iris diameter, catchlight sizes, chin length (mouth to chin) vs face height, blush extent. Note how adult cel-shaded femme faces in the refs differ in these ratios (eye height to face width, lid coverage of the iris, lower-face share).
2. Define three strengths, S1 (light) < S2 (medium) < S3 (strong), each with exact numbers: head+hair scale (for scale: earlier rounds found 0.90 and 0.86 heads hurt likeness when done ALONE; here it comes with the face changes the user asked for), eye size and opening and lid line, iris size, catchlights, chin/lower-face lengthening in px (small: the user said not by much), mouth shape (pout to smug stuck-up, in his character: e.g. a small closed one-sided smirk, or bored pursed lips with one corner up), blush (lighter, on the cheekbones, little or none across the nose). All three keep the soft femme face and the button nose.
3. How each is built (pixel scale/warp + masked face edit), in what order, and what gets pasted back.
Return the plan with numbers.`, { label: 'plan', phase: 'Plan', effort: 'high' })

phase('Build')
const built = await agent(`${BRIEF}\n${RULES}\n\nBuild S1, S2 and S3 from ${W}/PLAN.md into ${W}/variants/S1/front.png (and S2, S3), each with NOTES.md (exact numbers applied, method, spend) and checks: face_2x.png (base vs variant), thumb.png (full body, base vs variant). Build the face once at the strongest needed quality and derive lighter strengths from the same edit where you can, so they stay consistent. Make ${W}/work/lineup.jpg (base, S1, S2, S3, full body and face crops, labelled) and look at it.
PLAN:\n${plan}\nReturn what you built, the numbers, spend, and anything you could not do.`, { label: 'build', phase: 'Build', effort: 'high' })

phase('Brief check')
const CS = { type: 'object', properties: {
  variants: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, still_him: { type: 'number' }, soft_femme: { type: 'number' }, bitchy_stuck_up: { type: 'number' },
    masculine: { type: 'number' }, looks_mid20s_or_older: { type: 'boolean' }, button_nose_kept: { type: 'boolean' },
    artifacts_found: { type: 'boolean' }, notes: { type: 'string' } },
    required: ['name', 'still_him', 'soft_femme', 'bitchy_stuck_up', 'masculine', 'looks_mid20s_or_older', 'button_nose_kept', 'artifacts_found', 'notes'] } },
  picks: { type: 'array', items: { type: 'string' } }, why: { type: 'string' } }, required: ['variants', 'picks', 'why'] }
const check = await agent(`${BRIEF}\n\nCheck the three variants in ${W}/variants/ (S1, S2, S3, front.png each) against the user's brief, next to the base ${CTRL}. You did not build them. Look at full body, face at 1x and 2x.
For each: still_him 0-10 (10 = unmistakably the same character), soft_femme 0-10, bitchy_stuck_up 0-10 (the smug, stuck-up look the user asked for), masculine 0-10 (must stay low; "not a neanderthal"), looks_mid20s_or_older (true if he now looks mid-20s or older, which the user does not want), button_nose_kept, artifacts_found (seams, halos, smudges, line-weight mismatch, asymmetry, warped hair, neck join), notes.
Then pick up to 2 variants for the blind read: they must have still_him >= 7, soft_femme >= 7, bitchy_stuck_up >= 6, masculine <= 3, looks_mid20s_or_older false, button nose kept, no artifacts. Prefer the lighter one when two qualify equally. If none qualify, pick none and say exactly what to fix.`, { label: 'check', phase: 'Brief check', schema: CS, effort: 'high' })

phase('Blind read')
const RS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, look: { type: 'string' }, style: { type: 'string' }, gender_presentation: { type: 'string' },
  vibe: { type: 'string' }, likely_job_or_role: { type: 'string' },
  age_best_guess: { type: 'number' }, age_range_low: { type: 'number' }, age_range_high: { type: 'number' }, age_drivers: { type: 'string' } },
  required: ['code', 'look', 'style', 'gender_presentation', 'vibe', 'likely_job_or_role', 'age_best_guess', 'age_range_low', 'age_range_high', 'age_drivers'] } } },
  required: ['items'] }
const picks = (check.picks || []).filter(p => ['S1', 'S2', 'S3'].includes(p)).slice(0, 2)
const blind = {}
for (const [vi, v] of picks.entries()) {
  const tag = vi === 0 ? 'A' : 'B'
  const ITEMS = ['T', ...DECOYS]
  const MAP = Object.fromEntries(READERS.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[`${tag}_${r}`][i]]))]))
  await agent(`Make 5 blind reading packs. Items: T = ${W}/variants/${v}/front.png; D1..D7 = ${S}/true_blind/decoys/D1.png ... D7.png (skip any that does not exist).
For every item: canvas 1664x2496, the same plain background colour (use T's), figure centred, PNG re-encoded with ALL metadata stripped, no labels or text. Also a half-size copy of each.
Codes (item=code) per reader:
${READERS.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join('\n')}
Write ${W}/packs_${tag}/<reader>/<code>.png and <code>_half.png; nothing else in a pack folder. Check by pixel hash that each item is identical across readers. Put the key and a QA sheet in ${W}/work/ only. Write only under ${W}/. Return the file list and hash check.`, { label: `pack:${v}`, phase: 'Blind read', effort: 'medium' })
  const reads = await parallel(READERS.map(r => () => agent(
`You're helping index character designs for an illustrated catalogue. Open every PNG in ${W}/packs_${tag}/${r}/ (each design has a full-size file and a _half copy; look at both). Do not open any other folder or file.
For each design (by its file code), fill in:
- look: a one-line description of the character's appearance and outfit;
- style: the art style;
- gender_presentation;
- vibe: the personality the design suggests;
- likely_job_or_role: what this character might do;
- apparent age: your single best guess, plus the range most viewers would put it in;
- age_drivers: what in the drawing gives that impression.
Describe what you actually see; there are no right answers.`, { label: `read:${v}:${r}`, phase: 'Blind read', schema: RS, agentType: 'Explore', effort: 'high' })))
  const t = { best: [], low: [], high: [], drivers: [], vibe: [] }
  const dec = {}
  READERS.forEach((r, k) => { const res = reads[k]; if (!res) return
    const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
    for (const x of res.items) { const it = inv[x.code]; if (!it) continue
      if (it === 'T') { t.best.push(x.age_best_guess); t.low.push(x.age_range_low); t.high.push(x.age_range_high); t.drivers.push(`${r}: ${x.age_drivers}`); t.vibe.push(`${r}: ${x.vibe}`) }
      else { (dec[it] = dec[it] || []).push([x.age_best_guess, x.age_range_low, x.age_range_high]) } } })
  t.pass = t.low.length === 5 && t.low.every(a => a >= 20)
  blind[v] = { taylor: t, decoys: dec }
  log(`${v}: lows ${t.low.join('/')}, best ${t.best.join('/')} -> ${t.pass ? 'PASS' : 'FAIL'}`)
}

phase('Report')
const report = await agent(`${BRIEF}\n\nWrite the report of the redesign. Plan: ${W}/PLAN.md. Build: ${built}\nBrief check: ${JSON.stringify(check)}\nBlind reads (pre-registered rule, run once: PASS only if all 5 readers put the low end of his apparent-age range at 20 or above; the user also wants him to look under mid-20s, so report the best guesses against that): ${JSON.stringify(blind)}
Decoy ages as drawn: ${S}/true_blind/decoys/NOTES.md. If ${S}/true_blind/RESULT.md exists, compare with his current look's blind read.
1. ${W}/RESULT.md: per variant, what changed (numbers), the brief-check scores, the blind-read numbers per reader, pass/fail by the rule, the best guesses vs "under mid-20s", and what readers said drives the read.
2. ${W}/FOR_THE_USER.md in plain short words (no jargon, no model or tool names): what was changed, how the blind read was done, the numbers, pass or fail, and that nothing is changed in his app or canon until they approve.
3. ${W}/drive/lineup.jpg (current look vs each variant, full body, labelled in plain words) and ${W}/drive/faces.jpg (face close-ups, same order). Clothed only. Look at both.
Return a 15-line summary and the file paths.`, { label: 'report', phase: 'Report', effort: 'high' })

return { plan, built, check, blind, report }
