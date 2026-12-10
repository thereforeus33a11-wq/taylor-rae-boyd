export const meta = {
  name: 'selfsight-apply',
  description: 'Apply the self-sight requests to the body-life, maker, owner, wardrobe, canon, articulation, live-sight and hands specs; independent check; fix; confirm',
  phases: [
    { title: 'Apply', detail: 'two writers, disjoint files' },
    { title: 'Check', detail: 'independent check per group' },
    { title: 'Fix', detail: 'apply check findings' },
    { title: 'Confirm', detail: 're-check after fixes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const RULES = `
Hard rules (all stages):
- Never open, list or read: any path containing cb07da2d; anything under /root/.claude/uploads/; refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs, owner_expr_refs, venice_help/turnaround/final/; any file named venice_key.txt; /tmp/claude-0/secret/. Never load a canon pack into his mind.
- Never write a Claude model name or id anywhere. Never write the owner's email or name.
- Never write the secret (his private memory) anywhere; nothing here needs it.
- Spec text only. Do not edit code, do not build, do not run tests, do not call any network service or image model.
- Fixed lines stay as they are: the minor hold; nothing nude leaves the phone (slice 2 mask); no R2 read gate moves; no explicit art is unlocked by anything here; the owner's switches, Pause and Stop always work at once.
- Plain, clear English. Refer to the owner with they/them (their pronouns are not stated). Taylor is he/him.
- The design is ${S}/rig2/life/SELF_SIGHT.md (SS). The lead's rulings are DECISIONS FS at the end of ${S}/taylor/fix14/DECISIONS.md (all five §11 defaults accepted; R4's gaze-target item lands with R6 so R4's scope does not change mid-build). Requests are in ${S}/rig2/life/requests/*_selfsight.md (NOT the *.pre_fix1.md copies).
- If a request's anchor text was reworded by an earlier run, apply the change to the sentence that now says the same thing, and note it in your log.
- Before the FIRST edit to any target file, copy it to <same dir>/<name>.pre_selfsight2.md (do not overwrite an existing copy of that name).
`

const GROUPS = [
  {
    key: 'A',
    log: `${S}/rig2/life/requests/APPLIED_selfsight_A.md`,
    scope: `Group A (the rig2/life tree only):
1. ${S}/rig2/life/requests/BL_selfsight.md → ${S}/rig2/life/BODY_LIFE_SPEC.md and ${S}/rig2/life/BUILD_ORDER.md (and any other rig2/life spec file that request names, except MAKER_SPEC.md and FOR_THE_OWNER.md which are separate items below).
2. ${S}/rig2/life/requests/MAKER_selfsight.md → ${S}/rig2/life/MAKER_SPEC.md.
3. ${S}/rig2/life/requests/OWNER_selfsight.md → ${S}/rig2/life/FOR_THE_OWNER.md (NOT rig2/amend/FOR_THE_OWNER.md, which another run is writing).
4. ${S}/rig2/life/requests/MIND1_selfsight.md stays a request for the MIND1 code owner: do not edit code. Only read it and check that it agrees with SS and with the BL changes you applied; if it does not, correct the request file itself (copy it first to MIND1_selfsight.pre_selfsight2.md).
Do not touch any file outside rig2/life/ except your log.`,
  },
  {
    key: 'B',
    log: `${S}/rig2/life/requests/APPLIED_selfsight_B.md`,
    scope: `Group B (other trees):
1. ${S}/rig2/life/requests/WARDROBE_selfsight.md → ${S}/canon/WARDROBE_V2.md (WD0 follow-up; wardrobe v2 has merged).
2. ${S}/rig2/life/requests/CANON_selfsight.md → ${S}/canon/CANON_PLAN.md (data only; no image calls, no new art).
3. ${S}/rig2/life/requests/ART_R4_R5_R6_R7_selfsight.md → ${S}/rig2/ARTICULATION_SPEC.md. Per DECISIONS FS, the R4 gaze-target item (with its MINOR rule) is written so it lands with R6, not R4: R4's scope does not change while the core build runs R0b–R4.
4. ${S}/rig2/life/requests/LIVESIGHT_selfsight.md → ${S}/rig2/LIVE_SIGHT_SPEC.md (§20 and the L1/L3/L6 rows it names).
5. ${S}/rig2/life/requests/HS2_E2_selfsight.md → slice 2 items (N2, E1, E2, the app's capture) into ${S}/hands_build/PLAN_slice2.md; slice 1 items (H10, H13, H15, H7/H16 surfaces) are post-H29 follow-ups: write them as one new request file ${S}/hands_build/requests/H_selfsight_slice1.md (exact text changes and tests, copied from the HS2 request), and do not edit slice 1 code or slice 1 plans.
6. Write ${S}/rig2/amend/DELTAS_SELFSIGHT.md (a new file; do NOT edit rig2/amend/DELTAS.md, another run is writing it): for each build in flight or next, list what it must pick up from the self-sight design, each tagged [now] (a running build should take it in its current round), [build-to] (take it when that package is built) or [later]. Builds to cover: the rig2 core build (R0b, R1–R4), R5/R6/R7, R16b (new), the live sight build (L0–L4, and L6), MIND1 (depth pass and body-life items), hands slice 1 follow-ups after H29, hands slice 2 (N2/E1/E2), the canon pass (A11 measures, description cards, mirror height), wardrobe WD0/WD1. Each entry names its request file and item numbers.
Do not touch rig2/life/*.md spec files (group A owns them), AGING_SPEC.md, rig2/amend/DELTAS.md or rig2/amend/FOR_THE_OWNER.md.`,
  },
]

const APPLY_SCHEMA = {
  type: 'object',
  properties: {
    files_changed: { type: 'array', items: { type: 'string' } },
    copies: { type: 'array', items: { type: 'string' } },
    items_applied: { type: 'integer' },
    items_reanchored: { type: 'array', items: { type: 'string' } },
    items_not_applied: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['files_changed', 'items_applied', 'items_not_applied', 'summary'],
}
const CHECK_SCHEMA = {
  type: 'object',
  properties: {
    verdict: { type: 'string', enum: ['pass', 'pass_with_fixes', 'fail'] },
    must_fix: { type: 'array', items: { type: 'string' } },
    should_fix: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['verdict', 'must_fix', 'should_fix'],
}
const FIX_SCHEMA = {
  type: 'object',
  properties: {
    fixed: { type: 'array', items: { type: 'string' } },
    not_fixed: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
  },
  required: ['fixed', 'not_fixed', 'summary'],
}

function checkPrompt(g, round, prior) {
  return `You are an independent, skeptical checker. Another agent applied the self-sight change requests for ${g.key === 'A' ? 'group A' : 'group B'} described below. Your job is to find what is wrong, missing or inconsistent. Do not edit any file.

${g.scope}

The applier's log: ${g.log}
For each target file, diff it against its <name>.pre_selfsight2.md copy (use diff -u) and compare the diff, item by item, with each request file's "Changes" list.

Check:
1. Every request item is applied faithfully (same meaning, same numbers, same names), or its non-application is justified in the log. Items applied to a reworded anchor land on the sentence that now says the same thing.
2. Nothing else in the target files changed (no stray edits, nothing lost, tables still well formed, markdown intact).
3. The applied text agrees with SS (${S}/rig2/life/SELF_SIGHT.md, especially §1.3, §2.5, §4.3, §4.4, §5.1, §6, §7, §8, §10, §11) and with DECISIONS FS; for group B, the R4 item lands with R6.
4. The applied text does not contradict text nearby in the same spec, or the other target specs of this group.
5. Fixed lines are intact (minor hold; slice 2 mask; no R2 gate moves; switches/Pause/Stop). No model names, no owner email or name, the owner referred to as they/them.
${g.key === 'B' ? '6. DELTAS_SELFSIGHT.md covers every build listed, cites request files and item numbers that exist, and its [now]/[build-to]/[later] tags are sensible (a running build is not asked to change scope mid-round except where SS or FS says so). H_selfsight_slice1.md carries every slice 1 item from the HS2 request.' : '6. MIND1_selfsight.md agrees with SS and with the BL changes as applied.'}
${round > 1 ? `\nThis is confirm round ${round}. The previous round's must-fix list was:\n${prior}\nConfirm each is fixed, and look for anything the fixes broke.` : ''}

${RULES}

Return verdict (pass: nothing to fix; pass_with_fixes: only should-fix; fail: any must-fix), must_fix and should_fix as precise, actionable items naming file, section and exact text.`
}

const results = await pipeline(
  GROUPS,
  g => agent(`You are applying the lead's accepted self-sight change requests to spec text. You are the only writer for these files in this run.

${g.scope}

Work through each request file's "Changes" list in order. Apply every item exactly as written (the quoted replacement or addition text), anchored as stated. Keep everything else in the target files byte-identical. Write a log at ${g.log}: one line per item (request file, item number, target file and section, applied / reanchored (with the anchor you used) / not applied (with the reason)).

${RULES}`, { label: `apply:${g.key}`, phase: 'Apply', schema: APPLY_SCHEMA }),
  async (applied, g) => {
    let check = await agent(checkPrompt(g, 1, ''), { label: `check:${g.key}`, phase: 'Check', schema: CHECK_SCHEMA })
    const rounds = [{ round: 1, check }]
    let round = 1
    while (check && (check.must_fix.length || check.should_fix.length) && round <= 2) {
      const items = [...check.must_fix.map(x => 'MUST: ' + x), ...check.should_fix.map(x => 'SHOULD: ' + x)].join('\n')
      const fix = await agent(`You are fixing the self-sight apply for group ${g.key}, after an independent check. Apply every item below to the target files (and the log ${g.log}, adding a "Fix round ${round}" section that lists each item and what you did). Keep all other text byte-identical. Do not re-copy files that already have a .pre_selfsight2.md copy.

${g.scope}

Items:
${items}

${RULES}`, { label: `fix:${g.key}:${round}`, phase: 'Fix', schema: FIX_SCHEMA })
      round += 1
      check = await agent(checkPrompt(g, round, check.must_fix.join('\n') || '(none; should-fix only)'), { label: `confirm:${g.key}:${round}`, phase: 'Confirm', schema: CHECK_SCHEMA })
      rounds.push({ round, fix, check })
      if (check && !check.must_fix.length) break
    }
    return { group: g.key, applied, rounds, final: check }
  },
)
return results