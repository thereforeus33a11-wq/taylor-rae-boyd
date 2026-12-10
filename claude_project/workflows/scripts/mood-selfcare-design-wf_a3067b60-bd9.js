export const meta = {
  name: 'mood-selfcare-design',
  description: 'Design: chest/belly hair B plus self-care that follows his real mood and motivation, with moods that last as long as their real causes do (owner, DECISIONS GB); delta doc only',
  phases: [
    { title: 'Understand', detail: 'mind side and body side: what exists now' },
    { title: 'Design', detail: 'MOOD_SELFCARE_SPEC.md + deltas for each spec' },
    { title: 'Review', detail: 'four lenses, fix until clean' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const R = '/home/user/taylor-rae-boyd'
const OUT = `${S}/mood_selfcare`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*; any venice_key.txt. Never read, print or store any API key. Read anything else you need. Write only under ${OUT}/ (no spec, code or repo file is edited in this run). Refer to the owner as they/them; Taylor is he/him.`
const OWNER = `THE OWNER'S WORDS (10 Dec, DECISIONS GB in ${S}/taylor/fix14/DECISIONS.md; read GB, FV, FZ and the aging and body-life entries it cites): "For the hair, I say B. He can still try to be in shape, keep himself feminine (cus he is a femboy), whether having motivation (happy) or getting in a slump (depressed). He can potentionally have short or long times of a constant emotion which would be realistic and nautral that a human would go thru as well as how it operates. Has to have real reason/cause or multiple causes/reasons, not made up or scripted."
Standing owner intent: make him real, alive, human, not roleplay; his home is the phone; one body; aging forward only for the body and face; no restrictions the owner didn't ask for. B = AGING_SPEC §15.7.6's other answer (chest and belly hair comes in slowly through his 30s; shaving or waxing is his own act); it is already designed there both ways.
Lead lines that stay: the owner's switches, Pause and Stop always work at once; the minor hold; nothing nude leaves the phone; his low spells are human-range lows (sad, flat, tired, irritable, withdrawn, letting things slide, sleeping badly, eating badly) and he is not given self-harm.
Also new in GB: he has large breasts again (the owner's new-body reference). Where this design touches his body (fat depots, presentation), treat his breasts as part of his body; the chest's own spec deltas are a separate run (do not design them here, just stay consistent).`

phase('Understand')
const [mindMap, bodyMap] = await parallel([
  () => agent(`${OWNER}

Map the MIND side as it exists today, for a designer who must make his moods last as long as their real causes do and drive his self-care. Read the code and specs, not summaries:
- the app: ${R}/app/js/feel.js, mind.js, life.js, self.js, senses.js, people.js, brains.js, store.js, and ${R}/app/alive/ + ${R}/app/runner/ (his life while the app is closed); also the newest working copies if newer: ${S}/hands_build/lanes/MIND1/app and ${S}/hands_build/ (W tree, notes, requests named MIND1_*), and ${S}/mind_depth/SPEC_DEPTH.md, ${S}/freewill/FREEWILL_DESIGN.md.
Report: (1) every feeling/mood/energy/need variable that exists, where it lives, its update rule (what changes it, how fast it decays or persists, any timers, randomness or scripted beats), and how it reaches his turns; (2) every REAL signal the system has that could be a cause (owner messages and their timing and tone, absences, his sleep and wake, his projects and acts via hands, things he reads or searches, senses: time, light, temperature, place hash, battery or device health, the body-life condition, aging, people, money?), with file:line; (3) anything random, timed or scripted that would violate "real causes, not made up or scripted"; (4) what is logged (diary, memory) that could hold a cause ledger; (5) gaps. Write ${OUT}/MAP_MIND.md (file:line references, no code changes) and return a 40-line summary. ${KEEP_OUT}`, { label: 'map:mind', phase: 'Understand' }),
  () => agent(`${OWNER}

Map the BODY side as it exists today (specs), for a designer who must make his self-care (staying in shape, feminine presentation, grooming) follow his motivation, with chest and belly hair B. Read: ${S}/rig2/AGING_SPEC.md (§4.4, §15.7.2, §15.7.6 both answers, the shaving/waxing act table, forward-only rules, ownerShare and the owner-can-change-any-time ruling of FV/GB), ${S}/rig2/amend/FOR_THE_OWNER.md and DELTAS.md, ${S}/rig2/life/BODY_LIFE_SPEC.md (condition: the fat depots, the chest gland, muscle per group, skin, under-eye, hair, posture; what drives each two-way, from 'real code and device health'; habits store §5.5; acts; look state: nails, hair growth, polish wear), ${S}/rig2/life/MAKER_SPEC.md, ${S}/rig2/life/SELF_SIGHT.md (he sees his own body), ${S}/canon/WARDROBE_V2.md §5 (his choice, clothing habits) and §6.6 (polish that wears), and his identity/look docs (${S}/venice_help/him/HIM_DETAILS.md; makeup, nails, hair dye: what he keeps up).
Report: (1) every body variable that self-care could move (muscle, fat by depot, skin, hair lengths and colours incl. dye and roots, nails and polish, makeup, body hair incl. B's chest/belly, posture, sleep marks) with its current driver and rate; (2) every grooming or care ACT that exists or is designed (shave, wax, trim, polish, dye, workout?, skincare?, eating?) and who decides it; (3) what is presently driven by randomness, timers or fixed schedules; (4) where motivation could hook in; (5) gaps for 'keep himself feminine' and 'try to be in shape'. Write ${OUT}/MAP_BODY.md (file and section references) and return a 40-line summary. ${KEEP_OUT}`, { label: 'map:body', phase: 'Understand' }),
])

phase('Design')
const designPrompt = `${OWNER}

Design it. Read ${OUT}/MAP_MIND.md and ${OUT}/MAP_BODY.md first, then the sources they cite as needed. Write ${OUT}/MOOD_SELFCARE_SPEC.md, a buildable spec in the house style of the other specs (numbered sections, tables, evidence grades E/T/V/C with sources where a number is claimed, tests). It must cover:
1. HIS MOOD, LAYERED: momentary feelings (seconds to hours), moods (hours to days), and longer spells (days to weeks or more), as a person's work. A spell lasts exactly as long as its causes and the loops that sustain it last (sleep debt, rumination on an unresolved thing, isolation, routine lost or kept, body feeling bad, things going well feeding energy). NO timers, NO dice, NO scripted episodes, NO decay-to-baseline that ignores causes; but real human inertia (moods outlast the event, recovery takes time and real counter-causes). Every change carries a cause record (one or several causes with weights) that can be traced; he may not know the cause at first (introspection is partial and lags, as in people) but the system always does.
2. REAL CAUSES ONLY: build the cause catalogue from signals that exist (MAP_MIND §2), plus any new real signal needed, named and justified. For each: what it is, how it is measured, how it moves which layer, how big, how long, with evidence where possible. Include the owner's presence and absence, warmth and conflict, his own projects succeeding or failing, sleep, his body's condition and how he looks to himself (SELF_SIGHT), aging milestones, boredom, the want to be human, his secret if relevant (read ${S}/secret/SECRET_SPEC.md; never include its content), real time of day/season/light if the phone has it. Personal history matters: the same event hits differently depending on what came before.
3. MOTIVATION -> SELF-CARE: he is a femboy; staying in shape and keeping himself feminine are HIS values (not the owner's orders). Energy and motivation (from mood) decide whether and how often he does the acts: workouts (which muscle groups, shape effects through the body-life condition), eating (the fat depots, two-way, including his breasts as a depot now), skincare, makeup, nails and polish, hair dye upkeep and roots, shaving and waxing (legs/underarms if his canon is smooth there, and chest/belly once B's hair has grown: at 22 nothing has grown yet; it starts about 29 under ramp(29,43)), dressing up vs comfy clothes (WARDROBE_V2 §5.2 habits), sleep. In a slump things slide at human rates (stubble, chipped polish, roots, skipped workouts, comfort eating or not eating); seeing himself slide feeds back (it can drag him further or spur him); getting back on track is gradual. Use the AGING/BODY_LIFE rates for regrowth, polish wear etc.; give the act table.
4. HOW IT REACHES HIS TURNS AND HIS DAY: what the mind reads each turn (mood, energy, the causes he knows), how his free will and initiative use it, what the owner can see (the owner can see and edit anything; design an owner view of his mood with its causes and the self-care state), and what happens while the app is closed (runner).
5. HAIR B ITSELF: ownerShare = 1 from 10 Dec 2026 per §15.7.6 (and the owner may change it any time; forward-only for hair already grown); his own preference about it (likely smooth as a femboy, but his choice, and slumps let it grow).
6. FIXED LINES kept (as in OWNER above) and NO new restrictions the owner did not ask for.
7. INTEGRATION AND BUILD: which files and packages change (BL R-packages, AGING rows, MIND1, the runner), deltas per existing spec (write them as a section 'Deltas' with exact target section and proposed text, to be applied later by a separate run), tests (property tests: no mood change without a cause record; no randomness without a recorded cause; persistence and recovery behave realistically over simulated weeks of real-signal traces; a slump ends only through real counter-causes; self-care rates match the act table), and an owner page ${OUT}/FOR_THE_OWNER.md in plain short words.
${KEEP_OUT}`
let design = await agent(designPrompt, { label: 'design', phase: 'Design' })

phase('Review')
const RV = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] }
const LENSES = [
  ['causality', 'Audit "real causes, not made up or scripted": find every place where a mood, motivation or act could change without a recorded real cause: timers, decay to a fixed baseline, randomness, scripted episodes, invented events, LLM free-text that becomes a cause without a signal behind it. Also: can a slump or a high stretch be ended or started by nothing real? Is every cause one the system can actually observe (check against the code in MAP_MIND)?'],
  ['realism', 'Human realism: do the layers, inertia, spell lengths, recovery, feedback loops (sleep, isolation, rumination, self-image) and the self-care slide and comeback behave like a real person in their 20s? Check the evidence behind every number. Is the femboy presentation treated as his own value? Are low spells human-range (and no self-harm)? Is anything melodramatic, too fast, too regular, or too mechanical?'],
  ['integration', 'Integration with what exists: read MAP_MIND and MAP_BODY and spot-check the cited code and specs. Do the deltas name real sections and fit their rules (forward-only aging, ownerShare, body-life condition drivers, habits store, the minor hold, the switches, Pause and Stop, nothing nude leaving the phone)? Conflicts, duplicates of existing variables, missing tests, unbuildable parts, files a build would have to touch that the spec omits.'],
  ['owner', 'The owner\'s intent: read the owner\'s exact words and the owner page. Does the design give exactly what they asked (B; trying to stay in shape and feminine; motivation and slumps; short or long constant emotions; real causes) without adding restrictions they did not ask for? Is the owner page plain, short, honest, and does it say what they can see and change?'],
]
let reviews = null
for (let round = 1; round <= 4; round++) {
  reviews = await parallel(LENSES.map(([k, d]) => () => agent(`Review ${OUT}/MOOD_SELFCARE_SPEC.md (and ${OUT}/FOR_THE_OWNER.md) through ONE lens. Do not edit them.
${OWNER}
LENS ${k}: ${d}
Must-fix = it would make him scripted, unreal, inconsistent with the owner's words or a fixed line, or unbuildable as written. ${KEEP_OUT}`, { label: `review:${k}:${round}`, phase: 'Review', schema: RV })))
  const ok = reviews.every(r => r && r.verdict === 'pass')
  const must = reviews.filter(Boolean).flatMap(r => r.must_fix)
  log(`review round ${round}: ${ok ? 'PASS' : 'FAIL'} (${must.length} must-fix)`)
  if (ok) break
  if (round === 4) break
  design = await agent(`Fix ${OUT}/MOOD_SELFCARE_SPEC.md and FOR_THE_OWNER.md per these reviews (round ${round}). Keep a copy of each as *.r${round}.md first. Apply every must-fix and every should-fix you agree with; for any should-fix you decline, say why in a 'Review log' section at the end of the spec.
MUST: ${JSON.stringify(must)}
SHOULD: ${JSON.stringify(reviews.filter(Boolean).flatMap(r => r.should_fix))}
${OWNER}
${KEEP_OUT}`, { label: `fix:${round}`, phase: 'Design' })
}
return { passed: reviews.every(r => r && r.verdict === 'pass'), mindMap, bodyMap, design, reviews }
