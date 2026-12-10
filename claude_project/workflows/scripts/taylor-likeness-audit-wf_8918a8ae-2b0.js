export const meta = {
  name: 'taylor-likeness-audit',
  description: 'Audit Taylor originals vs current turnaround: spec, discrepancies, verified orientation facts',
  phases: [
    { title: 'Audit', detail: 'four independent lenses compare originals to current outputs' },
    { title: 'Synthesize', detail: 'merge into one spec, prompt block, discrepancy list and conflicts' },
    { title: 'Verify', detail: 'independent checks of each conflicting / orientation-critical fact' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const T = '/home/user/kyoko-agent/taylor'

const CONTEXT = `
TASK CONTEXT
We are making character turnaround reference images (front, right side, back, left side) of "Taylor", an adult woman in her early twenties from the user's own comic (she works as a bicycle courier for "Jim's Delivery"). The user reviewed our current images and said: "You removed her hair that was right above her shorts, along with that you did the same to the tanline. Some other orientation problems and her eyes. These attached images are the originals." The ORIGINALS are the ground truth. Your job is to describe her appearance precisely and find what our current images get wrong. The pages contain adult sexual content; ignore the story and focus only on her appearance and design.

FILES
Original comic pages (ground truth, highest authority):
- ${U}/9a2d88df-image.jpg  (page 1, 2459x4322: bike chain breaks; TOP-RIGHT panel shows her standing, hand on hip, nearly full body from the front, BEFORE the parasite; middle panel shows her from behind bent over in the shorts; bottom-left panel her hip/shorts from behind-side; bottom-right a big close-up of one eye)
- ${U}/f0e82b9e-image.png  (page 2, 2459x4322: top panels are explicit; middle-left her face screaming; BOTTOM panel shows her sitting on the ground facing the viewer, legs apart, after the parasite; bottom-right close-up of a glowing eye)
- ${U}/33a7fbe2-image.jpg  (page 3, 828x1455, low resolution: abs close-up, face close-up, upper body shrug, riding the bike facing the viewer, lower belly close-up, face close-up)
Original close-ups (upscaled crops of panels from these pages; same ground truth):
- ${U}/682ff3a1-image.png face close-up (page 3 top-right)
- ${U}/7570699c-image.png upper body shrug (page 3 middle) with an inset at top-left
- ${U}/6df88b20-image.png full body on the bike (page 3 bottom-left)
- ${U}/12798f63-image.png abs, gloves, navel piercing (page 3 top-left)
- ${U}/dbcb6747-image.png rear in shorts (page 1 middle)
- ${U}/3401617f-image.png hip from behind-side (page 1 bottom-left)
- ${U}/e0ecdde0-image.png foot on pedal and flip-flop (page 1 top-left panels)
- ${U}/eb06e4b5-image.png, ${U}/e588cf40-image.png, ${U}/90a10867-image.png, ${U}/c59e6b45-image.png, ${U}/cb07da2d-image.png other close-ups (some explicit)
Current outputs being critiqued (1664x2496 each):
- ${T}/taylor_front.png (front view)
- ${T}/taylor_side_right_profile.png (she faces IMAGE-LEFT; meant to show HER RIGHT side; labelled "Right side")
- ${T}/taylor_back.png (back view)
- ${T}/taylor_side_left_profile.png (she faces IMAGE-RIGHT; meant to show HER LEFT side; labelled "Left side")
- ${T}/taylor_turnaround.png (all four side by side, with labels)
- ${T}/taylor_spec.md (the spec we wrote; may contain errors)
- ${S}/refs/r2_body_bike.png and the other files in ${S}/refs/ (cleaned crops we used as model references: the pubic hair above the shorts AND part of the pale tan line were painted over with flat skin colour — a known mistake)

HOW TO LOOK
- View an image with the Read tool. To zoom, write a short Python (PIL) script that crops a box (upscale 2-3x with LANCZOS) and saves it into your own folder ${S}/audit/<your-lens>/ , then Read it. Always zoom before asserting a small detail.
- Give evidence as: file + pixel box (x0,y0,x1,y1) in THAT file's own pixel coordinates.
- Left/right: always state BOTH image-left/right AND her own left/right, and say how you know which way she faces in that panel (e.g. we see her navel and face -> she faces the viewer -> image-left is her right).
- Do NOT call any image-generation API and do not modify any file outside your audit folder.
`

const FINDINGS = {
  type: 'object',
  properties: {
    features: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          feature: { type: 'string' },
          in_originals: { type: 'string', description: 'precise description of how it looks in the originals, incl. any variation between panels' },
          evidence: { type: 'array', items: { type: 'string' }, description: 'file + pixel box + what it shows' },
          current_outputs: { type: 'string', description: 'how each current view renders it (front/right side/back/left side)' },
          verdict: { type: 'string', enum: ['correct', 'wrong', 'missing', 'partly wrong', 'not visible in originals'] },
          fix: { type: 'string', description: 'what the image must show instead, view by view' },
          severity: { type: 'integer', minimum: 1, maximum: 5, description: '5 = destroys the likeness' },
        },
        required: ['feature', 'in_originals', 'evidence', 'current_outputs', 'verdict', 'fix', 'severity'],
      },
    },
    conflicts: {
      type: 'array',
      description: 'places where the originals disagree with each other, so a choice must be made',
      items: {
        type: 'object',
        properties: {
          feature: { type: 'string' },
          positions: { type: 'array', items: { type: 'string' }, description: 'each version + evidence' },
          note: { type: 'string' },
        },
        required: ['feature', 'positions'],
      },
    },
  },
  required: ['features', 'conflicts'],
}

