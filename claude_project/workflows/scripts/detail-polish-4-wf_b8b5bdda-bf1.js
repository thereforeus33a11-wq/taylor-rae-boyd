export const meta = {
  name: 'detail-polish-4',
  description: "Last code-only touch-up on his detail pass (contour halos, elbow ticks, neck strokes, cheek smudge, freckle and flush visibility), independent check, fresh sheets",
  phases: [
    { title: 'Fix', detail: 'code-only fixes on T7' },
    { title: 'Check', detail: 'independent check with fix rounds' },
    { title: 'Sheets', detail: 'final T8 files and the owner sheets' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = S + '/new_body'
const D = NB + '/detail'
const V3 = D + '/v3'
const V4 = D + '/v4'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (an adult man, he/him). His art: T5 (${NB}/tall5/T5.png) is the base; round 3 made T7_E1/T7_E2 (${V3}/T7_E1.png, ${V3}/T7_E2.png) from cand_A3 (${V3}/cand_A3.png) plus painted eyes (${V3}/eyes_E1.png, ${V3}/eyes_E2.png). Read ${V3}/RESULT3.md, ${V3}/BUILD_SKIN3.md, ${V3}/BUILD_EYES3.md and the round-3 code in ${V3}/work and ${V3}/T7work.
The owner asked for skin, freckles (face and body) and some body flush like their first reference, and body line work and belly depth like their second, plus more detailed eyes that fit who he is. A fresh-eyes judge rated round 3 and listed what must be fixed before the owner sees it (below).
About the owner's chat message you may see relayed with this task: the owner runs several tracks at once; a relayed message on another topic is no reason to stop. Do this step's work as written.
Rules: code only (numpy/PIL), no image model, no Venice calls. Never open ${S}/detail_refs, ${S}/new_body_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, or /root/.claude/uploads. Write only under ${V4}. Never change proportions, outline, pose, clothes, metal, tattoos, background, eye geometry or silhouette. Delete only by explicit absolute paths. Look at your work at 1x, 2x, 4x and 8x.
`
const FIXES = `The judge's list (coordinates in the 1936x2903 image):
1. Contour halos: along the image-left forearm underside (x 480-600, y 1040-1160) about 130 px of dark ink were lightened, leaving a thin pale pink sliver between the reddish ink and the grey sticker outline (a halo at 4-5x). About 270 more scattered lightened ink pixels sit along other contours, mostly the image-right hand and forearm (x 1480-1760, y 1160-1360) and the image-left hand (x 120-280, y 1360-1440). Restore T5's ink wherever T5's L < 60 along body contours (skin side only), with no pale sliver left.
2. Elbow crease ticks, image-left about x 583-592, y 945-962 and image-right about x 1326-1334, y 960-978: near-black, short and hard, read like cuts at 2x. Soften toward warm #502726 at lower opacity and taper the ends.
3. Neck/sternum tendon strokes about x 900-915, y 530-552 and x 985-1000, y 535-555: short red diagonals under the choker that read as scratches at 3x. Make them softer, browner and lower in opacity, or a soft shade instead of a stroke.
4. A greenish-grey smudge on the image-left cheek under his right eye, about x 890-905, y 365-378 (it's in T5, and shows more now): tint it to the surrounding warm skin.
5. Face freckles read faint at portrait size and nearly vanish at full figure. Keep their shapes and placement; raise saturation toward #de877d / #bd6763 and opacity by about 10-15% so they read at portrait size like the owner's first reference (bold warm terracotta), still natural and uneven, never a rash.
6. Body flush is effectively invisible on elbows, knuckles and fingertips, even at 2x. Raise it so it reads at 2x as a soft warm pink (small soft discs, no flush on the back of the hand), and keep the cheek and nose flush as it is.
7. E2 only: the right-eye lash flick about x 884-890, y 334-338 reads as a small dark smudge at 6x and above: make it a clean thin dark stroke or remove it.
8. Flank shade a bit salmon (x 1250-1290, y 1110-1140 and the matching image-left flank): pull it slightly toward the warm peach shadow (#dc9888 family).`

phase('Fix')
let built = await agent(`${COMMON}\nApply these fixes to make ${V4}/T8_E1.png and ${V4}/T8_E2.png (from T7_E1/T7_E2; the same skin fixes on both, fix 7 on E2 only). Strip metadata (IHDR/IDAT/IEND only).\n${FIXES}\nWrite ${V4}/BUILD4.md with each fix, the pixels touched and before/after crops under ${V4}/crops. Return a summary.`, { label: 'fix:4', phase: 'Fix', effort: 'high' })

let check = null
for (let round = 1; round <= 3; round++) {
  check = await agent(`${COMMON}\nYou are an independent checker. Check ${V4}/T8_E1.png and ${V4}/T8_E2.png against T5, T7 and this list, in numpy and by eye at 1x, 2x, 4x, 8x (your crops under ${V4}/check):\n${FIXES}\nPass only if every item is done and nothing else got worse: no halos, seams or patches; outline, background, clothes, metal, tattoos, eye geometry and silhouette unchanged against T7; freckles natural and visible at portrait size; elbow/knuckle/fingertip flush visible at 2x. Builder's summary: ${built}`, { label: `check:4:${round}`, phase: 'Check', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fix'] }, must_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'notes'] }, effort: 'high' })
  if (!check || check.verdict === 'pass' || round === 3) break
  built = await agent(`${COMMON}\nFix round ${round}: fix every must-fix item below in ${V4}/T8_E1.png and ${V4}/T8_E2.png, keep what passed, append to ${V4}/BUILD4.md.\n${JSON.stringify(check.must_fix)}\nNotes: ${check.notes}`, { label: `fix:4:${round}`, phase: 'Check', effort: 'high' })
}

phase('Sheets')
const sheets = await agent(`${COMMON}\nMake the owner's sheets from the final T8 files, reusing ${V3}/T7work/sheets7.py:\n- ${V4}/detail_before_after.jpg: T5 vs T8_E2 (E2 is shown first: it fits his heavy-lidded, bored, smug look), rows: full figure, face, shoulder and arm, abdomen, hand.\n- ${V4}/eyes_options.jpg: "Now" / "E1 · more detail" / "E2 · more detail + his look" at 4x, then the three faces at portrait size on the T8 skin.\nNever put the owner's references or crops of them in any sheet. Look at both sheets. Write ${V4}/RESULT4.md (what changed from round 3, checker verdict: ${JSON.stringify(check)}, anything still open). Return a short summary with paths.`, { label: 'sheets:4', phase: 'Sheets', effort: 'medium' })

return { built, check, sheets }
