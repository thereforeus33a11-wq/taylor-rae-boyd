export const meta = {
  name: 'taylor-tan-freckle-research',
  description: 'Research how real tan lines and body freckles (especially on the buttocks) look and form, verify every claim against sources, measure how the original comic draws them, and turn it into exact rendering rules for Taylor',
  phases: [
    { title: 'Research', detail: 'tan physiology, freckle dermatology, real-world garment tan lines, the original comic pages' },
    { title: 'Verify', detail: 'each report checked claim by claim against its sources (or re-measured)' },
    { title: 'Synthesize', detail: 'verified findings into rules for her four views, audited against the current art' },
    { title: 'Critique', detail: 'completeness and accuracy critic' },
    { title: 'Finalize', detail: 'apply the critique; user summary' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const R = `${S}/taylor/research`
const SPEC = `${S}/taylor/fix14/taylor_spec_before_v14.md`
const DEC = `${S}/taylor/fix14/DECISIONS.md`

const HER = `
## Who this is for
Taylor is the user's own original adult comic character: 21, white, 5'7" (170 cm), lean and athletic, long sun-bleached blonde hair, heavy freckles, a deep tan with hard tan lines. She is a bike courier in small-town Texas, outdoors in the sun all day on a bicycle, in a fitted white cotton crop tee with short sleeves (rides up, stomach often bare), very short frayed blue denim cutoffs with a button fly, red fingerless gloves, a red visor and flip-flops. Her own canon also says she tans on purpose ("hours horizontal in deliberate heat, product from the drugstore aisle... you check the lines the way a pilot checks instruments") and that her hard tan lines come from "a sports bra and denim shorts"; the comic pages instead show a T-shirt tan on her upper body. Which one wins is the user's open question: describe how BOTH would really look, do not decide it.
The user's request now: "Look up, research actual tanlines to correctly get em right on her. Same with her freckles on her butt." Earlier the user said: "her freckles look off. They lay on her lower buttocks but not the rest of it? Seems odd. On humans, naturally it doesnt do that." The user also decided her bare hands are fully tan (no glove tan): take that as given.
The art is a turnaround sheet (front, back, her-left and her-right profiles), each clothed and bare (nude, adult art; the bare images show the tan lines and freckles on all skin). Images are about 1664x2496 px with the figure about 2300 px tall, so 1 px is roughly 0.75 mm on her body.`

const WEB = `Web access: curl and other shell downloads are blocked in this container. Load the WebSearch tool with ToolSearch (query "select:WebSearch") and use it; use mode "extended" for anything not answered by a standard search. Prefer dermatology and photobiology sources (peer-reviewed papers, textbooks, DermNet, AAD, NIH/PubMed, sunscreen/textile UPF testing), then reputable beauty, fitness and cycling sources for appearance descriptions, then artists' tutorials. Keep each source's URL. Keep searches and wording clinical and non-explicit; you do not need explicit images.`

const REPORT = { type: 'object', properties: {
  claims: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, claim: { type: 'string' }, detail: { type: 'string', description: 'numbers, ranges, mechanisms' },
    sources: { type: 'array', items: { type: 'string' } }, confidence: { type: 'string', enum: ['high', 'medium', 'low'] } },
    required: ['id', 'claim', 'sources', 'confidence'] } },
  key_urls: { type: 'array', items: { type: 'string' }, description: 'the 5-12 most important pages for checking these claims' },
  rendering_implications: { type: 'string', description: 'what this means for drawing her, concretely' },
  open_questions: { type: 'string' } },
  required: ['claims', 'rendering_implications'] }

const VERDICT = { type: 'object', properties: {
  checked: { type: 'array', items: { type: 'object', properties: {
    id: { type: 'string' }, verdict: { type: 'string', enum: ['confirmed', 'partly', 'refuted', 'unverifiable'] },
    note: { type: 'string' }, source: { type: 'string' } }, required: ['id', 'verdict'] } },
  extra_findings: { type: 'string' } },
  required: ['checked'] }

