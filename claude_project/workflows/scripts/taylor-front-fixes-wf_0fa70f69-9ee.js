export const meta = {
  name: 'taylor-front-fixes',
  description: 'Apply the verified front-view fixes for Taylor in three non-overlapping pixel-edit packages (body+outfit and face+hair in parallel, then legs+feet on the merge), then re-judge the result',
  phases: [
    { title: 'Fix', detail: 'body/outfit and face/hair packages in parallel on Q13' },
    { title: 'Legs', detail: 'merge both packages, then leg shear, feet, flip-flops, band-aid' },
    { title: 'Judge', detail: 'two independent judges re-check the fixed front' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const FX = `${S}/v5/fix`

const COMMON = `
You are a careful digital-paint retoucher working in code on a character turnaround FRONT view of "Taylor", an adult woman in her early twenties (a bicycle courier) from the user's own comic. The user is very strict about fidelity to her original design.
BASE IMAGE (1696x2528, do not overwrite): ${FX}/Q13.png
Reference: the user's own front image resized to the same canvas: ${S}/v5/U_rs.png (same figure; it sits about 10 px LOWER than Q13 at the legs and about 5 px lower at the torso, and about 1-2 px left; it has sweat, a backpack strap, an open mouth and bare dangling feet, which are NOT wanted). Original comic art: ${U}/9a2d88df-image.jpg (page 1), ${U}/33a7fbe2-image.jpg (page 2), ${U}/f0e82b9e-image.png (page 3), close-ups ${U}/12798f63-image.png (belly, waistband, tuft, navel piercing), ${U}/7570699c-image.png (waist strip, face, logo), ${U}/682ff3a1-image.png (face), ${U}/6df88b20-image.png (bike, front), ${U}/e0ecdde0-image.png (flip-flops). Do NOT open cb07da2d. Spec: /home/user/kyoko-agent/taylor/taylor_spec.md.
Orientation: in this front view image-left is HER RIGHT. User decisions that always win: glowing aqua eyes with white sclera and a white four-point star, band-aid on HER LEFT knee (image-right), no backpack, dry matte skin (no sweat, no gloss streaks), neutral standing pose, calm face with closed mouth and a small fang at the image-right end, plain light-grey background (#C9C9C9-#CACACA, sample it), dark plum flip-flops. NEVER erase or shrink the pubic tuft above the button; the tan strip must not be made continuous through it.
Tools: python3 with PIL, numpy and OpenCV (no scipy). Write all scripts and crops in your work folder. Draw strokes and shapes at 4x supersampling and downsample with LANCZOS so edges are anti-aliased like the surrounding art; match local line weight and colour (silhouette ink about #140B0E, interior lines dark brown #3D1C13). Sample colours from the image near each edit rather than inventing them where possible.
Edit ONLY inside the regions of your items; every other pixel must stay bit-identical to the base. Work item by item: measure first (zoomed crops with a coordinate grid, pixel samples), then edit, then verify with a before/after crop at 3-4x AND a 1x crop. If an edit looks worse than the original at 1x or creates seams, halos, staircases or blotches, redo it or revert it and say so. Coordinates in the item list were measured on an earlier version with identical geometry; re-measure before editing.
Finish by writing a before/after contact sheet of all your edited regions to your work folder, and report per item: done / partly / reverted, what you changed, and any remaining concern.
`

const REPORT = {
  type: 'object',
  properties: {
    output: { type: 'string' },
    contact_sheet: { type: 'string' },
    items: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, status: { type: 'string', enum: ['done', 'partly', 'reverted', 'skipped'] }, what: { type: 'string' }, concern: { type: 'string' } }, required: ['item', 'status', 'what', 'concern'] } },
  },
  required: ['output', 'contact_sheet', 'items'],
}

phase('Fix')
const pk = [
  { key: 'body', extra: 'Your package: body and outfit. Note that the over-dark-strip item also covers the image-right inner thigh and crotch; edit those too (a later step will shear that leg, which is fine).' },
  { key: 'face', extra: 'Your package: face and hair. For the hair-length item, the background is flat grey, so cut hair can be replaced with the sampled background; keep body, arm and glove contours intact and close each cut mass with tapered pointed tips that match the existing hair rendering (pale cream base #EBD8B8, khaki shadow #B1916F, near-white highlights #FAF8F1, icy rim #CFDCE3 inside the outline on outer locks, ink outline). Do NOT rotate the head.' },
]
const fixes = await parallel(pk.map(p => () =>
  agent(COMMON + `
${p.extra}
Your item list (JSON, with region, problem, fix and the verifier's reason): ${FX}/${p.key}.json. Read it first.
Work folder: ${FX}/${p.key}/ . Save your final image as ${FX}/out_${p.key}.png .`, { label: `fix:${p.key}`, phase: 'Fix', schema: REPORT })
    .then(r => r ? { key: p.key, ...r } : null)))
