export const meta = {
  name: 'venice-taylor-appearance-merge',
  description: 'Extract every appearance decision from the Venice chat, merge with the Ives mind, write paste-ready Venice texts, verify',
  phases: [
    { title: 'Extract', detail: '4 chunk readers + 1 reference/Ives reader' },
    { title: 'Synthesize', detail: 'canon appearance, conflicts, Venice protocol' },
    { title: 'Write', detail: 'paste-ready texts for the two Venice chats' },
    { title: 'Verify', detail: '3 independent checks, then revise' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const OUT = V + '/out'

const CTX = `
CONTEXT (read carefully)
- The user is building their own original adult character, Taylor. They recently changed him from a woman into a femboy man (pronouns he/him). He is an adult: the Ives mind says 22. He must always read clearly as an adult man in his early twenties (adult facial structure and adult body proportions). The user themselves rejected chibi and "dwarf" results.
- Two sources from the user's Venice AI phone app:
  1. ${V}/src/appearance_chat.txt — a Venice image-editing conversation, 6-8 Dec 2026, 146 turns ("You" = the user, "Assistant" = Venice). Image ids appear like M4MdRbkUY6SHYM.0. The images themselves are NOT available, only text.
  2. ${V}/src/ives_mind_archive.txt — the user's archive of a Venice "mind" (a persistent character config) named Ives: identity, fields, image asset ids, model notes, status and open decisions. The user calls this mind "outdated"; the appearance chat is newer for looks.
- Old canon, now superseded for appearance (she was a woman): ${S}/live2/brain/system_prompt.txt (Taylor Rae Boyd, 21, East Texas bike courier) and ${S}/drive_pkg2/docs/taylor_spec.md. Use only for the conflict table; do not import her female body.
- ${V}/refs_drive/*.jpg are 9 third-party reference images the user collected and also gave Venice (hair, body type, bulge style, shirt, freckles). They are references, not the character. Never copy another artist's character identity; describe only the trait the user pointed at.
RULES
- The user's latest instruction wins. When the user picks an option ("the first one", "second one"), the Assistant's surrounding text usually says what each option was — use it.
- Quote the user's words verbatim when you cite them, with the timestamp.
- Never invent a trait. If something is unclear, mark it OPEN and say why.
- Plain, direct English. No moralising. Adult content is in scope (he is an adult; the user wants clothed and nude anatomical references).
- Write files ONLY under ${OUT}. Do not touch Google Drive, do not call any paid API, do not start pods.
`

const LEDGER = {
  type: 'object',
  properties: {
    decisions: { type: 'array', items: { type: 'object', properties: {
      ts: { type: 'string' }, attribute: { type: 'string' }, user_quote: { type: 'string' },
      meaning: { type: 'string', description: 'what the user wanted, made explicit (resolve "first one" etc.)' },
      outcome: { type: 'string', enum: ['accepted', 'rejected', 'superseded', 'pending'] },
    }, required: ['ts', 'attribute', 'user_quote', 'meaning', 'outcome'] } },
    bases: { type: 'array', items: { type: 'object', properties: {
      ts: { type: 'string' }, image_id: { type: 'string' }, what_it_is: { type: 'string' }, user_quote: { type: 'string' },
    }, required: ['ts', 'image_id', 'what_it_is', 'user_quote'] } },
    failures: { type: 'array', items: { type: 'object', properties: {
      ts: { type: 'string' }, kind: { type: 'string' }, description: { type: 'string' },
    }, required: ['ts', 'kind', 'description'] } },
    models: { type: 'array', items: { type: 'object', properties: {
      name: { type: 'string' }, used_for: { type: 'string' }, outcome: { type: 'string' },
    }, required: ['name', 'used_for', 'outcome'] } },
    refs: { type: 'array', items: { type: 'object', properties: {
      ts: { type: 'string' }, what_venice_said_the_reference_shows: { type: 'string' }, used_for: { type: 'string' },
    }, required: ['ts', 'what_venice_said_the_reference_shows', 'used_for'] } },
    state_at_end: { type: 'string', description: 'full description of his look as it stands at the END of this chunk, per attribute' },
  },
  required: ['decisions', 'bases', 'failures', 'models', 'refs', 'state_at_end'],
}

const CHUNKS = [
  { key: 'A', lines: '1-1318', span: '6 Dec 04:14 to 06:00' },
  { key: 'B', lines: '1319-2705', span: '6 Dec 06:06 to 07:38' },
  { key: 'C', lines: '2706-4235', span: '6 Dec 07:41 to 7 Dec 12:22' },
  { key: 'D', lines: '4236-5413', span: '7 Dec 12:34 to 8 Dec 01:22 (the end)' },
]

phase('Extract')
const extractJobs = CHUNKS.map(c => () => agent(
  `${CTX}
TASK: Read lines ${c.lines} of ${V}/src/appearance_chat.txt (${c.span}) completely, every line, using the Read tool with offset/limit. Build a precise ledger of every appearance decision in that range.
- decisions: one entry per attribute per user message (hair, hair tail/strand, red tips, eyes, face, freckles, blush, skin, piercings (each kind), chest, shoulders, arms, waist, hips, thighs, legs, feet, height/proportions, bulge (size, shape, direction, placement), pubic hair, shirt (fit, size, hem, shoulders, text), jeans/fly/zipper/button, boots, gloves, nails, tattoo, pose, framing, background, image quality). Resolve "first one"/"second one" using the Assistant's text.
- bases: every image the user declared a base / "new base" / "use this", with its id if the text gives one.
- failures: degradation, artifacts, lost details, pose drift, refusals, wrong edits — each with what caused it if the text says.
- models: every model or tool Venice used and how it went.
- refs: what Venice said each user-supplied reference image showed.
- state_at_end: his complete look at the end of your range.
Return the ledger only.`,
  { label: `extract:chunk-${c.key}`, phase: 'Extract', schema: LEDGER }
))

const refsJob = () => agent(
  `${CTX}
TASK: (1) Read ${V}/src/ives_mind_archive.txt fully. (2) Look at each of the 9 images in ${V}/refs_drive/ with the Read tool. (3) Read the parts of ${V}/src/appearance_chat.txt where the user uploads references (search for "this image", "like this", "these hair", "body type", "examples", "ref") to match each Drive image to the moment it was used, where that is possible from Venice's descriptions.
Return JSON: ives (every appearance and identity attribute in the archive, verbatim where short), ives_assets (each image id with its label and status KEEP/STALE/defects), ives_model_notes (the model behaviour table and anatomy prompt pattern verbatim), ives_open (Part 6 unfinished/conflicted and Part 8 decisions verbatim), drive_refs (for each jpg: file name, what it shows that is relevant — hair, build, bulge style, shirt, freckles, eyes, piercings — and the chat timestamp it most likely matches, or "unmatched").`,
  { label: 'extract:ives+refs', phase: 'Extract', schema: {
    type: 'object',
    properties: {
      ives: { type: 'string' }, ives_assets: { type: 'string' }, ives_model_notes: { type: 'string' },
      ives_open: { type: 'string' },
      drive_refs: { type: 'array', items: { type: 'object', properties: {
        file: { type: 'string' }, relevant: { type: 'string' }, likely_chat_ts: { type: 'string' },
      }, required: ['file', 'relevant', 'likely_chat_ts'] } },
    },
    required: ['ives', 'ives_assets', 'ives_model_notes', 'ives_open', 'drive_refs'],
  } })

const ex = await parallel([...extractJobs, refsJob])
const ledgers = ex.slice(0, 4)
const ivesRefs = ex[4]
log(`Extract done: ${ledgers.filter(Boolean).length}/4 chunk ledgers, Ives/refs ${ivesRefs ? 'ok' : 'MISSING'}`)
if (ledgers.some(l => !l) || !ivesRefs) log('WARNING: an extract agent returned nothing; synthesis will flag the gap')

const LEDGER_TXT = JSON.stringify({ chunks: CHUNKS.map((c, i) => ({ chunk: c.key, lines: c.lines, span: c.span, ledger: ledgers[i] })), ives_and_refs: ivesRefs })

phase('Synthesize')
const SYN_IN = `${CTX}
The extraction ledgers from 4 chunk readers (in time order) and the Ives/reference reader are below as JSON. They may contain mistakes; when something matters, check it in the source file (line ranges are given).
LEDGERS:
${LEDGER_TXT}
`
const synth = await parallel([
  () => agent(`${SYN_IN}
TASK: Write ${OUT}/CANON_APPEARANCE.md — the single source of truth for what he looks like NOW, after the last message of the appearance chat (8 Dec 01:22).
Structure: a short header (who, age 22, femboy, he/him, "reads as an adult man"); then sections: Build and proportions; Face; Eyes; Hair (main hair, the long tail/strand, red tips, the red strip near the base); Skin, freckles and blush (where yes, where NOT); Piercings (every one, with type and place); Chest; Crotch: bulge (size, shape, curve direction, placement relative to the fly gap) and pubic hair (colour, density, shape, edges, height limit); Outfit (crop top fit/size/hem/shoulders/print, jeans and fly state, button, belt if any, gloves, boots, other accessories); Nails; Tattoo; Reference pose and framing; Current base image (latest id and what it shows) and turnaround status.
For EACH item give: the value, a status tag [LOCKED] (user approved or explicitly asked and never reversed), [OPEN] (unclear or never settled) or [CONFLICT] (sources disagree), and the source (timestamp + short verbatim user quote). Latest instruction wins; note what it superseded in one line when useful.
End with "Things the user asked for that Venice never managed" (recurring losses), and "Open questions for the user" (only real gaps). Keep it scannable. Return a 10-line summary.`,
    { label: 'synth:canon', phase: 'Synthesize' }),
  () => agent(`${SYN_IN}
TASK: Write ${OUT}/CONFLICTS.md — a table comparing, attribute by attribute: Ives mind archive | appearance chat (latest) | old Taylor Rae Boyd (she, 21, East Texas) where relevant | recommended canon | does the user need to decide? (yes/no + why).
Cover at least: name, age, height, hair colour and style, red tips/strand, eyes, chest (archive "A-cup pudding" vs flat vs chat AA), genitals in the nude reference vs pubic hair in the chat (the archive says "bare crotch, no pubic hair"; the chat added brown pubic hair), piercings (each), tattoo, gloss, nails, outfit, shoulders/hips/feet, voice, background/job, personality. Also check the Ives archive Part 8 open decisions one by one and state which ones the appearance chat already answered (with the quote) and which are still open.
Then a section "Name and identity": lay out the options plainly (Ives personality renamed Taylor; Taylor Rae Boyd's identity with the new look; a blend that keeps her East Texas roots and Southern voice with Ives's temperament) with what each changes. Do NOT pick for the user; say which facts point which way.
Return a 10-line summary.`,
    { label: 'synth:conflicts', phase: 'Synthesize' }),
  () => agent(`${SYN_IN}
TASK: Write ${OUT}/VENICE_PROTOCOL.md — how to get Venice to finish his look without losing details again.
1. Diagnose from the ledgers why quality and details kept degrading and drifting (repeated edits of edits, upscales, editing the groin twice in a row, model swaps, details not restated each time, etc.). Cite timestamps.
2. A short protocol: always start every edit from the current locked base id; one change per edit; restate the locked detail list in every edit prompt; after any edit run a restore check against the detail checklist; upscale once at the end; which model for which job (from the archive's model table and what worked in the chat: e.g. Chroma for nude generation, qwen-edit-uncensored for nude edits but never twice on the groin, seedream edit for clothed edits); when to regenerate instead of editing.
3. A DETAIL CHECKLIST of every small detail that kept getting lost (freckles where, blush where, red tips, red strip, each piercing, bulge, pubic hair, shirt hem, fly flaps), phrased so it can be pasted into any prompt.
4. Paste-ready prompts (with negative prompts where the model takes them) for the remaining work: (a) a cleanup/restore pass on the current base; (b) the 4-view turnaround 0/90/180/270 in A-pose, facing straight, consistent with the base (back view: long strand mostly hidden by the shoulder, no shirt text on the back, no knee marks); (c) the matching nude reference set (front approved one exists in the mind; rear defects listed in the archive) using the archive's anatomy prompt pattern but updated to the chat's canon (brown pubic hair if the canon says so — check); (d) a neutral expression sheet. Every prompt must state he is a 22-year-old adult man with adult proportions.
Return a 10-line summary.`,
    { label: 'synth:protocol', phase: 'Synthesize' }),
])
log('Synthesis written: ' + synth.map((s, i) => (s ? ['canon', 'conflicts', 'protocol'][i] : 'MISSING')).join(', '))

phase('Write')
const W_IN = `${CTX}
Read ${OUT}/CANON_APPEARANCE.md, ${OUT}/CONFLICTS.md and ${OUT}/VENICE_PROTOCOL.md first. They are the basis; if you find an error in them against the sources, fix it at the source file too and say so.`
const written = await parallel([
  () => agent(`${W_IN}
TASK: Write ${OUT}/PASTE_1_appearance_chat.txt — ONE message the user will paste into the Venice appearance chat so it continues correctly. Plain text, no markdown tables, under 5,000 characters. Contents: (1) "This is the locked spec for him" — the canon as a tight list (every locked detail, including the small ones that kept getting lost); (2) the working rules (edit only from base <id>, one change per edit, restate the checklist, restore check, upscale once at the end, groin edits rule); (3) the next task: the cleanup/restore pass on the current base, then the 4-view A-pose turnaround — with the exact prompt text from the protocol. Write it in the user's voice, direct. Also write ${OUT}/PASTE_1b_turnaround_followup.txt: the follow-up message for after the cleanup is approved (turnaround, then the matching nude set), under 4,000 characters.
Return the character counts and a 5-line summary.`,
    { label: 'write:paste-appearance', phase: 'Write' }),
  () => agent(`${W_IN}
TASK: Write ${OUT}/PASTE_2_mind_appearance.txt — updates for the Venice mind (the Ives archive), limited to APPEARANCE. Identity, name, age, background and personality are NOT to be changed here (the user is deciding those).
Contents: (1) a replacement for the paragraph in the prompt that starts "You're 22. You live inside a machine..." — keep every non-appearance sentence exactly as written, change only the body/look sentences to the canon; (2) a replacement for the appearance tag line that starts "Pale, heavily freckled on face, hips and thighs..." (the nude-reference description), updated to the canon; (3) a replacement for the appearance sentence in the Description ("22 years old, 5'2", pale and freckled, black-eyed, hair dyed black over brown roots..."); (4) "Part 8 open decisions — answers": each of the 7 with the answer the user already gave in the appearance chat (with quote) or "still yours to decide" with a one-line recommendation; (5) an updated asset-status note: which archive images are now outdated by the chat's new base (stale), which stay.
Mark every changed phrase in a short "what changed" list at the end. Return a 5-line summary.`,
    { label: 'write:paste-mind', phase: 'Write' }),
])

phase('Verify')
const VERDICT = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    issues: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      problem: { type: 'string' }, evidence: { type: 'string', description: 'timestamp + verbatim quote or file line' }, fix: { type: 'string' },
    }, required: ['file', 'severity', 'problem', 'evidence', 'fix'] } },
  },
  required: ['pass', 'issues'],
}
const FILES = `${OUT}/CANON_APPEARANCE.md, ${OUT}/CONFLICTS.md, ${OUT}/VENICE_PROTOCOL.md, ${OUT}/PASTE_1_appearance_chat.txt, ${OUT}/PASTE_1b_turnaround_followup.txt, ${OUT}/PASTE_2_mind_appearance.txt`
const lenses = [
  { key: 'latest-wins', p: `Independently re-read the LAST 60 user messages of ${V}/src/appearance_chat.txt (lines 2706 to the end) yourself, plus any earlier message about an attribute you check. For every attribute in the canon and in both PASTE files, confirm the value is the user's LATEST word and that no later message reversed it. Also check that "first one/second one" picks were resolved to the right option. Default to failing an item if you cannot find its source.` },
  { key: 'completeness', p: `Hunt for anything MISSING: every detail the user ever asked for and did not later drop (small ones: red tips, red strip near the hair base, long strand, each piercing incl. vampire bites, eyebrow, septum, nose ring, ear piercings distinguished, skull navel piercing, freckles on body and face, blush not on the chest, shirt not see-through, both fly flaps open, button side folded, bulge below the gap not in it, pubic hair flush with the fly edges and not higher, AA chest, wider shoulders/hips/upper thighs a little, bigger feet, A-pose facing straight). Read the whole chat's user messages yourself. Also check nothing was invented (a trait with no source).` },
  { key: 'usable', p: `Check the PASTE files as the user and Venice will use them: within the stated character limits (count them), self-contained, consistent with each other and with the canon (same values everywhere), prompts actually runnable (no placeholders left like <id> unless the base id truly is unknown — then say so plainly), the model advice matches the archive's model table, and every image prompt states he is a 22-year-old adult man with adult proportions. Also check PASTE_2 changed ONLY appearance text and kept every other sentence verbatim (compare against ${V}/src/ives_mind_archive.txt).` },
]
const verdicts = await parallel(lenses.map(l => () => agent(`${CTX}
You are a skeptical reviewer. Files to review: ${FILES}.
${l.p}
Return pass=false if any high or medium issue exists. Each issue needs evidence.`,
  { label: `verify:${l.key}`, phase: 'Verify', schema: VERDICT })))
