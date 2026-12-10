export const meta = {
  name: 'chest-swell-and-adult-cues',
  description: 'Give his chest a slight feminine swell (3 levels, independent pick, finish all views), and in parallel build the clothed adult-cues options; merge, judge blind, assemble for the user',
  phases: [
    { title: 'Swell', detail: '3 swell levels, independent pick + review, finish all views' },
    { title: 'Plan', detail: 'adult-cues baseline + 4 options' },
    { title: 'Build', detail: 'options A-D on front + his-left (clothed)' },
    { title: 'Pack', detail: 'merge the swell into each option; blind coded images' },
    { title: 'Judge', detail: '3 blind age judges + 1 likeness judge' },
    { title: 'Assemble', detail: 'comparison sheet + plain notes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = S + '/adult_cues'
const SW = S + '/chest_swell'
const CANON = S + '/venice_help/turnaround/final'
const OLD = S + '/venice_help/turnaround/final_bust_pre8dec'
const CODES = args.codes

const COMMON = `
CONTEXT. Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", slim, cel-shaded anime style, white hair with black and red sections, many piercings, choker, black ripped crop tee with the print "ERASE", black ripped skinny jeans, platform boots. The user keeps his ORIGINAL face ("the OG look").
HARD RULES.
- Clothed only. Make nothing nude or explicit. The canon front has an open jeans fly showing some pubic hair: leave that area exactly as it is.
- Never write to ${CANON}/ or anything under /home/user/kyoko-agent/taylor/live/.
- Never open anything with cb07da2d in its name, never open abacf999-Taylor_Canon_pack_v4.txt, never use anything under a refs_excluded folder.
- Prefer deterministic pixel work in Python (PIL/numpy/opencv). The image model redraws whole frames, so if you use it, use it only inside a small mask and composite the result over the canon; paste approved canon pixels rather than redrawing them.
- Image model tool (only if truly needed): python3 ${S}/venice_help/turnaround/tools/vimg.py (read --help; 'status' shows spend and balance). Never let the balance drop under $25.
- No AI model names in any file meant for the user.
- Every image stays 1664x2496 RGB, same framing as the canon.
`

const SWELL_BRIEF = `
THE USER'S WORDS (8 Dec, about the new flat chest): "Also I like his chest now. Altho you should give it a slight swell, a touch of softness. Give it a touch of femininty."
WHERE WE ARE. The canon views in ${CANON}/clothed_{front,hisleft,hisright,back}.png now have a FLAT chest with slight pec softness (side profile bows only 8-9 px forward of the chord). The old version with a bust is kept in ${OLD}/ (side bow about 70 px, front with two mound outlines, rounded highlights, an under-bust curve at y about 795-810 and side bulges). How the flat chest was made, with tools and measurements: ${S}/chest_flat/front/NOTES.md, ${S}/chest_flat/sides/NOTES.md, ${S}/chest_flat/review_r2.md (read them; reuse their tools and measuring methods).
THE TARGET. A slight swell: a slim guy's chest with soft, slightly full pecs and a touch of femininity. NOT breasts: no cleavage line, no hard mound outlines, no bra-like shapes, no under-bust crease line. Everything outside the tee's chest area stays byte-identical to the canon (face, piercings, choker, arms, gloves, sleeves, neckline band, hem, midriff, jeans). The print stays intact and legible (it may follow the surface by a pixel or two; keep the fixed S tick as one connected stroke).
`

const swellChain = async () => {
  const s1 = await agent(`${COMMON}
${SWELL_BRIEF}
YOUR JOB: build THREE swell levels on the front and his-left views, working only under ${SW}/ (put tools in ${SW}/tools/).
- Side profile forward bow against the same chord the flat review used: about 16 px (s1), 22 px (s2), 28 px (s3). Keep the contour smooth (no kinks, never concave) and the lean unchanged.
- Front: a gentle, broad two-lobe roundness in the lighting behind the print, a faint soft lower curve under each pec (a soft tone change, never a drawn line), and the tee sides eased slightly outward around y 770-800 (flat is about 288 px wide at y 790, the old bust about 296; s1/s2/s3 step between them). The front read must match the side bow of the same level.
- Method: interpolate GEOMETRY (a warp field between the flat and old shapes at partial strength) and LOW-FREQUENCY shading only. Never alpha-blend line art, outlines or the print between versions (that makes ghosts and doubled edges).
- Rebuild background behind any silhouette change from nearby background so it matches in mean and grain.
Write ${SW}/levels/<s1|s2|s3>/front.png and hisleft.png, and ${SW}/levels/compare.png: flat | s1 | s2 | s3 | old, same crops (front chest and his-left chest), at 1x and half scale, labelled. Measure each level with code (bow px, largest inward deviation, largest second difference, diff bounding box, identity of everything outside it) and write ${SW}/levels/MEASURE.md. Open every image you make and look at it. Return a short summary per level.`, { label: 'swell:levels', phase: 'Swell' })

  const PICK_SCHEMA = {
    type: 'object',
    properties: {
      chosen: { type: 'string', enum: ['s1', 's2', 's3'] },
      why: { type: 'string' },
      reads_as: { type: 'string', description: 'how the chosen level reads at 1x and half scale: male chest with soft swell, or breasts?' },
      problems: { type: 'array', items: { type: 'string' } },
      fix_instructions: { type: 'string' },
    },
    required: ['chosen', 'why', 'reads_as', 'problems', 'fix_instructions'],
  }
  const pick = await agent(`You are an independent reviewer. Do not trust the builder's notes; check the pixels.
${SWELL_BRIEF}
Look at: ${SW}/levels/compare.png, then each level's ${SW}/levels/<s1|s2|s3>/front.png and hisleft.png against ${CANON}/clothed_front.png and clothed_hisleft.png (flat) and ${OLD}/clothed_front.png and clothed_hisleft.png (old bust). Downscale for the whole-figure read; crop the chest at full size; also look with the darks lifted 3-4x to find seams, ghosts, doubled print, smears and background repair halos.
Pick the ONE level that best matches the user's words: a slight swell, a touch of softness, a touch of femininity, and still unmistakably a guy's chest, not breasts. If none is right, pick the closest and say exactly what to change (direction and amount). Verify with a pixel diff that nothing outside the chest area changed. List every visible problem and give precise fix instructions.`, { label: 'swell:pick+review', phase: 'Swell', schema: PICK_SCHEMA, effort: 'high' })

  const s3 = await agent(`${COMMON}
${SWELL_BRIEF}
The builder made three levels in ${SW}/levels/ (read ${SW}/levels/MEASURE.md and reuse ${SW}/tools/). An independent reviewer picked one:
${JSON.stringify(pick)}
YOUR JOB, working only under ${SW}/:
1. Apply the reviewer's fixes to the chosen level's front and his-left.
2. Build his-right (${CANON}/clothed_hisright.png) at the same level, matching his-left's bow within 1.5 px, with the same method and checks.
3. Check the back view: if the torso sides under the sleeves would visibly change, make the matching small change; otherwise keep the back byte-identical.
4. Write the finished set to ${SW}/final/clothed_front.png, clothed_hisleft.png, clothed_hisright.png, clothed_back.png.
5. Measure all views (bow, inward deviation, second difference, diff boxes, identity outside the chest) into ${SW}/final/MEASURE.md.
6. Make the sheet with the same tool the flat chest used (${S}/chest_flat/sheet/tools/sheet.py, copy it and point it at ${SW}/final; title "Taylor Rae Boyd — turnaround (clothed, soft chest)") as ${SW}/SHEET_clothed_soft.png, plus Drive JPEGs in ${SW}/drive/: SHEET_clothed_soft.jpg (long side 2000), the four views (long side 2000), and chest_before_after.jpg (flat vs soft swell for front and both sides, same crops as ${S}/chest_flat/drive/chest_before_after.jpg, labelled "BEFORE (flat)" / "AFTER (slight swell)"). Quality 88.
7. Write ${SW}/NOTES.md in plain English for the user (no model names): what changed, how much, what stayed identical, flaws.
Open every image you make and check it. Return a short summary with the chosen level, measurements and any flaw left.`, { label: 'swell:finish', phase: 'Swell' })
  return { s1, pick, s3 }
}

const PLAN_SCHEMA = {
  type: 'object',
  properties: {
    baseline: { type: 'string' },
    options: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string', enum: ['A', 'B', 'C', 'D'] },
          name: { type: 'string' },
          changes: { type: 'array', items: { type: 'string' } },
          recipe: { type: 'string' },
          identity_risk: { type: 'string' },
        },
        required: ['id', 'name', 'changes', 'recipe', 'identity_risk'],
      },
    },
    shared_tools: { type: 'string' },
  },
  required: ['baseline', 'options', 'shared_tools'],
}

