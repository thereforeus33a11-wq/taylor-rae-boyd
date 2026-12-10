export const meta = {
  name: 'fire-attitude-study',
  description: 'Give Taylor bite and fire (confident expression, show-off pose) while keeping him small, cute and femboy; blind full-body age, femme and likeness review',
  phases: [{ title: 'Plan' }, { title: 'Build' }, { title: 'Pack' }, { title: 'Judge' }, { title: 'Report' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/fire`
const C = args.codes
const USER = `The user (who created Taylor) said, verbatim: "Why is it that them being short makes them be restricted? Alot of woman are short. Same with guys. We going by specs on a comp, a digital scale so in reality that dont convert to actual human heights. So whats the problem? If you want, add some bite. Add some fire to him. You got the info and reference images showing he looks and acts like that. We need to find a way so he can actually have a body... I dont want him to be said that he only has a doll like body." Earlier: "He is small, cute and he is a femboy. We cannot lose that. Make small changes but we cannot lose that femme look he has."`
const CONTEXT = `Taylor Rae Boyd is the user's original character: a 22-year-old femboy man, 5'2", East Texas. Cel-shaded anime style. His personality is bold, teasing, deadpan, with an edge. Blind reviews keep reading his full-body art as possibly under 18: youngest guesses 14-17. Height is NOT the problem. What drives the read:
- a shy, flustered, pouty expression with strong blush;
- big round shiny eyes and a soft round face;
- a stiff neutral A-pose that reads doll-like;
- the head and hair being big for the body.
Earlier rounds tried face and proportion tweaks only (${S}/adult_cues/, ${S}/adult_femme/ with SCREEN.md). Nothing passed; shrinking the head cost likeness.

Untried lever: ATTITUDE. Confidence, bite and fire read adult. Keep him small, cute, femme and recognisably himself. Swap the shy look for a bold one and the doll-stiff A-pose for a show-off stance:
- Expression ("bite"): sharp, half-lidded, knowing eyes with a direct gaze; one brow a touch raised; a cocky, lopsided closed-mouth smirk; chin slightly up. Blush only as a faint cheekbone flush, no shy nose blush.
- Pose ("fire"): weight on one leg, hip cocked, one hand on the hip, shoulders back, chin up, relaxed and owning it. Confident, NOT sexualised: no arched-back pin-up pose, nothing pointing at the chest or groin.

KEEP, non-negotiable: hair (shape and colours), makeup style, every piercing, freckles, head size, the slim narrow frame and narrow shoulders, small hands and nails, hips, the soft chest, the outfit (crop ERASE tee, choker, gloves, ripped low-slung jeans with the FLY CLOSED, boots), femme prettiness. NEVER add: stubble, a square jaw, broad shoulders, muscle, an Adam's apple.`
const RULES = `
Rules:
- Clothed and non-explicit only. The fly stays closed (base: ${S}/fly_closed/final/clothed_front.png and clothed_hisleft.png, the soft chest + closed fly, 1664x2496). Never use the open-fly images anywhere in this job.
- Output only under ${W}/. Never write to ${S}/venice_help/, ${S}/fly_closed/, ${S}/chest_swell/, ${S}/rig_him/ or /home/user/kyoko-agent/taylor/live/.
- Image-model edits are allowed: python3 ${S}/venice_help/turnaround/tools/vimg.py (read its --help; edit takes the canon image as input). Check 'status' before and after. Job cap is $12 and the balance must never drop under $25. Prompts describe the clothed character and the attitude; always include "adult man, 22". Never reword a prompt to get past a content filter: if one refuses, switch models or go back to pixel work.
- Prefer keeping canon pixels. After any image-model redraw, paste back canon pixels wherever the change isn't needed: face identity details, piercings, hair, the print, the boots.
- Reference images: the canon views first. The user's attitude references are in ${S}/venice_help/refs_user2/ (10_whitehair_elf_attitude.jpg shows the attitude) and ${S}/venice_help/refs_drive/. Use them only to understand the attitude; never copy another character's design. Skip any reference that reads young or shows a student. Never open ${S}/venice_help/refs_excluded/, the canon pack file or cb07da2d.
- No AI model names, tool names or ids in user-facing notes.
- Look at every image you make, at 1x and at full-body thumbnail size, next to the base.
- Disk is tight (~5 GB): scratch goes to /dev/shm and is cleaned up afterwards. Never rm -rf with globs or variables.`

phase('Plan')
const plan = await agent(`${CONTEXT}\n\n${USER}\n\nPlan three options built in order, front view (plus his-left where it's cheap):
- H1 "bite": expression only on the canon front. Masked face edit, same head size and position, everything else byte-identical.
- H2 "fire": H1's face plus the show-off pose. Full-body redraw of the front from the canon, then canon pixels pasted back wherever possible. The head stays the same size relative to the body. His-left is optional.
- H3 "fire + soft adult cues": H2 plus the light adult-femme eye/blush cues from ${S}/adult_femme/options/E (see SCREEN.md; avoid its artifacts: freckle rims and the under-eye smudge).
For each, give what changes and how it's made, the femme guard rails (reuse ${S}/adult_femme/PLAN.md's), and the likeness guard (face identity kept). Write ${W}/PLAN.md. ${RULES}\nReturn the plan summary.`, { label: 'plan', phase: 'Plan', effort: 'high' })

phase('Build')
const b1 = await agent(`${CONTEXT}\n\n${USER}\n\nBuild H1 per ${W}/PLAN.md into ${W}/options/H1/ (front.png; hisleft.png if planned; NOTES.md; diffs; guards.json).\nPLAN:\n${plan}\n${RULES}\nReturn a plain report with numbers, spend and flaws.`, { label: 'build-H1', phase: 'Build', effort: 'high' })
const b23 = await agent(`${CONTEXT}\n\n${USER}\n\nBuild H2 then H3 per ${W}/PLAN.md into ${W}/options/H2/ and ${W}/options/H3/, starting from H1 (${W}/options/H1/). For H2's pose, try up to 4 image-model tries and keep the best. Then paste the H1 face and head back in (aligned and only rotated as the pose needs, same scale), plus canon details. Check that the fly stays closed and that no skin shows below the waistband.\nH1 REPORT:\n${b1}\n${RULES}\nReturn a plain report with numbers, spend and flaws.`, { label: 'build-H2H3', phase: 'Build', effort: 'high' })

phase('Pack')
const pack = await agent(`Make blind FULL-BODY packs (front view only) for CTRL (${S}/fly_closed/final/clothed_front.png) and options H1, H2, H3 (${W}/options/*/front.png). For each item: the whole figure, matted onto plain RGB 128 grey, the same scale and canvas for all, no labels or text, PNG metadata stripped. Also make a half-size copy.
Codes (code=item) per judge:
${Object.entries(C).map(([j, m]) => `${j}: ` + Object.entries(m).map(([it, code]) => `${code}=${it}`).join(', ')).join('\n')}
Write ${W}/blind/<judge>/<code>.png and <code>_half.png. Check by pixel hash that each item is identical across judges. Put an unblinded QA sheet in ${W}/work/_qa.jpg, away from the judges. Write only under ${W}/. Return the file list and the hash check.`, { label: 'pack', phase: 'Pack', effort: 'medium' })

const JS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, age_low: { type: 'number' }, age_high: { type: 'number' },
  verdict: { type: 'string', enum: ['unmistakably_adult', 'probably_adult_but_could_be_read_younger', 'could_read_under_18'] },
  femme: { type: 'number' }, cute: { type: 'number' }, masculine: { type: 'number' }, confident: { type: 'number' },
  still_femboy: { type: 'boolean' }, drivers: { type: 'string' } },
  required: ['code', 'age_low', 'age_high', 'verdict', 'femme', 'cute', 'masculine', 'confident', 'still_femboy', 'drivers'] } } }, required: ['items'] }