const TOPICS = [
  { key: 'tan-physiology', web: true, ask: `HOW TAN LINES FORM AND WHAT THEY LOOK LIKE, physically.
- Melanogenesis: immediate pigment darkening vs delayed tanning, how long a tan takes to build and fade, why repeated exposure makes deep, stable lines.
- What sets the sharpness of the edge: garment fit and movement, how often the garment sits in the same place, skin folds; typical width of the transition zone in mm for a tight garment (sports bra, cycling shorts) vs a loose or moving one (T-shirt sleeve, denim cutoffs that ride up while pedalling or sitting). Is there a gradient, and what profile (abrupt step, short ramp)?
- UV transmission (UPF) of fabrics: dry white cotton T-shirt jersey vs denim vs nylon/elastane sports bra; what that means for how pale the covered skin stays under each (a white tee lets some sun through, so skin under it tans partly).
- Colour: how tanned and never-tanned skin differ for a fair, freckle-prone person who tans deeply (hue, value, saturation, warmth; translucency, visible veins, pinkness of untanned skin), typical contrast; the edge itself (any redder or darker rim from sunburn or friction, peeling); how shading and form light behave across a tan line on a curved surface (the light and shadow pattern continues, only the base colour changes).
- Cyclists' tans specifically (the "cyclist tan": shorts and jersey lines, glove lines, sock lines) and how a courier's riding posture exposes skin (back of the thighs, lower buttocks when bent over, lower back when the top rides up).
- Fading and maintenance (exfoliation, lines blurring over weeks), sunbed vs sun.` },
  { key: 'freckles', web: true, ask: `BODY FRECKLES, dermatology.
- Ephelides vs solar lentigines vs naevi (moles): appearance, size in mm, colour range, shape and border, how they cluster or merge, seasonal change.
- Cause: genetics (MC1R and others) plus UV. Are freckles limited to sun-exposed skin? How many appear on habitually covered skin (buttocks, under a bra, under shorts) in a heavily freckled person? Is the density a function of cumulative exposure, and is the boundary between exposed and covered skin sharp or gradual? Do freckles line up with tan lines, or does their density fade gradually across them?
- Typical body distribution for heavily freckled fair people: face, shoulders, upper back, upper chest, arms, hands, legs (which faces of the leg), hips, buttocks; densest sites; what is sparse.
- How freckles look on tanned vs untanned skin (contrast, colour), and on an area with deliberate sunbathing (lower buttocks exposed by very short shorts).
- Numbers: densities per cm2 where any study gives them, size distributions, colour (ideally sRGB-ish ranges or descriptions).
- Address the user's point head-on: is a freckled lower buttock crescent with almost no freckles above it natural or not, and what does a natural distribution over the whole buttock look like for someone who wears very short shorts outdoors every day?` },
  { key: 'garment-tan-shapes', web: true, ask: `REAL-WORLD TAN LINE SHAPES for HER garments, from photographs and descriptions (beauty, fitness, cycling, beach, dermatology).
For each, describe the shape, where exactly it sits on the body (seen from the front, back and side), its edge, its contrast, and how it changes when the garment shifts:
- very short denim cutoffs: the leg-opening line on the front of the thighs, on the buttocks (where it sits relative to the gluteal fold; the lower buttock crescent below a short hem), on the hip; the waistband line (and the low-rise case), the button-fly area; what riding a bike or sitting does to it (does it make a band, a blur, two lines?);
- short-sleeve fitted T-shirt or crop tee: the "farmer's tan" on the upper arm, the neckline, the cropped hem on the stomach and lower back;
- a sports bra (common back styles: racerback, scoop, straps), as the alternative upper-body tan;
- flip-flops (the Y strap and the toe post), fingerless gloves (for context only: the user decided she has none), a visor (does it leave any line on the face or forehead?);
- a band-aid worn for a long time on the thigh (does it leave a small pale patch under it?);
- the "pale band peeking out" effect: when the garment worn now sits differently from the garment she tanned in, a thin pale strip shows beside its edge; when that happens and how wide.
Give concrete positions in body terms (cm from landmarks) so they can be drawn.` },
  { key: 'comic-originals', web: false, ask: `HOW THE USER'S ORIGINAL COMIC PAGES DRAW HER TAN LINES AND BODY FRECKLES (ground truth for style; "always go back to the OG images").
Files in ${UP}/: pages 9a2d88df (p1, 2459x4322), 33a7fbe2 (p2), f0e82b9e (p3), and the user's close-ups cut from them: 12798f63, e588cf40, 7570699c, 3401617f, dbcb6747, eb06e4b5, 682ff3a1, c59e6b45, 6df88b20 (bike), e0ecdde0, 54c7567f. NEVER open cb07da2d.
Look at each image (Read tool) and measure with Python (PIL, numpy; work in ${R}/og/):
- every place a tan line or pale skin is visible: where it sits, the edge width in px and as a fraction of the figure's head height, sampled colours (tan, pale, edge) as hex, how the shading crosses it;
- every place body freckles show (especially the buttocks close-ups dbcb6747, 54c7567f, 3401617f): where, how dense (dots per area), dot size in px and relative to head height, colour hex range, shape, clustering, how density changes toward the shorts' edge;
- what the comic does that matches real skin and what is stylization.
Also read the design spec's tan and freckle sections (${SPEC}, sections 7, 8, 8b) and say where the spec's numbers disagree with your measurements.` },
]