const ok = fixes.filter(Boolean)
log(ok.map(r => `${r.key}: ` + r.items.map(i => i.status).join(',')).join(' | '))

phase('Legs')
const legs = await agent(COMMON + `
Your package: legs and feet. It runs on the MERGE of two other packages.
STEP 0 (merge, exact): run this Python and use its output as your base instead of Q13:
  import numpy as np; from PIL import Image
  b=np.asarray(Image.open('${FX}/Q13.png').convert('RGB')).astype(int); out=b.copy(); conflicts=0
  for k in ['body','face']:
      try: a=np.asarray(Image.open(f'${FX}/out_{k}.png').convert('RGB')).astype(int)
      except Exception as e: print('missing',k,e); continue
      d=(a!=b).any(-1); conflicts+=int((d & (out!=b).any(-1)).sum()); out[d]=a[d]; print(k,'changed px',int(d.sum()))
  print('conflicts',conflicts); Image.fromarray(out.astype(np.uint8)).save('${FX}/merged.png')
Then work on ${FX}/merged.png (do not overwrite it). If conflicts > 0, inspect where and report.
Your item list: ${FX}/legs.json. Order matters: (1) the image-right flip-flop sidewall and the image-left blue-grey glitch patches, (2) the image-right leg shear, (3) the foot compression, (4) the band-aid redraw at its new sheared position.
For the shear: build the leg mask carefully (the image-right leg with its ink, rim light and flip-flop, right of the gap between the legs, below the shorts' leg opening; exclude the image-right glove and fingers which hang near x 1100-1300, y 1050-1330, and anything of the shorts above the leg opening). Use cv2.remap with a smooth per-row displacement (sub-pixel, INTER_CUBIC) so the outlines stay smooth; ramp the displacement in from 0 over the top ~60 px of the thigh so the hip and cuff join without a seam. Fill vacated pixels with the sampled background. Check the inner thigh gap, the crotch and the cuff stay clean, and that the knee and ankle centres land near the targets.
For the feet: compress only the band below the ankles (anchored at the ankle line) so legs keep their length; keep the flip-flops reading as flat plum soles with a thong strap seen at eye level; the two feet should match in height and style.
Work folder: ${FX}/legs/ . Save your final image as ${FX}/FRONT_v6.png .
Other packages reported: ${JSON.stringify(ok.map(r => ({ key: r.key, items: r.items })), null, 0).slice(0, 6000)}`,
  { label: 'fix:legs', phase: 'Legs', schema: REPORT })

phase('Judge')
const JUDGE = {
  type: 'object',
  properties: {
    score: { type: 'integer', minimum: 0, maximum: 100 },
    defects: { type: 'array', items: { type: 'object', properties: { region: { type: 'string' }, problem: { type: 'string' }, severity: { type: 'string', enum: ['critical', 'major', 'minor'] }, fix: { type: 'string' } }, required: ['region', 'problem', 'severity', 'fix'] } },
    regressions: { type: 'array', items: { type: 'string' }, description: 'anything that got worse versus Q13, or edit artefacts (seams, halos, staircases, blotches)' },
    keep: { type: 'array', items: { type: 'string' } },
  },
  required: ['score', 'defects', 'regressions', 'keep'],
}
const lenses = [
  { key: 'whole', text: 'LENS: the whole figure at normal viewing size and the edit quality. Compare FRONT_v6 with Q13 region by region (you can diff them in code to find every edited area) and look for edit artefacts. Then judge proportions, stance, feet, build, tan lines and outfit against the originals and spec.' },
  { key: 'detail', text: 'LENS: details and likeness. Face (freckles, mouth, fang, nose, eyes, hair highlights, hair length), navel piercing, logo, button, pockets, tuft, sleeve tan bands, hips and cuffs, band-aid, flip-flops. Is this the same girl and the same artist as the originals?' },
]
const judges = await parallel(lenses.map(l => () =>
  agent(COMMON.replace('You are a careful digital-paint retoucher working in code on', 'You are a strict reviewer (do not edit anything) of') + `
CANDIDATE TO JUDGE: ${FX}/FRONT_v6.png (the previous version is ${FX}/Q13.png).
${l.text}
Write your crops to ${FX}/judge_${l.key}/ . Report only real defects visible at normal size or clear edit artefacts.`, { label: `judge:${l.key}`, phase: 'Judge', schema: JUDGE })
    .then(r => r ? { lens: l.key, ...r } : null)))

return { fixes: ok, legs, judges: judges.filter(Boolean) }
