export const meta = {
  name: 'taylor-art-fix-13',
  description: 'Redraw and clean Taylor turnaround views (clothed + bare) against the original comic art, make skin and freckles natural, then review each view through three lenses',
  phases: [
    { title: 'Fix', detail: 'one artist agent per view owns its clothed and bare image' },
    { title: 'Review', detail: 'three independent reviewers per view: linework, on-model, natural human body' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'

const VIEWS = [
  { key: 'front', clothed: `${T}/front_v12.png`, bare: `${T}/bare_v12/front_bare.png`, size: '1696x2528',
    orient: 'Front view. Image-left is HER RIGHT side. The face lock crosses the image-left cheek, the JIM\'S DELIVERY logo is on the image-right chest, the band-aid is on the image-right knee (her left), the ahoge tip falls to image-right.',
    geom: 'Keep the pose, silhouette, size and position of front_v12 (overlay within about 3 px) unless a defect needs a change.' },
  { key: 'herleft', clothed: `${T}/herleft_v12.png`, bare: `${T}/bare_v12/herleft_bare.png`, size: '1664x2496',
    orient: 'Strict 90-degree profile facing IMAGE-LEFT, showing HER LEFT side. The band-aid is on the near knee (her left).',
    geom: 'This is the MASTER side view: keep its geometry (crown about y 97, soles about y 2399). Her-right is being scaled to match it, so do not rescale this one.' },
  { key: 'herright', clothed: `${T}/herright_v12.png`, bare: `${T}/bare_v12/herright_bare.png`, size: '1664x2496',
    orient: 'Strict 90-degree profile facing IMAGE-RIGHT, showing HER RIGHT side. It must mirror the her-left view (the master side view) in proportions, heights and leg shapes. The band-aid is on the FAR knee (her left).',
    geom: 'Height bug: this view is about 1.7% shorter than her-left (crown about y 119 vs 97, sole about y 2381 vs 2399). Fix it with ONE uniform scale about the sole contact point plus a shift so crown and soles match her-left (measure both yourself first), applied identically to the clothed and bare images. Then make sure leg widths, butt, shorts height on the hips, face placement and leg overlap mirror her-left (compare against a horizontally flipped her-left).' },
  { key: 'back', clothed: `${T}/back_v12.png`, bare: `${T}/bare_v12/back_bare.png`, size: '1664x2496',
    orient: 'Seen from directly behind. HER LEFT is image-left. The ahoge tip falls toward image-left.',
    geom: 'Keep the pose, silhouette, size and position of back_v12 (overlay within about 3 px) unless a defect needs a change.' },
]

const COMMON = `
## Who and what
Taylor is the user's OWN original adult comic character (a woman in her early twenties, a bike courier for Jim's Delivery, lean and fit). You are fixing her character turnaround: four views (front, her-left side, her-right side, back), each in a CLOTHED version and a BARE-SKIN version. The user asked for the bare version as an anatomically correct, non-sexual reference for building a 3D/2D model and rigging her, so the pose must stay consistent across views and between clothed and bare.

## Why you are here (the user's words)
"You've fragmentated. Look at her body. Alot is glitchy, smudged, etc. Look over it. I aint gonna tell you whats wrong. There is alot of small things that are incorrect aka problems (uneven and unsmooth things and some of it is just a few pixels while others involve bigger areas of issues). Always go back to the OG images for help."
Their newest message adds: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans, naturally it doesnt do that. Do your research and fix said discrepencies, not including what I said." So beyond the freckles, find and fix EVERYTHING that would not happen on a real human body (see "Natural human body" below).
Earlier they also said of the bare front: "Glitches, smudges, unsmooth lines". The bare images were made by pasting regions from several AI generations into the clothed drawing and repainting, so they read as a patchwork. The user can see the seams. Your job is a result that reads as ONE clean, professionally drawn comic illustration per image, faithful to the original comic art.

## Ground truth: the original comic art (the "OG images")
Folder: ${UP}
- Full pages: 9a2d88df-image.jpg (page 1), 33a7fbe2-image.jpg (page 2), f0e82b9e-image.png (page 3). 05b4bed0-image.png is another copy of page 1.
- The user's close-ups cut from those pages: 12798f63 (waist strip, pubic tuft, abs), e588cf40 / 47a9aab9 (from below), 7570699c, 3401617f / e7c77282 (side-back, butt), dbcb6747 / 54c7567f (buttocks from behind), eb06e4b5 / de98bf99 (rear, lower-back band), 682ff3a1 (face, aqua eye with star), c59e6b45 / 58a6821a (sitting), 6df88b20 (on the bike), e0ecdde0, 34f934ad (crotch close-up on the bike), 90a10867. Files are named <id>-image.png or .jpg.
- af7a4a11-image.png is the user's own partly corrected front (good for proportions and style).
- 049d8a50-image.jpg and b3e1c231-image.jpg are the user's markups of the v11 views with circles where they saw errors.
- NEVER open or use cb07da2d-image.png.
The written design spec, derived from those originals, is ${T}/taylor_spec.md (about 550 lines, with evidence coordinates). READ the sections relevant to your view before you start: tan bands (section 7 and 7a), butt crescents, hands/gloves, feet/flip-flops, hair, visor, band-aid, navel piercing.

## Standing decisions (do not change)
glowing aqua eyes with a white four-point star; NO fang; neutral closed mouth; band-aid on HER LEFT knee; strict 90-degree side profiles; no backpack; dry matte skin (no sweat); plain light-grey background; dark plum flip-flops (clothed); crisp, even pale tan bands hugging every clothing edge; a small pubic tuft of cream-blonde wisps continuing up under where the waistband sat (bare); pale buttock crescents under the high cheeky cut of the shorts, with freckles that follow the NATURAL rule in spec section 8 (not a band); navel piercing (silver ball above, red gem below); the comic style of the originals: tapered black brush outlines, cel shading, and the thin blue-grey rim band INSIDE the silhouette edge (one clean band, never a doubled outline or a halo outside the black line).
Bare version: no clothing and no accessories (no shirt, shorts, gloves, flip-flops, visor); the band-aid and navel piercing stay because they are on her skin. Tan lines show where clothing covered her: the crop top with short sleeves and its V-neck, the shorts (including the waist strip continuing under the tuft per spec 7a), the fingerless gloves (pale from wrist to knuckles, fingers tan), and the flip-flop Y-straps on the tops of the feet. Toes are tan all the way to the tips. The hair where the visor was is drawn as normal crisp hair, with no visor shadow band. Anatomy is that of a real adult woman drawn in this comic style: breasts with natural nipples and areolae placed consistently between views, a clean simple pelvis and vulva, natural butt and crease, five distinct fingers per hand, five distinct toes per foot.

## Natural human body (new, read spec sections 8 and 8b)
- FRECKLES. The current bare back has a hard-edged band of dots exactly where the shorts' hem used to be and none on the rest of the buttocks: a stencil, not skin. Real freckles are genetic and sun-driven, irregular, in clumps and gaps, mixed sizes, no hard boundary, and they do not follow clothing edges (a tan line changes the skin under them, not where they are). Her map (spec 8): face as now; ONE natural field over the whole of both buttocks, densest on the lower and outer curve and thinning gradually up and toward the cleft, fading out a short way onto the tan, stopping before the gluteal fold; a light sparse dusting on the tops and backs of the shoulders, between the shoulder blades and on the backs of the upper arms near the shoulder; none on the belly, chest, fronts of the arms, forearms, thighs, knees or shins.
  Recommended method, because generators draw freckles badly: first clean the old dots off (redraw that skin as plain shaded skin), then place the freckles procedurally in code. Paint a smooth density map over the body area, sample dots with blue-noise / Poisson-disc spacing plus clumping, vary size (about 1-3.5 px) and tone, render them as soft dots multiplied onto the skin, at full strength on pale skin and about 40-60% on tan skin. Use the SAME dot field for the clothed and the bare image of your view (the clothed version is the same field with the clothing on top), so the two match exactly. Keep the densities in spec 8 so all four views agree.
- COVERED SKIN KEEPS ITS FORM. In the bare image the untanned areas under the top and shorts must have the same shading, core shadows, highlights and anatomy as the tanned skin around them, just lighter and a little pinker (spec 8b colours). Right now they read as flat beige patches, like flesh-coloured underwear; that is wrong. Tan-line edges are crisp but natural (a 1-2 px soft step), following the clothed garment outline exactly.
- Palms and soles are naturally paler and pinker. Fingerless-glove tan: pale from wrist to just past the base knuckles, thumb pale to its first joint, fingers tan. Flip-flop tan: a Y-shaped pale strap mark from the big-toe gap to both sides of the foot; toes and the rest of the top of the foot tan; no sock look.
- Pubic hair: a small soft-edged tuft of fine cream-blonde wisps, growing down and in, sparse at the edges, never a block or rectangle with a hard outline.
- Anatomy a real body has: five fingers with natural joints and nails, five toes, knees and ankles (the inner ankle bone sits higher than the outer), natural breast shape and weight with nipples and areolae consistent between views, a natural navel, natural butt and gluteal folds, a natural vulva in the simple comic style, natural muscle and bone landmarks for a lean, fit woman.

## Tools
- Image editing via Venice (the session's network proxy injects the API key; never read, print, or store any key):
  python ${S}/gen5.py <outdir> <tag> <prompt.txt> <ref1.png,ref2.png,...> <model>:<n>
  Env: RATIO (e.g. 2:3, 1:1, 3:4, auto), RES (1K, 2K, 4K), MAXSIDE (longest side of the reference images sent, default 1536; use up to 3072 for detail). Output: <outdir>/<tag>__<model>__<k>.png, plus <outdir>/log.jsonl. Up to 12 calls run in parallel.
  Edit models: seedream-v5-5-edit (best so far, supports RES=4K), qwen-edit-uncensored, nano-banana-pro-edit, flux-3-image-edit (4K), gpt-image-2-edit, kling-v4-image-edit (2K/4K), qwen-image-3-pro-edit, seedream-v5-pro-edit. Try several when one fails. If a model refuses content, switch model; never reword a prompt just to slip past a content filter.
  Note: ${S}/gen.py holds an OUTDATED character description (it mentions a fang and the band-aid on the right knee). Ignore it; write your own prompts.
- Zoom helper: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <integer scale> <grid step>  (draws a coordinate grid; scale must be an integer).
- Python 3 with PIL, numpy and cv2 (ECC registration via cv2.findTransformECC, remap/warps, inpainting, morphology).
- Earlier scripts for reference (read only): ${S}/bare/ (the patchwork pipeline that made the bare set), ${S}/butt/ (side-view butt fixes), ${S}/v6gen/.

## How to work
1. Look first. Sweep BOTH of your images systematically in overlapping tiles at 2-4x zoom (whole figure: hair, face, neck, shoulders, chest, arms, hands, torso, hips, pelvis, butt, thighs, knees, calves, feet, the outline all the way round). Write every problem you see to a list, including tiny ones. Compare against the originals and the spec. Also read the findings file listed below; it is a starting point, not complete.
2. Fix with COHERENT drawing, not patches:
   - For the bare image, strongly prefer regenerating the whole bare view in one pass from your cleaned clothed image (several candidates, at RES=4K, try more than one model and include relevant original close-ups as extra references), then pick the best, register it to the clothed image with a global or smooth warp, and repair what remains. Do not rebuild it by pasting regions from different generations.
   - For local fixes, redraw the region coherently: crop with generous context, edit at high resolution, register back (ECC), and blend with a wide feather placed in a low-detail area, matching line weight, colours and shading so no seam is visible. Verify every fix at 3-4x zoom.
   - Geometry changes only through smooth warps; keep the clothed and bare images aligned with each other (outside the clothing they should overlay within a few px).
3. Before finishing, do a second full tile sweep of both final images at 3x, fix what you find, and repeat until clean. Make a side-by-side compare image (v12 vs v13) for each.
4. Write notes.md in your folder: what you changed, how, and anything you are unsure about.

## Rules
- Write ONLY inside your own folder (given below). Read anything else, but do not modify files outside your folder (especially not ${T}).
- Keep each image at its original canvas size.
- Take the time you need. Quality is what matters.
`

const FIX_SCHEMA = {
  type: 'object',
  properties: {
    view: { type: 'string' },
    clothed_v13: { type: 'string', description: 'absolute path of the final clothed image' },
    bare_v13: { type: 'string', description: 'absolute path of the final bare image' },
    compare_images: { type: 'array', items: { type: 'string' } },
    fixed: { type: 'array', items: { type: 'string' }, description: 'each problem fixed, one line each' },
    remaining: { type: 'array', items: { type: 'string' }, description: 'problems you saw but could not fully fix, with boxes' },
    method: { type: 'string', description: 'how the bare image was produced and how fixes were blended' },
  },
  required: ['view', 'clothed_v13', 'bare_v13', 'fixed', 'remaining', 'method'],
}

const DEFECTS = {
  type: 'object',
  properties: {
    verdict: { type: 'string', description: 'would the user accept these two images now? why or why not, 2-4 sentences' },
    defects: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string' },
          box: { type: 'array', items: { type: 'number' }, description: '[x0,y0,x1,y1] in that file\'s pixels' },
          what: { type: 'string' },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['file', 'box', 'what', 'severity'],
      },
    },
  },
  required: ['verdict', 'defects'],
}

const LENSES = [
  { key: 'realism', text: 'NATURAL HUMAN BODY. The user said: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans, naturally it doesnt do that. Do your research and fix said discrepencies." Read spec sections 8 and 8b. Check everything a real human body would not do: freckles in bands or stencils, with hard edges, following a hem or tan line, evenly spaced, or in the wrong places (they belong on the face, as one natural field over the whole buttocks, and as a light dusting on the shoulders and upper back; nowhere else); covered (untanned) skin that is a flat patch without the body\'s shading and form; tan lines that do not match the clothing in the clothed image; hands and feet (glove and flip-flop tan shapes, paler palms and soles, five fingers, five toes, joints, ankle bones); pubic hair shape; breast, nipple, navel, butt, gluteal fold and vulva anatomy; muscle and bone landmarks; left/right consistency; consistency between the clothed and the bare image of this view and with the other views. Explain for each defect why it is not natural.' },
  { key: 'linework', text: 'LINEWORK AND CLEANLINESS. Hunt for every glitch: smudges, blotches, ghost lines, doubled or broken outlines, halos outside the black line, jagged or stair-stepped edges, uneven or wobbly tan-band edges, stray marks and specks, visible seams or patch edges, colour bleed, leftover clothing pixels in the bare image, sudden line-weight changes, blurry areas that are softer than the rest of the art. Sweep the whole figure in overlapping tiles at 3-4x zoom; small problems of a few pixels count.' },
  { key: 'onmodel', text: 'ON-MODEL AND ANATOMY. Compare against the original comic art and the spec: proportions and landmarks, anatomy (hands with five distinct fingers, feet and toes, breasts and nipples, pelvis, butt and crease, knees), tan-line placement, shape and width (per spec sections 7/7a), the freckled butt crescents, the pubic tuft, hair, face, the standing decisions, and consistency between the clothed and bare image of this view (same pose and silhouette outside the clothing). For the side views, also compare with the other side view flipped (heights, leg widths, butt shape, shorts height).' },
]

phase('Fix')
const results = await pipeline(
  VIEWS,
  v => agent(
    `You are the artist agent for Taylor's ${v.key.toUpperCase()} view.\n\nYour inputs:\n- clothed: ${v.clothed}\n- bare: ${v.bare}\n- canvas ${v.size}\n- independent review findings on these exact images: ${S}/fix13/${v.key}/review12_findings.md\n\nOrientation: ${v.orient}\nGeometry: ${v.geom}\n\nYour folder (write only here): ${S}/fix13/${v.key}/\nFinal outputs: ${S}/fix13/${v.key}/clothed_v13.png and ${S}/fix13/${v.key}/bare_v13.png (same canvas size as the inputs), compare images, and notes.md.\n${COMMON}`,
    { label: `fix:${v.key}`, phase: 'Fix', schema: FIX_SCHEMA }),
  (fix, v) => parallel(LENSES.map(L => () => agent(
    `You are an independent reviewer of Taylor's ${v.key.toUpperCase()} view, after an artist reworked it. Be skeptical and thorough; the user has rejected earlier versions for glitches, smudges, unsmooth lines and a patchwork look, and said "Always go back to the OG images".\n\nImages to review:\n- clothed: ${fix ? fix.clothed_v13 : S + '/fix13/' + v.key + '/clothed_v13.png'}\n- bare: ${fix ? fix.bare_v13 : S + '/fix13/' + v.key + '/bare_v13.png'}\nPrevious versions for comparison (read only): ${v.clothed} and ${v.bare}\nOrientation: ${v.orient}\nOther views for cross-checks (v12): ${T}/front_v12.png, ${T}/herleft_v12.png, ${T}/herright_v12.png, ${T}/back_v12.png and ${T}/bare_v12/*.png\nThe artist's own notes: ${S}/fix13/${v.key}/notes.md\n\nYour lens: ${L.text}\n\nOriginal comic art (ground truth) is in ${UP} (pages 9a2d88df, 33a7fbe2, f0e82b9e; close-ups 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20, e0ecdde0, 34f934ad; the user's front af7a4a11). NEVER open cb07da2d. The spec is ${T}/taylor_spec.md. Taylor is the user's own adult original character and the bare image is a non-sexual anatomical reference the user requested for modelling.\n\nTools: python3 with PIL/numpy/cv2; zoom helper: python ${S}/v4/grid.py <src> <out> x0 y0 x1 y1 <int scale> <grid step>. Put scratch files in ${S}/review13/${v.key}_${L.key}/ and modify nothing else.\n\nReport every defect with a tight box in that file's own pixel coordinates, and give an honest verdict.`,
    { label: `review:${v.key}:${L.key}`, phase: 'Review', schema: DEFECTS })))
    .then(revs => ({ view: v.key, fix, reviews: revs.map((r, i) => ({ lens: LENSES[i].key, ...(r || {}) })) })),
)
return results
