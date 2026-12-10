export const meta = {
  name: 'head-sweep-build',
  description: 'Build six bigger-head variants of his picked look (+8% to OG +53%), fidelity-check them, and make a lineup sheet (DECISIONS FN)',
  phases: [{ title: 'Build' }, { title: 'Check' }, { title: 'Sheet' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const OUT = `${NB}/head_sweep`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. No image model and no paid call: code only. Write only under ${OUT}/. Delete only by explicit absolute paths.`
const CTX = `Taylor Rae Boyd is the owner's original adult character (22, he/him, 6'1", East Texas femboy). His picked look is ${NB}/detail/mouth/final_E2_MB.png (1936x2903 RGB, black background, a light sticker outline around the figure, 7.997 heads tall). The owner wants his head bigger, toward the OG comic proportion. Read DECISIONS section FN in ${S}/taylor/fix14/DECISIONS.md first (also DM and DO for how the 8-heads body was made: body scaled 1.215, head kept pixel-identical, neck blended, choker fitted).`
const V = [['h08', 1.08], ['h16', 1.16], ['h21', 1.211], ['h32', 1.32], ['h44', 1.44], ['hog', 1.534]]
const CS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix'] }

phase('Build')
let built = await agent(`${CTX}

Build six variants by code (Python, PIL/numpy/scipy/OpenCV as available), written as ${OUT}/build.py so it can be rerun on another master later (the cleaned 2x master will need the same transform). Variants and linear head scale s:
${V.map(([n, s]) => `${n}: s=${s}`).join(', ')}.

The head piece = hair (every lock, including side locks that hang to the jaw or below), skull, face, ears, earrings and face piercings. It is scaled as ONE rigid piece by s about a pivot at the chin/neck centre (the point where the jaw meets the neck on the figure's midline), with Lanczos resampling.
- The body below the neck stays pixel-identical: tee, arms, choker, everything. Find the chin/neck rows from the image, and record the pivot and the mask method in ${OUT}/NOTES.md.
- The neck between jaw and choker is re-blended: its top width follows the scaled jaw and its base is unchanged, with skin colour and the existing neck shading continued and the neck outline strokes redrawn at the body's line weight. The choker stays where it is on the neck.
- The bigger head covers the old one fully. Check that no old-head pixel (hair edge, ear, outline) peeks out anywhere.
- Hair that now falls lower over the shoulder or tee is drawn over it naturally, with its own dark outline kept.
- The light sticker outline around the whole figure is regenerated around the new silhouette, at the same width and colour as the original's.
- Line weight: after scaling, the head's ink lines are s times thicker. The body's lines are already about 1.2x the head's (DO), so up to s≈1.2 this matches. Above that, thin the head's ink lines back toward the body's weight with a morphological or line-aware step that keeps the face's look (eyes, lashes, mouth, fangs, freckles must look the same, just bigger). Note what you did.
- Canvas: the head grows upward past the top, so add the same top margin to every variant (enough for hog plus 40 px), black like the background. Write ${OUT}/<name>.png at full size, plus ${OUT}/now.png (final_E2_MB with the same top margin) for comparison.
Measure and record in ${OUT}/measure.json for every variant: skull-top-to-chin px, skull-top-to-sole px, heads tall (the DM definition), outline bbox. The expected heads tall is 1 + 6.997/s (h21 ≈ 6.78 = T0, hog ≈ 5.56 = OG). Report any variant that misses its target by more than 0.05.
Also write zoom crops for checking: ${OUT}/check/<name>_head.png (head, neck and choker at 1:1) and ${OUT}/check/<name>_full_small.jpg (full figure, about 900 px tall).
${KEEP_OUT}
Return: what you built, the pivot, the measurements and any problems.`, { label: 'build', phase: 'Build', effort: 'high' })

let checks = []
for (let round = 1; round <= 2; round++) {
  phase('Check')
  checks = await parallel(['seams-and-neck', 'face-and-lines'].map(lens => () => agent(`${CTX}

You are a fidelity checker for six bigger-head variants built by code in ${OUT}/ (read ${OUT}/NOTES.md and ${OUT}/measure.json). You never judge age, and say nothing about age. Your only question: is each variant a clean, natural drawing of the same character with a bigger head, with no build defects?
Your lens: ${lens === 'seams-and-neck' ? 'the cut and the join: seams around the head piece, old-head pixels peeking out, the neck blend (width, shading, outline strokes), the choker fit, hair over the shoulders and tee, the sticker outline around the new silhouette.' : 'the face and lines: the face must be the same face only bigger (eyes, lashes, brows, nose ring, mouth and fangs, freckles, piercings, earrings); ink line weight on the head against the body; any blur, halo or resampling artefact; hair shape and spikes kept.'}
Look at ${OUT}/check/*_head.png and *_full_small.jpg for all six variants, and ${OUT}/now.png for the original. Open the full-size variant PNGs where you need detail.
List must-fix defects only: things a viewer would notice as wrong in the drawing. Taste is not a defect, and neither is the head being bigger.
${KEEP_OUT} Do not edit anything. Return {verdict, must_fix (each naming the variant and where), notes}.`, { label: `check:${lens}:${round}`, phase: 'Check', schema: CS, effort: 'high' })))
  const must = checks.filter(Boolean).flatMap(c => c.must_fix || [])
  log(`check round ${round}: ${checks.map(c => c ? c.verdict : 'none').join(', ')}; ${must.length} must-fix`)
  if (!must.length || round === 2) break
  phase('Build')
  built = await agent(`${CTX}

Fix these defects in the head-sweep variants by changing ${OUT}/build.py and rerunning it (same rules as before: code only, body below the neck pixel-identical, head one rigid scaled piece). Keep ${OUT}/NOTES.md and measure.json current. Regenerate the check crops.
Defects:
${JSON.stringify(must, null, 1)}
${KEEP_OUT} Return what you changed and the new measurements.`, { label: `fix:${round}`, phase: 'Build', effort: 'high' })
}

phase('Sheet')
const sheet = await agent(`${CTX}

Make the owner's lineup sheet for the head sweep from ${OUT}/now.png and the six variants in ${OUT}/ (read ${OUT}/measure.json).
1. ${OUT}/lineup_full.jpg: seven full figures side by side, left to right: now, +8%, +16%, +21%, +32%, +44%, +53%.
   - Scale every figure to the SAME outline height, so he is the same 6'1" in each and only the head-to-body proportion changes.
   - Black background. Under each, a small light label: "now (8.0 heads)", "+8% (7.5)", and so on, with the heads tall rounded to 0.1. Label +21% as "+21% (6.8, before the 8-heads change)" and +53% as "+53% (5.6, OG)".
   - About 2400-3000 px wide, JPEG quality 92.
2. ${OUT}/lineup_heads.jpg: the same seven, cropped from the crown to the bottom of the tee, same scale as in sheet 1, with the same labels.
Write the labels with PIL text; no image model. No age number anywhere on the sheets. ${KEEP_OUT}
Return the two paths and their sizes.`, { label: 'sheet', phase: 'Sheet', effort: 'medium' })
return { built, checks, sheet }