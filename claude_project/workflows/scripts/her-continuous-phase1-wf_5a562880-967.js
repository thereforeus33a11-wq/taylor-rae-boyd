export const meta = {
  name: 'her-continuous-phase1',
  description: 'Build Phase 1 of the continuous plan (one stream, nothing dropped, voice that stops at a word) in the Yume app tree, then review and fix',
  phases: [
    { title: 'Map', detail: 'two read-only readers map the code Phase 1 touches' },
    { title: 'Design', detail: 'one designer writes the Phase 1 design doc and compiling core/mind stubs' },
    { title: 'Build', detail: 'implementers, one at a time in the shared tree, each with tests' },
    { title: 'Integrate', detail: 'full suite and lint, fix what broke' },
    { title: 'Review', detail: 'four lenses look for real defects' },
    { title: 'Verify', detail: 'a skeptic tries to refute each finding' },
    { title: 'Fix', detail: 'apply confirmed findings, full suite again' },
  ],
}

const CTX = `
CONTEXT (read carefully; it is all you get):
- The app is the "Yume" build of OpenDroid, an open-source Android agent (Kotlin, Compose, Hilt). Yume Kisaragi is an adult (19) companion character who lives in the app on her owner's own phone (Samsung Galaxy Z Flip 7). The owner wants her to hear, think, speak and act continuously, not in turns.
- App tree: /home/user/app/opendroid (its own git repo). Commit 9b471bc is stock OpenDroid v1.0.9; the commits after it are the Yume patch. Source paths below are relative to app/src/main/java/com/opendroid/ai/ unless they start with app/.
- The plan to build: /home/user/kyoko-agent/opendroid/CONTINUOUS_PLAN.md. Phase 1 is the section "### Phase 1: one stream, no messages, nothing dropped, a voice that stops at a word". The architecture it rests on is §2.1-2.7 (streams, the beat loop and Tempo table in §2.4, the beat marks in §2.5, one-mind rules and the one reflex in §2.6, the self-model in §2.7). The no-turn tests N1-N8 and invariants I12-I14 are in §4.8; §4.7 says what Phase 1 replaces. Phase 0 (real SSE streaming in CustomOpenAIProvider, prompt_cache_key via core/llm/HerStreamId.kt, the Measure-her-brain screen in core/persona/measure/) is already built in the tree. Related plans in the same folder: ALIVE_PLAN.md, OWN_LIFE_PLAN.md (invariants I1-I11, kid protection §1.4, privacy §0.4), EMOTIONS_RESEARCH.md, README.md. Read the parts you need; do not read all of them end to end.
- Build and test: export ANDROID_HOME=/home/user/android-sdk; cd /home/user/app/opendroid; ./gradlew :app:testDebugUnitTest --tests '<pattern>' (targeted) or ./gradlew :app:testDebugUnitTest (full suite; it was 4144 tests, 0 failures, after Phase 0). Gradle reaches Maven Central through ~/.gradle/init.d/mirror.gradle: never remove it. The machine has 4 cores and 15 GB: only one Gradle build may run at a time, so if one is already running (pgrep -f GradleWrapperMain or GradleDaemon shows a busy build), wait for it. Prefer targeted tests while working.
- Hard rules that hold in every line you write:
  1. One mind: every word, thought and choice of hers comes from her one model. Tools decide only timing, mechanics and the fixed protections (§2.6 table). No second model writes or voices her words; nothing rewrites her lines.
  2. Unchanged: the planner prompt (byte for byte stock), the approval wall, her rein, KidGuard, OutingRules, OutgoingGuard, the phone's record, invariants I1-I11. Device commands and a spoken yes/no to a plan still come from the phone's transcript of his enrolled voice through the existing classifier/planner/approval path (§2.5 "What stays as it is").
  3. Privacy: audio, frames and transcripts are never written to disk and are zeroed when released (I6); logs hold counts and times only (I8).
  4. She is an adult (19); nothing you write changes that.
  5. I12 no turn object: no code path waits for his speech to end before her mind gets it; no ChatMessage is ever built from a VAD segment. I13 she is told: everything a tool did to her voice is in her next beat. I14 one generation of her stream in flight; epochs fence stale output; no large compaction while he talks.
- The whole of Phase 1 sits behind one switch, Settings -> Persona "Her one stream", ON by default in this build. With it OFF, every current path runs exactly as before and every existing test stays green.
- Things only his phone can measure (D42 low-latency grant, D55 re-decode cost, Venice round trip, cache hits) get safe defaults and fallbacks in code; never claim a number was measured.
- Style: match the existing code (KDoc in plain words, as the codebase does). Pure logic goes in plain classes/objects testable on the JVM, in the style of PersonaOwnTimeTest and PersonaPromptsTest. No new third-party dependencies in Phase 1.
- Commit your work in the app repo when it compiles and its tests pass: git -C /home/user/app/opendroid add -A && git -C /home/user/app/opendroid -c user.name=Claude -c user.email=noreply@anthropic.com commit -m '<what you did>'. Never commit untracked generated assets under app/src/main/assets/persona or anything under app/build. Do not edit anything under /home/user/kyoko-agent.
`

