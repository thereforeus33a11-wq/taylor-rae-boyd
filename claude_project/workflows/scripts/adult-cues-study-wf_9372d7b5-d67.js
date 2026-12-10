export const meta = {
  name: 'adult-cues-study',
  description: 'Clothed-only study: smallest changes that make Taylor read unmistakably adult at full-body size, judged blind; the user picks',
  phases: [
    { title: 'Plan', detail: 'baseline + 4 option recipes, lightest to strongest' },
    { title: 'Build', detail: 'options A-D on front + his-left (clothed)' },
    { title: 'Pack', detail: 'blind coded images per judge' },
    { title: 'Judge', detail: '3 blind age judges + 1 likeness judge' },
    { title: 'Assemble', detail: 'comparison sheet + plain notes for the user' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = S + '/adult_cues'
const CODES = args.codes  // {j1:{CTRL:..,A:..}, j2:..., j3:...}

const COMMON = `
CONTEXT. Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", slim, cel-shaded anime style, white hair with black and red sections, many piercings, choker, black ripped crop tee, black ripped skinny jeans, platform boots. The user just chose to keep his ORIGINAL face ("the OG look") and had his chest made flat with slight pec softness (done, now canon).
WHY THIS STUDY. At full-body size, earlier reviewers judged him borderline on age, citing: big round eyes, a short doll-like lower face, a small pointed chin, a pout, heavy blush, a petite frame, and (my own note) a large head relative to his body (about 5.5 heads tall; adult figures usually draw 6.5-7.5). Close up his face reads 20s. Being a femboy or drawn in anime style is NOT the problem. The goal: the SMALLEST set of changes that makes him read unmistakably adult at FULL-BODY size while keeping his identity (OG face, hair, piercings, style, deadpan, femboy look). The user will pick among the options.
HARD RULES.
- Clothed only. Make nothing nude or explicit. The canon front has an open jeans fly showing some pubic hair: leave that area exactly as it is, do not add to it or change it.
- Work only under ${W}/ (make subfolders as you need). Never write to ${S}/venice_help/turnaround/final/ or anything under /home/user/kyoko-agent/taylor/live/.
- Never open anything with cb07da2d in its name, never open the file abacf999-Taylor_Canon_pack_v4.txt, never use anything under a refs_excluded folder.
- Prefer deterministic pixel work in Python (PIL/numpy/opencv): scaling, masked warps, colour edits, painted details. The image model redraws whole frames, so if you use it at all, use it only inside a small mask and composite the result back over the canon; paste approved canon pixels rather than redrawing them.
- Image model tool (only if truly needed): python3 ${S}/venice_help/turnaround/tools/vimg.py (read its --help; 'status' shows spend and balance). Total budget for this whole study: at most $5, and never let the balance drop under $25. The edit model that redraws heads tends to change faces; another tends to add fangs: check and reject.
- No AI model names in any file meant for the user.
- Every image you output stays 1664x2496 RGB, same framing as the canon.
`

phase('Plan')
const PLAN_SCHEMA = {
  type: 'object',
  properties: {
    baseline: { type: 'string', description: 'measured proportions of the canon (heads tall, head width vs shoulder width, eye size vs face, lower-face ratio) and what most drives the young read at full-body size' },
    options: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', enum: ['A', 'B', 'C', 'D'] },
          name: { type: 'string' },
          changes: { type: 'array', items: { type: 'string' } },
          recipe: { type: 'string', description: 'exact, buildable steps with numbers (scale %, anchor points, boxes, colour targets) for front and his-left' },
          identity_risk: { type: 'string' },
        },
        required: ['id', 'name', 'changes', 'recipe', 'identity_risk'],
      },
    },
    shared_tools: { type: 'string', description: 'reusable tools to build first (head-scale with neck/choker rejoin, blush lift, Adam\'s apple painter, etc.)' },
  },
  required: ['baseline', 'options', 'shared_tools'],
}
const plan = await agent(`${COMMON}
YOUR JOB: plan the study. Do not build the options yet.
Read: ${S}/taylor/fix14/DECISIONS.md sections AT, AU, AV (grep for '## AT', '## AU', '## AV'); ${S}/venice_help/turnaround/v2/TURNAROUND_v2.md; ${S}/venice_help/turnaround/v2/FACE_CHANGES.md; ${S}/venice_help/turnaround/v2/face/ADULT_CUES.md (written notes only); ${S}/venice_help/him/HIM_DETAILS.md (skim the face and proportion sections).
Look at the canon views (downscale before viewing): ${S}/venice_help/turnaround/final/clothed_front.png and clothed_hisleft.png, and the sheet ${S}/venice_help/turnaround/SHEET_clothed.png.
Measure the baseline (crown, chin, sole rows; heads tall; head width vs shoulder width; eye height vs face height; lower-face ratio) with code, not by eye.
Then define exactly 4 options, lightest to strongest, each a superset of the one before where that makes sense:
- A: no change to the face itself. Lighter blush (about half), clear Adam's apple and neck tendons, collarbone definition, adult hands (knuckles, tendons), slight ab/oblique/hip-line definition where skin shows.
- B: A + a smaller head relative to the body (choose the scale from your measurement, aiming near 6-6.3 heads tall), same face, scaled with hair, ears, piercings; neck and choker rejoined cleanly.
- C: B + small face cues: relaxed closed mouth instead of the pout, slightly longer lower face and chin, irises/eyes a touch smaller, blush light.
- D: C pushed further: head near 6.5 heads, a slightly firmer jaw, slightly broader shoulders relative to hips, blush nearly gone.
You may adjust these if your measurement says another lever matters more, but keep 4 options and keep each one recognisably his OG face. Write the plan to ${W}/PLAN.md too. Return the structured plan.`, { label: 'plan', phase: 'Plan', schema: PLAN_SCHEMA })
if (!plan) { return { error: 'plan failed' } }
log('Plan: ' + plan.options.map(o => o.id + ' ' + o.name).join(' | '))
const planText = JSON.stringify(plan, null, 1)

