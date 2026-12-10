export const meta = {
  name: 'his-mouth',
  description: 'Give Taylor a mouth that is him (smug, bitchy, stuck-up, not shy): 4 mouth options on the front view, brief check, a blind vibe read, lineup for the user to pick',
  phases: [
    { title: 'Plan', detail: 'measure the mouth, define 4 options' },
    { title: 'Build', detail: 'mouth-only masked edits, bites kept' },
    { title: 'Check', detail: 'against the brief; pick the best; optional lighter nose blush on it' },
    { title: 'Vibe read', detail: '3 context-free readers describe the vibe of each, coded' },
    { title: 'Report', detail: 'lineup and face close-ups for the user' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/mouth`
const CTRL = `${S}/fly_closed/final/clothed_front.png`
const CODES = args.codes
const VR = ['v1', 'v2', 'v3']

const BRIEF = `The user (who created Taylor) said, verbatim: "I never thought about his mouth. I guess we should chanfe at least that part if it doesnt reflect him correctly. Regardless if he passes or not, we should change it. Cus he isnt shy and modest, thats for sure."
Why: blind readers described his current small closed pout (corners slightly down) as "sulky, guarded, shy-defiant", "pouty, self-conscious". That is not him.
WHO HE IS: Taylor Rae Boyd, the user's original character, a small bitchy femboy man from East Texas: proud, vain, mischievous, "a permanent smirk or sneer", knows he's hot, stuck-up and taunting, sexually confident, never shy or modest. Soft femme face, button nose, heavy-lidded eyes, low straight brows, thick winged liner.
The user's look references (understanding only; never feed to an image model; never copy another character's design): ${S}/venice_help/refs_user3/ (01 the smug half-lidded femboy smile is the closest; 02 goth taunt and 03 smirk for the bitchy confidence).
His mouth now (${S}/venice_help/him/HIM_DETAILS.md, "Nose and mouth" and the piercing table): small (~44 px wide, x 819-863), closed, corners very slightly down; upper lip thin dusty rose #C97676, lower lip fuller #D78D8C-#D98989 with a pale highlight; two black ball-stud vampire bites just under the lower lip near each corner.
KEEP: everything except the mouth (and, only in the one marked variant, the blush across the nose): eyes, brows, nose, septum ring, moles, freckles, hair, face shape, chin, makeup, the body, outfit (fly closed), A-pose, background. Lip colour stays his dusty rose (no lipstick). Both vampire bites stay, moved only as much as the new lip corners need. Mouth size stays small and femme; never a wide masculine grin, never a heavy jaw.`

const RULES = `
RULES
- Front view only. Base: ${CTRL} (1664x2496). Output only under ${W}/. Never write to ${S}/venice_help/, ${S}/fly_closed/, ${S}/body2d/, ${S}/true_blind*/, /home/user/kyoko-agent/.
- Never open: the open-fly OG images (${S}/venice_help/turnaround/final/), adult_cues/ or adult_femme/ images (their tools/ code may be reused), fly_half/, fire2/, refs_excluded/, refs_drive/, nipref/, nude_*, any path with cb07da2d, /root/.claude/uploads/. ${S}/fire/options/H1/ may be looked at (its smirk is one earlier attempt; likeness 9) but do not copy its eyes or brows.
- Image-model edits: python3 ${S}/venice_help/turnaround/tools/vimg.py (read its source; "status" before and after); masked edits on the mouth area only (a small mask around the lips and bites), composited over the base, then canon pixels pasted back everywhere outside the mouth. Pixel/vector repainting of the lip lines is fine and often better at this size. Cap $3 for this job; the balance must never drop below $25; log spend to ${W}/spend.jsonl. Prompts describe the clothed character's expression and say "adult man"; never write an age number. Never reword a prompt to get past a content filter.
- Match his line weight and colour, the cel-shading, and the lip colours exactly. Look at every result at 1x, 3x on the mouth, and full-body thumbnail, next to the base. No seams, halos, smudges, or asymmetry he doesn't have on purpose.
- Scratch in /dev/shm, cleaned after; delete explicit paths only. No AI model or tool names in user-facing notes.`

phase('Plan')
const plan = await agent(`${BRIEF}\n${RULES}\n\nWrite ${W}/PLAN.md: measure the mouth area at 1x and 3x (lip line strokes, widths, colours, highlight, bite positions, the distance to nose and chin). Define 4 mouth options, all closed or barely parted, small and femme, each clearly NOT shy or sulky:
- M1 smug: a closed, lopsided half-smile, one corner up (the 01 reference's energy), lower lip relaxed;
- M2 stuck-up: lips pressed flat and bored, one corner pulled up in a little smirk-sneer;
- M3 bitchy sneer: a closed smirk with the upper lip lifted a touch on one side, a hint of a tooth or canine at most;
- M4 taunting: lips just parted in a cocky smirk, the tip of the upper teeth showing at most.
Give each exact geometry (corner heights in px, which side, lip shapes) at his tiny mouth size, and say which side the smirk goes based on his face (his part, his hair, the moles). Return the plan.`, { label: 'plan', phase: 'Plan', effort: 'high' })

phase('Build')
const built = await agent(`${BRIEF}\n${RULES}\n\nBuild M1-M4 from ${W}/PLAN.md into ${W}/options/<M>/front.png, each with NOTES.md (method, geometry, spend) and mouth_3x.png (base vs option). Then ${W}/work/lineup.jpg (base and M1-M4: full body, and a face crop at 2x) and look at it.\nPLAN:\n${plan}\nReturn what you built, spend, and anything you could not do.`, { label: 'build', phase: 'Build', effort: 'high' })

phase('Check')
const CS = { type: 'object', properties: {
  options: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, still_him: { type: 'number' }, smug_bitchy: { type: 'number' }, shy_or_sulky: { type: 'number' },
    femme: { type: 'number' }, masculine: { type: 'number' }, bites_ok: { type: 'boolean' }, artifacts_found: { type: 'boolean' }, notes: { type: 'string' } },
    required: ['name', 'still_him', 'smug_bitchy', 'shy_or_sulky', 'femme', 'masculine', 'bites_ok', 'artifacts_found', 'notes'] } },
  best: { type: 'string' }, why: { type: 'string' } }, required: ['options', 'best', 'why'] }
const check = await agent(`${BRIEF}\n\nCheck M1-M4 in ${W}/options/ next to the base ${CTRL}. You did not build them. Look at full body, face at 1x and the mouth at 3x.
Rate each 0-10: still_him, smug_bitchy (the user's ask), shy_or_sulky (must be low), femme, masculine (must be low); bites_ok (both vampire bites present and sitting right at the new corners); artifacts_found. Pick the best option (highest smug_bitchy with still_him >= 8, femme >= 7, masculine <= 2, no artifacts). If none qualifies, say exactly what to fix.`, { label: 'check', phase: 'Check', schema: CS, effort: 'high' })
const best = ['M1', 'M2', 'M3', 'M4'].includes(check.best) ? check.best : 'M1'
const blush = await agent(`${BRIEF}\n${RULES}\n\nMake one more variant: ${best} (${W}/options/${best}/front.png) with the heavy blush across the bridge of his nose lightened to a faint flush, keeping the cheekbone blush and all freckles as they are (readers called the nose blush shy). Write ${W}/options/${best}B/front.png with NOTES.md and face_2x.png. Pixel work only; no image model. Return what you changed.`, { label: 'blush', phase: 'Check', effort: 'medium' })

phase('Vibe read')
const ITEMS = ['CTRL', 'M1', 'M2', 'M3', 'M4', `${best}B`]
const MAP = Object.fromEntries(VR.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[r][i]]))]))
await agent(`Make 3 blind packs of FACE close-ups. Items: CTRL = ${CTRL}; ${ITEMS.slice(1).map(it => `${it} = ${W}/options/${it}/front.png`).join('; ')}.
For each item crop the same head-and-shoulders box (same coordinates for all, from just above the hair to the collarbones), scale to 1024 px wide, PNG with all metadata stripped, no labels. Codes (item=code) per reader: ${VR.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join(' | ')}.
Write ${W}/vibe/<reader>/<code>.png; nothing else in those folders. Key in ${W}/work/vibe_key.json. Return the file list.`, { label: 'pack', phase: 'Vibe read', effort: 'medium' })
const VS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, expression_in_three_words: { type: 'string' }, vibe: { type: 'string' },
  confident: { type: 'number' }, smug: { type: 'number' }, shy: { type: 'number' }, sulky: { type: 'number' }, femme: { type: 'number' } },
  required: ['code', 'expression_in_three_words', 'vibe', 'confident', 'smug', 'shy', 'sulky', 'femme'] } } }, required: ['items'] }
