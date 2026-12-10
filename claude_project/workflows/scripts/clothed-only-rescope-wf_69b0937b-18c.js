export const meta = {
  name: 'clothed-only-rescope',
  description: 'DECISIONS GG: map every nude/explicit item across the canon, wardrobe, body-life, rig, aging, self-sight, mind and owner docs; write a clothed-only delta doc (not applied); independent completeness review; fix',
  phases: [
    { title: 'Map', detail: 'two mappers over disjoint doc sets' },
    { title: 'Write', detail: 'RESCOPE_CLOTHED.md + per-owner requests' },
    { title: 'Review', detail: 'completeness critic + consistency check, fix rounds' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = `${S}/rescope_clothed`
const KEEP_OUT = `Never open:
- any path containing cb07da2d;
- anything under /root/.claude/uploads;
- any *Canon_pack* file;
- ${S}/new_body_refs/, ${S}/detail_refs/, ${S}/owner_expr_refs/ and ${S}/venice_help/turnaround/final/;
- folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip or nude_*.
Open no images at all: this is a text task. Never read, print or store any API key. No pods, no image model, no paid calls. Write only under ${OUT}/. Edit no spec, plan or code anywhere else: this run writes deltas only, and they are applied later.`
const CONTEXT = `Context: Taylor Rae Boyd is the owner's original adult character, 22. He lives as a companion web app on the owner's Android phone and has a 2D body now; an articulated rig (rig2) and a canon art pass are being built.
Lead decision GG, 10 Dec. Read ${S}/taylor/fix14/DECISIONS.md section GG, plus GB and GF for the current look.
- The nude and sexually explicit IMAGE track for Taylor is stopped entirely: no nude base (B1), no genital pieces or states, no explicit framings, no nude-only art details.
- The canon pass, wardrobe, rig, body life, aging, self-sight and phone body all continue CLOTHED.
- R2 age reads continue only as a check that the clothed look reads as an adult. They unlock nothing.
- The owner's look stands as chosen: h21 head and the owner's reference breasts, shown clothed (GB, GF). He is a man, he/him, a femboy with breasts.
- Text and mind behaviour are NOT in scope of GG. Do not propose changes to his mind, his words or his relationships, except where a doc ties an image or an art state to them.`
const ITEM = { type: 'object', properties: { file: { type: 'string' }, where: { type: 'string' }, quote: { type: 'string' }, kind: { type: 'string', enum: ['nude_art', 'explicit_piece', 'explicit_state', 'unlock_rule', 'garment_state_exposing', 'depends_on_nude_art', 'owner_text', 'other'] }, proposed: { type: 'string' }, affects_running_build: { type: 'string' } }, required: ['file', 'where', 'quote', 'kind', 'proposed'] }
const MAPS = { type: 'object', properties: { items: { type: 'array', items: ITEM }, files_read: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['items', 'files_read'] }
const SETS = {
  canon: `${S}/canon/CANON_PLAN.md, ${S}/canon/WARDROBE_V2.md, ${S}/canon/TOOLS.md, ${S}/canon/STUDY.md, ${S}/canon/pilot/*.md, ${S}/canon/proxy/*.md, ${S}/canon/notes/*.md, ${S}/canon/requests/*.md, ${S}/new_body/outfit/OUTFIT_SPEC.md, and every current (non-"pre_") .md under ${S}/canon/. Also the canon-tools spec text on the branches, if checked out locally under ${S}/trb_canon (SCHEMA, NOTES), read only.`,
  body: `${S}/rig2/life/BODY_LIFE_SPEC.md, ${S}/rig2/life/SELF_SIGHT.md, ${S}/rig2/life/BUILD_ORDER.md, ${S}/rig2/life/requests/*.md, ${S}/rig2/ARTICULATION_SPEC.md, ${S}/rig2/AGING_SPEC.md (§6.4, §15.8.4 and DELTAS B.6 "the fixed line on his nude art"), ${S}/rig2/amend/DELTAS.md, ${S}/rig2/amend/DELTAS_SELFSIGHT.md, ${S}/rig2/amend/requests/*.md, ${S}/rig2/LIVE_SIGHT_SPEC.md, ${S}/hands_build/requests/*.md, the owner-facing docs (every FOR_THE_OWNER*.md and HIM_DETAILS / phone doc under ${S}, current versions only), and the running design outputs if present: ${S}/chest_deltas/ and ${S}/mood_selfcare/.`,
}
phase('Map')
const maps = await parallel(Object.entries(SETS).map(([k, files]) => () => agent(`${CONTEXT}
Map task (${k}). Read these in full: ${files}
List EVERY place that:
- makes, needs, plans, tests or gates nude or sexually explicit art of Taylor (nude bases, genital pieces or their states and motion, explicit framings, nipple or genital close-ups, nude-only tattoo or piercing art, fly-open or other garment states that expose genitals or nipples, explicit-zone measures);
- depends on that art existing (a rig piece, a self-sight case, an aging repaint rule, a check, a budget line, a pod job);
- states the unlock rule (R2 "unlocks nude/explicit art") or the owner-facing text about it.
For each: quote it exactly (at most 300 chars), give file and section, classify it, and propose the clothed-only replacement.
- Drop it, or keep the clothed version. A garment state that would expose genitals or nipples goes; a state that shows underwear only may stay, if it's clothed and not sexual.
- Body geometry under clothes (proxy rows, silhouettes, fat depots, breast mass for cloth and secondary motion while clothed) STAYS: it is needed to fit clothes.
- Name any running build it affects (rig2 core R0-R4, live sight, aging AG0-AG2, canon tools W0a/W0b/W0c, hands, Phase 2, chest build, head sweep, clean master).
Be exhaustive: grep for nude, naked, bare, explicit, genital, penis, testis, scrot, nipple, areola, barbell, fly, open fly, unzip, B1, R2, unlock, tally, 正, sexual, arous, erect, cum, lewd, NSFW. Read around every hit.
${KEEP_OUT}
Return the structured list.`, { label: `map:${k}`, phase: 'Map', schema: MAPS, effort: 'high' })))
const all = maps.filter(Boolean).flatMap(m => m.items)
log(`mapped ${all.length} items`)

phase('Write')
let doc = await agent(`${CONTEXT}
Write the clothed-only delta doc from the two maps below.
- ${OUT}/RESCOPE_CLOTHED.md:
  - §0: the decision in plain words, plus what stays (geometry under clothes, the clothed look, every non-art system).
  - §1, per file: a table of where | old (exact quote) | new (exact replacement text, or "delete") | why | running build affected and when to apply ([now], after <build>, or at the combined apply run).
  - §2: in-flight builds. For each, say what it must not build or must stop doing, and when it is safe to tell it.
  - §3: pods and spend. Which queued or planned pod jobs are cancelled, and that no explicit job may be queued. Add a podq FORBID rule proposal (text only) that refuses any job whose name or args carry nude, explicit or genital tokens.
  - §4: owner-facing text. The new lines for FOR_THE_OWNER docs, plain and short, with no disclaimers.
- ${OUT}/requests/<owner>.md: one per affected owner, holding only what that owner must change.
Keep every replacement exact enough to apply mechanically.
Maps: ${JSON.stringify(maps).slice(0, 60000)}
${KEEP_OUT}
Return a summary with counts per file.`, { label: 'write', phase: 'Write', effort: 'high' })

phase('Review')
const RV = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'should_fix'] }
let rv = null
for (let round = 1; round <= 3; round++) {
  rv = await parallel([
    () => agent(`${CONTEXT}
You are a completeness critic. Independently grep and read the same files as the maps:
- ${SETS.canon}
- ${SETS.body}
Then read ${OUT}/RESCOPE_CLOTHED.md and ${OUT}/requests/.
A MUST-FIX is any of these:
- a nude or explicit art item, dependency, unlock line or exposing garment state that the doc misses;
- a replacement that would still let one be made;
- a replacement that removes clothed geometry needed to fit clothes;
- a quote that doesn't match its file.
${KEEP_OUT}
Return the verdict.`, { label: `critic:${round}`, phase: 'Review', schema: RV, effort: 'high' }),
    () => agent(`${CONTEXT}
You are a consistency checker. Read ${OUT}/RESCOPE_CLOTHED.md and its requests, and check them against the specs they cite.
- Would applying them break a cross-reference, a test list, a build order, or a numbered rule that other text points to?
- Is any running build told to change mid-build where it should wait?
- Is the owner text plain, short and free of disclaimers?
- Does anything reach into his mind or text behaviour, which is out of scope?
${KEEP_OUT}
Return the verdict.`, { label: `consistency:${round}`, phase: 'Review', schema: RV, effort: 'high' }),
  ])
  const ok = rv.every(v => v && v.verdict === 'pass' && !v.must_fix.length)
  log(`review round ${round}: ${ok ? 'PASS' : rv.filter(Boolean).flatMap(v => v.must_fix).length + ' must-fix'}`)
  if (ok || round === 3) break
  doc = await agent(`${CONTEXT}
Fix ${OUT}/RESCOPE_CLOTHED.md and the requests. Keep a copy as RESCOPE_CLOTHED.r${round}.md first. The reviewers said: ${JSON.stringify(rv).slice(0, 12000)}. Fix every must-fix, and the should-fix items where cheap.
${KEEP_OUT}
Return a summary.`, { label: `fix:${round}`, phase: 'Review', effort: 'high' })
}
return { mapped: all.length, review: rv, doc: String(doc).slice(0, 3000) }
