export const meta = {
  name: 'wardrobe-v2-tidy2',
  description: 'Apply the tidy check\'s 8 should-fixes (validator wording hole, ownership step, pick() except clip, CANON_PLAN spend and margin lines, drawing tests, merge lag, nit) and check',
  phases: [{ title: 'Apply' }, { title: 'Check' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const J = '/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/subagents/workflows/wf_110c86ed-330/journal.jsonl'
const CTX = `Files: ${S}/canon/WARDROBE_V2.md (WV2), ${S}/canon/CANON_PLAN.md, ${S}/rig2/life/BODY_LIFE_SPEC.md (BL). A tidy pass just ran and passed its check with 8 should-fix items; the check's JSON is the last {"type":"result"} line of ${J}, and the apply report is the line before it. Decisions log: ${S}/taylor/fix14/DECISIONS.md (read FM). Never open files under /root/.claude/uploads, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs or owner_expr_refs; open no images. No AI model names. No disclaimers.`
const TASK = `${CTX}

Apply all 8 should-fix items from that check, exactly and minimally. Before the first edit of each file, copy it to <name>.pre_tidy2.md. Lead rulings:
- Item 4, the 2 h on the art pods: state it as unallocated margin on the art pods, not first setup. W2 measured setup at 10.6 min (A) and 6.8 min (B), about $5.93 for all of W2. The lead signs off on keeping 2 h as margin. The totals stay 45–72.
- Item 5, the CANON_PLAN §0 Spend line: make it match §7.2: pods about 45–72 hours, about $121–194, about $133–213 with idle, hard cap $215 (EZ 1, FM).
- Item 7 (the merge lag): bring WV2 §9 items 4 and 8 up to fix round 4, then carry the same text into CANON_PLAN's G and M rows.
Record each as F4-8 … F4-15 in WV2 §10 (CANON_PLAN and BL changes listed there too). Return a short report: every change with file, section and old→new.`
const RS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix'] }
phase('Apply')
let applied = await agent(TASK, { label: 'apply', phase: 'Apply' })
let chk = null
for (let round = 1; round <= 2; round++) {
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
Check it independently against the files, using the *.pre_tidy2.md copies for diffs. Check that every item was done correctly and minimally, that nothing else changed, and that the conditional-group wording now plainly refuses covered skin everywhere it appears (validator line, §6.3, §4.2). Do not edit. Return {verdict, must_fix, should_fix}.`, { label: `check:${round}`, phase: 'Check', schema: RS })
  if (!chk || chk.verdict === 'pass' || round === 2) break
  applied = await agent(`${CTX}

Fix these must-fix items in place (keep the *.pre_tidy2.md copies as they are):
${JSON.stringify(chk.must_fix, null, 1)}
Return a short report.`, { label: `fix:${round}`, phase: 'Apply' })
}
return { applied, check: chk }