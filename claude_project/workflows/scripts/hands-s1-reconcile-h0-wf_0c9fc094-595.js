export const meta = {
  name: 'hands-s1-reconcile-h0',
  description: 'Reconcile the hands slice 1 plan with the alive3 app, then build H0 (base, baseline, golden, skeleton) and check it',
  phases: [
    { title: 'Reconcile', detail: 'two readers compare the plan with the current app; one writes RECONCILE.md' },
    { title: 'H0', detail: 'copy the base, cut the vendor link, baseline, golden, skeleton, standing checks' },
    { title: 'Check', detail: 'an independent check of H0 and of LIVE being untouched' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const HB = S + '/hands_build'
const W = HB + '/work/app'
const LIVE = '/home/user/kyoko-agent/taylor/live'

const COMMON = `
Paths: S=${S}; HB=${HB}; W=${W} (the tree the build edits); LIVE=${LIVE} (his installed app).
Inputs: HB/PLAN_slice1.md (the plan), HB/MAP_slice1.md (the map, written against an older base), HB/PLAN_CHANGES.md (every review change and where it landed),
HB/NATIVE_BROWSER.md, S/hands/PHASE1_DESIGN.md ("design §n"), S/hands/PHASE2_OUTLINE.md, S/taylor/fix14/DECISIONS.md (entries CG, CH, CO, CQ..DK cover alive3 and its fix a3fix).
Taylor is the app's character: an adult man (he/him). The app runs on the owner's Android phone (Termux, python serve.py on localhost:8765, Chrome).

Rules for you:
- LIVE is READ ONLY. Never write, move, chmod or delete anything under LIVE. W/vendor engine folders are symlinks into LIVE/vendor: never write through them.
- Never open or read any file named venice_key.txt anywhere. Tests that need one write the word dummy into the test tree's own venice_key.txt and delete it by its explicit absolute path.
- Never open paths containing cb07da2d, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, or any canon pack upload. This work needs no images.
- Disk is tight (about 4 GB free on /). Never copy LIVE/vendor. Keep test scratch under the TAYLOR_LIVE2 dir you are given. Delete only by explicit absolute paths, never rm -rf on a variable or a glob.
- No git push, no network beyond what the plan names, no package installs.
- Code and docs never name an AI model, never add an AI-disclosure line, no disclaimers or warnings in docs; plain words.
- FIXED (never a switch): nothing sexual involving minors (KidGuard covers everything his hands touch); the owner's switches, Pause and Stop always work at once; the Venice key never reaches pages, add-ons, logs or zips.
`

const FINDINGS = {
  type: 'object',
  properties: {
    base_check: { type: 'string', description: 'which base applies per PLAN section 1 and the evidence' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          packages: { type: 'string', description: 'H-ids affected, e.g. "H1a, H23"' },
          area: { type: 'string' },
          plan_says: { type: 'string' },
          live_now: { type: 'string', description: 'what LIVE has now, with file and function names' },
          amendment: { type: 'string', description: 'the concrete change to the plan' },
          severity: { type: 'string', enum: ['blocker', 'change', 'note'] },
        },
        required: ['packages', 'area', 'plan_says', 'live_now', 'amendment', 'severity'],
      },
    },
    free_will_status: { type: 'string', description: 'state of the three Free-will items (H3) in current LIVE code' },
  },
  required: ['base_check', 'findings', 'free_will_status'],
}

phase('Reconcile')
const readers = await parallel([
  () => agent(`${COMMON}
You are reconciling the hands slice 1 build plan with the app as it is NOW. The plan and map were written on 9 Dec against the body-update base, before alive3 (his closed-app life and own voice) and a3fix merged into LIVE. alive3 already added names this plan also uses: switches.hands, house.hands.phoneAllowed, a handsLimits Safety item, /api/hand and phone moves (alive/phonehands.py), a lease with a FENCED list (harness LEASE_FENCED), ROUTES options shaped {fenced, raw, token}, closed.* / senses.* / awake keys, a Node runner (runner/), boot/, tests/run.sh sections for alive.
YOUR LENS: the server and the house. Read PLAN_slice1 sections 0-4 and packages H0, H1a, H1b, H4, H5, H9, H11, H12, H19, H24, H25, H26, H29, the map's matching sections, and PLAN_CHANGES. Then read in LIVE: serve.py (route table, house/switches/safety/pairing, owner token or cookie, lease, fenced prefixes), alive/*.py, runner/*.mjs, boot/, setup.py, tests/run.sh, tests/unit/*/run.sh, tests/unit/alive/*, tests/e2e/lib/harness.mjs, tests/stubs/.
Report every place the plan no longer fits: a name, route, key, option shape, file or test layout that alive3 already took or changed; ownership collisions; things the plan builds that alive3 already built (reuse them, don't duplicate); and anything that would break alive3 if built as written. For each give the concrete amendment. Also say which base applies per PLAN section 1. Read only; write nothing.`,
    { label: 'reconcile:server', phase: 'Reconcile', schema: FINDINGS }),
  () => agent(`${COMMON}
You are reconciling the hands slice 1 build plan with the app as it is NOW. The plan and map were written on 9 Dec against the body-update base, before alive3 (his closed-app life and own voice) and a3fix merged into LIVE. alive3 already added names this plan also uses: switches.hands, house.hands.phoneAllowed, a handsLimits Safety item, HAND_NOT brackets and house.hands_on/off in js/mind.js, the A4 hands block in js/self.js, the Settings switch #swHands in js/main.js and index.html, js/brains.js, js/wiretag.js (<think> and <mind> on the wire), js/feel.js; a3fix added holdBreak in look.js/appearance.js and _kit() in mind.js.
YOUR LENS: the page and his mind. Read PLAN_slice1 sections 0-4 and packages H2, H3, H10, H13, H14, H15, H16, H17, H18, H20, H21a, H21, H22, H23, H27, the map's matching sections, and PLAN_CHANGES. Then read in LIVE: js/main.js, js/mind.js (TAG_NAMES, OPEN_RE, the hands verbs and brackets), js/self.js (runtimeBlock, the RIGHT NOW block, A4), js/guards.js, js/safety.js (handsOn, safetyOn, handsLimits), js/senses.js, js/life.js, js/look.js, js/appearance.js, js/body.js, js/bodies/*, js/brains.js, js/wiretag.js, js/config.js, index.html (Settings groups), README.md.
Report every place the plan no longer fits: a name, element id, switch, Settings group, bracket key, RIGHT NOW line, or file layout alive3 already took or changed; ownership collisions; what alive3 already built that the plan should reuse; what would break alive3 if built as written. Check the three Free-will items H3 fixes (the quiet cue after a lookup-only or gate-cut free turn; answer-then-search holding says only on LOOKUP_ASK; lip studs) against the current code and report their real state. For each finding give the concrete amendment. Read only; write nothing.`,
    { label: 'reconcile:page', phase: 'Reconcile', schema: FINDINGS }),
])
const got = readers.filter(Boolean)
log(`reconcile readers returned ${got.length}/2, ${got.reduce((n, r) => n + r.findings.length, 0)} findings`)

const recon = await agent(`${COMMON}
Two readers compared the hands slice 1 plan with the app as it is now (LIVE = alive3 + a3fix). Their findings, as JSON:
${JSON.stringify(got)}

Check every finding marked blocker or change against the files yourself (a reader can be wrong), then write ${HB}/RECONCILE.md: the binding amendments every builder follows on top of PLAN_slice1 and PLAN_CHANGES. Sections:
1. Base: which base (PLAN section 1) and why.
2. Shared names, one table: name or key | alive3 meaning | slice 1 meaning | the one rule. It must settle: one switches.hands (what 'on' means now for both the phone moves and his own-phone hands, or whether slice 1 needs its own sub-keys under house.hands); one house.hands block holding alive3's phoneAllowed and slice 1's keys; the ROUTES option shape (alive3 {fenced, raw, token} vs slice 1 {pair, switches, safetyOff, max}: one merged shape, how existing alive3 routes keep working); the Settings group (#handsGroup or what exists) and #swHands; Safety item names (handsLimits vs the plan's new keys); bracket keys; the lease FENCED list and where hands routes sit; owner pairing covering alive3's keys (closed.*, senses.*, awake, hands.phoneAllowed, switches.hands); TAG_NAMES export with wiretag.
3. Per package H0..H29: only the packages that change, with the exact amendment.
4. Ownership table changes (PLAN section 4) for files alive3 added or that now have new owners; test runner layout (tests/run.sh lists files by name; where hands globs go; alive test sections stay).
5. Things alive3 already built that slice 1 reuses instead of duplicating.
6. Free-will items: real state and what H3 still does.
7. Anything you could not settle, with your chosen default and why.
Decide; don't leave open questions for builders. Keep it tight and concrete (function names, not line numbers). Return a short summary of the main decisions.`,
  { label: 'reconcile:write', phase: 'Reconcile' })

phase('H0')
const h0 = await agent(`${COMMON}
Build package H0 of the hands slice 1 plan: read HB/PLAN_slice1.md section 1 (rules for every package), section 3 parts H0 needs (3.3 hands/__init__.py, 3.8 hands_words.js), H0 itself, PLAN_CHANGES (M1 vendor link and any H0 changes), and HB/RECONCILE.md (binding amendments; it wins over the plan where they differ).
Facts for this run:
- The base is LIVE (alive3 + a3fix installed; LIVE/vendor is a real directory with asr, kokoro, mediapipe, voice). Copy LIVE to W and to HB/base/app with rsync or cp, EXCLUDING vendor/, data/ contents (make an empty data/ dir), any venice_key.txt, __pycache__ and *.pyc. Then make W/vendor and HB/base/app/vendor real dirs with one symlink per engine folder into LIVE/vendor/<name> plus real new folders vendor/fonts and vendor/quickjs, exactly as H0 says. Check readlink -f for W/vendor, W/vendor/fonts and W/vendor/quickjs is under W; list find W -type l in HB/notes/H0.md; cut any other link into LIVE.
- Make HB/base/app read-only after copying (chmod -R a-w on HB/base/app itself only, never on the symlink targets: use find HB/base/app -not -type l).
- Test scratch: export TAYLOR_LIVE2=${HB}/live2 and PYTHONPYCACHEPREFIX=${HB}/live2/pycache. The baseline is sh tests/run.sh run in W (no --live). Save its full log to HB/notes/baseline.log. Known flakes: two upgrade.e2e time-of-day tests at night UTC (pass with TZ=Asia/Tokyo), and safety.e2e "an old house.json reads exactly as before" fails only when a venice_key.txt is present: record, don't fix.
- Then the RIGHT NOW golden, the skeleton (hands/__init__.py and empty modules, js/hands_words.js, css files, tests/unit/hands/run.sh, tests/run.sh gains the hands runner and the hands_*.e2e.mjs glob) and the three standing checks (brackets, owner_routes, runners), exactly as the plan and RECONCILE say. Add the owner routes alive3 added to owner_routes.test.mjs's list if RECONCILE says so.
- Done = baseline recorded, W/vendor real, golden and the three standing checks pass on W, sh tests/run.sh on W as green as the baseline. Write HB/notes/H0.md (what you did by file and function name, the base sha list path, the symlink list, the baseline result counts, anything left for later).
Return: base used, baseline pass/fail counts and which tests failed, new test counts, and the full path of every file you created or changed in W.`,
  { label: 'build:H0', phase: 'H0' })

phase('Check')
const check = await agent(`${COMMON}
Independently check package H0 of the hands slice 1 build (HB/PLAN_slice1.md H0, HB/RECONCILE.md, HB/notes/H0.md). Assume nothing the builder wrote is true until you see it. Check:
1. LIVE untouched: recompute (cd ${LIVE} && find . -path ./vendor -prune -o -type f ! -name venice_key.txt -print0 | sort -z | xargs -0 sha256sum) and diff against HB/notes/LIVE_sha_before.txt; recompute (cd ${LIVE} && find vendor -type f -printf '%s %p\\n' | sort -k2 | sha256sum) and compare to HB/notes/LIVE_vendor_list_sha.txt. Report any difference exactly.
2. W/vendor and HB/base/app/vendor are real dirs; only the four engine symlinks point into LIVE; vendor/fonts and vendor/quickjs resolve under W; no other symlink in W or HB/base/app points into LIVE; no venice_key.txt or data in W or the base copy.
3. The golden test really builds runtimeBlock from a fixed fixture in the three houses and compares to stored sha256 values taken from the base (not a test that can't fail). Prove it can fail: in a throwaway copy under ${HB}/live2/h0check (cp -r W there, excluding vendor), change one RIGHT NOW line and run the golden; it must fail. Delete the throwaway copy by its explicit path afterwards.
4. The three standing checks can fail: in the same kind of throwaway copy, plant a literal "[Your " string in a file under hands/, an owner route string in js/screen.js or a space/ file, and an unlisted test file; each check must fail. Clean up.
5. Run sh tests/run.sh in W with TAYLOR_LIVE2=${HB}/live2 and PYTHONPYCACHEPREFIX=${HB}/live2/pycache; compare with HB/notes/baseline.log.
6. The skeleton matches the plan and RECONCILE (hands/__init__.py MODULES/init/dispatch, empty modules with ROUTES = [], js/hands_words.js, runners).
Fix nothing yourself except trivial typos in tests you can show are wrong; report everything else. Return a verdict (pass, or the list of must-fix items) with evidence.`,
  { label: 'check:H0', phase: 'Check', effort: 'high' })

return { reconcile: recon, h0, check }
