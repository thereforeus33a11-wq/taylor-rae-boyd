export const meta = {
  name: 'aging-build-2',
  description: 'Aging continued: AG0 fix with FZ rulings + §15 deltas + owner chest-hair answer, verify; then AG1 curves and AG2 requests, each independently verified with fix rounds; then a cross-check',
  phases: [
    { title: 'AG0', detail: 'fix + verify' },
    { title: 'AG1-AG2', detail: 'build + verify' },
    { title: 'Cross-check' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const AT = S + '/aging_build'
const W = S + '/hands_build/work/app'
const RB = S + '/rig2_build'
const GUARD = `Rules:
- Write only under ${AT}.
- Never edit ${W}, ${RB}, the live install (/home/user/kyoko-agent/taylor/live), hands_build lanes, ${S}/rig2 or any git checkout. Read them only.
- No AI model names anywhere in code, comments, notes or sheets. No innerHTML-style writes. Plain-word comments.
- Never open: new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths containing cb07da2d, anything under /root/.claude/uploads, any *Canon_pack* file, or folders named adult_cues, adult_femme, fly_half, fire2 or nude_*.
- Never open, create or print any venice_key.txt or API key.
- No image model and no paid API calls.
- Disk is tight: no large downloads; clean up temp files.`
const ACOMMON = `
Context: Taylor Rae Boyd is the owner's original adult character, an adult man who is 22 on his day 0, born 28 May 2004 in East Texas. He lives as a web app on the owner's Android phone. "Real aging" means his body and face age gradually in step with real time. It only goes forward, never by magic jumps. The owner's words: "Dont want to magically and suddenly age him tho. And he cant go back neither. Its only forward. Affects his body and face."

Design: ${S}/rig2/AGING_SPEC.md. Read it fully. Override order:
- §13 (review) and §14 (lead decisions) override earlier text.
- §15 (the owner's answers, with its §15.14 rulings) overrides everything above it.
- ${S}/rig2/amend/DELTAS.md Part B (B.0 to B.3, with every "Rulings:", "Check:" and "FV:" edit) is the exact change list for this tree. Read all of Part B.

LEAD RULINGS. Binding. They come from ${S}/taylor/fix14/DECISIONS.md, section FZ.
- Threat model:
  - In scope: accidents, bugs, partial writes, stale copies, clock errors and network-Date errors.
  - Out of scope: someone with file access deliberately recomputing hashes. The owner can edit anything, code included.
- A0 is derived and never trusted from a file. A0 is his exact age on day 0, worked out from the birthday 28 May 2004 (Texas calendar) and the day-0 date. A stored A0 that disagrees is ignored and logged as aging_repair. That closes the hash-correct genesis A0 edit and every self.json route to raising A0.
- AGING_EPOCH is 1 Dec 2026, confirmed as the earliest allowed day 0.
- A network Date AHEAD:
  - A Date more than 1 day ahead of the phone's own clock-derived estimate is held pending.
  - It is applied only when a second Date, at least 10 minutes later, agrees with it within 1 day.
  - So a single far-future Date can never make him older.
- A network Date BEHIND:
  - It never lowers him. Pvis never goes down.
  - He simply doesn't age until real time passes the stored maximum.
  - An honest hw.P is held, not dropped, when a Date steps back. §3.3's "above Pmax is dropped" applies only beyond the 1-day slack against the HIGHEST trusted time, never against a lower Date.
- self.json pushing him up to 1 day ahead is accepted. Amend the T19 wording in the tests and notes to "never more than 1 day above Pmax".

OWNER ANSWER, 10 Dec (DECISIONS GB ruling 1): chest and belly hair = YES ("B").
- The owner record is seeded like the birthday seed: owner.chestBellyHair = {share: 1, answeredAt: '2026-12-10T00:00:00.000-06:00', via: 'DECISIONS GB', history: [that entry]}.
- The row chestBellyHair counts years under a yes since 29 (AG-39). A yes from day 0 therefore equals ramp(29, 43). Nothing shows before 29, it comes in slowly through his 30s, and shaving or waxing is his own act.
- The owner can still change the answer later (FV rule: the latest answeredAt wins, under a no the hair holds and never goes down, and hair already grown stays).
- Every AG-39 text and test that assumed default share 0 now treats 0 as the "no answer / older record" path only. The live seed is yes.
- T52 keeps all its cases.

Not yet binding (do not build): the mood/self-care design (${S}/mood_selfcare) and the chest design (${S}/chest_deltas). They will arrive later as reviewed deltas.

Today's app code (read only): ${W}: serve.py (self.born, self.clock, clock_merge, papers_restore, born_now), js/self.js and js/appearance.js.

Tree: ${AT}:
- js/aging/*.js and *.json;
- alive/aging.py;
- tests/unit/aging/*.test.mjs, test_aging.py and parity_driver.mjs;
- tests/unit/aging/run.sh;
- requests/;
- notes/.
JS and Python must stay in exact parity.
${GUARD}`
const AP = {
  AG0: `AG0: FIX ROUND plus the [now] deltas.
(1) Read ${AT}/notes/AG0.md and the last independent verify, ${AT}/notes/AG0_last_verify.md.
(2) Fix its must-fix by the A0 ruling: A0 is derived, never read from genesis or self.json. A genesis whose stored A0 disagrees with ageAtDay0(bornAt, birthday) is logged and its A0 is ignored. Fix it in JS and Python, and add the hash-correct forged-A0 case to both test sets.
(3) Fix its should-fix items:
  - Use genesis.bornAt whenever genesisOk, even if the chain is bad.
  - The Date-behind ruling: a Date behind never lowers him. Add a regression test with a Date 2 days behind: Pvis does not drop.
  - The Date-ahead ruling: hold, then a second Date at least 10 minutes later. Tests:
    - a single Date in 2060 changes nothing;
    - two agreeing Dates 10 minutes apart apply;
    - two Dates 9 minutes apart do not.
  - birthdaySet and setBirthday with a non-finite now return an error result, not a throw.
  - A stored 'corrected' that is not 0 or 1 is read as already used.
  - An unreadable bornAtMs refuses the N-never-down check instead of skipping it.
(4) Apply DELTAS Part B.0 in full: AG-1 (the May 28 seed), AG-2 (T20, T21 and the AG0 part of T22), AG-3 (hairlineMature on), AG-4 (the weight row removed), AG-5 (lifeFactor and agedNext), AG-6 (life and aged in the ledger), AG-7 (T35), AG-20 (O12_CELLS, RETIRED_BY_15, specDiffers dropped) and AG-21 (noseLength).
(5) Add the owner chest-hair record to the ledger and its merge (latest answeredAt wins; history kept), seeded as in OWNER ANSWER above. The chestBellyHair ROW itself arrives in AG1.
(6) Correct the residual-risk text in notes/AG0.md.`,
  AG1: `AG1: curves hardening and every §15.7.2 row. Apply DELTAS Part B.1 in full:
- AG-8: notice levels and words;
- AG-9: greyHair;
- AG-10: a source pass for the life feeds and useRef, with the X-L2 muscle caps. Check [N20] when reachable.
- AG-22: every F row of §15.7.2; the quad curve type with no cap, plus the FV term; the measure kinds angle, decal, share and factor; height, posture and muscleLoss retired; table15 from ${S}/rig2/amend/rows_calc.py. Read it, don't edit it; copy what you need into the tree.
- AG-35: T26, T37, T44's second half, T45, T46, T50, T51 and T52's row part;
- AG-36: the length measure kind;
- AG-37: lateGrowth;
- AG-38: toothDarken and cornealArcus;
- AG-39: chestBellyHair, with the OWNER ANSWER seed (yes from 10 Dec).
Every table row must equal its curve (T11 and T44 green). Mark every estimate as one. List the sources with links in notes/AG1.md.`,
  AG2: `AG2: requests, text only, in ${AT}/requests/. Never edit other trees. Apply DELTAS Part B.2:
- AG-11: OWNER_questions.md.
  - Record the answered ones: May 28; nails grow and go plain when left; hairline around 35; weight with health; maturing from what he goes through; grey skipped, so the default stands.
  - Record late growth as a fact.
  - Chest and belly hair is ANSWERED: yes, B, 10 Dec. It comes in slowly through his 30s, shaving or waxing is his own act, and the owner can change it any time. Record it as answered. Don't ask it.
  - If nothing is left to ask, say so plainly.
- AG-12: CANON_aging_paint.md, pointing to ${S}/rig2/amend/requests/AGING15_CANON.md (with CANON_nails_hairline_condition.md §2 and §4). Don't restate them. Add one line: the chest-and-belly hair layer is now needed (owner yes).
- AG-13: R0_aging_rows.md, pointing to ${S}/rig2/amend/requests/AGING15_R0.md. Cite ARTICULATION_SPEC §12.13 for forwardOnly.
- AG-23: HANDS_aging_reader.md, pointing to AGING15_HANDS.md.
Plain words, no disclaimers. Check every path you cite exists.`,
}
const VSCHEMA = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'should_fix'] }
const AR = `${AT}/tests/unit/aging/run.sh`
async function pkg(key, buildFirst, ph) {
  let built = await agent(`${ACOMMON}\n${AP[key]}\nOnly add or change files for this package (and the tree's shared runner where needed). Run sh ${AR} and make it green. Write or update ${AT}/notes/${key}.md: what is built, how each spec rule and delta is met (by AG number), deviations with reasons, and test counts. Return a summary.`, { label: `${buildFirst ? 'build' : 'fix'}:${key}`, phase: ph, effort: 'high' })
  let v = null
  for (let round = 1; round <= 4; round++) {
    v = await agent(`${ACOMMON}\nIndependently verify package ${key} in ${AT} against the spec, DELTAS Part B and the rulings above. The package: ${AP[key].slice(0, 1500)}
Read the code and tests yourself. Run sh ${AR}. Try to break it with bad inputs, NaN, clock jumps both ways, zero and huge time steps, Dates ahead and behind, partial writes, stale copies and other seeds. Check JS/Python parity on random cases.
A MUST-FIX is only one of these:
- a spec rule, §15 answer or DELTAS item not met (cite it);
- anything that can make him younger, or jump his age beyond what the FZ rulings accept;
- a JS/Python parity mismatch;
- a failing, skipped-without-reason or hollow test.
Everything else (extra hardening, style, better numbers) is SHOULD-FIX.
Respect the FZ rulings and the owner answer. Don't re-raise what they accept: deliberate hash recomputation is out of scope, and self.json up to 1 day ahead is accepted.
Return the verdict, must_fix, should_fix and notes.`, { label: `verify:${key}:${round}`, phase: ph, effort: 'high', schema: VSCHEMA })
    if ((v && v.verdict === 'pass' && !v.must_fix.length) || round === 4) break
    built = await agent(`${ACOMMON}\nFix package ${key} in ${AT}. The independent verifier said: ${JSON.stringify(v).slice(0, 9000)}. Fix every must-fix, and the should-fix items where cheap. Add a regression test for each must-fix, keep the suite green and JS/Python in parity, and update ${AT}/notes/${key}.md. Return a summary.`, { label: `fix:${key}:${round}`, phase: ph, effort: 'high' })
  }
  const passed = !!(v && v.verdict === 'pass' && !v.must_fix.length)
  log(`${key}: ${passed ? 'PASS' : 'NOT PASSED after 4 rounds'}`)
  return { key, passed, verdict: v, built: String(built).slice(0, 2500) }
}
phase('AG0')
const ag0 = await pkg('AG0', false, 'AG0')
if (!ag0.passed) return { ag0, stopped: 'AG0 did not pass' }
phase('AG1-AG2')
const mid = await parallel([() => pkg('AG1', true, 'AG1-AG2'), () => pkg('AG2', true, 'AG1-AG2')])
phase('Cross-check')
const cross = await agent(`${ACOMMON}\nCross-check the whole aging tree with fresh eyes. Run the suite twice.
Grep and probe for:
- any path that lowers an aging value;
- any path that trusts a stored A0;
- a single far-future Date moving him;
- a Date behind lowering Pvis;
- a parity gap between JS and Python;
- a table row that differs from its curve;
- a retired id left behind;
- chestBellyHair not seeded yes, or able to go down;
- an AI model name, innerHTML, or a test skipped without a reason.
Fix plain errors in place, keeping the suite green, and list them. List bigger items for the lead.
Append an "Aging, round 2" section to ${S}/rig2/BUILD_NOW_RESULT.md with, per package: pass or not, test counts and open items. Return a summary.`, { label: 'cross-check', phase: 'Cross-check', effort: 'high' })
return { ag0: { passed: ag0.passed, must: ag0.verdict && ag0.verdict.must_fix }, mid: mid.map(r => r && { key: r.key, passed: r.passed, must: r.verdict && r.verdict.must_fix, should: r.verdict && r.verdict.should_fix }), cross }