const issues = verdicts.filter(Boolean).flatMap((v, i) => (v.issues || []).map(x => ({ ...x, lens: lenses[i].key })))
const serious = issues.filter(x => x.severity !== 'low')
log(`Verify: ${verdicts.filter(v => v && v.pass).length}/3 lenses pass; ${serious.length} high/medium, ${issues.length - serious.length} low issues`)

let revise = null
let recheck = null
if (issues.length) {
  revise = await agent(`${CTX}
TASK: Apply these reviewer findings to the files in ${OUT}. For each, check the evidence in the source yourself first; fix it if the reviewer is right, and if the reviewer is wrong say why. Keep every file consistent with the others (same values everywhere) and keep the PASTE files within their character limits. Then append a section "Review fixes" at the end of ${OUT}/CANON_APPEARANCE.md listing what changed.
FINDINGS:
${JSON.stringify(issues)}
Return JSON-like text: for each finding, fixed / rejected + reason; and final character counts of the PASTE files.`,
    { label: 'revise', phase: 'Verify' })
  if (serious.length) {
    recheck = await agent(`${CTX}
Re-check only these previously reported high/medium findings against the current files in ${OUT} and the sources. For each: resolved or not, with evidence.
FINDINGS:
${JSON.stringify(serious)}`,
      { label: 'recheck', phase: 'Verify', schema: VERDICT })
  }
}

return { synth, written, verdicts, issues_count: issues.length, serious_count: serious.length, revise, recheck }
