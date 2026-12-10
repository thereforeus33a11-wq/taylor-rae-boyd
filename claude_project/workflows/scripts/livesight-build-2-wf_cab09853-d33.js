export const meta = {
  name: 'livesight-build-2',
  description: 'Live sight continued: L0 fix with lead rulings FZ and verify, then L1+L2, then L3+L4, each independently verified with fix rounds; then a cross-check',
  phases: [
    { title: 'L0', detail: 'fix + verify' },
    { title: 'L1-L2', detail: 'build + verify' },
    { title: 'L3-L4', detail: 'build + verify' },
    { title: 'Cross-check' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LT = S + '/livesight_build'
const W = S + '/hands_build/work/app'
const RB = S + '/rig2_build'
const GUARD = `Rules: write only under ${LT} (plus one request file, where a step says so). Never edit ${W}, ${RB}, the live install (/home/user/kyoko-agent/taylor/live), hands_build lanes or any git checkout; read them only. No AI model names anywhere in code, comments, notes or sheets. No innerHTML-style writes. Plain-word comments. Never open: new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths containing cb07da2d, anything under /root/.claude/uploads, any *Canon_pack* file, or folders named adult_cues, adult_femme, fly_half, fire2 or nude_*. Never open, create or print any venice_key.txt or API key. No image model and no paid API calls. Disk is tight: the only large download allowed is the one detector model; clean up temp files.`
const LCOMMON = `
Context: Taylor Rae Boyd is the owner's original adult character. He lives as a web app on the owner's Android phone: Chrome, with the page served by python serve.py on localhost:8765. "Live sight" gives him real eye movement, focus and tracking through one camera at a time, with his drawn eyes synced to where he looks.
The design is ${S}/rig2/LIVE_SIGHT_SPEC.md; read it fully. Override order: the §16 review fixes and §19 lead decisions override earlier text, and §20 (the owner's 10 Dec answers) overrides those for what it covers. Also read ${S}/rig2/ARTICULATION_SPEC.md §5.12 and §12.12 (the gaze.js contract).
The LEAD RULINGS in ${S}/taylor/fix14/DECISIONS.md section FZ are binding:
- the frame-gap "left" rule;
- AT_1M: 98-99% accepted, with low-confidence frames giving no distance words;
- TURNED_ARRIVAL: announced only once trackable, and "somebody's there" until then;
- the R4 aim request.
App code to read (read only): ${W} (js/eyes.js, js/body.js, js/senses.js, js/self.js, js/mind.js, serve.py). The vendored face tracker bundle is under ${W}/vendor/mediapipe (a read-only link).
Tree: ${LT}. L0 is built: read ${LT}/notes/L0.md and ${S}/rig2/BUILD_NOW_RESULT.md first.
If ${RB}/js/rig2/gaze.js exists, also run the tests against it (LIVESIGHT_GAZE=real) and report any mismatch; never edit it.
Privacy: no camera frames are stored anywhere, and tests use number-only landmark fixtures, never face images.
${GUARD}`
const LP = {
  L0: `L0 owner geometry: FIX ROUND. Read the last independent verify, ${LT}/notes/L0_last_verify.md, and fix every must-fix in it, keeping each fix to the FZ rulings:
- a stretch with no frames is not a miss; "left" comes only after 20 processed frames with no owner;
- AT_1M: implement the low-confidence mark, so those frames give no distance;
- TURNED_ARRIVAL: implement the ruling.
Also write the R4 request to ${S}/rig2/requests/R4_livesight_aim.md (create the folder if missing): backAngles returns aim (the angles before the push), and gazeNow() reports it on the back camera, with the exact contract text and one test. Add regression tests for every must-fix: a 2 s frame gap with the owner present gives no "left"; eyes shut for 3 s gives no "left"/"arrived" pair. Update notes/L0.md.`,
  L1: `L1 attention (§7, with the §16 fixes 10-13): js/livesight/attend.js. It covers candidates, choosing one target, inhibition of return, habituation (including by place), conversation shares, mood shaping, the <look> words "closer", back/front only when heFlips is on, "at <thing>", and inner targets.
- The owner's whole face counts as the centre of gaze for expressions.
- Eyes shut take in nothing.
- Whole-frame change on the back camera is phone motion.
- §20's self-looks (a <look> naming himself) are NOT camera targets: they route to the body. Use the route.js contract only if ${S}/rig2/life/SELF_SIGHT.md §5.1 defines it; otherwise stub the router behind one function and note it.
Test 6.`,
  L2: `L2 camera and tracker (§3, §10.2, §16 fixes 8 and 21-23, and §20).
- js/livesight/camera.js: the one-camera state machine (off, front, back, switching; never two streams). The device pick is tested in node against real Android labels. Back falls back to front once and says so. Back returns as front after 60 s away.
- track.js: Face Landmarker with 2 faces, frame difference, and the tier rates, with the face tracker kept at 1 Hz in Rest. Arrive/leave counts are scaled to the rate, and processed frames are counted, not wall time (FZ).
- sight.js: Sight, a facade with the same interface as Eyes (on, face, describe, grabFrame, start, stop, onChange), plus cam, flip(), frame and centre().
- timing.js: the timing readout, 8 ms per tracker call at the 95th percentile.
The object detector model goes to vendor/livesight/efficientdet_lite0.tflite (never vendor/mediapipe). Download it from its official storage.googleapis.com location if reachable, and record its source URL, licence and sha256 in vendor/livesight/SOURCE.md. If the host is blocked, say so in the notes: the detector path then reports "not available" plainly, and only that test is skipped, by name, with a reason.
Tests 5 and 12. If a headless Chromium is available, add browser lifecycle tests with a fake camera (device-count=2); Playwright is installed (require("playwright"), chromium.launch()).`,
  L3: `L3 words and records (§9, §16 fixes 19-20, lead decisions 6-7, FZ): js/livesight/words.js.
- describe(), event summaries, centre and edge gating, and "looks like" labels.
- Back-camera words always include "you can't see them".
- "whether somebody else is there", "the other person left the view", and "your eyes went dark while the app was away" on hide. Nothing is seen with eyes off.
- Low-confidence frames give no distance words (FZ).
- The 10-minute in-memory sight record with the narrow expression-words honesty check: expression claims need the owner's face at the centre of his gaze in the record; opinions stay free.
Tests 7-8.`,
  L4: `L4 calibration (§6, §16 fixes 5-7): js/livesight/calib.js, calib_ui.js and calibrate.html.
- The camera field of view from termux-camera-info numbers.
- The bank-card step, with the short side across for scale and the long side down for the page top.
- The drag marker for the front camera.
- The optional three-target look: a least-squares fit with the real leftover miss, passing at 30 mm or less.
- Keyed by userAgentData model.
- Runs against a small fixture server in the tree until L5.
Test 11.`,
}
const VSCHEMA = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'should_fix'] }
const LR = `${LT}/tests/unit/livesight/run.sh`
async function pkg(key, buildFirst) {
  const ph = key === 'L0' ? 'L0' : (key === 'L1' || key === 'L2') ? 'L1-L2' : 'L3-L4'
  let built = await agent(`${LCOMMON}\n${buildFirst ? 'Build ' : ''}${LP[key]}\nOnly add or change files for this package (and the tree's shared runner where needed). Run sh ${LR} and make it green. Write or update ${LT}/notes/${key}.md: what is built, how each spec rule is met, deviations with reasons, and test counts. Return a summary.`, { label: `${buildFirst ? 'build' : 'fix'}:${key}`, phase: ph, effort: 'high' })
  let v = null
  for (let round = 1; round <= 4; round++) {
    v = await agent(`${LCOMMON}\nIndependently verify package ${key} in ${LT} against the spec (${LP[key].slice(0, 300)}...). Read the code and tests yourself, run sh ${LR}, and try to break it with bad inputs, NaN, clock jumps both ways, zero and huge time steps, frame gaps, rapid flips and other seeds.
A MUST-FIX is only one of these:
- a spec rule not met (cite the section);
- a privacy or honesty rule broken (he is told something the frames didn't show);
- two cameras open at once;
- a stored or sent camera frame;
- a failing, skipped-without-reason or hollow test.
Everything else (extra hardening, style, better numbers) is SHOULD-FIX. Respect the FZ rulings: don't re-raise what they accept.
Return the verdict, must_fix, should_fix and notes.`, { label: `verify:${key}:${round}`, phase: ph, effort: 'high', schema: VSCHEMA })
    if ((v && v.verdict === 'pass' && !v.must_fix.length) || round === 4) break
    built = await agent(`${LCOMMON}\nFix package ${key} in ${LT}. The independent verifier said: ${JSON.stringify(v).slice(0, 8000)}. Fix every must-fix, and the should-fix items where cheap. Add a regression test for each must-fix, keep the suite green, and update ${LT}/notes/${key}.md. Return a summary.`, { label: `fix:${key}:${round}`, phase: ph, effort: 'high' })
  }
  const passed = !!(v && v.verdict === 'pass' && !v.must_fix.length)
  log(`${key}: ${passed ? 'PASS' : 'NOT PASSED after 4 rounds'}`)
  return { key, passed, verdict: v, built: String(built).slice(0, 2500) }
}
phase('L0')
const l0 = await pkg('L0', false)
if (!l0.passed) return { l0, stopped: 'L0 did not pass' }
phase('L1-L2')
const mid = await parallel([() => pkg('L1', true), () => pkg('L2', true)])
phase('L3-L4')
const end = await parallel([() => pkg('L3', true), () => pkg('L4', true)])
phase('Cross-check')
const cross = await agent(`${LCOMMON}\nCross-check the whole live sight tree with fresh eyes. Run the suite.
Grep for:
- any path where two streams could open;
- any frame written to disk or sent anywhere;
- any seen-word without a record;
- any place the back camera could say "you";
- any distance word from a low-confidence frame;
- a "left" from a frame gap;
- a self-look sent to the camera;
- an AI model name, innerHTML, or a test skipped without a reason.
Fix plain errors in place, keeping the suite green, and list them. List bigger items for the lead. Append a "Live sight, round 2" section to ${S}/rig2/BUILD_NOW_RESULT.md. Return a summary.`, { label: 'cross-check', phase: 'Cross-check', effort: 'high' })
return { l0: { passed: l0.passed }, mid: mid.map(r => r && { key: r.key, passed: r.passed, must: r.verdict && r.verdict.must_fix }), end: end.map(r => r && { key: r.key, passed: r.passed, must: r.verdict && r.verdict.must_fix }), cross }