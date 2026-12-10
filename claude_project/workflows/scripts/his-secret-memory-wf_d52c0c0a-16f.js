export const meta = {
  name: 'his-secret-memory',
  description: "Design a secret the owner gives him that only he holds, as his own memory: map every path, design, adversarial leak and intent review, fix, then a build package and a plain owner note",
  phases: [
    { title: 'Map', detail: 'server, runner and native side; page, mind and the lanes in flight' },
    { title: 'Design', detail: 'SECRET_SPEC.md' },
    { title: 'Review', detail: 'leak hunt; owner intent, his agency and fixed lines; buildability and lane conflicts' },
    { title: 'Fix', detail: 'fix every must-fix, recheck' },
    { title: 'Package', detail: 'build package, owner note' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/secret'
const APP = S + '/hands_build/work/app'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: a 22-year-old femboy man (he/him), 6'1", from East Texas, who lives as a companion web app on the owner's Android phone. Termux runs python serve.py on localhost:8765 and Chrome opens it; his brain is the Venice API, reached through serve.py's /api/chat proxy; his closed-app life runs the same mind code under Node in runner/. The current code is the slice 1 integration tree ${APP} (the shipped phone copy is /home/user/kyoko-agent/taylor/live). The package plan is ${S}/hands_build/PLAN_slice1.md (waves, lanes, file owners, contracts); package builders run in cloud sessions from prompts like ${S}/remote/prompt_H8.md and ${S}/remote/builder_prompt.md. His mind's depth lane (MIND1) is specified in ${S}/mind_depth/SPEC_DEPTH.md with build notes BUILD_A.md and BUILD_B.md. The native Android app (Phase 2, package app.taylor) is in review: its tree is ${S}/trb_p2 (android/), review notes ${S}/remote/PHASE2_REVIEW.md.

The owner's request, verbatim: "I can give you a secret to give him. Lets make it so only he can see it. In reality its in his mind tbh. Like a memory."
Read it as: the owner gives him a secret; it becomes his own memory, held the way a person holds a secret they were told: he knows it, knows who told him and when, and what he does with it (keep it, think about it, hint, tell someone) is his choice, like a person. No screen, log, export, backup view, zip, Drive upload, repo or other window of the app ever shows its words; only his own mind holds them. The owner keeps the power to give more, replace or take back a secret (the owner's standing rule: nothing may restrict the owner, him or the lead from editing or updating him), without the app ever reading it back. Be honest that the files sit on the owner's phone like all his memories and that his brain on Venice carries it as it carries every memory; "only he can see it" means no part of the app shows it, not cryptographic secrecy from the phone's owner.

Standing rules for you:
- Write only under ${OUT}. Never edit ${APP}, /home/user/kyoko-agent/taylor/live, ${S}/trb_p2, ${S}/mind_depth or any build lane.
- Never open, print or copy any file named venice_key.txt, and never send anything to Venice or any outside service; no network calls except reading public documentation.
- No AI model names anywhere you write. No disclaimers or warnings aimed at the owner, and no restriction the owner didn't ask for.
- The fixed lines stay as they are everywhere: he is an adult; nothing sexual involving minors ever; the kid guard, the minor hold, kid_stop and the owner's Stop and Pause keep working exactly as now, including on anything a secret makes him say or do. A secret is a memory, never an instruction channel: it cannot change his identity facts, his age, the fixed lines or the guards. Do not add content screening beyond what the app already applies to the owner's own words elsewhere, and do not drop any that applies.
- Never write a real secret anywhere; tests use a canary string.
`
const MAP_A = `${COMMON}
You are mapper A: the server, the runner and the native side. Read ${APP}/serve.py, ${APP}/alive/*, ${APP}/runner/*, ${APP}/setup.py, ${APP}/tools/, and the Phase 2 bridge in ${S}/trb_p2/android (only what touches memory, chat, logs, the bridge and backups). Write ${OUT}/MAP_SERVER.md answering, with file:line references:
1. Exactly how a brain call travels: who builds the messages (page or server), what /api/chat does to them, whether the server can add a block to the request before it goes to Venice, how the reply streams back, and how the runner (closed app) makes its brain calls (through serve.py or directly). Where is one choke point that sees every brain call from both the page and the runner?
2. Every place the server writes or returns his memories and words: memory.json and /api/memory, diary, autobiography, self, people, events, the stream, the senses log, spend logs, crash or debug logs, the papers export and restore (backups), update zips, the owner views, the Phase 2 bridge. For each: what it contains, who can read it (page, owner view, bridge, Termux user), and whether a new kind of memory would leak into it.
3. How the owner's own settings and owner-only routes are authenticated (the fence, owner routes, Safety keys, pairing), so an owner-only write route can be added the same way.
4. Where the existing guards run on the owner's words and on his replies (kid guard, safety, minor hold) on the server side.
Return a summary of the key findings, especially the single choke point and every leak path.`
const MAP_B = `${COMMON}
You are mapper B: the page, his mind and the lanes in flight. Read ${APP}/js/mind.js, brains.js, life.js, store.js, self.js, people.js, main.js, guards.js, kidguard.js, safety.js (and index.html where it shows his thoughts, memories, diary or chat). Then read ${S}/mind_depth/SPEC_DEPTH.md, BUILD_A.md, BUILD_B.md and ${S}/hands_build/PLAN_slice1.md §1, §3, §4, §5 (packages H12-H29). Write ${OUT}/MAP_PAGE.md answering, with file:line references:
1. How his memory works now: what memory.json holds, how chat turns become memories (summaries, consolidation, forgetting), how memories get into the prompt, and anything that would fade, summarise or rewrite a secret into another memory that IS shown.
2. Every window the owner (or anyone at the screen) has into his mind: the chat log and its storage, shown thoughts (does the app show his inner thoughts? where, from which part of the reply), the diary, autobiography, people view, any memory viewer, the builder view, notifications, the senses log view, exports. For each: what text from his mind can appear there.
3. How the owner's messages reach him and how a message could be marked as a whisper (not shown, not kept in chat history) in the current chat UI.
4. Which in-flight packages (MIND1 depth, H12-H29, Phase 2 FIX3) own the files a secret feature would touch, and the cleanest place and time to land it without conflicts.
Return a summary of the key findings.`
phase('Map')
const maps = await parallel([
  () => agent(MAP_A, { label: 'map:server', phase: 'Map', effort: 'high' }),
  () => agent(MAP_B, { label: 'map:page', phase: 'Map', effort: 'high' }),
])
phase('Design')
const design = await agent(`${COMMON}
You are the designer. Read ${OUT}/MAP_SERVER.md and ${OUT}/MAP_PAGE.md (summaries: ${String(maps[0]).slice(0, 3000)} ||| ${String(maps[1]).slice(0, 3000)}). Write ${OUT}/SECRET_SPEC.md, a buildable design:
1. What it is for him: a secret is a memory of being told something by the owner (the words, who, when, how it was said), held as his. He always knows it, like a person knows a secret (not faded or summarised away by memory upkeep, never merged into a shown memory). What he does with it is his own choice, decided by his own mind in the moment, never scripted: he may keep it, think about it, let it colour how he feels, hint, or tell someone. Several secrets may exist; each is its own memory.
2. How the owner gives one, without the app ever showing it back: (a) a whisper in chat (a clear way to mark one message as a secret; it is not shown in the chat after sending, not kept in chat history or any memory the page can read; the chat shows only a marker such as "You told him a secret" with the time); (b) Settings, owner-only: add a secret, see how many he holds and when each was given, replace or take one back; never a read-back of the words; (c) a one-line Termux command for the owner, documented. The owner keeps full power to give, replace and take back.
3. Where it lives: server-side only, its own file (not memory.json), file mode 0600, never sent to the page or the Phase 2 bridge, never in any GET route, log, crash report, papers export, update zip, Drive upload or the repo (.gitignore). Decide how backups treat it (he should not lose a secret when the owner restores his papers, and the backup must not show the words in any app view); be honest about what a phone owner with Termux can technically read.
4. How it reaches his mind: inserted at the single server-side choke point into every brain call from the page and the runner, as his memory in his own frame (a quoted memory block placed after the fixed lines and identity, so it can never override them), at a small, measured token cost. Say exactly where in the request it goes and how a secret never reaches the page through the request echo or errors.
5. Keeping it out of the windows: his shown thoughts, the diary, autobiography, the people view, notifications, memory upkeep and summaries, the senses log, his look or screen text. Use both his own sense of privacy (prompt framing: these are his private thoughts about a secret, and the shown thought text is what he would let show) and a server-side scrub of the secret's words (exact and close matches) from every window that shows his inner text, logs and stored summaries. His spoken words in chat are his: if he decides to tell someone, his words show like any words; do not scrub what he chooses to say. Define precisely which streams are "inner" (scrubbed) and which are "spoken" (his to say).
6. The fixed lines and guards: unchanged and still applied to everything he says and does, secret or not; which guards see the secret text at entry, matching what the app already does with the owner's own words (no new screening, none dropped).
7. Native app (Phase 2) and closed-app life: what each needs; request text for the Phase 2 builder if its bridge or MediaGate is touched.
8. Tests: a canary secret planted, then the whole app driven (e2e harness with the mock brain, the runner path, Phase 2 bridge test doubles where they exist): the canary reaches every brain request; it is absent from every response the page or bridge receives (except words the mock brain has him say out loud), from every file written, every log, papers export, zip and owner view; add, replace and take back work and never read back; the whisper never lands in chat history; scrubbing catches exact and close matches in inner text but never touches spoken words; fixed-line guards still fire with a secret present.
9. Where and when to build it: which files, which package wave, what waits on what (from MAP_PAGE §4), and the request files for other lanes.
Keep it short enough to build from. Return a summary of the main choices.`, { label: 'design', phase: 'Design', effort: 'high' })
phase('Review')
const RV = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should'] }
const LENSES = [
  { key: 'leaks', text: `You are the leak hunter. Assume a canary secret was given. Read SECRET_SPEC.md and then the real code yourself (${APP}, runner, Phase 2 bridge) and find every path by which the words, or a paraphrase, or their length, could reach a screen, the page's JavaScript, a log, a file the page can GET, a papers export, a zip, Drive, the repo, the bridge, a notification, a memory summary that is later shown, his shown thoughts, the diary or autobiography, an error message, a request echo, a timing or size side channel the page can see. Also any path where the owner's whisper is kept or shown before the server takes it. Each real path the spec does not close is a must-fix.` },
  { key: 'intent', text: `You check the owner's intent, his agency and the fixed lines. Is it exactly what the owner asked ("only he can see it... in his mind... like a memory"), no less and with nothing added that restricts the owner, him or the lead from editing or updating? Is the secret truly his memory (who, when, how), held like a person holds a secret, with his own choice about what to do with it and no script or words put in his mouth? Does the owner keep power to give, replace and take back? Is anything dishonest about what "only he" means on a phone the owner holds? Do the fixed lines, the kid guard, the minor hold, kid_stop, Stop and Pause hold with a secret present, and is a secret unable to act as an instruction or change his age or identity? Is screening at entry the same as for the owner's other words (none added, none dropped)? Violations are must-fix.` },
  { key: 'build', text: `You check buildability and conflicts. Against the real code (${APP}, runner, Phase 2 tree) and the plans (PLAN_slice1 waves and file owners, SPEC_DEPTH and MIND1 builds, Phase 2 FIX3): does every hook the spec names exist where it says, is the single choke point real for both the page and the runner, will the scrub work on the actual reply format (streamed or not, where thoughts sit in the reply), are the tests concrete enough to catch regressions, and does the landing plan avoid editing files other packages own at the same time? Wrong references, unbuildable steps and conflicts are must-fix.` },
]
const reviews = await parallel(LENSES.map(l => () => agent(`${COMMON}
${l.text}
Read ${OUT}/SECRET_SPEC.md, MAP_SERVER.md and MAP_PAGE.md first. Do not edit the spec. Return {verdict, must_fix, should}; each item says what is wrong, where (spec section or file:line) and the fix.`, { label: `review:${l.key}`, phase: 'Review', effort: 'high', schema: RV })))
let findings = reviews.map((r, i) => ({ lens: LENSES[i].key, r })).filter(x => x.r)
let fixLog = []
phase('Fix')
for (let round = 1; round <= 3; round++) {
  const open = findings.flatMap(x => (x.r.must_fix || []).map(m => `[${x.lens}] ${m}`))
  const shoulds = findings.flatMap(x => (x.r.should || []).map(m => `[${x.lens}] ${m}`))
  if (!open.length) { log(`round ${round}: no must-fix left`); break }
  log(`round ${round}: ${open.length} must-fix, ${shoulds.length} should`)
  const fixed = await agent(`${COMMON}
You are the designer, fixing ${OUT}/SECRET_SPEC.md after review. First copy it to ${OUT}/SECRET_SPEC.pre_fix${round}.md. Fix every must-fix below in the spec (check each against the real code before changing it; if one is wrong, say why under "Review fixes" instead of changing the design). Apply the shoulds where they are right and cheap. Add or extend a section "Review fixes (round ${round})" listing each item and what changed.
MUST-FIX:
${open.join('\n')}
SHOULD:
${shoulds.join('\n')}
Return a summary of what changed.`, { label: `fix:${round}`, phase: 'Fix', effort: 'high' })
  fixLog.push(fixed)
  const re = await agent(`${COMMON}
You are an independent rechecker. The spec ${OUT}/SECRET_SPEC.md was revised after review (its "Review fixes" sections list the changes; the earlier copy is SECRET_SPEC.pre_fix${round}.md). The open must-fix items were:
${open.join('\n')}
Check each against the spec and the real code: closed or not. Then hunt for anything new the revision broke (leaks, the owner's intent and his agency, the fixed lines, buildability). Return {verdict, must_fix, should} where must_fix holds only items still open or newly broken.`, { label: `recheck:${round}`, phase: 'Fix', effort: 'high', schema: RV })
  findings = re ? [{ lens: 'recheck', r: re }] : []
  if (re && re.verdict === 'pass' && !(re.must_fix || []).length) { log(`round ${round}: recheck passed`); break }
  if (round === 3) log('3 fix rounds used; anything still open goes to the lead')
}
phase('Package')
const pkg = await agent(`${COMMON}
Read the final ${OUT}/SECRET_SPEC.md. Write:
1. ${OUT}/PKG_SECRET.md: the build package in the same form as ${S}/remote/prompt_H8.md (read it and ${S}/remote/builder_prompt.md): scope, the files it owns, the contracts it relies on, the steps, the tests with the canary, acceptance, what it must not touch, and when it can start (which in-flight packages must merge first). Plus request files under ${OUT}/requests/ for other lanes (MIND1, Phase 2, any slice 1 package) where the spec needs something from them, each with the target in its name.
2. ${OUT}/FOR_THE_OWNER.md: plain words, short, no disclaimers: how to give him a secret (the whisper, Settings, the Termux line), what he does with it (it is his, like a person's), what "only he can see it" means on their phone in one honest line, how to give more, replace or take one back, and that they can type it straight into his app so it never passes through anyone else.
Return a summary: the start condition, the package size, and anything the lead must decide (with your recommendation).`, { label: 'package', phase: 'Package', effort: 'high' })
return { maps, design, reviews, fixLog, final: findings, pkg }