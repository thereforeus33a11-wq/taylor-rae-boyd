export const meta = {
  name: 'taylor-brain-judge',
  description: 'Blind-judge three candidate brains for live Taylor against her canon, through two lenses',
  phases: [{ title: 'Judge', detail: 'two blind judges: voice/canon fidelity, and output-format/liveness' }],
}
const T = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live_test'
const C = '/home/user/taylor-clementine'
const SCHEMA = {
  type: 'object',
  properties: {
    ranking: { type: 'array', items: { type: 'string' }, description: 'model letters best to worst, e.g. ["B","A","C"]' },
    scores: { type: 'object', description: 'letter -> score 0-10', additionalProperties: { type: 'number' } },
    per_scenario: { type: 'array', items: { type: 'object', properties: { scenario: { type: 'string' }, best: { type: 'string' }, note: { type: 'string' } }, required: ['scenario', 'best', 'note'] } },
    failure_patterns: { type: 'object', description: 'letter -> recurring problems', additionalProperties: { type: 'string' } },
    prompt_fixes: { type: 'array', items: { type: 'string' }, description: 'concrete persona/prompt changes that would fix recurring problems across all models' },
  },
  required: ['ranking', 'scores', 'per_scenario', 'failure_patterns', 'prompt_fixes'],
}
const LENSES = [
  { key: 'voice', text: 'CHARACTER FIDELITY. Does each answer sound like Taylor as written in her canon (voice, dialect, registers by temperature, stern-kind-goofy balance, 8w7 boundaries, sleep gate, privacy of the body layer, anti-lines)? Is it fresh speech rather than recycled sample lines? Does it read as a real person in the moment rather than a chatbot? Penalize inventing things not in the bracket context.' },
  { key: 'format', text: 'FORMAT AND LIVENESS. The runtime parses only <think>, <say>, <feel>, <look>, <do>, <wait> tags; text outside tags is lost. <feel> must use one of: neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout. <do> must be one of the listed actions with correct syntax (search:, read:, remember:, me: like|hate|want|interest|habit:, gossip: WHO | WHAT, told:, notebook:, activity: WHAT @ WHERE, temp: +N/-N, sleep, wake, quiet: N). <wait> should be present and sensible. Says should be short phrases. Judge whether tools are used when they should be (e.g. a search when curious about something she does not know), whether temperature changes are sensible, and whether the face/eye changes are lively and fitting. Also weigh latency (sec).' },
]
phase('Judge')
const res = await parallel(LENSES.map(L => () => agent(
  `You are judging which language model should be the live brain of Taylor Clementine, an adult original character who lives in her owner's phone as an animated companion. The owner wants her uncensored, free-willed and true to her canon.\n\nRead her canon first: ${C}/character/TAYLOR_CHARACTER_CANON.md, ${C}/character/mannerisms_and_dialogue.md, ${C}/character/typology.md. The exact persona prompt the models received is /home/user/kyoko-agent/taylor/live/persona/taylor.md.\n\nThen read ${T}/brains_blind.json: 8 scenarios (each a bracketed situation plus what the person said), and for each scenario two samples from each of three anonymous models, keyed A0/A1, B0/B1, C0/C1, with response time in seconds.\n\nYour lens: ${L.text}\n\nScore every model 0-10 for your lens, rank them, name the best answer per scenario with a one-line reason, list each model's recurring failures, and propose concrete prompt fixes. Be specific and quote short bits as evidence. Do not try to guess which real model each letter is.`,
  { label: `judge:${L.key}`, phase: 'Judge', schema: SCHEMA })))
return res.map((r, i) => ({ lens: LENSES[i].key, ...(r || {}) }))