const LENSES = [
  { key: 'face-eyes', prompt: `YOUR LENS: HEAD, FACE AND EYES.
Catalogue, panel by panel: her EYES (iris colour, pupil present or not, glowing or not, the white star/sparkle highlight and its shape, how much white of the eye shows, eye shape, upper lash line and wing, lower lashes, lids). Note which panels show which EYE STATE and whether the state is tied to the story moment (before vs after the parasite: page 1 is before; the end of page 2 and page 3 are after). Also: brows; facial freckles (exact placement and density); blush; the fang (which side of HER mouth, upper or lower teeth, one or two); face shape, nose, lips; the ahoge (antenna strand) and where it curls; bangs and the strand(s) falling across her face (which side, between the eyes?); hair colour, shading colours, length, volume, how it falls at the back. And the red VISOR: its exact construction and how it is worn — is it a sun visor whose brim is FLIPPED UP / tilted up, pointing forward like a cap, or a plain headband? Where is the darker red underside visible? Does hair go over or under it? Then compare every current view (front, both sides, back) to the originals for all of these and list every discrepancy.` },
  { key: 'skin-body', prompt: `YOUR LENS: SKIN, TAN LINES, BODY HAIR, BODY.
Describe precisely: every TAN LINE visible in the originals (the pale bikini-bottom shape on her lower belly/hips that rises above her low shorts; the pale bands just inside the shorts' leg openings on the thighs and buttocks; any tan lines on chest, shoulders or arms) — shape, how far above the waistband, paleness, sharp or soft edge, and in which panels. Her PUBIC HAIR: colour (blonde?), density, shape, and exactly how much shows above the shorts' waistband and in which panels (her shorts sit very low) — this detail was wrongly removed and must come back. Body FRECKLES (shoulders, chest, back, buttocks, backs of thighs, hips): placement, density, colour. NAVEL PIERCING: which element sits above the navel and which below, colours, size. BAND-AID: which knee in every panel where it is visible (prove the facing direction), its shape, colour and angle. Body proportions (overall height impression, bust, ribcage, waist, hips, thighs, butt, abs and muscle definition, collarbones), skin tone and highlights, and whether sweat/shine is a constant style element. Then compare every current view to the originals and list every discrepancy, including what our cleaned reference crops removed.` },
  { key: 'outfit-orientation', prompt: `YOUR LENS: OUTFIT AND LEFT/RIGHT ORIENTATION.
Describe precisely: the SHIRT (cut, how much of her chest it covers — underboob?, V-neck trim colours, sleeve bands, hem band, logo text, spelling, font, colour and exact position — HER left or right chest — and the small silver circles under the logo: studs, buttons or sweat droplets?); the BACKPACK or bag (is it really a backpack? straps, which panels show it, shape, colour, how it hangs, anything on the straps); the GLOVES (fingerless? which fingers exposed, cuff/wristband construction and colours, left and right the same?); the SHORTS (wash colour, rise, button done or undone, fly, belt loops, pockets, rolled/frayed hem, how low on the hips, how short, the cut from behind); FOOTWEAR (flip-flop colour, strap, sole). Then do an ORIENTATION AUDIT of the current four views: for each view decide which way she faces, whether it is a true front / true 90-degree profile / true back or actually a 3/4 view, and whether every asymmetric feature (logo side, band-aid knee, the hair strand across her face, fang side, visor brim direction, backpack, piercing order, ahoge direction, hair part) is on the correct side and consistent across all four views and with the originals. Check the labels on taylor_turnaround.png and whether a viewer would read them correctly.` },
  { key: 'skeptic', prompt: `YOUR LENS: PICKY ART DIRECTOR, NO CHECKLIST.
Compare the current outputs against the originals and list EVERY difference you can find in her appearance and in the rendering style (line weight, shading, colour palette, proportions, face shape, eye shape, anatomy, hands, feet, hair rendering), plus anything that would make the user say "that's not her". Rank by how much it hurts the likeness. Be concrete and give evidence. Look especially hard at her eyes, the area just above her shorts, and anything that is mirrored or on the wrong side.` },
]