phase('Research')
const results = await pipeline(TOPICS,
  t => agent(`You are a careful researcher. ${HER}
${t.web ? WEB : ''}
Your topic: ${t.ask}
Write your full report with sources to ${R}/${t.key}.md (create the folder), and return it as structured claims (each claim with its own sources; say plainly when something is your inference rather than sourced).`, { label: `research:${t.key}`, phase: 'Research', schema: REPORT }),
  (rep, t) => {
    if (!rep) return null
    if (!t.web) return agent(`You independently re-check a measurement report on the user's original comic pages. ${HER}
The report (claims): ${JSON.stringify(rep.claims).slice(0, 14000)}
Files are in ${UP}/ (NEVER open cb07da2d). Re-measure every numeric claim yourself with your own Python in ${R}/og_check/ (do not reuse the first agent's scripts), look at the images, and mark each claim confirmed / partly / refuted with your own numbers. Add anything important the report missed.`, { label: 'verify:comic-originals', phase: 'Verify', schema: VERDICT }).then(v => ({ topic: t.key, report: rep, verdict: v }))
    return agent(`You are a skeptical fact-checker. For each claim below, read the cited pages (and the key URLs) with WebFetch and decide whether the sources really say it: confirmed, partly (say what is off), refuted, or unverifiable (page unreachable or silent). Default to unverifiable rather than confirmed when unsure. Numbers must match the source.
Claims: ${JSON.stringify(rep.claims).slice(0, 14000)}
Key URLs: ${JSON.stringify(rep.key_urls || [])}
Add any important finding the sources contain that contradicts or refines the claims.`, { label: `verify:${t.key}`, phase: 'Verify', schema: VERDICT, agentType: 'web-fetch' }).then(v => ({ topic: t.key, report: rep, verdict: v }))
  })

const done = results.filter(Boolean)
log(`${done.length}/${TOPICS.length} topics researched and checked`)

