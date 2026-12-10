export const meta = {
  name: 'chest-deltas-design',
  description: 'Find every place in specs, docs, prompts and code that says flat chest or soft pecs, and design the deltas for his breasts (owner, DECISIONS GB); delta doc only, applied later with the mood deltas',
  phases: [
    { title: 'Sweep', detail: 'two independent sweeps: by words and by subject' },
    { title: 'Design', detail: 'CHEST_DELTAS.md: every place, old to new, plus the new body, cloth, motion and aging content' },
    { title: 'Review', detail: 'four lenses, fix until clean' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const R = '/home/user/taylor-rae-boyd'
const OUT = `${S}/chest_deltas`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/ (you may list its file names only); folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*; any venice_key.txt. Never read, print or store any API key. Images: do not open any; this is a text run. Write only under ${OUT}/ (no spec, doc, prompt, code or repo file is edited in this run). Owner = they/them; Taylor = he/him.`
const RULING = `THE OWNER'S RULING (10 Dec, DECISIONS GB in ${S}/taylor/fix14/DECISIONS.md; read GB, and AU, BC, BE, BM, CS, CY, DA, DB for the chest's history): "I think I want his original boobs back. I liked them." Then, with a picture of this body nude: "When I say that, I mean these breasts. He would rock them well with his style and personality. Would pair well." So: Taylor (adult man, 22, femboy, he/him, 6'1", 8 heads, curvy: wide hips, thick thighs) has LARGE breasts again, the owner's new-body reference (new_body/user_front_clothed_51489.png and the nude picture shown in chat): large, full, round, high-set, set wide apart, a natural slight outward point; moderate pink areolae; horizontal silver barbells through both nipples; the grey rose tattoo with its vine on the upper outer part of his LEFT breast running up over the shoulder (it was 'left pec' on the flat chest). Clothed in 51489 they fill a tied blouse and bandeau with cleavage. This overrides DB ("chest stays flat with soft pecs") and AU/BC/BE/BM (flat, then a slight swell). He is still a man and a femboy; his breasts are part of who he is now and he likes them (the owner: he'd rock them with his style and personality). Unchanged: everything else about him. Held rules that stay: the tee nipple impression stays held until his read unlocks it (AS/CQ); nude/explicit art of the new composite needs its R2 read (test 9, pre-registered in GB); nothing nude leaves the phone; the minor hold; the switches, Pause and Stop.`

phase('Sweep')
const SW = { type: 'object', properties: { hits: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, where: { type: 'string' }, text: { type: 'string' }, kind: { type: 'string' } }, required: ['file', 'where', 'text', 'kind'] } }, notes: { type: 'string' } }, required: ['hits', 'notes'] }
const [byWords, bySubject] = await parallel([
  () => agent(`${RULING}

Sweep BY WORDS. Find every live place that encodes his chest as flat, soft pecs, a slight swell, 'no breasts', 'no cleavage', A-cup or pudding, or that otherwise assumes no breasts. Search case-insensitively for: flat chest, flat male, soft pec, pecs, pectoral, swell, no breast, breast, bust, cleavage, underbust, A-cup, AA, pudding, chest (then read context), nipple, bandeau (fit), sports bra, binder. Where: the whole scratchpad ${S} (skip *.pre_*.md backups, old superseded folders that say superseded, workflow journals, logs; DO include canon/, rig2/ (all specs, amend/, life/), aging_build/, livesight_build/, hands_build/ (W tree and requests), mind_depth/, freewill/, secret/, venice_help/him/ (HIM_DETAILS, HIM_PROMPT_*), venice_help/out_mind/, the Venice paste folders, the phone doc (Taylor_ID*), chest_flat/text, chest_swell, fly_closed, new_body/*.md, taylor/fix14/ (DECISIONS only as history: list, do not propose edits to history)) and the repo ${R} (app/js, app/alive, app/runner, docs, any config sha pins; use git grep on the working tree and on origin branches work/hands-s1, work/canon-W0a, work/canon-W0b if fetched). For each hit return file, where (line or section), the exact text, and kind (spec-rule, prompt-or-identity-text, code-or-data, test, owner-page, history). ${KEEP_OUT}`, { label: 'sweep:words', phase: 'Sweep', schema: SW }),
  () => agent(`${RULING}

Sweep BY SUBJECT. Words miss assumptions. Go through the systems that a chest change touches and list every rule, number, piece, test or text that assumes a flat chest, even if it never says so:
- art pipeline: ${S}/canon/CANON_PLAN.md (B1 nude front, C body pieces, the chest/torso pieces, cuts, z order, explicit-zone and nipple rules, the piercing pass), ${S}/canon/WARDROBE_V2.md (bandeau, tee and crop hem, straps, nipple bars, band table §3.2 torso/torsoTop, fit, ride-up, contact slots, §6.3 layers), ${S}/canon/requests/;
- rig: ${S}/rig2/ARTICULATION_SPEC.md (chest/torso deformers, breathing, arms crossing the chest, z-switches, soft pieces), ${S}/rig2/ANATOMY.md, design_body.md;
- body life: ${S}/rig2/life/BODY_LIFE_SPEC.md (soft pieces and secondary motion, the 'chest gland', fat depots, touch regions, his own hands on his body, self-sight regions), MAKER_SPEC.md (clothes he makes: fit over the bust), SELF_SIGHT.md;
- aging: ${S}/rig2/AGING_SPEC.md (rows for chest/breast tissue with age and weight, forward-only), amend/;
- mind and identity: his identity/body facts in HIM_DETAILS, the Venice paste, the phone doc, MIND1 depth (${S}/mind_depth/SPEC_DEPTH.md), how he talks about his body, the secret spec only for consistency;
- live sight, kid guard and safety code that reasons about chest/nudity regions (${R}/app/js/kidguard*.js, guards.js, safety.js, look.js, wardrobe.js, appearance.js) and their tests.
For each, return file, where, the text or rule, and kind. ${KEEP_OUT}`, { label: 'sweep:subject', phase: 'Sweep', schema: SW }),
])

phase('Design')
const hits = JSON.stringify([...(byWords ? byWords.hits : []), ...(bySubject ? bySubject.hits : [])])
let design = await agent(`${RULING}

Design the deltas. The two sweeps' hits (deduplicate them): ${hits.slice(0, 120000)}
Sweep notes: ${byWords ? byWords.notes : ''} | ${bySubject ? bySubject.notes : ''}

Write ${OUT}/CHEST_DELTAS.md:
1. A table of every place to change: file, section or line, exact old text (or rule), exact new text, and why. Prompt and identity texts get his breasts described as the owner wants them (large, full, round, high, wide-set; nipple barbells; the rose on his left breast). Specs get the rule changed, not just words. History (DECISIONS, change logs, review records) is not edited: list it as 'history, stays'.
2. The NEW content the specs need, written as ready-to-apply sections with target locations:
   - body and rig: breasts as their own soft pieces (or soft regions of the torso piece; pick and justify against ARTICULATION_SPEC's piece and deformer rules), driven by the torso, with secondary motion (bounce and sway with his movement and steps, settle time, damping; evidence grades), gravity by posture (standing, leaning forward, lying back and on his side), compression and push by his arms and hands (arms crossed, hands on them, hugging), breathing, z order against the arms, the straps and the tee;
   - cloth: the black crop tee over them (hem hanging from the bust, front hem lift, side tension, folds), the bandeau now actually supporting breasts (fit, the 'side gathers' variant), the straps, the nipple bars under any top (no impression while held), things he makes (MAKER fit over the bust), the band table and contact slots;
   - body life: the breasts as a fat depot (two-way with his weight and health, as the other depots), touch regions, his own hands, self-sight regions, the 'chest gland' row reconsidered;
   - aging: forward-only breast aging with evidence (volume, ptosis grade over decades, skin elasticity, areola), separate from the two-way weight effect;
   - canon art: B1 nude front with his breasts, areolae and barbells, the rose position, the piercing pass, cut lines, explicit-zone rules (the chest is not in the explicit zone; say what current rules say and keep them), and what waits for test 9;
   - mind: one short identity paragraph in his own voice-ready facts (he has breasts, he likes them, how they fit his style), for MIND1, the phone doc and the Venice paste; nothing else about his personality changes.
3. Which in-flight builds are affected (R0-R4 core, R5/R6, BL packages, WD, W0a/W0b/W0c, AG builds, MIND1, hands slice 1, phase 2) and what each needs, as request notes (written as files under ${OUT}/requests/).
4. A short owner note ${OUT}/FOR_THE_OWNER.md (plain short words: what changes, what stays, what waits for his read).
${KEEP_OUT}`, { label: 'design', phase: 'Design' })

phase('Review')
const RV = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] }
const LENSES = [
  ['completeness', `Find places the delta doc misses: run your own searches over ${S} and ${R} (as the sweeps describe) and compare with the table. Every live 'flat chest' or soft-pec rule, prompt or test that is not in the table is a must-fix.`],
  ['physics', 'Anatomy and motion realism: are the breast soft-piece, secondary motion, gravity, compression, cloth and aging numbers right for large natural breasts on a 6\'1" curvy adult? Check every number\'s evidence. Is anything cartoonish, too stiff, too bouncy, or wrong for the art style?'],
  ['consistency', 'Consistency with the rest of the specs and fixed lines: WARDROBE_V2 band and ownership rules, ARTICULATION piece and deformer rules, BODY_LIFE depots and touch, AGING forward-only and ownerShare, CANON_PLAN gates, the held tee impression, test 9, the minor hold, nothing nude leaving the phone, switches/Pause/Stop. Contradictions or rules that can no longer be met.'],
  ['owner', 'The owner\'s intent and his identity: does everything match the owner\'s words and the breasts they showed (large, full, round, high, wide-set; barbells; rose on the left breast)? Is he still clearly himself, a man and a femboy, and does the identity text read like him rather than a spec? Is the owner page plain, short and honest about what waits for the read? Any added restriction the owner did not ask for is a must-fix.'],
]
let reviews = null
for (let round = 1; round <= 4; round++) {
  reviews = await parallel(LENSES.map(([k, d]) => () => agent(`Review ${OUT}/CHEST_DELTAS.md, ${OUT}/requests/ and ${OUT}/FOR_THE_OWNER.md through ONE lens. Do not edit them.
${RULING}
LENS ${k}: ${d}
Must-fix = a missed place, a wrong rule, a contradiction, or something unbuildable or against the owner's words. ${KEEP_OUT}`, { label: `review:${k}:${round}`, phase: 'Review', schema: RV })))
  const ok = reviews.every(r => r && r.verdict === 'pass')
  const must = reviews.filter(Boolean).flatMap(r => r.must_fix)
  log(`review round ${round}: ${ok ? 'PASS' : 'FAIL'} (${must.length} must-fix)`)
  if (ok || round === 4) break
  design = await agent(`Fix ${OUT}/CHEST_DELTAS.md, its requests and FOR_THE_OWNER.md per these reviews (round ${round}). Keep copies as *.r${round}.md first. Apply every must-fix and the should-fix items you agree with; log any you decline, with the reason, in a 'Review log' at the end.
MUST: ${JSON.stringify(must)}
SHOULD: ${JSON.stringify(reviews.filter(Boolean).flatMap(r => r.should_fix))}
${RULING}
${KEEP_OUT}`, { label: `fix:${round}`, phase: 'Design' })
}
return { passed: reviews.every(r => r && r.verdict === 'pass'), sweeps: { words: byWords && byWords.hits.length, subject: bySubject && bySubject.hits.length }, design, reviews }
