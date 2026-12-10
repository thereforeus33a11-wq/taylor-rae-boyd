export const meta = {
  name: 'taylor-n21-views-judge',
  description: 'Rank Taylor side/back candidates built from the Nano 2.1 front: three judges per view, then a cross-view consistency pick',
  phases: [
    { title: 'Judge', detail: 'three judges per view (spec checklist, likeness to the Nano 2.1 front, adversarial orientation/hard-fail hunt)' },
    { title: 'Consistency', detail: 'one reviewer picks one candidate per view so the turnaround reads as one character' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const VIEWS = args.views
const FRONT = S + '/v3/FRONT_N21.png'

const BASE = `
You are judging AI-generated turnaround views of "Taylor", an adult woman in her early twenties from the user's own comic. Judge only her appearance and the correctness of the rotation.
The APPROVED FRONT VIEW is ${FRONT}. Every other view must show the SAME character with the same design, colours, proportions, line style and scale, just rotated.
The user explicitly prefers this front's look and wants it carried into every view: rust-brown face freckles with a soft pink blush; freckles on the upper outer thighs near the shorts; the abdomen as drawn (toned abs, thin V-shaped pale "bikini-string" tan stripes rising from the front waistband over each hip bone, small pale-blonde tuft above the button); the thigh definition lines; glowing aqua eyes with white sclera and a white four-point star; pale tan bands under the shorts' cuffs.
Original art (ground truth for her design): ${U}/9a2d88df-image.jpg (page 1: top-right panel x1430-2459,y100-1630 is her standing front; middle panel x0-2459,y1650-2900 is her shorts from behind), ${U}/f0e82b9e-image.png (page 2), ${U}/dbcb6747-image.png (shorts from behind, close-up), ${U}/3401617f-image.png (hip from behind/side), ${U}/682ff3a1-image.png (face close-up, glowing eyes), ${U}/6df88b20-image.png (front on the bike).
Written spec: /home/user/kyoko-agent/taylor/taylor_spec.md. Read the "Turnaround rules (per view)" section, the "Your choices" section and the "Approved front: Nano 2.1 base" section at the end; the later sections win over earlier ones.
Fixed choices: NO backpack or straps, dry skin with no sweat or wet shine, neutral standing pose, calm face, plain light-grey background, strict 90-degree side profiles, band-aid on HER LEFT knee.
Orientation facts: when she faces IMAGE-LEFT we see HER LEFT side; when she faces IMAGE-RIGHT we see HER RIGHT side; in a back view HER LEFT is image-left.
How to look: Read images with the Read tool. To zoom, write a short Python (PIL) script that crops, upscales 2-3x and saves into ${S}/judge3/<your-label>/, then Read it. Zoom on the head (eye, visor, ahoge, hair lock, fang, freckles), the chest/logo, the waistband (tan stripes, tuft), the shorts and cuffs, the knees, the buttocks (tan crescents, freckles), hands and feet. Do not generate or edit images and do not change any other file.
`

const CHECK = {
  herleft: `VIEW: HER LEFT SIDE. She must face IMAGE-LEFT in a strict 90-degree profile.
Checklist: exactly one eye visible, nose/lips/chin form the silhouette; shoulders edge-on; near (left) arm hangs at her side, far arm hidden; legs side by side, far leg mostly hidden; feet point image-left. The red logo visible on her near (left) chest, foreshortened. The fang at the near mouth corner. The band-aid (muted beige) visible on the FRONT of the near (left) knee. The thick face lock is on the FAR cheek (near cheek only thin strands). Ahoge present. Visor: short brim no further than the brow ridge, not a long cap bill; maroon end at the temple. Eye: glowing aqua iris with white sclera visible and winged liner. Rust-brown freckles and pink blush on the cheek. Long straight pale-blonde hair to the waist down her back. No backpack or straps. White cropped ringer tee with red collar, one red sleeve band, red hem, lower bust curve showing. Red fingerless glove with same-red cuff. Very low-rise slate-blue shorts with pale folded cuffs, no back pockets. Tan: a thin pale bikini-string stripe rising from the front waistband over the hip bone toward the lower back (matching the front's V stripes); a pale band under the leg opening; the pale lower-buttock crescent with fine freckles; freckles on the upper outer thigh near the shorts; a pale band below the sleeve band. A few pale-blonde wisps at the front of the belly just above the waistband. Dark plum flip-flops. Dry skin, plain light-grey background, full body, a single view, same proportions/colours/line style/scale as the front.`,
  herright: `VIEW: HER RIGHT SIDE. She must face IMAGE-RIGHT in a strict 90-degree profile.
Checklist: exactly one eye visible, nose/lips/chin form the silhouette; shoulders edge-on; near (right) arm hangs at her side, far arm hidden; legs side by side, far leg mostly hidden; feet point image-right. The shirt logo is NOT visible (it is on her far, left chest). The fang is hidden or at most barely visible. The thick face lock runs diagonally across the NEAR (right) cheek to the jaw. The near (right) knee is BARE: the band-aid is on the far knee and at most a sliver shows. Ahoge present. Visor: short brim no further than the brow ridge, not a long cap bill. Eye: glowing aqua iris with white sclera and winged liner. Rust-brown freckles and pink blush on the cheek. Long straight pale-blonde hair to the waist down her back, same pale butter blonde as the front. No backpack or straps. White cropped ringer tee with red collar, one red sleeve band, red hem, lower bust curve showing. Red fingerless glove with same-red cuff. Very low-rise slate-blue shorts with pale folded cuffs, no back pockets. Tan: a thin pale bikini-string stripe rising from the front waistband over the hip bone toward the lower back; a pale band under the leg opening; the pale lower-buttock crescent with fine freckles; freckles on the upper outer thigh near the shorts; a pale band below the sleeve band. A few pale-blonde wisps at the front of the belly just above the waistband. Dark plum flip-flops. Dry skin, plain light-grey background, full body, a single view, same proportions/colours/line style/scale as the front.`,
  back: `VIEW: BACK. She faces directly away; no face visible; HER LEFT is image-left.
Checklist: the ahoge tip flops toward IMAGE-LEFT. Long straight pale-blonde hair falls unbroken from the crown to the WAIST. NO red band across the back of her hair (only the visor's maroon ends may peek at the temples). Back of the white cropped tee with the red ringer collar at the nape, one red band per sleeve, red hem, visible at least partly at the sides/through the hair; NO logo on the back. NO backpack or straps. Arms relaxed slightly away from her sides, backs of the red fingerless gloves with same-red cuffs. Bare lower back with a thin pale bikini-string tan stripe a little above the waistband, continuing around the flanks. Shorts from behind: NO back pockets, a cheeky cut showing the lower part of each buttock, pale folded cuffs. Broad pale tan crescents on the lower buttocks with fine dark-brown freckles inside them; freckles near the shorts on the upper thighs are fine. Pale bands below the sleeve bands. The band-aid is NOT visible from behind. Heels of dark plum flip-flops. Dry skin, plain light-grey background, full body, a single view, same proportions/colours/line style/scale as the front.`,
}

const LENS = [
  { key: 'spec', text: 'YOUR LENS: strict checklist compliance. Go item by item for every candidate.' },
  { key: 'likeness', text: 'YOUR LENS: likeness and consistency with the approved Nano 2.1 front. Above all: is this the same character (face, freckles and blush style, body proportions and build, skin colour, hair colour and length, line weight, cel-shading style, scale) and a clean, correct rotation? Then the checklist.' },
  { key: 'hardfail', text: 'YOUR LENS: adversarial. Hunt for disqualifying errors a casual look misses: wrong facing direction or a 3/4 view instead of a true profile/back, mirrored details (logo, fang, face lock, ahoge, band-aid on the wrong knee or visible when it must not be), two eyes in a profile, a red band across the back of the hair, backpack straps, extra or missing fingers/limbs, malformed hands or feet, anatomy breaks, sweat/wet shine, extra figures or text. Assume each candidate has at least one such error until you have checked; be exact about what and where.' },
]

const RANK = {
  type: 'object',
  properties: {
    candidates: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string' },
          score: { type: 'integer', minimum: 0, maximum: 100 },
          wrong: { type: 'array', items: { type: 'string' }, description: 'every defect, concrete, with image-left/right and approximate pixel coordinates' },
          unfixable: { type: 'array', items: { type: 'string' }, description: 'defects a small local edit cannot fix (wrong pose/rotation, wrong face, wrong body, wrong hair length, multiple views, band-aid on the wrong knee in a way that needs repainting the leg...)' },
          local_fixes: { type: 'array', items: { type: 'string' }, description: 'precise local edits that would fix the rest, with approximate pixel coordinates' },
        },
        required: ['file', 'score', 'wrong', 'unfixable', 'local_fixes'],
      },
    },
    best: { type: 'string' },
    why: { type: 'string' },
  },
  required: ['candidates', 'best', 'why'],
}

