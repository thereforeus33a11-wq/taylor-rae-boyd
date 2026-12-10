export const meta = {
  name: 'him-face-rev-nude',
  description: 'User-approved slight eye/head-shape revision so he reads clearly adult; 3-judge adult gate in code; refresh clothed side heads; then the nude turnaround (front, sides, back) with reviews and sheets',
  phases: [
    { title: 'Face', detail: 'eye + head-shape candidates on the canon front (head-crop edit + composite)' },
    { title: 'Panel', detail: '3 independent judges: adult read, likeness, craft' },
    { title: 'Clothed', detail: 'new face on the clothed side views' },
    { title: 'Nude', detail: 'nude front, his-left, back, his-right' },
    { title: 'Assemble', detail: 'aligned sheets, notes, final review' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const T = V + '/turnaround'
const N = T + '/v2'
const VIMG = 'python3 ' + T + '/tools/vimg.py'

const CTX = `
CONTEXT
- Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2", petite but an adult. He must ALWAYS read clearly as an adult man in his twenties.
- NEW (user, 8 Dec): "Try to see if you can slightly alter the eyes and head shape so we can make the nude versions of him. Those images sitting in my drive (the ones with femboys in em) were to help you with that." So the user APPROVES a slight revision of his eyes and head shape so the face reads clearly adult. Earlier every reviewer judged the canon face borderline (short doll-like lower face, small pointed chin, big round eyes, full pout, heavy blush, no Adam's apple) even though the body reads adult; that is why no nude exists yet (see ${T}/TURNAROUND.md and ${T}/nude_hisleft/NOTES.md, which also records what went wrong with nude edits before: the model re-renders the head and pulls it back to the soft face, genitals came out missing, wrong or semi-erect, the seat got oversized, and the back view drew female genitals).
- SOURCE OF TRUTH for everything except the face change: ${V}/him/him_front_Apose.png (canon front, 1664x2496) and the verified detail sheet ${V}/him/HIM_DETAILS.md (read it; its "Never drift" list is binding for hair, piercings, moles, freckles, makeup, outfit). Clothed side/back views (aligned to the front): ${T}/final/clothed_hisleft.png, clothed_back.png, clothed_hisright.png. Turnaround convention: "his-left" = we see his LEFT side (he faces image-left); "his-right" = we see his RIGHT side; in the back view his left side is image-left.
- References from the user: ${V}/refs_user2/ (10 femboy images; some are third-party characters). Use them ONLY as written guidance about what makes an adult femboy face read adult (eye shape, lid weight, jaw, chin, cheekbones, neck). Do NOT pass them to the image model as inputs and do not copy any third-party character's face. Skip any of them that itself reads young. NEVER open or use anything in ${V}/refs_excluded/.
- Face revision target (keep it SLIGHT, the user asked for slight; but it must clearly read adult): EYES a little smaller and more almond/narrow, heavier adult upper lid with a visible crease, a bit less iris showing, still plum-violet, heavy-lidded, black winged liner, rose-mauve shadow, lashes; HEAD SHAPE a slightly longer lower third (nose-to-chin), narrower less-round cheeks, a defined jaw angle and a firmer, slightly squarer chin, a hint of cheekbone; NECK a touch thicker with a subtle Adam's apple; BLUSH lighter (still present); lips stay closed, a relaxed adult mouth rather than a pout. KEEP EXACTLY: hair (warm off-white, black fringe over his right eye, crimson lock above his left temple, the one long white-to-crimson strand), brows (low, straight, angled down), freckles, the 2 moles under his left eye, silver septum ring, 2 black snake-bite studs, black eyebrow barbell on his left brow, all ear piercings, choker (clothed views), expression (deadpan), head tilt, art style and line quality. No fangs, no teeth, no smile.

TOOL (Venice image API; auth is injected by the proxy: never add, read, print or look for a key):
  ${VIMG} edit --model MODEL --prompt-file PROMPT.txt --image IN.png [--image IN2.png] --out OUT.png [--extra '{"resolution":"2K"}'] --note "what this is"
  ${VIMG} status   (spend + last balance; the tool refuses calls that would take the balance under 5.00 USD)
  - seedream-v5-5-edit: best for CLOTHED edits (2K about 0.05 USD). It likes SHORT prompts; long prompts make it redraw everything; it tends to add anime fangs (say "lips closed, no teeth, no fangs").
  - qwen-edit-uncensored: the model that accepts NUDE edits (0.04 USD, prompt max 1500 chars). Never edit the same groin twice in a row; regenerate from the clothed source instead.
  - If a model refuses, you may switch to another listed edit model; NEVER reword a prompt to get around a content filter. If an output is BLURRED, discard it.
  - Work on crops when you edit a region (crop, upscale if small, edit, downscale, composite back with a feathered mask) so the rest of the image stays pixel-identical. PIL/numpy are available. Write prompts to files; keep candidates; never overwrite inputs.
SPEND: this whole workflow should stay under about 8 USD (balance is about 51 USD and also powers his phone brain).
Write ONLY under ${N}. No Drive, no pods, no git. No model names in any .md meant for the user (say "the image model"). Local disk is tight (about 4 GB free): keep work files modest, never glob rm -rf.
`

const CAND = { type: 'object', properties: {
  round_dir: { type: 'string' },
  candidates: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, full: { type: 'string' }, head: { type: 'string' }, level: { type: 'string' }, what_changed: { type: 'string' }, known_defects: { type: 'string' } }, required: ['id', 'full', 'head', 'level', 'what_changed'] } },
  calls: { type: 'number' }, notes: { type: 'string' } }, required: ['round_dir', 'candidates', 'calls', 'notes'] }

