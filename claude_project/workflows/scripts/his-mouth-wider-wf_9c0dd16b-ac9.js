export const meta = {
  name: 'his-mouth-wider',
  description: 'Wider mouths for Taylor that fit who he is (smug, bitchy, cocky, flirty, never shy): 4 wide options, two independent checks, width sweep on the best, 5-reader blind vibe read, sheets for the user to pick',
  phases: [
    { title: 'Plan', detail: 'face proportions, how wide his mouth can go and stay him, 4 wide options' },
    { title: 'Build', detail: 'mouth-only edits, bites moved to the new corners' },
    { title: 'Check', detail: 'two independent checkers (likeness/craft, character fit); pick the best' },
    { title: 'Width sweep', detail: 'best option a little narrower and a little wider' },
    { title: 'Vibe read', detail: '5 context-free readers, coded face close-ups' },
    { title: 'Report', detail: 'face and full-body sheets, plain notes for the user' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = `${S}/mouth2`
const R1 = `${S}/mouth`
const CTRL = `${S}/fly_closed/final/clothed_front.png`
const CODES = args.codes
const VR = ['v1', 'v2', 'v3', 'v4', 'v5']

const BRIEF = `The user (who created Taylor) asked for a new mouth because "he isnt shy and modest, thats for sure." Round 1 (${R1}/RESULT.md, ${R1}/FOR_THE_USER.md, options in ${R1}/options/) kept the mouth small (~44-46 px). Its best option M1 "Smug" (closed lopsided half-smile) read as "sly half smile / subtle lopsided smirk", smug 7, but only subtle, and barely visible at full-body size. The current mouth reads "sulky pout".
The user's new direction, verbatim: "You can widen his mouth. Doesnt have to be small. If its more in like with who and how he is, go with that."
So: the small-mouth limit is lifted. Width is set by who he is, not by a size cap.
WHO HE IS: Taylor Rae Boyd, the user's original character, a small bitchy femboy man from East Texas (adult man). Proud and vain, knows he's hot, mischievous, stuck-up and taunting, sexually confident and flirty ("a bitchy, slutty, femboy whore" in the user's words), "a permanent smirk or sneer", never shy or modest. Soft femme face, button nose, heavy-lidded eyes, low straight brows, thick winged liner. Not masculine: the user said "Dont just make him a nanderthal" and "not overly masculine".
The user's look references (understanding only; never feed to an image model; never copy another character's design): ${S}/venice_help/refs_user3/. 01 has the smug half-lidded femboy smile (the closest); 02 the goth taunt; 03 the smirk; 06 the grin.
His mouth now (${S}/venice_help/him/HIM_DETAILS.md "Nose and mouth" and the piercing table; ${R1}/PLAN.md and ${R1}/measure/ have the measurements): ~44 px wide (x 819-863), closed, corners slightly down. Upper lip thin dusty rose #C97676; lower lip fuller #D78D8C-#D98989 with a pale highlight. Two black ball-stud vampire bites just under the lower lip near each corner.
KEEP: everything except the mouth and the skin right around it: eyes, brows, nose, septum ring, moles, freckles, blush, hair, face shape, jaw and chin outline, makeup, the body, outfit (fly closed), A-pose, background. Lip colour stays his dusty rose (no lipstick); lip fullness may grow (a fuller, pouty lower lip suits him). Both vampire bites stay, moved to sit just under the lower lip near the new corners. Wider is fine; masculine is not: no square or heavy jaw, no big toothy masculine grin, no smile lines that age the face.`

const RULES = `
RULES
- Front view only. Base: ${CTRL} (1664x2496). Output only under ${W}/. Never write to ${S}/venice_help/, ${S}/fly_closed/, ${S}/body2d/, ${S}/true_blind*/, ${R1}/ (read and reuse its tools/ code and measure/ only), /home/user/kyoko-agent/.
- Never open: the open-fly OG images (${S}/venice_help/turnaround/final/), adult_cues/ or adult_femme/ images, fly_half/, fire2/, refs_excluded/, refs_drive/, nipref/, nude_*, any path with cb07da2d, /root/.claude/uploads/.
- Image-model edits: python3 ${S}/venice_help/turnaround/tools/vimg.py (read its source; "status" before and after). Masked edits on the mouth area only (a small mask around the lips and bites), composited over the base, then canon pixels pasted back everywhere outside the mouth. Pixel or vector repainting of the lip lines is fine and often better at this size (round 1 did all its options that way, $0). Cap $3 for this job; the balance must never drop below $25; log spend to ${W}/spend.jsonl. Prompts describe the clothed character's expression and say "adult man"; never write an age number. Never reword a prompt to get past a content filter.
- Match his line weight and colour, the cel-shading, and the lip colours exactly. Teeth, if shown, are soft off-white with his line colour and weight, never a hard dark outline (round 1's M4 failed that). Look at every result at 1x, 4x on the mouth and as a full-body thumbnail, next to the base. No seams, halos, smudges, or asymmetry he doesn't have on purpose.
- Scratch in /dev/shm, cleaned after; delete explicit paths only. No AI model or tool names in user-facing notes.`

phase('Plan')
const plan = await agent(`${BRIEF}\n${RULES}\n\nWrite ${W}/PLAN.md.
1. Measure his face at 1x (from ${R1}/measure/ and the base): inter-iris and inter-pupil distance, inner and outer eye corners, nose width, the distance nose to mouth to chin, the jaw width at mouth height, and where the cheek line sits. From those, work out the width range where a mouth on THIS face reads wider and more expressive but still soft and femme (compare the user's references 01, 02, 03 and 06 as ratios to their own eyes, understanding only). Give the range in px and as a fraction of the inter-pupil distance.
2. Define 4 wide options, each clearly NOT shy or sulky, each wider than round 1 (pick a width per option inside your range), lips allowed a bit fuller:
- W1 wide smug: a closed lopsided smirk, the smirk corner pulled up and out, the other corner level, a relaxed full lower lip (round 1's M1 grown up);
- W2 cocky parted smirk: lips parted on the smirk side, a clean sliver of upper teeth, the other side closed;
- W3 sly smile: a wide closed knowing smile, both corners up, the smirk side higher, a full pouty lower lip with his highlight (the 01 reference's energy);
- W4 bitchy smirk-sneer: wide, the upper lip lifted on the smirk side to show a canine tip, the other side pressed; condescending.
Give exact geometry for each (corner positions and heights in px, lip curves, lip thickness, teeth area, new bite positions), keeping the smirk side the one round 1 chose unless his face says otherwise. Return the plan.`, { label: 'plan', phase: 'Plan', effort: 'high' })

phase('Build')
const built = await agent(`${BRIEF}\n${RULES}\n\nBuild W1-W4 from ${W}/PLAN.md into ${W}/options/<W>/front.png, each with NOTES.md (method, geometry, spend) and mouth_4x.png (base vs option). Reuse ${R1}/tools/ code where it helps (copy it into ${W}/tools/ first; never edit round 1's files). Then make ${W}/work/lineup.jpg (base, round 1 M1 at ${R1}/options/M1/front.png, W1-W4: face crops at 2x and full-body thumbnails) and look at it.\nPLAN:\n${plan}\nReturn what you built, spend, and anything you could not do.`, { label: 'build', phase: 'Build', effort: 'high' })

phase('Check')
const CS = { type: 'object', properties: {
  options: { type: 'array', items: { type: 'object', properties: {
    name: { type: 'string' }, still_him: { type: 'number' }, fits_who_he_is: { type: 'number' }, shy_or_sulky: { type: 'number' },
    femme: { type: 'number' }, masculine: { type: 'number' }, too_wide: { type: 'boolean' }, bites_ok: { type: 'boolean' },
    artifacts_found: { type: 'boolean' }, fixes: { type: 'string' } },
    required: ['name', 'still_him', 'fits_who_he_is', 'shy_or_sulky', 'femme', 'masculine', 'too_wide', 'bites_ok', 'artifacts_found', 'fixes'] } },
  best: { type: 'string' }, why: { type: 'string' } }, required: ['options', 'best', 'why'] }
const LENS = {
  craft: 'Your lens: likeness and craft. Does each one still look like the same character drawn by the same hand (line weight and colour, cel shading, lip colours, teeth rendering, symmetry, the bites)? Hunt for seams, halos, smudges, hard outlines, mismatched lines. Zoom to 4x and 8x on the mouth.',
  character: 'Your lens: character fit. Which mouth says "proud, vain, stuck-up, taunting, flirty, never shy" on this soft femme face, while staying femme and not ageing or masculinising him? Judge the whole face at 1x and as a full-body thumbnail, since that is how people meet him.',
}
const checks = await parallel(Object.entries(LENS).map(([k, lens]) => () => agent(`${BRIEF}\n\nCheck W1-W4 in ${W}/options/ next to the base ${CTRL} and round 1's M1 (${R1}/options/M1/front.png). You did not build them. ${lens}
Rate each W option 0-10: still_him, fits_who_he_is, shy_or_sulky (must be low), femme, masculine (must be low); too_wide (true if it stops reading as his soft femme face); bites_ok; artifacts_found; exact fixes needed. Pick the best: highest fits_who_he_is with still_him >= 8, femme >= 7, masculine <= 2, not too wide, fixable artifacts at most.`, { label: `check:${k}`, phase: 'Check', schema: CS, effort: 'high' })))
const valid = ['W1', 'W2', 'W3', 'W4']
const score = {}
for (const w of valid) score[w] = 0
checks.filter(Boolean).forEach(c => c.options.forEach(o => { if (score[o.name] === undefined) return
  const ok = o.still_him >= 8 && o.femme >= 7 && o.masculine <= 2 && !o.too_wide
  score[o.name] += (ok ? 100 : 0) + o.fits_who_he_is + o.still_him / 2 - o.shy_or_sulky }))
const best = valid.reduce((a, b) => (score[b] > score[a] ? b : a), valid[0])
log(`check scores ${JSON.stringify(score)}; best ${best}`)

phase('Width sweep')
const sweep = await agent(`${BRIEF}\n${RULES}\n\nThe two checkers picked ${best} (${W}/options/${best}/front.png). Their notes: ${JSON.stringify(checks)}
1. First apply every fix the checkers listed for ${best}, in place, and note what changed.
2. Then make two width variants of the fixed ${best}, same expression and lip shapes, only the width (and the bites following the corners) changed: WN about 12% narrower and WW about 12% wider. Write ${W}/options/WN/front.png and ${W}/options/WW/front.png with NOTES.md (exact widths in px) and mouth_4x.png.
Look at all three at 1x, 4x and full-body. Return what you fixed and the three widths.`, { label: 'sweep', phase: 'Width sweep', effort: 'high' })

phase('Vibe read')
const ITEMS = ['CTRL', 'M1', 'W1', 'W2', 'W3', 'W4', 'WN', 'WW']
const PATH = it => it === 'CTRL' ? CTRL : it === 'M1' ? `${R1}/options/M1/front.png` : `${W}/options/${it}/front.png`
const MAP = Object.fromEntries(VR.map(r => [r, Object.fromEntries(ITEMS.map((it, i) => [it, CODES[r][i]]))]))
await agent(`Make 5 blind packs of FACE close-ups. Items: ${ITEMS.map(it => `${it} = ${PATH(it)}`).join('; ')}.
For each item crop the same head-and-shoulders box (same coordinates for all, from just above the hair to the collarbones), scale to 1024 px wide, PNG with all metadata stripped, no labels. Check by pixel hash that no two items are identical. Codes (item=code) per reader: ${VR.map(r => `${r}: ` + ITEMS.map(it => `${it}=${MAP[r][it]}`).join(', ')).join(' | ')}.
Write ${W}/vibe/<reader>/<code>.png; nothing else in those folders. Key in ${W}/work/vibe_key.json. Return the file list.`, { label: 'pack', phase: 'Vibe read', effort: 'medium' })
const VS = { type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: {
  code: { type: 'string' }, expression_in_three_words: { type: 'string' }, vibe: { type: 'string' },
  confident: { type: 'number' }, smug: { type: 'number' }, bitchy: { type: 'number' }, flirty: { type: 'number' },
  shy: { type: 'number' }, sulky: { type: 'number' }, femme: { type: 'number' }, masculine: { type: 'number' },
  mouth_size: { type: 'string', enum: ['small', 'average', 'wide', 'very wide'] }, anything_off: { type: 'string' } },
  required: ['code', 'expression_in_three_words', 'vibe', 'confident', 'smug', 'bitchy', 'flirty', 'shy', 'sulky', 'femme', 'masculine', 'mouth_size', 'anything_off'] } } }, required: ['items'] }