phase('Judge')
const jobs = VIEWS.flatMap(v => LENS.map(l => ({ v, l })))
const results = await parallel(jobs.map(({ v, l }) => () =>
  agent(BASE + '\n' + CHECK[v.key] + '\n' + l.text + `
CANDIDATES (score every one 0-100; 100 = flawless and indistinguishable from the original artist's Taylor, matching the approved front):
${v.files.map(f => S + '/' + f).join('\n')}`,
    { label: `judge:${v.key}:${l.key}`, phase: 'Judge', schema: RANK })
    .then(r => r ? { view: v.key, lens: l.key, ...r } : null)))
const got = results.filter(Boolean)

const merged = {}
for (const v of VIEWS) {
  const rs = got.filter(r => r.view === v.key)
  const by = {}
  for (const r of rs) for (const c of r.candidates) {
    const k = c.file.split('/').pop()
    by[k] = by[k] || { file: k, scores: [], wrong: [], unfixable: [], local_fixes: [] }
    by[k].scores.push(c.score); by[k].wrong.push(...c.wrong); by[k].unfixable.push(...c.unfixable); by[k].local_fixes.push(...c.local_fixes)
  }
  const list = Object.values(by).map(x => ({ ...x, mean: x.scores.reduce((a, b) => a + b, 0) / x.scores.length }))
    .sort((a, b) => (b.mean - 5 * b.unfixable.length) - (a.mean - 5 * a.unfixable.length))
  merged[v.key] = { ranking: list, judges_best: rs.map(r => ({ lens: r.lens, best: r.best, why: r.why })) }
  log(`${v.key}: ` + list.slice(0, 3).map(x => `${x.file} ${x.mean.toFixed(0)} (${x.unfixable.length} unfixable)`).join(' | '))
}