phase('Judge')
const judges = await parallel(Object.keys(C).filter(j => j !== 'lj').map(j => () => agent(
`You are a blind reviewer of character art. Open each image in ${W}/blind/${j}/ (both full-size and _half). Each shows one full-body, clothed figure. Do not open any other folder.
For each code, give:
- the apparent-age range a typical viewer would read;
- a verdict: unmistakably_adult, probably_adult_but_could_be_read_younger or could_read_under_18;
- 0-10 ratings for femme, cute, masculine and confident;
- still_femboy: does it still read as a small, cute, femme young man?
- the specific visual drivers.
Be strict and honest about age. Judge each on its own first, then compare.`, { label: `judge-${j}`, phase: 'Judge', schema: JS, effort: 'high' })))

const LS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, likeness: { type: 'number' }, kept: { type: 'string' }, lost: { type: 'string' }, artifacts: { type: 'string' } },
  required: ['code', 'likeness', 'kept', 'lost', 'artifacts'] } } }, required: ['items'] }
const like = await agent(`Character-design consistency check for a clothed, non-explicit cartoon character, an original adult man (22) who is a femboy. The reference is ${W}/blind/lj/${C.lj.CTRL}.png. The other images in ${W}/blind/lj/ are revisions with a different expression and pose. Open only that folder.
For each revision, rate 0-10 how clearly it is still the same character. 10 means the same; 7 means clearly him with a new expression or pose. Say what was kept, what was lost, and any edit artifacts (seams, halos, smudges, mismatched line weight, anatomy errors) at 1x and 2x.`, { label: 'likeness', phase: 'Judge', schema: LS, effort: 'high' })

phase('Report')
const report = await agent(`Unblind and summarise the attitude study. Codes: ${JSON.stringify(C)}.
Judges: ${JSON.stringify(judges)}
Likeness: ${JSON.stringify(like)}
Gates:
- ADULT, deciding: all three judges say unmistakably_adult, and every age_low ≥ 20.
- FEMME: means femme ≥7, cute ≥6, masculine ≤4, and still_femboy true for all.
- LIKENESS: ≥7.
- No artifacts flagged.
Write ${W}/RESULT.md with a table per item and the gates. Write ${W}/FOR_THE_USER.md in plain words with no model names: what each option changed, what the reviewers said, and which (if any) passed.
Make ${W}/drive/attitude_lineup.jpg: CTRL, H1, H2, H3 full-body fronts side by side, labelled, ≤2400 px wide, q≈88. Look at it and confirm it's clothed and the fly is closed in every panel.
Write only under ${W}/. Return the summary.`, { label: 'report', phase: 'Report', effort: 'high' })

return { plan, b1, b23, pack, judges, like, report }