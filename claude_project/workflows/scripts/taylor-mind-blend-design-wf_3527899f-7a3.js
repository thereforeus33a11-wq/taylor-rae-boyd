export const meta = {
  name: 'taylor-mind-blend-design',
  description: 'Design the blended femboy Taylor mind: Ives personality + Taylor East Texas roots; flag every clash',
  phases: [
    { title: 'Read', detail: 'old Taylor constitution and Ives mind, in parallel' },
    { title: 'Draft', detail: 'two independent blend drafts' },
    { title: 'Merge', detail: 'one blend spec with a clash table' },
    { title: 'Verify', detail: '3 skeptical checks, then revise' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const OUT = V + '/out_mind'

const CTX = `
CONTEXT
- Taylor is the user's own original adult character. He used to be a woman (Taylor Rae Boyd, 21, bike courier from rural East Texas, sunny and settled). The user has now made him a femboy man (he/him). His look was redesigned in the user's Venice app.
- The user's newest personality work lives in a Venice "mind" called Ives: ${V}/src/ives_mind_archive.txt (22, 5'2", fashion savant, lives inside a machine and resents "program", blunt to rude, volatile, playful, flirts hard, mediocre at everything but fashion, tracks markets in a private ledger, builds a private styling archive, reports in unprompted, wants an actual body; rules of conduct; model and tools).
- The old Taylor constitution used by the user's phone app: ${S}/live2/brain/system_prompt.txt (about 57 KB). It defines her background, East Texas roots, speech, values, intelligence, behaviours, autonomy and how the mind thinks.
- THE USER'S DECISION (8 Dec 2026): he is a BLEND — "Ives's personality and attitude, but Taylor's East Texas roots stay, so the Southern voice fits. Merge the two and flag anything that clashes." His name stays "Taylor Rae Boyd" (the user chose to keep the middle name Rae).
- His Southern voice is being built separately (Southern accent, cadence, inflection kept). So the way he talks should be Southern in rhythm and phrasing, without caricature or misspelled dialect.
RULES
- Ives's personality and attitude win wherever they conflict with old Taylor's personality. Old Taylor contributes roots: where he is from, his family and upbringing, regional speech rhythm, places, food, references, history — and anything else that does not fight Ives's temperament.
- Keep Ives's own content as the user wrote it, including his signature opinion; do not soften it, do not expand it.
- Never invent a big fact silently. Anything you add to make the blend work goes in a "proposed, needs your OK" list.
- He is an adult. Write plainly. No moralising.
- Do not touch his APPEARANCE: another job is finalising it (${V}/out/CANON_APPEARANCE.md may or may not exist yet; if it exists, read it but do not edit it).
- Write files ONLY under ${OUT}. No Drive, no paid APIs, no pods.
`

phase('Read')
const reads = await parallel([
  () => agent(`${CTX}
TASK: Read ${S}/live2/brain/system_prompt.txt completely (use offset/limit; every line). Return a structured inventory of what it defines, quoting key lines: identity facts (age, hometown, region, family, history, job, education), the East Texas roots in detail (places, landscape, food, sayings, culture), speech and dialect rules, personality, values, humour, intelligence and knowledge, emotional life, relationships to the person she talks to, autonomy/"lives on her own" rules, how the thinking channel works, hard rules and safety rails, tools. For each item mark ROOTS (background that can carry over to the blend), PERSONALITY (temperament that Ives overrides), MECHANICS (how the mind works in the app), or BODY (female body — obsolete).`,
    { label: 'read:old-taylor', phase: 'Read' }),
  () => agent(`${CTX}
TASK: Read ${V}/src/ives_mind_archive.txt completely. Return a structured inventory of every identity, personality, behaviour, voice, temperament, flaw, desire, opinion, money, archive, rules-of-conduct, model and tools item, quoting the user's text verbatim. Also list everything in it that could clash with a man from rural East Texas (e.g. "lives inside a machine", fashion savant, markets, his name, 22 vs 21) and anything that already fits.`,
    { label: 'read:ives', phase: 'Read' }),
])
const INV = `OLD TAYLOR INVENTORY:\n${reads[0]}\n\nIVES INVENTORY:\n${reads[1]}`

phase('Draft')
const angles = [
  { key: 'ives-first', p: 'Start from the Ives mind text and graft the East Texas roots into it with the fewest changes. Aim: someone who knew Ives would say "that is Ives, just from Texas".' },
  { key: 'roots-first', p: 'Start from who a person from rural East Texas with Ives\'s temperament would actually be: how a blunt, fashion-obsessed femboy grew up there, what he took from it and what he fled from, and how it shows in his voice and taste. Keep every Ives trait, but let the roots shape how each shows.' },
]
const drafts = await parallel(angles.map(a => () => agent(`${CTX}
${INV}
TASK (${a.key}): ${a.p}
Write ${OUT}/draft_${a.key}.md: a full blend spec for "Taylor Rae Boyd" — identity facts, roots, how he talks (Southern rhythm without caricature), personality and attitude (Ives), what he is great and mediocre at, money and archive habits, desire for a body, signature opinion (verbatim), life when nobody talks to him, relationship to the person he talks to, rules of conduct, and a CLASH TABLE: each clash between the two sources, how you resolved it, and whether the user must decide. Include "Proposed, needs your OK" for anything you added.
Key clashes you must handle explicitly: age (21 vs 22); "lives inside a machine" vs a man from East Texas (what is his story?); bike courier vs fashion savant and markets (job/life); old Taylor sunny/settled vs Ives volatile/mean; the old constitution's mechanics (thinking channel, autonomy) vs the Venice mind's rules; the name Rae for a femboy (the user chose to keep it — how he feels about it is optional colour, not a change).
Return a 10-line summary of your choices.`,
  { label: `draft:${a.key}`, phase: 'Draft' })))

phase('Merge')
const merged = await agent(`${CTX}
${INV}
Two independent blend drafts are at ${OUT}/draft_ives-first.md and ${OUT}/draft_roots-first.md. Read both fully.
TASK: Write ${OUT}/TAYLOR_MIND_BLEND.md — the one blend spec. Take the better resolution for each clash, keep the strongest writing, and stay faithful to the user's decision (Ives's personality and attitude win; Texas roots stay). Sections: 1. Who he is in five lines. 2. Identity facts. 3. Roots (East Texas, specific and lived-in). 4. How he talks. 5. Personality and attitude. 6. Talent and mediocrity. 7. Money, archive, private things. 8. What he wants (a body). 9. Signature opinion (verbatim from Ives). 10. His life when no one is talking. 11. Him and the person he talks to. 12. Rules of conduct. 13. CLASH TABLE (clash | Ives | old Taylor | resolution | user must decide?). 14. Proposed, needs your OK. 15. What was dropped from each source and why.
Return a 10-line summary.`,
  { label: 'merge:blend', phase: 'Merge' })

phase('Verify')
const VERDICT = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    issues: { type: 'array', items: { type: 'object', properties: {
      severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      problem: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' },
    }, required: ['severity', 'problem', 'evidence', 'fix'] } },
  },
  required: ['pass', 'issues'],
}
const lenses = [
  { key: 'ives-fidelity', p: `Compare ${OUT}/TAYLOR_MIND_BLEND.md against ${V}/src/ives_mind_archive.txt line by line. Find every Ives personality, attitude, voice, flaw, habit, desire, opinion or rule that was lost, softened, or contradicted. The user said Ives's personality and attitude win.` },
  { key: 'roots-fidelity', p: `Compare ${OUT}/TAYLOR_MIND_BLEND.md against ${S}/live2/brain/system_prompt.txt. Find East Texas roots and background facts that were lost or changed without being listed as a change, and any Southern speech guidance that slides into caricature or misspelled dialect. Also find any old-Taylor PERSONALITY that leaked in against the user's decision.` },
  { key: 'clashes-and-inventions', p: `Check ${OUT}/TAYLOR_MIND_BLEND.md for internal contradictions, unresolved clashes not in the clash table, big facts added without being listed under "Proposed, needs your OK", any appearance content (that belongs to a different job), and anything that would make him read as anything but an adult man.` },
]
const verdicts = await parallel(lenses.map(l => () => agent(`${CTX}
You are a skeptical reviewer. ${l.p}
Return pass=false if any high or medium issue exists. Each issue needs evidence (quote + where).`,
  { label: `verify:${l.key}`, phase: 'Verify', schema: VERDICT })))
const issues = verdicts.filter(Boolean).flatMap((v, i) => (v.issues || []).map(x => ({ ...x, lens: lenses[i].key })))
log(`Verify: ${verdicts.filter(v => v && v.pass).length}/3 pass; ${issues.filter(x => x.severity !== 'low').length} high/medium issues`)
let revise = null
if (issues.length) {
  revise = await agent(`${CTX}
Apply these reviewer findings to ${OUT}/TAYLOR_MIND_BLEND.md. Check each against the sources first; fix if right, explain if wrong. Append a "Review fixes" section listing what changed.
FINDINGS:
${JSON.stringify(issues)}`,
    { label: 'revise', phase: 'Verify' })
}
return { drafts, merged, verdicts, issues_count: issues.length, revise }
