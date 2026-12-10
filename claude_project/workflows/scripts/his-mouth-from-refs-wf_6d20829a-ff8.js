export const meta = {
  name: 'his-mouth-from-refs',
  description: 'Taylor\'s new resting mouth from the user\'s references (teeth showing, lips parted, wide, smug/sly/bitchy): 4 options, smiling-eyes variant on the best, two independent checks, 5-reader blind vibe read, sheets for the user to pick',
  phases: [
    { title: 'Study', detail: 'read the references, translate them to his face and style' },
    { title: 'Build', detail: '4 resting-mouth options, teeth rendered in his style, bites at the new corners' },
    { title: 'Check', detail: 'two independent checkers (craft/likeness, character fit); fixes; smiling-eyes variant on the best' },
    { title: 'Vibe read', detail: '5 context-free readers, coded face close-ups, character only' },
    { title: 'Report', detail: 'face and full-body sheets, plain notes, expression ideas for his app' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/mouth3`
const R1 = `${S}/mouth`
const R2 = `${S}/mouth2`
const REFS = `${S}/venice_help/refs_user4`
const CTRL = `${S}/fly_closed/final/clothed_front.png`
const CODES = args.codes
const VR = ['v1', 'v2', 'v3', 'v4', 'v5']

const BRIEF = `Taylor Rae Boyd is the user's original character: an adult man, a small bitchy femboy from East Texas. Proud and vain, knows he's hot, mischievous, stuck-up and taunting, sexually confident and flirty ("a bitchy, slutty, femboy whore" in the user's words), "a permanent smirk or sneer", never shy or modest. Soft femme face, button nose, heavy-lidded violet eyes, low straight brows, thick winged liner, freckles, blush. Not masculine ("Dont just make him a nanderthal").
His mouth now reads "sulky pout" to people who don't know him (small, closed, corners slightly down). Earlier rounds: ${R1}/RESULT.md (small mouths: best was a subtle smirk, still too subtle), ${R2}/PLAN.md (face measurements and a width range for a wider mouth; reuse them).
The user's direction now, verbatim: "Since the mouth was an issue and we were gonna change it. So its no problem... we want him to look like he is in his early 20s, not 18 nor 19... Lets change the mouth as we said we were going to. use the mouth images as reference." Earlier: "You can widen his mouth. Doesnt have to be small. If its more in like with who and how he is, go with that."
REFERENCES: ${REFS}/ (read ${REFS}/REFS.md first; look at every image). Understanding only: never feed them to an image model, never copy any character's design, face, hair or style. Their common thread: teeth showing, lips parted, wide, corners pulled up and out, often one side higher; a knowing, mature, not-cute smile; heavy-lidded eyes; the lower lids pushed up a touch by the cheeks when smiling.
His mouth details to keep: dusty rose lips (upper #C97676 thin, lower #D78D8C-#D98989 fuller with a pale highlight; no lipstick); two black ball-stud vampire bites just under the lower lip near each corner (move them with the corners); his line colour and weight; ${S}/venice_help/him/HIM_DETAILS.md "Nose and mouth" and the piercing table. Teeth: soft off-white with his line colour, never a hard dark outline around each tooth, never a row of separate tiles; at most small, slightly pointed canines (the references show some); a little gum or dark mouth interior only where the lips part wide.
KEEP everything else: eyes (except the smiling-eyes variant), brows, nose, septum ring, moles, freckles, blush, hair, face shape, jaw and chin outline, makeup, body, outfit (fly closed), A-pose, background. Do NOT level the head here: another job straightens his head afterwards and will carry the mouth with it. Wider is fine; masculine is not: no square jaw, no smile lines that age him into his 30s.`

const RULES = `
RULES
- Front view only. Base: ${CTRL} (1664x2496). Output only under ${W}/. Never write to ${S}/venice_help/, ${S}/fly_closed/, ${S}/body2d/, ${S}/true_blind*/, ${S}/v3/, ${R1}/, ${R2}/ (read and reuse their tools/ code and measure/ only, copied into ${W}/tools/), /home/user/kyoko-agent/.
- Never open: the open-fly OG images (${S}/venice_help/turnaround/final/ and its final_* backups), adult_cues/ or adult_femme/ images, fly_half/, fire2/, refs_excluded/, refs_drive/, nipref/, nude_*, any path with cb07da2d, /root/.claude/uploads/.
- Image-model edits: python3 ${S}/venice_help/turnaround/tools/vimg.py (read its source; "status" before and after); masked to the mouth area only (lips, teeth, bites and the skin right around them; the lower lids only for the smiling-eyes variant), composited over the base, then canon pixels pasted back everywhere outside the mask. Pixel or vector painting is fine and often cleaner; an image-model draft then repainted to his line work is also fine. Cap $3 for this job; balance never below $25; log spend to ${W}/spend.jsonl. Prompts describe the clothed character's expression and say "adult man"; never write an age number. Never reword a prompt to get past a content filter.
- Match his line weight and colour, cel shading and lip colours. Look at every result at 1x, 4x on the mouth and as a full-body thumbnail next to the base. No seams, halos, smudges, tile-teeth or asymmetry he doesn't have on purpose.
- Do not judge or pick options by how old anyone thinks he looks; judge by who he is and the references.
- Scratch in /dev/shm, cleaned after; delete explicit paths only. No AI model or tool names in user-facing notes.`

phase('Study')
const study = await agent(`${BRIEF}\n${RULES}\n\nWrite ${W}/STUDY.md. For each reference (by number), describe the mouth precisely: width against the eyes (inter-pupil distance) and the face, corner heights, which teeth show and how they are drawn (line weight, shading, how teeth meet lips), lip shapes when parted, and what the eyes and cheeks do with it. Then translate the references into 4 resting-mouth options for HIS face (his proportions from ${R2}/PLAN.md and ${R2}/measure/, his tiny lip line style, his colours), each with exact geometry in px (corners, lip curves, teeth area, canines yes/no, new bite positions) and the reference numbers it draws from:
- R1 sly toothy smirk (refs 03, 06, 08): lips parted on the smirk side over clenched teeth, the smirk corner pulled up and out, the other corner level or slightly up;
- R2 wide knowing smile (ref 01): both corners up, lips parted on a band of clenched teeth, the smirk side a touch higher;
- R3 bitchy sneer (ref 09, a touch of 06): the upper lip lifted on one side over the teeth, that corner up, the other corner flat; condescending, not angry;
- R4 taunting grin (refs 05, 02, toned down to a resting face): lips open a little more, upper teeth showing with small canines, corners up, as if about to laugh at you.
Also list 4-6 extra expressions for his app later (from refs 02, 05, 07, 09: the open laugh, the deadpan unimpressed, the full sneer, the toothy grin), with a one-line description each. Return the plan.`, { label: 'study', phase: 'Study', effort: 'high' })

phase('Build')
const built = await agent(`${BRIEF}\n${RULES}\n\nBuild R1-R4 from ${W}/STUDY.md into ${W}/options/<R>/front.png, each with NOTES.md (method, geometry, spend) and mouth_4x.png (base vs option). Then ${W}/work/lineup.jpg (base and R1-R4: face crops at 2x and full-body thumbnails) and look at it; also put each next to the reference it draws from (mouth crops side by side, for your own eyes only, not shipped) and adjust until his mouth carries the same attitude in his own style.\nSTUDY:\n${study}\nReturn what you built, spend, and anything you could not do.`, { label: 'build', phase: 'Build', effort: 'high' })

phase('Check')
const CS = { type: 'object', properties: {
  options: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, still_him: { type: 'number' }, fits_who_he_is: { type: 'number' }, matches_refs: { type: 'number' },
    shy_or_sulky: { type: 'number' }, femme: { type: 'number' }, masculine: { type: 'number' }, teeth_ok: { type: 'boolean' },
    bites_ok: { type: 'boolean' }, artifacts: { type: 'array', items: { type: 'string' } }, fixes: { type: 'string' } },
    required: ['name', 'still_him', 'fits_who_he_is', 'matches_refs', 'shy_or_sulky', 'femme', 'masculine', 'teeth_ok', 'bites_ok', 'artifacts', 'fixes'] } },
  best: { type: 'string' }, runner_up: { type: 'string' }, why: { type: 'string' } }, required: ['options', 'best', 'runner_up', 'why'] }
const LENS = {
  craft: 'Your lens: likeness and craft. Same character, same hand? Teeth drawn in his style (no tile-teeth, no hard dark outlines), lips in his colours, bites right at the new corners, no seams or halos. Zoom 4x and 8x.',
  character: `Your lens: character fit. Look at the references in ${REFS}/ (read REFS.md; understanding only) and judge which option carries their attitude on HIS soft femme face: proud, smug, taunting, flirty, never shy, still femme. Judge at 1x face and as a full-body thumbnail.`,
}
const checks = await parallel(Object.entries(LENS).map(([k, lens]) => () => agent(`${BRIEF}\n\nCheck R1-R4 in ${W}/options/ next to the base ${CTRL}. You did not build them. ${lens}
Rate each 0-10: still_him, fits_who_he_is, matches_refs, shy_or_sulky (must be low), femme, masculine (must be low); teeth_ok; bites_ok; every artifact (with coordinates); exact fixes. Pick a best and a runner-up (still_him >= 8, femme >= 7, masculine <= 2).`, { label: `check:${k}`, phase: 'Check', schema: CS, effort: 'high' })))
const valid = ['R1', 'R2', 'R3', 'R4']
const score = Object.fromEntries(valid.map(v => [v, 0]))
checks.filter(Boolean).forEach(c => c.options.forEach(o => { if (score[o.name] === undefined) return
  const ok = o.still_him >= 8 && o.femme >= 7 && o.masculine <= 2
  score[o.name] += (ok ? 100 : 0) + o.fits_who_he_is + o.matches_refs + o.still_him / 2 - o.shy_or_sulky - o.artifacts.length }))
const ranked = [...valid].sort((a, b) => score[b] - score[a])
const best = ranked[0]
log(`check scores ${JSON.stringify(score)}; best ${best}`)
const polish = await agent(`${BRIEF}\n${RULES}\n\nChecker notes: ${JSON.stringify(checks)}
1. Apply every fix the checkers listed to all four options, in place (keep the previous versions as front_prefix.png), and re-look at each.
2. Make one more variant: ${best} with smiling eyes, as the references do it: the lower lids pushed up 2-4 px by the cheeks and the eyes a touch more heavy-lidded (upper lid lowered 2-3 px), keeping his eye shape, iris, liner, lashes and colours. Write ${W}/options/${best}E/front.png with NOTES.md and face_2x.png. Pixel work first.
Return what you changed.`, { label: 'polish', phase: 'Check', effort: 'high' })

phase('Vibe read')
const ITEMS = ['CTRL', 'M1', 'R1', 'R2', 'R3', 'R4', `${best}E`]
const PATH = it => it === 'CTRL' ? CTRL : it === 'M1' ? `${R1}/options/M1/front.png` : `${W}/options/${it}/front.png`
const MAP = Object.fromEntries(VR.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[r][i]]))]))
await agent(`Make 5 blind packs of FACE close-ups. Items: ${ITEMS.map(it => `${it} = ${PATH(it)}`).join('; ')}.
For each item crop the same head-and-shoulders box (same coordinates for all, from just above the hair to the collarbones), scale to 1024 px wide, PNG with all metadata stripped, no labels. Check by pixel hash that no two items are identical. Codes (item=code) per reader: ${VR.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join(' | ')}.
Write ${W}/vibe/<reader>/<code>.png; nothing else in those folders. Key in ${W}/work/vibe_key.json. Return the file list.`, { label: 'pack', phase: 'Vibe read', effort: 'medium' })
const VS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, expression_in_three_words: { type: 'string' }, vibe: { type: 'string' },
  confident: { type: 'number' }, smug: { type: 'number' }, bitchy: { type: 'number' }, flirty: { type: 'number' }, playful: { type: 'number' },
  shy: { type: 'number' }, sulky: { type: 'number' }, femme: { type: 'number' }, masculine: { type: 'number' }, anything_off: { type: 'string' } },
  required: ['code', 'expression_in_three_words', 'vibe', 'confident', 'smug', 'bitchy', 'flirty', 'playful', 'shy', 'sulky', 'femme', 'masculine', 'anything_off'] } } }, required: ['items'] }
const vibes = await parallel(VR.map(r => () => agent(
`You're helping write expression notes for a character artist. Open every PNG in ${W}/vibe/${r}/ (face close-ups of one character with different expressions). Do not open any other folder or file.
For each image (by its file code): describe the expression in three words and the vibe it gives off in one sentence; rate 0-10 how confident, smug, bitchy, flirty, playful, shy, sulky, femme and masculine it reads; and note anything that looks off in the drawing (or "nothing"). Describe what you actually see.`, { label: `vibe:${r}`, phase: 'Vibe read', schema: VS, agentType: 'Explore', effort: 'medium' })))
const KS = ['confident', 'smug', 'bitchy', 'flirty', 'playful', 'shy', 'sulky', 'femme', 'masculine']
const vt = {}
for (const it of ITEMS) { vt[it] = { words: [], vibe: [], off: [] }; for (const k of KS) vt[it][k] = [] }
VR.forEach((r, i) => { const res = vibes[i]; if (!res) return
  const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
  for (const x of res.items) { const it = inv[x.code]; if (!it) continue; const t = vt[it]
    t.words.push(x.expression_in_three_words); t.vibe.push(x.vibe); t.off.push(x.anything_off)
    for (const k of KS) t[k].push(x[k]) } })
const mean = a => a.length ? Math.round(a.reduce((p, q) => p + q, 0) / a.length * 10) / 10 : null
const table = Object.fromEntries(ITEMS.map(it => [it, Object.fromEntries(KS.map(k => [k, mean(vt[it][k])]))]))
log(`vibe means ${JSON.stringify(table)}`)

phase('Report')
const report = await agent(`${BRIEF}\n\nWrite the mouth report. Study ${W}/STUDY.md; build: ${built}
Checks: ${JSON.stringify(checks)}; scores ${JSON.stringify(score)}; best ${best}, runner-up ${ranked[1]}
Polish: ${polish}
Blind vibe read (5 readers, unblinded; means): ${JSON.stringify(table)}; words and notes: ${JSON.stringify(vt)}
1. ${W}/RESULT.md: method, each option and which references it draws from, both checkers' scores, the readers' words and scores, a recommendation (one pick, one runner-up), and anything readers flagged as off.
2. ${W}/FOR_THE_USER.md in plain short words: what each mouth is and which of their pictures it came from, what readers said, the recommendation and why, the smiling-eyes variant, and the extra expressions planned for his app. Say that after they pick, the mouth goes onto his straightened front, then his side views, his app's face pieces and his written look.
3. ${W}/drive/mouths3_faces.jpg: face close-ups labelled plainly ("Now", "Small smirk (last round)", a plain name for each of R1-R4, and "<name> + smiling eyes"), face at 2x and mouth at 4x; and ${W}/drive/mouths3_full.jpg (full body, same labels). Clothed only. Look at both.
Return a 15-line summary and the file paths.`, { label: 'report', phase: 'Report', effort: 'high' })

return { score, best, runner_up: ranked[1], table, report }