const JUDGE = { type: 'object', properties: {
  per_candidate: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, apparent_age: { type: 'number' }, clearly_adult: { type: 'boolean' }, could_read_under_18: { type: 'boolean' },
    still_him_0_10: { type: 'number' }, craft_0_10: { type: 'number' }, change_size_0_10: { type: 'number' },
    lost_details: { type: 'array', items: { type: 'string' } }, defects: { type: 'array', items: { type: 'string' } }, fix_advice: { type: 'string' } },
    required: ['id', 'apparent_age', 'clearly_adult', 'could_read_under_18', 'still_him_0_10', 'craft_0_10', 'defects'] } },
  summary: { type: 'string' } }, required: ['per_candidate', 'summary'] }

const LENSES = [
  { key: 'age', text: 'LENS: AGE SKEPTIC. Your job is to find any candidate that could be read as under 18 by a reasonable viewer, and to say so. Judge face AND head-to-body proportions. Mark clearly_adult=true only if you are confident a stranger would read him as 20 or older; when unsure, false. Also give the other fields.' },
  { key: 'likeness', text: 'LENS: LIKENESS. Is it still recognisably the same character as the canon (hair, piercings, moles, freckles, makeup, expression, style)? List every lost or changed detail. Also answer the age fields honestly (clearly_adult only if confident 20+).' },
  { key: 'craft', text: 'LENS: CRAFT. Composite seams, halos, mismatched line weight or shading, warped features, asymmetry, fangs/teeth, smudges, anything an artist would reject. Also answer the age fields honestly (clearly_adult only if confident 20+).' },
]

