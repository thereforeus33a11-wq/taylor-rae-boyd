export const meta = {
  name: 'merge-alive3-into-live',
  description: 'Merge his voice + closed-app build (alive3) into the live app that now has the 2D body, verify both survive, install, and pack the phone zips',
  phases: [
    { title: 'Merge', detail: '3-way merge alive3 onto live (body2d) in a working copy, resolve conflicts, full suite' },
    { title: 'Verify', detail: 'two independent checks: body2d survived, alive3 survived' },
    { title: 'Fix', detail: 'fix must-fix items, re-verify' },
    { title: 'Install', detail: 'backup, install into live, suite on live, zips + INSTALL + plain-words note' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const A = S + '/alive3'
const M = S + '/merge_a3'
const LIVE = '/home/user/kyoko-agent/taylor/live'

const RULES = `
Hard rules (all stages):
- Venice key: never read, print, copy or log ${LIVE}/venice_key.txt or any key. Tests that need it: write the literal text "dummy" into the copy's own venice_key.txt in a shell trap and remove it afterwards by its explicit absolute path, then confirm it is gone. Never write a key file into ${LIVE} except by the same trap pattern when running the suite there.
- No live Venice calls in this job: $0 spend. Everything is code, tests and stubs.
- Never touch ${LIVE}/data/ (his records) except reading. Never touch ${LIVE}/vendor/ contents.
- Delete only by explicit absolute paths (no rm -rf on globs or variables that could be empty).
- Never open any path containing cb07da2d, any file named *Canon_pack*, or folders refs_excluded, refs_drive, nipref, taylor/nip, adult_cues, adult_femme, fly_half, fire2, nude_*.
- Do not use git in /home/user/kyoko-agent (taylor/ is gitignored there) and do not push anything anywhere. git merge-file on loose files is fine.
- No Claude model names or IDs in any file you write that ships or that the owner reads.
- Keep every safety behaviour: kid guard (minor detection holds), owner switches, quiet hours, held gate. A merge may never weaken one.
- Taylor is an adult man, 22, he/him. Do not change his identity file text beyond what alive3 already changed.
`

const MUSTFIX = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'fail'] },
    mustFix: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, problem: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } },
      required: ['file', 'problem', 'evidence', 'fix'] } },
    shouldFix: { type: 'array', items: { type: 'string' } },
    testsRun: { type: 'string' },
    notes: { type: 'string' },
  },
  required: ['verdict', 'mustFix', 'shouldFix', 'testsRun', 'notes'],
}

phase('Merge')
const merge = await agent(`You are merging two finished builds of Taylor's phone web app.

- BASE: ${A}/base/live (the app both jobs started from).
- OURS (installed, must keep): ${LIVE}. Since BASE it gained the layered 2D body / dress act / look state (body2d). The tarball ${S}/body2d/backups/live_before_body2d.tgz is the app just before body2d.
- THEIRS: ${A}/live (alive3: new brains, wire tag <mind>, feel.js, closed-app life under alive/, runner/, boot/, perms page, guards, identity file sha cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f). The patch is ${A}/deliver/alive3.patch, the file list with modes is ${A}/deliver/FILES.txt, the overlap notes are ${A}/deliver/OVERLAP.txt, the earlier dry run is ${A}/applytest/dryrun_real_now.txt and a 3-way snapshot with conflict markers is in ${A}/applytest/merge3_now/ (taken at 15:52 UTC; ${LIVE} has not changed since, verify that).
- Read ${A}/build/FIXES.md, the delivery notes in the alive3 deliver/ folder and ${S}/body2d/INTEGRATE.md for what each side means.

Do this in a working copy ${M}/live (create ${M}; never edit ${LIVE} in this stage):
1. cp -a ${LIVE} to ${M}/live, but exclude data/ (create an empty data/ instead) and venice_key.txt. Replace vendor/ in the copy with a read-only symlink to ${LIVE}/vendor (that is what alive3 did).
2. For each of the 50 files alive3 modifies: git merge-file (ours=copy, base=BASE, theirs=alive3). Add the 66 new files (check none collides with a body2d file; if one does, merge by hand). Apply the +x modes from FILES.txt.
3. Resolve every conflict region by hand, keeping BOTH sides' behaviour: body2d's appearance import, dress line, ON YOU in runtimeBlock, LOOK_ACT, look state in mind.js/main.js/serve.py, /api/appearance; and alive3's lease, runner hand-off, wire tag, feel, said-memory, guards, perms, closed/senses/awake/hands keys. The prompt must carry both the ON YOU / dress material and alive3's changes. Where alive3 moved or reworded a block body2d also edited, apply body2d's edit to alive3's version.
4. Grep the merged tree for leftover conflict markers (<<<<<<<, =======, >>>>>>>) in every text file.
5. BUILD_ID: use 'alive3-a' (never shipped) consistently wherever it is pinned (js/config.js, serve.py, tests), unless the code requires a different value. IDENTITY.expectedSha256 must equal the sha256 of the merged persona/Taylor_ID.txt (expected cf7c…3d87f, since body2d did not change it; prove it).
6. Recapture tests/unit/mind/fixtures/safety_golden.json at TZ=UTC (see ${A}/build/scripts/recap_safety_fix.mjs) and update tests/e2e/lib/safety_upgrade.json if needed. Before accepting a recapture, diff old vs new and explain every difference in MERGE.md; a difference that is not explained by body2d + alive3 is a bug, not a recapture.
7. Run the FULL suite on ${M}/live with TZ=America/Chicago (every section of tests/run.sh, set +e) using the dummy-key trap, then the UTC golden. Also run him.test "assembly verbatim" with TAYLOR_LIVE2 pointed at ${A}/build/live2 if it skips. Known non-merge failures: tests/e2e/safety.e2e.mjs:284 (sandbox is online → BROWSING golden) and the flaky upgrade.e2e "a tab still running her identity" test. Anything else failing must be fixed.
8. Write ${M}/MERGE.md: every conflict region (file, both sides, resolution), the golden diff explanation, the suite table with counts, BUILD_ID, identity sha, and a sha256 list of every file in ${M}/live that differs from ${LIVE} (excluding data/, vendor/).
${RULES}
Return a short summary: conflicts resolved, suite counts, failures, anything uncertain.`, { label: 'merge', phase: 'Merge' })