phase('Audit')
const audits = await parallel(LENSES.map(l => () =>
  agent(CONTEXT + '\n' + l.prompt, { label: `audit:${l.key}`, phase: 'Audit', schema: FINDINGS })
    .then(r => r ? { lens: l.key, ...r } : null)))
const got = audits.filter(Boolean)
log(`${got.length}/4 audits returned; ${got.reduce((n, a) => n + a.features.length, 0)} feature notes, ${got.reduce((n, a) => n + a.conflicts.length, 0)} conflicts`)

phase('Synthesize')
const SYNTH = {
  type: 'object',
  properties: {
    spec_markdown: { type: 'string', description: 'definitive appearance spec, markdown, every detail, with left/right stated as HER left/right' },
    prompt_block: { type: 'string', description: 'dense plain-English description for an image model, max 2600 characters, every detail that matters, adult woman early twenties' },
    eye_states: { type: 'array', items: { type: 'object', properties: { state: { type: 'string' }, description: { type: 'string' }, panels: { type: 'array', items: { type: 'string' } } }, required: ['state', 'description', 'panels'] } },
    discrepancies: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          feature: { type: 'string' }, views: { type: 'array', items: { type: 'string' } },
          problem: { type: 'string' }, fix: { type: 'string' }, severity: { type: 'integer', minimum: 1, maximum: 5 },
          agreed_by: { type: 'array', items: { type: 'string' } },
        },
        required: ['feature', 'views', 'problem', 'fix', 'severity', 'agreed_by'],
      },
    },
    conflicts: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          feature: { type: 'string' }, question: { type: 'string', description: 'one precise yes/no or which-one question an independent checker can answer from the images' },
          options: { type: 'array', items: { type: 'string' } }, evidence: { type: 'array', items: { type: 'string' } },
          recommendation: { type: 'string' },
        },
        required: ['feature', 'question', 'options', 'evidence', 'recommendation'],
      },
    },
    reference_crops: {
      type: 'array', description: 'best crops of the ORIGINALS to feed an image model as references (non-sex-act panels only), most useful first',
      items: { type: 'object', properties: { file: { type: 'string' }, box: { type: 'string', description: 'x0,y0,x1,y1 in that file' }, shows: { type: 'string' } }, required: ['file', 'box', 'shows'] },
    },
  },
  required: ['spec_markdown', 'prompt_block', 'eye_states', 'discrepancies', 'conflicts', 'reference_crops'],
}
const synth = await agent(CONTEXT + `
YOUR ROLE: SYNTHESIZER. Four independent auditors reviewed the originals and our outputs. Their reports are below as JSON. Merge them into one definitive result. Where auditors disagree with each other, do not average: open the cited images, zoom, and decide from the evidence yourself; if the ORIGINALS themselves disagree (e.g. the artist drew a detail differently on two pages), put it under conflicts with a precise question an independent checker could answer, and your recommendation. Rank discrepancies by severity. For reference_crops, choose the panels of the ORIGINALS (not the sex-act panels; the pubic-hair-above-shorts panels are fine and needed) that best show her full body from the front, her face, her back/shorts, and other details, with exact boxes (check the boxes by cropping them).

AUDITOR REPORTS:
${JSON.stringify(got, null, 1)}`, { label: 'synthesize', phase: 'Synthesize', schema: SYNTH })

if (!synth) return { audits: got, synth: null }

phase('Verify')
const VERDICT = {
  type: 'object',
  properties: {
    answer: { type: 'string' },
    per_panel: { type: 'array', items: { type: 'string' }, description: 'file + box + what it shows + facing reasoning' },
    confidence: { type: 'string', enum: ['high', 'medium', 'low'] },
  },
  required: ['answer', 'per_panel', 'confidence'],
}
const toCheck = synth.conflicts.slice(0, 3)
if (synth.conflicts.length > 3) log(`only the first 3 of ${synth.conflicts.length} conflicts get independent checks; the rest are reported unverified`)
const checks = await parallel(toCheck.flatMap((c, i) => [0, 1].map(k => () =>
  agent(CONTEXT + `
YOUR ROLE: INDEPENDENT CHECKER (#${k + 1}). Answer this question from the ORIGINALS only, without trusting anyone's earlier answer: "${c.question}"
Look at EVERY panel in the original pages and close-ups where this is visible, not only the ones someone cited. Zoom on each. For each panel, state what it shows and prove the facing direction. Then give your overall answer.`,
    { label: `verify:${c.feature}#${k + 1}`, phase: 'Verify', schema: VERDICT })
    .then(v => v ? { feature: c.feature, question: c.question, checker: k + 1, ...v } : null))))

return { synth, checks: checks.filter(Boolean), audits: got }
