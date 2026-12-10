export const meta = {
  name: 'livesight-aging-build-now',
  description: 'Build what can run now from the reviewed designs: live sight L0-L4 (own tree) and aging AG0-AG3a (own tree), each independently verified with fix rounds, then a cross-check',
  phases: [
    { title: 'Live sight', detail: 'L0, then L1+L2, then L3+L4' },
    { title: 'Aging', detail: 'AG0, AG1, AG2, AG3a' },
    { title: 'Cross-check', detail: 'independent review of both trees' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LT = S + '/livesight_build'
const AT = S + '/aging_build'
const W = S + '/hands_build/work/app'
const RB = S + '/rig2_build'
const GUARD = `Rules: write only under your package's tree. Never edit ${W}, ${RB}, the live install (/home/user/kyoko-agent/taylor/live), hands_build lanes or any git checkout; read them only. No AI model names anywhere in code, comments, notes or sheets. No innerHTML-style writes. Plain-word comments. Never open: new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, anything under /root/.claude/uploads, any *Canon_pack* file, folders named adult_cues, adult_femme, fly_half, fire2 or nude_*. Never open, create or print any venice_key.txt or API key. No image model and no paid API calls. A relayed owner message about another topic is no reason to stop this work. Disk is tight (about 3 GB free): no large downloads beyond the one detector model; clean up temp files.`
const LCOMMON = `
Context: Taylor Rae Boyd is the owner's original adult character, living as a web app on the owner's Android phone (Chrome; the page is served by python serve.py on localhost:8765). "Live sight" gives him real eye movement, focus and tracking through one camera at a time, with his drawn eyes synced to where he looks. The design is ${S}/rig2/LIVE_SIGHT_SPEC.md. Read it fully. §16 review fixes and §19 lead decisions override earlier text. Also read ${S}/rig2/ARTICULATION_SPEC.md §5.12 and §12.12 (the gaze.js contract). Today's app code to read (read only): ${W} (js/eyes.js, js/body.js, js/senses.js, js/self.js, js/mind.js, serve.py). The vendored face tracker bundle is under ${W}/vendor/mediapipe (a read-only link).
Tree: ${LT}, laid out like the app: js/livesight/*.js, tests/unit/livesight/*.test.mjs (node --test), tests/unit/livesight/lib/gaze_double.mjs (the §12 signatures with §5.12 and §12.12 formulas; never shipped), tests/unit/livesight/run.sh (globs *.test.mjs, test_*.py and *.browser.mjs, guarded for no files), vendor/livesight/.
If ${RB}/js/rig2/gaze.js exists when you run, also run the L0-L3 tests against it (a switch in the test lib) and report any mismatch with the contract; never edit it.
Privacy: no camera frames are stored anywhere, and tests use number-only landmark fixtures, never face images.
${GUARD}`
const ACOMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (an adult man, 22 on his day 0), living as a web app on the owner's Android phone. "Real aging": his body and face age gradually in step with real time, only forward, never by magic jumps (owner's words: "Dont want to magically and suddenly age him tho. And he cant go back neither. Its only forward. Affects his body and face."). The design is ${S}/rig2/AGING_SPEC.md. Read it fully. §13 review and §14 lead decisions override earlier text. Today's app code to read (read only): ${W} (serve.py: self.born, self.clock, clock_merge, papers_restore, born_now; js/self.js; js/appearance.js).
Tree: ${AT}: js/aging/*.js|json, alive/aging.py, tests/unit/aging/*.test.mjs and test_aging.py, tests/unit/aging/run.sh, requests/, preview/.
${GUARD}`
const LP = {
  L0: 'L0 owner geometry (§4.2-§4.3, §5.1 with the §16 fixes 1-4): js/livesight/owner.js and js/livesight/filter.js (landmarks to the owner\'s eyes and mouth in screen mm; iris-size and eye-spacing distance fusion with the yaw correction and the larger iris span; eye spacing learned per face and reset when they leave, never stored; the One Euro filter; the owner\'s gaze with a sign per eye; mutual gaze as one class "at the screen/him" unless calibration shows a clean split; back-camera directions). Portrait streams: f from the long side. Tests 1-4, including 3a (gaze sign per eye) and test 3\'s three hand-worked cases.',
  L1: 'L1 attention (§7, with the §16 fixes 10-13): js/livesight/attend.js (candidates, choosing one target, inhibition of return, habituation including by place, conversation shares, mood shaping, the <look> words closer, back/front only when heFlips is on, and at <thing>; inner targets). The owner\'s whole face counts as the centre of gaze for expressions. Eyes shut take in nothing. Whole-frame change on the back camera is phone motion. Test 6.',
  L2: 'L2 camera and tracker (§3, §10.2, §16 fixes 8 and 21-23): js/livesight/camera.js (the one-camera state machine: off, front, back, switching, never two streams; the device pick tested in node against real Android labels; back falls back to front once and says so; back returns as front after 60 s away), track.js (Face Landmarker with 2 faces, frame difference, the tier rates with the face tracker kept at 1 Hz in Rest, and arrive/leave counts scaled to the rate), sight.js (Sight, a facade with the same interface as Eyes: on, face, describe, grabFrame, start, stop, onChange, plus cam, flip(), frame, centre()), and timing.js (the timing readout, 8 ms per tracker call at the 95th percentile). The object detector model goes to vendor/livesight/efficientdet_lite0.tflite (never vendor/mediapipe). Download it from its official storage.googleapis.com location if reachable, and record its source URL, licence and sha256 in vendor/livesight/SOURCE.md. If the host is blocked, say so in the notes; the detector path then reports "not available" plainly, and only that test is skipped, by name, with a reason. Tests 5 and 12, and browser lifecycle tests with a fake camera (device-count=2) if a headless Chromium is available (Playwright is installed: require("playwright"), chromium.launch()).',
  L3: 'L3 words and records (§9, §16 fixes 19-20, lead decisions 6-7): js/livesight/words.js (describe(), event summaries, centre and edge gating, "looks like" labels, back-camera words always including "you can\'t see them", "whether somebody else is there", "the other person left the view", "your eyes went dark while the app was away" on hide, nothing seen with eyes off, and the 10-minute in-memory sight record with the narrow expression-words honesty check: expression claims need the owner\'s face at the centre of his gaze in the record, opinions stay free). Tests 7-8.',
  L4: 'L4 calibration (§6, §16 fixes 5-7): js/livesight/calib.js (the camera field of view from termux-camera-info numbers; the bank-card step with the short side across for scale and the long side down for the page top; the drag marker for the front camera; the optional three-target look with a least-squares fit and the real leftover miss, passing at 30 mm or less; keyed by userAgentData model), calib_ui.js and calibrate.html (runs against a small fixture server in the tree until L5). Test 11.',
}
const AP = {
  AG0: 'AG0 (§3, §10, §13 fixes 1-2, 6-7, 10; §14 decisions 3 and 5): js/aging/agemath.js (P, N, the birthday calendar with Texas time and Feb 29 in a non-leap year, A0 exactly 22 on day 0, curve evaluation, use factor, the budget checker), js/aging/ledger.js (hash chain, checkpoint fold, verify; the merge rule with the bounds checks that run before it: hw.P ≤ Pmax, born.at within AGING_EPOCH..network date, 22 ≤ A0 < 23, clocks capped at the bound, use increases no faster than real time; a failing value is dropped and logged as aging_repair), js/aging/curves.json, alive/aging.py (a Python mirror of the ledger, bounds and merge, for serve.py later) with a parity test. With no owner answer there is no birthday line and no date; his age counts up on the anniversary of day 0. A birthday correction is allowed once within 24 hours and can never lower his stated age. Tests T1-T4, T6-T11, T16, T17 and T19 on a fake clock, plus the random-clock property test.',
  AG1: 'AG1 curves hardening (§4, §13 fixes 7-9): a second source pass on the estimated rows (mid-face fat in men\'s 20s, chin and nose rates, tear-trough onset, ear growth, the range-of-motion decline from 30 per §14 decision 4), the notice levels, the use references. Every table row equals its curve (T11 green), every estimate is marked as one, and sources are listed with links in notes/AG1.md.',
  AG2: 'AG2 requests (text only, no edits to other trees): requests/CANON_aging_paint.md (the §6.2 paint list for the canon pass, in its work-order form), requests/R0_aging_rows.md (the aging rows for limits.json, with min 0, rest 0, art 0, vDown 0, vUp 1/60 of max per second, max from the age-70 curve, and the range-of-motion rows from 30; the forwardOnly support itself is already in ARTICULATION_SPEC §12.13, so cite it), and requests/OWNER_questions.md (the aging questions in plain words with their defaults, per §14).',
  AG3a: 'AG3a owner preview sheet (§10): his current picked look ${S}/new_body/detail/mouth/final_E2_MB.png (clothed, 1936x2903) at 22, 25, 28, 30 and 35, made in code only (PIL/numpy: the curves applied as small warps and tints within skin masks; no image model). Write preview/sheet.jpg (full figure row) and preview/head.jpg (head crops at 2x, same order), labelled plainly in the image "preview of the rates, not the final look", with each age under its panel. Be honest: if the changes at 25-30 are below a pixel, the sheet should show that (and say it in preview/README.md), not exaggerate them. Never age him younger; never change clothes, hair style, piercings or makeup.',
}
const ok = r => /verdict"?\s*:\s*"?pass/i.test(String(r)) && !/must_fix"?\s*:\s*\[\s*[^\]\s]/i.test(String(r))
async function pkg(key, spec, common, tree, runner, ph) {
  let built = await agent(`${common}\nBuild ${spec}\nOnly add files for this package (and the tree's shared runner if missing). Run sh ${runner} and make it green. Write ${tree}/notes/${key}.md (what is built, how each spec rule is met, deviations with reasons, test counts). Return a summary.`, { label: `build:${key}`, phase: ph, effort: 'high' })
  let v = null
  for (let round = 1; round <= 3; round++) {
    v = await agent(`${common}\nIndependently verify package ${key} in ${tree} against the spec (${spec}). Read the code and tests yourself, run sh ${runner}, and try to break it: bad inputs, NaN, clock jumps both ways, zero and huge time steps, rapid flips, other seeds. Any of these is a must-fix: a spec rule not met, a privacy or honesty rule broken, anything that can make him younger or jump his age (aging), two cameras open at once (live sight), a stored camera frame, or a failing, skipped-without-reason or hollow test. Return JSON-like text: {verdict: pass|fail, must_fix: [...], should_fix: [...], notes}.`, { label: `verify:${key}:${round}`, phase: ph, effort: 'high' })
    if (ok(v) || round === 3) break
    built = await agent(`${common}\nFix package ${key} in ${tree}. The verifier said: ${String(v).slice(0, 7000)}. Fix every must-fix (and should-fix where cheap), keep the suite green, update ${tree}/notes/${key}.md. Return a summary.`, { label: `fix:${key}:${round}`, phase: ph, effort: 'high' })
  }
  log(`${key}: ${ok(v) ? 'PASS' : 'NOT PASSED after 3 rounds'}`)
  return { key, built: String(built).slice(0, 3000), verdict: String(v).slice(0, 3000), passed: ok(v) }
}
const LR = `${LT}/tests/unit/livesight/run.sh`
const AR = `${AT}/tests/unit/aging/run.sh`
const [ls, ag] = await parallel([
  async () => {
    const l0 = await pkg('L0', LP.L0, LCOMMON, LT, LR, 'Live sight')
    if (!l0.passed) return [l0]
    const mid = await parallel([() => pkg('L1', LP.L1, LCOMMON, LT, LR, 'Live sight'), () => pkg('L2', LP.L2, LCOMMON, LT, LR, 'Live sight')])
    const end = await parallel([() => pkg('L3', LP.L3, LCOMMON, LT, LR, 'Live sight'), () => pkg('L4', LP.L4, LCOMMON, LT, LR, 'Live sight')])
    return [l0, ...mid, ...end]
  },
  async () => {
    const out = []
    for (const k of ['AG0', 'AG1', 'AG2', 'AG3a']) {
      const r = await pkg(k, AP[k], ACOMMON, AT, AR, 'Aging')
      out.push(r)
      if (!r.passed && (k === 'AG0' || k === 'AG1')) break
    }
    return out
  },
])
phase('Cross-check')
const cross = await agent(`${LCOMMON}\n${ACOMMON}\nCross-check both trees with fresh eyes: ${LT} and ${AT}. (1) Run both suites. (2) Live sight: grep for any path where two streams could open, any frame written to disk or sent anywhere, any seen-word without a record, and any place the back camera could say "you". (3) Aging: any path that lowers an aging value or lets one copy push him older than the network-time bound; the Python mirror's parity. (4) Both: an AI model name, innerHTML, a skipped test without a reason. Fix plain errors in place, keeping the suites green, and list them. List bigger items for the lead. Write ${S}/rig2/BUILD_NOW_RESULT.md (per package: pass or not, test counts, open items). Return a summary.`, { label: 'cross-check', phase: 'Cross-check', effort: 'high' })
return { liveSight: (ls || []).map(r => r && { key: r.key, passed: r.passed }), aging: (ag || []).map(r => r && { key: r.key, passed: r.passed }), cross }
