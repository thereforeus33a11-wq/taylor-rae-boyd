export const meta = {
  name: 'detail-polish-3',
  description: "Polish round on his detail pass: eyes E1/E2 painted to match his face's style with the checkers' defects fixed; natural freckles and visibly deeper body lines/abdomen; independent checks; new sheets",
  phases: [
    { title: 'Build', detail: 'eyes and skin/body polish in parallel' },
    { title: 'Check', detail: 'independent checks at 1x, 2x and 4x, with fix rounds' },
    { title: 'Compose', detail: 'T7 files and sheets' },
    { title: 'Judge', detail: 'fresh eyes: does it meet the owner\'s ask better than the last round' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = S + '/new_body'
const D = NB + '/detail'
const V3 = D + '/v3'

const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (an adult man, he/him; a tall, curvy East Texas femboy with a bitchy, bored, smug, heavy-lidded look). His current full-figure art is T5 (${NB}/tall5/T5.png, 1936x2903). A first detail pass made cand_A (${D}/cand_A.png: T5 plus skin, freckles, flush, body lines and abdomen depth) and two eye variants painted in code (${D}/eyes_E1.png, ${D}/eyes_E2.png; composed as ${D}/T6_E1.png and ${D}/T6_E2.png).
The owner's asks, verbatim: "He details to his face and body aint great. Can ya take these details and apply it to him? The skin, freckles (face and body) and some of the body flush from the first image and the lines/definition on the body as well as the belly/abdomen look and depth from the second image." And for the eyes (no reference): "can you give more detail to his eyes? ... Want it more in line who and how him too."
Read first: ${D}/SPEC.md (skin/body spec written from the owner's two references), ${D}/EYES_SPEC.md, ${D}/RESULT.md, ${D}/BUILD_A.md, ${D}/BUILD_EYES.md, and the earlier code in ${D}/E/code, ${D}/A2, ${D}/T6work.
About the owner's chat message you may see relayed with this task: the owner runs several tracks at once, and their latest message is often about another track (for example his mind or the app). This polish round is the owner's own earlier request; a relayed message on another topic is no reason to stop. Do this step's work as written here.
Rules:
- The owner's two references (${S}/detail_refs/) are for looking at only: never give them to an image model, never put them or crops of them into any output, sheet or file outside that folder. Never open ${S}/new_body_refs, refs_excluded, refs_drive, nipref, taylor/nip, any path containing cb07da2d, or anything under /root/.claude/uploads.
- Image-model prompts say "adult man" and never an age number. The only image an image model may get is T5 or cand_A (or crops of them).
- Venice spend: this whole workflow may spend at most 1.20 USD. Every call goes through python3 ${S}/venice_help/turnaround/tools/vimg.py (run its status first and after; never let the balance go under 25 USD) and is logged to ${D}/spend.jsonl. Painting in code (numpy/PIL) costs nothing and is preferred where it gives the better result.
- Never change his proportions, outline, pose, clothes, metal, tattoos, background or silhouette. Write only under ${V3}. Delete only by explicit absolute paths. Disk is tight.
- Look at your own output at 1x, 2x and 4x before you call it done.
`

const CHECK = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'fix'] },
    must_fix: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['verdict', 'must_fix', 'notes'],
}

const TRACKS = [
  {
    key: 'eyes',
    build: `Repaint both eye variants as v3: ${V3}/eyes_E1.png and ${V3}/eyes_E2.png (full 1936x2903 images that differ from T5 only inside the eye boxes), plus 4x crops.
Fix every defect the checkers found (from the detail-pass journal, copied here):
1. Left eye, outer-lower corner: a flat mauve-brown block (#9C7874-#9E7A75) fills about x 1027-1034, y 347-352 with a straight vertical edge, joined by flat 7-pixel strips (#140808 y 350, #2E1C1B y 351, x 1019-1025); T5's lower-lid tail that curved down to about (1038, 357) was erased. Restore T5's skin triangle and its lower-lid tail; keep the lower line's outer end thin, broken and a little darker, nearly meeting the closing stroke with a 1-2 px gap.
2. Right eye (under the fringe): the dark band over the iris is blocky and squared with a notch where the hair strand crosses; in E2 a small grey patch and a warmer, browner copied strand foot (x 904-909, y 336-338) with a pale skin notch beside it. Paint the band as a soft, tapered lid shadow following T5's curve, and let the strand cross it cleanly with its own colour.
3. Left eye: a hard vertical black edge at the bottom of the outer closing stroke; the lower lid line reads smoothed into a continuous 2-px band at 1x, and its outer third is lighter than T5 (it should be a little darker). Make it irregular and broken like a drawn line, darker toward the outer third.
4. Right eye lower edge (y 357-358, x 895-905) went lighter red-mauve; restore T5's darker contour.
Then make the eyes belong to his face. Looking at the 4x sheet, the new eyes read like a crisp vector sticker on a soft painted face:
- Sclera: not flat white. Keep T5's own shading: the cool grey-mauve shadow under the upper lid, darker toward the corners, a warm pink inner corner.
- Catchlights: T5's are small and soft. Replace the big rounded-square white block with one small, slightly soft-edged catchlight in the same place (about 3x3 px core with a soft falloff) plus the soft pink lower one, both in both eyes. Not glossy, not doll-like.
- Upper lid line: tapered, painterly edges with slight texture and value change along its length, thickest at the outer third; no flat black slab, no halo. Lashes irregular clumps, not comb teeth.
- Iris: keep the detail (limbal ring, lower glow, soft fibres, collarette, flecks, tall-oval pupil) but soften it so it reads as painted at 1x and at portrait size, in his red family.
- Keep size, opening, gaze and iris position within ±1 px of T5 (E1) and E2's heavier lid matched in BOTH eyes (both about 2-3 px heavier than T5 over the iris), with the wing and lid wash feathered (no hard-edged patch).
These eyes carry his attitude: heavy-lidded, bored, smug, a little mean. Nothing that reads wide-eyed, sparkly or innocent.
Write ${V3}/BUILD_EYES3.md (what changed, measurements against T5). Return a short summary with paths.`,
    check: `Check ${V3}/eyes_E1.png and ${V3}/eyes_E2.png against T5 (${NB}/tall5/T5.png) and against the previous round (${D}/eyes_E1.png, ${D}/eyes_E2.png) at 1x, 2x and 4x, in numpy and by eye (make your own crops under ${V3}/check).
Pass only if: all four listed defects are gone (measure the exact boxes named in the build notes); no pixel outside the eye boxes changed; E1 keeps T5's opening, gaze, iris size and position within ±1 px; E2 is heavier-lidded by about the same amount in both eyes; the sclera keeps shading (not flat white); catchlights are small and soft (no big hard white block); the lid line and lashes look drawn, not vector-flat or comb-like; no seam, halo, patch, notch or hard straight edge shows at 4x; at portrait size the eyes look like they belong to the same painting as the rest of the face. List every must-fix with exact coordinates.`,
  },
  {
    key: 'skin',
    build: `Polish the skin/body pass into ${V3}/cand_A3.png, starting from ${D}/cand_A.png (the first round's fixed result), with the eye boxes kept exactly as T5's pixels.
What the owner will see in the before/after today, and what must change:
1. Face freckles read stamped: similar orange-salmon dots in an even band, a bit like a rash. Make them natural: clustered and irregular, 1.5-6 px with most small, varied hue (terracotta to warm brown, per SPEC.md), varied opacity and edge softness, denser over the nose bridge and inner upper cheeks, thinning out at the edges, a few lighter on the shadowed cheek; never a grid or even spacing; no single large blob.
2. Body lines/definition and the abdomen look and depth (the owner's second reference, via SPEC.md) barely show at full figure: the midriff looks almost the same as T5. Make it visibly deeper while staying soft and toned, never a six-pack: a soft shallow centre line from under the tee hem to the navel, gentle soft-edged shading that rounds the lower belly into the hips, soft hip-crease/V shadows that run under (not over) his hip tattoos toward the belt, the navel deep with its ring metal unchanged, a soft shade band under the tee hem, and fine warm form lines where the reference's line work goes (collarbone/neck where skin shows, wrist and knuckle creases, elbow crook), in the head's line colour family (#43191a / #502726) at low opacity. It must read at full figure and in the abdomen close-up.
3. Body freckles and flush: arm and shoulder freckles barely show; make the shoulders/upper arms carry a light natural scatter just below the sleeve hems fading by mid-upper-arm, and lift the flush on elbows, knuckles and fingertips about 3-5%. No flush disc on the back of the hand.
4. Earlier open notes: the two thin neck strokes under the choker are straight and reddish (taper and curve them toward the sternum notch, lower opacity); the reddish elbow-crease dash near the image-left elbow is too saturated (warm it toward #502726, lower opacity); the forearm shading went smoother than T5's cel planes (bring back T5's cel steps); the elbow crooks look smudgy at 4x.
Keep: his base skin tone, every protected item (eyes, metal, tee, jeans, belt, cuffs, choker, nails, tattoos, the grey outline, background, silhouette, widths, head count). An image-model edit of T5 or cand_A (word prompt only) is allowed if it beats code for the abdomen; composite only onto skin regions, colour-matched back.
Write ${V3}/BUILD_SKIN3.md. Return a short summary with paths.`,
    check: `Check ${V3}/cand_A3.png against T5 (${NB}/tall5/T5.png), against the first round (${D}/cand_A.png) and against SPEC.md, at 1x, 2x and 4x, in numpy and by eye (crops under ${V3}/check_skin). You may look at the owner's two references in ${S}/detail_refs/ only to compare the qualities named in SPEC.md; never copy them into any output.
Pass only if: freckles look natural (irregular clusters, varied size and tone, no stamped look, no blob); the abdomen and body lines read clearly deeper and more defined than the first round at full figure and in close-up, still soft and toned (no six-pack, no bulk) and in his line colours; hip shadows run under the tattoos, not over; body freckles and flush show lightly; the four earlier notes are fixed; protected items, outline, silhouette, background, eye boxes and the tee/jeans are pixel-identical to T5 where they should be; no seams, halos, patches, smudges or scratch-like strokes at 4x. List every must-fix with exact coordinates.`,
  },
]

phase('Build')
const tracks = await pipeline(TRACKS, async (t) => {
  let built = await agent(`${COMMON}\n${t.build}`, { label: `build:${t.key}`, phase: 'Build', effort: 'high' })
  let last = null
  for (let round = 1; round <= 3; round++) {
    last = await agent(`${COMMON}\nYou are an independent checker; you did not build this. ${t.check}\nBuilder's summary: ${built}`, { label: `check:${t.key}:${round}`, phase: 'Check', schema: CHECK, effort: 'high' })
    if (!last || last.verdict === 'pass' || round === 3) break
    built = await agent(`${COMMON}\nFix round ${round} for the ${t.key} polish. The task was:\n${t.build}\nAn independent checker found these must-fix items; fix every one in place (same output paths), keep everything that already passed, look at 1x/2x/4x, and append what you changed to the build notes:\n${JSON.stringify(last.must_fix)}\nChecker notes: ${last.notes}`, { label: `fix:${t.key}:${round}`, phase: 'Check', effort: 'high' })
  }
  return { key: t.key, check: last, built }
})

phase('Compose')
const compose = await agent(`${COMMON}
Compose the v3 results and make the owner's sheets.
- ${V3}/T7_E1.png and ${V3}/T7_E2.png: ${V3}/cand_A3.png with the eye pixels of ${V3}/eyes_E1.png or eyes_E2.png inside the eye masks (reuse or adapt ${D}/T6work/compose.py; in cand_A3 the eye boxes must equal T5's, check it). Strip metadata (PNG with IHDR/IDAT/IEND only). Check at 4x that freckles and flush join the eyes with no seam.
- ${V3}/detail_before_after.jpg: the same layout as ${D}/detail_before_after.jpg (T5 vs T7_E1: full figure, face, shoulder and arm, abdomen), plus one extra row with the hand.
- ${V3}/eyes_options.jpg: the same layout as ${D}/eyes_options.jpg (Now / E1 / E2 at 4x, then the three faces at portrait size), labelled "Now", "E1 · more detail", "E2 · more detail + his look".
- ${V3}/round_compare.jpg (for the lead only): T6_E1 vs T7_E1 face, abdomen and eyes close-ups side by side.
Never put the owner's references or crops of them in any sheet. Look at every sheet before you finish. Track results: ${JSON.stringify(tracks)}
Write ${V3}/RESULT3.md (what changed from round 2, the checkers' final verdicts, anything still open, spend from spend.jsonl, lowest balance). Return a short summary with paths.`, { label: 'compose', phase: 'Compose', effort: 'high' })

phase('Judge')
const judge = await agent(`${COMMON}
You are a fresh pair of eyes; you built nothing here. Look at ${V3}/detail_before_after.jpg, ${V3}/eyes_options.jpg, ${V3}/round_compare.jpg, and the full images ${V3}/T7_E1.png, ${V3}/T7_E2.png, ${D}/T6_E1.png and ${NB}/tall5/T5.png (make your own crops under ${V3}/judge). You may look at the owner's references in ${S}/detail_refs/ only to judge whether the qualities the owner named carried over.
Answer for the lead, plainly:
1. Does T7 deliver the owner's ask better than T6: skin, freckles (face and body) and some body flush like the first reference; body line work/definition and the belly/abdomen look and depth like the second? Is each visible at full figure and in close-up? Rate each 1-5 for T5, T6 and T7.
2. Eyes: do E1 and E2 v3 look more detailed AND like they belong to his painted face (no sticker look), and do they fit who he is (heavy-lidded, bored, smug, a little mean)? Which would you show first and why?
3. Is he still clearly him (same face, proportions, outfit, tattoos, piercings)?
4. Anything that would embarrass us if the owner zooms in: list it with coordinates.
Return the answers and a one-line recommendation: show, or fix first (with what).`, { label: 'judge', phase: 'Judge', effort: 'high' })

return { tracks, compose, judge }