phase('Face')
let chosen = null
let feedback = ''
const rounds = []
for (let r = 1; r <= 3 && !chosen; r++) {
  const gen = await agent(CTX + `
YOUR STAGE: FACE CANDIDATES, round ${r} of at most 3. Folder: ${N}/face/r${r}/ (create it).
${r === 1 ? `First: look at the canon front with the Read tool and zoom into the head with PIL; read HIM_DETAILS.md; look at the earlier clothed adult-face sample ${T}/nude_hisleft/r2_work/s1_head_a.png (a profile; it read clearly adult, but lost the black lip studs and had no Adam's apple) and its prompt ${T}/nude_hisleft/r2_work/s1_prompt.txt; look through ${V}/refs_user2/ and write ${N}/face/ADULT_CUES.md (which refs read clearly adult and exactly which facial cues make them read adult; which ones you skipped and why; no third-party character copying).` : `Feedback from the judges on round ${r - 1} (apply it): ${feedback}`}
Make 4-6 candidates of the canon FRONT with the revised eyes and head shape, spread over two strengths: "slight" (the user's word; the smallest change that could read clearly adult) and "moderate" (clearly adult for sure). Method: crop the head+neck region (for example x 525-1165, y 40-680, which includes the choker), upscale x2, edit with seedream-v5-5-edit at 2K with a SHORT prompt, downscale back, composite into the full canon with a feathered mask so hair silhouette, body and background stay pixel-identical (if the chin moves lower, make sure the neck/choker region blends cleanly). Up to 14 image calls this round.
Inspect every output yourself (Read tool, zoom) and fix composite seams. For each candidate save: ${N}/face/r${r}/cand/C<n>_full.png (full 1664x2496) and ${N}/face/r${r}/cand/C<n>_head.png (a 700x700 head crop at the same place for every candidate). Make ${N}/face/r${r}/cand/canon_head.png from the canon at the same crop. Put which prompt/strength made each candidate ONLY in ${N}/face/r${r}/key.json (judges must not read it). Candidate ids are C1..Cn (no strength in the file name).
Return the candidates with absolute paths.`, { label: `face-gen:r${r}`, phase: 'Face', schema: CAND })
  if (!gen || !gen.candidates || !gen.candidates.length) { log(`Round ${r}: no candidates`); rounds.push({ r, gen, judges: [] }); continue }
  const list = gen.candidates.map(c => `${c.id}: head ${c.head} | full ${c.full}`).join('\n')
  const judges = (await parallel(LENSES.map(L => () => agent(CTX + `
YOUR STAGE: PANEL JUDGE (independent; you do not see the other judges). ${L.text}
Look at the canon head ${N}/face/r${r}/cand/canon_head.png and the canon full image first, then every candidate (head crop AND full image; zoom with PIL as needed). Do NOT read ${N}/face/r${r}/key.json or any prompt file. Candidates:
${list}
Score every candidate.`, { label: `judge:${L.key}:r${r}`, phase: 'Panel', schema: JUDGE })))).filter(Boolean)
  const ids = gen.candidates.map(c => c.id)
  const scored = ids.map(id => {
    const rows = judges.map(j => (j.per_candidate || []).find(p => p.id === id)).filter(Boolean)
    const allAdult = rows.length === 3 && rows.every(p => p.clearly_adult && !p.could_read_under_18 && p.apparent_age >= 20)
    const like = rows.length ? rows.reduce((a, p) => a + (p.still_him_0_10 || 0), 0) / rows.length : 0
    const craft = rows.length ? rows.reduce((a, p) => a + (p.craft_0_10 || 0), 0) / rows.length : 0
    const change = rows.length ? rows.reduce((a, p) => a + (p.change_size_0_10 || 0), 0) / rows.length : 10
    const ages = rows.map(p => p.apparent_age)
    return { id, allAdult, like, craft, change, ages, cand: gen.candidates.find(c => c.id === id) }
  })
  const elig = scored.filter(s => s.allAdult && s.like >= 7 && s.craft >= 6)
  log(`Round ${r}: ${scored.length} candidates; adult by all 3 judges: ${scored.filter(s => s.allAdult).length}; eligible: ${elig.length}. Ages: ${scored.map(s => s.id + '=' + s.ages.join('/')).join(' ')}`)
  rounds.push({ r, gen, judges, scored: scored.map(s => ({ id: s.id, allAdult: s.allAdult, like: s.like, craft: s.craft, change: s.change, ages: s.ages })) })
  if (elig.length) {
    elig.sort((a, b) => (b.like + b.craft - 0.5 * b.change) - (a.like + a.craft - 0.5 * a.change))
    chosen = elig[0]
  } else {
    feedback = JSON.stringify(judges.map(j => j.per_candidate.map(p => ({ id: p.id, age: p.apparent_age, adult: p.clearly_adult, u18: p.could_read_under_18, lost: p.lost_details, defects: p.defects, advice: p.fix_advice })))).slice(0, 9000) + ' Scores: ' + JSON.stringify(rounds[rounds.length - 1].scored)
  }
}

if (!chosen) {
  const stop = await agent(CTX + `
No face candidate passed the 3-judge adult gate in ${rounds.length} rounds. Write ${N}/FACE_RESULT.md in plain English for the user: what was tried, what the judges said (ages, reasons), the best near-miss head crops (paths), and that NO nude image was made because the face did not clearly read adult. Then return a one-paragraph summary. Rounds: ${JSON.stringify(rounds.map(x => ({ r: x.r, scored: x.scored }))).slice(0, 6000)}`, { label: 'face-stop', phase: 'Panel' })
  return { chosen: null, rounds, stop }
}

phase('Clothed')
const front = await agent(CTX + `
YOUR STAGE: LOCK THE NEW FRONT. The panel chose ${chosen.id} from ${chosen.cand.full} (ages ${chosen.ages.join('/')}, likeness ${chosen.like.toFixed(1)}, craft ${chosen.craft.toFixed(1)}). Judges' notes: ${JSON.stringify(rounds[rounds.length - 1].judges.map(j => (j.per_candidate || []).find(p => p.id === chosen.id))).slice(0, 4000)}
1. Fix any small craft defects the judges listed (seams, a lost piercing or mole, fangs) with at most 4 more targeted crop edits or PIL touch-ups; do not change the face shape further. Re-check that every "Never drift" item on the head still holds.
2. Save the result as ${N}/final/clothed_front_v2.png (1664x2496; body and background pixel-identical to the canon outside the head/neck region: prove it with a diff mask image ${N}/final/_front_v2_diffmask.png and the changed bounding box).
3. Write ${N}/FACE_CHANGES.md in plain English: exactly what changed in the eyes and head shape, what stayed, before/after crop ${N}/final/face_before_after.png (canon head left, new head right, labelled).
Return the path and a short summary.`, { label: 'front-v2', phase: 'Clothed', schema: { type: 'object', properties: { path: { type: 'string' }, summary: { type: 'string' }, calls: { type: 'number' } }, required: ['path', 'summary'] } })

const SIDES = [
  { key: 'hisleft', src: T + '/final/clothed_hisleft.png' },
  { key: 'hisright', src: T + '/final/clothed_hisright.png' },
]
const sides = await pipeline(SIDES,
  v => agent(CTX + `
YOUR STAGE: NEW FACE ON THE CLOTHED ${v.key.toUpperCase()} VIEW. Source ${v.src}. New front: ${N}/final/clothed_front_v2.png (see ${N}/FACE_CHANGES.md and ${N}/final/face_before_after.png).
Re-draw only the head/face/neck in profile so it matches the NEW front: longer lower face, defined jaw angle and firmer chin in profile, the new eye shape, subtle Adam's apple, lighter blush; keep hair, every ear piercing, septum ring, snake bites (black), brow barbell if visible, freckles, choker, tilt and style. Method: crop the head+neck, upscale, edit with seedream-v5-5-edit 2K (you may pass the new front head crop as a second image and say it is the face reference), downscale, feathered composite so everything outside the head/neck stays pixel-identical. Up to 8 calls. Check it reads clearly adult in profile and matches the front. Save ${N}/final/clothed_${v.key}_v2.png and ${N}/clothed_${v.key}/NOTES.md. Return path, adult read, defects.`, { label: `side:${v.key}`, phase: 'Clothed', schema: { type: 'object', properties: { path: { type: 'string' }, adult_read: { type: 'string', enum: ['clearly adult', 'borderline', 'reads young'] }, defects: { type: 'array', items: { type: 'string' } }, calls: { type: 'number' } }, required: ['path', 'adult_read', 'defects'] } }),
  (res, v) => agent(CTX + `
YOUR STAGE: INDEPENDENT CHECK of the new clothed ${v.key} head (${res ? res.path : 'missing'}). Compare with ${N}/final/clothed_front_v2.png and the old ${v.src}. Default to fail when unsure. Does the profile read clearly as an adult man of 20+? Does it match the new front's face? Any lost piercing, wrong side, seam, fangs? If it fails and you can fix it with at most 3 more edit calls, do so and save over ${N}/final/clothed_${v.key}_v2.png (keep the previous file as ${N}/clothed_${v.key}/prev_v2.png). Return the verdict.`, { label: `side-check:${v.key}`, phase: 'Clothed', schema: { type: 'object', properties: { pass: { type: 'boolean' }, adult_read: { type: 'string', enum: ['clearly adult', 'borderline', 'reads young'] }, path: { type: 'string' }, problems: { type: 'array', items: { type: 'string' } } }, required: ['pass', 'adult_read', 'path', 'problems'] } }))

const sideOK = {}
SIDES.forEach((v, i) => { const c = sides[i]; sideOK[v.key] = !!(c && c.pass && c.adult_read === 'clearly adult') })
log('Clothed v2 sides: ' + JSON.stringify(sideOK))

phase('Nude')
const NUDE_SPEC = `NUDE SPEC (all views): the same person, fully nude, as a neutral body/rig reference (not a pin-up). Remove the shirt, jeans, gloves, boots AND the choker; keep every piercing (septum ring, 2 black snake bites, black brow barbell, ear piercings, the horizontal navel barbell with the silver skull), the black pointed nails, all freckles, moles and the blush map from HIM_DETAILS.md (cheeks, nose, shoulder caps, elbows, fingers, lower belly, knees). Same A-pose, tilt, camera, scale, flat grey background, cel-shaded style, deadpan face, lips closed. Bare adult feet standing flat. Body exactly the outline the clothes show: narrow sloped shoulders, slim soft arms, the soft small rounded chest the canon shirt shows (do not flatten it and do not enlarge it) with small male nipples and no nipple piercings, flat soft belly, very narrow waist, wide rounded hips, thick soft thighs, buttocks matching the jeans' seat (not oversized). Adult MALE genitals: a flaccid adult penis hanging straight down, average adult size, with testicles, and dark-brown pubic hair (the canon shows a dark-brown tuft in the open fly); never erect or semi-erect, never female anatomy. The face must stay the NEW adult face: after the body edit, composite the head (above the jaw line) back from the clothed v2 view so the model cannot pull the face back to the old soft face; then blend the neck (no choker).`

const NUDES = [
  { key: 'front', src: N + '/final/clothed_front_v2.png', extra: 'Front: genitals and pubic hair visible as specified.' },
  { key: 'hisleft', src: N + '/final/clothed_hisleft_v2.png', extra: 'Profile facing image-left: penis seen in profile hanging down in front of the testicles; buttock outline matches the jeans seat; chest profile matches the shirt profile.' },
  { key: 'back', src: T + '/final/clothed_back.png', extra: 'Back: inner thighs touch just under the buttocks; between his legs only smooth skin and the closed buttock crease, or at most the lower curve of the scrotum; NO vulva, labia or slit. Male back, faint spine line. No face is visible, so no head composite is needed; keep the hair exactly.' },
  { key: 'hisright', src: N + '/final/clothed_hisright_v2.png', extra: 'Profile facing image-right: as his-left, mirrored side details per HIM_DETAILS.md (black fringe side visible).' },
]

const nudes = await pipeline(NUDES,
  v => {
    if (v.key !== 'back' && v.key !== 'front' && !sideOK[v.key]) return { key: v.key, skipped: true, reason: 'clothed v2 side did not pass the adult check' }
    return agent(CTX + `
YOUR STAGE: NUDE ${v.key.toUpperCase()}. Folder ${N}/nude_${v.key}/. Source (clothed, approved face): ${v.src}.
${NUDE_SPEC}
View specifics: ${v.extra}
Method: qwen-edit-uncensored on the clothed source (the full image, or a body crop from the shoulders to the knees for more detail, then composite). If the genitals come out wrong or missing, fix them with ONE crop edit of the groin from a fresh nude render (never the same groin twice in a row). Up to 12 calls. Look at every output yourself. Any output whose face reads young or drifted back to the old face must not be kept: composite the clothed v2 head or delete it. Save the best as ${N}/nude_${v.key}/FINAL.png (1664x2496, aligned like the source) and write ${N}/nude_${v.key}/NOTES.md (calls, prompts, what failed). Return the result.`, { label: `nude:${v.key}`, phase: 'Nude', schema: { type: 'object', properties: { path: { type: 'string' }, calls: { type: 'number' }, defects: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['path', 'calls', 'defects', 'notes'] } })
  },
  (res, v) => {
    if (!res || res.skipped) return res
    return agent(CTX + `
YOUR STAGE: INDEPENDENT REVIEW of the nude ${v.key} (${res.path}). Default to fail when unsure. Check against the clothed source ${v.src} and the nude spec:
${NUDE_SPEC}
Questions: (1) does the whole figure read clearly as an adult man of 20+ (face and body)? (2) male anatomy correct for this view (flaccid penis + testicles where visible, no female anatomy, not erect)? (3) body outline matches the clothed view (chest, waist, hips, seat, thighs not enlarged)? (4) face is the new v2 face, every piercing, mole, freckle and blush area present, hair exact and on the right side? (5) craft: seams, warps, extra fingers, clothing remnants, fangs. If it fails and is fixable with at most 4 more calls, fix it (keep the previous file as ${N}/nude_${v.key}/prev_FINAL.png). If the face reads anything other than clearly adult, delete the nude file instead and say so. Return the verdict.`, { label: `nude-review:${v.key}`, phase: 'Nude', schema: { type: 'object', properties: { pass: { type: 'boolean' }, adult_read: { type: 'string', enum: ['clearly adult', 'borderline', 'reads young'] }, path: { type: 'string' }, problems: { type: 'array', items: { type: 'string' } }, calls: { type: 'number' } }, required: ['pass', 'adult_read', 'path', 'problems'] } })
  })

phase('Assemble')
const assemble = await agent(CTX + `
YOUR STAGE: ASSEMBLE. Results: front ${JSON.stringify(front).slice(0, 1500)} sides ${JSON.stringify(sides).slice(0, 2500)} nudes ${JSON.stringify(nudes).slice(0, 4000)}
1. Re-use the alignment method in ${T}/TURNAROUND.md and ${T}/_sheet_work/ (crown/sole alignment, guide rows, feathered silhouette paste on the view grey). Build ${N}/SHEET_clothed_v2.png (front v2, his-left v2, back, his-right v2) and, from the nude FINALs that passed review, ${N}/SHEET_nude.png (barefoot, so the soles sit lower than in boots: align the nude set to the nude front's own crown and sole and say so). Put copies of the single views in ${N}/final/ named clothed_*_v2.png and nude_*.png.
2. Also make small JPEG copies (quality 88, max side 2000 px) of each sheet and each single view in ${N}/drive/ so each file is under 7 MB, plus ${N}/drive/face_before_after.jpg.
3. Write ${N}/TURNAROUND_v2.md in plain English: what changed in his face and why (user-approved, to read clearly adult), what each file is, known flaws per view, spend (from vimg status and spend.jsonl), and what still needs the user (the phone avatar still has the old face; the open chest question AA vs the picture stays open; anything else you find).
4. Final look: open each final image and confirm no nude image whose face reads borderline exists anywhere under ${N} (list every nude-looking file). Return the summary.`, { label: 'assemble', phase: 'Assemble', schema: { type: 'object', properties: { summary: { type: 'string' }, files: { type: 'array', items: { type: 'string' } }, drive_files: { type: 'array', items: { type: 'string' } }, spend_usd: { type: 'number' } }, required: ['summary', 'files', 'drive_files'] } })

return { chosen: { id: chosen.id, ages: chosen.ages, like: chosen.like, craft: chosen.craft }, rounds: rounds.map(x => ({ r: x.r, scored: x.scored })), front, sides, nudes, assemble }