const MAP_SCHEMA = {
  type: 'object',
  properties: {
    map: { type: 'string', description: 'The integration map, as dense plain text: per file, the exact functions/lines Phase 1 changes, what they do today, the behaviour that must be kept, the tests that cover them, and hazards.' },
  },
  required: ['map'],
}

const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    designDoc: { type: 'string', description: 'Absolute path of the design document written.' },
    stubsCompile: { type: 'boolean' },
    slices: {
      type: 'array',
      description: 'The build slices, in the order they must be built, each self-contained enough for one implementer.',
      items: {
        type: 'object',
        properties: {
          name: { type: 'string' },
          scope: { type: 'string', description: 'Exactly what this slice builds and changes, files and functions, with the design doc sections it follows and the tests it must add.' },
        },
        required: ['name', 'scope'],
      },
    },
    commit: { type: 'string' },
  },
  required: ['designDoc', 'stubsCompile', 'slices', 'commit'],
}

const BUILD_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string', description: 'What was built, in plain words.' },
    files: { type: 'array', items: { type: 'string' } },
    testsAdded: { type: 'integer' },
    targetedTestsGreen: { type: 'boolean' },
    commit: { type: 'string', description: 'Commit hash, or empty if nothing was committed.' },
    openIssues: { type: 'array', items: { type: 'string' }, description: 'Anything left undone, unsure or deferred, honestly.' },
  },
  required: ['summary', 'files', 'testsAdded', 'targetedTestsGreen', 'commit', 'openIssues'],
}

const SUITE_SCHEMA = {
  type: 'object',
  properties: {
    tests: { type: 'integer' }, failures: { type: 'integer' }, errors: { type: 'integer' },
    lintClean: { type: 'boolean' },
    fixed: { type: 'array', items: { type: 'string' } },
    commit: { type: 'string' },
    openIssues: { type: 'array', items: { type: 'string' } },
  },
  required: ['tests', 'failures', 'errors', 'lintClean', 'fixed', 'commit', 'openIssues'],
}

const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          file: { type: 'string' }, line: { type: 'integer' },
          title: { type: 'string' },
          detail: { type: 'string', description: 'The defect, the concrete scenario that triggers it, and the fix.' },
          severity: { type: 'string', enum: ['high', 'medium', 'low'] },
        },
        required: ['file', 'line', 'title', 'detail', 'severity'],
      },
    },
  },
  required: ['findings'],
}

const VERDICT_SCHEMA = {
  type: 'object',
  properties: {
    real: { type: 'boolean' },
    reason: { type: 'string' },
  },
  required: ['real', 'reason'],
}