let round = 0
let verdicts = []
let fixLog = []
while (round < 3) {
  round++
  phase('Verify')
  const prior = round === 1 ? '' : `\nThis is re-check round ${round}. The fixer's notes so far:\n${fixLog.join('\n---\n')}\n`
  verdicts = await parallel([
    () => agent(`Independent check: did the layered 2D body (body2d) survive a merge? Assume nothing; you have not seen the merge.

- Merged app: ${M}/live (its notes: ${M}/MERGE.md, read them last, after your own check).
- Installed app with body2d: ${LIVE}. App before body2d: ${S}/body2d/backups/live_before_body2d.tgz (extract to ${M}/verify_body/pre, never into ${LIVE}). body2d's own notes: ${S}/body2d/INTEGRATE.md, ${S}/body2d/CODE_REPORT.md.
Check:
1. Every hunk body2d made (diff pre-body2d vs ${LIVE}) is present in ${M}/live, or adapted with the same behaviour. List any hunk that is missing or changed in meaning.
2. rig/, css/app.css, js/appearance.js, js/body.js and the layer atlases are byte-identical to ${LIVE} unless MERGE.md explains why.
3. Run tests/unit/body and the look/dress tests and the e2e that covers the dress act and POST /api/appearance on ${M}/live (dummy-key trap). Then, with Playwright (pre-installed Chromium, launch with no options), serve ${M}/live on a free port with a scratch data dir, open the page, and confirm the body renders in layers, the dress act takes a piece off and back on, and the minor hold keeps the usual outfit on. Screenshots at deviceScaleFactor 1 into ${M}/verify_body/.
4. The system prompt the merged mind builds still includes the ON YOU / dress state lines body2d added.
${RULES}
verdict 'fail' only for a real regression with evidence.${prior}`, { label: `verify:body2d r${round}`, phase: 'Verify', schema: MUSTFIX }),
    () => agent(`Independent check: did the alive3 build (his new voice + life with the app closed) survive a merge? Assume nothing; you have not seen the merge.

- Merged app: ${M}/live (notes: ${M}/MERGE.md, read them last).
- alive3 as built and verified alone: ${A}/live; base it started from: ${A}/base/live; its patch ${A}/deliver/alive3.patch; FILES.txt with modes; its verify verdicts ${A}/verify/ALIVE_VERDICT.md and VOICE_VERDICT.md; fixes ${A}/build/FIXES.md.
Check:
1. Every hunk of alive3.patch is present in ${M}/live, or adapted with the same behaviour. All 66 added files exist with the same sha256 (unless MERGE.md explains a change) and the +x modes from FILES.txt.
2. BRAIN main/backup, wire tag (<think> in-app, <mind> on the wire), feel.js mapping, said-memory seeding, 7-day rerun window, the <wait> cut, the lone hand-tag routing as do, kidguard stripping of mind/keep/type, the lease, runner hand-off/take-back, spend cap 0.50 USD/day, notify kid check on the whole outgoing body, battery only when allowed, termux_env never carries the key, /api/memory object-only, perms page and css.
3. The safety golden recapture: diff ${M}/live/tests/unit/mind/fixtures/safety_golden.json against both ${A}/live's and ${LIVE}'s and confirm each difference comes only from combining the two jobs. A safety line that disappeared is a must-fix.
4. Run tests/unit/alive*, tests/unit/mind, tests/unit/life, the runner tests and the e2e part A on ${M}/live (dummy-key trap, TZ=America/Chicago). Known non-merge failures: safety.e2e.mjs:284 (BROWSING, sandbox online) and the flaky upgrade.e2e "a tab still running her identity" test.
5. The identity pin: sha256 of persona/Taylor_ID.txt equals IDENTITY.expectedSha256 and the README note.
${RULES}
verdict 'fail' only for a real regression with evidence.${prior}`, { label: `verify:alive3 r${round}`, phase: 'Verify', schema: MUSTFIX }),
  ])
  const vs = verdicts.filter(Boolean)
  const must = vs.flatMap(v => v.mustFix)
  log(`round ${round}: ${vs.map(v => v.verdict).join(', ')}; ${must.length} must-fix`)
  if (vs.length === 2 && must.length === 0) break
  if (round === 3) break
  phase('Fix')
  const fx = await agent(`Fix these must-fix items in the merged app ${M}/live (never edit ${LIVE}). Keep both body2d and alive3 behaviour. After fixing, rerun the full suite at TZ=America/Chicago with the dummy-key trap plus the UTC golden, and update ${M}/MERGE.md with a "Fixes round ${round}" section.

Must-fix items:
${JSON.stringify(must, null, 1)}

Should-fix items (do them if cheap and safe):
${JSON.stringify(vs.flatMap(v => v.shouldFix), null, 1)}
${RULES}
Return what you changed (file: change) and the suite counts.`, { label: `fix r${round}`, phase: 'Fix' })
  fixLog.push(String(fx))
}

