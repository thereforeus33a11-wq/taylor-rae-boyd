export const meta = {
  name: 'taylor-spec-v5',
  description: 'Re-derive Taylor\'s design spec from the original comic pages (proportions, tan lines, freckles, face, outfit, art style) and write generation prompts',
  phases: [
    { title: 'Extract', detail: 'five readers, one per design area, zooming into the originals' },
    { title: 'Synthesize', detail: 'merge into one spec, prompts and per-view checklists' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'

const BASE = `
Context: "Taylor" is the user's own original comic character: an adult woman in her early twenties, a bicycle courier for "Jim's Delivery". We are making a character turnaround (front, her-left side, back, her-right side). The user rejected the last turnaround: "You shortened her height, her legs, wrong tanlines, freckles, loss of her artstyle. Lot of deviation from her original character design." They attached a full-body front image (USER IMAGE) that is "partly correct and partly incorrect": its proportions and art style are close, but "the tanline bordering the top of her shorts, her pubic hair (when trying to fix the tan, the hair is removed to make the tanline continuous along the edge of the top of her shorts) and the tanline below her shorts on her upper thighs" are wrong, and "freckles have some issues too".

GROUND TRUTH = the original comic art below. Everything you report must come from it, with evidence.
- ${U}/9a2d88df-image.jpg (page 1, 2459x4322): top-right panel (x~1500-2459, y~0-1620) she stands, hand on hip, front three-quarter, cropped at mid-thigh; middle panel (x 0-2459, y~1640-2870) her shorts and buttocks from behind; bottom-left panel (x 0-1640, y~2900-4322) shorts/buttock from the side-back; bottom-right (x~1640-2459, y~2900-4322) eye extreme close-up.
- ${U}/33a7fbe2-image.jpg (page 2, 828x1455): top-left belly close-up (x 0-450, y 0-430); top-right face (x 455-828, y 0-430); middle row face/upper body; bottom-left riding the bike (x 0-580, y 760-1455) shows the band-aid on her knee; bottom-right waistband close-up (x 585-828, y 860-1110) and face.
- ${U}/f0e82b9e-image.png (page 3, 2459x4322): top-left from behind/below; top-right (x~1275-2459, y 0-1145) belly from below; middle-left screaming face; bottom (y~2480-4322) sitting with legs apart, and an eye close-up.
Close-ups the user cut from those pages: ${U}/12798f63-image.png (belly and waistband with pubic tuft), ${U}/e588cf40-image.png (waistband from below), ${U}/7570699c-image.png (waistband strip + face/upper body), ${U}/3401617f-image.png (hip and buttock from side-back), ${U}/dbcb6747-image.png (shorts from behind), ${U}/eb06e4b5-image.png (from behind/below), ${U}/682ff3a1-image.png (face), ${U}/90a10867-image.png (eye/cheek), ${U}/c59e6b45-image.png (sitting + glowing eye inset), ${U}/6df88b20-image.png (on the bike, full figure, band-aid), ${U}/e0ecdde0-image.png (flip-flops). Do NOT open ${U}/cb07da2d-image.png; it is not needed.
USER IMAGE: ${U}/af7a4a11-image.png (1664x2496, full-body front, floating against sky).
PREVIOUS (rejected) TURNAROUND: /home/user/kyoko-agent/taylor/v3/front.png, her_left_side.png, back.png, her_right_side.png (each 1696x2528).
Old written spec (partly wrong, use only as a checklist of topics): /home/user/kyoko-agent/taylor/taylor_spec.md.

How to look: use the Read tool on images. To zoom, write short Python (PIL; numpy is available) scripts that crop and upscale 2-4x and save into ${S}/v5/spec/<your-lens>/, then Read the crops. Sample colours with PIL (median of small patches) and report hex. Zoom a lot: the details are small. Do not generate or edit images and do not change any file outside ${S}/v5/spec/<your-lens>/.

User decisions that stay in force for the turnaround (do not argue them, but note if the originals conflict): glowing aqua eyes with white sclera and a white four-point star sparkle; band-aid on HER LEFT knee; strict 90-degree side profiles; NO backpack; dry skin, no sweat; neutral standing pose, calm face (mouth closed, small fang); plain light-grey background; dark plum flip-flops on her feet.
Orientation: in a front view image-left is HER RIGHT. In a back view HER LEFT is image-left.

Report precisely, the way an illustrator needs it: shapes, positions relative to landmarks (waistband, button, hip bone, leg opening, cuff, navel, knee), widths relative to known sizes, colours as hex, density/size/colour of freckles, and file + pixel coordinates as evidence for every claim. Separate what you SAW from what you infer. If the originals do not show something, say so.
`

const LENSES = [
  { key: 'proportions', text: `YOUR LENS: BODY PROPORTIONS AND HEIGHT.
1. Measure the USER IMAGE: top of head (not the ahoge), chin, shoulders, bust, navel, waistband, crotch, knee, ankle, sole; widths of shoulders, waist, hips, thigh at the crotch, calf. Express them as fractions of the total height (crown to sole) and in head-heights.
2. Check these against every original panel that shows enough of her (page 1 top-right standing panel, the bike panel 6df88b20, the sitting panel, the face panels for head size versus shoulder width, the torso panels for torso length versus head). Say whether the USER IMAGE proportions agree with the originals; where they differ, which is right.
3. Measure the PREVIOUS TURNAROUND views the same way and state exactly how they deviate (e.g. legs as a fraction of height, torso length, head size, hip width), in numbers.
4. Give target numbers for a 2:3 canvas (1664x2496) with the figure standing flat-footed in flip-flops, crown at about y=110 and soles at about y=2400: the y of each landmark and the main widths.` },
  { key: 'tan_front', text: `YOUR LENS: FRONT TAN LINES AND THE PUBIC TUFT (waist, hips, front of the thighs, arms, chest).
1. Above the shorts: exactly where the paler (untanned) skin is relative to the waistband, the hip bones and the button; its shape (band, V, wedge, crescent), how tall it is versus the waistband height, where it starts and stops, whether it is continuous across the centre or interrupted, how sharp its edge is, and its colour versus the tan skin (hex).
2. The pubic tuft: colour, size relative to the button, exact position, shape and drawing style (strands), what skin colour it sits on, and how the tan line relates to it. The user says a previous fix erased the tuft to make the tan line continuous: determine from the originals what the area around the tuft really looks like.
3. Below the shorts on the FRONT of the upper thighs: is there a paler tan band, where, how wide, how sharp, what colour, does it go all the way around; and what is the white/pale-blue fabric that shows under the cuffs at the leg openings (pocket linings?) versus skin.
4. Any other tan lines visible from the front: under the bust below the crop top, below the sleeve bands on the upper arms, shoulders.
5. Compare with the USER IMAGE and the PREVIOUS TURNAROUND front: list every concrete error in each.` },
  { key: 'tan_back_freckles', text: `YOUR LENS: BACK AND SIDE TAN LINES, AND ALL BODY FRECKLES.
1. From behind and from the side: the tan line on the buttocks below the shorts' leg openings (shape, size relative to the cuff and the buttock, how far it extends toward the outer hip and the inner thigh, edge sharpness, colour hex), any pale band above the waistband at the lower back and hips, the shape of the shorts' leg openings from behind (how much buttock shows).
2. Freckles: every body area where the originals show freckles (buttocks, backs of thighs, hips, shoulders, chest, arms, front thighs, face is covered by another lens but note it). For each: density, dot size range in pixels relative to the panel scale, colour hex, distribution (concentrated on the pale tan crescent? fading onto tan skin? along the edge?), and whether they appear on the FRONT of the thighs at all.
3. Compare with the USER IMAGE and the PREVIOUS TURNAROUND (all four views): list every concrete error in each.` },
  { key: 'face_style', text: `YOUR LENS: FACE, EYES, HAIR AND ART STYLE.
1. Face: shape, eye shape and size, glowing-eye look (iris colour hex, star sparkle, glow, sclera), eyeliner wing, brows, nose, mouth, fang, freckles on the face (where exactly, how many, colour, size), blush (where, colour), lip colour.
2. Hair: colour hexes (base, shadow, highlight), length (where the tips end on the body), bangs, the strand across the face, the ahoge, how it falls when not windblown.
3. Red visor: band height, brim size and angle, colours, how hair sits over it.
4. Art style: outline weight and colour, cel-shading (how many tones, shadow colour on the tan skin as hex, highlight shapes and colour), the pale blue rim light along silhouettes (colour hex, width), glossy highlights, how muscles/abs/collarbones/knees are indicated with lines. What makes it look like the original artist and not generic anime.
5. Compare with the USER IMAGE and the PREVIOUS TURNAROUND: list every concrete deviation in each.` },
  { key: 'outfit', text: `YOUR LENS: OUTFIT AND ACCESSORIES.
Crop top (fit, V-neck trim, sleeve bands and their colours, hem band, how much underbust shows, the "JIM'S DELIVERY" logo: placement, colours, size, and any studs/rivets), gloves (colour, cuff, which fingers are bare), shorts (wash colour hex, rise, button, fly, belt loops, front pockets, the cuffs, pocket linings showing under the cuffs, back pockets or none, how the leg openings are cut from front, side and back), navel piercing (exact parts, colours, positions above/below the navel), band-aid (which knee, colour, angle, size), flip-flops (colour, strap), visor. Compare with the USER IMAGE and the PREVIOUS TURNAROUND: list every concrete deviation.` },
]

const FIND = {
  type: 'object',
  properties: {
    findings: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, description: { type: 'string' }, evidence: { type: 'string' }, confidence: { type: 'string', enum: ['high', 'medium', 'low'] } }, required: ['item', 'description', 'evidence', 'confidence'] } },
    colours: { type: 'array', items: { type: 'object', properties: { name: { type: 'string' }, hex: { type: 'string' }, where: { type: 'string' } }, required: ['name', 'hex', 'where'] } },
    errors_user_image: { type: 'array', items: { type: 'string' } },
    errors_previous_turnaround: { type: 'array', items: { type: 'string' } },
    numbers: { type: 'string', description: 'any measurements/targets as text (proportions lens especially)' },
  },
  required: ['findings', 'colours', 'errors_user_image', 'errors_previous_turnaround', 'numbers'],
}