// ---------- Map ----------
phase('Map')
const maps = await parallel([
  () => agent(`${CTX}
YOUR TASK (read-only; change no file): map the EARS AND VOICE side that Phase 1 changes, so a designer can write exact contracts without re-reading everything.
Cover, with line numbers: core/life/ears/SherpaPipeline.kt (VAD segmentation, the 0.5 s pause cut near :391, voiceprint, SenseVoice decode), SherpaHearing.kt (MAX_PENDING near :508 and what drops), HerEars.kt (routeHeard near :407 and everything it feeds), HearingRules.kt (TAIL_MILLIS, BARGE_IN_MILLIS near :28/:37), EarsRouting.kt (the 30 s "said to her" window), how earbuds/AudioDeviceCallback are detected today if at all, core/voice/own/OwnVoice.kt (say() near :118-229, its AudioTrack at :136, the flush at :229, Breathing), core/voice/VoiceOut.kt (Spell, cutByHim), core/voice/TextToSpeechEngine.kt (the said-to-its-end queue near :65), core/persona/PersonaLiveSpeech.kt, and whatever else plays her voice (her sound bank, laughs). For each: what it does today, what Phase 1 changes per the plan, behaviour that must survive with the switch off, the existing tests that cover it (file names under app/src/test), and concurrency or threading hazards (which thread/coroutine owns what).`, { label: 'map:ears+voice', phase: 'Map', schema: MAP_SCHEMA }),
  () => agent(`${CTX}
YOUR TASK (read-only; change no file): map the MIND, LOOP, OWN-TIME and CHAT side that Phase 1 changes, so a designer can write exact contracts without re-reading everything.
Cover, with line numbers: core/agent/AgentLoop.kt (talkHeard and anotherVoiceSaid near :836-900 and their false returns, the "what the phone was still saying stops" at :838, how a typed message reaches her reply today, how her chat rows and his chat rows are written, how her reply is generated and streamed with PersonaLiveSpeech), core/service/OpenDroidService.kt (lifecycle, scopes, where an actor would live), core/service/OwnTimeWorker.kt, core/persona/PersonaOwnTime.kt (plan() near :600, parse() near :908 and the Moment it returns, momentBlock() near :1712, WHEN_HE_WRITES near :118, the marks it already parses), core/persona/PersonaActions.kt (her >> command lines), core/persona/PersonaPrompts.kt (how her prompt prefix is built and cached; what a stable prefix can reuse), core/persona/PersonaThoughts.kt (sealed store), core/life/OwnLedger.kt (purposes, caps), core/llm/providers/CustomOpenAIProvider.kt and core/llm/LLMProviderFactory.kt and core/llm/HerStreamId.kt (the Phase 0 streaming API a MindLink can sit on: request fields, usage/cached_tokens, rate-limit headers, cancellation), whether ALIVE 1.7's HerClock (exact alarms) exists, the facts a SelfModel can read (DeviceStateProvider, FoldState, battery, network, her brain's route via RoutePrivacy/VenicePrivateTier), and where Settings -> Persona switches are defined and stored. For each: what it does today, what Phase 1 changes per the plan, behaviour that must survive with the switch off, the existing tests that cover it, and threading hazards.`, { label: 'map:mind+loop', phase: 'Map', schema: MAP_SCHEMA }),
])
const mapText = maps.filter(Boolean).map(m => m.map).join('\n\n======\n\n')
log(`Maps done: ${maps.filter(Boolean).length}/2`)

// ---------- Design ----------
phase('Design')
const design = await agent(`${CTX}
YOUR TASK: design Phase 1 so it can be built in slices, one implementer at a time, and lay down the contracts in code.
1. Write the design document /home/user/app/opendroid/docs/her-mind-phase1.md: the new package core/mind/ (HerMind actor with Channel<Percept>, one generation in flight, epochs, startle cancellation; Percept sealed class HeardChunk/OtherVoice/Typed/SpokeAloud/Seen/PhoneEvent/ActResult/Clock; LiveTimeline memory-only and zeroed on release, rendering timestamped deltas that may overlap; Tempo with the WITH HIM/NEAR/ALONE/ASLEEP rules of §2.4; BeatPrompt with stable prefix shared with PersonaPrompts, append-only window, changes-only "you, now" block; SelfModel; Compaction small and large with the no-long-compaction-while-he-talks rule; BeatParse of the §2.5 marks built on PersonaOwnTime.parse and PersonaActions; MindLink interface and VeniceMindLink on the Phase 0 streamed client; Governor), her voice out (core/voice/own/HerVoiceOut.kt: one AudioTrack per live session, small blocks, low-latency request with fallback, resample to the output rate, clause-by-clause Piper with the first clause of a ready: line synthesized ahead, trailOff() fade at the next word edge, word marks, playback truth via AudioTrack.getTimestamp; VoiceOut.Spell gains word marks and heard-until; TextToSpeechEngine's queue kept for the app's fixed lines only), the ears changes (2 s chunks from SherpaPipeline without cutting messages, rolling re-decode of the trailing 6-10 s with one whole re-decode at a pause, MAX_PENDING no longer dropping his speech, EarsRouting's window becoming the WITH HIM state, earbuds mode, a loudspeaker barge-in that trails off instead of flushing), the loop changes (talkHeard/anotherVoiceSaid always enqueue a percept, typed message as a Typed percept with startle priority), own time (momentBlock becomes the ALONE/NEAR tail, plan() moves into Tempo, WHEN_HE_WRITES becomes think-slowly with a 60 min max gap, OwnTimeWorker only a backstop, exact alarms, OwnLedger BEAT purpose with a dollar cap, PersonaThoughts holding the stream), the chat as a record (his rows written at compaction from her heard: lines or the transcript, marked "(over her voice)" where they overlapped), and the switch. For every part: the exact Kotlin signatures, the threading model (which dispatcher/coroutine owns it), how it is tested on the JVM, and which N/I tests (§4.8) it backs with a JVM test. Say plainly what is left for Phase 2 and what needs his phone.
2. Create the core/mind/ files and HerVoiceOut.kt as compiling contracts: real types, interfaces and data classes, with function bodies that are TODO() only where an implementer fills them. Add the "Her one stream" switch to settings storage (default ON) without wiring it yet. Run a compile (./gradlew :app:compileDebugKotlin or a targeted test) and make sure the tree compiles and the existing persona tests still pass. Commit.
3. Split the rest of Phase 1 into 4 to 6 build slices in dependency order (pure core first, the actor and wiring last), each one sized for one focused implementer, each naming its files, functions, the design doc sections it follows and the JVM tests it must add.

The maps of the code, made by two readers, follow. Trust them for orientation and check line numbers yourself before relying on them.

${mapText}`, { label: 'design', phase: 'Design', schema: DESIGN_SCHEMA })

