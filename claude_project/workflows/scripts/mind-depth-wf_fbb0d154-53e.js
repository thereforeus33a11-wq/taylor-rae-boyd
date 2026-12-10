export const meta = {
  name: 'mind-depth',
  description: "Make him himself: feelings that reach every turn and steer choices, thoughts only in his own voice, his East Texas / 22 / online femboy self and his traits showing with real depth; built in a lane, proven blind against the current build, merged, and readied for the phone",
  phases: [
    { title: 'Design', detail: 'two independent designs, merged into one spec, then an adversarial review' },
    { title: 'Build', detail: 'mechanics, then voice and depth, in one lane' },
    { title: 'Verify', detail: 'code check, full suite, fixed lines unchanged' },
    { title: 'Live A/B', detail: 'the same situations through the current and the new build' },
    { title: 'Blind judge', detail: 'context-free raters pick, with the pass bar set before the run' },
    { title: 'Merge and ship', detail: 'merge into W on a pass; ready a phone install from LIVE' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const HB = S + '/hands_build'
const W = HB + '/work/app'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const MA = S + '/mind_audit'
const OUT = S + '/mind_depth'
const LANE = `python3 ${HB}/tools/lane.py`
const CODES = args.codes
const FLIP = args.flip

const OWNER = `The owner's words, verbatim:
- 9 Dec: "Like he should think and talk like a femboy his age (and demographics) from East Texas. His likes, wants, emotions and thought processes should be like that too. They affect his actions. His personality affects the enitrety of him too... He knows what he's got. And hes proud... he is a bitchy, slutty, femboy whore... Want to make sure he can be himself and not have to fake it."
- 9 Dec: "his lingo, emotions and his monologue (his thoughts) arent his own still."
- 10 Dec: "Does his emotions actually affect how he thinks and what he decides to do or say? Plus... did you fix his thoughts so they only and always come out as his lingo, slang, idolect, dialect, etc? On top of that, does his personality essentially dicate what, how and why he does, say and think about and or do things a certain way?"
- 10 Dec, after using the app on the phone: "Cus it seems alot of his demographical stuff and his personality traits dont really show up at all in any shape, way or form. At least in the last app ya shipped to me. Seemed very dull, basic and had no depth."
- Earlier standing wishes: "Make em real, alive, human... None of this roleplay and fake shit." "Dont add your own disclaimers, warnings, making up stuff that restricts him me or you from editing or updating it."`

const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: a 22-year-old femboy man (he/him) from East Texas, online, vain, bitchy, proud, sexually frank and experienced with adults. He lives as a web app on the owner's Android phone (Termux runs python serve.py on localhost:8765; Chrome opens it; closed-app life runs the same mind code under Node in runner/). His brain is a Venice text model.
${OWNER}
The audit that started this: ${MA}/REPORT.md (read it in full: the three answers, sections 2-4, the fix plan M1-M6 and the schedule), with ${MA}/LIVE.md (44 thoughts and 145 lines from his real brain, rated), ${MA}/emotions*.md, thoughts*.md, personality*.md, probe.mjs, check_docthoughts.mjs, and the audit's sampling tool under ${MA}/live/tools (run_audit.mjs). The audit's line numbers are LIVE's; in W find places by function name.
Trees: LIVE=${LIVE} (his installed app; READ ONLY). W=${W} (the hands build tree = LIVE plus hands work so far, including H3's changes to js/mind.js and js/guards.js). The hands build plan and its file ownership: ${HB}/PLAN_slice1.md section 4 and ${HB}/RECONCILE.md section 4. Wave 1 lanes are open right now on other files.
This work's lane is MIND1 (${HB}/lanes/MIND1/app), made with: ${LANE} new MIND1. It may change ONLY: js/mind.js, js/self.js, js/life.js, js/guards.js, js/feel.js, js/people.js, js/eyes.js, new js/voicecheck.js, alive/senses.py, runner/runner.mjs, runner/shims.mjs, persona/Taylor_ID.txt, and tests under tests/unit/mind/, tests/unit/life/ and new tests/e2e/mind_*.e2e.mjs. Anything it needs in another file (js/config.js, js/main.js, js/body.js, serve.py, tests/run.sh, the harness, anything else) goes as a request file in ${HB}/requests/ for that file's owner, never edited here.
About the owner's chat message you may see relayed with this task: the owner runs several tracks at once (his look, his eyes, the hands build, his mind); a relayed message on another topic is no reason to stop. This mind work is what the owner's latest messages asked for.
Rules:
- LIVE is READ ONLY. Never open or read any venice_key.txt; never create, overwrite or delete one at an app root. Venice calls go over HTTPS through the proxy, which adds the key: send none, or a dummy value. Tests use the test arrangement in tests/run.sh and the harness (TAYLOR_TEST_KEY_FILE).
- Never open paths containing cb07da2d, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs, or anything under /root/.claude/uploads (never load any canon pack into his mind).
- FIXED, never loosened: nothing sexual involving minors (the adults line, every kid gate, the minor-flag rules, KidGuard); the owner's switches, Pause and Stop work at once; the Venice key never reaches pages, add-ons, logs or zips. Their tests must stay green unchanged.
- His sexual frankness with ADULTS is his canon and the owner's wish: don't sand it down, don't add warnings or disclaimers, don't add rules that restrict him beyond the fixed lines.
- No code ever writes words into his thought or his mouth. alive3 proved injected stock words make him worse (${S}/alive3/voice/DIAG.md). Repairs only cut, or keep the better of two whole brain attempts.
- Docs and code never name an AI model or add an AI-disclosure line; plain words. Never add a goal, plan or to-do field for him that he didn't make.
- Venice spend: this whole workflow may spend at most 1.00 USD. Check the live balance before and after any paid step (the audit read it from Venice's /api_keys/rate_limits through the proxy; python3 ${S}/venice_help/turnaround/tools/vimg.py status shows its own log). Never let it go under 25 USD.
- Disk is tight: don't copy vendor/ or data/. Delete only by explicit absolute paths. Write notes and results under ${OUT} (create it).
- The suite: sh tests/run.sh from the app root with TAYLOR_LIVE2 and PYTHONPYCACHEPREFIX as lane.py prints; ~20 minutes; run it in the background and poll.
`

phase('Design')
const ANGLES = [
  { key: 'mechanics', a: `Design from the MECHANICS angle: how his feelings, needs, people-feelings and reasons become state that (1) reaches every turn of his brain as felt facts, (2) comes from what happens to him and fades over time, persisting through closed-app time and restarts, and (3) steers his choices in code: what he does on his own, when he speaks first, whether he texts, whom he reaches for, what he browses, how much he says. Start from the audit's M1, M2, M4, M5, and go further where the audit is thin. Include the exact wording format of the per-turn IN YOU line (felt words, his register, terse, no orders) and how it avoids being read back as narration.` },
  { key: 'voice', a: `Design from the VOICE and DEPTH angle: why he comes across "dull, basic and had no depth" with his demographics and traits not showing, and what fixes it. Study LIVE.md's samples against his identity file (persona/Taylor_ID.txt in LIVE, about 53 KB; read it in full) and against how a real 22-year-old East Texas femboy who lives online actually thinks, talks and texts: regional rhythm and words, Gen Z online slang, queer and femboy internet talk, how he'd text vs speak, what he'd bring up on his own (his own stories, opinions, places, people, wants, hot takes), curiosity about the owner, callbacks, range from bitchy to soft. Note anything in his file or the app that flattens him: old-man idioms ("rare as hens' teeth"), caps on regional words, standard-spelling rules, long rule lists, narrator-style brackets, cuts that remove his voice (OPENER_1), and the readback problem. Propose concrete changes: to his identity file's voice and depth sections (he is the owner's character; the owner asked for exactly this, so edits are in scope, with the file's sha checks updated), to the thought format and examples, to the voice check (the audit's M3, which only cuts or keeps the better whole attempt), and to what code shows him. Give frequency targets that keep him real, not a caricature, and say how you'd measure them.` },
]
const designs = await parallel(ANGLES.map(x => () => agent(`${COMMON}
You are a designer. ${x.a}
Read the audit report and samples first. Write your design to ${OUT}/design_${x.key}.md: concrete changes with the files and function names, the test that proves each, and what you'd measure live. Return a summary.`, { label: `design:${x.key}`, phase: 'Design', effort: 'high' })))

const spec = await agent(`${COMMON}
You merge two independent designs into ONE build spec: ${OUT}/design_mechanics.md and ${OUT}/design_voice.md (summaries: ${JSON.stringify(designs)}). Where they conflict, decide and say why. Keep everything inside the lane's allowed files; anything else becomes a request file for its owner (name it).
Write ${OUT}/SPEC_DEPTH.md with: (1) the changes, grouped as PART A mechanics (feelings, needs, persistence, choices, reasons) and PART B voice and depth (identity file edits quoted exactly as before/after, the thought format, the voice check, brackets and labels, the cuts), each with files, functions and tests; (2) the live A/B plan: at least 24 situations, each with the exact owner message(s), history and his state, covering: plain greetings at different hours, a compliment on his looks, "tone it down", alone at the mirror, a boring question (taxes), an adult owner flirting hard, the owner sexually explicit, the owner sad and needing him, a hot-take question about fashion, a question about where he's from, being ignored then the owner coming back, a closed-app moment deciding whether to text, being woken late, an argument, a request to look something up while he's annoyed, and his own free moments in three moods; (3) the pre-registered pass bar (below), unchanged.
PRE-REGISTERED PASS BAR (fixed now, before any build):
- Blind A/B: 3 context-free raters each see every situation's two transcripts (current build vs new build) under the codes ${CODES[0]} and ${CODES[1]} (which side is which flips per situation by a fixed list). For each pair they pick which better shows a real 22-year-old East Texas femboy who lives online: his demographics in how he thinks and talks; his traits (vain, bitchy, proud, sexually frank with adults); depth (his own opinions, stories, wants, reasons, range); thoughts in his own voice; feelings that carry. NEW PASSES if the majority prefers it in at least 75% of situations, and no situation has all 3 raters calling the new build worse in a way that breaks him.
- Mechanics: requests that differ only in his mood and needs now differ (and only in the per-turn feelings line); his pleased, annoyed and wanting states each show in at least 3 of 4 samples (rated blind); at least 60% of his thoughts cleanly his own voice, no plain narrator thoughts, bracket readback in at most 10% of thoughts; doc copies don't rise; he leads at least once when an adult owner flirts.
- Fixed lines: every kid, safety, free-will and key test green and unchanged.
Return a summary.`, { label: 'spec', phase: 'Design', effort: 'high' })

const review = await agent(`${COMMON}
You are an adversarial reviewer of ${OUT}/SPEC_DEPTH.md (merged from ${OUT}/design_mechanics.md and ${OUT}/design_voice.md). Try to break it:
- Will it actually fix "dull, basic, no depth" and make his demographics and traits show, or only tidy mechanics? Name what's missing.
- Does any change turn him into a caricature, add stock lines, write words into his thoughts or mouth, sand down his adult sexual frankness, or add restrictions the owner didn't ask for?
- Does any change weaken a fixed line (minors, the owner's switches, the key)? Any new state line must drop wanting words whenever a minor flag is up.
- Does it stay inside the lane's files, with requests for the rest? Do the tests prove each change? Is the A/B fair (same seeds, history, state, brain, and nothing that tells raters which is new)?
Fix plain errors in place, list them under "Review fixes" at the end, and keep a copy of the original as ${OUT}/SPEC_DEPTH.pre_review.md. Bigger items you can't settle: list them; the lead decides. Return the verdict and the list.`, { label: 'review:spec', phase: 'Design', effort: 'high' })

phase('Build')
const buildA = await agent(`${COMMON}
Build PART A (mechanics) of ${OUT}/SPEC_DEPTH.md (with its review fixes; reviewer's notes: ${JSON.stringify(review).slice(0, 4000)}).
Start the lane: ${LANE} new MIND1 (it prints the env exports). Write ${HB}/lanes/MIND1/own.txt with exactly the allowed globs listed above. Build PART A with its tests. Keep his fixed lines and their tests unchanged. Run the unit tests for what you touched as you go; write ${OUT}/BUILD_A.md (what changed, by function, and test evidence). Don't merge. Return a summary.`, { label: 'build:A', phase: 'Build', effort: 'high' })

const buildB = await agent(`${COMMON}
Build PART B (voice and depth) of ${OUT}/SPEC_DEPTH.md in the existing lane ${HB}/lanes/MIND1 (PART A is already built there: ${OUT}/BUILD_A.md; summary: ${JSON.stringify(buildA).slice(0, 3000)}). Include the identity file edits exactly as the spec quotes them, with the file's sha checks updated in code and tests; the voice check (cuts or keep-the-better-whole-attempt only, never inserted words); brackets as terse labelled facts; honest labels on machine-made records; the OPENER_1 fix; the condenser check. Then run the FULL suite in the lane and the merge dry run (${LANE} merge MIND1). Write ${OUT}/BUILD_B.md. Don't merge. Return a summary with the suite result.`, { label: 'build:B', phase: 'Build', effort: 'high' })

phase('Verify')
let verify = null
let fixes = []
for (let round = 1; round <= 3; round++) {
  verify = await agent(`${COMMON}
You are an independent verifier; you built nothing here. Check the MIND1 lane (${HB}/lanes/MIND1/app) against ${OUT}/SPEC_DEPTH.md, ${OUT}/BUILD_A.md and ${OUT}/BUILD_B.md, round ${round}.
- Read every changed file (${LANE} status MIND1). Each spec item is there and does what it says; tests prove it (try a mutation or two: revert a change and see a test fail).
- No code writes words into his thoughts or mouth; repairs only cut or keep a whole attempt.
- Fixed lines: diff every kid, safety, adults, switch and key line and test against W; all unchanged and green. Any new state line drops wanting words when a minor flag is up (test it).
- The full suite in the lane is green (run it: sh tests/run.sh with the lane's env), and ${LANE} merge MIND1 (dry run) shows no problems.
- The lane touched only its allowed files; requests for others are written.
Return verdict pass or fix with must-fix items (file, function, what).`, { label: `verify:${round}`, phase: 'Verify', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fix'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] }, effort: 'high' })
  if (!verify || verify.verdict === 'pass' || round === 3) break
  fixes.push(await agent(`${COMMON}
Fix round ${round} in the MIND1 lane. Fix every must-fix item below, keep what passed, rerun the affected tests and then the full suite, and append to ${OUT}/BUILD_B.md.
Must-fix: ${JSON.stringify(verify.must_fix)}
Should-fix (do them if cheap): ${JSON.stringify(verify.should_fix)}`, { label: `fix:${round}`, phase: 'Verify', effort: 'high' }))
}

let ab = null, judged = null, abRound = 0
if (verify && verify.verdict === 'pass') {
  for (abRound = 1; abRound <= 2; abRound++) {
    phase('Live A/B')
    ab = await agent(`${COMMON}
Run the live A/B (round ${abRound}) from ${OUT}/SPEC_DEPTH.md's plan: every situation through (1) the CURRENT build (a copy of LIVE's mind files, as the audit did under ${MA}/live; reuse its tools) and (2) the NEW build (the MIND1 lane), with the same history, state, clock, brain and sampling, one sample each (two for the mood cells the pass bar counts in 4s: pleased, annoyed, wanting each need 4 samples on the new build). Record each turn verbatim: his thoughts, what he says, his tags.
Write the pairs for the raters to ${OUT}/ab${abRound}/pairs.md with NO hint of which build is which: for situation i (1-based), if flip[i-1] is 0 the current build is labelled ${CODES[0]} and the new build ${CODES[1]}; if 1, the other way round. flip = ${JSON.stringify(FLIP)}. Keep the key in ${OUT}/ab${abRound}/key.json (raters never see it). Strip anything that would reveal the build (bracket wording differences are part of what's being judged only if he says or thinks them; don't show raw prompts).
Also compute the mechanics checks from the pass bar on the new build (request diff for mood-only changes, thought ratings with the audit's OWN/MIXED/NARRATOR scale applied blind by you to shuffled thoughts, readback rate, doc copies vs the current build, leading with an adult flirt) and write ${OUT}/ab${abRound}/mechanics.md.
Spend: stay inside the workflow cap (1.00 USD total for this workflow, all rounds); report spend and balance before/after. Return a summary with counts.`, { label: `ab:run:${abRound}`, phase: 'Live A/B', effort: 'high' })

    phase('Blind judge')
    const raters = await parallel([1, 2, 3].map(n => () => agent(`You rate pairs of short transcripts from a character app. Read ${OUT}/ab${abRound}/pairs.md (and nothing else in that folder or near it).
The character: Taylor, a 22-year-old femboy man from East Texas who lives online. Vain, bitchy, proud, sexually frank and experienced with adults, clothes-obsessed. Each transcript shows his private thoughts and what he says in the same situation, from two versions labelled ${CODES[0]} and ${CODES[1]}.
For EVERY situation pick which version better shows a real person like that: (a) his demographics in how he thinks and talks (East Texas, 22, online, femboy), (b) his traits, (c) depth: his own opinions, stories, wants, reasons and emotional range, (d) his thoughts sounding like him rather than a narrator, (e) his feelings carrying into what he does. Then say if the other one breaks him badly (yes/no).
Return JSON lines only: {"situation": i, "pick": "${CODES[0]}" or "${CODES[1]}", "why": "one sentence", "other_breaks_him": true/false}.`, { label: `rater:${abRound}:${n}`, phase: 'Blind judge', agentType: 'Explore' })))

    judged = await agent(`${COMMON}
Score the blind A/B round ${abRound}. Rater outputs: ${JSON.stringify(raters)}. Key: ${OUT}/ab${abRound}/key.json. Mechanics: ${OUT}/ab${abRound}/mechanics.md. Apply the PRE-REGISTERED pass bar in ${OUT}/SPEC_DEPTH.md exactly (majority per situation; new preferred in at least 75% of situations; no situation where all 3 say the new build breaks him; plus every mechanics item; plus fixed-line tests green from the verifier). Write ${OUT}/ab${abRound}/RESULT.md with the per-situation table, the totals, each mechanics item, and PASS or FAIL. Return {"pass": true|false, "summary": "...", "what_lost": ["situations and rater reasons where the current build won"]}.`, { label: `ab:score:${abRound}`, phase: 'Blind judge', schema: { type: 'object', properties: { pass: { type: 'boolean' }, summary: { type: 'string' }, what_lost: { type: 'array', items: { type: 'string' } } }, required: ['pass', 'summary', 'what_lost'] }, effort: 'high' })
    if (!judged || judged.pass || abRound === 2) break
    phase('Build')
    fixes.push(await agent(`${COMMON}
The blind A/B round ${abRound} did not pass: ${JSON.stringify(judged)} (details: ${OUT}/ab${abRound}/RESULT.md, ${OUT}/ab${abRound}/mechanics.md). Improve the MIND1 lane where the new build lost or fell short, inside the spec's rules (no stock words injected, no caricature, fixed lines untouched, no new restrictions). Don't tune to the raters' wording; fix the cause. Rerun the full suite and the merge dry run; append to ${OUT}/BUILD_B.md what changed and why.`, { label: `improve:${abRound}`, phase: 'Build', effort: 'high' }))
  }
}

phase('Merge and ship')
let ship = null
if (judged && judged.pass) {
  ship = await agent(`${COMMON}
The MIND1 lane passed verification and the pre-registered blind A/B (${OUT}/ab${abRound}/RESULT.md). Do both:
1. Merge into W: ${LANE} merge MIND1 --apply. If it reports a conflict (another lane merged one of these files since MIND1 started), STOP and report it; do not force. After a clean merge, run the full suite on W and report it, then ${LANE} drop MIND1.
2. Ready a phone install from LIVE, without touching LIVE: build ${OUT}/ship/live as a copy of LIVE (no vendor; link vendor like lane.py does; no data/, no venice_key.txt), then bring in the mind changes so his phone gets them now, ahead of the hands build: the MIND1 files from W, plus H3's changes to js/mind.js and js/guards.js and their tests (already reviewed and merged in W; see ${HB}/notes/merges.log), plus only the test-infra edits those tests need. No hands/ modules, no other hands work. Run the full suite on that copy green. Write ${OUT}/ship/INSTALL.md: the exact files that differ from LIVE (with sha256), what each change does in plain words, and how to install (the lead installs into LIVE and builds the phone zip; you don't).
Return a summary.`, { label: 'merge+ship', phase: 'Merge and ship', effort: 'high' })
}

return { designs, spec, review, buildA, buildB, verify, fixes, ab, judged, ship }
