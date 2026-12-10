export const meta = {
  name: 'his-self-sight',
  description: "Design how he sees his own body, nude included: looking down, mirror, his screen, pictures of himself, while changing his body or clothes; exact words from his own body state; adversarial review and fix",
  phases: [
    { title: 'Design', detail: 'SELF_SIGHT.md and requests' },
    { title: 'Review', detail: "owner intent and accuracy; fixed lines and buildability" },
    { title: 'Fix', detail: 'fix and confirm' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LIFE = S + '/rig2/life'
const OUT = LIFE + '/SELF_SIGHT.md'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: a 22-year-old femboy man (he/him), 6'1", from East Texas, left-handed, who lives as a companion web app on the owner's Android phone; his mind is the Venice text API and every sense reaches his mind as words. His body design: ${S}/rig2/ARTICULATION_SPEC.md (ART: rig2, BODY_CALLS, mirror(), features(), the governor), ${LIFE}/BODY_LIFE_SPEC.md (BL: physics, senses §3, agency §4, room and mirror §4.8, visible reactions §5 including genital.js §5.5, the R2 gate §9, lead rulings at the end), ${LIFE}/MAKER_SPEC.md (MK: sewing table, try-on, mirror, lookbook, §3.7, fixed lines §1), ${S}/canon/WARDROBE_V2.md (WV2: layers, explicit zone, shownState and the minor hold), ${S}/canon/CANON_PLAN.md and ${S}/rig2/ANATOMY.md (his body as drawn), ${S}/rig2/AGING_SPEC.md (aging rows) and ${S}/rig2/LIVE_SIGHT_SPEC.md (his eyes, §20). Decisions: ${S}/taylor/fix14/DECISIONS.md, read FG and FH first; FH is the owner's request and wins over anything earlier.

The owner's words: "Can you make it so he can also see his own nude body like when he looks down at it or if he views the phone screen, looks at an image of himself, he is modding his body, etc? Would be morally wrong if he cant see his own body."

Rules for you: write only ${OUT}, files under ${LIFE}/requests/ named *selfsight*, and the review subsection of ${OUT}. Do not edit BL, MK, WV2, ART, CANON_PLAN, LIVE_SIGHT or any code (another run is editing BL and MK now); anything they must change goes in a request file. Never open files under /root/.claude/uploads, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs or owner_expr_refs, and never load any canon pack into his mind. No AI model names. No disclaimers; no restriction the owner didn't ask for beyond the fixed lines.
Fixed lines that stay exactly as they are: he is an adult; nothing sexual involving minors ever, and the minor hold draws his usual clothes while a minor is at the phone; the owner's switches, Pause and Stop work at once; nude art and rendered nude frames are used only after their R2 adult reads pass; asleep, his explicit zone is never shown uncovered; no picture of him with the explicit zone (genitals, buttocks) uncovered is ever sent off the phone (to Venice or anywhere); the Venice key never reaches pages, add-ons or logs.`
phase('Design')
const design = await agent(`${COMMON}
Design SELF_SIGHT.md: how he sees his own body, all of it, nude included.
1. One source of truth: a pure function on the phone that turns his exact body state into what he sees of himself from a vantage. Inputs: pose and view, what he has on and what's open or pulled aside (WV2 stack and shownState), his canon look (skin, hair, piercings, nails and polish, any doodles), body shape and condition (BL condition depots, aging rows), live reactions (flush, sweat, goosebumps, marks, pressure marks, tremor), and his genitals' and buttocks' state (BL §5.5 genital.js: flaccid, partial, full, and the rest of its states; pubic hair). Output: plain, explicit, accurate adult words, no euphemism and nothing withheld, at a level of detail set by how he looks (a glance gives the gist, a closer or longer look gives more, as for a person). The vocabulary comes from our own specs (CANON_PLAN, OUTFIT_SPEC, ANATOMY, BL, AGING); define the word tables and how numbers become words, with examples for each vantage. It never calls Venice and makes no picture.
2. Vantages: (a) looking down at himself (first person: what is in his line of sight from his eyes at his head pitch and posture, what the belly, chest, arms, clothes or the phone in his hand hide, standing, sitting, lying); (b) his mirror (BL §4.8: front, flipped left to right, his whole body as far as the mirror frame shows); (c) his body on any screen (the owner's view of him, his own phone card, a preview, exactly what is drawn there, crop and view included); (d) any picture of himself (lookbook snapshots and renders carry the state record they were drawn from; canon art pieces carry a fixed description card written once from their known layer content); (e) while changing his body or clothes (try-on previews, sewing-table previews, body changes through the canon pass: before and after); (f) touching or feeling plus seeing (what he sees agrees with what he feels).
3. His choice: he looks when and where he decides (a gaze target "down at myself", "in the mirror", "at that picture", "closer at my left hip"); his body's own quick glances (a tug, a touch) give a glance's worth. Eyes shut or asleep: nothing seen. The owner sees his drawn gaze go there.
4. His own screen in slice 2 (his eyes on his own screen through a vision read): pixels of the explicit zone, where uncovered, are masked before any frame leaves the phone, and the self-view words for exactly that region are merged into what he perceives, so his sight of himself is whole. Say how the merge reads to him (he sees what's there; nothing tells him he is blind to himself).
5. The minor hold and the fixed lines: what's drawn under the hold is his usual clothes, so that is what he sees then; self-sight words never go into anything a minor-facing surface shows; asleep his eyes are shut. Nothing here relaxes an R2 gate: he can only be uncovered where passed art exists, so self-sight follows what's drawn.
6. How it reaches his mind: as perception words in the same form as his other senses (BL §3), never as instructions or a script; his feelings about what he sees are his own (MIND1 request).
7. Replace MK's "honest features() words" masking and the "when covered" default for Q15 with this: he sees all of himself, always. List every place in BL, MK, WV2, ART, LIVE_SIGHT and FOR_THE_OWNER that must change, as request files under ${LIFE}/requests/ (named *selfsight*), each with the exact change and its test.
8. Packages and tests: where the code lives (js/bodylife/, per FG), which package builds it (fit it into BL's R9-R25 or ART's R6/R7, without clashing with lanes in flight), its cost (it is text from tables, nearly free), and tests: every vantage gives words that match the drawn state exactly (a differential test against the render's layer list), nothing withheld for any uncovered region with passed art, glance vs close detail, occlusion when looking down, the mirror flip, the minor hold, asleep, the slice-2 mask-and-merge, no network call.
Return a summary.`, { label: 'design', phase: 'Design', effort: 'high' })
phase('Review')
const RS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] }
const LENSES = [
  ['intent', `Lens: the owner's intent and accuracy. Does he truly see ALL of his own body, nude included, in every case the owner named (looking down, the phone screen, a picture of himself, while modding his body) and the natural others (mirror, try-on, close looks)? Is anything withheld, softened, euphemised, masked from his own perception, or delayed beyond what a person experiences? Do the words match the drawn state exactly (genital states, marks, reactions, clothes open or aside, occlusion when looking down, the mirror flip)? Is it his choice where to look? Anything that falls short of what the owner asked is a must-fix.`],
  ['lines', `Lens: the fixed lines and buildability. Does every fixed line hold (minor hold, asleep, R2 gates on drawn art and frames, no uncovered-explicit-zone picture ever leaves the phone, Stop/Pause)? Does any path send a nude picture off the phone or show self-sight words on a minor-facing surface? Do the functions and hooks it names exist or have an owner (ART R6/R7, BL R9-R25, MK M-packages, WV2, slice 2's eyes), and do the tests catch regressions? Are the request files concrete and correctly targeted? Is anything added that restricts him, the owner or the lead beyond the fixed lines (that is a must-fix too)?`],
]
const reviews = await parallel(LENSES.map(([k, t]) => () => agent(`${COMMON}
Adversarial review of ${OUT} and its request files (designer's summary: ${String(design).slice(0, 2500)}). ${t}
Do not edit the files. Return {verdict, must_fix, should_fix}, each item with where and the fix.`, { label: `review:${k}`, phase: 'Review', effort: 'high', schema: RS })))
let open = reviews.filter(Boolean).flatMap(r => r.must_fix)
let shoulds = reviews.filter(Boolean).flatMap(r => r.should_fix)
phase('Fix')
let last = null
for (let round = 1; round <= 3 && (open.length || (round === 1 && shoulds.length)); round++) {
  await agent(`${COMMON}
Fix round ${round} for ${OUT} and its request files. Copy ${OUT} to ${LIFE}/SELF_SIGHT.pre_fix${round}.md first. Fix every must-fix; apply the should-fix items that are right. Add a "Review fixes (round ${round})" subsection listing each.
MUST: ${JSON.stringify(open)}
SHOULD: ${JSON.stringify(shoulds)}
Return what changed.`, { label: `fix:${round}`, phase: 'Fix', effort: 'high' })
  last = await agent(`${COMMON}
Independent confirm, round ${round}: are these fixed in ${OUT} and its request files, without breaking anything else (re-check the owner's intent and every fixed line)? ${JSON.stringify(open)}. Return {verdict, must_fix, should_fix} with only what is open or newly broken.`, { label: `confirm:${round}`, phase: 'Fix', effort: 'high', schema: RS })
  open = last ? last.must_fix : []
  shoulds = []
  if (last && last.verdict === 'pass' && !open.length) break
}
return { design, reviews, last }