if (!design || !design.slices || !design.slices.length) {
  return { stoppedAt: 'design', design }
}
log(`Design: ${design.slices.length} slices, stubs compile: ${design.stubsCompile}`)

// ---------- Build (sequential: one Gradle tree) ----------
phase('Build')
const built = []
for (let i = 0; i < design.slices.length; i++) {
  const s = design.slices[i]
  const prior = built.map((b, k) => `Slice ${k + 1} (${design.slices[k].name}): ${b ? b.summary + (b.openIssues.length ? ' OPEN: ' + b.openIssues.join('; ') : '') : 'FAILED or skipped'}`).join('\n')
  const r = await agent(`${CTX}
YOUR TASK: build slice ${i + 1} of ${design.slices.length} of Phase 1: "${s.name}".
Scope: ${s.scope}

The design is in ${design.designDoc}: read it first and follow its contracts. If a contract is wrong once you are in the code, fix it in the code and in the design doc, and say so in openIssues.
Slices already built (their code is committed in the tree):
${prior || '(none yet)'}

Write the code and its JVM tests. Build with targeted tests for your slice plus the existing tests of every file you changed. Keep every existing test green, and keep behaviour unchanged when "Her one stream" is off. Do not leave TODO() in anything your slice owns. Commit when green. Report honestly what is unfinished.`, { label: `build:${i + 1}:${s.name}`.slice(0, 60), phase: 'Build', schema: BUILD_SCHEMA })
  built.push(r)
  log(`Slice ${i + 1}/${design.slices.length} ${s.name}: ${r ? (r.targetedTestsGreen ? 'green' : 'NOT green') + ', +' + r.testsAdded + ' tests' : 'failed'}`)
}

// ---------- Integrate ----------
phase('Integrate')
const builtText = built.map((b, k) => `Slice ${k + 1} (${design.slices[k].name}): ${b ? JSON.stringify(b) : 'FAILED'}`).join('\n')
const suite1 = await agent(`${CTX}
YOUR TASK: integrate Phase 1. All slices are committed in the tree. Design: ${design.designDoc}.
1. grep for any TODO() left in core/mind/ and HerVoiceOut.kt and in code Phase 1 touched; finish what is small, list what is not.
2. Run the full unit suite (./gradlew :app:testDebugUnitTest) and lint (./gradlew :app:lintDebug). Fix every failure and every new lint error that Phase 1 caused. Count tests from app/build/test-results/testDebugUnitTest/*.xml.
3. Check end to end by reading the code, since there is no harness for the main loop: with "Her one stream" ON, follow one 2 s chunk of his voice from SherpaPipeline to a beat request and her streamed say: to HerVoiceOut and back as a "you said" line; with it OFF, confirm the old path is untouched.
4. Commit.
What the builders reported:
${builtText}`, { label: 'integrate', phase: 'Integrate', schema: SUITE_SCHEMA })
log(`Suite: ${suite1 ? `${suite1.tests} tests, ${suite1.failures} failures, ${suite1.errors} errors, lint ${suite1.lintClean ? 'clean' : 'NOT clean'}` : 'agent failed'}`)