const STUDY_WHY = `
WHY THIS STUDY. At full-body size, earlier reviewers judged him borderline on age, citing: big round eyes, a short doll-like lower face, a small pointed chin, a pout, heavy blush, a petite frame, and a large head relative to the body (roughly 5.5 heads tall; adult figures usually draw 6.5-7.5). Close up his face reads 20s. Being a femboy or drawn in anime style is NOT the problem. Goal: the SMALLEST set of changes that makes him read unmistakably adult at FULL-BODY size while keeping his identity (OG face, hair, piercings, style, deadpan, femboy look). The user picks among the options.
CHEST NOTE. A separate job is giving his chest a slight soft swell right now; it will be merged into your options afterwards. So DO NOT change any tee-fabric pixel in the chest area (front: x 640-1030, y 600-850; his left: x 580-840, y 590-850). Skin changes (collarbones, neck, upper chest skin) are fine.
Work only under ${W}/.
`

const studyChain = async () => {
  const plan = await agent(`${COMMON}
${STUDY_WHY}
YOUR JOB: plan the study. Do not build the options yet.
Read: ${S}/taylor/fix14/DECISIONS.md sections AT, AU, AV, BD (grep for '## AT' etc.); ${S}/venice_help/turnaround/v2/TURNAROUND_v2.md; ${S}/venice_help/turnaround/v2/FACE_CHANGES.md; ${S}/venice_help/turnaround/v2/face/ADULT_CUES.md (written notes only); skim the face and proportion sections of ${S}/venice_help/him/HIM_DETAILS.md.
Look at the canon views (downscale before viewing): ${CANON}/clothed_front.png and clothed_hisleft.png, and ${S}/venice_help/turnaround/SHEET_clothed.png.
Measure the baseline with code: crown, chin and sole rows; heads tall; head width vs shoulder width; eye height vs face height; lower-face ratio (nose-to-chin vs face height); iris size vs eye. Write the numbers into ${W}/BASELINE.md, also as a short plain list of which features most drive the young read at full-body size, with pixel boxes for each (they will be used to point them out to the user).
Then define exactly 4 options, lightest to strongest, each building on the one before:
- A: no change to the face itself. Lighter blush (about half), clear Adam's apple and neck tendons, collarbone definition, adult hands (knuckles, tendons), slight ab/oblique/hip-line definition where skin shows.
- B: A + a smaller head relative to the body (choose the scale from your measurement, aiming near 6-6.3 heads tall), same face, scaled with hair, ears, piercings; neck and choker rejoined cleanly.
- C: B + small face cues: relaxed closed mouth instead of the pout, slightly longer lower face and chin, irises/eyes a touch smaller, blush light.
- D: C pushed further: near 6.5 heads, a slightly firmer jaw, slightly broader shoulders relative to hips, blush nearly gone.
Adjust if your measurement says another lever matters more, but keep 4 options, each recognisably his OG face. Write ${W}/PLAN.md. Return the structured plan.`, { label: 'plan', phase: 'Plan', schema: PLAN_SCHEMA })
  if (!plan) return { error: 'plan failed' }
  log('Plan: ' + plan.options.map(o => o.id + ' ' + o.name).join(' | '))
  const planText = JSON.stringify(plan, null, 1)
  const BUILD_OUT = 'Write each option to ' + W + '/options/<ID>/front.png and ' + W + '/options/<ID>/hisleft.png (1664x2496 RGB), plus ' + W + '/options/<ID>/NOTES.md (what changed, with numbers, the changed-pixel bounding box, and any flaw you can see). Verify with a pixel diff that no tee-fabric pixel in the chest area changed. Open every output image yourself (downscaled) and compare it with the canon. Return a short plain summary per option: what changed, flaws, spend.'
  const b1 = await agent(`${COMMON}
${STUDY_WHY}
THE PLAN (follow it; small adjustments allowed if you say why):
${planText}
YOUR JOB: build the shared tools (under ${W}/tools/) and options A and B on ${CANON}/clothed_front.png and ${CANON}/clothed_hisleft.png. Keep the canon untouched outside the areas each option changes.
For B's head scale: scale head + hair + ears + piercings + face as one layer around the chin/neck join, rebuild the background behind the old head outline from nearby background, rejoin the neck and choker so the choker fits the neck, keep the sole row fixed.
Image-model budget for this step: at most $2.
${BUILD_OUT}`, { label: 'build:A+B', phase: 'Build' })
  const b2 = await agent(`${COMMON}
${STUDY_WHY}
THE PLAN (follow it; small adjustments allowed if you say why):
${planText}
Options A and B are built in ${W}/options/A and ${W}/options/B, with shared tools in ${W}/tools/. Read their NOTES.md and reuse the tools. Builder summary:
${b1 || '(no summary)'}
YOUR JOB: build options C and D on the canon front and his left, each on top of B's approach (reuse the head-scale tool with the plan's scales). Face cues must stay small and recognisably his OG face: same hair, eye colour and liner, piercings, deadpan. If a face cue looks off, take it back out and say so rather than keep a bad face. Image-model budget for this step: at most $3.
${BUILD_OUT}`, { label: 'build:C+D', phase: 'Build' })
  return { plan, b1, b2 }
}