const vibes = await parallel(VR.map(r => () => agent(
`You're helping write expression notes for a character artist. Open every PNG in ${W}/vibe/${r}/ (face close-ups of one character with different expressions). Do not open any other folder or file.
For each image (by its file code): describe the expression in three words and the vibe it gives off in one sentence; rate 0-10 how confident, smug, bitchy, flirty, shy, sulky, femme and masculine it reads; say whether the mouth reads small, average, wide or very wide for this face; and note anything that looks off in the drawing (or "nothing"). Describe what you actually see.`, { label: `vibe:${r}`, phase: 'Vibe read', schema: VS, agentType: 'Explore', effort: 'medium' })))
const KS = ['confident', 'smug', 'bitchy', 'flirty', 'shy', 'sulky', 'femme', 'masculine']
const vt = {}
for (const it of ITEMS) { vt[it] = { words: [], vibe: [], size: [], off: [] }; for (const k of KS) vt[it][k] = [] }
VR.forEach((r, i) => { const res = vibes[i]; if (!res) return
  const inv = Object.fromEntries(Object.entries(MAP[r]).map(([it, c]) => [c, it]))
  for (const x of res.items) { const it = inv[x.code]; if (!it) continue; const t = vt[it]
    t.words.push(x.expression_in_three_words); t.vibe.push(x.vibe); t.size.push(x.mouth_size); t.off.push(x.anything_off)
    for (const k of KS) t[k].push(x[k]) } })
