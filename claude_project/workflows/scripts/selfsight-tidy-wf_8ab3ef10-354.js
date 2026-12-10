export const meta = {
  name: 'selfsight-tidy',
  description: 'Apply the self-sight apply run leftovers (8 should-fix, 2 lead items) and confirm',
  phases: [{ title: 'Tidy' }, { title: 'Confirm' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const RULES = `Hard rules: never open any path containing cb07da2d, anything under /root/.claude/uploads/, refs_excluded, refs_drive, nipref, taylor/nip, new_body_refs, detail_refs, owner_expr_refs, venice_help/turnaround/final/, any venice_key.txt, or /tmp/claude-0/secret/. No model names, and no owner name or email. Spec and request text only: no code, no builds, no network. The fixed lines stay as they are (the minor hold; nothing nude leaves the phone; no R2 gate moves; switches, Pause and Stop). Refer to the owner as they/them. Before the first edit to a file, copy it to <name>.pre_sstidy.md, but don't overwrite an existing copy.`
const LEAD = `Lead rulings for this tidy (DECISIONS FS follow-up):
- Apply every item in ${S}/rig2/life/requests/SELFSIGHT_LEFTOVERS.md exactly as the checker wrote it. Where an item offers options, take the first; for "Optional" items, apply them.
- The "self.sight" bus kind for H2: file a request at ${S}/hands_build/requests/H2_selfsight_bus.md, in the same form as the other files there. Check ${S}/hands_build to see whether H2 has merged. If it has, write the request as a post-H29 follow-up; if not, as an H2 fix-round item. Name the kind, its payload (no words, no region under MINOR), who emits it (R16b's queue, via BL §8.4) and who reads it, plus one test.
- The minor log value is written as \`stoppedBy: 'minor'\` (quoted) everywhere: BL, SS, MIND1, ART and LIVE_SIGHT. Normalise any bare form.
- BL item 1b (looks taken from his narration) stays unapplied. Self-looks come only from <look> tags, since nothing compiles narrated looks. Note this in the log.
Write a log at ${S}/rig2/life/requests/APPLIED_selfsight_tidy.md.`
const r1 = await agent(`${LEAD}\n${RULES}\nReturn a list of what you changed, by file and section.`, { label: 'tidy', phase: 'Tidy', effort: 'high' })
let c = await agent(`Independently confirm the self-sight tidy. Do not edit anything. Read ${S}/rig2/life/requests/SELFSIGHT_LEFTOVERS.md and the log ${S}/rig2/life/requests/APPLIED_selfsight_tidy.md, then diff each changed file against its .pre_sstidy.md copy. Check that:
- every leftover item landed as written;
- nothing else changed;
- the H2 request is well formed and correct about H2's state;
- \`stoppedBy: 'minor'\` is uniform across BL, SS, MIND1, ART and LIVE_SIGHT;
- no new contradiction appears near the edited text.
${RULES}\nReturn {verdict: pass|fail, must_fix: [...], should_fix: [...]}`, { label: 'confirm', phase: 'Confirm', effort: 'high', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] } })
let r2 = null
if (c && (c.must_fix.length || c.should_fix.length)) {
  r2 = await agent(`Apply these confirm findings to the self-sight tidy (append a "Fix" section to ${S}/rig2/life/requests/APPLIED_selfsight_tidy.md):\n${[...c.must_fix, ...c.should_fix].join('\n')}\n${RULES}`, { label: 'tidy:fix', phase: 'Tidy', effort: 'high' })
  c = await agent(`Re-confirm the self-sight tidy after its fix round. Do not edit anything. The previous findings were:\n${[...c.must_fix, ...c.should_fix].join('\n')}\nCheck that each is fixed and that nothing broke. ${RULES}\nReturn {verdict, must_fix, should_fix}.`, { label: 'confirm:2', phase: 'Confirm', effort: 'high', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] } })
}
return { r1, r2, final: c }