const finalVs = verdicts.filter(Boolean)
const clean = finalVs.length === 2 && finalVs.every(v => v.mustFix.length === 0)
if (!clean) {
  return { merge, verdicts: finalVs, fixLog, installed: false, note: 'must-fix items remain after 3 rounds; not installed' }
}

phase('Install')
const install = await agent(`The merged app ${M}/live passed two independent checks. Install it and pack the phone update.

1. Backup: tar czf ${M}/backups/live_before_alive3.tgz of ${LIVE} excluding vendor/ (record the vendor folder's file list + sha256 in ${M}/backups/live_before_alive3.vendor.sha256). Check the tarball lists cleanly.
2. Install: copy ${M}/live over ${LIVE} file by file with rsync -a --checksum, EXCLUDING data/, vendor/ (in the copy it is a symlink; never replace ${LIVE}/vendor), venice_key.txt, __pycache__/, node_modules/ and any test scratch. Do not delete files in ${LIVE} unless they were deleted by the merge (list any such file and remove it by explicit path). Then preserve modes from ${A}/deliver/FILES.txt.
3. Prove it: every file in ${M}/live (minus the exclusions) is byte-identical in ${LIVE}; ${LIVE}/data/ untouched (compare a before/after sha256 list you take at step 1).
4. Run the FULL suite on ${LIVE} at TZ=America/Chicago, every section, set +e, with the dummy-key trap (write "dummy" to ${LIVE}/venice_key.txt only if none exists; remove it by explicit path after; confirm gone and that you never read a pre-existing one). Expected only the known non-merge fails (safety.e2e.mjs:284 BROWSING, the flaky upgrade.e2e test).
5. Zips into ${S}/phone_swap/zips_alive3/: build with ${S}/live2/build_zips.py (read it first; adapt paths in a copy you save next to the zips if needed) → taylor-live.zip (slim) and taylor-live-full.zip (with the engine files). Write zipcheck_alive3.py from ${S}/phone_swap/zips_body2d/zipcheck_body2d.py (rig reference = ${LIVE}/rig as installed; add: alive/, runner/, boot/ present; boot scripts and tools/taylor-reply.sh +x inside the zip; no data/, no venice_key.txt, no key-like text, no set-aside content, no Claude model names; doc pin matches). Run it; it must pass.
6. INSTALL.md in the zips folder, plain words, same style as ${S}/phone_swap/zips_body2d/INSTALL.md: upgrading from the 2D-body version (stop server, unzip over, keep data, Accept the new identity file once), the new phone setup for his closed-app life (Termux:API app + pkg, Termux:Boot, python setup.py --boot, the Permissions page, the 0.50 USD/day closed-app cap and where to change it, how to switch his brain), plus a fresh-install path. Base the alive3 parts on ${A}/deliver/FOR_THE_USER.md and the merged README.md. No Claude model names.
7. ${M}/FOR_THE_USER.md: short, plain, what changed for him and what the owner has to do on the phone, the before/after thought examples from ${A}/deliver/FOR_THE_USER.md, and the things that can only be checked on the real phone.
${RULES}
(For this stage the install into ${LIVE} is allowed, as described above.)
Return: backup path, files installed/removed counts, data untouched proof, suite table, zip sizes + sha256, zipcheck result, paths written.`, { label: 'install+zips', phase: 'Install' })

return { merge, verdicts: finalVs, fixLog, installed: true, install }
