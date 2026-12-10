export const meta = {
  name: 'taylor-views-judge',
  description: 'Rank Taylor side/back candidates per view with two independent judges each, then check cross-view consistency',
  phases: [
    { title: 'Judge', detail: 'two judges per view (spec compliance, likeness/consistency), each ranks every candidate' },
    { title: 'Consistency', detail: 'one reviewer checks the top picks of all views against the final front' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const VIEWS = args.views

const BASE = `
You are judging AI-generated turnaround views of "Taylor", an adult woman in her early twenties from the user's own comic. Judge only her appearance.
The FINAL FRONT VIEW, already approved, is ${S}/v2/FRONT_FINAL.png. Every other view must show the SAME character with the same design, colours, proportions, line style and scale, just rotated.
Original art (ground truth for her design): ${U}/9a2d88df-image.jpg (page 1: top-right panel x1430-2459,y100-1630 is her standing front; middle panel x0-2459,y1650-2900 is her shorts from behind), ${U}/f0e82b9e-image.png (page 2), ${U}/dbcb6747-image.png (shorts from behind, close-up), ${U}/3401617f-image.png (hip from behind/side), ${U}/682ff3a1-image.png (face close-up, glowing eyes), ${U}/6df88b20-image.png (front on the bike).
Written spec: /home/user/kyoko-agent/taylor/taylor_spec.md. Read it, especially the "Turnaround rules (per view)" section and the "Your choices" section at the end, which wins: glowing aqua eyes with white sclera, band-aid on HER LEFT knee, NO backpack or straps, dry skin with no sweat, neutral pose, calm face, plain light-grey background, strict 90-degree side profiles.
Orientation facts: when she faces IMAGE-LEFT we see HER LEFT side; when she faces IMAGE-RIGHT we see HER RIGHT side; in a back view HER LEFT is image-left.
How to look: Read images with the Read tool. To zoom, write a short Python (PIL) script that crops, upscales 2-3x and saves into ${S}/judge2/<your-label>/, then Read it. Zoom on the head (eye, visor, ahoge, hair lock, fang), the chest/logo, the waistband (tan band, tuft), the shorts and their cuffs, the knees, the buttocks (tan crescents, freckles), hands and feet. Do not generate or edit images and do not change any other file.
`

const CHECK = {
  herleft: `VIEW: HER LEFT SIDE. She must face IMAGE-LEFT in a strict 90-degree profile.
Checklist: exactly one eye visible, nose/lips/chin form the silhouette; shoulders edge-on; near (left) arm hangs at her side, far arm hidden; legs side by side, far leg mostly hidden; feet point image-left. The red logo visible on her near (left) chest, foreshortened. The fang at the near mouth corner. The band-aid visible on the FRONT of the near (left) knee. The thick face lock is on the FAR cheek (near cheek only thin strands). Ahoge present. Visor: short brim no further than the brow ridge, not a long cap bill; maroon bevelled end at the temple. Eye: glowing aqua iris with white sclera visible and winged liner. Freckles on the cheek. Long straight pale-blonde hair to the waist down her back. No backpack or straps. White cropped ringer tee with red collar, one red sleeve band, red hem, lower bust curve showing. Red fingerless glove with same-red cuff. Very low-rise slate-blue shorts with pale folded cuffs. Tan: a continuous pale band above the waistband from belly to lower back; a pale band under the leg opening; the pale lower-buttock crescent with fine dark-brown freckles; a pale band below the sleeve band. A few pale-blonde wisps at the front of the belly just above the waistband. Dark plum flip-flops. Dry skin, plain light-grey background, full body, a single view, same proportions/colours/line style as the front.`,
  herright: `VIEW: HER RIGHT SIDE. She must face IMAGE-RIGHT in a strict 90-degree profile.
Checklist: exactly one eye visible, nose/lips/chin form the silhouette; shoulders edge-on; near (right) arm hangs at her side, far arm hidden; legs side by side, far leg mostly hidden; feet point image-right. The shirt logo is NOT visible (it is on her far, left chest). The fang is hidden or at most barely visible. The thick face lock runs diagonally across the NEAR (right) cheek to the jaw. The near (right) knee is BARE: the band-aid is on the far knee and at most a sliver shows. Ahoge present. Visor: short brim no further than the brow ridge, not a long cap bill. Eye: glowing aqua iris with white sclera and winged liner. Freckles on the cheek. Long straight pale-blonde hair to the waist down her back, same pale butter blonde as the front (not yellow). No backpack or straps. White cropped ringer tee with red collar, one red sleeve band, red hem, lower bust curve showing. Red fingerless glove with same-red cuff. Very low-rise slate-blue shorts with pale folded cuffs. Tan: a continuous pale band above the waistband from belly to lower back; a pale band under the leg opening; the pale lower-buttock crescent with fine dark-brown freckles; a pale band below the sleeve band. A few pale-blonde wisps at the front of the belly just above the waistband. Dark plum flip-flops. Dry skin, plain light-grey background, full body, a single view, same proportions/colours/line style as the front.`,
  back: `VIEW: BACK. She faces directly away; no face visible; HER LEFT is image-left.
Checklist: the ahoge tip flops toward IMAGE-LEFT. Long straight pale-blonde hair falls unbroken from the crown to the WAIST (not cut short at the shoulder blades). NO red band across the back of her hair (only the visor's maroon ends may peek at the temples). Back of the white cropped tee with the red ringer collar at the nape, one red band per sleeve, red hem; NO logo on the back. NO backpack or straps. Arms relaxed slightly away from her sides, backs of the red fingerless gloves with same-red cuffs. Bare lower back with a crisp pale tan band directly above the waistband. Shorts from behind: NO back pockets, a cheeky cut showing the lower part of each buttock, pale folded cuffs. Broad pale tan crescents on the lower buttocks with FINE DARK-BROWN freckles concentrated inside them. Pale bands below the sleeve bands. The band-aid is NOT visible from behind. Heels of dark plum flip-flops. Dry skin, plain light-grey background, full body, a single view, same proportions/colours/line style as the front.`,
}

const LENS = [
  { key: 'spec', text: 'YOUR LENS: strict checklist compliance. Go item by item for every candidate.' },
  { key: 'likeness', text: 'YOUR LENS: likeness and consistency. Above all: is this the same character as the approved front view and the original art (face, body proportions, colours, hair, line style, scale), and is it a clean, correct rotation? Then the checklist.' },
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
          wrong: { type: 'array', items: { type: 'string' }, description: 'every defect, concrete, with image-left/right' },
          unfixable: { type: 'array', items: { type: 'string' }, description: 'defects a small local edit cannot fix (wrong pose/rotation, wrong face, wrong body, wrong hair length, multiple views...)' },
          local_fixes: { type: 'array', items: { type: 'string' }, description: 'precise local edits that would fix the rest' },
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
CANDIDATES (score every one 0-100; 100 = flawless and indistinguishable from the original artist's Taylor):
${v.files.map(f => S + '/' + f).join('\n')}`,
    { label: `judge:${v.key}:${l.key}`, phase: 'Judge', schema: RANK })
    .then(r => r ? { view: v.key, lens: l.key, ...r } : null)))
const got = results.filter(Boolean)

// merge the two judges per view: mean score, unfixable defects from either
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
    .sort((a, b) => (b.mean - 6 * b.unfixable.length) - (a.mean - 6 * a.unfixable.length))
  merged[v.key] = { ranking: list, judges_best: rs.map(r => ({ lens: r.lens, best: r.best, why: r.why })) }
  log(`${v.key}: ` + list.slice(0, 3).map(x => `${x.file} ${x.mean.toFixed(0)} (${x.unfixable.length} unfixable)`).join(' | '))
}

phase('Consistency')
const tops = VIEWS.map(v => ({ view: v.key, top: merged[v.key].ranking.slice(0, 2) }))
const CONS = {
  type: 'object',
  properties: {
    picks: { type: 'array', items: { type: 'object', properties: { view: { type: 'string' }, file: { type: 'string' }, reason: { type: 'string' }, fixes: { type: 'array', items: { type: 'string' } } }, required: ['view', 'file', 'reason', 'fixes'] } },
    cross_view_issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['picks', 'cross_view_issues'],
}
const cons = await agent(BASE + `
YOUR ROLE: CROSS-VIEW CONSISTENCY. For each view below, the two best candidates after two judges are listed with their merged defect notes. Open them together with the approved front (${S}/v2/FRONT_FINAL.png), zoom where needed, and choose ONE per view so that the four views together read as one consistent turnaround (same height and scale, same hair length and colour, same visor, same shorts and cuffs, same tan lines, same line style). Re-check the judges' claims; they may be wrong. For each pick, list the precise local fixes still needed (image-left/right, what to change), most important first.
${JSON.stringify(tops.map(t => ({ view: t.view, candidates: t.top.map(c => ({ file: S + '/v2/' + c.file, mean: c.mean, unfixable: c.unfixable, wrong: c.wrong.slice(0, 14), local_fixes: c.local_fixes.slice(0, 10) })) })), null, 1)}`,
  { label: 'consistency', phase: 'Consistency', schema: CONS })

return { merged, consistency: cons }
