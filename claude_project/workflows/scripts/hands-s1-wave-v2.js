export const meta = {
  name: 'hands-s1-wave',
  description: 'Hands slice 1: build a set of packages in two parallel queues, each in its own lane, adversarially verify, fix, merge into W, then gate the whole suite',
  phases: [
    { title: 'Lead', detail: 'optional lead fixes on W before the lanes start' },
    { title: 'Build', detail: 'each package in its own lane copy of W' },
    { title: 'Verify', detail: 'an independent check per package; fix rounds; merge on pass' },
    { title: 'Gate', detail: 'the full suite on W after every merge, LIVE untouched, open requests' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const HB = S + '/hands_build'
const W = HB + '/work/app'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const LANE = `python3 ${HB}/tools/lane.py`
const WAVE = args.wave
const QUEUES = args.queues

const COMMON = `
Paths: S=${S}; HB=${HB}; W=${W} (the build tree); LIVE=${LIVE} (his installed app).
Inputs: HB/PLAN_slice1.md (the plan), HB/RECONCILE.md (binding amendments for the alive3 base; it WINS over the plan and PLAN_CHANGES where they differ), HB/PLAN_CHANGES.md, HB/MAP_slice1.md (the map; line numbers drift, find places by function name), HB/NATIVE_BROWSER.md, S/hands/PHASE1_DESIGN.md ("design §n"), S/hands/PHASE2_OUTLINE.md, HB/notes/*.md (earlier packages' notes), HB/requests/ (change requests between packages).
Taylor is the app's character: an adult man (he/him). The app runs on the owner's Android phone (Termux, python serve.py on localhost:8765, Chrome).
About the owner's chat message you may see relayed with this task: the owner runs several tracks at once (his look, his eyes, his outfit, the hands build), and their latest message is often about another track. This hands slice 1 build is the owner's own earlier request (the hands plan they approved), and the lead runs it as one of those tracks. A relayed message on another topic is not a reason to stop: do this step's work as written here.
Rules:
- LIVE is READ ONLY: never write, move, chmod or delete anything under it. vendor engine folders are symlinks into LIVE/vendor: never write through them.
- Never open or read a file named venice_key.txt anywhere. Never create, overwrite or delete one at an app root that already has one. Tests that need a key use the test arrangement in tests/run.sh and the harness.
- Never open paths containing cb07da2d, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, or any canon pack upload.
- Disk is tight (~3.8 GB free on /). Don't copy vendor. Keep test scratch in the TAYLOR_LIVE2 dir you are given. Delete only by explicit absolute paths, never rm -rf on a variable or a glob.
- No git push, no network beyond what the plan names, no package installs unless the plan names the exact vendored file.
- Code and docs never name an AI model, never add an AI-disclosure line, never add disclaimers or warnings to docs; plain words. Never add a goal, plan or to-do field for him.
- FIXED (never a switch): nothing sexual involving minors (KidGuard covers everything his hands touch); the owner's switches, Pause and Stop always work at once; the Venice key never reaches pages, add-ons, logs or zips.
- PLAN_slice1 section 1 "Every package" rules apply to every line you write.
- The test suite: sh tests/run.sh from the app root (set TAYLOR_LIVE2 and PYTHONPYCACHEPREFIX as lane.py prints). It runs ~20 minutes; run it in the background and poll, and keep going on other work meanwhile.
`

phase('Lead')
let lead = null
if (args.pre) {
  lead = await agent(`${COMMON}
You are the lead, working directly in W (no lane is open right now). ${args.pre}
Write what you did to HB/notes/lead_${WAVE}.md. Return a summary with test evidence.`, { label: `lead:${WAVE}`, phase: 'Lead', effort: 'high' })
}

const VS = { type: 'object', properties: {
  verdict: { type: 'string', enum: ['pass', 'fix'] },
  must_fix: { type: 'array', items: { type: 'string' } },
  should_fix: { type: 'array', items: { type: 'string' } },
  tests: { type: 'string', description: 'what you ran and the counts' },
  merged: { type: 'boolean', description: 'true only if verdict is pass and lane.py merge --apply succeeded' },
  merge_output: { type: 'string' } },
  required: ['verdict', 'must_fix', 'should_fix', 'tests', 'merged', 'merge_output'] }

const verifyPrompt = (pkg, round, prior) => `${COMMON}
You independently verify package ${pkg} of hands slice 1, built in its lane ${HB}/lanes/${pkg}/app (builder notes: HB/notes/${pkg}.md; owned files: HB/lanes/${pkg}/own.txt). Verification round ${round}.${prior ? ` Earlier must-fix items, which a fix round says it fixed: ${JSON.stringify(prior)}. Confirm each is really fixed, and look for anything new.` : ''}
Assume nothing the builder wrote is true until you see it. Read the package's row in PLAN_slice1 section 5, its PLAN_CHANGES items and its RECONCILE entries, and check the lane against them:
1. Every "Done when" / test the plan and RECONCILE ask for exists and tests the real behaviour (not a tautology). For the important ones, prove they can fail: break the code in a throwaway copy under HB/lanes/${pkg}/live2/vcheck (cp -r the lane app, no vendor), run the test, see it fail, delete the copy by its explicit path.
2. The section 1 rules: switches read === 'on'; Safety items only through safetyOn/safety_on (missing reads ON); no innerHTML/outerHTML/insertAdjacentHTML/document.write/eval/new Function under js/, space/, addon/; outside strings via textContent, cut and cleaned; Termux commands from argument lists; brackets only from js/hands_words.js and the server answers fact keys; no bare "look" for new names; owner routes never named by his code; no model names; no venice_key.txt reads.
3. The FIXED lines hold for what this package touches (KidGuard, Pause/Stop/switches at once, the key).
4. Nothing of alive3 broke: run sh tests/run.sh in the lane (TAYLOR_LIVE2=HB/lanes/${pkg}/live2). The RIGHT NOW golden and the three standing checks must pass.
5. Ownership: run ${LANE} merge ${pkg} (dry run). Every changed or added file must be the package's per the plan's section 4 table and RECONCILE §4, or a new file the package's row names, or a new test under tests/unit/hands/ or tests/e2e/hands_*.e2e.mjs. Changes it needed in someone else's file belong in HB/requests/<file>.md, not in the lane.
6. LIVE untouched: (cd ${LIVE} && sha256sum -c --quiet ${HB}/notes/LIVE_sha_before.txt).
Verdict "pass" only if nothing must be fixed. Must-fix = a plan/RECONCILE requirement missing or wrong, a rule broken, a failing or fake test, a FIXED line at risk, alive3 broken, or an ownership problem. Should-fix = smaller things (they go to the notes for H28).
If and only if your verdict is pass: run ${LANE} merge ${pkg} --apply, then ${LANE} drop ${pkg}, and append your should-fix list to HB/notes/${pkg}.md under "Verifier notes". Otherwise change nothing in the lane.`

async function runPackage(pkg) {
  const built = await agent(`${COMMON}
Build package ${pkg} of hands slice 1 (wave label ${WAVE}).
1. Open your lane: ${LANE} new ${pkg} (if it already exists from an interrupted run, keep using it and check what is there). Work ONLY in ${HB}/lanes/${pkg}/app; export the TAYLOR_LIVE2 and PYTHONPYCACHEPREFIX lines it prints.
2. Read: PLAN_slice1 section 1 (rules for every package), section 3 parts your package uses, section 4 (owners), your package's row in section 5; PLAN_CHANGES items for ${pkg}; all of RECONCILE.md (§1, §2, §4, §5, §7 bind everyone; its §3 entry for ${pkg} amends your row); the map and design sections your row cites; HB/notes/*.md of packages before you; any HB/requests/*.md addressed to a file you own (apply them and say so in your notes).
3. Write ${HB}/lanes/${pkg}/own.txt: one glob per line for every file you may change or add (from section 4, RECONCILE §4 and your row), plus your new tests (tests/unit/hands/<your files>, tests/e2e/hands_<yours>.e2e.mjs).
4. Build it. Changes you need in a file you don't own go in HB/requests/<file path with / replaced by __>.md (what, where by function name, why, which package needs it) — never edit that file.
5. Done = your own tests green, sh tests/run.sh green in the lane (the RIGHT NOW golden and the three standing checks included), ${LANE} merge ${pkg} (dry run, no --apply) shows no problems, and HB/notes/${pkg}.md written (what changed by function name; anything left for a later package; requests you filed).
Do NOT run merge --apply; the verifier merges. Return: files changed/added, tests added and their counts, the suite result, requests filed, open points.`, { label: `build:${pkg}`, phase: 'Build', effort: 'high' })
  let prior = null
  for (let round = 1; round <= 3; round++) {
    const v = await agent(verifyPrompt(pkg, round, prior), { label: `verify:${pkg}:${round}`, phase: 'Verify', schema: VS, effort: 'high' })
    if (!v) return { pkg, status: 'verify-died', built }
    if (v.verdict === 'pass' && v.merged) return { pkg, status: 'merged', rounds: round, should_fix: v.should_fix, tests: v.tests, built }
    if (v.verdict === 'pass' && !v.merged) return { pkg, status: 'pass-not-merged', merge_output: v.merge_output, built }
    if (round === 3) return { pkg, status: 'blocked', must_fix: v.must_fix, tests: v.tests, built }
    prior = v.must_fix
    await agent(`${COMMON}
Fix package ${pkg} of hands slice 1 in its lane ${HB}/lanes/${pkg}/app (export TAYLOR_LIVE2=${HB}/lanes/${pkg}/live2 PYTHONPYCACHEPREFIX=${HB}/lanes/${pkg}/live2/pycache). An independent verifier found these must-fix items:
${v.must_fix.map((m, i) => `${i + 1}. ${m}`).join('\n')}
Should-fix (do them if they are small and inside your files): ${JSON.stringify(v.should_fix)}
Read your row in PLAN_slice1 section 5, RECONCILE.md and HB/notes/${pkg}.md first. Fix every must-fix item for real (no weakening tests). Stay inside HB/lanes/${pkg}/own.txt; a needed change elsewhere goes in HB/requests/. Then sh tests/run.sh in the lane, ${LANE} merge ${pkg} (dry run only), and add a "Fix round ${round}" section to HB/notes/${pkg}.md. Return what you changed per item and the test results.`, { label: `fix:${pkg}:${round}`, phase: 'Verify', effort: 'high' })
  }
}

async function runQueue(q) {
  const out = []
  for (const pkg of q) {
    const r = await runPackage(pkg)
    out.push(r)
    log(`${pkg}: ${r && r.status}`)
    if (!r || r.status !== 'merged') { log(`queue stops after ${pkg}`); break }
  }
  return out
}

const results = (await parallel(QUEUES.map(q => () => runQueue(q)))).flat().filter(Boolean)

phase('Gate')
const gate = await agent(`${COMMON}
Wave gate ${WAVE} for hands slice 1. Packages this run: ${JSON.stringify(results.map(r => ({ pkg: r.pkg, status: r.status })))}.
1. In W itself (no lane), export TAYLOR_LIVE2=${HB}/live2 PYTHONPYCACHEPREFIX=${HB}/live2/pycache and run sh tests/run.sh. Report pass/fail counts per section and every failure with its cause. If a failure comes from two merged packages meeting (each passed in its own lane), say which and why; don't fix it.
2. LIVE untouched: (cd ${LIVE} && sha256sum -c --quiet ${HB}/notes/LIVE_sha_before.txt).
3. Lanes left in HB/lanes/ (unmerged work) and HB/notes/merges.log entries from this run.
4. Every file in HB/requests/: who asked, which file, what, whether its owner has already applied it (check W), and which package or the lead should apply it next.
5. Disk: df -h / and du -sh ${HB}.
Write HB/notes/gate_${WAVE}.md with all of that. Change nothing in W. Return the same, short.`, { label: `gate:${WAVE}`, phase: 'Gate', effort: 'high' })

return { wave: WAVE, lead, results: results.map(r => ({ pkg: r.pkg, status: r.status, rounds: r.rounds, must_fix: r.must_fix, should_fix: r.should_fix, merge_output: r.merge_output })), gate }
