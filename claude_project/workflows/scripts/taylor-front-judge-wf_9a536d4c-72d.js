export const meta = {
  name: 'taylor-front-judge',
  description: 'Judge Taylor front-view candidates item by item against the originals and spec; head-to-head the top two',
  phases: [
    { title: 'Judge', detail: 'one strict judge per candidate, 25-item checklist with zooms' },
    { title: 'Head-to-head', detail: 'compare the two best on likeness and fixability' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const CANDS = args.candidates

const CONTEXT = `
You are judging AI-generated FRONT-view model-sheet images of "Taylor", an adult woman in her early twenties from the user's own comic, against the ORIGINAL art. Ignore the comic's story; judge only her appearance.

Ground truth, in order of authority:
1. The original comic pages: ${U}/9a2d88df-image.jpg (page 1; top-right panel x1430-2459,y100-1630 = her standing front view, BEFORE the parasite, blue eyes), ${U}/f0e82b9e-image.png (page 2; bottom panel = sitting facing the viewer; bottom-right x1500-2459,y3300-4322 = glowing eye close-up), ${U}/33a7fbe2-image.jpg (page 3, low-res).
2. Upscaled close-ups: ${U}/6df88b20-image.png (on the bike, front, glowing eyes, tan bands and tuft), ${U}/682ff3a1-image.png (face close-up, glowing eyes, visor), ${U}/12798f63-image.png (abs, gloves, piercing, waistband tan band), ${U}/e0ecdde0-image.png (flip-flops).
3. The written spec: /home/user/kyoko-agent/taylor/taylor_spec.md. Read it fully, INCLUDING the "Your choices" section at the end, which overrides the rest: glowing eyes with whites, band-aid on HER LEFT knee, NO backpack or straps, DRY skin with no sweat, neutral pose, calm face, plain light-grey background.

In a front view, image-left is HER RIGHT. So the logo should be at image-right, the thick face lock across the image-left cheek, the fang at the image-right corner of the mouth, the ahoge flopping toward image-right, and the band-aid on the image-RIGHT knee.

How to look: Read images with the Read tool. To zoom, write a short Python (PIL) script that crops a region, upscales it 2-3x with LANCZOS and saves it into ${S}/judge/<your-label>/, then Read it. ZOOM on the face, the eyes, the mouth, the visor, the logo, the waistband area, the knees, the hands and the feet before scoring them. Never guess a small detail from a thumbnail. Do not generate or edit images and do not change any other file.

Score each checklist item pass / partial / fail with a short concrete note. Also mark whether a failure could be fixed by a small local image edit (e.g. move a band-aid, recolour a band) or not (e.g. wrong face, wrong proportions, wrong art style).
CHECKLIST:
1 eyes: almond shape, white sclera visible, round glowing aqua iris with no pupil, white 4-point star, forked wing liner, short lower lash line
2 brows: medium-thick black, tapered, with a separate outer dash
3 facial freckles: dense dark-brown band across both cheeks and the nose bridge; soft blush
4 fang: exactly one small white upper fang at the image-right corner of the mouth
5 face lock: thick lock from mid-forehead diagonally across the image-left cheek to the jaw
6 ahoge: one thin strand from the crown flopping toward image-right
7 visor: two-tier red strip with one seam, maroon bevelled ends, SHORT brim, worn at the hairline pushed back, crown hair visible; not a cap
8 hair: pale butter blonde, straight, waist-length broad ribbon locks, pointed bangs
9 face: narrow, pointed V chin, small nose, black V shadow under the jaw; calm neutral expression
10 shirt: white cropped ringer tee, red V collar, ONE red band per short sleeve, red hem band across mid-bust so the lower curve of the bust shows
11 logo: red hand-lettered "JIM'S" over smaller "DELIVERY", at image-right on her chest, modest size, correctly spelled
12 gloves: red fingerless, same-red folded wrist cuffs, both identical
13 shorts: slate-blue denim, very low rise below the hip bones, closed silver button, belt loops, pale folded cuffs wider at the outer thighs
14 pubic tuft: small, wispy, pale blonde, centred just above the button, tan skin between the strands; not bushy, not dark, not a cartoon flame or blob
15 waistband tan band: a continuous crisp pale band directly above the waistband, rising over the hips
16 leg tan bands: pale bands directly under the leg openings, NOT stripes further down the thigh
17 sleeve and underbust tan bands: a pale band below each red sleeve band, a thin pale strip under the shirt hem
18 no stray freckles on shoulders, arms, belly or front thighs
19 navel piercing: small silver ball above the navel, red gem set in the navel
20 band-aid: exactly ONE, greyish beige, diagonal, on the image-RIGHT knee
21 flip-flops: dark plum, narrow thong straps, bare toes
22 body: slim athletic adult, small bust, very narrow waist, clearly flared hips, full thighs nearly touching (not overly wide), adult proportions
23 sheet rules: single front view only, full body head to toe, neutral A-pose, no backpack or straps, dry skin with no sweat or drops, plain light-grey background
24 art style: matches the originals' Western-influenced anime comic look (bold variable-weight black outlines, cel shading, face drawing)
25 drawing quality: hands with 5 fingers, feet, symmetry, no artifacts or melted details
`

const ITEM = {
  type: 'object',
  properties: {
    n: { type: 'integer' },
    result: { type: 'string', enum: ['pass', 'partial', 'fail'] },
    note: { type: 'string' },
    fixable_by_local_edit: { type: 'boolean' },
  },
  required: ['n', 'result', 'note', 'fixable_by_local_edit'],
}
const JUDGE = {
  type: 'object',
  properties: {
    items: { type: 'array', items: ITEM, minItems: 25, maxItems: 25 },
    likeness: { type: 'integer', minimum: 1, maximum: 10, description: 'would the artist recognise her as their Taylor? 10 = indistinguishable from their drawing' },
    biggest_problems: { type: 'array', items: { type: 'string' } },
    edit_plan: { type: 'array', items: { type: 'string' }, description: 'ordered local edits that would fix the fixable failures, each a precise instruction naming image-left/right' },
  },
  required: ['items', 'likeness', 'biggest_problems', 'edit_plan'],
}

phase('Judge')
const judged = await pipeline(CANDS, c =>
  agent(CONTEXT + `\nCANDIDATE TO JUDGE: ${S}/${c}\nYour zoom folder label: ${c.replace(/[^a-zA-Z0-9_.-]/g, '_')}`,
    { label: `judge:${c.split('/').pop()}`, phase: 'Judge', schema: JUDGE })
    .then(j => {
      if (!j) return null
      const pts = j.items.reduce((s, it) => s + (it.result === 'pass' ? 2 : it.result === 'partial' ? 1 : 0), 0)
      const hard = j.items.filter(it => it.result === 'fail' && !it.fixable_by_local_edit).length
      return { candidate: c, points: pts, hard_fails: hard, score: pts + 3 * j.likeness - 4 * hard, ...j }
    }))
const ok = judged.filter(Boolean).sort((a, b) => b.score - a.score)
log(ok.map(j => `${j.candidate.split('/').pop()}: score ${j.score} (pts ${j.points}/50, likeness ${j.likeness}, hard fails ${j.hard_fails})`).join(' | '))
if (ok.length < 2) return { ranking: ok }

phase('Head-to-head')
const [a, b] = ok
const H2H = {
  type: 'object',
  properties: {
    winner: { type: 'string', description: 'file path of the better base image' },
    why: { type: 'string' },
    edit_plan: { type: 'array', items: { type: 'string' }, description: 'precise ordered local edits for the winner, naming image-left/right, each small enough for an image editor to do without redrawing her' },
    risks: { type: 'array', items: { type: 'string' } },
  },
  required: ['winner', 'why', 'edit_plan', 'risks'],
}
const h2h = await agent(CONTEXT + `
YOUR ROLE: HEAD-TO-HEAD. Two candidates scored highest:
A: ${S}/${a.candidate}   (judge notes: ${JSON.stringify({ likeness: a.likeness, biggest_problems: a.biggest_problems, fails: a.items.filter(i => i.result !== 'pass') })})
B: ${S}/${b.candidate}   (judge notes: ${JSON.stringify({ likeness: b.likeness, biggest_problems: b.biggest_problems, fails: b.items.filter(i => i.result !== 'pass') })})
Open both, zoom where they differ, re-check the judges' claims (they may be wrong), and decide which is the better BASE for the final front view. Weigh likeness to the originals and problems that cannot be fixed by local edits much more heavily than fixable details. Then write the precise local edit plan for the winner.`,
  { label: 'head-to-head', phase: 'Head-to-head', schema: H2H })

return { ranking: ok, h2h }