phase('Extract')
const res = await parallel(LENSES.map(l => () =>
  agent(BASE + '\n' + l.text, { label: `extract:${l.key}`, phase: 'Extract', schema: FIND })
    .then(r => r ? { lens: l.key, ...r } : null)))
const got = res.filter(Boolean)
log(`extracted ${got.length}/${LENSES.length} lenses`)

phase('Synthesize')
const SYN = {
  type: 'object',
  properties: {
    spec_markdown: { type: 'string', description: 'complete design spec, organised by body area, with colours and evidence' },
    proportion_targets: { type: 'string' },
    front_edit_prompt: { type: 'string', description: 'prompt to EDIT the user image into the turnaround front view; under 1900 characters' },
    side_herleft_prompt: { type: 'string', description: 'under 1900 characters; image 1 will be the finished front' },
    side_herright_prompt: { type: 'string', description: 'under 1900 characters; image 1 will be the finished front' },
    back_prompt: { type: 'string', description: 'under 1900 characters; image 1 will be the finished front' },
    checklist_front: { type: 'array', items: { type: 'string' } },
    checklist_herleft: { type: 'array', items: { type: 'string' } },
    checklist_herright: { type: 'array', items: { type: 'string' } },
    checklist_back: { type: 'array', items: { type: 'string' } },
    open_questions: { type: 'array', items: { type: 'string' }, description: 'only things the originals truly do not show' },
  },
  required: ['spec_markdown', 'proportion_targets', 'front_edit_prompt', 'side_herleft_prompt', 'side_herright_prompt', 'back_prompt', 'checklist_front', 'checklist_herleft', 'checklist_herright', 'checklist_back', 'open_questions'],
}
const syn = await agent(BASE + `
YOUR ROLE: SYNTHESIS. Five readers extracted findings (below). Where they conflict, open the originals yourself and settle it. Then write:
1. spec_markdown: the complete corrected design spec for Taylor, by body area, with hex colours, proportions and evidence; flag clearly what was wrong before (tan lines, tuft, thigh tan, freckles, proportions, style).
2. Prompts for an image-EDIT model (Venice multi-edit: it receives reference images and a text prompt; keep each prompt under 1900 characters, plain descriptive English, no negative-prompt syntax). The front prompt edits the USER IMAGE (image 1), with original close-ups as images 2-3, into the turnaround front: keep her exact proportions, height, leg length, face and art style from image 1; apply the user decisions (no backpack, dry skin, calm face with mouth closed and the small fang, neutral standing pose with feet flat in dark plum flip-flops, plain light-grey background, glowing aqua eyes with white sclera and white four-point star) and fix the tan lines, tuft and freckles exactly per the spec. The side and back prompts will get the finished front as image 1 plus close-ups; they must say how each detail appears from that angle (orientation facts: facing IMAGE-LEFT shows HER LEFT side; facing IMAGE-RIGHT shows HER RIGHT side; in the back view HER LEFT is image-left). The image models describe things literally: say what is there, positively.
3. Per-view checklists for judges (concrete, checkable items, most important first, include proportions as checkable ratios).
FINDINGS:
${JSON.stringify(got, null, 1)}`, { label: 'synthesize', phase: 'Synthesize', schema: SYN })

return { lenses: got, synthesis: syn }