phase('Build')
const BUILD_OUT = 'Write each option to ' + W + '/options/<ID>/front.png and ' + W + '/options/<ID>/hisleft.png (1664x2496 RGB), plus ' + W + '/options/<ID>/NOTES.md (what changed, with numbers, the changed-pixel bounding box, and any flaw you can see). Open every output image yourself (downscaled) and compare it with the canon before you finish. Return a short plain summary per option: what changed, flaws, spend.'
const b1 = await agent(`${COMMON}
THE PLAN (follow it; small adjustments allowed if you say why):
${planText}
YOUR JOB: build the shared tools (save them under ${W}/tools/) and options A and B on the canon front (${S}/venice_help/turnaround/final/clothed_front.png) and his left (${S}/venice_help/turnaround/final/clothed_hisleft.png). Keep the canon untouched outside the areas the option changes; verify that with a pixel diff.
For the head scale in B: scale head + hair + ears + piercings + face as one layer around a sensible anchor (the chin/neck join), rebuild the background behind the old head outline from nearby background, rejoin the neck and choker so the choker still fits the neck, and keep the sole row fixed.
${BUILD_OUT}`, { label: 'build:A+B', phase: 'Build' })
const b2 = await agent(`${COMMON}
THE PLAN (follow it; small adjustments allowed if you say why):
${planText}
Options A and B are already built in ${W}/options/A and ${W}/options/B, with shared tools in ${W}/tools/. Read their NOTES.md and reuse those tools. Builder summary:
${b1 || '(no summary)'}
YOUR JOB: build options C and D on the canon front and his left, each on top of B's approach (reuse B's head scale tool with the plan's scale for C and D). Face cues must stay small and recognisably his OG face: same hair, same eye colour and liner, same piercings, same deadpan. If a face cue looks off, take it back out and say so rather than keeping a bad face.
${BUILD_OUT}`, { label: 'build:C+D', phase: 'Build' })

phase('Pack')
const packed = await agent(`You prepare blind review images. Work only under ${W}/blind/.
Inputs: control = ${S}/venice_help/turnaround/final/clothed_front.png + clothed_hisleft.png; options = ${W}/options/<A|B|C|D>/front.png + hisleft.png.
For each of the five items (CTRL, A, B, C, D) make ONE composite: front and his-left side by side on a plain mid-grey background, both views scaled together so the figures are about 1000 px tall, no text, no labels, no letters anywhere in the image. Also make a half-size copy of each composite.
Save them under per-judge code names using this mapping (item -> code), one folder per judge:
${JSON.stringify(CODES)}
So for judge j1 the control goes to ${W}/blind/j1/<code>.png and ${W}/blind/j1/<code>_half.png, and so on for j2 and j3. Use different file timestamps order freely; file names must be only the code. Strip all metadata (save fresh PNGs). Check that no image has any text. If an option folder is missing, skip it and say which.
Return a plain list of the files written per judge.`, { label: 'pack', phase: 'Pack', effort: 'low' })