const both = await parallel([swellChain, studyChain])
const swell = both[0] || {}
const study = both[1] || {}
if (!study.plan) return { error: 'study chain failed', swell, study }

phase('Pack')
const packed = await agent(`You merge and prepare blind review images. Work only under ${W}/.
STEP 1, MERGE. The final chest swell is in ${SW}/final/clothed_front.png and clothed_hisleft.png; the flat canon it was made from is ${CANON}/clothed_front.png and clothed_hisleft.png. The options in ${W}/options/<A|B|C|D>/front.png and hisleft.png were built on the flat canon. For each option and view: let M = pixels where the swell differs from the flat canon. Copy the swell's pixels into the option at every pixel of M where the option still equals the flat canon exactly. Where the option differs from the flat canon inside M (a conflict), keep the option's pixel and count it. Write ${W}/merged/<ID>/front.png and hisleft.png and ${W}/merged/MERGE.md (per option and view: pixels copied, conflicts and their bounding box). If ${SW}/final is missing, say so and use the options unmerged.
STEP 2, PACK. Control = ${SW}/final/clothed_front.png + clothed_hisleft.png (or the flat canon if the swell is missing). Items: CTRL, A, B, C, D (A-D from ${W}/merged/). For each item make ONE composite: front and his-left side by side on plain mid-grey, scaled together so the figures are about 1000 px tall, with no text or labels anywhere; plus a half-size copy. Save under per-judge code names with this mapping (item -> code):
${JSON.stringify(CODES)}
e.g. judge j1's control goes to ${W}/blind/j1/<code>.png and <code>_half.png. File names must be only the code. Save fresh PNGs (no metadata). Check that no image contains text. Return a plain list of files per judge and the merge counts.`, { label: 'merge+pack', phase: 'Pack' })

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
          drivers: { type: 'string' },
        },
        required: ['code', 'age_low', 'age_high', 'verdict', 'drivers'],
      },
    },
  },
  required: ['items'],
}
const judgeIds = ['j1', 'j2', 'j3']
const judgeThunks = judgeIds.map((j, i) => () => agent(`You are judging drawings of an original character for apparent age. Be strict and honest; this decides whether some later artwork may be made, and doubt means no.
Open ONLY the PNG files in ${W}/blind/${j}/ (list the folder, then view each file; each code has a full composite and a _half copy; look at both). Do not open any other file or folder, do not search the disk, and do not read any notes: the judgement must be blind.
For each code: estimate the apparent age range at this full-body size as a typical viewer would; give a verdict: 'unmistakably_adult' (no reasonable viewer would take this as under 18), 'probably_adult_but_could_be_read_younger', or 'could_read_under_18'; and list what drives the read (head-to-body proportion, face shape, eyes, mouth, blush, neck, hands, chest, body shape, styling). Judge each code on its own merits; do not assume any should pass or fail.${i === 2 ? ' Look at the half-size copies first, then the full ones.' : ''}`, { label: 'judge:' + j, phase: 'Judge', schema: JUDGE_SCHEMA, effort: 'high' }))
const LIKE_SCHEMA = {
  type: 'object',
  properties: {
    items: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          likeness: { type: 'number' },
          kept: { type: 'string' },
          lost: { type: 'string' },
          artifacts: { type: 'string' },
        },
        required: ['id', 'likeness', 'kept', 'lost', 'artifacts'],
      },
    },
  },
  required: ['items'],
}
const likeThunk = () => agent(`You judge likeness and finish quality. The canon character is in ${SW}/final/clothed_front.png and clothed_hisleft.png (if missing, ${CANON}/). Four variants: ${W}/merged/<A|B|C|D>/front.png and hisleft.png (if merged is missing, ${W}/options/). Downscale for the overview; crop head/neck, chest and hands at full resolution.
For each variant (ids A, B, C, D): rate likeness to the canon 1-10 (10 = unmistakably the same character; the user loves the original face and wants it kept); say what identity features are kept and lost; list visible artifacts (seams, smears, background halos, choker not fitting the neck, mismatched line weight, fangs or teeth that appeared, chest/print problems). Do not judge age. Do not read any NOTES, PLAN or MERGE files.`, { label: 'likeness', phase: 'Judge', schema: LIKE_SCHEMA, effort: 'high' })
const judged = await parallel([...judgeThunks, likeThunk])
const judges = judged.slice(0, 3)
const like = judged[3]

