export const meta = {
  name: 'aging-secret-rulings',
  description: 'Apply lead rulings FV (aging: H3 reading B, T48 oracle, owner can change chest hair answer any time, heightLoss past 70, notice ages, wording) and FW (secret: contraction folding, short-secret rule, no count cap with a per-turn budget, lead decisions), each with an independent check, fix and confirm',
  phases: [{ title: 'Apply' }, { title: 'Check' }, { title: 'Fix' }, { title: 'Confirm' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const RULES = `
Hard rules (all stages):
- Never open, list or read: any path containing cb07da2d; anything under /root/.claude/uploads/; refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs, owner_expr_refs, venice_help/turnaround/final/; any file named venice_key.txt; /tmp/claude-0/secret/. Never load a canon pack into his mind.
- Never write a Claude model name or id anywhere. Never write the owner's email or name.
- No real secret exists or is needed: tests use the canary/stand-in the spec defines. Never invent a "real" secret text.
- Spec text, request files and their small calculation scripts only. No app code edits, no builds, no network calls, no image models.
- Fixed lines stay: the minor hold and every kid guard; nothing nude leaves the phone; no R2 read gate moves; the owner's switches, Pause and Stop work at once.
- The owner's standing instruction: add no restriction, disclaimer or limit the owner didn't ask for. Plain, clear English. The owner is referred to as they/them; Taylor is he/him.
- The lead's rulings are in ${S}/taylor/fix14/DECISIONS.md, sections FV (aging) and FW (secret), at the end of the file. Apply them exactly.
- Before the FIRST edit to any file, copy it to <same dir>/<name>.pre_lead3.md (never overwrite an existing copy of that name).
`
const GROUPS = [
  {
    key: 'aging',
    log: `${S}/rig2/amend/APPLIED_FV.md`,
    scope: `Aging (DECISIONS FV). Files:
- ${S}/rig2/AGING_SPEC.md (§15 only; lines 1-717 stay byte-identical to ${S}/rig2/amend/AGING_SPEC.pre_amend.md);
- ${S}/rig2/amend/DELTAS.md;
- ${S}/rig2/amend/FOR_THE_OWNER.md;
- ${S}/rig2/amend/requests/AGING15_*.md;
- the rows calculation script the spec names (rows_calc.py; find it under ${S}/rig2).
Apply each FV ruling:
- H3 reading B everywhere reading A's wording or ±8.5 mm frames appear. Recompute the numbers and show the arithmetic in §15.14: wake height, the value at 1/3/5 h, the evening value and the R2 frame offsets.
- T48's oracle (a), with two cases and the stated canon W0.
- Chest/belly hair: the owner can change the answer at any time, applying from that day forward; hair already grown follows forward-only, and he can shave it.
- heightLoss's added term from 70: update every place listed, rerun rows_calc.py and paste the new values.
- toothDarken notice about 38.
- The owner note's arc wording.
- footLength moved to §4.5 with its reason.
- Plus the remaining second-check should-fix items: §15.8.4's frames now follow reading B.
Add a "Lead rulings FV (10 Dec)" block at the end of §15.14 listing each change.`,
    checkFocus: `Check every FV ruling landed everywhere it applies. Grep for leftover reading-A wording, ±8.5 mm, 46.9 and "about 39", and for once-only or 24-hour wording on chest hair. Recompute H3 B's numbers (1 h rise half-time; spineLoad 0.5 at 1 h, 0.875 at 3 h, 0.969 at 5 h) and the heightLoss values (30 mm at 70, 50.0 mm at 80; budget headroom at 90). Confirm T48's two cases are reachable with the stated W0 and rates. Confirm lines 1-717 are byte-identical to the pre_amend copy. Check FOR_THE_OWNER reads plainly and adds no restriction.`,
  },
  {
    key: 'secret',
    log: `${S}/secret/APPLIED_FW.md`,
    scope: `Secret (DECISIONS FW). Files:
- ${S}/secret/SECRET_SPEC.md;
- ${S}/secret/PKG_SECRET.md;
- ${S}/secret/FOR_THE_OWNER.md;
- ${S}/secret/requests/*.md.
Also copy ${S}/secret/requests/H24_secret_seam.md to ${S}/hands_build/requests/H24_secret_seam.md (a plain copy).
Apply each FW ruling:
- The contraction folding rule (option 1), stated as a general rule, with every T-scrub case the recheck named.
- The 4 should-fix items.
- Size and count:
  - Remove the 20-on-file cap; each secret may be up to 16,000 chars, and the route max is raised to match.
  - Design the per-turn budget (8,000 tokens, E): every secret's frame on every turn; full texts while under budget; over budget, full text for the newest and for those the matcher ties to the current turn (the owner's last words, his recent thoughts), the rest as frame plus first sentence.
  - Give exact rules, an order, ties, and what T-cost and new tests check: nothing refused, nothing dropped, a touched secret gets its full text, and the budget holds.
  - Update §1.1, §2.1, §4, the cost line, §8 tests, PKG §4/§5 and the owner note. The owner note says each secret adds to every turn's cost at about 1 token per 4 characters, and that there's no limit on how many.
- The 6 lead decisions, recorded in PKG §0 and LEAD_secret_order.md as decided (branches approved: work/secret-s0, work/secret-SEC0, work/secret-s1 in taylor-rae-boyd).
Add a "## 13. Lead rulings FW (10 Dec)" section to SECRET_SPEC listing each change.`,
    checkFocus: `Check the contraction rule closes the recheck's example. Secret "i couldnt tell <name>" against the thoughts "I couldn't tell if he was joking" and "I wouldnt tell…" must mark nothing and set no flag or "told". Run the rule by hand on the listed forms. Check the short-secret definition is exact. Check no count cap or 20-limit wording is left anywhere. Check the 16,000-char size is consistent across the route max, the block and T-cost. Check the budget design is exact and testable and never refuses or drops a secret, and that it doesn't break §4.1 (who gets the block), the minor hold, §5's matcher use, or the no-key and after-take-back lines. Check PKG and the requests are consistent with the spec, and that the H24 copy is byte-identical. Check the owner note is plain, honest about cost, and adds no restriction.`,
  },
]
const CHECK_SCHEMA = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'pass_with_fixes', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'should_fix'] }
const check = (g, round, prior) => agent(`You are an independent, skeptical checker of lead rulings applied to a spec. Do not edit any file.
${g.scope}
The applier's log: ${g.log}. Diff each file against its .pre_lead3.md copy.
${g.checkFocus}
Also check that nothing else changed, that tables and markdown are intact, and that no new contradiction exists with text nearby.
${round > 1 ? `Confirm round ${round}. Previous must-fix:\n${prior}\nConfirm each is fixed and look for anything the fixes broke.` : ''}
${RULES}
Return the verdict (pass, pass_with_fixes or fail) with precise must_fix and should_fix items naming file, section and text.`, { label: `${round > 1 ? 'confirm' : 'check'}:${g.key}:${round}`, phase: round > 1 ? 'Confirm' : 'Check', schema: CHECK_SCHEMA, effort: 'high' })

const results = await pipeline(GROUPS,
  g => agent(`You apply the lead's rulings to spec text, as the only writer for these files in this run.
${g.scope}
Write a log at ${g.log}: one line per ruling item with file, section and what changed.
${RULES}`, { label: `apply:${g.key}`, phase: 'Apply', effort: 'high' }),
  async (applied, g) => {
    let c = await check(g, 1, '')
    const rounds = [{ round: 1, check: c }]
    let round = 1
    while (c && (c.must_fix.length || c.should_fix.length) && round <= 2) {
      const items = [...c.must_fix.map(x => 'MUST: ' + x), ...c.should_fix.map(x => 'SHOULD: ' + x)].join('\n')
      const fix = await agent(`Fix the ${g.key} rulings apply after an independent check. Apply every item below, and add a "Fix round ${round}" section to ${g.log}. Keep all other text byte-identical, and don't re-copy files that already have a .pre_lead3.md copy.
${g.scope}
Items:
${items}
${RULES}`, { label: `fix:${g.key}:${round}`, phase: 'Fix', effort: 'high' })
      round += 1
      c = await check(g, round, c.must_fix.join('\n') || '(should-fix only)')
      rounds.push({ round, fix, check: c })
      if (c && !c.must_fix.length) break
    }
    return { group: g.key, applied, rounds, final: c }
  })
return results