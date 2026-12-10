export const meta = {
  name: 'hands-s1-verify-remote',
  description: 'Take a package a remote builder pushed, put it in its own lane, verify adversarially, fix locally, merge into W, then sync the work branch',
  phases: [
    { title: 'Intake', detail: 'branch diff into a fresh lane' },
    { title: 'Verify', detail: 'independent check, fix rounds, merge on pass' },
    { title: 'Sync', detail: 'push the new W to the work branch' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const HB = S + '/hands_build'
const W = HB + '/work/app'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const LANE = `python3 ${HB}/tools/lane.py`
const WT = S + '/trb_work'
const PKG = args.pkg
const SHA = args.sha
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


phase('Intake')
const intake = await agent(`${COMMON}
A remote builder built package ${PKG} and pushed branch work/hands-${PKG} at commit ${SHA} to the repo. The repo worktree is ${WT} (branch work/hands-s1). Bring ONLY this package's own changes into a fresh lane:
1. cd ${WT}; git fetch origin work/hands-${PKG}; check FETCH_HEAD is ${SHA}. Find the merge base with origin/work/hands-s1 (git fetch origin work/hands-s1 first) and list the package's own changes: git diff --name-status <base> ${SHA} -- app/ _work/hands/notes/ _work/hands/requests/.
2. ${LANE} new ${PKG} (a lane copy of the current W). If the lane exists from an earlier round, drop it first with ${LANE} drop ${PKG} and make it again.
3. Apply each app/ change to ${HB}/lanes/${PKG}/app/<same path without app/>: added or modified files from git show ${SHA}:<path>, deleted files removed by explicit path. Never copy whole folders, so nothing merged into W since the builder started is reverted. If a changed file also changed in W since the base (compare git show <base>:<path> with the W copy), stop and report it as a conflict.
4. Copy _work/hands/notes/${PKG}.md to ${HB}/notes/${PKG}.md, and any new or changed _work/hands/requests/*.md to ${HB}/requests/.
5. Run ${LANE} merge ${PKG} (dry run) and report its output.
Return: the file list applied, conflicts (if any), the dry-run output, and the builder's notes summary.`, { label: `intake:${PKG}`, phase: 'Intake', effort: 'medium' })

phase('Verify')
let prior = null, v = null, rounds = 0
for (let round = 1; round <= 3; round++) {
  rounds = round
  v = await agent(verifyPrompt(PKG, round, prior), { label: `verify:${PKG}:${round}`, phase: 'Verify', schema: VS, effort: 'high' })
  if (!v) break
  if (v.verdict === 'pass') break
  prior = v.must_fix
  if (round === 3) break
  await agent(`${COMMON}
Fix round ${round} for package ${PKG} in its lane ${HB}/lanes/${PKG}/app (owned files: HB/lanes/${PKG}/own.txt). The verifier's must-fix items: ${JSON.stringify(v.must_fix)}. Should-fix (do if cheap): ${JSON.stringify(v.should_fix)}.
Read your row in PLAN_slice1 section 5, RECONCILE.md and HB/notes/${PKG}.md first. Fix every must-fix item for real (no weakening tests). Stay inside the lane's owned files; a needed change elsewhere goes in HB/requests/. Then sh tests/run.sh in the lane, ${LANE} merge ${PKG} (dry run only), and add a "Fix round ${round}" section to HB/notes/${PKG}.md. Return what you changed per item and the test results.`, { label: `fix:${PKG}:${round}`, phase: 'Verify', effort: 'high' })
}

phase('Sync')
let sync = null
if (v && v.verdict === 'pass' && v.merged) {
  sync = await agent(`Run: sh ${HB}/tools/sync_branch.sh "${PKG} merged" and return its output verbatim. Do nothing else.`, { label: `sync:${PKG}`, phase: 'Sync', effort: 'low' })
}
return { pkg: PKG, sha: SHA, intake, rounds, verdict: v && v.verdict, merged: !!(v && v.merged), must_fix: v && v.must_fix, should_fix: v && v.should_fix, tests: v && v.tests, merge_output: v && v.merge_output, sync }
