export const meta = {
  name: 'him-canon-detail-sheet',
  description: 'Exhaustive, verified detail sheet of Taylor from his canon A-pose image (every visible feature, side-labelled)',
  phases: [
    { title: 'Inventory', detail: 'independent region readers zoom into the canon image' },
    { title: 'Synthesize', detail: 'merge into HIM_DETAILS.md + prompt blocks' },
    { title: 'Verify', detail: 'three lens verifiers check every claim against the pixels' },
    { title: 'Finalize', detail: 'apply corrections, completeness critic' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const H = S + '/venice_help/him'
const IMG = H + '/him_front_Apose.png'
const W = H + '/detail_work'

const BASE = `
You are studying ONE image: ${IMG} (1664x2496). The user picked it as "the best one" of Taylor Rae Boyd, his own original adult character: a 22-year-old femboy MAN (he/him). The user said: "Notice his male bulge, his hair, skin and its features, his piercings, his mouth, eyes, clothing and how they are worn and fitted to him. Everything. Look at every detail so ya dont forget who he is, how he looks."
RULES
- Describe ONLY what is visible in this image. No guessing, no lore, no assumptions from other sources. If something is ambiguous, say so and give your best reading with a confidence.
- Side labels: ALWAYS give both: "his right (image-left)" / "his left (image-right)".
- Zoom in. Use python3 with PIL to crop and upscale regions (save crops under ${W}/<your label>/, create it) and LOOK at them with the Read tool. Look at the full image first. Pre-made crops exist in ${H}/detail_crops/ (names say what they show); you may use them but make your own tighter crops too.
- Sample colours with PIL (median of a small patch) and give hex codes where asked.
- Count things that can be counted (piercings, holes, eyelets, freckle density as sparse/medium/dense, rips per leg).
- Be concrete and visual: shape, size relative to body parts, position, material/finish (matte/glossy/metal), how clothing sits/stretches/folds on him.
- Write only under ${W}. Do not touch other files. No image generation, no network.
`

const ITEMS = {
  type: 'object',
  properties: {
    items: { type: 'array', items: { type: 'object', properties: {
      area: { type: 'string' }, feature: { type: 'string' }, description: { type: 'string' },
      side: { type: 'string', description: 'his right (image-left) / his left (image-right) / centre / both' },
      confidence: { type: 'string', enum: ['high', 'medium', 'low'] }, evidence: { type: 'string', description: 'crop path you looked at' },
    }, required: ['area', 'feature', 'description', 'side', 'confidence', 'evidence'] } },
    ambiguities: { type: 'array', items: { type: 'string' } },
  },
  required: ['items', 'ambiguities'],
}

const READERS = [
  { key: 'head', task: 'HEAD: hair (every colour section, where each starts and falls, length, texture, parting, volume, undercut/short sides, nape, wisps, the long strand and its colour change, where it ends), eyebrows (shape, colour, thickness, angle), eyes (iris colour hex, pupil, lid position, lashes upper/lower, liner shape, eyeshadow colour, under-eye), every mark on the face (freckles where and how dense, blush where, moles/beauty marks: count and exact place), nose (shape, highlight), mouth (open/closed, lip shape, fullness, colour hex, expression), chin/jaw/face shape, ears (shape), EVERY piercing on the head (type, metal/colour, ball or ring, exact position, count per ear), overall expression and what it says.' },
  { key: 'upper', task: 'NECK, SHOULDERS, ARMS, HANDS, SHIRT: choker (width, material, finish, any hardware), collarbones, neck, each shoulder (what is bare, what is covered, blush, freckles, highlights), arms (shape, slimness, freckles, blush on elbows), gloves (type, where the fingers are cut, thumb, cuff, material/finish), fingers and nails (length, shape, colour, finish), hand pose. SHIRT in full: colour/finish, how it sits on EACH shoulder (exact construction: off-shoulder vs cold-shoulder vs strap), neckline path, every tear/hole/slit (count, place), sleeves (length, fit, frayed edges, holes), print (exact letters, style, colour hex, position, any odd strokes), hem (where it ends relative to the chest, shape, jaggedness, lower on which side), tightness and how it stretches over the chest, and the CHEST SHAPE under it (describe its volume honestly relative to the ribcage and shoulders).' },
  { key: 'lower', task: 'TORSO BELOW THE SHIRT, GROIN, LEGS, BOOTS: midriff (waist narrowness, belly shape, midline, abs or not, freckles, blush patch place/colour), navel and its jewellery (exact construction), hip bones/V-lines. JEANS in full: colour/finish/sheen, rise, fit, the open fly (flaps, what is folded where, inner facing colour, button colour/metal and which side, rivets, zipper teeth colour, zipper pull position), pubic hair (colour, amount, shape, where), the MALE BULGE (size relative to the hips and thighs, shape, position, how the fabric stretches and creases over it, seam), thigh gap, every rip per leg (count, shapes, positions from hip to knee, threads, what shows through), seams, pockets/belt loops if visible, how the jeans end into the boots. BOOTS in full: height, eyelets count, laces and bows, toe shape, sole/platform height, heel, tread, leather finish, how the shafts sit.' },
  { key: 'global', task: 'GLOBAL: proportions measured with PIL on the figure silhouette against the grey background: crown y, chin y, shoulder line y, nipple/chest line y, waist (narrowest) y, hip widest y, crotch y, knee y, ankle y, sole y; widths at shoulders, chest, waist, hips, mid-thigh; head height and total height in heads; hip-to-shoulder and waist-to-hip ratios. Pose: arm angle from vertical (measure each arm), elbow bend, hand orientation, stance width, foot direction, head tilt/turn, weight distribution. Rendering: art style, line colour and weight, shading type, highlights, lighting direction, background colour hex and texture, framing margins. Palette: hex for white hair, black hair section, red streak, iris, skin light/shadow, cheek blush, shoulder blush, lips, shirt black, print grey, jeans, jeans highlight, boots, metal. Also: does he read clearly as an adult man in his twenties, and which visual cues say so (or weaken it)?' },
]

phase('Inventory')
const inv = await parallel(READERS.map(r => () => agent(`${BASE}\nYOUR REGION: ${r.task}\nReturn every distinct feature as an item (aim for completeness: dozens of items). Also write them as markdown to ${W}/inv_${r.key}.md.`, { label: `inventory:${r.key}`, phase: 'Inventory', schema: ITEMS })))
const invOk = inv.map((x, i) => x ? READERS[i].key : null).filter(Boolean)
log('Inventory done: ' + invOk.join(', '))

phase('Synthesize')
const synth = await agent(`${BASE}
TASK: write the master detail sheet ${H}/HIM_DETAILS.md from these independent inventories (files ${W}/inv_head.md, ${W}/inv_upper.md, ${W}/inv_lower.md, ${W}/inv_global.md) plus the lead's own notes ${H}/detail_notes_lead.md. Where sources disagree, LOOK at the image yourself (crop) and decide; record each decision in a short "Resolved disagreements" section.
Structure:
1. One-paragraph portrait (who you see, in plain words).
2. Side convention line.
3. Sections: Hair; Face shape and expression; Brows and eyes; Skin (tone hex, freckles map, blush map, beauty marks, highlights); Nose and mouth; Ears; Piercings (a table: piercing, side, type, metal/colour, exact place); Neck and choker; Shoulders and arms; Hands, gloves and nails; Shirt (construction per side, print, sleeves, hem, tears, fit, how it sits); Chest (honest description of the shape under the shirt); Midriff and navel; Jeans and fly (every detail incl. button side, zipper, flaps); Pubic hair; Male bulge (size, shape, position, how the denim shapes over it); Legs and rips (per leg list hip to knee); Boots; Proportions and measurements (numbers); Pose; Art style, lighting, background; Palette (hex table).
4. "Never drift" checklist: 25-40 one-line must-keep facts a generator or artist most often gets wrong (sides, counts, closed lips, etc.).
5. Ambiguities still open.
Also write two prompt blocks: ${H}/HIM_PROMPT_LONG.txt (max 1400 characters, dense comma-separated visual description for image models, no lore, starts with "22-year-old adult femboy man") and ${H}/HIM_PROMPT_SHORT.txt (max 500 characters). Use exact counts and sides. Return a short summary.`, { label: 'synthesize', phase: 'Synthesize' })

phase('Verify')
const VER = {
  type: 'object',
  properties: {
    checked: { type: 'number' },
    corrections: { type: 'array', items: { type: 'object', properties: {
      section: { type: 'string' }, claim: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' }, evidence: { type: 'string' },
    }, required: ['section', 'claim', 'problem', 'fix', 'evidence'] } },
    missing: { type: 'array', items: { type: 'string' } },
  },
  required: ['checked', 'corrections', 'missing'],
}
const LENSES = [
  { key: 'sides-counts', lens: 'SIDES AND COUNTS: every left/right claim (hair sections, strand, streak, eyebrow piercing, beauty marks, ear piercings per ear, off-shoulder vs cold-shoulder side, button side, rips per leg, hem lower side) and every count (piercings, holes, eyelets, moles). Verify each by cropping. Default to flagging if you cannot confirm.' },
  { key: 'clothing-fit', lens: 'CLOTHING CONSTRUCTION AND FIT: shirt construction on each shoulder, neckline path, tears, sleeves, hem, print letters/style, tightness and chest shape under it; choker; gloves (cut points, cuff); jeans (sheen, rise, fly flaps, button, zipper, pull, bulge description, rips, seams, how they end); boots (height, eyelets, laces, platform, heel, tread). Verify each by cropping.' },
  { key: 'face-skin-body', lens: 'FACE, SKIN, BODY, COLOURS, PROPORTIONS: hair colours and shapes, brows, eyes (lid, liner, shadow, iris colour), mouth (closed? shape, colour), nose, freckles and blush maps, highlights, piercings on the face, navel jewellery, pubic hair, measurements (re-measure two or three with PIL), pose angles, hex values (re-sample a few), art style. Also judge the adult-reading notes.' },
]
const ver = await parallel(LENSES.map(l => () => agent(`${BASE}
TASK: you are an independent, skeptical verifier. Read ${H}/HIM_DETAILS.md, ${H}/HIM_PROMPT_LONG.txt and ${H}/HIM_PROMPT_SHORT.txt. Your lens: ${l.lens}
For every claim in your lens, look at the pixels (crop and zoom) and decide if it is right. Report each wrong, imprecise or unsupported claim with a fix and the crop you used. Also list visible details in your lens that the sheet is MISSING. Do not edit the files.`, { label: `verify:${l.key}`, phase: 'Verify', schema: VER })))
const allCorr = ver.filter(Boolean).flatMap((v, i) => v.corrections.map(c => ({ lens: LENSES[i].key, ...c })))
const allMissing = ver.filter(Boolean).flatMap(v => v.missing)
log(`Verify: ${allCorr.length} corrections, ${allMissing.length} missing details`)

phase('Finalize')
const fixed = await agent(`${BASE}
TASK: apply verifier findings to ${H}/HIM_DETAILS.md, ${H}/HIM_PROMPT_LONG.txt (max 1400 chars) and ${H}/HIM_PROMPT_SHORT.txt (max 500 chars).
Corrections (JSON): ${JSON.stringify(allCorr)}
Missing details (JSON): ${JSON.stringify(allMissing)}
For each item, look at the image yourself and accept or reject it (verifiers can be wrong too). Edit the files. Append a section "Verification log" to HIM_DETAILS.md listing each item with accepted/rejected and why (one line each). Check the prompt files' character counts with wc -c. Return a short summary of what changed.`, { label: 'apply-fixes', phase: 'Finalize' })

const critic = await agent(`${BASE}
TASK: completeness critic. Read ${H}/HIM_DETAILS.md. Look at the whole image and at fresh crops of any area. What visible detail is still missing or vague (anything an artist redrawing him from the sheet alone would get wrong)? Add those details directly into the right sections of HIM_DETAILS.md (mark each addition with "(added by critic)"), and fix any contradictions inside the sheet. Do not touch the prompt files unless a fact there is wrong. Return the list of additions.`, { label: 'completeness-critic', phase: 'Finalize' })

return { invOk, synth, corrections: allCorr.length, missing: allMissing.length, fixed, critic }
