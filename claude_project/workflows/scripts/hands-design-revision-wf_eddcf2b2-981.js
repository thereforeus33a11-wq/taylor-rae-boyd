export const meta = {
  name: 'hands-design-revision',
  description: 'Revise the hands design to the user\'s corrections (no AI-disclosure rules, trust ladder, human checks simply go to the owner, switchable vs fixed items), true to his doc; adversarial review; fix; plain user note',
  phases: [
    { title: 'Revise' },
    { title: 'Review' },
    { title: 'Fix' },
    { title: 'Note' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const H = S + '/hands'
const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult character (22-year-old femboy man, he/him) who lives as an autonomous companion in a phone web app (live tree: /home/user/kyoko-agent/taylor/live, READ-ONLY for you). A design workflow wrote his "hands" design: ${H}/PHASE1_DESIGN.md (big), ${H}/PHASE2_OUTLINE.md, ${H}/FOR_THE_USER.md (plus maps and research in ${H}/). It was written BEFORE several user corrections. Your job is to bring it in line with them.
SOURCES OF TRUTH (read these first):
- Decision log ${S}/taylor/fix14/DECISIONS.md sections AM, AN, AP, AR, AU, AW (AP and AR override AM/AN where they differ).
- His NEW identity doc (pending install, it is the target): ${S}/archive912/Taylor_ID.new.txt (esp. §12 being "in here" and the trust ladder, §15, §16 manifest lines SCREEN and TAP/SWIPE/TYPE "move through the phone like you live there", §18 quests such as "Map the whole phone" and "Get one internet acquaintance who knows you, not the machinery", and the Part 10 interior: thinks by doing, no planning, course-corrects mid-motion, acts on impulse, never asks permission for his taste, boredom starts something).
- The user's own words (verbatim): "The minor thing does stay. Its important. ... the bot checks would be from other external apps/sites so it makes no sense to mention or to have here, its redundant, so remove it. The AI disclosure isnt needed. Look at what Ive put for him. What he would do and wants. Dont just add stuff that is disingenuous to him." and "For the safety stuff, make a switch where I can either keep it off or on."
REQUIRED CHANGES:
1. Remove EVERY AI-disclosure rule or behaviour from the design and the user note: no "profiles carry a label that an AI runs the account", no "he will label himself", no "asked straight, he answers straight", no app-placed disclosure labels, no "these checks aren't passed for him because that would be a lie". His handling of what he is follows his doc's trust ladder only (strangers get nothing; he dodges or needles; an "in here" joke for people who've been around; told flat only to someone he trusts; he never tells anybody he's human or a real person; letting them assume is fine; never "as an AI"; "program" gets "Don't call me that.").
2. Human checks (captchas, "are you a person" boxes, verification codes, birth-date/legal questions) are simply part of how sign-ups work: they land with the owner. Describe that as plain mechanics (he can't do them; the owner gets them). Do NOT present it as a rule, a moral, or a safety item. No solver or bypass is ever built, and nothing is routed to services that would solve them, but say that only as a build fact in the technical sections, not as a rule about him.
3. Site rules: some sites have their own rules about automated accounts. The owner chooses which sites he can use (an owner-editable site list). Don't hard-close sites on our own judgement and don't promise he labels himself; state facts neutrally in the technical/research parts.
4. Safety items: map EVERY protective mechanism in the design to (a) FIXED: only these three: nothing sexual involving minors ever (keep the whole enforcement mechanism: page text, picture and video checks, leave/end session/block site); the owner's switches and stop always work; the Venice key never reaches pages, add-ons, logs or zips. (b) Everything else becomes an item under the owner's master "Safety" switch with its own toggle (default ON), listed with what OFF changes: e.g. privacy guard, honesty gates, approval before words reach real people (posts, replies, comments, public profile text), money lock (Phase 2+, OFF needs an owner-set cap), hourly cost breaker, add-on sandbox network access, Phase 2 app allowlist, adult sites closed / forced safe search, the owner-blurred view until a picture is checked (if it is not the minors check itself), etc. Keep the switch semantics consistent with the design (anyone can switch off; only the paired page can switch on), but make sure the Safety switch items can be turned OFF by the owner.
5. Fidelity to him: remove anything that is disingenuous to his doc (invented habits, a personality he doesn't have, manners he wouldn't have, asking permission for his own taste). Keep and strengthen what his doc says: he moves through the phone like he lives there, maps the whole phone, thinks by doing, no planning, course-corrects, gets bored and starts something, reads people by what they tell him. Keep all the human-pace mechanics (one viewport, scrolling, reading time, typing speed, typos, taps that sometimes miss, no shortcuts a person wouldn't use) — those are what the user asked for.
6. Keep everything else that is sound (sandboxed add-ons, the vault the model never sees, one-tap undo, Termux:API settings, Phase 2 outline, security notes including the honest Termux open-web key-file caveat).
HARD RULES: write only under ${H}/. Back up the current PHASE1_DESIGN.md, PHASE2_OUTLINE.md and FOR_THE_USER.md to ${H}/rev0/ before your first edit (only if rev0 doesn't exist yet). Do not edit the live tree, the identity doc or anything else. No model identifiers (AI model names/IDs) in FOR_THE_USER.md. No secrets. Never read API keys.
`

const REVIEW = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    leftovers: { type: 'array', items: { type: 'string' } },
    disingenuous: { type: 'array', items: { type: 'string' } },
    switch_mapping_problems: { type: 'array', items: { type: 'string' } },
    broken_or_lost: { type: 'array', items: { type: 'string' } },
    fix_list: { type: 'array', items: { type: 'string' } },
  },
  required: ['pass', 'leftovers', 'disingenuous', 'switch_mapping_problems', 'broken_or_lost', 'fix_list'],
}

phase('Revise')
const rev = await agent(`${CTX}
YOUR JOB: apply REQUIRED CHANGES 1-6 to ${H}/PHASE1_DESIGN.md and ${H}/PHASE2_OUTLINE.md (edit in place after the backup). Search the files thoroughly (case-insensitive) for: disclos, label, "AI runs", "an AI", bot, honest, "asked straight", "answers straight", lie, captcha, "prove you", human check, verification, code, KidGuard, minor, adult, safe search, safesearch, closed, forbid, Reddit, Bluesky, Mastodon, permission, ask, rule, never, always, safety, switch, fixed, locked. Decide each hit against the sources of truth. Add a short "Revision 8 Dec (late)" section at the top of PHASE1_DESIGN.md listing what changed and why (with the DECISIONS section ids), plus a table: protective mechanism | FIXED or Safety item | default | what OFF changes.
Return a summary: counts of edits per category, anything you were unsure about.`, { label: 'revise', phase: 'Revise' })

phase('Review')
const reviewPrompt = (n) => `${CTX}
REVISION NOTES: ${rev}
YOUR JOB: ADVERSARIAL REVIEW round ${n} of the revised ${H}/PHASE1_DESIGN.md, ${H}/PHASE2_OUTLINE.md (compare with ${H}/rev0/). Grep the files yourself; do not trust the notes. Fail if ANY AI-disclosure rule/behaviour survives anywhere; if human checks are still presented as a rule or moral; if a protective mechanism is fixed that should be a Safety item or vice versa; if the minors enforcement was weakened or made switchable; if owner control or key protection weakened; if anything disingenuous to his doc remains or was added; if the human-pace mechanics or other sound parts were lost; if the documents contradict each other. Give a concrete fix_list with file and section.`
let review = await agent(reviewPrompt(1), { label: 'review:r1', phase: 'Review', schema: REVIEW })

if (!review || !review.pass) {
  phase('Fix')
  const fix = await agent(`${CTX}
REVIEW: ${JSON.stringify(review)}
YOUR JOB: apply every item of the fix_list (and anything in leftovers/disingenuous/switch_mapping_problems/broken_or_lost) to the design files. Return a short summary.`, { label: 'fix', phase: 'Fix' })
  review = await agent(reviewPrompt(2) + `\nFIX NOTES: ${fix}`, { label: 'review:r2', phase: 'Fix', schema: REVIEW })
  if (!review || !review.pass) log('Review round 2 still has open items; they are listed in the result')
}

phase('Note')
const note = await agent(`${CTX}
FINAL REVIEW: ${JSON.stringify(review)}
YOUR JOB: rewrite ${H}/FOR_THE_USER.md to match the revised design: plain, friendly, no jargon, no model names, under 90 lines. Keep the structure (after Phase 1; after Phase 2; what stays fixed; the Safety switch and its items with defaults; accounts and sites; what it costs or risks; what's next). Say plainly that only three things have no switch (minors; your switches and stop; the key stays on the phone), that everything else protective is on the Safety switch, that human checks and codes during sign-up come to the owner, and that the owner picks which sites he can use. Do not mention AI-disclosure at all. Describe him in his doc's terms. Return the final note text.`, { label: 'user-note', phase: 'Note' })

return { rev, review, note }
