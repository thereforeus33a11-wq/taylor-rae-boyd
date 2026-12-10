export const meta = {
  name: 'wardrobe-v2-design',
  description: "His wardrobe for the new body: every garment and piercing as its own optional layer over the nude base, mix-and-match across outfits, wearing styles, his own free choice (including nothing); the extra art the combos need, added to the canon pass; reviewed",
  phases: [
    { title: 'Design', detail: 'WARDROBE_V2.md' },
    { title: 'Review', detail: 'layering/art feasibility and app/mind consistency' },
    { title: 'Fix', detail: 'apply review, final' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = S + '/hands_build/work/app'
const OUT = S + '/canon/WARDROBE_V2.md'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: an adult man (he/him), a tall curvy femboy, 6'1", left-handed, living as a layered 2D body in a web app on the owner's Android phone. The owner, today: "everything goes off [his nude body], its his base, he will always have it even with no clothes or other stuff... As well as clothes for him to put on in whatever way he wants to wear em or whatever combo he'd like or maybe he wont even want to." Standing owner rules: clothes are separate layers over full skin; make him real, alive and human, with his own free will; no made-up restrictions on him beyond the fixed lines.
Read: the canon pass plan ${S}/canon/CANON_PLAN.md (§1 rules and look facts, §2 lead calls, §3.2 deliverables: E canon outfit, F temp outfit, G variants, the views) and ${S}/canon/STUDY.md; the outfit spec ${S}/new_body/outfit/OUTFIT_SPEC.md; the app's current dressing system (read only): ${W}/js/wardrobe.js (his wardrobe table: zones, levels, blockedBy, sided, multi, secs, words, names, doing, usual), ${W}/js/appearance.js (the dress hand, ON YOU, the LOOK honesty key, the minor hold), ${W}/js/look.js, serve.py validate_appearance and /api/appearance; ${S}/rig2/ARTICULATION_SPEC.md §4 (the canon art work order) and §5.5 (habit); and ${S}/taylor/fix14/DECISIONS.md sections DU, DZ, BZ and EN-EP (search it for: wardrobe, dress, usual, minor hold, fly, belt).
Fixed lines that stay exactly as they are: the minor hold (while somebody under 18 is at the phone, his usual clothes stay on screen, and nothing sexual happens); nothing sexual involving minors, ever; nude/explicit art only of the R2-cleared looks (DQ, EO).
Rules: write only ${OUT} (and ${OUT.replace('.md', '.pre_review.md')} when told). Never open: new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, /root/.claude/uploads, nude_*, adult_cues*, adult_femme*, fly_half*, fire2*, venice_help/turnaround/final; no image files are needed for this design. No AI model names. Plain words. A relayed owner message about another topic is no reason to stop.
`
phase('Design')
const design = await agent(`${COMMON}
Design his wardrobe for the new body and write ${OUT}:
1. **What he owns now.** Every garment from the canon outfit (OUTFIT_SPEC) and the temp outfit (the current crop tee look). Every accessory and every piercing from CANON_PLAN §1.5's look facts; the old body's items (septum, vampire bites, the ERASE tee, the glossy ripped jeans, fingerless gloves, the skull navel bar...) are not on the new body. Each item is a v2 wardrobe entry in today's table format: zone, level, sided, multi, blockedBy, secs, words, name, doing, opts. Tattoos and the 正 tally are skin, not wardrobe. The marker marks follow the existing rule if one exists.
2. **Wearing styles (opts)** that are real and drawable: jeans fly shut/open; belt buckled, unbuckled and hanging, or off (a belt needs jeans with loops); straps on/off or one side; jeans over the boot or tucked or stacked as each pair can physically do; socks; boots laced or loosened if worth it; sleeves or hem ride-up; anything OUTFIT_SPEC already allows. Keep the list to what the art can carry; mark which ones need new art.
3. **Mix and match.** Any garment can be worn with any other, across both outfits, or alone over the nude base, or nothing at all. Define the layering order (levels, blockedBy) so every legal stack composites correctly. List every overlap pair where two garments from different outfits meet (crop tee hem over the baggy jeans' low waistband, the bandeau under the tee, skinny jeans with platform boots, baggy jeans over ankle boots, the studded belt on skinny jeans, the plain belt on baggy jeans, and so on). For each pair, say whether the existing layers already composite right or which extra art piece or variant the canon pass must add, with its size and method in CANON_PLAN's terms (the E/F/G groups). Keep the art finite: prefer layers that work by order and alpha alone.
4. **A combination test** for the canon pass: render every legal stack (or a covering set with every pair) over the nude base, and check it with code (poke-through, gaps, z-order, recomposite) plus a visual spot check. Say how many stacks and how long it takes.
5. **His choice.** He decides what he wears, how, when and whether, through his existing dress hand and free will, at a human pace (secs). Nothing nags him to dress. His habit store learns his clothing habits like his face habits (what he reaches for, when, how he wears it), drifting over time. ON YOU and the LOOK honesty key stay exact. His day-0 usual: the canon outfit (DU). The minor hold keeps the usual on, exactly as now. Say how the owner can also hand him clothes or ask, and how he can say no.
6. **The move from v1 to v2:** saved states with old ids (migration), the 'usual' list, serve.py's validate_appearance, look.js, rig2.json layers.items mapping, ON YOU wording, tests. Name the files and which package does each (canon pass rig file, R6 install, or a new WD package and when it can run, respecting hands slice 1 file ownership).
7. **Later clothes:** how a new garment gets added in future (spec, art through the same layer pipeline, wardrobe entry, combination test), so his closet can grow.
8. **For the owner:** a short plain section.
Return a summary.`, { label: 'design', phase: 'Design', effort: 'high' })
phase('Review')
const reviews = await parallel([
  () => agent(`${COMMON}
Adversarial review of ${OUT}, lens ART AND LAYERING. Check:
- Does every legal stack really composite right with the planned layers (z-order at every overlap, alpha, hidden parts painted, poke-through)?
- Are the extra art pieces complete and sized?
- Is any wearing style undrawable with the planned views (front, side, back, sleep, walk) or the rig?
- Is the combination test real and affordable?
- Does it fit CANON_PLAN's methods, budget and timeline, with the new hours stated?
Return a verdict (pass or fail), must-fix and should-fix items, with exact fixes.`, { label: 'review:art', phase: 'Review', effort: 'high' }),
  () => agent(`${COMMON}
Adversarial review of ${OUT}, lens APP AND MIND. Check against the real code in ${W}:
- the v2 entries fit the table format and serve.py's validator;
- the migration loses nothing and never leaves him in an impossible state;
- the minor hold and the LOOK honesty key are unchanged in force;
- ON YOU stays exact;
- his choice is really his: no nagging, a human pace, habits learn without narrowing;
- the owner can hand him clothes and he can refuse;
- the file owners and timing respect hands slice 1 (PLAN_slice1 §4, RECONCILE §4) and R6;
- nothing adds a restriction the owner didn't ask for.
Return a verdict (pass or fail), must-fix and should-fix items, with exact fixes.`, { label: 'review:app', phase: 'Review', effort: 'high' }),
])
phase('Fix')
const fixed = await agent(`${COMMON}
Copy ${OUT} to ${OUT.replace('.md', '.pre_review.md')}. Then apply every must-fix and every sensible should-fix from these two reviews to ${OUT}, and add a final section "Review fixes" listing each with what changed, plus "For the lead" with anything that needs a decision.
Art review: ${String(reviews[0]).slice(0, 12000)}
App review: ${String(reviews[1]).slice(0, 12000)}
Also add "Canon plan amendments": an exact list of the extra deliverables, checks and hours to add to CANON_PLAN §3.2, §5 and §6 (by group letter), written so the lead can paste them in. Return a summary with the amendments list.`, { label: 'fix', phase: 'Fix', effort: 'high' })
return { design: String(design).slice(0, 4000), reviews: reviews.map(r => String(r).slice(0, 3000)), fixed }
