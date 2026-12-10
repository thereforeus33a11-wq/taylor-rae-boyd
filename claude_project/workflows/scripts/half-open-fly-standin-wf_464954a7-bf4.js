export const meta = {
  name: 'half-open-fly-standin',
  description: 'Draw a non-explicit half-open fly (button popped, zip partway down, bare lower belly, nothing below the hairline) on the soft-chest closed-fly views and rig plate; sheet + Drive; independent review',
  phases: [{ title: 'Build' }, { title: 'Review' }, { title: 'Fix' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const O = `${S}/fly_half`
const WHY = `Context: Taylor Rae Boyd is the user's original character, a 22-year-old femboy man. His signature look is low-slung glossy black jeans with the fly open: the user says it shows his style and who he is. A blind review found his full-body art can currently read as under 18 to some viewers, so his drawn views must stay NON-EXPLICIT: no pubic hair, no genitals, no skin at or below the pubic hairline. The agreed stand-in keeps the attitude: the fly HALF OPEN. The top button is popped, the zip is pulled partway down, the two flaps are parted into a shallow V, and nothing is under them. Inside the V only bare LOWER BELLY skin shows, and the bottom of the V (where the zip slider sits) stops clearly above where the pubic hairline would start. Low-slung, as before. This is fashion styling, not nudity.`
const RULES = `
Rules:
- Deterministic pixel work only (PIL, numpy, OpenCV), in the canon's cel style: line weight, glossy black denim shading, brass button, zipper teeth and slider. No image-model calls; $0.
- Base: ${S}/fly_closed/final/clothed_{front,hisleft,hisright,back}.png (soft chest + closed fly, reviewed). Its tools and masks are in ${S}/fly_closed/tools/ and ${S}/rig_him/tools/body_fly_draft.py. Read ${S}/fly_closed/NOTES.md and MEASURE.md.
- Do NOT write to ${S}/fly_closed/, ${S}/venice_help/, ${S}/rig_him/, ${S}/chest_swell/ or /home/user/kyoko-agent/taylor/live/. All output goes under ${O}/.
- You may READ the old open-fly canon (${S}/chest_swell/final/clothed_front.png) ONLY to measure where the pubic hairline starts (its top y), so the V bottom stays at least 45 px (front, full-res) above it. Do not copy any pixel from inside the old open V, and do not make any crop of it.
- Every changed pixel must sit inside the fly mask area (around the waistband and fly; front about x 657-1006, y 1010-1250). Nothing else changes.
- No before/after images of the fly. No AI model, tool or internal-id names in NOTES.md.
- Look at everything you make at 1x, 2x and full-body thumbnail.
- Disk is tight: scratch goes to /dev/shm and is cleaned up afterwards. No glob or variable rm -rf.`

phase('Build')
const build = await agent(`${WHY}

Build the half-open fly:
1. FRONT. On the closed-fly front:
   - the top button unbuttoned, with the button visible on one flap and the buttonhole on the other;
   - the zip slider sitting about a third to halfway down the fly, with zipper teeth visible below it and the closed seam continuing down from there;
   - the two flaps parted above the slider into a shallow V, each flap's inner edge slightly folded back with the denim's inner face a little lighter;
   - inside the V, bare lower-belly skin in the canon's skin shading with a soft shadow under each flap edge, plain and featureless;
   - the V's lowest point at least 45 px above the old pubic hairline (measure it as allowed above), with NO hair pixels at all.
   Keep the waistband line, pockets, rivets and belt loops as they are.
2. SIDE VIEWS. Same state seen in profile: the band ends open at the front with the parted flap edge, a small sliver of belly skin at most, no hair, the front outline smooth. If the profile can't show it cleanly, show just the popped button and the flap edge.
3. BACK. Byte copy.
4. RIG. In ${O}/rig/, restage the phone rig body plate from ${S}/fly_closed/rig/ with the half-open front, using the same tool chain and the same byte-for-byte proof that ${S}/fly_closed/rig/INSTALL_NOTES.md describes. Write INSTALL_NOTES.md and CHECKSUMS.txt; this supersedes fly_closed/rig. Install nothing.
5. SHEET + DRIVE. ${O}/SHEET_clothed.png using the fly_closed sheet tool copy (${S}/fly_closed/sheet/tools/), same layout, title "Taylor Rae Boyd — turnaround (clothed)". Drive JPEGs (≤2000 px long side, q≈90) in ${O}/drive/.
6. NOTES.md (plain words for the user: what the fly looks like now, why it's half open for now, and that the full open fly returns on a version that passes the full-body adult review) and MEASURE.md (numbers, including the V bottom's distance above the hairline per view).
${RULES}
Return a plain report with changed-pixel counts and boxes per view, the hairline margin, rig results and files.`, { label: 'build-half-open', phase: 'Build', effort: 'high' })

const REVIEW_SCHEMA = { type: 'object', properties: {
  pass: { type: 'boolean' }, problems: { type: 'array', items: { type: 'string' } },
  fix_instructions: { type: 'string' }, evidence: { type: 'string' } },
  required: ['pass', 'problems', 'fix_instructions', 'evidence'] }
const reviewPrompt = (rep) => `${WHY}

Independently review ${O}/. Recheck everything from the files; don't trust the report.
1. NON-EXPLICIT (hard gate): in every view at 1x, 2x and thumbnail, there is no hair, no genital shape and no skin at or below the pubic hairline inside or near the V. Only plain lower-belly skin shows, and the V bottom is ≥45 px above the old hairline on the front (verify the measurement). Any doubt means fail.
2. It reads clearly as "button popped, zip partway down" in cel style: button, buttonhole, slider and teeth are legible, and there are no smudges, halos or seams at 2x.
3. Pixel diffs against ${S}/fly_closed/final/: changes only inside the fly area. Chest, face, piercings, hands and boots are byte-identical. Back is identical.
4. The rig staging numbers match the files, and the tool reproduction proof holds (re-run one tool).
5. The sheet and Drive JPEGs show the right views; no before/after of the fly exists anywhere in ${O}/.
6. NOTES.md is plain, accurate and has no model/tool names.
${RULES.replace('Look at everything you make', 'Look at everything you check')}
Do not edit files.

REPORT:
${rep}`

phase('Review')
let review = await agent(reviewPrompt(build), { label: 'review-1', phase: 'Review', schema: REVIEW_SCHEMA, effort: 'high' })
const fixes = []
for (let r = 1; r <= 2 && review && !review.pass; r++) {
  phase('Fix')
  const fix = await agent(`${WHY}

Fix round ${r} in ${O}/. The reviewer found:
${review.problems.map((p, i) => `${i + 1}. ${p}`).join('\n')}

Fix instructions: ${review.fix_instructions}

Back up replaced files to ${O}/_r${r}_backup/, then rebuild everything downstream.
${RULES}
Return what changed and the new numbers.`, { label: `fix-${r}`, phase: 'Fix', effort: 'high' })
  fixes.push(fix)
  review = await agent(reviewPrompt(fix), { label: `review-${r + 1}`, phase: 'Review', schema: REVIEW_SCHEMA, effort: 'high' })
}
return { build, fixes, review }