const vibes = await parallel(VR.map(r => () => agent(
`You're helping write expression notes for a character artist. Open every PNG in ${W}/vibe/${r}/ (face close-ups of one character with different expressions). Do not open any other folder or file.
For each image (by its file code): describe the expression in three words, the vibe it gives off in one sentence, and rate 0-10 how confident, smug, shy, sulky and femme it reads. Describe what you actually see.`, { label: `vibe:${r}`, phase: 'Vibe read', schema: VS, agentType: 'Explore', effort: 'medium' })))
const vt = {}
for (const it of ITEMS) vt[it] = { words: [], vibe: [], confident: [], smug: [], shy: [], sulky: [], femme: [] }
VR.forEach((r, k) => { const res = vibes[k]; if (!res) return
  const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
  for (const x of res.items) { const it = inv[x.code]; if (!it) continue; const t = vt[it]
    t.words.push(x.expression_in_three_words); t.vibe.push(x.vibe); for (const k2 of ['confident', 'smug', 'shy', 'sulky', 'femme']) t[k2].push(x[k2]) } })

phase('Report')
const report = await agent(`${BRIEF}\n\nWrite the mouth report. Plan ${W}/PLAN.md; build: ${built}\nCheck: ${JSON.stringify(check)}\nNose-blush variant: ${blush}\nBlind vibe read (3 readers, unblinded): ${JSON.stringify(vt)}
1. ${W}/RESULT.md: each option, the check scores, the readers' words and scores, and a recommendation.
2. ${W}/FOR_THE_USER.md in plain short words: what each mouth is, what the readers said, which one is recommended and why, and that his app and canon change only after they pick (then it goes onto his side views, his app's face pieces and his written look).
3. ${W}/drive/mouths_faces.jpg: face close-ups of the current mouth and every option, labelled plainly ("Now", "Smug", "Stuck-up", "Bitchy sneer", "Taunting", and the blush variant), and ${W}/drive/mouths_full.jpg (full body, same labels). Clothed only. Look at both.
Return a 12-line summary and the file paths.`, { label: 'report', phase: 'Report', effort: 'high' })

return { check, best, vibes: vt, report }