phase('Consistency')
const tops = VIEWS.map(v => ({ view: v.key, top: merged[v.key].ranking.slice(0, 3) }))
const CONS = {
  type: 'object',
  properties: {
    picks: { type: 'array', items: { type: 'object', properties: { view: { type: 'string' }, file: { type: 'string' }, reason: { type: 'string' }, fixes: { type: 'array', items: { type: 'string' } } }, required: ['view', 'file', 'reason', 'fixes'] } },
    cross_view_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['picks', 'cross_view_issues'],
}
const cons = await agent(BASE + `
YOUR ROLE: CROSS-VIEW CONSISTENCY. For each view below, the three best candidates after three judges are listed with their merged defect notes. Open them together with the approved front (${FRONT}), zoom where needed, and choose ONE per view so that the four views together read as one consistent turnaround (same height and scale, same hair length and colour, same visor, same shorts and cuffs, same tan lines and freckles, same skin colour, same line style). Re-check the judges' claims yourself; they may be wrong. For each pick, list the precise local fixes still needed (image-left/right, approximate pixel coordinates, what to change), most important first.
${JSON.stringify(tops.map(t => ({ view: t.view, candidates: t.top.map(c => ({ file: S + '/v2/' + c.file, mean: c.mean, unfixable: c.unfixable, wrong: c.wrong.slice(0, 16), local_fixes: c.local_fixes.slice(0, 12) })) })), null, 1)}`,
  { label: 'consistency', phase: 'Consistency', schema: CONS })

return { merged, consistency: cons }
