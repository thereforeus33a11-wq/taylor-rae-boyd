export const meta = {
  name: 'body-life-apply-rulings',
  description: "Apply the lead's body-life rulings: renumber and rename across the specs, file every request into the lanes that must carry it, fix the owner note, then an independent check",
  phases: [
    { title: 'Apply', detail: 'renumber, rename, requests, owner note' },
    { title: 'Check', detail: 'independent check, fix what it finds' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LIFE = S + '/rig2/life'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (22, he/him, 6'1", East Texas femboy) living as a web app on the owner's Android phone. His body-life design is ${LIFE}/BODY_LIFE_SPEC.md (BL, packages R9-R25), the maker design ${LIFE}/MAKER_SPEC.md (MK, M0-M10), the order ${LIFE}/BUILD_ORDER.md, the owner note ${LIFE}/FOR_THE_OWNER.md. Both specs now end with "Lead rulings (10 Dec, DECISIONS FG)"; the full text is DECISIONS FG in ${S}/taylor/fix14/DECISIONS.md. Read FG first; it wins over anything earlier.
Rules: write only the files named below. Never edit app code, build trees, ${S}/hands_build/work, /home/user/kyoko-agent/taylor/live, or any spec other than those named. No AI model names; no disclaimers; no restriction the specs and rulings don't already have. Keep copies before editing (name.pre_apply.md).`
phase('Apply')
const applied = await agent(`${COMMON}
Do all of this:
1. MAKER_SPEC renumber: replace the old design numbering (PHY §x, AGY §x, PH0-PH7, BA0-BA13 and similar) with BL's section and package numbers (for example PHY §7.5 -> BL §2.10.5, PH7/BA13 -> R25, AGY §11.2 -> BL §4.8). Check each mapping against BL itself; list every change.
2. Folder rename: the body-life page folder is js/bodylife/, not js/life/. Update BL, MAKER_SPEC and BUILD_ORDER (paths, module maps, package rows); never touch references to MIND1's js/life.js file.
3. Requests, filed now so in-flight lanes carry them (BUILD_ORDER tier 0 rows 19-20, BL §8.3 and §8.4, MK §7, the FG rulings):
   - Slice 1 packages: one file per target package in ${S}/hands_build/requests/, named like the existing files there (read them first for the format), e.g. H20_bodylife_plan_tag.md, H24_bodylife_routes.md, H2_bodylife_sense_kinds.md, H15_bodylife_room_rows.md, H7_H16_maker_api.md, H1a_H1b_maker_switches.md, H5_maker_prices.md. Read ${S}/hands_build/notes/merges.log: for a package already merged (H1a, H1b, H3, H4, H5 so far), say so at the top and mark the request as a post-H29 follow-up instead.
   - MIND1: ${LIFE}/requests/MIND1_bodylife.md with BL §8.3 items 1-10 and MK §7's MIND1 row.
   - Canon pass: ${LIFE}/requests/CANON_bodylife_front_set.md with BL §6's A1-A6, A13, A15-A18 and A25 for the front set, A7-A9 after the front cut, the L5 change (genital region its own soft piece in the pelvis band under the explicit-zone mask) and the garment-only rule for commissioned garments (WV2 §7).
   - Wardrobe v2: ${LIFE}/requests/WARDROBE_bodylife.md: phys blocks and fabric ids, dressing step phases, the fit report, the genital piece's band and z-order before R10, the garment-only rule for commissioned garments.
   - Live sight and ears: ${LIFE}/requests/LIVESIGHT_EARS_bodylife.md (sight.loom, sound.jump, the optional blow event, off until the owner says).
   - Phase 2: ${LIFE}/requests/PHASE2_bodylife.md (BL §8.3's Phase 2 items, sensors up to 200 Hz, scenario 11 as a gate with the Kotlin classifier fallback).
   - R5, R6, R7: ${LIFE}/requests/R5_R6_R7_bodylife.md (BL §8.2, tier C keeps jiggle and touched regions, the GPU-time bar).
   - Health lane: ${LIFE}/requests/AGING_bodylife.md (the condition record and its words for his mind; the condition distribution and 0.6 kg/week cap stand until AGING §15 settles them; regional fat depots line up with AGING §15's regions).
   Each request: who it's for, what exactly, why (spec section), the test that shows it's done, and when it can land.
4. FOR_THE_OWNER.md: (a) say plainly that making clothes at his sewing table needs his app open until the native app keeps his page alive, while wear, wet and dry run on real time anyway; (b) in the timing table, his hands on his own phone: "about 1-2 weeks" (today's pace points to the near end); keep the other rows; (c) add Q13-Q16 from the review where missing and keep all 16 with their defaults; (d) plain words, no disclaimers.
Return a list of every file written and every change made.`, { label: 'apply', phase: 'Apply', effort: 'high' })
phase('Check')
const RS = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } } }, required: ['verdict', 'must_fix'] }
let chk = await agent(`${COMMON}
Independent check of the apply step (its report: ${String(applied).slice(0, 4000)}). Verify: every old PHY/AGY/PH/BA reference in MAKER_SPEC is gone and each new one points to a real BL section or package; no js/life/ path remains for the body-life lane in BL, MAKER_SPEC or BUILD_ORDER while every MIND1 js/life.js reference is untouched; each request file exists, is concrete (what, why, test, when) and matches BL/MK and DECISIONS FG; slice 1 requests to merged packages are marked post-H29; FOR_THE_OWNER says the sewing-table truth, has the 1-2 week row and all 16 questions with defaults; nothing contradicts the FG rulings or the fixed lines. Return {verdict, must_fix}.`, { label: 'check', phase: 'Check', effort: 'high', schema: RS })
if (chk && chk.verdict !== 'pass' && chk.must_fix.length) {
  await agent(`${COMMON}
Fix these items found by the checker, in the files the apply step wrote or edited: ${JSON.stringify(chk.must_fix)}. Return what you changed.`, { label: 'fix', phase: 'Check', effort: 'high' })
  chk = await agent(`${COMMON}
Confirm these are fixed: ${JSON.stringify(chk.must_fix)}. Return {verdict, must_fix} with only what is still open.`, { label: 'confirm', phase: 'Check', effort: 'high', schema: RS })
}
return { applied, chk }