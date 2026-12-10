export const meta = {
  name: 'taylor-front-face-fix',
  description: 'Fix the front view head per the user (straight ahead, upright, symmetric, no jaw glitch): artist regenerates and composites the head into clothed + bare, three reviewers, fix round, final check',
  phases: [
    { title: 'Fix', detail: 'artist: square-on head, composite into clothed and bare front' },
    { title: 'Review', detail: 'on-model, straight-ahead geometry, linework/glitches' },
    { title: 'Fix2', detail: 'artist addresses the reviews' },
    { title: 'Final', detail: 'two reviewers on the final images' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const W = `${S}/fix15/front_face`
const CTX = `
## Who and what
Taylor is the user's OWN original adult comic character (21, bike courier for Jim's Delivery). Her character turnaround has four
views, each CLOTHED and BARE (the bare one is a non-sexual anatomical reference for 3D/2D rigging). The user looked at the v14 front
and said: "her face seems off. Like its orientated wrong. I see it glitching. Should be facing straight ahead towards us." Their
markup circles the head and neck: ${S}/fix14/user_markup_front_face.jpg. Read ${S}/fix14/DECISIONS.md section M (and K4 for hair).
Inputs (read only): ${S}/fix14/front/clothed_v14.png and ${S}/fix14/front/bare_v14.png (1696x2528; the head is identical in both).
What is wrong now: the head tilts toward image-left and turns toward image-right, the nose is off the centre line, the eyes look
sideways, there is a black wedge under the image-right jaw and a broken jaw/chin line.
GOAL: a square-on head: upright, facing straight at us, eyes looking at the viewer, symmetric features, a clean jaw and neck, centred
over the collarbones; on-model to the comic (glowing aqua eyes with a white four-point star, neutral closed mouth, no fang, face
freckles densest in a band under the eyes and lighter on the nose, the ahoge, the red visor as now, the hair lock crossing the
image-left cheek, hair exactly as in the originals: long straight sun-bleached blonde, no darker crown), in the comic's style
(tapered black brush outlines, cel shading, the thin blue-grey rim band inside the silhouette edge). Everything outside the head,
neck and the hair that frames them stays pixel-identical. Same head in clothed and bare.
Ground truth (the "OG images"; always go back to them): ${UP}: face close-up 682ff3a1-image.*, pages 9a2d88df-image.jpg,
33a7fbe2-image.jpg, f0e82b9e-image.png, the user's own corrected front af7a4a11-image.png. NEVER open or use cb07da2d.
The earlier head regeneration attempt is in ${S}/fix13/front/gen_head/ and notes ${S}/fix13/front/notes.md (learn from it).
Tools: image editing via Venice (the proxy injects the key; never read, print or store any key):
  python ${S}/gen5.py <outdir> <tag> <prompt.txt> <ref1.png,ref2.png,...> <model>:<n>   env RATIO (2:3, 1:1, 3:4, auto), RES (1K, 2K, 4K),
  MAXSIDE (default 1536, up to 3072). Models: seedream-v5-5-edit (best so far, RES=4K), seedream-v5-pro-edit, qwen-edit-uncensored,
  nano-banana-pro-edit, flux-3-image-edit, gpt-image-2-edit, kling-v4-image-edit, qwen-image-3-pro-edit. If a model refuses, switch
  model; never reword a prompt just to slip past a filter. Python with PIL, numpy, cv2. Zoom: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <scale> <step>.
Write ONLY in ${W}/ (and review subfolders given to you). Never modify ${S}/fix14 or ${T}.`
const FIX_SCHEMA = { type: 'object', properties: { clothed: { type: 'string' }, bare: { type: 'string' }, compare: { type: 'array', items: { type: 'string' } },
  method: { type: 'string' }, remaining: { type: 'array', items: { type: 'string' } } }, required: ['clothed', 'bare', 'method', 'remaining'] }
const DEF = { type: 'object', properties: { verdict: { type: 'string' }, defects: { type: 'array', items: { type: 'object', properties: {
  file: { type: 'string' }, box: { type: 'array', items: { type: 'number' } }, what: { type: 'string' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] } },
  required: ['file', 'box', 'what', 'severity'] } } }, required: ['verdict', 'defects'] }
const LENSES = [
  ['onmodel', 'ON-MODEL: is it unmistakably the same girl as the originals and the other views (eyes, eye shape and star highlight, brows, nose, mouth, freckle band, face shape, ahoge, visor, hair, the lock over the image-left cheek)? Compare side by side with the OG close-ups.'],
  ['straight', 'STRAIGHT AHEAD: measure it. Draw the face centre line and horizontal guides: is the head upright (eye line horizontal within 1-2 degrees), not turned (nose and mouth on the centre line, both eye widths equal within ~5%, both cheek widths equal), eyes looking at the viewer (irises centred), neck centred over the collarbone notch? Compare with the back view (head centred) and the user markup.'],
  ['glitch', 'GLITCHES AND LINEWORK: hunt every smudge, seam, patch edge, doubled or broken stroke, blob, halo, colour bleed, mismatched hair strands at the composite boundary, jaw/chin/neck line problems, and any difference between the clothed and bare heads. Diff both new images against v14 outside the head region: report any pixel that changed there.'],
]
const review = (imgs, notes, round, ph) => parallel(LENSES.map(([k, txt]) => () => agent(`${CTX}
You are an independent, skeptical reviewer. Images: clothed ${imgs.clothed}, bare ${imgs.bare}; previous v14: ${S}/fix14/front/clothed_v14.png.
Artist notes: ${notes}. Your lens: ${txt} Scratch: ${W}/review_r${round}_${k}/. Report each defect with a tight box in that file's pixels.`,
  { label: `review${round}:${k}`, phase: ph, schema: DEF }))).then(rs => rs.map((r, i) => ({ lens: LENSES[i][0], ...(r || { verdict: '(none)', defects: [] }) })))
const fmt = rs => rs.map(r => `### ${r.lens}\n${r.verdict}\n` + (r.defects || []).map(d => `- [${d.severity}] ${String(d.file).split('/').pop()} ${JSON.stringify(d.box)}: ${d.what}`).join('\n')).join('\n\n')
phase('Fix')
const f1 = await agent(`${CTX}
You are the artist. Make the square-on head: generate candidates (several models and prompts, references: the OG face close-up, the
user's front, a crop of the current front head and shoulders), pick the best by measuring straightness and on-model likeness, then
composite it into BOTH front images with clean hair/neck/shoulder joins (feathered only where invisible; redraw strokes where needed),
matching scale, line weight and colours. Outputs: ${W}/clothed_v15face.png, ${W}/bare_v15face.png (1696x2528), compare images
(v14 vs new, whole figure and a head close-up), and ${W}/notes.md.`, { label: 'fix:front-face', phase: 'Fix', schema: FIX_SCHEMA })
const im1 = { clothed: (f1 && f1.clothed) || `${W}/clothed_v15face.png`, bare: (f1 && f1.bare) || `${W}/bare_v15face.png` }
phase('Review')
const r1 = await review(im1, JSON.stringify(f1), 1, 'Review')
phase('Fix2')
const f2 = await agent(`${CTX}
You are the artist, round 2. Your round-1 outputs: ${im1.clothed}, ${im1.bare}; notes ${W}/notes.md. Address EVERY review item below
(fix it, or say why not with evidence). Outputs: ${W}/clothed_v15face_r2.png, ${W}/bare_v15face_r2.png, compare images, notes.md updated.
Reviews:
${fmt(r1)}`, { label: 'fix2:front-face', phase: 'Fix2', schema: FIX_SCHEMA })
const im2 = { clothed: (f2 && f2.clothed) || `${W}/clothed_v15face_r2.png`, bare: (f2 && f2.bare) || `${W}/bare_v15face_r2.png` }
phase('Final')
const r2 = await review(im2, JSON.stringify(f2), 2, 'Final')
return { f1, r1: r1.map(r => ({ lens: r.lens, verdict: r.verdict, n: (r.defects || []).length })), f2, final: r2 }
