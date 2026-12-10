export const meta = {
  name: 'taylor-v6-views-judge',
  description: 'Rank Taylor side/back candidates per view with two independent judges each, then check cross-view consistency against front_v6',
  phases: [
    { title: 'Judge', detail: 'two judges per view (spec compliance, likeness/proportions), each ranks every candidate' },
    { title: 'Consistency', detail: 'one reviewer picks one per view so the turnaround is consistent and lists exact local fixes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const FRONT = '/home/user/kyoko-agent/taylor/front_v6.png'
const VIEWS = args.views

const BASE = `
You are judging AI-generated turnaround views of "Taylor", an adult woman in her early twenties from the user's own comic. Judge only her appearance and design accuracy.
The FINAL FRONT VIEW, approved, is ${FRONT}. Every other view must show the SAME character with the same design, colours, proportions, body build, line style and scale, just rotated.
Original art (ground truth): ${U}/9a2d88df-image.jpg (page 1), ${U}/33a7fbe2-image.jpg or ${U}/8cf32e8e-image.jpg (page 2; bottom-right panel shows the waist: a pale tan strip runs continuously along the top of the shorts from hip to hip, with a small tuft of fine cream hairs drawn on top of it), ${U}/f0e82b9e-image.png (page 3), ${U}/dbcb6747-image.png (shorts from behind), ${U}/eb06e4b5-image.png (from behind), ${U}/3401617f-image.png (hip from the side/back), ${U}/682ff3a1-image.png (face close-up), ${U}/12798f63-image.png (belly close-up). If a path does not exist, list the folder ${U} and use the matching file.
Written spec: /home/user/kyoko-agent/taylor/taylor_spec.md. Read sections 10 (per-view visibility), 12 (per-view checklists) and the user's choices: glowing aqua eyes with white sclera and white four-point star, band-aid on HER LEFT knee, NO backpack or straps, dry skin with no sweat, neutral pose, calm face with mouth closed (small fang at HER LEFT mouth corner), plain light-grey background, strict 90-degree side profiles, dark plum flip-flops.
IMPORTANT USER FEEDBACK: the user rejected earlier work for shortening her height and legs, wrong tan lines, wrong freckles, loss of the artist's style, and for making her THICKER: she is LEAN AND FIT. Compare hip width, buttock size, thigh and calf thickness against the front view and the originals; penalise any candidate that is thicker or curvier than the front. Legs from crotch to sole are about half her height.
Orientation facts: when she faces IMAGE-LEFT we see HER LEFT side; when she faces IMAGE-RIGHT we see HER RIGHT side; in a back view HER LEFT is image-left.
How to look: Read images with the Read tool. To zoom, write a short Python (PIL) script that crops, upscales 2-3x and saves into ${S}/judge6/<your-label>/, then Read it. Zoom on the head (eye, visor brim length, ahoge, face lock, mouth/fang), chest/logo, the waistband (tan strip, tuft), shorts, cuffs and rear hem, the buttocks (pale crescents with fine dark freckles), knees (band-aid), hands/gloves and feet. Report positions in pixels of the candidate image. Do not generate or edit images and do not change any other file.
`

const CHECK = {
  herleft: `VIEW: HER LEFT SIDE. She must face IMAGE-LEFT in a strict 90-degree profile.
Checklist: exactly one eye visible, nose/lips/chin form the silhouette; shoulders edge-on; near (left) arm hangs at her side; feet point image-left. The red logo visible on her near (left) chest, foreshortened. Mouth closed as a thin line with the tiny white fang at the near mouth corner (no open grin, no row of teeth). The band-aid on the FRONT of the near (left) knee. Near cheek has only thin strands (the thick face lock is on the far cheek). Ahoge present. Visor: short brim no further than the brow ridge (a long cap bill is a defect). Freckles and blush on the cheek. Long straight pale-blonde hair down her back to about the waist. No backpack or straps. White cropped ringer tee with red collar, red sleeve band, red hem crossing mid-bust. Red fingerless glove. Very low-rise slate-blue shorts, NO back pockets, pale folded cuff at the leg opening (not a loose band on the thigh). Tan: continuous pale band above the waistband from belly to lower back; pale lower-buttock crescent with fine dark-brown freckles under the rear hem; pale band below the sleeve band. A few cream wisps at the front of the belly just above the waistband (front, never at the back). Dark plum flip-flops. Dry skin, plain light-grey background, full body, single view.`,
  herright: `VIEW: HER RIGHT SIDE. She must face IMAGE-RIGHT in a strict 90-degree profile.
Checklist: exactly one eye visible; shoulders edge-on; near (right) arm hangs at her side; feet point image-right. The shirt logo is NOT visible (it is on her far, left chest). Mouth closed as a thin line; the fang hidden or barely visible. The thick face lock runs diagonally across the NEAR (right) cheek to the jaw. The near (right) knee is BARE (no band-aid; at most a sliver on the far knee). Ahoge present. Visor: short brim no further than the brow ridge. Eye with white sclera, aqua iris, winged liner. Freckles and blush. Long straight pale-blonde hair to about the waist. No backpack or straps. White cropped ringer tee with red collar, red sleeve band, red hem crossing mid-bust. Red fingerless glove. Very low-rise slate-blue shorts, NO back pockets, pale folded cuff at the leg opening (not a loose band on the thigh). Tan: continuous pale band above the waistband; pale lower-buttock crescent with fine dark-brown freckles; pale band below the sleeve band. A few cream wisps at the FRONT of the belly just above the waistband. Dark plum flip-flops. Dry skin, plain light-grey background, full body, single view.`,
  back: `VIEW: BACK. She faces directly away; no face visible; HER LEFT is image-left.
Checklist: ahoge present. Long straight pale-blonde hair falls from the crown to about the WAIST. NO red band across the back of her hair. Back of the white cropped tee with red collar at the nape, red sleeve bands, red hem; NO logo on the back. NO backpack or straps. Arms relaxed, backs of the red fingerless gloves. Bare lower back with a pale tan band directly above the waistband. Shorts from behind: NO back pockets, cheeky cut showing the lower part of each buttock, pale folded cuffs. Pale tan crescents on the lower buttocks with FINE DARK-BROWN freckles inside them. Pale bands below the sleeve bands. Band-aid NOT visible from behind. Heels of dark plum flip-flops. Same hip width and leg thickness as the front. Dry skin, plain light-grey background, full body, single view.`,
}

const LENS = [
  { key: 'spec', text: 'YOUR LENS: strict checklist compliance. Go item by item for every candidate.' },
  { key: 'likeness', text: 'YOUR LENS: likeness, proportions and consistency. Above all: is this the same lean, fit character as the approved front and the originals (face, body build, height, leg length, colours, hair, line style, scale), and is it a clean, correct rotation? Then the checklist.' },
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
          wrong: { type: 'array', items: { type: 'string' }, description: 'every defect, concrete, with pixel positions' },
          unfixable: { type: 'array', items: { type: 'string' }, description: 'defects a small local edit cannot fix (wrong rotation, wrong face, thicker body, wrong hair length, ...)' },
          local_fixes: { type: 'array', items: { type: 'string' }, description: 'precise local edits with pixel positions' },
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
${v.files.map(f => S + '/v6gen/' + f).join('\n')}`,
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
YOUR ROLE: CROSS-VIEW CONSISTENCY. For each view below, the two best candidates after two judges are listed with merged defect notes. Open them with the approved front (${FRONT}), zoom where needed, and choose ONE per view so the four views read as one consistent turnaround (same height and scale, same body build, hair length and colour, visor, shorts and cuffs, tan lines, line style). Re-check the judges' claims; they may be wrong. For each pick, list the precise local fixes still needed (pixel positions in that file, what to change), most important first.
${JSON.stringify(tops.map(t => ({ view: t.view, candidates: t.top.map(c => ({ file: S + '/v6gen/' + c.file, mean: c.mean, unfixable: c.unfixable, wrong: c.wrong.slice(0, 14), local_fixes: c.local_fixes.slice(0, 10) })) })), null, 1)}`,
  { label: 'consistency', phase: 'Consistency', schema: CONS })

return { merged, consistency: cons }
