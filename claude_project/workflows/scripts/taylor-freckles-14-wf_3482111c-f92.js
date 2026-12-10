export const meta = {
  name: 'taylor-freckles-14',
  description: 'Build, calibrate and check one shared natural-freckle tool for all of Taylor\'s turnaround views',
  phases: [
    { title: 'Build', detail: 'measure the comic close-ups, write the tool, make per-view density maps and demos' },
    { title: 'Check', detail: 'two independent checks: natural look against the originals, and the tool itself' },
    { title: 'Revise', detail: 'fix what the checks found and mark the tool ready' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const T = '/home/user/kyoko-agent/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const F = `${S}/fix14/freckles`

const CONTEXT = `
## Context
Taylor is the user's OWN original adult comic character (early twenties, bike courier). We are finishing her character
turnaround: four views (front, her-left side, her-right side, back), each as a CLOTHED image and a BARE-SKIN image (a
non-sexual anatomical reference the user asked for, for modelling and rigging). Current images (v13):
${S}/fix13/<view>/clothed_v13.png and bare_v13.png for view in front, herleft, herright, back (front 1696x2528, others 1664x2496).

The user's complaint that started this: "her freckles look off. They lay on her lower buttocks but not the rest of it?
Seems odd. On humans, naturally it doesnt do that. Do your research and fix said discrepencies."
The original comic (ground truth) shows a dense, sandy stipple of mixed-size dark freckles on the pale buttock crescents
right under the rear hem of her cheeky shorts, carrying a little onto the tan below. Close-ups: ${UP}/dbcb6747-image.png
and 54c7567f-image.png (buttocks from behind), 3401617f-image.png and e7c77282-image.png (side-back), eb06e4b5-image.png
and de98bf99-image.png (rear). Full pages: 9a2d88df-image.jpg, 33a7fbe2-image.jpg, f0e82b9e-image.png. Face freckles:
682ff3a1-image.png. NEVER open cb07da2d-image.png.

The rule is spec section 8 (revised for v14) in ${T}/taylor_spec.md, plus section B of ${S}/fix14/DECISIONS.md. Read both.
In short: one natural field per buttock, DENSE over the lower and outer curve (what the clothed crescent shows, so the
clothed crescent keeps the comic's dense stipple), thinning gradually and irregularly upward and toward the cleft to a
light sprinkle, carrying on faintly a short way onto the tan, stopping before the gluteal fold; a light irregular dusting
on the shoulder tops and upper back that carries on across the sleeve tan line onto the upper arm; the same dot field in
the clothed and the bare image (clothing simply hides part of it); nothing on the belly, chest, forearms, thighs or shins.

What went wrong in v13 (each view's artist wrote their own renderer), from the independent reviews in
${S}/fix14/<view>/review13_findings.md:
- the clothed crescents lost the dense stipple (about 20-30 visible dots per cheek against hundreds in v12 and the comic);
- the bare fields read as sparse pepper or dust specks: dots of 1-2 px, too faint, often hard square pixel blocks;
- dots were spaced evenly (a minimum-spacing rule with no clumps);
- shoulder dots formed a single-file arc at a fixed distance inside the body outline, which reads as a dotted guide line;
- some fields had a clump of the darkest dots pressed against an outline, or a row of dots along a tan line;
- dots landed on a hem ink line, on a fold line, on the cleft line, or as lone outliers far from the field;
- the density gradient followed the tan line so closely that it still read as a band.
`

const BUILD = `You build ONE shared, calibrated freckle tool that four artist agents will use on Taylor's four views, so the
freckles look natural and agree across views.
${CONTEXT}
## Deliverables (write ONLY inside ${F}/)
1. calibration.md and calibration.json: measure the comic close-ups and convert to turnaround scale.
   - Find the scale factor between each close-up and the v13 turnaround images using body landmarks (for example the
     width of one buttock, or the crescent's height against the cuff height); show your numbers.
   - Measure, at turnaround scale: dot diameter distribution (median, 90th percentile, max), dot core colours on pale
     skin and on tan skin (RGB), visible dots per 50x50 px in the densest part of the crescent and how fast density falls
     off, clumping (for example the Clark-Evans ratio, the share of touching pairs), and tone variation.
   - The face freckles of ${S}/fix13/front/clothed_v13.png (cheeks) are the colour reference for "her" freckles; body dots
     should be the same family (warm dark grey-brown / reddish-brown, never orange, never black or grey).
   - Note: dots smaller than about 1.2 px vanish at 1x, so the turnaround version has fewer, slightly larger dots than a
     straight downscale, tuned so the area READS as equally dense at normal viewing size. Decide this by looking:
     downscale an original close-up to turnaround scale and compare it side by side with your render at 1x and 3x.
2. freckles14.py, a Python 3 library and CLI (numpy, PIL, cv2 only), deterministic given a seed, with a clear API, at least:
   - erase_dots(img, region_mask) -> (clean_img, removed_mask): remove existing small dark dots (old freckles, specks)
     inside a region by inpainting from the surrounding skin so the shading underneath is kept, with no smudge left.
   - density_field(...): build a smooth density map (expected visible dots per 50x50 px at every pixel) from simple
     anatomical inputs an artist can give: a region mask (where freckles may exist), a dense zone (for example a polyline or
     mask for the lower-outer buttock curve), the falloff distance, a floor value, an optional gluteal-fold line to stop
     before, and low-frequency noise so the falloff is irregular and its iso-lines do NOT run parallel to the tan line or hem.
   - sample_dots(density, seed, ...): a clumped point process (clusters plus loose dots, gaps, some touching pairs) with
     calibrated sizes and tones, never an even grid.
   - render(img, dots, visible_mask, tan_mask, ...): soft anti-aliased dots (supersampled; round-to-irregular, never square
     pixel blocks), multiplied onto the skin, full strength on pale skin and about 40-60% on tan, drawn only where
     visible_mask is true (skin, not clothing, not ink lines; keep dots a couple of px clear of ink lines and the cleft).
   - stats(dots, masks...): count, per-50x50 density in given regions (for example the clothed crescent and the upper
     buttock), nearest-neighbour distances, Clark-Evans ratio, the share of dots within a few px of an outline or line, and a
     stencil check (how strongly density follows distance to a given line, for example the tan line).
   - a CLI wrapper for the common case, and a function that applies one field to a clothed and a bare image together so
     they match exactly where skin shows in both.
3. Per-view density maps for the v13 geometry, so the four artists start from consistent fields:
   ${F}/maps/<view>_<area>.png (16-bit, plus .npy) with the region definitions in ${F}/maps/<view>.json and a fixed seed per
   view and area. Areas: front (shoulders and upper arms; buttocks are not visible from the front), herleft and herright
   (the visible buttock and the shoulder/upper arm), back (both buttocks and the shoulders/upper back). In the back view her
   left buttock is image-left. The her-left profile shows her left buttock and the her-right profile her right one, so their
   overall density pattern should match the matching cheek in the back view (dots differ; it is a different projection).
   Use distinct seeds for different cheeks; real freckles are not mirror-symmetric.
4. Demos in ${F}/demo/: for each view, apply the tool to the v13 clothed and bare images (erase the v13 body freckles first,
   keep the face), and save full images plus crops at 1x, 2x and 3x of the buttocks and shoulders, each next to an original
   close-up crop scaled to the same size. Also save stats for each demo.
5. README.md: what the tool does, the calibration targets, the API with a short example per view, how to adapt the maps if
   an artist changes geometry, and the acceptance checks (stats thresholds) an artist should run.

## How to work
Look at the originals and at your renders yourself (open the images); numbers alone are not enough. Iterate until your
demos read as natural freckles at 1x and match the comic's character at 3x. Do not create a file named READY (a later step
does that after independent checks).
Return a short summary: the calibration numbers, the API, and where the demos are.`

const CHECKS = [
  { key: 'look', text: `NATURAL LOOK AND FIDELITY TO THE ORIGINALS. Open the demos in ${F}/demo/ at 1x, 2x and 3x and the
original close-ups. Judge as a demanding artist and as someone who knows real skin: Do the clothed crescents read as the same
dense, sandy, mixed-size stipple as the comic? In the bare images, does each buttock read as ONE natural field (dense
lower-outer curve, gradual irregular thinning upward, no band, no edge parallel to the tan line, nothing that looks like
dust, pepper, dirt or a stencil)? Is the shoulder dusting irregular and believable, with no row or arc along an outline? Are
dots soft (not square), the right colour family (her face freckles), the right size at 1x? Are the four views consistent
(matching cheeks agree between the back view and each profile)? Any dots on ink lines, folds, the cleft, or lone outliers?
Measure where useful (python3 with PIL, numpy, cv2). Put scratch files in ${F}/check_look/.` },
  { key: 'tool', text: `THE TOOL ITSELF. Read freckles14.py, calibration.md/json and README.md, then run it yourself on fresh
crops of the v13 images (copies inside ${F}/check_tool/). Check: determinism with a seed; the clothed and bare outputs carry
the same dots exactly where skin shows in both; anti-aliasing (no square blocks, no hard 1-px dashes); erase_dots really
removes old dots without leaving smudges, blur patches or flattened shading (inspect at 4x); dots never land on ink lines,
hems or the cleft; density_field produces irregular falloff (not iso-lines parallel to the anchor); stats are computed
correctly (verify one number by hand); the calibration measurements are sound (re-measure one close-up yourself); the API and
README are clear enough that an artist agent can apply it to an edited image with slightly different geometry. Put scratch
files in ${F}/check_tool/.` },
]

const ISSUES = {
  type: 'object',
  properties: {
    verdict: { type: 'string' },
    issues: { type: 'array', items: { type: 'object', properties: {
      where: { type: 'string', description: 'file and box or function' },
      what: { type: 'string' },
      severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      fix: { type: 'string', description: 'concrete suggestion' },
    }, required: ['where', 'what', 'severity'] } },
  },
  required: ['verdict', 'issues'],
}

phase('Build')
const built = await agent(BUILD, { label: 'build:freckle-tool', phase: 'Build' })

phase('Check')
const checks = await parallel(CHECKS.map(c => () => agent(
  `You independently check a shared freckle tool built for Taylor's turnaround art. Be skeptical: the user has rejected
earlier freckles as unnatural, and v13's freckles were rejected by reviewers.
${CONTEXT}
The builder's summary: ${String(built).slice(0, 4000)}
Tool folder: ${F} (read anything; write only in your scratch folder named below).

Your lens: ${c.text}

Report every issue with a concrete fix, and an honest verdict.`,
  { label: `check:${c.key}`, phase: 'Check', schema: ISSUES })))

phase('Revise')
const revised = await agent(
  `You are finishing the shared freckle tool in ${F} for Taylor's turnaround art. The builder's work is there (freckles14.py,
calibration, maps, demos, README). Two independent checkers reviewed it:

${checks.map((r, i) => `### Check: ${CHECKS[i].key}\n${r ? JSON.stringify(r, null, 1) : '(no result)'}`).join('\n\n')}
${CONTEXT}
Fix every high and medium issue and the quick low ones (verify each claim yourself first; a checker can be wrong, and if so
say why in the README's change log). Re-render the demos and stats, look at them at 1x and 3x yourself next to the
originals, and update README.md (with a short change log). When the tool and demos are good, write ${F}/READY containing a
one-paragraph summary of how to use the tool. Write only inside ${F}.
Return the final summary: calibration targets, API, maps, and anything an artist must know.`,
  { label: 'revise:freckle-tool', phase: 'Revise' })

return { built, checks, revised }
