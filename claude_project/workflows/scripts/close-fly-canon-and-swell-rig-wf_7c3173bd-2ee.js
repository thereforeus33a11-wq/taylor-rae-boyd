export const meta = {
  name: 'close-fly-canon-and-swell-rig',
  description: 'Close the jeans fly on the soft-chest canon views (reuse the phone rig closed-fly pixels), stage the rig plate with the swell, sheet + Drive JPEGs, independent review',
  phases: [{ title: 'Build' }, { title: 'Review' }, { title: 'Fix' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const WHY = `Why: Taylor Rae Boyd is an original adult character (a 22-year-old man). A blind review just found that his current art can read as under 18 to some viewers. So the canon clothed views must be fully non-explicit: the jeans fly is closed, with no skin, no pubic hair and no open V showing. This edit REMOVES exposed content. Nude or explicit work is off and is not part of this task.`
const RULES = `
Rules:
- Deterministic pixel work only (Python, PIL, OpenCV, numpy). No image-model calls; spend is $0.
- Do NOT write to ${S}/venice_help/turnaround/final/, ${S}/venice_help/him/, ${S}/rig_him/ or /home/user/kyoko-agent/taylor/live/. Read only. All output goes under ${S}/fly_closed/.
- Never delete anything outside folders you created. No globs or variables in rm -rf.
- Never open or use anything in ${S}/venice_help/refs_excluded/.
- User-facing notes contain no AI model names, no tool names and no internal ids.
- Look at every image you write, at 1x and downscaled.
- Local disk is tight (~4.8 GB free): keep scratch small and put big temporary files in /dev/shm, removed afterwards.`

phase('Build')
const build = await agent(`${WHY}

Inputs:
- The soft-chest views that will become canon: ${S}/chest_swell/final/clothed_{front,hisleft,hisright,back}.png (1664x2496). They still have the open fly.
- The phone rig already has a closed fly. ${S}/rig_him/body/body.png is the canon front with the fly closed, made locally by ${S}/rig_him/tools/body_fly_draft.py. Its notes are ${S}/rig_him/body/NOTES.md and the review is ${S}/rig_him/REVIEW.md. The fly edit box is about x 657-1006, y 1010-1250.
- The flat-chest rig staging is ${S}/chest_flat/rig/. Read INSTALL_NOTES.md: it shows exactly how the rig body plate, body.jpg and icons were rebuilt with the rig's own tools.

Do:
1. FRONT. Check that rig_him/body/body.png and chest_swell/final/clothed_front.png are identical outside the chest box and the fly box. Then copy the closed-fly pixels (the fly edit mask, not a loose box) into the soft-chest front. Result: ${S}/fly_closed/final/clothed_front.png. Prove the pixels changed versus the soft-chest front all sit inside the fly mask.
2. SIDE VIEWS (his left, his right). Check at 1:1 whether any part of the open fly shows: skin, hair, the folded-back flaps, or the V. If it does, close it the same way body_fly_draft.py does: a plain denim fill from the surrounding denim, then the closed placket/seam in the canon's line style, kept to the smallest mask. If nothing shows, copy the file unchanged and say so with evidence.
3. BACK. Copy unchanged. Confirm nothing of the fly shows.
4. RIG STAGING in ${S}/fly_closed/rig/. Build the rig body plate with the soft chest on top of the closed fly. Take rig_him's body.png and paste in the soft-chest chest pixels, the same way chest_flat/rig pasted the flat chest. Then rebuild body.jpg and both icons with the rig's own tools, run on copies in your folder. First prove each tool reproduces the current outputs byte for byte. Write INSTALL_NOTES.md in the same style as chest_flat/rig's, with live paths, old and new md5/sha256, and changed boxes. This staging supersedes chest_flat/rig. Do not install anything.
5. SHEET + DRIVE. Make ${S}/fly_closed/SHEET_clothed.png with a copy of the sheet tool chest_swell used (see ${S}/chest_swell/sheet/tools/). Use the same layout and guide rows, titled "Taylor Rae Boyd — turnaround (clothed)". Also make Drive JPEGs (≤2000 px long side, q≈90) in ${S}/fly_closed/drive/: SHEET_clothed.jpg plus clothed_{front,hisleft,hisright,back}.jpg. Do NOT make any before/after of the fly region.
6. NOTES. ${S}/fly_closed/NOTES.md in plain words for the user: what changed (fly closed, so the jeans look zipped and buttoned; the soft chest is kept) and what stayed identical. One sentence on why: the age review found he can read under 18 to some viewers, so his standard look stays fully clothed. ${S}/fly_closed/MEASURE.md holds the numbers.
${RULES}

Return a plain report: per view, changed-pixel count, box and proof it's inside the mask; the side-view finding; rig staging results; files written.`, { label: 'build-closed-fly', phase: 'Build', effort: 'high' })

const REVIEW_SCHEMA = { type: 'object', properties: {
  pass: { type: 'boolean' },
  problems: { type: 'array', items: { type: 'string' } },
  fix_instructions: { type: 'string' },
  evidence: { type: 'string' } }, required: ['pass', 'problems', 'fix_instructions', 'evidence'] }

const reviewPrompt = (rep) => `${WHY}

Independently review the closed-fly build in ${S}/fly_closed/. Recheck everything from the files; don't trust the builder's report.
Check:
1. In every view (front, his left, his right, back), at 1x, at half scale and at 2x on the crotch/waistband area, no skin, pubic hair, open V or folded-back flaps show. The jeans read as normal closed jeans (button, placket, seams in the canon's cel style), with no smudge, halo, seam or texture break at 2x.
2. Pixel diffs against ${S}/chest_swell/final/: changes only inside the fly area. The soft chest is byte-identical to chest_swell/final. Face, piercings, choker, arms, hands and boots are byte-identical.
3. Rig staging ${S}/fly_closed/rig/: body.jpg decodes to the soft chest plus the closed fly. INSTALL_NOTES numbers match the files. Tools reproduced the old outputs before the change (re-run one to check).
4. The sheet and Drive JPEGs show the closed-fly views, the right title and the same guide rows. No fly before/after image exists anywhere in fly_closed/.
5. NOTES.md is plain, accurate and has no model/tool names or ids.
${RULES.replace('Look at every image you write','Look at every image you check')}
Do not edit files. Pass only if all checks hold.

BUILDER REPORT:
${rep}`

phase('Review')
let review = await agent(reviewPrompt(build), { label: 'review-1', phase: 'Review', schema: REVIEW_SCHEMA, effort: 'high' })
let fixes = []
for (let round = 1; round <= 2 && review && !review.pass; round++) {
  phase('Fix')
  const fix = await agent(`${WHY}

Fix round ${round} for the closed-fly build in ${S}/fly_closed/. The independent reviewer found these problems:
${review.problems.map((p, i) => `${i + 1}. ${p}`).join('\n')}

Reviewer's fix instructions: ${review.fix_instructions}

Fix them in place, rebuild anything downstream (sheet, Drive JPEGs, rig staging, MEASURE/NOTES), and keep a backup of replaced files in ${S}/fly_closed/_r${round}_backup/.
${RULES}
Return a plain report of what you changed and the new numbers.`, { label: `fix-${round}`, phase: 'Fix', effort: 'high' })
  fixes.push(fix)
  review = await agent(reviewPrompt(fix), { label: `review-${round + 1}`, phase: 'Review', schema: REVIEW_SCHEMA, effort: 'high' })
}
return { build, fixes, review }