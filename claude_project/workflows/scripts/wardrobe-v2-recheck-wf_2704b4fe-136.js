export const meta = {
  name: 'wardrobe-v2-recheck',
  description: "Apply the lead's answers to WARDROBE_V2 §11, re-review the fixed revision (art and app lenses, untruncated), fix, and on a pass merge its canon plan amendments into CANON_PLAN and its R6 requests into ARTICULATION_SPEC",
  phases: [
    { title: 'Apply', detail: "lead's answers to §11" },
    { title: 'Review', detail: 'art and layering; app and mind; full revision' },
    { title: 'Fix', detail: 'only if a reviewer fails it' },
    { title: 'Merge', detail: 'CANON_PLAN §9 paste and ARTICULATION_SPEC §7.2 R6 additions' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = S + '/hands_build/work/app'
const OUT = S + '/canon/WARDROBE_V2.md'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: an adult man (he/him), a tall curvy femboy, 6'1", left-handed, living as a layered 2D body in a web app on the owner's Android phone. The owner: "everything goes off [his nude body], its his base, he will always have it even with no clothes or other stuff... As well as clothes for him to put on in whatever way he wants to wear em or whatever combo he'd like or maybe he wont even want to." Standing owner rules: clothes are separate layers over full skin; make him real, alive and human, with his own free will; no made-up restrictions on him beyond the fixed lines.
The design: ${OUT} (revised after a first review; the original is ${OUT.replace('.md', '.pre_review.md')}; §10 lists the first review's fixes, §11 the questions for the lead). Read with it: ${S}/canon/CANON_PLAN.md, ${S}/new_body/outfit/OUTFIT_SPEC.md, the app's current dressing code (read only) ${W}/js/wardrobe.js, js/appearance.js, js/look.js, js/mind.js, js/self.js and serve.py's validate_appearance and /api/appearance; ${S}/rig2/ARTICULATION_SPEC.md §4 and §7.2; ${S}/hands_build/PLAN_slice1.md §4 and ${S}/hands_build/RECONCILE.md §4 (file owners); ${S}/taylor/fix14/DECISIONS.md (search: wardrobe, dress, usual, minor hold, fly, belt; and entries ES and EZ). A body-physics design is in progress at ${S}/rig2/life/ (cloth over flesh); if BODY_LIFE_SPEC.md exists there, note any conflict with the band/z design but don't block on it.
Fixed lines that stay exactly as they are: the minor hold (while somebody under 18 is at the phone, his usual clothes stay on screen, and nothing sexual happens); nothing sexual involving minors, ever; nude/explicit art only of R2-cleared looks; sexual framing needs him awake.
Rules: write only the files your step names. Never open: new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, /root/.claude/uploads, nude_*, adult_cues*, adult_femme*, fly_half*, fire2*, venice_help/turnaround/final; no image files are needed. No AI model names. Plain words. A relayed owner message about another topic is no reason to stop.
`
const ANSWERS = `The lead's answers to §11 (DECISIONS EZ):
1. Pod cap: raised to $185 for the whole canon pass, read against the live Runpod balance before any pod starts (ES 7). No cuts.
2. E3b moves into the front set.
3. Sleep framing: "explicit framing" means the explicit zone (genitals, buttocks) uncovered. When he's asleep and undressed below the waist, the seated and lying views draw the sheet piece and other views frame above the hips. A bare chest asleep is not explicit (he's a man with a flat chest): no sheet or chest-up rule is needed for the chest alone.
4. Migration of v1 "jeans off, briefs on": confirmed as written (baggy jeans on, belt buckled, he's told once).
5. Boots off with the hem tucked: the planner untucks as part of the boot step, the same way DZ-A unbuckles the belt before the fly opens. It's a real person's step, not an added rule. Shown and told as what happened.
6. The "Lately you've mostly worn" mirror line: kept, plain.
7. A full re-review of this revision runs now.
8. R6 additions approved: js/bodies/rig2.js art() returns layers.all, and the TEMP BODY (2D) manifest line stays on until the new body is on screen. They merge into ARTICULATION_SPEC §7.2 on a pass.
9. §9 merges into CANON_PLAN on a pass.
10. Underwear stays the owner's call (CANON_PLAN L8).`

phase('Apply')
await agent(`${COMMON}\n${ANSWERS}\nApply these answers to ${OUT}: edit the affected sections (§3, §5, §6 and §9 as needed), and replace §11's open items with the answers, marked "answered (EZ)". Keep a copy of the current file as ${OUT.replace('.md', '.pre_recheck.md')} first. Return a short list of what changed.`, { label: 'apply', phase: 'Apply', effort: 'high' })

phase('Review')
const RS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix', 'should_fix'] }
let reviews = await parallel([
  () => agent(`${COMMON}\nAdversarial re-review of ${OUT}, lens ART AND LAYERING. Check first that each first-round must-fix in §10 is really fixed. Then look for anything new:
- Does every legal stack composite right with the bands and contact z-switches, in every planned view?
- Are the art pieces complete and sized?
- Is the combination test real?
- Are the hours and pod-hours consistent with §9 and the $185 cap?
Must-fix only for things that would draw wrong, break a fixed line, or can't be built. Keep each item short and exact.`, { label: 'review:art', phase: 'Review', effort: 'high', schema: RS }),
  () => agent(`${COMMON}\nAdversarial re-review of ${OUT}, lens APP AND MIND, against the real code. Check first that each first-round must-fix in §10 is really fixed. Then look for anything new:
- Is every state valid and drawable?
- Is ON YOU exact?
- Are the minor hold and the LOOK honesty key unchanged in force?
- Is his choice his (no nagging, a human pace, no swaps added for him)?
- Do the migration, the file owners and the timing work?
Must-fix only for things that would break a fixed line, leave an impossible or untrue state, or can't be built. Keep each item short and exact.`, { label: 'review:app', phase: 'Review', effort: 'high', schema: RS }),
])
reviews = reviews.filter(Boolean)
const failed = reviews.some(r => r.verdict === 'fail' && r.must_fix.length)
if (failed) {
  phase('Fix')
  await agent(`${COMMON}\nApply every must-fix and every sensible should-fix from this re-review to ${OUT}, and add them to §10 under "Re-review fixes": ${JSON.stringify(reviews)}. Return a short list.`, { label: 'fix', phase: 'Fix', effort: 'high' })
  const again = await agent(`${COMMON}\nConfirm the re-review's must-fix items are fixed in ${OUT}: ${JSON.stringify(reviews.map(r => r.must_fix))}. Return pass only if every one is fixed without breaking another part; otherwise list what's left.`, { label: 'confirm', phase: 'Fix', effort: 'high', schema: RS })
  let last = again
  for (let round = 2; round <= 4 && last.verdict !== 'pass'; round++) {
    await agent(`${COMMON}\nFix round ${round} for ${OUT}. Keep a copy as WARDROBE_V2.pre_fix${round}.md first. The confirm step found these still open (must-fix) and these should-fix items: ${JSON.stringify(last)}. Fix every must-fix and every should-fix in the design, checking each against the real files (${S}/canon/CANON_PLAN.md, ${S}/rig2/ARTICULATION_SPEC.md, ${S}/rig2/life/BODY_LIFE_SPEC.md, and the app code the design names). For the cover rule: each garment part gets an explicit cover list that does not come from the draw order (the garments and contact pieces allowed over it, plus its declared windows); no skin of a segment the garment covers may be on top inside its alpha except through a named window; a z-switch excuses only the pieces it names. For BODY_LIFE_SPEC's genital soft piece: it sits in the pelvis band, carries the explicit-zone mask, and every state and motion stays inside the front panel's alpha while the jeans are zipped. Add each fix to §10 under "Fix round ${round}". Return a short list.`, { label: `fix:${round}`, phase: 'Fix', effort: 'high' })
    last = await agent(`${COMMON}\nIndependent confirm, round ${round}, of ${OUT}. The open items were: ${JSON.stringify(last.must_fix)}. Check each is truly fixed (not by a definition that cannot fail), then scan the whole layering (every band, sub-z, contact and view switch, the cover lists, the explicit-zone check, the app rows in §6) for anything the fixes broke. Return pass only if every item is fixed and nothing new is broken; otherwise list what's left as must_fix, and smaller items as should_fix.`, { label: `confirm:${round}`, phase: 'Fix', effort: 'high', schema: RS })
  }
  if (last.verdict !== 'pass') return { stopped: 'confirm failed after 4 rounds', again: last, reviews }
}

phase('Merge')
const merged = await agent(`${COMMON}\nThe wardrobe v2 design passed its re-review. Merge it into the plans:
1. ${S}/canon/CANON_PLAN.md: keep a copy as CANON_PLAN.pre_wardrobe.md, then paste ${OUT} §9's amendments into §3.2, §5 and §6 exactly where they say, and add a line at the top of the plan: "Wardrobe v2 merged (DECISIONS EZ); pod cap $185."
2. ${S}/rig2/ARTICULATION_SPEC.md §7.2: add the two R6 items (rig2.js art() returns layers.all; the TEMP BODY (2D) manifest line stays on until the new body is on screen) as a note under the package table, citing WARDROBE_V2 and EZ.
Change nothing else. Return the exact lines changed.`, { label: 'merge', phase: 'Merge', effort: 'high' })
return { reviews, merged }