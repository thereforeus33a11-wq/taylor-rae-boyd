export const meta = {
  name: 'taylor-front-judge',
  description: 'Four independent lens judges check the rebuilt Taylor front view against the original comic art and the v5 spec, then one critic merges and verifies the defects',
  phases: [
    { title: 'Judge', detail: 'proportions/build, tan+freckles, face+style, outfit' },
    { title: 'Verify', detail: 'one critic re-checks every reported defect and ranks fixes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const FRONT = `${S}/v5/FRONT_v5.png`

const BASE = `
You are checking a character turnaround FRONT view of "Taylor", an adult woman in her early twenties (a bicycle courier) from the user's own comic. Judge only how faithfully she is drawn.
CANDIDATE FRONT (1696x2528): ${FRONT}
The user's own partly-correct front image (its proportions, body build, shading and art style were approved as the base; its tan lines, freckles, sweat, backpack, face expression and bare feet were NOT): ${U}/af7a4a11-image.png (1664x2496; the candidate is the same figure at about 1.013x scale with a ~10 px downward shift).
ORIGINAL COMIC ART (ground truth): ${U}/9a2d88df-image.jpg (page 1, 2459x4322), ${U}/33a7fbe2-image.jpg (page 2), ${U}/f0e82b9e-image.png (page 3). User close-ups cut from them: ${U}/12798f63-image.png (belly, waistband, tuft), ${U}/e588cf40-image.png (waist from below), ${U}/7570699c-image.png (waist strip and face), ${U}/3401617f-image.png (hip), ${U}/682ff3a1-image.png (face close-up), ${U}/90a10867-image.png (eye), ${U}/c59e6b45-image.png (sitting), ${U}/6df88b20-image.png (on the bike, front), ${U}/e0ecdde0-image.png (flip-flops). Do NOT open cb07da2d.
WRITTEN SPEC (derived from the originals by careful measurement): /home/user/kyoko-agent/taylor/taylor_spec.md. Its "User decisions still in force" list wins over the originals: glowing aqua eyes with white sclera and a white four-point star, band-aid on HER LEFT knee (image-right in a front view), no backpack, dry skin with no sweat, neutral standing pose, calm face with mouth closed and the small fang, plain light-grey background, dark plum flip-flops.
The user rejected the previous attempt for: shortened height and legs, wrong tan lines, wrong freckles, loss of the art style, and a figure that was too thick (she is lean and fit). They also said an earlier fix erased her pubic tuft to make the waistband tan line continuous, which was wrong.
How to look: Read images with the Read tool. To zoom, write short Python (PIL/numpy) scripts that crop, upscale 2-4x (optionally with a coordinate grid) and save into ${S}/v5/judge/<your-lens>/, then Read them. Measure with code where you can (pixel colours, positions, widths). Compare matching regions of the candidate, the user image and the originals side by side. Do not edit the candidate or any other file outside your folder.
Report only real, visible defects. For each, give the exact region in CANDIDATE pixel coordinates, what is wrong, what the originals show (with file and coordinates), severity (critical = clearly breaks her design or the user's complaints; major = noticeable deviation; minor = small polish), and a precise local fix (what to paint where, with colours) that could be done by editing pixels in code. Also list what is correct and must be kept.
`

const LENSES = [
  { key: 'build', text: 'YOUR LENS: proportions and build. Height in head-heights, leg length, segment ratios, widths (shoulders, waist, hips, thighs, knees, calves, ankles), lean athletic build, muscle definition (abs, obliques, thigh and calf shading), pose (square-on, level head, arms slightly out, feet under hips, flat feet in flip-flops), hand and foot size, hair length (spec: tips at about navel or waist level).' },
  { key: 'tan', text: 'YOUR LENS: tan lines, freckles and skin. The pale band at the waistband (hip wedges, behaviour at the tuft on each side), the tuft itself (shape, size, colour, strands, must stay), the thighs under the leg openings (spec: no band across the front thighs, only a thin inner sliver and perhaps a small outer-hip sliver), the underbust strip under the crop-top hem, the pale bands under the red sleeve trims, face freckles (colour, size, clustering), absence of body freckles on the front, skin colours (midtone, shadow, highlights), rim light colour, any sweat or gloss left.' },
  { key: 'face', text: 'YOUR LENS: head, face and art style. Face shape and proportions, eye shape and wing, iris rendering (flat aqua, dark-teal top band, crisp white four-point star, white sclera), brows, nose (no nostrils), mouth (one thin line) and fang (her left = image-right end, tiny), blush, freckles, black V shadow under the chin, the face lock across the image-left cheek, bangs, ahoge (thin open hook, tip toward image-right), visor (two-tier, seam, maroon shadow-side end, short), hair colours and rendering, linework weight and colour, cel shading style. Does the face read as the same artist and the same girl as the originals?' },
  { key: 'outfit', text: 'YOUR LENS: outfit and accessories. Crop top (fit, white, cool-grey shadows, red V collar, one red band per sleeve, red hem band crossing mid-bust, lower bust curve bare, logo text JIM\'S over DELIVERY on her left chest, legible, placement), no sweat-bead circles, gloves (fingerless, red lit planes and maroon shaded planes on BOTH, wide folded cuff), navel piercing (ball above, oval red gem in bezel), shorts (slate/periwinkle denim colour, extremely low rise, waistband dip, button, fly, belt loops, pockets, rolled pale whitish-blue cuffs with angled inner ends), band-aid (her left knee, shape, angle, colour), flip-flops (dark plum, strap, sole), no backpack or straps.' },
]

const DEFECTS = {
  type: 'object',
  properties: {
    defects: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          region: { type: 'string', description: 'candidate pixel box x0,y0,x1,y1 and body part' },
          problem: { type: 'string' },
          originals_show: { type: 'string' },
          severity: { type: 'string', enum: ['critical', 'major', 'minor'] },
          fix: { type: 'string', description: 'precise local pixel edit' },
        },
        required: ['region', 'problem', 'originals_show', 'severity', 'fix'],
      },
    },
    correct_keep: { type: 'array', items: { type: 'string' } },
    overall_score: { type: 'integer', minimum: 0, maximum: 100, description: '100 = indistinguishable from the original artist drawing Taylor in this pose' },
  },
  required: ['defects', 'correct_keep', 'overall_score'],
}