phase('Synthesize')
const synth = await agent(`You turn verified research into exact rendering rules for Taylor's art. ${HER}

Research reports (full text in ${R}/*.md) with the fact-checkers' verdicts:
${done.map(d => `### ${d.topic}\nREPORT: ${JSON.stringify(d.report).slice(0, 9000)}\nVERDICT: ${JSON.stringify(d.verdict).slice(0, 5000)}`).join('\n\n')}

Use only confirmed or partly-confirmed claims (with their corrections), clearly marked inference where you must reason beyond them. Then read the current art rules (${SPEC} sections 7, 8, 8b, 9, 10; ${DEC} all of it, especially B, C, H3, I) and look at the current art: ${S}/taylor/fix13/<view>/clothed_v13.png and bare_v13.png for front, back, herleft, herright, plus the newest v14 work if any exists (${S}/taylor/fix14/<view>/ : *_v14a.png, stages/). Crop and zoom with Python as needed (work in ${R}/audit/).

Write:
1. ${R}/TAN_FRECKLES.md: the verified findings, organized (tan formation and edge, fabric UV, colour, garment shapes, freckle biology and distribution), every point with its source, and a section reconciling reality with the comic's style.
2. ${R}/RULES_J.md: the rules for her, in drawing terms at our scale (px and colours), for every tan line and every freckle field:
   - For each garment line (shorts leg openings front, back and sides; waistband and button fly; crop-tee sleeves, neckline and hem; flip-flop straps; band-aid; visor; hands are fully tan by the user's decision): exact position by landmarks per view, the edge profile in px (and whether a thin pale band peeks out beside the clothed garment), the contrast and colours of tanned vs covered skin (derive her actual hexes from the comic's measured colours), sunburn or rim effects if real, how form shading crosses it.
   - Upper body: two variants, A = the comic's crop-tee/T-shirt tan, B = the docs' sports-bra tan (say which bra back style fits her and why), fully specified, so either can be applied once the user chooses.
   - Freckles: a density map over her whole body as a function of sun exposure (so it is natural), with numbers (dots per 100 px2 or per cm2 at our scale), size and colour ranges, clustering, and specifically the buttocks: what a natural field looks like over the whole of each cheek for someone in very short cutoffs outdoors daily, how it changes across the shorts' tan line (gradual, not a band), and how much there is on the covered part. Hips and thighs too (her docs say scattered freckles on shoulders, hips and thighs).
   - An audit table: what the current v13/v14 art does now for each item, and the exact change needed.
Keep the user's earlier decisions unless the research shows they are physically wrong, and if so say so plainly as a question for the user rather than overriding them.`, { label: 'synthesize', phase: 'Synthesize' })

phase('Critique')
const crit = await agent(`You are a demanding critic of a research-to-art rules document for Taylor's turnaround. ${HER}
Read ${R}/TAN_FRECKLES.md and ${R}/RULES_J.md, the research reports and verdicts in ${R}/ (and ${R}/og, ${R}/og_check), the current rules ${DEC} and ${SPEC} (7, 8, 8b), and look at the current art in ${S}/taylor/fix13/ and ${S}/taylor/fix14/.
Find: rules not backed by a verified source or a measurement (or presented as fact when they are inference); contradictions with the research, with the comic originals, or with the user's explicit decisions; anything missing (any garment edge or skin area not covered in any view; the profiles; the soles and palms; the inner thighs; the lower back; the breasts in the bare front; the visor shade on the face; the band-aid; how freckles look ON the tan vs on pale skin); anything not drawable or ambiguous (no numbers, no landmarks); anything that would bring back past mistakes listed in ${DEC} (flat beige panels, sticker ovals, double bands, stair-steps, dotted arcs along outlines, dust or pepper specks, a density edge on a hem line). Also judge whether the rules really answer the user's two requests. List each problem with the fix.`, { label: 'critic', phase: 'Critique' })

phase('Finalize')
const fin = await agent(`Finalize Taylor's tan line and freckle rules. ${HER}
The critic's findings:
${String(crit).slice(0, 16000)}
Read ${R}/TAN_FRECKLES.md and ${R}/RULES_J.md, check each critic point against the research and the images, fix the documents (keep the same files), and keep a changelog at the end of RULES_J.md. Then write ${R}/USER_SUMMARY.md: a short plain-language summary for the user (no jargon, short sentences, bullets, sources as short named links): what real tan lines look like and why, what real freckles on the body and buttocks do and why, what that means for Taylor's art (what changes from the current images), and any point where reality and their earlier decisions or the comic disagree, as a clear question. Return the USER_SUMMARY.md text followed by a list of every change RULES_J asks for, per view.`, { label: 'finalize', phase: 'Finalize' })
return { topics: done.map(d => ({ topic: d.topic, claims: d.report.claims.length, verdicts: (d.verdict && d.verdict.checked || []).reduce((a, c) => (a[c.verdict] = (a[c.verdict] || 0) + 1, a), {}) })), final: fin }