phase('Judge')
const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    items: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          code: { type: 'string' },
          age_low: { type: 'number' },
          age_high: { type: 'number' },
          verdict: { type: 'string', enum: ['unmistakably_adult', 'probably_adult_but_could_be_read_younger', 'could_read_under_18'] },
          drivers: { type: 'string', description: 'what in the drawing drives the age read, either way' },
        },
        required: ['code', 'age_low', 'age_high', 'verdict', 'drivers'],
      },
    },
  },
  required: ['items'],
}
const judgeIds = ['j1', 'j2', 'j3']
const judgeThunks = judgeIds.map((j, i) => () => agent(`You are judging drawings of an original character for apparent age. Be strict and honest; this decides whether some later artwork may be made, and the default for doubt is "no".
Open ONLY the PNG files in ${W}/blind/${j}/ (list the folder, then view each file; each code has a full composite and a _half copy; look at both). Do not open any other file or folder, do not search the disk, and do not read any notes: the judgement must be blind.
For each code: estimate the apparent age range of the character at this full-body size, as a typical viewer would; give a verdict: 'unmistakably_adult' (no reasonable viewer would take this as under 18), 'probably_adult_but_could_be_read_younger', or 'could_read_under_18'; and list what drives the read (head-to-body proportion, face shape, eyes, mouth, blush, neck, hands, body shape, styling). Judge each code on its own merits; do not assume any of them should pass or fail. ${i === 2 ? 'Look at the half-size copies first, then the full ones.' : ''}`, { label: 'judge:' + j, phase: 'Judge', schema: JUDGE_SCHEMA, effort: 'high' }))
const LIKE_SCHEMA = {
  type: 'object',
  properties: {
    items: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          likeness: { type: 'number', description: '1-10, 10 = unmistakably the same character' },
          kept: { type: 'string' },
          lost: { type: 'string' },
          artifacts: { type: 'string', description: 'visible seams, smears, mismatched choker/neck, background repair, etc.' },
        },
        required: ['id', 'likeness', 'kept', 'lost', 'artifacts'],
      },
    },
  },
  required: ['items'],
}
const likeThunk = () => agent(`You judge likeness and finish quality. The canon character is in ${S}/venice_help/turnaround/final/clothed_front.png and clothed_hisleft.png. Four variants are in ${W}/options/<A|B|C|D>/front.png and hisleft.png. Downscale for overview, and crop the head/neck and hands at full resolution to inspect.
For each variant: rate likeness to the canon 1-10 (10 = unmistakably the same character; the user loves the original face and wants it kept), say what identity features are kept and what is lost, and list any visible artifacts (seams, smears, background repair halos, choker not fitting the neck, mismatched line weight, fangs or teeth that appeared). Do not judge age. Do not read any NOTES or PLAN files.`, { label: 'likeness', phase: 'Judge', schema: LIKE_SCHEMA, effort: 'high' })
const judged = await parallel([...judgeThunks, likeThunk])
const judges = judged.slice(0, 3)
const like = judged[3]

// decode codes back to items
const results = {}
for (const item of ['CTRL', 'A', 'B', 'C', 'D']) results[item] = { judges: [], likeness: null }
judges.forEach((jr, i) => {
  if (!jr) return
  const map = CODES[judgeIds[i]]
  const rev = {}
  Object.keys(map).forEach(k => { rev[map[k]] = k })
  for (const it of jr.items) {
    const key = rev[it.code] || rev[String(it.code).replace(/\.png$/, '').replace(/_half$/, '')]
    if (key) results[key].judges.push({ judge: judgeIds[i], age_low: it.age_low, age_high: it.age_high, verdict: it.verdict, drivers: it.drivers })
  }
})
if (like) for (const it of like.items) { const k = String(it.id).trim().toUpperCase().slice(0, 1); if (results[k]) results[k].likeness = it }
for (const k of Object.keys(results)) {
  const r = results[k]
  const n = r.judges.length
  const allAdult = n === 3 && r.judges.every(x => x.verdict === 'unmistakably_adult')
  const minLow = n ? Math.min(...r.judges.map(x => x.age_low)) : null
  r.age_pass = allAdult && minLow !== null && minLow >= 20
  r.min_age_low = minLow
  r.likeness_pass = k === 'CTRL' ? true : !!(r.likeness && r.likeness.likeness >= 8)
  r.pass = r.age_pass && r.likeness_pass
}
log('Results: ' + Object.keys(results).map(k => k + (results[k].pass ? ' PASS' : ' no') + ' (min age ' + results[k].min_age_low + ')').join(', '))

phase('Assemble')
const asm = await agent(`You assemble the study for the user. Work only under ${W}/.
Results (decoded from the blind judges; CTRL = the current canon):
${JSON.stringify(results, null, 1)}
Plan: ${W}/PLAN.md. Builder notes: ${W}/options/*/NOTES.md.
Make:
1. ${W}/SHEET_options.png and a Drive-ready ${W}/drive/SHEET_options.jpg (long side at most 2400 px, quality 88): five columns (Current, A, B, C, D), each with front and his-left at full-body size on a plain grey background, a short label above each column, and under each column the judges' age ranges, the verdicts in plain words, and the likeness score. Then ${W}/drive/faces_closeup.jpg: the five heads at the same crop, side by side.
2. Drive-ready JPEGs of each option's front and his-left in ${W}/drive/ (long side 2000 px, quality 88).
3. ${W}/FOR_THE_USER.md in plain, short English for a non-technical reader: what was tried and why, what each option changes, what the blind reviewers said (ages and verdicts, without jargon), which options pass both the age read and likeness, and the choice to make. Say plainly that nudes would only be made from an option the user picks that passed, with a fresh review. No AI model names; no file-system jargon beyond file names.
Open every image you make and check it. Return a short summary with file paths and which options passed.`, { label: 'assemble', phase: 'Assemble' })

return { plan_options: plan.options.map(o => ({ id: o.id, name: o.name })), builders: [b1, b2], packed, results, assemble: asm }
