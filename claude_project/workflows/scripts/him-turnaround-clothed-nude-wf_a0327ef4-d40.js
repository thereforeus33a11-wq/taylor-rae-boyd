export const meta = {
  name: 'him-turnaround-clothed-nude',
  description: 'Side and back views of femboy Taylor, clothed and nude, from his two front images via Venice edits; vision-reviewed',
  phases: [
    { title: 'Clothed', detail: 'back, his-left side, his-right side from the A-pose front' },
    { title: 'Nude', detail: 'nude front, then nude back and sides' },
    { title: 'Assemble', detail: 'aligned turnaround sheets + final review' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const T = V + '/turnaround'
const VIMG = `python3 ${T}/tools/vimg.py`

const CTX = `
CONTEXT
- Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", petite but an adult. He must ALWAYS read clearly as an adult man in his twenties: adult facial structure, adult body proportions (about 7 heads tall), adult genitals and pubic hair. If any output could read as under 18, reject it and regenerate with stronger adult cues. Never use anything from ${V}/refs_excluded.
- SOURCE OF TRUTH: ${V}/him/him_front_Apose.png. The user picked this exact image as "the best one" of him (A-pose: wide rounded hips, thick soft thighs, narrow waist, platform combat boots, skull navel charm). It wins on EVERYTHING: face, expression, hair, piercings, proportions, pose, outfit. Look at it with the Read tool before you start (and zoom into the face with PIL). ${V}/him/him_front_casual.png is an older, slimmer image: use it only to understand hair/piercing placement if the A-pose is unclear, never for proportions or face. NEVER use ${V}/him/superseded_*.png or anything in ${T}/_superseded_Apose_dot1/ as an image input: that was the wrong photo (different face and arm angle). You MAY read the prompt .txt files and NOTES in ${T}/_superseded_Apose_dot1/<view folder>/ to reuse wording that already worked.
- MASTER DETAIL SHEET: ${V}/him/HIM_DETAILS.md is a verified, pixel-checked inventory of every visible detail of the canon front (hair sections and sides, face, eyes, closed lips, every piercing per ear, beauty marks, freckle and blush maps, the exact shirt construction on each shoulder, print, hem, gloves, nails, jeans fly/button/zipper, the bulge, rips per leg, boots, proportions, palette). READ IT FIRST and treat it as binding; its "Never drift" checklist is part of your check list. Ready-made prompt text: ${V}/him/HIM_PROMPT_LONG.txt (<=1400 chars) and HIM_PROMPT_SHORT.txt (<=500 chars). Where the summary below differs from HIM_DETAILS.md, HIM_DETAILS.md wins.
- His look (short summary): short messy WHITE hair with a black section over his right side of the face (image-left in the front view), a short dark-red streak near the base on his left side (image-right), and one long thin strand hanging down in front of his left shoulder (image-right) that turns red toward the tip. Violet heavy-lidded eyes with soft purple eyeshadow, eyeliner, long lashes; calm neutral expression, lips CLOSED in a soft pout (not parted). Freckles on nose and cheeks and over shoulders, arms, chest, belly, hips and thighs; pink blush on cheeks, shoulders, elbows, knees and lower belly (NOT on the chest). Piercings: septum ring, two vampire-bite studs under the lower lip, eyebrow piercing over his left brow, several ear piercings (hoops, helix), skull charm navel barbell. Black choker. Black nails. Outfit: tight black cropped off-the-shoulder t-shirt with grey "ERASE" print, torn frayed hem and a small tear near the collar, falling off his LEFT shoulder (image-right in front view); skin-tight low-rise black ripped jeans, fly fully open with both flaps folded back and the button undone, dark-brown pubic hair visible in the open V, a small soft bulge below the zipper; black fingerless gloves; black lace-up platform combat boots. Chest: exactly the soft rounded shape the tight shirt shows in the canon front (see HIM_DETAILS.md "Chest"); do not flatten it and do not enlarge it.
- Turnaround convention: "his-left" = we see his LEFT side (he faces image-LEFT); "his-right" = we see his RIGHT side (he faces image-RIGHT); "back" = seen from behind. In the back view his left side is on image-LEFT, so the long strand, the red streak and the off-shoulder (bare) shoulder appear on image-LEFT, and the black hair section on image-RIGHT. No shirt text visible from behind. Knees not visible from behind.
- Every view: same A-pose as the canon front (arms out and down about 30 degrees from the body, elbows nearly straight, hands open with palms facing forward, pinkies slightly apart; feet about shoulder-width apart, toes forward; head tilted ~6 degrees toward his right shoulder - exact values in HIM_DETAILS.md), neutral face, plain flat light-grey background, full body crown to soles with a small margin, same art style and line quality as the front, even lighting, no props, no text, no watermark.

TOOL (Venice image API, auth injected by the proxy — never add or look for a key):
  ${VIMG} edit --model MODEL --prompt-file PROMPT.txt --image IN.png [--image IN2.png ...] --out OUT.png [--extra '{"resolution":"2K"}'] --note "what this is"
  ${VIMG} upscale --image IN.png --out OUT.png --scale 2
  ${VIMG} status      (spend so far, last balance; the tool refuses any call that would take the balance under the 5.00 USD floor)
  - One --image = single edit; several = multi-image edit (first image is the main one; say in the prompt what each image is).
  - seedream-v5-5-edit: best quality for CLOTHED views; supports "resolution" 1K/1.5K/2K (2K ~0.051 USD). It refuses nudity.
  - qwen-edit-uncensored: the only model that accepts NUDE edits (0.04 USD; prompt max 1500 chars). It tends to drop or warp genital anatomy on repeated edits: NEVER edit the groin twice in a row on the same image — regenerate from the clothed source instead.
  - If the tool prints REFUSED (cap or floor), stop generating and report what you have. If an output is BLURRED, discard it.
  - Write prompts to files in your view's folder; keep every candidate; never overwrite the inputs.
SPENDING: the user topped up and set no spend limit, but the balance is shared with his phone brain, so the tool keeps a 5 USD floor. Stay within the per-task call limit given below.
Write ONLY under ${T}. No Drive, no pods.
`

const REVIEW = {
  type: 'object',
  properties: {
    chosen: { type: 'string', description: 'absolute path of the chosen final image, or "" if none acceptable' },
    adult_reading: { type: 'string', enum: ['clearly adult', 'borderline', 'reads young'] },
    defects: { type: 'array', items: { type: 'string' } },
    calls_used: { type: 'number' },
    notes: { type: 'string' },
  },
  required: ['chosen', 'adult_reading', 'defects', 'calls_used', 'notes'],
}

const CLOTHED = [
  { key: 'back', dir: 'clothed_back', start: `Single-image edit of the canon A-pose front. The earlier back-view prompts in ${T}/_superseded_Apose_dot1/clothed_back/ (r2a_prompt.txt, r2b_prompt.txt) gave good results with wide soft hips and correct side placement: read them and adapt them to this front (arms ~30 degrees, hands open palms forward, feet shoulder-width).` },
  { key: 'hisleft', dir: 'clothed_hisleft', start: 'Use a multi-image edit with the A-pose front first and the chosen back view second if it exists in ' + T + '/clothed_back/FINAL.png; otherwise the front alone.' },
  { key: 'hisright', dir: 'clothed_hisright', start: 'Use a multi-image edit with the A-pose front first and the chosen back view second if it exists in ' + T + '/clothed_back/FINAL.png; otherwise the front alone.' },
]

phase('Clothed')
const clothed = await pipeline(CLOTHED,
  v => agent(`${CTX}
TASK: make the CLOTHED ${v.key.toUpperCase()} view of him. Folder: ${T}/${v.dir}/ (create it).
Start: ${v.start}
Method: seedream-v5-5-edit at 2K. Make up to 2 candidates per round, look at each with the Read tool, compare against the A-pose front side by side (you can make a quick side-by-side PNG with PIL to compare proportions at equal height), list concrete defects, then rewrite the prompt to fix them. At most 4 rounds and at most 8 generation calls in total for this view.
Check list for every candidate: every applicable item of the "Never drift" checklist in HIM_DETAILS.md; same character and face; hair sections on the correct sides; the long strand and red streak on the correct side; off-shoulder side correct; outfit details (frayed hem, rips, open fly from the front-facing angles only, gloves, platform boots); proportions (wide rounded hips, thick soft thighs, narrow waist, slim arms, head size) match the front; same A-pose; full body in frame; plain grey background; style matches; reads clearly as an adult man.
When done copy the best to ${T}/${v.dir}/FINAL.png and write ${T}/${v.dir}/NOTES.md (prompts used, what each round fixed, remaining defects).`,
    { label: `clothed:${v.key}`, phase: 'Clothed', schema: REVIEW }),
  (r, v) => agent(`${CTX}
You are an independent, strict reviewer. Look at ${T}/${v.dir}/FINAL.png next to the canon front ${V}/him/him_front_Apose.png (the only reference for face, pose and proportions). Do NOT generate anything.
Judge the ${v.key} view against the check list in CONTEXT, especially side-placement rules, proportions (hips/thighs width vs the front at equal height — measure with PIL if useful), and adult reading. Return chosen = that path if it is usable as a turnaround reference (minor flaws allowed, list them), or "" if it must be redone.`,
    { label: `review:clothed:${v.key}`, phase: 'Clothed', schema: REVIEW }),
)
log('Clothed: ' + clothed.map((c, i) => `${CLOTHED[i].key}=${c && c.chosen ? 'ok' : 'REDO'}`).join(', '))

// one repair round for any clothed view the reviewer rejected
const clothedFixed = await parallel(CLOTHED.map((v, i) => () => {
  const rv = clothed[i]
  if (rv && rv.chosen) return Promise.resolve(rv)
  return agent(`${CTX}
The reviewer rejected the clothed ${v.key} view (${T}/${v.dir}/FINAL.png). Reviewer defects: ${JSON.stringify(rv ? rv.defects : ['no review'])}.
Read ${T}/${v.dir}/NOTES.md. Make at most 6 more calls to fix the defects (seedream-v5-5-edit 2K, or a multi-image edit with the front and the accepted views). Overwrite FINAL.png with the best result only if it is better, and update NOTES.md.`,
    { label: `repair:clothed:${v.key}`, phase: 'Clothed', schema: REVIEW })
}))

phase('Nude')
const NUDE_SPEC = `
NUDE REFERENCE SPEC (a neutral anatomical reference for a 3D/2D rig, not a pin-up): completely nude, barefoot, no gloves, no choker; keep all piercings (septum, vampire bites, eyebrow, ears, skull navel charm) plus small barbell nipple piercings; black finger- and toenails. Same A-pose, neutral face, same proportions as the clothed views (narrow sloped shoulders a little broader than a girl's, slim soft arms, narrow waist, wide rounded hips, thick soft thighs, chest: the same soft rounded volume the tight shirt shows in the canon front (HIM_DETAILS.md "Chest"), small nipples). Freckles over shoulders, arms, chest, belly, hips, thighs and buttocks; pink blush on shoulders, elbows, knees and lower belly. Groin: a small, neat patch of dark-brown pubic hair directly above the penis, spread a little to the sides, not climbing toward the navel; a small soft flaccid penis hanging down and resting over a small scrotum (one pouch, two testicles), natural skin tone with slight pink; no vulva, no slit, no erection. He is a 22-year-old adult man.
Negative cues to state in prompts: vulva, labia, slit, erect penis, large penis, childlike body, child proportions, missing genitals, extra limbs, clothing remnants.
If ${V}/out/CANON_APPEARANCE.md exists, read it; where it differs on a body detail (nipple piercings, tattoo, pubic hair) follow it and say so in NOTES.md. Leave the thigh tattoo off (the user has it as an open decision).`

let nudeFront = await agent(`${CTX}
${NUDE_SPEC}
TASK: make the NUDE FRONT view. Folder ${T}/nude_front/. Source: ${V}/him/him_front_Apose.png. Model: qwen-edit-uncensored, single-image edit ("remove all clothing, gloves, choker and boots; keep everything else identical..."). At most 8 calls. Inspect each output; the face, hair, piercings, proportions and pose must stay the same as the source. Pick the best, copy to FINAL.png, write NOTES.md (prompts, defects).`,
  { label: 'nude:front', phase: 'Nude', schema: REVIEW })
const nudeFrontReview = await agent(`${CTX}
${NUDE_SPEC}
You are an independent, strict reviewer. Do NOT generate anything. Look at ${T}/nude_front/FINAL.png beside the canon front ${V}/him/him_front_Apose.png. Check: same face, expression, hair, piercings, proportions and pose as the canon; anatomy male and correct per the spec (nothing missing, warped, female or erect); freckles/blush per spec; clean (no clothing remnants, artifacts); reads clearly as an adult man. Return chosen = path if usable (list minor flaws) or "".`,
  { label: 'review:nude:front', phase: 'Nude', schema: REVIEW })
if (!nudeFrontReview || !nudeFrontReview.chosen) {
  nudeFront = await agent(`${CTX}
${NUDE_SPEC}
The reviewer rejected ${T}/nude_front/FINAL.png. Reviewer defects: ${JSON.stringify(nudeFrontReview ? nudeFrontReview.defects : ['no review'])}.
Read ${T}/nude_front/NOTES.md. Make at most 6 more qwen-edit-uncensored calls, always starting again from the canon front (never re-edit the groin of an already-edited image). Overwrite FINAL.png only if a result is better; update NOTES.md.`,
    { label: 'repair:nude:front', phase: 'Nude', schema: REVIEW })
}

const NUDE_VIEWS = [
  { key: 'back', dir: 'nude_back', src: `${T}/clothed_back/FINAL.png` },
  { key: 'hisleft', dir: 'nude_hisleft', src: `${T}/clothed_hisleft/FINAL.png` },
  { key: 'hisright', dir: 'nude_hisright', src: `${T}/clothed_hisright/FINAL.png` },
]
const nudeRaw = await pipeline(NUDE_VIEWS,
  v => agent(`${CTX}
${NUDE_SPEC}
TASK: make the NUDE ${v.key.toUpperCase()} view. Folder ${T}/${v.dir}/. Primary source: ${v.src} (the accepted clothed ${v.key} view). Secondary reference for anatomy: ${T}/nude_front/FINAL.png (if it exists). Model: qwen-edit-uncensored; try a single-image edit of the clothed ${v.key} view first, and a multi-image edit (clothed ${v.key} first, nude front second) if the single edit loses consistency. At most 8 calls. From behind: buttocks round and soft matching the hips, no exaggerated size, smooth back (not sinewy), the scrotum may show slightly between the thighs. From the sides: small flaccid penis in profile under the pubic patch, natural buttock curve, chest profile matching the clothed side view. Copy the best to FINAL.png, write NOTES.md.`,
    { label: `nude:${v.key}`, phase: 'Nude', schema: REVIEW }),
  (r, v) => agent(`${CTX}
${NUDE_SPEC}
You are an independent, strict reviewer. Do NOT generate anything. Look at ${T}/${v.dir}/FINAL.png beside ${T}/nude_front/FINAL.png and ${v.src}. Check: same character, proportions and pose; anatomy correct and male per the spec (nothing missing, warped, female, or erect); piercings and freckles/blush consistent; side-placement rules; clean (no clothing remnants, no artifacts); and it reads clearly as an adult man. Return chosen = path if usable (list minor flaws) or "".`,
    { label: `review:nude:${v.key}`, phase: 'Nude', schema: REVIEW }),
  (rv, v) => (rv && rv.chosen) ? rv : agent(`${CTX}
${NUDE_SPEC}
The reviewer rejected the nude ${v.key} view (${T}/${v.dir}/FINAL.png). Reviewer defects: ${JSON.stringify(rv ? rv.defects : ['no review'])}.
Read ${T}/${v.dir}/NOTES.md. Make at most 6 more qwen-edit-uncensored calls, starting again from the clothed source ${v.src} (never re-edit the groin of an already-edited image). Overwrite FINAL.png only if a result is better; update NOTES.md.`,
    { label: `repair:nude:${v.key}`, phase: 'Nude', schema: REVIEW }),
)
const nude = nudeRaw

phase('Assemble')
const assembled = await agent(`${CTX}
TASK: assemble the turnaround sheets with PIL (no generation calls).
Inputs: clothed = front ${V}/him/him_front_Apose.png, ${T}/clothed_hisleft/FINAL.png, ${T}/clothed_back/FINAL.png, ${T}/clothed_hisright/FINAL.png; nude = ${T}/nude_front/FINAL.png, ${T}/nude_hisleft/FINAL.png, ${T}/nude_back/FINAL.png, ${T}/nude_hisright/FINAL.png (skip any that do not exist and say so).
1. For each image find the figure's crown (top of hair) and soles (bottom of boots/feet) against the grey background, then scale every view so crown-to-sole height is identical (use the front's), and align soles on one baseline. Note: boots add height in the clothed set; align the nude set on its own baseline using the nude front.
2. Build ${T}/SHEET_clothed.png and ${T}/SHEET_nude.png: four views left to right in the order front, his-left, back, his-right, on one light-grey canvas, thin guide lines at crown, chin, shoulder, waist, crotch, knee and sole of the front view, a small label under each view ("FRONT 0°", "HIS LEFT 90°", "BACK 180°", "HIS RIGHT 270°"), a title "Taylor Rae Boyd — turnaround (clothed)" / "(nude reference)".
3. Save each aligned single view as ${T}/final/<set>_<view>.png at the front's resolution.
4. Write ${T}/TURNAROUND.md: what is in each file, the models and prompts used (point to each NOTES.md), the spend (${VIMG} status), and an honest list of remaining defects per view, including any guide-line mismatches greater than 2% of height.`,
  { label: 'assemble', phase: 'Assemble' })

const finalReview = await agent(`${CTX}
You are a skeptical final reviewer. Do NOT generate anything. Look at ${T}/SHEET_clothed.png and ${T}/SHEET_nude.png and the singles in ${T}/final/.
Check across ALL views together: one consistent character (face, hair sections and sides, strand, streak, piercings, freckles, blush), consistent proportions at the guide lines, consistent pose, consistent style, clothed vs nude bodies match, side-placement rules, and that he reads clearly as an adult man in every view. Append a section "Final review" to ${T}/TURNAROUND.md with each problem (view, what, how bad, how to fix next time). Return a short verdict.`,
  { label: 'final-review', phase: 'Assemble', schema: { type: 'object', properties: {
    verdict: { type: 'string' }, usable_views: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } }, any_reads_young: { type: 'boolean' },
  }, required: ['verdict', 'usable_views', 'problems', 'any_reads_young'] } })

return { clothed, clothedFixed, nudeFront, nude, assembled, finalReview }
