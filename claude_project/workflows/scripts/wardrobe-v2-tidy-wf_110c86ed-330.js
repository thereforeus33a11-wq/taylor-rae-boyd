export const meta = {
  name: 'wardrobe-v2-tidy',
  description: 'Apply the passing wardrobe check\'s should-fixes, the lead\'s cap answer and stale CANON_PLAN lines, then an independent check',
  phases: [{ title: 'Apply' }, { title: 'Check' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const J = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/subagents/workflows/wf_2704b4fe-136/journal.jsonl'
const CTX = `Context: Taylor Rae Boyd is the owner's original adult character (22, he/him, 6'1", East Texas femboy) living as a web app on the owner's Android phone. His layered 2D body is being rebuilt as canon art pieces. Wardrobe v2 design: ${S}/canon/WARDROBE_V2.md (WV2). It just PASSED its 4th confirm with 7 should-fix items, and was merged into ${S}/canon/CANON_PLAN.md and ${S}/rig2/ARTICULATION_SPEC.md. The confirm's full JSON and the merge report are the last two {"type":"result"} lines of ${J}. Body-life spec: ${S}/rig2/life/BODY_LIFE_SPEC.md (BL). Decisions log: ${S}/taylor/fix14/DECISIONS.md (read EZ and FL).
Never open files under /root/.claude/uploads, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs or owner_expr_refs; open no image files. No AI model names. No disclaimers.`
const TASK = `${CTX}

Do all of this, editing in place. Before the first edit of each file, copy it to <name>.pre_tidy.md in the same folder.
1. WV2: apply all 7 should-fix items from the passing confirm (the last confirm result in the journal), exactly and minimally:
   - the knee-bent tube rips in every onlyIn;
   - the knee-bent tube named in the E3a, js_end_in and F5 lists;
   - a conditional plain contact piece (\`while\` or \`none\`) in the §6.3 schema and validator text;
   - the two region-worded allowances: either bounded to a region recorded at the cut, or a plain statement that the contact assertion catches a missed crossing, plus whether the left knee-bent tube is covered;
   - the forearm over its own sleeve in G11 and hand-to-shoulder (a sub-z or switch plus an assertion);
   - the jb_front covers example gains tally_L.
   Record them in §10 as "Fix round 4 (should-fix from the passing confirm)".
2. WV2 §11 item 11, the lead's answer: the canon-pass pod cap is raised to $215. The owner approved pods "use em as you need to and add, mod or whatever". It is still read against the live Runpod balance before any pod starts, the watchdog still stops at the cap, and the order of work in §3.4 stands. Mark the item answered (DECISIONS FM), and update every "$185" cap statement in WV2 (§0, §3.4, §9 item 18) to $215. Do not touch history text that records what was decided earlier; add "(raised to $215, FM)" there instead.
3. CANON_PLAN, the stale lines the merge report lists:
   - §12 item 7 "$130 cap" → $215 (FM);
   - §0 and §7.2 cap lines → $215;
   - the §7.2 per-pod hours made consistent with the 45–72 pod-hour total (show the arithmetic);
   - §2 L5's genitals default made consistent with the merged §3.2 C row (genitals are their own piece in the pelvis band per BL A11 / WV2);
   - the E row's old "cut into waistband and leg tubes" wording reconciled with item 2's correction.
   Change nothing else.
4. BL: in §3.2's cloth paragraph, or where pick() is defined, add the one clause: pick() also reads the new \`split\` clip (the upper arm's shoulder span drawn in torso at sub-z 0.5, under the straps and tee). Also add a request file ${S}/rig2/life/requests/R19_cloth_motion_check.md: when R19 lands, the combination test gains a cloth-motion check on the piece-id pass (jeans legs and belt as particles, and the in-between dressing drawings, kept against thigh-switch rows, cover windows and seam lines), with its test.
5. Return a short report: every change with file, section and old→new; the copies made; anything you could not do and why.`
const RS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix'] }
phase('Apply')
let applied = await agent(TASK, { label: 'apply', phase: 'Apply' })
let chk = null
for (let round = 1; round <= 3; round++) {
  phase('Check')
  chk = await agent(`${CTX}

An apply step was just run with this brief:
---
${TASK}
---
Its report:
---
${applied}
---
Check it independently against the files themselves; use the *.pre_tidy.md copies for diffs. Check that:
- every brief item was done correctly and minimally;
- nothing else changed;
- every $185 cap statement that is a live rule is now $215, and history is kept;
- the §7.2 arithmetic is right;
- the WV2 fixes are internally consistent with §3.2, §4.2 and §6.3;
- the BL clause and the request file are correct.
Do not edit. Return {verdict, must_fix, should_fix}.`, { label: `check:${round}`, phase: 'Check', schema: RS })
  if (!chk || chk.verdict === 'pass' || round === 3) break
  applied = await agent(`${CTX}

Fix these must-fix items from an independent check of the tidy pass, in place (keep the *.pre_tidy.md copies as they are):
${JSON.stringify(chk.must_fix, null, 1)}
Should-fix (do them if small):
${JSON.stringify(chk.should_fix || [], null, 1)}
Return a short report of each fix.`, { label: `fix:${round}`, phase: 'Apply' })
}
return { applied, check: chk }