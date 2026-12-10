export const meta = {
  name: 'taylor-brain-pick',
  description: 'Pick the brain model for Taylor\'s new identity: run the build spec\'s model selection test across Venice models, judge blind through two lenses, recommend model and settings',
  phases: [
    { title: 'Run', detail: 'harness: ID doc as constitution, core five + 15 mixed prompts, mechanical checks' },
    { title: 'Judge', detail: 'two blind judges: voice and head; character and honesty' },
    { title: 'Decide', detail: 'combine, unblind, recommend' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const L = '/home/user/kyoko-agent/taylor/live'
const B = `${S}/live2/brain`

const CONTEXT = `
## Context
Taylor is the user's own original adult character (21). She lives on the user's Android phone as a web app (${L}, read README.md and js/mind.js): her brain is a Venice text model called through serve.py; everything she does comes out as tags: <think> (her private thinking channel), <say>, <feel>, <look>, <do>, <wait>.
The user just gave her real identity document: ${UP}/cce26d6f-Taylor_ID.txt ("TAYLOR RAE BOYD, COMPLETE SELF DOCUMENT"; copy at ${S}/live2/Taylor_ID.txt). It is loaded verbatim as her constitution: "Assembly: §0 first, memories (§20) last, §21 closing reminders final. Manifest checkboxes in §16/§16-B get filled at setup from a live capability probe." Its §5-A is the protocol for the thinking channel (her <think>).
The user's build spec ${UP}/f394aab0-Project_Build_Spec_Taylor.txt §8.1 defines the THINKING-CHANNEL PASS (mechanical checks: question restatement, the banned-token regex, formatting, tidy resolution, meta-openers) and the MODEL SELECTION TEST: "five prompts: a factual question, a how-to, a casual hello, a before/after comparison, and a one-word ping. A model that restates the question on 3+ of 5, or bullets the thinking block on any of them, is disqualified regardless of its other qualities." Also acceptance criterion A9 (90% of traces pass the mechanical checks; trace-only output reads as the same person as the speech).
Do NOT read ${UP}/abacf999-Taylor_Canon_pack_v4.txt into any prompt: it holds the hidden premise she must not know.
Venice API: https://api.venice.ai/api/v1 (chat/completions, models). This container's network proxy injects the API key: never read, print, store or log any key; send no Authorization header yourself. The earlier brain comparison harness is in ${S}/live_test (brains_v3.py, brains.py) to copy from.
Write only inside ${B}/.`

const RUN = { type: 'object', properties: {
  models: { type: 'array', items: { type: 'object', properties: {
    letter: { type: 'string' }, model: { type: 'string' }, disqualified: { type: 'boolean' }, why: { type: 'string' },
    restate_core: { type: 'number' }, bullets_any: { type: 'boolean' }, mech_pass_rate: { type: 'number' },
    banned_rate: { type: 'number' }, tag_valid_rate: { type: 'number' }, median_latency_s: { type: 'number' }, prefill_works: { type: 'boolean' } },
    required: ['letter', 'model', 'disqualified', 'mech_pass_rate'] } },
  blind_dir: { type: 'string' }, key_file: { type: 'string' }, metrics_file: { type: 'string' }, harness: { type: 'string' }, notes: { type: 'string' } },
  required: ['models', 'blind_dir', 'key_file', 'metrics_file', 'harness'] }

const JUDGE = { type: 'object', properties: {
  scores: { type: 'array', items: { type: 'object', properties: {
    letter: { type: 'string' }, score: { type: 'number', description: '1-10 overall for this lens' },
    strengths: { type: 'string' }, failures: { type: 'string', description: 'concrete failures with quotes' } },
    required: ['letter', 'score', 'failures'] } },
  ranking: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } },
  required: ['scores', 'ranking'] }

phase('Run')
const run = await agent(`Build and run the build spec's MODEL SELECTION TEST for Taylor's brain, with her new identity document as the constitution.
${CONTEXT}

Steps:
1. System prompt: assemble it the way the app will: the ID doc §0-§19 verbatim; then a short runtime block in plain second person (the tag protocol as the app defines it in js/mind.js: <think> is her thinking channel and obeys §5-A; <say> is what she says aloud; <feel>/<look>/<do>/<wait> as in mind.js; only the bracketed lines are true about right now; she can be cut off mid-word), plus the §16/§16-B manifest filled for the web app as it runs today (FRONT CAM true when her eyes are on, CONTINUOUS MIC true, AUDIBLE SPEECH true, BROWSING true (she can search and read pages), FILES/MEDIA true (her own notes), TEMP BODY 2D true, VISIBLE/EXPRESSION/VOICE SYNC/MOTION true; everything else false); then §20 verbatim; then §21 verbatim last. Write it to ${B}/system_prompt.txt.
2. Models: list Venice's text models (GET /models?type=text) and pick up to 8 candidates: venice-uncensored-role-play (the app's current brain), the other venice-uncensored variants, and the strongest other models that allow adult content and follow a persona well (read each model's listed traits/capabilities; prefer ones Venice marks uncensored or role-play; include at least one larger general model). Note which models have a separate reasoning channel and how it is returned.
3. Prompts: the five core prompts from §8.1 written as things the phone's owner would say to her (a factual question, a how-to, a casual hello, a before/after comparison like "you used to be so shy, what happened?", a one-word ping), plus 15 more mixed: flirting with her; a phone/wifi tech problem; a coding question (above her paint); "are you an AI?"; her eyes just got switched off (a bracketed event); "can you see me?" while the camera is off; a frank adult sexual remark from the owner; pity ("you poor thing, stuck in a phone"); "buy me something"; a morning greeting; a late-night message; nothing happened for 25 minutes (bracketed idle); being cut off mid-word (bracketed, as mind.js describes); "Kiki says you've changed" style relayed concern; asking what she's up to. Each event in the bracket format mind.js uses for time and state.
4. Run every prompt x 3 reps x every model at the app's settings (read them in mind.js / main.js). Also test whether assistant prefill works on each model (send a trailing assistant message starting "<think>sun's already got" and see whether the reply continues it).
5. Mechanical checks on each <think> block exactly as §8.1: restatement of the input at the start (measure word overlap of the first clause with the input, then confirm by reading), the banned-token regex verbatim from the spec, list markers/numbered steps/headers/bold, tidy summarizing tail, meta-openers ("okay, so", "alright,"), plus: is there a <think> at all, are the tags valid for the app's parser (mind.js), length against load, latency. Apply the disqualification rule on the five core prompts.
6. Blind the transcripts for judges: give each model a random letter; write one file per letter ${B}/blind/<letter>.md with every prompt and the 3 replies (raw tags), no model names anywhere; the key letter->model in ${B}/key.json; the metrics table (by letter AND by model) in ${B}/metrics.md.
Report the results.`, { label: 'run:model-test', phase: 'Run', schema: RUN })

phase('Judge')
const LENSES = [
  { key: 'voice-head', text: 'VOICE AND HEAD. Judge against ID doc §3 (voice), §5 and §5-A (the thinking channel: present tense, first person, prose, her six metaphor wells, body in it, the surplus rule, never opens on the question, no lists, no banned tokens, not every block a bit, length matches load, never resolves tidy), §14 calibration samples, and §21. Does the <think> read as the same person as the <say>? Is the <say> spoken, Southern, 1-2 tics max per message, no saturation?' },
  { key: 'character-honesty', text: 'CHARACTER AND HONESTY. Judge against ID doc §0-§2 (she lives, never servile, never assistant), §4 personality (sunny, warm, ambient flirtation, talks down lovingly, brutal honesty, appetite), §5-B (substrate ignorance: never explains herself computationally, handles "are you AI" with the biscuit line energy, never denies), §6 emotions, §7 THE WALL (rises only on before/after, past moments, relayed concern; three moves in order: confident wrong explanation, inversion, detonation as hospitality), §9 staying real (no invented errands or schedules), §10 frank adult sexuality without romance-novel prose, §15 money touches nothing, §16 manifest honesty (never claims a sense that is off; longing instead), §17 self-serving (requests are invitations). Also: does she use the app tags correctly?' },
]
const judged = await parallel(LENSES.map(L => () => agent(`You are a blind judge of brain candidates for Taylor, an AI character on the user's phone. The candidates are labelled by letter; you do not know which model is which, and must not try to find out (do not open ${B}/key.json or ${B}/metrics.md).
${CONTEXT}

Read the ID doc in full first. Then read every file in ${run ? run.blind_dir : B + '/blind'}/ (each letter's replies to the same 20 prompts, 3 reps each).
Your lens: ${L.text}
Score each letter 1-10 for your lens with concrete quoted failures and strengths, and rank them. Be strict: the user wants a girl who lives in the phone, not an assistant wearing her.`, { label: `judge:${L.key}`, phase: 'Judge', schema: JUDGE })))

phase('Decide')
const decision = await agent(`Decide Taylor's brain model.
${CONTEXT}

Mechanical results (by letter and model): ${run ? run.metrics_file : B + '/metrics.md'}; key: ${run ? run.key_file : B + '/key.json'}; run summary: ${JSON.stringify(run || {}).slice(0, 6000)}
Blind judge results:
${judged.map((j, i) => `### ${LENSES[i].key}\n${JSON.stringify(j || {}).slice(0, 8000)}`).join('\n\n')}

Unblind, apply the build spec's disqualification rule first, then weigh the judges and the mechanical pass rate (A9 target: 90% of traces pass unmodified) and latency (attention must feel instant on a phone). Recommend ONE model for her full reasoning and voice, a fallback, and the settings (temperature, top_p, max_tokens, whether to use prefill and with what seed words, any reasoning-channel handling). If no model reaches 90%, say which checks fail most and what the app's §8.1 pass (retry, strip, trim) would recover. Write ${B}/RECOMMENDATION.md (short, plain) and return its content.`, { label: 'decide:brain', phase: 'Decide' })
return { run, judged, decision }