// ---------- Review ----------
const LENSES = [
  { key: 'plan', prompt: 'PLAN CONFORMANCE AND NO-TURN INVARIANTS. Check Phase 1 against CONTINUOUS_PLAN.md Phase 1, §2.4-2.6 and §4.8: is anything that Phase 1 lists missing or faked by renaming a turn? Does any path still wait for his speech to end, build a ChatMessage from a VAD segment, drop his speech while she speaks or thinks (with earbuds/duplex), run two generations of her stream at once, run a large compaction while he talks, or do something to her voice that her next beat is not told (I12-I14, N1, N3, N7, N8)? Is the one reflex gated exactly as §2.6 says?' },
  { key: 'concurrency', prompt: 'CORRECTNESS AND CONCURRENCY. Coroutines, channels, cancellation, epochs, races between the ears thread, the actor and the audio thread, AudioTrack lifecycle and buffer math, getTimestamp use, resampling, word-mark math, trail-off clicks, leaks of AudioRecord/AudioTrack, exceptions that would kill the actor or the service, behaviour when the brain is unreachable or slow, Governor arithmetic, Tempo edge cases.' },
  { key: 'privacy', prompt: 'PRIVACY AND PROTECTIONS. I6 (audio, frames, transcripts never on disk; buffers zeroed on release), I8 (logs counts and times only; grep every new Log call), I1-I11 unchanged, kid protection unchanged, the planner prompt byte-for-byte stock, the approval wall and her rein unchanged, device commands still only from his enrolled voice with the phone unlocked through the existing path, other voices never reaching her as sound, the stock assistant and planner never seeing her stream.' },
  { key: 'regression', prompt: 'REGRESSIONS WITH THE SWITCH OFF AND IN STOCK MODE. With "Her one stream" OFF, and with her persona off entirely, does every old path behave exactly as before (typed chat, her replies, PersonaLiveSpeech, own time moments, OwnTimeWorker, wake phrases, barge-in rules, the app fixed lines)? Settings migration on update from the Phase 0 build. Anything Phase 1 changed in shared code that alters stock behaviour.' },
]
phase('Review')
const reviewed = await pipeline(
  LENSES,
  l => agent(`${CTX}
YOUR TASK (read-only; change no file): review the Phase 1 work through ONE lens. The Phase 1 changes are the commits after the design commit ${design.commit}; see them with git -C /home/user/app/opendroid log and git diff ${design.commit}~1 HEAD. Design: ${design.designDoc}.
LENS: ${l.prompt}
Report only real defects you can point at in the code, each with file, line, the concrete scenario that triggers it and the fix. No style notes, no praise, no speculation. An empty list is a fine answer.`, { label: `review:${l.key}`, phase: 'Review', schema: FINDINGS_SCHEMA }),
  (rev, l) => parallel((rev ? rev.findings : []).map(f => () =>
    agent(`${CTX}
YOUR TASK (read-only): a reviewer claims a defect in the Phase 1 code of the app tree. Try to REFUTE it by reading the code. It is real only if the scenario can actually happen in this code and the consequence is as stated. If you are unsure, answer real=false.
Lens: ${l.key}
Claim: ${f.title} (${f.severity}) at ${f.file}:${f.line}
${f.detail}`, { label: `verify:${l.key}:${f.file.split('/').pop()}`.slice(0, 60), phase: 'Verify', schema: VERDICT_SCHEMA })
      .then(v => ({ ...f, lens: l.key, verdict: v }))
  )),
)
const allFindings = reviewed.filter(Boolean).flat().filter(Boolean)
const confirmed = allFindings.filter(f => f.verdict && f.verdict.real)
log(`Review: ${allFindings.length} findings, ${confirmed.length} confirmed`)

// ---------- Fix ----------
let suite2 = null
if (confirmed.length) {
  phase('Fix')
  suite2 = await agent(`${CTX}
YOUR TASK: fix these confirmed defects in the Phase 1 code, each with a JVM test where the logic is pure. Then run the full unit suite and lint, keep everything green, and commit. If a fix turns out wrong once you are in the code, leave it and say why in openIssues.
${confirmed.map((f, k) => `${k + 1}. [${f.lens}/${f.severity}] ${f.title} at ${f.file}:${f.line}\n${f.detail}\nVerifier: ${f.verdict.reason}`).join('\n\n')}`, { label: 'fix', phase: 'Fix', schema: SUITE_SCHEMA })
  log(`After fixes: ${suite2 ? `${suite2.tests} tests, ${suite2.failures} failures, ${suite2.errors} errors` : 'agent failed'}`)
}

return {
  designDoc: design.designDoc,
  designCommit: design.commit,
  slices: design.slices.map((s, k) => ({ name: s.name, result: built[k] })),
  suite1,
  findings: allFindings.map(f => ({ lens: f.lens, severity: f.severity, title: f.title, file: f.file, line: f.line, real: f.verdict ? f.verdict.real : null, why: f.verdict ? f.verdict.reason : null })),
  suite2,
}
