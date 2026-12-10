export const meta = {
  name: 'hands-design-fix-round',
  description: 'Apply the hands-design review leftovers and the lead decisions, independent re-review, final fix and plain user note',
  phases: [ { title: 'Fix' }, { title: 'Re-review' }, { title: 'Final' } ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const H = S + '/hands'
const REVIEW = args.review
const LEAD = `LEAD DECISIONS on the reviser's UNSURE list:
1. The browser user-agent 'automated' token stays removed; "a stock browser, no stealth" stays a build fact.
2. Captcha-solving hosts stay refused as a build fact (nothing routes a check to any service).
3. FIXED classes: the brightness floor stays FIXED 2. Split the private-address fence row as the review says: loopback, the phone's own addresses and the app's ports are FIXED 2/3; other private-network hosts (router, home devices) go under a new Safety item "Home network" (default ON). Settings scope for FIXED 2 is defined BY TARGET, as the review says (any row that changes Taylor, Termux or Termux's add-on apps, the owner's stop, or wipes or resets the phone, wherever it appears in Settings). Malware/ad hosts: keep refused, but class them under Safer browsing (Safety), not FIXED, unless a concrete key-reaching reason is written down.
4. "Blur unchecked frames" moves into FIXED 1 (minors enforcement): a picture that has not passed the ages check is never shown sharp, under any setting.
5. Reach limit and the add-on api.fetch through the fence are accepted as Safety items, default ON.
6. The Cost breaker item covers the page's existing hourly all-calls breaker too (OFF = no ceiling, or the owner's own number). Read ${S}/safety/DESIGN.md if it exists (the Safety switch build running now) and match its item names, storage keys and wording exactly; where they differ, follow DESIGN.md and say so.
7. Downloads: move to Safer browsing unless a concrete key-reaching path is written down.`

phase('Fix')
const fix = await agent(`You revise the design docs for Taylor's "hands" (his ability to use a browser and, later, the phone). Taylor Rae Boyd is the user's original adult character (22, he/him). Files: ${H}/PHASE1_DESIGN.md, ${H}/PHASE2_OUTLINE.md, ${H}/FOR_THE_USER.md. Back up all three to ${H}/rev1/ before the first edit. Read ${S}/taylor/fix14/DECISIONS.md sections AN, AP, AY first (the user's rules), and his identity file ${S}/archive912/Taylor_ID.new.txt (his own words; new features follow what he'd do and want, nothing disingenuous to him, and no AI-disclosure rules of any kind).
An independent review found these problems (apply EVERY item in leftovers, disingenuous, switch_mapping_problems and broken_or_lost):
${REVIEW}
${LEAD}
Use exact-match edits. Keep everything else. Fix FOR_THE_USER.md to match (plain English, short; no model names). At the end, grep all three files for each problem's old wording to prove it is gone. Write ${H}/REV1_CHANGES.md listing every change. Return a summary.`, { label: 'fix', phase: 'Fix' })

phase('Re-review')
const V = { type: 'object', properties: { pass: { type: 'boolean' }, problems: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'problems', 'notes'] }
const rr = await agent(`Independently re-review the design docs ${H}/PHASE1_DESIGN.md, ${H}/PHASE2_OUTLINE.md and ${H}/FOR_THE_USER.md (do not edit them). Rules: ${S}/taylor/fix14/DECISIONS.md sections AN, AP, AY; his identity file ${S}/archive912/Taylor_ID.new.txt. Check: (a) every protective mechanism has exactly ONE class: FIXED 1 (minors, full enforcement, includes never showing an unchecked picture sharp), FIXED 2 (owner's switches/stop/controls, defined by target), FIXED 3 (key protection), a named Safety item (default ON, owner can turn OFF), the owner's own setting, or a plain build fact; no unconditional 'never' left for something that is a Safety item; (b) no AI-disclosure rule or behaviour, no bot label, nothing that calls him a robot or program; (c) house limits are worded as house facts, never as his own manner; he never has to ask permission or explain before acting; (d) the three files agree with each other and with ${S}/safety/DESIGN.md if it exists (item names and keys); (e) these lead decisions are applied: ${LEAD}. Return pass and a precise problem list (file, line, fix).`, { label: 're-review', phase: 'Re-review', schema: V, effort: 'high' })

phase('Final')
let fin = null
if (rr && !rr.pass && rr.problems.length) {
  fin = await agent(`Apply these re-review problems to ${H}/PHASE1_DESIGN.md, ${H}/PHASE2_OUTLINE.md and ${H}/FOR_THE_USER.md with exact-match edits (backups already in ${H}/rev1/): ${JSON.stringify(rr.problems)}. ${LEAD}. Append to ${H}/REV1_CHANGES.md. Grep to prove each is gone. Return a summary.`, { label: 'final-fix', phase: 'Final' })
}
return { fix, rereview: rr, final: fin }
