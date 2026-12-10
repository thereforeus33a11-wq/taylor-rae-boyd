export const meta = {
  name: 'restore-definition-lines',
  description: 'Restore the lost body definition lines and the front vulva cleft on all 8 turnaround images',
  phases: [
    { title: 'Census', detail: 'per view: list every definition feature the OG and earlier versions had that v14 lost' },
    { title: 'Tools', detail: 'shared stroke and shade renderer, compositor and quality gate' },
    { title: 'Paint', detail: 'per view: draw the strokes and shading for bare and clothed' },
    { title: 'Review', detail: 'two lenses per view, then fix rounds' },
    { title: 'Cross-view', detail: 'height consistency, contact sheets, summary' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const T = S + '/taylor'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const OUT = T + '/fix16/defs'

const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult comic character (21). We are making a character turnaround
(front, back, her-left, her-right; each clothed and bare). The bare set is a non-sexual anatomical reference used for
rigging. The user has given full permission for this work.

Read the rules first: ${T}/fix14/DECISIONS.md, especially sections D (linework), E (anatomy), M1c (quality: no
generative redraw) and the NEW section O (this job). O overrides earlier sections where they differ.

Files:
- Base images (v14), the ONLY bases to edit:
  ${T}/fix14/front/{clothed,bare}_v14.png (1696x2528)
  ${T}/fix14/back/{clothed,bare}_v14.png (1664x2496)
  ${T}/fix14/herleft/{clothed,bare}_v14.png (1664x2496)
  ${T}/fix14/herright/{clothed,bare}_v14.png (1664x2496)
- Earlier versions (line references only, never copy their pixels): ${S}/drive_pkg/upload/02/
  v07, v08, v10, v11 (front_vN.png, back_vN.png), v12 (bare_front_bare.png, bare_back_bare.png,
  bare_herleft_bare.png, bare_herright_bare.png), v13 (front_bare_v13.png, back_bare_v13.png),
  v14a (front_bare_v14a.png, back_bare_v14a.png).
- Original comic pages and the user's images (the style truth; read only): ${UP}/33a7fbe2-image.jpg (page 1),
  ${UP}/f0e82b9e-image.png (page 2), ${UP}/9a2d88df-image.jpg (page 3), ${UP}/af7a4a11-image.png (the user's own
  corrected front, full body, very useful), ${UP}/05b4bed0-image.png (a page with her buttocks and back of the thighs in
  shorts), ${UP}/682ff3a1-image.png (face close-up). NEVER open ${UP}/cb07da2d-image.png.
- Comparison sheets already made: ${T}/fix16/look/bare_back_versions.png, bare_front_versions.png,
  full_v12_v14_fb.png, full_v12_v14_sides.png.
- Masks you must NOT paint inside:
  - the head and neck (another job is rebuilding the front face; on all views leave the head, hair and neck alone);
    for the front, ${T}/fix16/front/measure/allowed_mask.png is that job's area: stay out of it;
  - the front chest (another job): the breasts, areolae and underbust fold, from the top of the bust to 12 px below
    the underbust fold, on front clothed and bare. If ${T}/fix16/chest/mask_v16chest.png exists, use it; otherwise
    measure that box yourself and write it down.
  - Profiles and back: the chest is not reserved, but do not change bust shape there.
- Work only under ${OUT}/ (create it). Do not modify anything outside it. Do not delete files you did not make.
  Use explicit paths, never glob rm. Do not commit anything to git.
- Python with PIL, numpy, scipy, scikit-image and OpenCV is available (pip install what is missing).
- Look at images with the Read tool at crops and zooms that let you really see lines (2x-4x crops), not just whole images.
`

const VIEWS = [
  { key: 'front', dir: 'front', notes: `Front. Bare: restore the vulva (O2): a simple tapered centre cleft line from just below the tuft's lower tip down to the crotch, with the soft mons contour; size and placement as v14a and v13. Abdomen: ab centre line, ab separations, obliques, hip V (one continuous fold per side, E), the ribcage line under each breast BELOW the chest mask, flank rib or serratus hints if the OG shows them, collarbones and sternal notch if weak (outside the face job mask), knees (kneecap and surrounding lines), thigh muscle lines, shins, ankle bones, elbows and forearm lines as the OG shows. Clothed: the same lines wherever that skin shows (abdomen between crop hem and shorts, legs, arms).` },
  { key: 'back', dir: 'back', notes: `Back. Bare: the spine line, the lumbar curve and lower-back dimples, shoulder blades where the hair does not cover them, form shading and inner contour on each buttock, both gluteal folds (where buttock meets thigh; a clear tapered crease as in v12 and the OG page 05b4bed0), the buttock cleft as now, the small crotch closure (E), backs of the knees, calf and hamstring lines, Achilles and ankle bones, elbows. Clothed: legs below the shorts (gluteal fold region below the hem if visible, backs of the knees, calves), arms, any exposed back.` },
  { key: 'herleft', dir: 'herleft', notes: `Her-left profile (she faces image-left or as the file shows; check). Bare: the gluteal fold and the buttock's under-curve, the lumbar curve, the side abdomen lines (the oblique, the ab edge seen side-on), the ribcage edge under the bust, the hip line, the mons contour with the tuft (no cleft in profile, O2), the knee (kneecap side view and the back-of-knee crease), thigh and calf lines, the ankle bone, the shoulder blade edge if visible. Clothed: the same wherever skin shows. Keep the existing E rule about the far leg.` },
  { key: 'herright', dir: 'herright', notes: `Her-right profile. Same feature list as her-left (gluteal fold, buttock under-curve, lumbar curve, side abdomen lines, ribcage edge, hip, mons contour with tuft and no cleft, knee, thigh, calf, ankle, shoulder blade). It should mirror her-left's choices in placement and weight, but be drawn for this image (never a pixel mirror: lighting and freckles differ).` },
]

const FEATURES = {
  type: 'object',
  properties: {
    view: { type: 'string' },
    features: { type: 'array', items: { type: 'object', properties: {
      name: { type: 'string' },
      images: { type: 'string', description: 'bare, clothed or both' },
      status_in_v14: { type: 'string', description: 'missing, weak or ok' },
      evidence: { type: 'string', description: 'which OG page or version shows it, with crop coordinates' },
      where_on_v14: { type: 'string', description: 'approximate polyline or box in v14 pixel coordinates' },
      look: { type: 'string', description: 'line weight, length, taper, shading' },
    }, required: ['name', 'images', 'status_in_v14', 'evidence', 'where_on_v14', 'look'] } },
    ink_style: { type: 'string', description: 'measured v14 interior line colour, peak width, taper, from existing lines in this view' },
    sheets: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['view', 'features', 'ink_style', 'sheets', 'notes'],
}

const TOOL = {
  type: 'object',
  properties: {
    tool_path: { type: 'string' },
    usage: { type: 'string' },
    gate_path: { type: 'string' },
    gate_usage: { type: 'string' },
    measured_style: { type: 'string' },
    self_test: { type: 'string' },
  },
  required: ['tool_path', 'usage', 'gate_path', 'gate_usage', 'measured_style', 'self_test'],
}

const PAINT = {
  type: 'object',
  properties: {
    view: { type: 'string' },
    outputs: { type: 'array', items: { type: 'string' }, description: 'absolute paths: layers, masks, composites, strokes json, sheets' },
    features_done: { type: 'array', items: { type: 'string' } },
    features_skipped: { type: 'array', items: { type: 'string' }, description: 'with the reason' },
    gate: { type: 'string', description: 'the gate output for bare and clothed' },
    landmark_heights: { type: 'string', description: 'y of: knee centre, gluteal fold lowest point, navel, ribcage line, ankle bone, crotch, in this image' },
    notes: { type: 'string' },
  },
  required: ['view', 'outputs', 'features_done', 'features_skipped', 'gate', 'landmark_heights', 'notes'],
}

const VERDICT = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    defects: { type: 'array', items: { type: 'object', properties: {
      image: { type: 'string' }, where: { type: 'string' }, problem: { type: 'string' }, fix: { type: 'string' },
    }, required: ['image', 'where', 'problem', 'fix'] } },
    sheets: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['pass', 'defects', 'sheets', 'summary'],
}

phase('Tools')
const toolP = agent(`${CTX}
YOUR TASK: build the shared tools the four view artists will use. Put them in ${OUT}/tools/.

1. Measure v14's interior line style: on each of the 8 base images, find existing interior definition lines (the ab
   lines and navel on the front, the sacral V and buttock cleft on the back, the knee lines, the hip V, etc.). Measure the
   ink colour (RGB at the core), the peak width in px, the 10-90% edge width and how the ends taper. Also measure the
   existing soft form shading (the multiply colour and strength relative to the local skin, on both tan and pale skin).
   Write ${OUT}/tools/STYLE.md with the numbers per view.

2. defline.py, a stroke and shade renderer:
   - input: the base PNG, a strokes JSON, an optional protect mask (or several), an output prefix;
   - strokes JSON: a list of items. A line item has a polyline or cubic Bezier control points in base pixel coordinates,
     a width profile (start, peak, end width, or a list of widths along the line), a colour (default the measured ink),
     an opacity, and the blend mode ("ink" normal or multiply). A shade item has a polygon or a stroke with a large soft
     width, a multiply colour and strength, a feather radius, and an optional clip to the skin mask;
   - render at 4x supersampling with proper anti-aliasing, then downsample with a box or Lanczos filter, so lines are as
     crisp as v14's (gate: edge width no wider than v14's own interior lines + 0.15 px);
   - write: the RGBA definition layer (just the strokes and shade, transparent elsewhere), the change mask, and the
     composite = base with the layer applied;
   - every pixel outside the change mask must be byte-identical to the base;
   - pixels inside a protect mask are never changed (clip the layer there);
   - optional helper: a skin mask (body pixels that are skin, not hair, not clothing, not background, not the outline),
     so shading can be clipped to skin and lines do not cross the outline or hair.

3. trace_ref.py, a helper to trace lines from an earlier version onto the v14 canvas:
   - register an earlier version (for example v12 bare back) to v14 with landmark pairs the artist gives (or
     automatically from the silhouette), using a thin-plate spline or piecewise affine warp;
   - extract the dark interior line centrelines in a region (threshold, skeletonize) and output them as candidate
     polylines in v14 coordinates (JSON in the strokes format) plus an overlay image, for the artist to check and edit.
     These are only guides: the final strokes are rendered by defline.py, never pasted pixels.

4. gate.py, the quality gate: given base, composite, layer, protect masks:
   - prove that pixels outside the change mask are identical and that protect-mask pixels are unchanged;
   - measure the edge width of the new strokes against v14's existing interior lines (pass if no wider than + 0.15 px);
   - check the new ink colour against the measured v14 ink (within a small tolerance);
   - make a 3x crop sheet of base vs composite at every changed region;
   - print PASS or FAIL with the numbers.

5. Self-test on a dummy stroke on a copy of front bare_v14 in ${OUT}/tools/selftest/. Show the result is crisp at 4x
   zoom (look at it with Read).

Return the paths and exact command lines.`, { label: 'tools', phase: 'Tools', schema: TOOL })

phase('Census')
const results = await pipeline(
  VIEWS,
  v => agent(`${CTX}
VIEW: ${v.key}. YOUR TASK: the census. Find every body definition feature that the original comic pages (and the user's
images af7a4a11 and 05b4bed0) and the earlier versions (v07 to v14a) show, and that v14's ${v.key} images have lost or
weakened. Do NOT edit any image.
${v.notes}

Method:
- Make side-by-side crop sheets at matching scale: OG panels showing that body region, the earlier versions, and v14,
  for each region (upper back or chest, abdomen or lower back, hips and buttocks or groin, thighs, knees, shins and
  calves, ankles, arms). Save them in ${OUT}/${v.key}/census/ and look at each with Read at 2x-4x zoom.
- For the front bare: confirm where the vulva cleft was in v14a and v13, its length and weight, and where the tuft ends.
- For each feature: whether it is missing, weak or ok in v14; the evidence (which OG page or version shows it, with
  crop coordinates); where it belongs on the v14 canvas (approximate polyline or box in v14 pixel coordinates, for both
  bare and clothed where the skin shows); and how it should look (weight, length, taper, shading).
- Measure the v14 ink style in this view from its existing interior lines (colour, peak width, taper).
Be thorough: the user said "plus the rest", so list every lost feature, not just the ones named.`, { label: `census:${v.key}`, phase: 'Census', schema: FEATURES }),
  async (census, v) => {
    const tool = await toolP
    if (!tool) throw new Error('tools failed')
    const paintPrompt = (extra) => `${CTX}
VIEW: ${v.key}. YOUR TASK: paint the restored definition lines and form shading for this view, bare AND clothed.
${v.notes}

The census for this view (JSON): ${JSON.stringify(census)}

The shared tools (use them; do not paste pixels from other versions):
${JSON.stringify(tool)}

Method:
- Write the strokes as JSON (one file per image) under ${OUT}/${v.key}/, and render with defline.py from the v14 base.
  Use trace_ref.py to get guide polylines from the earlier versions where useful, then fit and edit them so they sit on
  v14's body (v14's pose and proportions win).
- Match v14's own ink (colour, peak width, taper) and v14's soft shading. Lines are tapered at both ends, never blunt,
  doubled, beaded or hooked. Definition lines are lighter than the outline (thinner, often broken, partial); follow
  the OG style in af7a4a11 and the pages.
- Clothed: the same strokes wherever that skin shows (clip to skin, never across clothing). Same line, same place.
- Respect the protect masks (head, neck, the front face job's allowed mask, the front chest box).
- Run gate.py on each image. It must PASS.
- Look at your result at 2x-4x crops next to the v14 base and the OG, and iterate until a reviewer could not say a
  feature is missing, misplaced, too heavy, too light or softer than v14.
- Outputs per image: ${OUT}/${v.key}/{bare,clothed}_defs_layer.png (RGBA), {bare,clothed}_defs_mask.png,
  {bare,clothed}_v16defs.png (the composite), {bare,clothed}_strokes.json, and a sheet ${OUT}/${v.key}/sheet_${v.key}.png
  (v14 vs v16defs crops of every changed region, at 2x).
- Report the landmark heights in this image (y of knee centre, gluteal fold lowest point, navel, ribcage line,
  ankle bone, crotch) so the cross-view check can compare.
${extra || ''}`
    let paint = await agent(paintPrompt(''), { label: `paint:${v.key}`, phase: 'Paint', schema: PAINT })
    let verdicts = []
    for (let round = 0; round < 3; round++) {
      const lenses = [
        { k: 'anatomy', p: `LENS: anatomy and fidelity to the originals. Compare every changed region and the whole figure with the OG pages and af7a4a11 / 05b4bed0 at matching scale, and with the census list. Fail the view if any listed feature is missing, misplaced, the wrong shape or length, too heavy or too light; if a line crosses clothing, hair or the outline; if clothed and bare disagree; or (front bare) if the vulva cleft is missing, too faint, exaggerated or not where v14a had it. Also check spec E (tuft ends just above the top of the cleft; hip V one continuous fold; back crotch closure).` },
        { k: 'quality', p: `LENS: pixel quality. Run gate.py yourself on bare and clothed. Fail if anything outside the change mask differs from v14, if protect masks were touched, if new lines are softer, greyer, wider-edged or blurrier than v14's own interior lines, or if they are blunt, doubled, beaded, hooked, stair-stepped, or have blobs at joins (section D). Look at 4x crops of every changed region.` },
      ]
      verdicts = (await parallel(lenses.map(l => () => agent(`${CTX}
VIEW: ${v.key}. YOUR TASK: review the restored definition lines. ${l.p}
The census: ${JSON.stringify(census)}
The artist's report: ${JSON.stringify(paint)}
The tools: ${JSON.stringify(tool)}
Make your own crop sheets under ${OUT}/${v.key}/review_r${round}_${l.k}/ and look at them. Be strict and specific:
every defect needs the image, where (pixel box), the problem and the fix. Do not edit the images.`, { label: `review:${v.key}:${l.k}:r${round}`, phase: 'Review', schema: VERDICT })))).filter(Boolean)
      const defects = verdicts.flatMap(x => x.defects || [])
      if (verdicts.length === 2 && verdicts.every(x => x.pass) ) break
      if (round === 2) break
      log(`${v.key}: round ${round} has ${defects.length} defects, fixing`)
      paint = await agent(paintPrompt(`
THIS IS FIX ROUND ${round + 1}. Your previous report: ${JSON.stringify(paint)}
The reviewers found these defects; fix every one (edit your strokes JSON and re-render from the v14 base), then re-run
the gate and re-look: ${JSON.stringify(defects)}`), { label: `fix:${v.key}:r${round + 1}`, phase: 'Paint', schema: PAINT })
    }
    return { view: v.key, census_count: census.features.length, paint, verdicts }
  }
)

phase('Cross-view')
const done = results.filter(Boolean)
const cross = await agent(`${CTX}
YOUR TASK: the cross-view check and the final sheets, after all four views were painted and reviewed.
The per-view results: ${JSON.stringify(done.map(r => ({ view: r.view, outputs: r.paint && r.paint.outputs, landmarks: r.paint && r.paint.landmark_heights, verdicts: r.verdicts.map(x => ({ pass: x.pass, n: x.defects.length, summary: x.summary })) })))}

1. Compare the landmark heights across views (scale the front's 2528 height to 2496 where needed). A feature at a given
   height in one view must sit at the same height in the others: knees, gluteal folds, navel, ribcage line, ankle
   bones, crotch. Measure them yourself on the composites, do not trust the reports. If a view is off by more than 8 px,
   fix it by editing that view's strokes JSON and re-rendering with defline.py from the v14 base, then re-run gate.py.
2. Check that her-left and her-right make the same choices (placement and weight), and that clothed matches bare.
3. Make the final sheets in ${OUT}/sheets/:
   - turnaround_bare_v16defs.png and turnaround_clothed_v16defs.png (the 4 composites side by side at height 1200);
   - before_after_bare.png: v14 vs v16defs for each view, crops of the torso and legs at 1x;
   - detail_regions.png: 2x crops of the buttocks and back, abdomen, front groin (vulva cleft and tuft), knees.
4. Write ${OUT}/SUMMARY.md: what was restored per view, what was skipped and why, gate results, any defect the reviewers
   left open, and the landmark table.
Return the summary text and the sheet paths.`, { label: 'cross-view', phase: 'Cross-view' })

return { results: done.map(r => ({ view: r.view, census: r.census_count, outputs: r.paint && r.paint.outputs, skipped: r.paint && r.paint.features_skipped, pass: r.verdicts.map(x => x.pass), open: r.verdicts.flatMap(x => x.defects) })), cross }