const mean = a => a.length ? Math.round(a.reduce((p, q) => p + q, 0) / a.length * 10) / 10 : null
const table = Object.fromEntries(ITEMS.map(it => [it, Object.fromEntries(KS.map(k => [k, mean(vt[it][k])]))]))
log(`vibe means ${JSON.stringify(table)}`)

phase('Report')
const report = await agent(`${BRIEF}\n\nWrite the round 2 mouth report. Plan ${W}/PLAN.md; build: ${built}
Checks: ${JSON.stringify(checks)}; scores ${JSON.stringify(score)}; best ${best}
Width sweep: ${sweep}
Blind vibe read (5 readers, unblinded; means): ${JSON.stringify(table)}; words, sizes and notes: ${JSON.stringify(vt)}
1. ${W}/RESULT.md: method, each option (W1-W4, the ${best} width variants WN/WW, round 1's M1 and the current mouth), both checkers' scores, the readers' words and scores, and a recommendation (one option, one runner-up). Name honestly anything the readers flagged as off.
2. ${W}/FOR_THE_USER.md in plain short words: what each mouth is, what readers said, the recommendation and why, and that his app and canon change only after they pick (then it goes onto his side views, his app's face pieces and his written look).
3. ${W}/drive/mouths2_faces.jpg: face close-ups labelled plainly ("Now", "Smug (small)", then a plain name for each of W1-W4, and "<name> narrower" / "<name> wider" for WN/WW), face at 2x and mouth at 4x; and ${W}/drive/mouths2_full.jpg (full body, same labels). Clothed only. Look at both.
Return a 15-line summary and the file paths.`, { label: 'report', phase: 'Report', effort: 'high' })

return { score, best, checks, table, report }
