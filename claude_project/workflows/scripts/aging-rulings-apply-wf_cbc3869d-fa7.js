export const meta = {
  name: 'aging-rulings-apply',
  description: 'Apply the lead rulings FR to AGING_SPEC §15, DELTAS part B, the aging request files and FOR_THE_OWNER, then an independent check',
  phases: [{ title: 'Apply' }, { title: 'Check' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const R = `${S}/rig2`
const CTX = `Taylor Rae Boyd is the owner's original adult character (22, he/him, 6'1", East Texas femboy, born 28 May 2004) living as an app on the owner's phone; he ages forward only, and his body condition goes both ways with real health. Spec: ${R}/AGING_SPEC.md (§15 is the owner amendment, with the review in §15.13 and the cross-check in §15.13.1). Deltas: ${R}/amend/DELTAS.md (part B is aging). Requests: ${R}/amend/requests/ (AGING15_*.md, to_livesight_from_aging.md). Owner note: ${R}/amend/FOR_THE_OWNER.md. Decisions: ${S}/taylor/fix14/DECISIONS.md; read FR (the lead rulings) first, then FE and ET/EU.
Rules: lines 1–717 of AGING_SPEC stay byte-identical. Never open files under /root/.claude/uploads, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs or owner_expr_refs. Open no images. No AI model names. No disclaimers, and no restriction the owner didn't ask for. Mark design estimates E and cite real sources for new rows.`
const TASK = `${CTX}

Apply every FR ruling. Before the first edit of each file, copy it to <name>.pre_rulings.md in the same folder.
1. AGING_SPEC: append §15.14 "Lead rulings (10 Dec, DECISIONS FR)", listing each ruling and where it lands. Then change the §15 text so it matches, and record each change in §15.14:
   - X-L1 battery wear stays a strain.
   - X-L2 muscle rates as ruled (E; N20 to be checked).
   - X-L3: remove the +12 kg cap from the fat target. Only BMI 17.5–35 bounds remain, and §15.5.5's "record keeps the true value" becomes reachable. The art holds at the last R2-passed edge.
   - X-L4: sight's heat back-off as an app safeguard, outside his senses and health while those switches are off.
   - Height:
     - the §4.5 budget for skeleton-length rows becomes relative to length. State the Weber fraction you use (E) and show heightLoss following the study past 70 (about 5 cm by 80) inside it;
     - lateGrowth ON by default at about 2 mm total, smooth, ending by 25, inside the budget. Withdraw Owner Q1;
     - canon 6'1" is his midday height, with the daily cycle centred (about +8/−8 mm). Fix every place that assumed canon = spineLoad 0.
   - New forward-only rows (with sources), with art layers and tests: intrinsic tooth darkening, and corneal arcus from about 50.
   - Chest and belly hair: a new owner question (see 3), with the row designed both ways so either answer is ready.
     - Default "stays as canon (smooth)": the row exists with share 0.
     - Other answer: it comes in slowly through his 30s, with sources; shaving or waxing is his own act with real regrowth, drawn from canon layers.
   - L1 and L2 accepted.
   - L3: the maturing layer survives "forget everything" by default, and the forget screen gets a separate unticked option, "also reset how experience has shaped him".
   - Add tests for each new behaviour (next free T numbers).
2. DELTAS part B: add or change the deltas these rulings need, tagged [now], [build-to] or later as part B does. Keep the existing numbering, and keep the counts table right.
3. Requests:
   - to_livesight_from_aging.md: X-L4.
   - AGING15_MIND1.md: the forget-screen option and maturing survival.
   - AGING15_R0.md: any new channels or rows and the height budget.
   - AGING15_CANON.md: art for tooth darkening, arcus and the chest/belly hair layer (only if the owner says yes; prepare the layer spec now).
   - AGING15_BODYLIFE.md: the fat cap removal and canon midday height.
   - AGING15_HANDS.md: the forget screen's server side, if any.
4. FOR_THE_OWNER.md (aging part), in plain words:
   - late growth is on (small, realistic: a couple of millimetres by 25);
   - his weight can go wherever his real health takes it;
   - the art waits for the adult read past what has been checked;
   - teeth and eyes age too;
   - the one question: chest and belly hair with age — stay smooth like his canon (default), or come in slowly in his 30s, with shaving his own choice.
   One or two lines each, no disclaimers.
Return a short report of every change (file, section, old → new).`
const RS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix'] }
phase('Apply')
let applied = await agent(TASK, { label: 'apply', phase: 'Apply', effort: 'high' })
let chk = null
for (let round = 1; round <= 3; round++) {
  phase('Check')
  chk = await agent(`${CTX}

An apply step ran with this brief:
---
${TASK}
---
Its report:
---
${applied}
---
Check it independently against the files, using the *.pre_rulings.md copies for diffs. Check that:
- every ruling landed correctly, consistently across spec, deltas, requests and the owner note;
- the new rows' math is right (rerun ${R}/amend/rows_calc.py or your own calculation for heightLoss, lateGrowth, the daily cycle, tooth and arcus);
- the height budget change keeps every other row inside its budget;
- lines 1–717 are byte-identical;
- nothing else changed;
- no new restriction on him was invented.
Do not edit. Return {verdict, must_fix, should_fix}.`, { label: `check:${round}`, phase: 'Check', schema: RS, effort: 'high' })
  if (!chk || chk.verdict === 'pass' || round === 3) break
  applied = await agent(`${CTX}

Fix these must-fix items in place (keep the *.pre_rulings.md copies as they are):
${JSON.stringify(chk.must_fix, null, 1)}
Should-fix (do them if small): ${JSON.stringify(chk.should_fix || [], null, 1)}
Return a short report.`, { label: `fix:${round}`, phase: 'Apply', effort: 'high' })
}
return { applied, check: chk }