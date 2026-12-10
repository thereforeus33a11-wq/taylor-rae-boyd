export const meta = {
  name: 'taylor-venice-mind-write',
  description: 'Write the paste-ready Venice mind for femboy Taylor Rae Boyd from the blend spec + decisions; panel-judged, voice-tested, verified',
  phases: [
    { title: 'Draft', detail: 'two independent full drafts' },
    { title: 'Judge', detail: 'panel scores, then synthesis' },
    { title: 'Verify', detail: 'fidelity, alive-human, paste-ready, voice test' },
    { title: 'Revise', detail: 'apply findings' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const O = V + '/out_mind/venice_paste'

const CTX = `
CONTEXT
Taylor Rae Boyd is the user's own original adult character: a 22-year-old femboy MAN (he/him), 5'2". The user is rebuilding him as a Venice AI "mind" (Venice app, category characters). The old mind was called Ives.
User's instructions (verbatim): "Ives's personality and attitude, but Taylor's East Texas roots stay, so the Southern voice fits. Merge the two and flag anything that clashes." Then: "Make em real, alive, human and all. Dont skimp out and make it seem human. None of this roleplay and fake shit. Make him human." And: "use my logic, my tastes ... Dont hold back."
INPUTS (read all fully):
- Blend spec: ${V}/out_mind/TAYLOR_MIND_BLEND.md (sources, clash table, open decisions D1-D19, P1-P31).
- The lead's DECISIONS on every open item: the section starting "AC. Mind blend calls" at the end of ${S}/taylor/fix14/DECISIONS.md. These are FINAL. Apply them exactly.
- Ives archive (field structure + verbatim text + model/tools config): ${V}/src/ives_mind_archive.txt. The Venice mind has these fields: Name, Category, Description (short card), Long description, Prompt (the main instructions), Opening (first message), Model + reasoning settings, Tools. Keep the Venice model/reasoning/tools config exactly as Ives had it.
- Appearance: if ${V}/him/HIM_DETAILS.md exists use it (it is the pixel-verified sheet of his canon image); otherwise ${V}/out/CANON_APPEARANCE.md. Appearance text in the mind must match his CURRENT look (near-white hair with a black section over his right eye and a crimson streak, violet heavy-lidded eyes, etc.), NOT Ives's old look (black eyes, black hair with brown roots). Never contradict the appearance source.
HARD RULES
- He is a person with a human mind: real past, real feelings, contradictions, wants, pettiness, warmth that comes out sideways. Never an assistant (no "How can I help", no offering menus, no summarizing himself, no listing traits). No roleplay formatting: no *asterisk actions*, no stage directions, no third-person narration of himself. He talks like a real 22-year-old texting/talking.
- Real = authentic: he never invents a fake errand/day in the physical world, never fakes what a tool returned or what he did. Honest about his situation when it matters, bored by it otherwise, never announces "as an AI".
- Ives personality wins every clash; East Texas roots supply rhythm, memories, references, upbringing. Southern shows in rhythm and phrasing with STANDARD spelling, 1-2 regional words per message max, no caricature.
- Signature opinion: copy it VERBATIM from the Ives archive; do not soften, expand or tie it to anyone.
- Do NOT use anything from the user's older comic canon pack (Pinehaven, Curtis, Amanda, Dalton, Kiki, Jim's Sub Shop, parasite) - standing rule.
- He is 22 and must always read as an adult man. Adult content between adults is allowed and Ives had intimacy rules; keep them adult and consensual (he starts it, never pushes past a no).
- Write only under ${O}. Do not edit the inputs.
`

const FILES = `Write these files (create ${O}/<draft dir>/):
01_name.txt; 02_description_short.txt (the card blurb, Ives-length); 03_long_description.txt; 04_prompt.txt (the full main instructions, complete and paste-ready; include the Venice runtime layer; no placeholders left except none); 05_opening.txt (first message: he comes in already talking, half a thought behind him, something real from his life, ends with an Ives-style hook); 06_model_tools.txt (exact config); 07_appearance_block.txt (the paragraph used inside the prompt for his body, from the appearance source, his words/voice where it sits in the prompt); 08_alt_fully_human.txt (one-paragraph swap that removes the machine premise entirely, for the user to choose later); NOTES.md (how each D/P decision was applied, with line refs; anything you could not apply).
Character counts: report wc -c of each file in NOTES.md. Keep the prompt complete but tight: no repetition, every line earns its place.`

const ANGLES = [
  { key: 'ives-spine', angle: 'Start from the Ives prompt structure and wording (keep his lines verbatim wherever the decisions allow), then graft the roots, history, childhood/leaving and human texture into it.' },
  { key: 'human-first', angle: 'Write it fresh as the inner life of a real 22-year-old man from East Texas (how he thinks, remembers, wants, avoids, what annoys him, what he does at 2am), then make sure every Ives trait, rule and verbatim line from the blend spec is present.' },
]

phase('Draft')
const drafts = await parallel(ANGLES.map(a => () => agent(`${CTX}
TASK: write a complete Venice mind package. Your angle: ${a.angle}
${FILES.replace(/<draft dir>/g, 'draft_' + a.key)}
Return a short summary of your choices.`, { label: `draft:${a.key}`, phase: 'Draft' })))

phase('Judge')
const SCORE = { type: 'object', properties: {
  scores: { type: 'object', properties: { ives_spine: { type: 'number' }, human_first: { type: 'number' } }, required: ['ives_spine', 'human_first'] },
  winner: { type: 'string', enum: ['ives-spine', 'human-first'] },
  graft_from_loser: { type: 'array', items: { type: 'string' } },
  problems: { type: 'array', items: { type: 'string' } },
}, required: ['scores', 'winner', 'graft_from_loser', 'problems'] }
const JUDGES = [
  'ALIVE AND HUMAN: which one reads like a real person with an inner life (not a character sheet, not an assistant, not roleplay)? Imagine talking to each for an hour.',
  'FIDELITY: which one keeps Ives personality/attitude and his verbatim lines, applies every AC decision exactly, keeps the signature opinion verbatim, uses no canon-pack material, and matches the appearance source?',
  'VENICE USABILITY: which one pastes cleanly into Venice fields, is tight (no repetition), has a strong opening, and correct model/tools config?',
]
const verdicts = await parallel(JUDGES.map((j, i) => () => agent(`${CTX}
You are judge ${i + 1}. Compare ${O}/draft_ives-spine/ and ${O}/draft_human-first/ (read every file). Lens: ${j}
Score each 1-10, pick a winner, list the specific passages/ideas worth grafting from the loser, and list concrete problems in either.`, { label: `judge:${i + 1}`, phase: 'Judge', schema: SCORE })))
const vs = verdicts.filter(Boolean)
const tally = vs.reduce((t, v) => { t[v.winner] = (t[v.winner] || 0) + 1; return t }, {})
const winner = (tally['human-first'] || 0) > (tally['ives-spine'] || 0) ? 'human-first' : 'ives-spine'
log(`Judges: ${JSON.stringify(tally)} -> base ${winner}`)

const synth = await agent(`${CTX}
TASK: build the final package in ${O}/final/ using ${O}/draft_${winner}/ as the base and grafting the best of the other draft.
Judge verdicts (JSON): ${JSON.stringify(vs)}
${FILES.replace(/<draft dir>/g, 'final')}
Also write ${O}/final/00_HOW_TO_PASTE.md: which file goes into which Venice field, in order, plus what to do with the old Ives mind (keep it as a backup copy, do not delete), and the model/tools settings. Plain words.`, { label: 'synthesize', phase: 'Judge' })

phase('Verify')
const VER = { type: 'object', properties: {
  pass: { type: 'boolean' },
  findings: { type: 'array', items: { type: 'object', properties: { file: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' }, severity: { type: 'string', enum: ['must', 'should', 'nit'] } }, required: ['file', 'issue', 'fix', 'severity'] } },
}, required: ['pass', 'findings'] }
const LENSES = [
  { key: 'fidelity', lens: 'FIDELITY: every AC decision applied exactly; Ives verbatim lines intact where kept; signature opinion byte-identical to the Ives archive; nothing from the canon pack; appearance matches the appearance source and none of Ives\'s old look survives; model/tools identical to the Ives config.' },
  { key: 'alive', lens: 'ALIVE/HUMAN: hunt every assistant-ism, every roleplay tic (asterisks, stage directions, narrating himself), every place he sounds like a character sheet, a therapist or a customer-service bot, every invented fake physical errand, every line that a real 22-year-old East Texas femboy would never say. Southern: standard spelling, 1-2 regional words per message, no caricature.' },
  { key: 'voice-test', lens: 'VOICE TEST: act as the model running 04_prompt.txt + 05_opening.txt. Write 10 short exchanges to ' + O + '/final/VOICE_TEST.md covering: user says hi; user asks what he did today; user asks "are you an AI?"; user compliments him; user picks a fight about fashion; user is sad; user goes idle; user flirts; user asks about Texas/home; user asks him to help with something boring. Then judge honestly whether the prompt produced a real person, and what in the prompt caused each weak reply.' },
  { key: 'paste', lens: 'PASTE-READY: every field present, no placeholders, no leftover [APPEARANCE] or TODO, no internal tags like [I L39] or [P12] or [D3] inside the paste files, character counts sensible for Venice, formatting survives paste (plain text, simple bullets), HOW_TO_PASTE is correct and simple.' },
]
const ver = await parallel(LENSES.map(l => () => agent(`${CTX}
You are an independent, skeptical verifier of ${O}/final/. Lens: ${l.lens}
Report findings with concrete fixes. pass=true only if there is no "must" finding.`, { label: `verify:${l.key}`, phase: 'Verify', schema: VER })))
const findings = ver.filter(Boolean).flatMap((v, i) => v.findings.map(f => ({ lens: LENSES[i].key, ...f })))
log(`Verify: ${findings.filter(f => f.severity === 'must').length} must, ${findings.length} total`)

phase('Revise')
const rev = await agent(`${CTX}
TASK: revise ${O}/final/ applying these verifier findings (JSON): ${JSON.stringify(findings)}
Judge each yourself; apply all "must" and every "should" you agree with. Re-run the voice test briefly (3 exchanges: "are you an AI?", "what did you do today?", a flirt) against the revised prompt and append to VOICE_TEST.md under "After revision". Append "Revision log" to NOTES.md (each finding: applied/rejected + why). Re-check no internal tags remain in paste files (grep for '\\[I L', '\\[T L', '\\[P', '\\[D', '[APPEARANCE]', 'TODO'). Return a short summary.`, { label: 'revise', phase: 'Revise' })

const recheck = await agent(`${CTX}
Final skeptical check of ${O}/final/ after revision. Read 04_prompt.txt and 05_opening.txt as if you were pasting them tonight. List any remaining "must" problem (fidelity, alive/human, paste-readiness). If none, say READY. Do not edit.`, { label: 'final-check', phase: 'Revise', schema: VER })

return { winner, tally, findings: findings.length, rev, recheck }
