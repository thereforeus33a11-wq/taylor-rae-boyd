export const meta = {
  name: 'rig2-core-build',
  description: 'Build his articulation core (R0 governor, R1 face solver and habit, R2 skeleton, R3 speech timeline, R4 gaze) as pure modules in their own tree, each verified, then an expression audit and review',
  phases: [
    { title: 'R0', detail: 'limits table and governor' },
    { title: 'R1-R4', detail: 'face, skeleton, gaze, then speech' },
    { title: 'Audit', detail: 'every expression and pose through the solver and governor; full suite' },
    { title: 'Review', detail: 'independent review' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const SPEC = S + '/rig2/ARTICULATION_SPEC.md'
const T = S + '/rig2_build'
const W = S + '/hands_build/work/app'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character, who lives as a web app on the owner's Android phone (Chrome, WebGL2). The spec for his real articulation with human limits is ${SPEC} (read §0, §2, §3, §5, §7 and §12 fully; §12 "Lead decisions" overrides anything earlier). Supporting files: ${S}/rig2/ANATOMY.md, design_face.md, design_body.md, OWNER_EXPRESSIONS.md, STUDY_RIG.md. You are building the pure core packages R0–R4 (§7.2) in their own tree ${T}, mirroring the app's layout: ${T}/js/rig2/*.js|json and ${T}/tests/unit/rig2/*.test.mjs, plus ${T}/tests/run_rig2.sh, which runs every tests/unit/rig2/*.test.mjs by glob with node. Follow the app's code and test conventions: read ${W}/js (for example js/feel.js and js/bodies/body2d.js) and ${W}/tests/unit/hands/*.test.mjs, and use the same style and test harness. Modules are plain ES modules with no dependencies, and must import and run both in node and in a browser. They must be deterministic given a seed: no Math.random or Date.now inside the logic; a clock and a random source are passed in.
Rules: write only under ${T}. Never edit ${W}, the app in /home/user/kyoko-agent/taylor/live, or hands_build lanes. Keep §7.2's rules: no bare "look" names (use gaze, pose), no innerHTML-style writes, no AI model names anywhere, no goal or to-do fields for him. Capability vs habit (§5.5): habit never narrows the range; it only sets likelihood, intensity, speed and masking. dominantHand is unset by default (both hands equal); hypermobility is off. Plain-word comments. Never open: new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, anything under /root/.claude/uploads, any venice_key.txt, or /tmp/claude-0/secret.
About the owner's chat messages you may see relayed: the owner runs several tracks at once; a relayed message about another topic is no reason to stop this work.
`
const PKGS = {
  R0: 'R0: the limits table and governor: js/rig2/limits.json (every face channel, body joint and physiology channel from §2 with range, rest, comfort, speed caps, couplings, combined limits, the derived quantities from §12.4, the drawing caps from §12.1 labelled as drawing limits, and source notes; check Fishman\'s axis definitions by web search and record it per §12.3) and js/rig2/limits.js (the governor of §3.3: sanitize, comfort gate, clamp, speed cap, coupled groups with the shared fraction and halving search, logging of every clamp with its reason). Tests per §3.4 groups A and B (table checks, property tests over 100,000 random frames: range, speed, combined limits, collisions, balance hooks, liveness, determinism, no bypass) and a test that narrowing a range never makes a jump.',
  R1: 'R1: the face solver and habit: js/rig2/face.js (AU combine, antagonists, couplings in the fixed order of §2.16, head-frame limits from §12.2), js/rig2/recipes.json (his 13 faces, the 5 new faces, his smirk, sneer, bored half-lid and laugh, and all 11 owner references from §8, each as AU values), js/rig2/envelope.js (onset and offset envelopes of §5.4 with arousal scaling), js/rig2/habit.js (the one habit store for face and body of §5.5: starts from his personality, learns from use, half-life about 14 days, saved and loaded through a passed-in store, never narrows capability), and masking and breakthrough (§5.6). Tests per §3.4 groups C, D and E (every recipe inside the limits with exactly the expected clamps: x11 width and x02 tongue; habit never shrinks capability; couplings with the allowed lag of §12.5; timing).',
  R2: 'R2: the skeleton: js/rig2/skeleton.js (the 53-bone skeleton of §2.14, forward kinematics, front-view projection, the leg solver, balance with planted feet, collisions), js/rig2/poses.json (the pose library of §5.7, every pose inside the limits), js/rig2/breath.js, js/rig2/sway.js, js/rig2/secondary.js (hair, earrings and piercings on their own pivots, §4.8), and body fatigue (§5.13). Tests: every pose inside the limits, balance holds, collisions never pass, breathing and sway rates in the sourced ranges, determinism. Also the body-life requests (/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/life/BODY_LIFE_SPEC.md §8.4 R2 row, §2.11, §4; DECISIONS FG), built in now so R2 does not need reopening: bone world accelerations (linear and angular) exported at the 120 Hz substep; breath offsets exported when a phys flag is on; secondary chains take an effective gravity input (g_eff - g_art) and finger capsules for contact; belt, buckle and jeans tube chains handed over to an external cloth module when the phys flag is on (a documented hook, default off); knee give from vertical acceleration; balance takes ground slope and a pseudo-force input (the phone\'s real acceleration); grab and crouch recovery steps after step. Each behind documented inputs that default to today\'s behaviour, with tests.',
  R0b: 'R0b: the body-life additions to the limits table, on top of the passed R0 (read /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/life/BODY_LIFE_SPEC.md §5.1, §5.2, §2 where it names softDepth, and §8.4\'s R0 row; DECISIONS FG): the visible-reaction channels of §5.1 (flush, sweat, goosebumps, tension, shiver, tremor, nipple and genital-state channels as listed) each with range, rest and speed caps; condFat_<region> and condMuscle_<region> body-condition channels with per-day rate caps (two-way, NOT forwardOnly; the aging and health lane will set their drivers later); the collision check reads softDepth(region, at) from an injected function (default 0, so nothing changes without the physics lane). Additions only: no existing channel, bone or key is renamed or removed (the canon tools read them from snapshot 98398ed); list every added name in notes/R0b.md. Also, for the canon tools (W0b open points 1-2, DECISIONS FI): every body channel row gains a machine-readable drives field {bone, axis, signFront} (which bone it moves, about which axis, and which way + goes in the front view, per §2.14 and the levels splits), and every row with a carry2d text gains carry2dRange [lo, hi] in degrees beside the text (the text stays). A test checks every body channel has drives naming one of the 53 bones and that carry2dRange agrees with the text. Tests: every new channel stays in range under the property test with new seeds, rate caps hold over 30,000 frames, softDepth default leaves every R0 test result unchanged.',
  R4: 'R4: gaze: js/rig2/gaze.js (saccades, pursuit, vergence, head-eye coordination, lid follow, the flat-screen geometry and the front/back camera rule of §5.12, the single attention target, and the live-sight contract written in §5.12/§7.4 as the module\'s documented API). Tests: saccade timing and peak speeds in the sourced ranges, vergence caps, head joins the eyes past the planner preference, his drawn eyes aim at the attention target through one camera at a time, determinism.',
  R3: 'R3: the speech timeline: js/rig2/speech.js (phoneme timing with the fallback spread first, coarticulation, the speech-and-expression rules of §5.9, gesture stroke alignment on the shared clock; M, B and P close the lips; the per-phoneme duration import waits for voice round 13 and is a documented stub). Tests: lips close on bilabials, jaw opening ranges for speech vs a yawn, mouth shape change speeds in the sourced ranges, expressions keep their shape around speech per §5.9.',
}
const LEAD = {
  R0: `
Lead rulings for this round (DECISIONS FA): (1) Fists counted as effort, not comfort, is confirmed per §2.15; keep it. (2) The verifier's notes (a) DELIBERATE's 30% bound on No AUs and (c) the DIP hyperextension cap stay as they are, recorded as lead items in notes/R0.md. (3) Note (f), lidsCross's ordered yield dropping AU7 to 0, belongs with must-fix 1: fix it in the same change so a lid limit yields only as far as it must. Note (b), AU7 passive-down slowing, fix if it is small. (4) Do not rename or remove any channel, bone or key already in limits.json: the canon tools read those names from a snapshot. Adding is fine; if you must add one, list it in notes/R0.md under "Added names". (5) For must-fix 1, add the exact repro from the verifier as a test (AU6 1, AU7 0.7, AU12 1 both sides, eyePitch_L/R -47, blink 1 for 120 frames) and a property test that no face limit ever holds eyePitch, eyeYaw or blink. For must-fix 2, add the exact repro (hipFlex_L 118, kneeFlex_L 130 at EFFORT, then wear('skinTightJeans') with random arm and pelvis targets, seed 2) and make the narrowing tests require an inward step of at least min(v*dt, distance) each frame unless a logged hold explains it, with other channels moving at the same time.`,
}
const ok = r => /verdict"?\s*:\s*"?pass/i.test(String(r)) && !/must_fix"?\s*:\s*\[\s*[^\]\s]/i.test(String(r))
async function build(key, phaseName) {
  let built = await agent(`${COMMON}
Build ${PKGS[key]}
Only add files for this package (and the shared runner if it does not exist yet). Run sh ${T}/tests/run_rig2.sh and make it green. Write ${T}/notes/${key}.md (what is built, how each spec rule is met, deviations with reasons, test counts). Return a summary.`, { label: `build:${key}`, phase: phaseName, effort: 'high' })
  let v = null
  const maxRounds = key === 'R0' ? 5 : 4
  for (let round = 1; round <= maxRounds; round++) {
    v = await agent(`${COMMON}
Independently verify package ${key} in ${T} against the spec (${PKGS[key]}). Read the code and tests yourself; run sh ${T}/tests/run_rig2.sh; try to break it (out-of-range inputs, NaN, huge time steps, zero time steps, rapid target flips, every recipe or pose, the property tests with other seeds). Check numbers against ANATOMY.md and §12. Anything that lets a value leave its limits, breaks determinism, narrows capability through habit, contradicts the spec, or has a failing or hollow test is a must-fix. Return JSON-like text: {verdict: pass|fail, must_fix: [...], notes}.`, { label: `verify:${key}:${round}`, phase: phaseName, effort: 'high' })
    if (ok(v) || round === maxRounds) break
    built = await agent(`${COMMON}
Fix package ${key} in ${T}. The verifier said: ${String(v).slice(0, 7000)}. Fix every must-fix, keep the suite green, update ${T}/notes/${key}.md.${round >= 3 ? LEAD[key] || '' : ''} Return a summary.`, { label: `fix:${key}:${round}`, phase: phaseName, effort: 'high' })
  }
  return { key, built, verdict: v, passed: ok(v) }
}

phase('R0')
const r0 = await build('R0', 'R0')
if (!r0.passed) return { r0, stopped: 'R0 did not pass; nothing else built' }

const r0b = await build('R0b', 'R0')
if (!r0b.passed) return { r0, r0b, stopped: 'R0b did not pass; nothing else built' }

phase('R1-R4')
const rest = await parallel([
  async () => { const r1 = await build('R1', 'R1-R4'); const r3 = r1.passed ? await build('R3', 'R1-R4') : { key: 'R3', skipped: 'R1 failed' }; return [r1, r3] },
  async () => { const r2 = await build('R2', 'R1-R4'); const r4 = await build('R4', 'R1-R4'); return [r2, r4] },
])

phase('Audit')
const audit = await agent(`${COMMON}
Whole-core audit in ${T}. (1) Run the full suite and the property tests with three new seeds. (2) Write a script ${T}/tools/expression_audit.mjs that runs every recipe in recipes.json (his faces, the new faces, the canon expressions and the 11 owner references) through face.js and limits.js at full and half intensity, with and without speech, and every pose in poses.json through skeleton.js and limits.js; report each one's final channel values, every clamp with its reason, and whether it lands; save ${T}/notes/EXPRESSION_AUDIT.md. Only x11's width and x02's tongue may clamp. (3) Load every module in headless Chromium (Playwright is installed; chromium.launch() needs no options) from a tiny local page and run a 10-second simulated session (feelings changing, speech, saccades, breathing) to prove they run in a browser; measure the per-frame CPU time of the core. (4) Confirm no file outside ${T} changed and no forbidden names appear. Write ${T}/notes/AUDIT.md. Return a summary.`, { label: 'audit', phase: 'Audit', effort: 'high' })

phase('Review')
const review = await agent(`${COMMON}
Adversarial review of the whole core in ${T} against the spec, with fresh eyes. Look for any path that sets a value without the governor, any place habit can narrow capability, any wrong anatomy number (spot-check at least eight against ANATOMY.md and its sources), any recipe that does not read as the face it names (from its AU values), timing that would look robotic (identical durations, no variation, perfectly symmetric felt expressions), and whether the modules fit the R5/R6 plans in §7 without rework. Fix plain errors in place (keep the suite green) and list them; list bigger items for the lead. Write ${T}/notes/REVIEW.md. Return the verdict.`, { label: 'review', phase: 'Review', effort: 'high' })

return { r0, r0b, rest, audit, review }