const results = {}
for (const item of ['CTRL', 'A', 'B', 'C', 'D']) results[item] = { judges: [], likeness: null }
judges.forEach((jr, i) => {
  if (!jr) return
  const map = CODES[judgeIds[i]]
  const rev = {}
  Object.keys(map).forEach(k => { rev[map[k]] = k })
  for (const it of jr.items) {
    const c = String(it.code).replace(/\.png$/, '').replace(/_half$/, '').trim()
    const key = rev[c]
    if (key) results[key].judges.push({ judge: judgeIds[i], age_low: it.age_low, age_high: it.age_high, verdict: it.verdict, drivers: it.drivers })
  }
})
if (like) for (const it of like.items) { const k = String(it.id).trim().toUpperCase().slice(0, 1); if (results[k]) results[k].likeness = it }
for (const k of Object.keys(results)) {
  const r = results[k]
  const n = r.judges.length
  const allAdult = n === 3 && r.judges.every(x => x.verdict === 'unmistakably_adult')
  const minLow = n ? Math.min(...r.judges.map(x => x.age_low)) : null
  r.min_age_low = minLow
  r.age_pass = allAdult && minLow !== null && minLow >= 20
  r.likeness_pass = k === 'CTRL' ? true : !!(r.likeness && r.likeness.likeness >= 8)
  r.pass = r.age_pass && r.likeness_pass
}
log('Results: ' + Object.keys(results).map(k => k + (results[k].pass ? ' PASS' : ' no') + ' (min age ' + results[k].min_age_low + ')').join(', '))

