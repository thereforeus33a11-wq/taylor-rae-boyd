export const meta = {
  name: 'outline-repair',
  description: 'Re-ink a clean, natural outline and clean smudges on all 8 turnaround images (DECISIONS section P)',
  phases: [
    { title: 'Census', detail: 'per view: every outline defect, smudge and unnatural shape, visual and measured' },
    { title: 'Tools', detail: 'silhouette, contour refit, re-ink renderer, local clean-up and quality gate' },
    { title: 'Paint', detail: 'per view: re-ink and clean bare and clothed' },
    { title: 'Review', detail: 'three lenses per view (smoothness, anatomy, fresh-eyes hunt), fix rounds until clean' },
    { title: 'Cross-view', detail: 'line weight consistency, sheets, summary' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = S + '/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const OUT = T + '/fix16/outline'

const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult comic character (21). This is her character turnaround
(front, back, her-left, her-right; each clothed and bare). The bare set is a non-sexual anatomical reference for rigging.
The user has given full permission for this work.

Read the rules first: ${T}/fix14/DECISIONS.md, especially D (linework), E (anatomy), M1c (quality, no generative
redraw), O (definition lines; another job is adding those) and the NEW section P (this job). P overrides earlier
sections where they differ.

The user's words: "You gotta also look at the outline of her body. I notice alot of errors, cuts, smudges and uneven
jagged lines or features. Doesnt seem natural."

Files:
- Base images (v14), the ONLY bases to edit:
  ${T}/fix14/front/{clothed,bare}_v14.png (1696x2528)
  ${T}/fix14/back/{clothed,bare}_v14.png (1664x2496)
  ${T}/fix14/herleft/{clothed,bare}_v14.png (1664x2496)
  ${T}/fix14/herright/{clothed,bare}_v14.png (1664x2496)
- Original comic pages and the user's images (the style truth for line quality and anatomy; read only):
  ${UP}/33a7fbe2-image.jpg (page 1), ${UP}/f0e82b9e-image.png (page 2), ${UP}/9a2d88df-image.jpg (page 3),
  ${UP}/af7a4a11-image.png (the user's own corrected front, full body: the best line reference),
  ${UP}/05b4bed0-image.png (a page with her from behind in shorts). NEVER open ${UP}/cb07da2d-image.png.
- Earlier versions for shape reference only: ${S}/drive_pkg/upload/02/ (v01 to v14a).
- Defect crops I already made: ${T}/fix16/look/outline/front_bare_left_2x.png, back_bare_right_2x.png,
  herleft_clothed_2x.png, front_clothed_2x.png. Examples seen there: wobbly ankles and wrists with notches and bumps;
  width jumps and cuts in the outline; jagged stair-stepped inner edge on the blue-grey rim band; in the profiles the
  rim band sits OUTSIDE the black line (a halo); blobby smudged toes; bulbous unnatural heels on the back view; lumpy
  hand and glove outlines; a purple-grey smear at the front hip tan line.
- Regions you must NOT change (other jobs own them):
  - the front head and neck: ${T}/fix16/front/measure/allowed_mask.png is the face job's area; stay out of it;
  - the front chest box (breasts, areolae, underbust fold, top of bust to 12 px below the fold) on front clothed and
    bare; use ${T}/fix16/chest/mask_v16chest.png if it exists, otherwise measure the box and write it down;
  - the profile heads (face and head above the neck on her-left and her-right; v15 rebuilds them).
  - The back view head and hair, and all hair below the heads elsewhere, ARE in scope.
  - Do not do the v15 global geometry items: height, proportions, landmark positions, the front arm asymmetry, shorts length.
- Work only under ${OUT}/ (create it). Do not modify anything outside it. Do not delete files you did not make.
  Explicit paths only, never glob rm. Do not commit anything to git.
- Python with PIL, numpy, scipy, scikit-image and OpenCV is available (pip install what is missing).
- Look at images with the Read tool at 2x-4x crops; whole-image views hide these defects.
`

const VIEWS = [
  { key: 'front', notes: 'Front. Check the silhouette, the arms over the torso, hands (palm-forward), the hair strands over the arms and torso, the thigh gap and crotch, knees, ankles, feet and toes (bare feet and flip-flops), and in clothed the crop top, shorts, gloves and their edges.' },
  { key: 'back', notes: 'Back. Check the silhouette, the hair mass and strand ends, the arms and the backs of the hands (thumbs outer side, E), the buttocks contour and cleft, the crotch closure, the backs of the knees, calves, ankles, and the heels and soles (currently bulbous and unnatural), and in clothed the shorts, crop top, gloves and flip-flops.' },
  { key: 'herleft', notes: 'Her-left profile. Check the front and back contours (belly, navel notch, mons, buttock, thigh, knee, calf, shin, ankle, foot), the near arm and hand or glove, the hair down the back, the rim band (currently a halo outside the line here), and the far leg rule in E. In clothed: shorts, crop top, glove, flip-flops.' },
  { key: 'herright', notes: 'Her-right profile. Same checks as her-left; match her-left in line weight and band, but work from this image (never a pixel mirror).' },
]

const CENSUS = {
  type: 'object',
  properties: {
    view: { type: 'string' },
    defects: { type: 'array', items: { type: 'object', properties: {
      image: { type: 'string', description: 'bare or clothed' },
      kind: { type: 'string', description: 'cut/gap, jaggies, wobble/bump/notch/kink, width jump, doubled line, blob, halo, band defect, smudge/speck/blotch, unnatural shape, other' },
      box: { type: 'string', description: 'x0,y0,x1,y1 in base pixels' },
      description: { type: 'string' },
      fix: { type: 'string' },
    }, required: ['image', 'kind', 'box', 'description', 'fix'] } },
    line_style: { type: 'string', description: 'measured: outline core colour, typical width on lit and shadow sides, band colour and width, band side' },
    sheets: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['view', 'defects', 'line_style', 'sheets', 'notes'],
}

const TOOL = {
  type: 'object',
  properties: {
    tools: { type: 'array', items: { type: 'string' }, description: 'absolute paths' },
    usage: { type: 'string', description: 'exact command lines and JSON formats' },
    metrics: { type: 'string', description: 'what the gate measures and the pass thresholds' },
    self_test: { type: 'string' },
  },
  required: ['tools', 'usage', 'metrics', 'self_test'],
}

const PAINT = {
  type: 'object',
  properties: {
    view: { type: 'string' },
    outputs: { type: 'array', items: { type: 'string' } },
    fixed: { type: 'array', items: { type: 'string' } },
    not_fixed: { type: 'array', items: { type: 'string' }, description: 'with the reason' },
    gate: { type: 'string', description: 'gate output for bare and clothed' },
    notes: { type: 'string' },
  },
  required: ['view', 'outputs', 'fixed', 'not_fixed', 'gate', 'notes'],
}

const VERDICT = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    defects: { type: 'array', items: { type: 'object', properties: {
      image: { type: 'string' }, box: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' },
      new_or_left: { type: 'string', description: 'introduced by the repair, or left from v14' },
    }, required: ['image', 'box', 'problem', 'fix', 'new_or_left'] } },
    sheets: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['pass', 'defects', 'sheets', 'summary'],
}

phase('Tools')
const toolP = agent(`${CTX}
YOUR TASK: build the shared outline tools the four view artists will use, in ${OUT}/tools/.

1. Measure the line style on all 8 bases and on the OG (af7a4a11 especially): outline core colour, width on lit and
   shadow sides, how it tapers at ends and junctions, the rim band colour, width and side. Write ${OUT}/tools/STYLE.md.
2. silhouette.py: the figure mask (background is a light grey gradient), the black outline mask, the rim band mask,
   the skin, hair and clothing masks, and internal contour lines. Handle the hair, fingers, toes and the thigh gap.
3. reink.py: re-ink a contour.
   - Input: the base, a contour selection (a region box or polygon, or a contour id from silhouette.py), options.
   - It extracts the outer edge of the existing black line, fits a smooth curve (smoothing spline or Bezier with
     curvature-aware smoothing; real corners kept where the artist marks them: between fingers and toes, the armpit,
     the crotch, where a strand ends), lets the artist nudge control points for shape fixes (P4), measures the original
     width profile and smooths it (a natural brush profile: heavier on the shadow side and under curves, tapered at ends
     and tuck-ins), then renders the new black line and the rim band INSIDE it at 4x supersampling, downsampled with a
     good filter.
   - It fills the pixels the old line covered but the new line does not: the background side from the local background
     gradient, the skin, clothing or hair side extended from the neighbouring original colours (inpaint from the
     inside, keeping the shading gradient; no blur halo).
   - Output: the composite, the change mask, and the curves JSON (so a fix round can edit and re-render).
4. clean.py: local smudge, speck and blotch removal in a box or mask, extending the surrounding original texture and
   shading (OpenCV inpaint or patch-based), never smearing freckles, tan lines, definition lines or features. It must
   leave real features intact.
5. gate.py, the quality gate on base vs result:
   - pixels outside the change mask are identical; protected masks are untouched;
   - outline continuity: no gaps along the silhouette;
   - smoothness: curvature jitter and width jitter along each contour, below thresholds you calibrate on the best
     clean OG lines (af7a4a11);
   - crispness: the edge width (10-90%) of the new line is no wider than the OG's crisp lines + 0.15 px, with no grey
     fringes or halos outside the line;
   - band: inside the line everywhere, with a smooth inner edge;
   - a 3x before/after crop sheet of every changed region;
   - PASS or FAIL with the numbers.
6. A defect detector, detect.py, that flags candidate jaggies, wobbles, gaps, width jumps, doubled lines, halos and
   colour blotches on any image as boxes plus an overlay, for the census and the reviewers.
7. Self-test on one front-bare ankle and one back heel, in ${OUT}/tools/selftest/. Look at 4x crops with Read and make
   sure the result is crisper and smoother than v14 and has no halo, blur or seam.
Return the paths and exact command lines.`, { label: 'tools', phase: 'Tools', schema: TOOL })

phase('Census')
const results = await pipeline(
  VIEWS,
  v => agent(`${CTX}
VIEW: ${v.key}. YOUR TASK: the outline and clean-up census for both images (bare and clothed) of this view. Do NOT edit.
${v.notes}
- Tile each image at 2x (overlapping tiles of about 260x340 base px) along the whole silhouette and every internal
  contour, plus the skin and clothing areas for smudges. Save the tiles in ${OUT}/${v.key}/census/ and look at EVERY tile
  with Read. Also compare each region with the OG at matching scale for natural shape.
- List every defect: cuts and gaps, jaggies, wobble, bumps, notches, kinks, width jumps, doubled lines, blobs at joins,
  halos, rim band problems (jagged, doubled, outside the line), smudges, specks, blotches, colour bleeds, and unnatural
  shapes (feet, toes, heels, ankles, wrists, hands, gloves, elbows, knees, crotch and thigh gap, hips, buttock contour).
- Give each a box in base pixels, a description and the fix.
- Measure the line style for this view.
Be exhaustive: the user saw "alot of errors". Expect dozens per image.`, { label: `census:${v.key}`, phase: 'Census', schema: CENSUS }),
  async (census, v) => {
    const tool = await toolP
    if (!tool) throw new Error('tools failed')
    const paintPrompt = (extra) => `${CTX}
VIEW: ${v.key}. YOUR TASK: repair the outline and clean both images (bare and clothed) of this view.
${v.notes}
The census (JSON): ${JSON.stringify(census)}
The shared tools: ${JSON.stringify(tool)}

Method:
- Re-ink the WHOLE silhouette and every internal contour with reink.py (outside the protected regions), not just the
  listed spots, so the line weight and band are consistent everywhere. Mark real corners. Apply the P4 shape fixes by
  nudging curves (small and local; keep landmark heights and proportions).
- Where skin shows in both images, the bare and clothed silhouettes must match exactly.
- Clean every listed smudge, speck and blotch with clean.py, keeping real features.
- Run gate.py on each image; it must PASS.
- Look at 2x-4x crops of every changed region next to v14 and the OG, and iterate until it is crisp, smooth and natural.
- Outputs: ${OUT}/${v.key}/{bare,clothed}_v16outline.png, {bare,clothed}_outline_change_mask.png,
  {bare,clothed}_silhouette_mask.png, {bare,clothed}_curves.json, and a sheet ${OUT}/${v.key}/sheet_${v.key}.png
  (v14 vs v16outline at 2x for the worst 12 regions).
${extra || ''}`
    let paint = await agent(paintPrompt(''), { label: `paint:${v.key}`, phase: 'Paint', schema: PAINT })
    let verdicts = []
    const lenses = [
      { k: 'smooth', p: 'LENS: line quality. Run gate.py and detect.py yourself. Look at 4x crops along the whole silhouette and internal contours. Fail on any cut, gap, jaggy, wobble, bump, notch, kink, width jump, doubled line, blob, halo, grey fringe or blur, or a rim band that is jagged, doubled or outside the line. Also fail if pixels outside the change mask differ from v14 or protected regions were touched.' },
      { k: 'anatomy', p: 'LENS: natural shapes. Compare feet, toes, heels, soles, ankles, wrists, hands and gloves, elbows, knees, crotch and thigh gap, hips, the buttock contour and the hair strand ends with the OG (af7a4a11, the pages, 05b4bed0) and real anatomy at matching scale. Fail on anything that does not look natural, and on any change to landmark heights or global proportions.' },
      { k: 'hunt', p: 'LENS: fresh eyes. Ignore the census; tile both images at 2x over the WHOLE figure (not only the outline) and hunt for any remaining or new defect: smudges, specks, blotches, seams, colour bleeds, fill patches next to moved lines that do not match the surrounding shading, stray marks, broken or doubled lines. List every one.' },
    ]
    for (let round = 0; round < 4; round++) {
      verdicts = (await parallel(lenses.map(l => () => agent(`${CTX}
VIEW: ${v.key}. YOUR TASK: review the outline repair. ${l.p}
The artist's report: ${JSON.stringify(paint)}
The tools: ${JSON.stringify(tool)}
Make your own crop sheets under ${OUT}/${v.key}/review_r${round}_${l.k}/ and look at them. Be strict and specific:
every defect needs the image, a pixel box, the problem, the fix, and whether it is new or left from v14.
Do not edit the images.`, { label: `review:${v.key}:${l.k}:r${round}`, phase: 'Review', schema: VERDICT })))).filter(Boolean)
      const defects = verdicts.flatMap(x => x.defects || [])
      if (verdicts.length === lenses.length && verdicts.every(x => x.pass)) break
      if (round === 3) break
      log(`${v.key}: review round ${round}: ${defects.length} defects, fixing`)
      paint = await agent(paintPrompt(`
THIS IS FIX ROUND ${round + 1}. Your previous report: ${JSON.stringify(paint)}
The reviewers found these defects; fix every one (edit the curves JSON and re-render from the v14 base, or clean),
then re-run the gate and re-look: ${JSON.stringify(defects)}`), { label: `fix:${v.key}:r${round + 1}`, phase: 'Paint', schema: PAINT })
    }
    return { view: v.key, census_n: census.defects.length, paint, verdicts }
  }
)

phase('Cross-view')
const done = results.filter(Boolean)
const cross = await agent(`${CTX}
YOUR TASK: the cross-view check and final sheets after all four views were repaired and reviewed.
Per-view results: ${JSON.stringify(done.map(r => ({ view: r.view, census_n: r.census_n, outputs: r.paint && r.paint.outputs, not_fixed: r.paint && r.paint.not_fixed, verdicts: r.verdicts.map(x => ({ pass: x.pass, n: x.defects.length, summary: x.summary })) })))}
1. Check the outline weight and the rim band are consistent across the four views and between clothed and bare
   (measure them). Fix small inconsistencies by editing that view's curves JSON and re-rendering, then re-run the gate.
2. Make the final sheets in ${OUT}/sheets/:
   - turnaround_bare_v16outline.png and turnaround_clothed_v16outline.png (4 views side by side, height 1200);
   - before_after_outline.png: v14 vs v16outline, 2x crops of the 16 most improved regions across all views;
   - feet_hands.png: v14 vs v16outline, all feet and hands at 2x.
3. Write ${OUT}/SUMMARY.md: what was fixed per view (counts by kind), what was not and why, gate results, and any
   defect the reviewers left open.
Return the summary text and the sheet paths.`, { label: 'cross-view', phase: 'Cross-view' })

return { results: done.map(r => ({ view: r.view, census_n: r.census_n, outputs: r.paint && r.paint.outputs, not_fixed: r.paint && r.paint.not_fixed, pass: r.verdicts.map(x => x.pass), open: r.verdicts.flatMap(x => x.defects) })), cross }
