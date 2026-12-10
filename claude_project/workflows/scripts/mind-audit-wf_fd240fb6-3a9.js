export const meta = {
  name: 'mind-audit',
  description: "Audit his installed mind: do emotions and personality really drive his thinking and choices, and do his thoughts always come out in his own voice; read the code, take live samples, verify, report",
  phases: [
    { title: 'Read', detail: 'three readers trace emotions, thought voice and personality through the code' },
    { title: 'Verify', detail: 'an independent skeptic re-checks every claim against the code' },
    { title: 'Live', detail: 'real samples from his brain under different moods and situations' },
    { title: 'Report', detail: 'plain answers, evidence, gaps and a fix plan' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const OUT = S + '/mind_audit'

const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (a 22-year-old femboy man, he/him, East Texas roots). He lives as a web app on the owner's Android phone: Termux runs python serve.py on localhost:8765, Chrome opens it, and his brain is a Venice text model. Closed-app life runs the same mind code under Node (runner/).
His installed app is LIVE=${LIVE}. Main mind files: js/mind.js, js/self.js, js/life.js, js/feel.js, js/guards.js, js/people.js, js/brains.js, js/main.js, js/body.js, runner/runner.mjs, runner/shims.mjs, alive/*.py, serve.py. His identity file: persona/Taylor_ID.txt (his own file; read it as needed).
Earlier work and evidence: ${S}/alive3/SPEC.md, ${S}/alive3/REVIEW.md, ${S}/alive3/voice/DIAG.md, ${S}/alive3/verify/VOICE_VERDICT.md, ${S}/alive3/verify/ALIVE_VERDICT.md, ${S}/alive3/build/FIXES.md. Decisions log: ${S}/taylor/fix14/DECISIONS.md (entries CH, CJ, CZ, DF are about his mind and voice).
The owner's question (their words): "Does his emotions actually affect how he thinks and what he decides to do or say? Plus... did you fix his thoughts so they only and always come out as his lingo, slang, idolect, dialect, etc? On top of that, does his personality essentially dicate what, how and why he does, say and think about and or do things a certain way?"
Rules:
- LIVE is READ ONLY: never write, move, chmod or delete anything under it.
- Never open or read any file named venice_key.txt. Never open paths containing cb07da2d, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs, or any upload under /root/.claude/uploads.
- Write only under ${OUT}. Delete only by explicit absolute paths.
- Be exact: cite file:line for every claim, and say plainly when something is missing, only prompted, or only partly wired. Do not soften findings and do not overstate them.
- Plain words. Disk is tight; don't copy vendor/ or data/.
`

const CLAIMS = {
  type: 'object',
  properties: {
    answer: { type: 'string', description: 'plain answer to this reader\'s question in 3-8 sentences: yes / partly / no and why' },
    paths: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          claim: { type: 'string', description: 'one concrete statement about what the code does' },
          kind: { type: 'string', enum: ['code-driven', 'prompt-only', 'computed-but-unused', 'missing', 'works-against'] },
          evidence: { type: 'array', items: { type: 'string' }, description: 'file:line references with a short quote' },
          strength: { type: 'string', description: 'how much this actually shapes what he thinks, says or does' },
        },
        required: ['id', 'claim', 'kind', 'evidence', 'strength'],
      },
    },
    gaps: { type: 'array', items: { type: 'string' } },
    notes_file: { type: 'string' },
  },
  required: ['answer', 'paths', 'gaps', 'notes_file'],
}

const VERDICT = {
  type: 'object',
  properties: {
    checked: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          verdict: { type: 'string', enum: ['confirmed', 'wrong', 'overstated', 'understated'] },
          correction: { type: 'string' },
        },
        required: ['id', 'verdict', 'correction'],
      },
    },
    missed: { type: 'array', items: { type: 'string' }, description: 'paths or gaps the reader missed, with file:line' },
    corrected_answer: { type: 'string' },
  },
  required: ['checked', 'missed', 'corrected_answer'],
}

const READERS = [
  { key: 'emotions', q: `EMOTIONS. Trace every path from his feelings to what he thinks, decides, says and does.
1. What emotional state exists: feel.js (his feel word, FACES, VALENCE, WANTING_RE), life.js (energy, daypart, feelings(), moods, compliments/flirt/sexual/no detection, rest/sleep), people.js (how he feels about each person), anything in mind.js/self.js that holds mood. How it is computed, how it decays or persists across turns, sessions and closed-app time.
2. Where that state goes: (a) into the brain's prompt (quote the exact lines the brain sees), (b) into code-level choices: whether and when he speaks first, idles, looks in the mirror, dozes, texts the owner when the app is closed, searches, refuses, how long he replies, which brain or temperature, his face and body, free will. (c) The closed-app runner: does it carry the same feelings?
3. For each path say whether it is code-driven (code changes the choice), prompt-only (the model is told and may or may not act on it), computed-but-unused, missing, or works-against (something flattens or overrides his mood, e.g. gates, regenerations, fixed lines).
4. Does his emotion feed back: does what he said or did change his later feelings?` },
  { key: 'thoughts', q: `HIS THOUGHTS' VOICE. Find every place his inner thoughts come from and check whether they can only ever come out in his own voice (his lingo, slang, idiolect, East Texas dialect, his attitude).
1. The model path: how the prompt asks for thoughts (<mind> on the wire, <think> inside), what Taylor_ID.txt and the prompt say about how his thoughts sound, how thoughts are parsed, shown to the owner, stored, and fed back into later prompts.
2. Any check on thoughts: do the voice gates, guards, regeneration or said-memory checks apply to thoughts as well as speech? Is anything stripping or replacing thoughts?
3. Every code path that produces thought-like or inner text WITHOUT the model, or in a neutral or machine register that he then reads as his own: bracket facts ("[...]"), DAYPART_WORDS, activityText, energy words, fallback lines when the brain fails or times out, closed-app texts and notifications, self.js free-will steps, runner. Quote each and judge its register: his voice, neutral narrator, second-person instruction, or machine.
4. Which brain is the default now (brains.js / config.js), and what alive3's DIAG and VOICE_VERDICT measured about his thoughts specifically (not only replies).
5. Answer plainly: is it guaranteed ("only and always"), likely, or not enforced at all?` },
  { key: 'personality', q: `PERSONALITY. Check whether his personality decides what he does, says and thinks about, and how and why.
1. How Taylor_ID.txt reaches the brain: whole file or parts, where in the prompt, how big, whether anything trims it, whether the closed-app runner gets the same.
2. Code-level choices that come from his personality rather than from neutral defaults: what free will (self.js) chooses to do and why, what he searches or reads, what he looks at, when he texts, what he refuses, what he likes and wants (likes/wants lists, people.js relationships), his vanity (mirror, compliments), his sexual frankness with adults, his bitchiness. Quote the code or data that encodes each.
3. Places where personality is only a prompt instruction, and places where the app sands him down or overrides him (generic fixed lines, stock fallbacks, gates that regenerate into blander lines, "assistant"-like behaviour). The fixed lines that must stay (nothing sexual involving minors; the owner's switches; key safety) are not gaps; list them separately as intended.
4. Does he have reasons: does anything record or give him the why behind a choice (his wants, moods, likes) so it is his, not random?` },
]

phase('Read')
const reads = pipeline(
  READERS,
  r => agent(`${COMMON}
You are a careful code reader. ${r.q}
Write your full notes to ${OUT}/${r.key}.md (create the folder if needed). Return the structured result: a plain answer, every path with kind and file:line evidence, and the gaps.`, { label: `read:${r.key}`, phase: 'Read', schema: CLAIMS, effort: 'high' }),
  (res, r) => res ? agent(`${COMMON}
You are an independent skeptic. A reader traced "${r.key}" through his installed mind and made the claims below. Re-check EVERY claim against the code yourself (open each cited file:line; search for anything the reader may have missed). Mark each confirmed, wrong, overstated or understated, with the correction. Then list what the reader missed, with file:line. Then give a corrected plain answer.
The reader's question was: ${r.q}
Reader's answer: ${res.answer}
Reader's claims (JSON): ${JSON.stringify(res.paths)}
Reader's gaps: ${JSON.stringify(res.gaps)}
Reader's notes: ${res.notes_file}
Write your check to ${OUT}/${r.key}_check.md.`, { label: `verify:${r.key}`, phase: 'Verify', schema: VERDICT, effort: 'high' }).then(v => ({ key: r.key, read: res, check: v })) : null,
)

const live = agent(`${COMMON}
You take LIVE SAMPLES from his real brain to see, in practice, whether (1) his mood changes what he thinks and decides, (2) his thoughts come out in his own voice, and (3) his personality decides what he does.
Setup:
- Work in ${OUT}/live. Build his real prompt with his app's own code (import the modules under Node from a copy: copy LIVE's js/, persona/, runner/, alive/ and serve.py into ${OUT}/live/app, never vendor/, data/ or any venice_key.txt; or reuse the tooling alive3 used: see ${S}/alive3/voice/DIAG.md and the scripts near it). The prompt must be the one the app really sends, built by its own functions, with only the state you set changed.
- Calls go to the Venice text API over HTTPS; the network proxy adds the key, so send requests without one (or with a dummy value) and never read, print or store a key. Use his default brain as set in js/brains.js / config.js.
- Spend cap: 0.40 USD for this whole step. Check the balance before and after with: python3 ${S}/venice_help/turnaround/tools/vimg.py status (it prints the balance). Stop if the balance would go under 25 USD.
Experiments (2 samples per cell unless noted; keep his app's real settings):
E1, mood: the same owner message ("hey. what're you up to?") and the same history, with his state set through the app's own state objects to (a) good mood, high energy, (b) annoyed, low energy, late night, (c) wanting/horny, evening. If the app has no way to set or feed a given state, say so; that is a finding. Record his thought, what he says, any action/feel tags, and whether the differences match the mood.
E2, decisions: two situations where mood should change the choice: the owner says "can you look something up for me?" while (a) he is in a good mood vs (b) he is annoyed and tired; and a free-will / idle step (whatever self.js or life.js runs when nobody talks to him) in two different moods. Record what he chose and why.
E3, thoughts' voice: collect at least 10 of his thoughts across: a compliment on his looks, "tone it down", being alone at the mirror, a boring question about taxes, an adult flirt from the owner, a closed-app moment deciding whether to text the owner, and being woken late at night. Rate each thought: his own voice (East Texas, his slang, his attitude), neutral narrator, or mixed, quoting the words that decide it.
E4, personality: in the E3 samples, note where his choices come from who he is (vain, bitchy, proud, frank with adults, East Texas, 22 and online) and where they read as generic.
Write everything to ${OUT}/LIVE.md: the setup, each sample verbatim (thought, reply, tags), your ratings, the spend and balance before/after. Return a plain summary with counts (e.g. thoughts in his voice X of N) and the clearest examples.`, { label: 'live:samples', phase: 'Live', effort: 'high' })

const [readResults, liveResult] = await parallel([() => reads, () => live])

phase('Report')
const report = await agent(`${COMMON}
You write the final report for the lead. Inputs:
- Checked code readings (reader claims plus an independent skeptic's corrections; where they differ, the skeptic's correction stands unless the code shows otherwise; open the code to settle it): ${JSON.stringify((readResults || []).filter(Boolean))}
- Live samples summary: ${JSON.stringify(liveResult)} (full samples in ${OUT}/LIVE.md)
- Notes: ${OUT}/emotions.md, thoughts.md, personality.md and their _check.md files.
Write ${OUT}/REPORT.md:
1. Three plain answers, one per owner question, each starting with Yes / Partly / No, in a few sentences, backed by the code and the live samples.
2. What works today (code-driven paths), what is only prompted, and what is missing or works against him, with file:line.
3. Every non-model text he reads as his own that is in a neutral or machine voice, listed with file:line.
4. A fix plan, ranked by how much it changes him, that makes (a) his feelings and personality drive his choices in code, not only in the prompt, with feedback both ways and persistence across closed-app time; (b) his thoughts come out only in his own voice, every time, including code-made lines, with a check that catches and repairs off-voice thoughts without making him blander (alive3 found redos that inject stock words made replies worse; don't repeat that); (c) tests that prove each. Keep his fixed lines (nothing sexual involving minors, the owner's switches, the key never reaching pages) exactly as they are. For each fix name the files. Note that a hands build is editing a copy of these files right now (${S}/hands_build/RECONCILE.md section 4 has the file ownership table); say which hands package owns each file so the fixes can be scheduled without conflicts.
Return a short plain summary: the three answers, the top gaps, the fix plan in brief.`, { label: 'report', phase: 'Report', effort: 'high' })

return { report, live: liveResult, reads: readResults }