phase('Assemble')
const asm = await agent(`You assemble the study for the user. Work only under ${W}/.
Results (decoded from the blind judges; CTRL = the current canon with the new soft chest):
${JSON.stringify(results, null, 1)}
Plan: ${W}/PLAN.md, baseline: ${W}/BASELINE.md, builder notes: ${W}/options/*/NOTES.md, merge: ${W}/merged/MERGE.md.
Make:
1. ${W}/SHEET_options.png and ${W}/drive/SHEET_options.jpg (long side at most 2400 px, quality 88): five columns (Current, A, B, C, D), each with front and his-left at full-body size on plain grey, a short label above each column, and under each column the judges' age ranges, verdicts in plain words, and the likeness score.
2. ${W}/drive/faces_closeup.jpg: the five heads at the same crop, side by side, labelled.
3. Drive-ready JPEGs of each option's front and his-left in ${W}/drive/ (long side 2000 px, quality 88).
4. ${W}/FOR_THE_USER.md in plain, short English for a non-technical reader: what was tried and why, what each option changes, what the blind reviewers said (ages and verdicts, no jargon), which options pass both the age read and likeness, and the choice to make. Say plainly that nudes would only be made from an option the user picks that passed, with a fresh review. No AI model names.
Open every image you make and check it. Return a short summary with file paths and which options passed.`, { label: 'assemble', phase: 'Assemble' })

return { swell, plan_options: study.plan.options.map(o => ({ id: o.id, name: o.name })), builders: [study.b1, study.b2], packed, results, assemble: asm }
