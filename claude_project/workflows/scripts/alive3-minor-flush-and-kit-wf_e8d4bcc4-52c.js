export const meta = {
  name: 'alive3-minor-flush-and-kit',
  description: 'Close the 1.5 s window before the server learns a minor is here, wire the kit hook to what he has on, verify, install, re-zip',
  phases: [
    { title: 'Fix', detail: 'people.js flush on minor flag, kit hook from the look state, tests' },
    { title: 'Verify', detail: 'two independent checks' },
    { title: 'Install', detail: 'install the delta, suite on live, rebuild and check the zips' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const M = S + '/merge_a3'
const W = S + '/a3fix'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const RULES = `
Hard rules:
- Never read, print or copy any venice_key.txt. Tests use the dummy-key trap: write "dummy" into the copy's own venice_key.txt only if none exists, remove it by explicit absolute path afterwards, confirm it is gone.
- No live Venice calls, $0. Never touch ${LIVE}/data/ or ${LIVE}/vendor/ contents.
- Delete only by explicit absolute paths. No git in /home/user/kyoko-agent; push nothing.
- No Claude model names in anything that ships.
- A change may only tighten the kid guard, switches, quiet hours, held gate or lease, never loosen one.
- Never open paths with cb07da2d, *Canon_pack*, refs_excluded, refs_drive, nipref, taylor/nip, adult_cues, adult_femme, fly_half, fire2, nude_*, new_body_refs.`
const MF = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, mustFix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'mustFix', 'notes'] }

phase('Fix')
const fix = await agent(`Work in a fresh copy: cp -a ${LIVE} to ${W}/live excluding data/ (make an empty data/) and venice_key.txt; make vendor/ a read-only symlink to ${LIVE}/vendor. Never edit ${LIVE} in this stage.
Background: ${M}/MERGE.md and the two verifier notes in ${M} (verify_body/, and the alive3 check) describe two open items.
1. KID-GUARD WINDOW. js/people.js only writes people.json about 1.5 s after a minor flag is set (the _save debounce). In that window the server does not yet know, so a POST /api/appearance that takes off part of his usual outfit got 200 instead of 409 hold. Close it: when a minor flag is set (the paths around js/people.js lines 380-401 and 465-473, and anywhere else that sets here.minor or r.minor), save to the server at once with no debounce, and make sure the page's own look writes (js/look.js / appearance code) check the page's local minor state too and refuse with the same hold the server gives. Check serve.py's /api/appearance hold reads the freshest flag. Add tests: a unit test that the flag reaches the server without waiting for the debounce, and an e2e that a direct POST /api/appearance right after "I'm 15" is held (409), with no sleep in between.
2. KIT HOOK. alive3 left a 'kit' parameter in checkSpeech/claimAllowed so speech about "my boots" is checked against what he has on now; it still uses the fixed §2 KIT. Wire it: pass kit from the current look state (body2d's onList(look.state) or equivalent) in _speechCtx; when no look is available (closed app / runner), keep the §2 KIT fallback. Add a test: with boots off, "love these boots" is treated the same as any other claim about something he isn't wearing, per the existing claim rules; with boots on, it is allowed.
3. Run the FULL suite on ${W}/live (TZ=America/Chicago, every section, set +e, dummy-key trap; TAYLOR_LIVE2 at a scratch folder under ${W} whose parent has a venice_help symlink to ${S}/venice_help so "assembly verbatim" runs). Known: safety.e2e.mjs:284 fails only with the dummy key (passes 4/4 with no key file; run that too).
4. If the safety golden changes, explain every difference; an unexplained one is a bug.
5. Write ${W}/FIX.md: each change (file, lines, why), tests added, suite table, and a sha256 list of changed files vs ${LIVE}.
${RULES}
Return a short summary.`, { label: 'fix', phase: 'Fix', effort: 'high' })

phase('Verify')
let vs = await parallel([
  () => agent(`Adversarial check of a kid-guard fix in ${W}/live (compare with the installed ${LIVE}; notes in ${W}/FIX.md, read them after your own look). The bug: after someone says they are a minor, the server learned it only ~1.5 s later, so a POST /api/appearance changing his outfit could get 200 in that window. Try hard to break the fix: race a POST right after the minor message (no sleep), several tabs, a reload in between, the runner holding him, the server restarting, a minor flag set by typing vs speech, and the owner switching. Use Playwright (pre-installed chromium, launch() with no options) against ${W}/live/serve.py on a free port with a scratch --data dir and no key file, or the existing e2e harness. Also confirm nothing else got looser (diff every changed file). verdict fail only with evidence.${RULES}`, { label: 'verify:minor', phase: 'Verify', schema: MF, effort: 'high' }),
  () => agent(`Independent check of the kit-hook wiring in ${W}/live (compare with ${LIVE}; notes in ${W}/FIX.md, read them last). Confirm: speech/claim checks use what he has on now when a look is loaded, fall back to the §2 KIT when no look (runner/closed app), and no other guard changed. Run tests/unit/mind, tests/unit/look and the look/upgrade/safety e2e on ${W}/live (TZ=America/Chicago, dummy-key trap; safety.e2e.mjs:284 fails only with the dummy key, so rerun it with no key file). Diff every changed file against ${LIVE} and flag anything outside the two stated fixes. verdict fail only with evidence.${RULES}`, { label: 'verify:kit', phase: 'Verify', schema: MF, effort: 'high' }),
])
let must = vs.filter(Boolean).flatMap(v => v.mustFix)
if (must.length || vs.filter(Boolean).length < 2) {
  await agent(`Fix these must-fix items in ${W}/live (never ${LIVE}), rerun the full suite as before, and add a "Round 2" section to ${W}/FIX.md:\n${JSON.stringify(must, null, 1)}${RULES}`, { label: 'fix:r2', phase: 'Verify', effort: 'high' })
  vs = await parallel([
    () => agent(`Re-check ${W}/live after a second fix round (${W}/FIX.md "Round 2"). The earlier must-fix items were: ${JSON.stringify(must)}. Confirm each is fixed with evidence (tests or a Playwright race), and that nothing else loosened. verdict fail only with evidence.${RULES}`, { label: 'verify:r2', phase: 'Verify', schema: MF, effort: 'high' }),
  ])
  must = vs.filter(Boolean).flatMap(v => v.mustFix)
  if (must.length || !vs.filter(Boolean).length) return { installed: false, fix, verdicts: vs }
}

phase('Install')
const inst = await agent(`Install the verified fix and rebuild the phone zips.
1. Backup: tar czf ${W}/backups/live_before_a3fix.tgz of ${LIVE} excluding vendor/ and data/ (record a sha256 list of ${LIVE}/data before).
2. Copy only the files listed as changed/added in ${W}/FIX.md from ${W}/live into ${LIVE} (rsync -a --checksum with explicit paths; never data/, vendor/, keys, __pycache__). Prove byte-identity for every file in ${W}/live vs ${LIVE} (excluding data/, vendor/), and that data/ is unchanged.
3. Run the full suite on ${LIVE} as in ${M}/run_installed/run_suite.sh (TZ=America/Chicago, dummy-key trap only if no key file exists, never read an existing one). Then safety.e2e with no key file.
4. Rebuild the zips into ${S}/phone_swap/zips_alive3/ with ${S}/phone_swap/zips_alive3/build_zips_alive3.py (overwrite taylor-live.zip and taylor-live-full.zip), run zipcheck_alive3.py, it must pass. Update INSTALL.md and ${M}/FOR_THE_USER.md only if something the owner sees changed (keep it plain; add one line that his look is checked against what he has on).
5. Stop any test server you started.
${RULES}
(For this stage installing the listed files into ${LIVE} is allowed.)
Return: files installed, data proof, suite table, zip sizes + sha256, zipcheck result.`, { label: 'install+zips', phase: 'Install', effort: 'high' })
return { installed: true, fix, verdicts: vs, inst }