phase('Judge')
const reports = await parallel(LENSES.map(l => () =>
  agent(BASE + '\n' + l.text, { label: `judge:${l.key}`, phase: 'Judge', schema: DEFECTS })
    .then(r => r ? { lens: l.key, ...r } : null)))
const got = reports.filter(Boolean)
log(got.map(r => `${r.lens}: score ${r.overall_score}, ${r.defects.length} defects (${r.defects.filter(d => d.severity !== 'minor').length} critical/major)`).join(' | '))

phase('Verify')
const VERIFIED = {
  type: 'object',
  properties: {
    confirmed: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          lens: { type: 'string' },
          region: { type: 'string' },
          problem: { type: 'string' },
          severity: { type: 'string', enum: ['critical', 'major', 'minor'] },
          fix: { type: 'string' },
          verdict_reason: { type: 'string' },
        },
        required: ['lens', 'region', 'problem', 'severity', 'fix', 'verdict_reason'],
      },
    },
    rejected: { type: 'array', items: { type: 'object', properties: { problem: { type: 'string' }, reason: { type: 'string' } }, required: ['problem', 'reason'] } },
    fix_order: { type: 'array', items: { type: 'string' } },
  },
  required: ['confirmed', 'rejected', 'fix_order'],
}
const verified = await agent(BASE + `
YOUR ROLE: skeptical verifier. Four lens judges reported the defects below. Re-check EVERY one yourself by zooming into the candidate and the cited originals. Reject anything that is not actually visible, is a matter of taste not supported by the originals, contradicts the user decisions, or would be invisible at normal viewing size. Merge duplicates. Keep the severity honest. Then give a fix order (most important first) of the confirmed defects.
REPORTS:
${JSON.stringify(got, null, 1)}`, { label: 'verify', phase: 'Verify', schema: VERIFIED })

return { reports: got, verified }
