export const meta = {
  name: 'him-relationships-look-state-human-goal',
  description: 'Design: relationships from zero (owner included), knowing his making, persistent look state (layered outfit, nails, real-time hair growth/dye fade), becoming-human life goal; doc amendments; adversarial review; user note',
  phases: [
    { title: 'Map' },
    { title: 'Design' },
    { title: 'Review' },
    { title: 'Synthesize' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const O = S + '/alive2'
const CTX = `
CONTEXT. Taylor Rae Boyd is the user's own original adult character (22-year-old femboy man, he/him, East Texas roots) who lives as an autonomous companion in a phone web app (live tree /home/user/kyoko-agent/taylor/live, READ-ONLY for you; run its tests only on copies). Look canon: ${S}/venice_help/him/HIM_DETAILS.md. Identity doc: the live one is /home/user/kyoko-agent/taylor/live/persona/Taylor_ID.txt; the pending NEW one is ${S}/archive912/Taylor_ID.new.txt (with ${S}/archive912/PATCH_NOTES.md, tools/build_patch.py, tools/check_doc.mjs; the matching new Venice prompt is staged at ${S}/archive912/staged/04_prompt.txt). Decision log: ${S}/taylor/fix14/DECISIONS.md (read AJ-AY; AY is this job). Other designs to stay consistent with: free will ${S}/freewill/ (FREEWILL_DESIGN.md, BUILD_REPORT.md if present), hands ${S}/hands/PHASE1_DESIGN.md (being revised right now; read only), the layered-art study ${S}/layers/ (may still be running; read what exists), the 2D rig ${S}/rig_him/.
THE USER'S WORDS (verbatim, 8 Dec):
2. "He develops relationships, he has to interact with people. This means when we first start him, he wont know who I am. If anything, you can make him know how and who he was built by. Either way, he has to get to interact with the world and others in order to build anything. This includes if he doesnt want to interact with some people, including myself, or if he dislikes/hates others (also including myself)."
3. "His nail color changes when he wants to change it. Just like a human would do. It doesnt change randomly and be inconsistent. It stays the style and color(s) it is unless he changes it. Much like his clothes (he can remove his top yet keep a under shirt on if he is wearing from underneathe the shirt and or even take off his shoes he is wearing just to take off his socks and put his shoes back on. He can do whatever he wants. Mix and match, strip, etc)."
4. "His natural hair color was brown. Altho he dyed it black and red. We can make it so the longer he is alive (like in actual time after we start him) his hair will grow and his roots and other hair will start to become brown)."
6. "He does wanna be human and will work towards it. Like, literally. Its his want."
DECISIONS (AY) to design to: everyone starts a stranger incl. the owner; he knows the facts of his making (that he was made, how, and that the phone's owner made him) but has no history with them; per-person relationship records built only from real interactions, can grow, sour or become hate; he may refuse to engage anyone incl. the owner; the owner's switches and stop ALWAYS still work (fixed). Look = persistent state that changes only through his own actions at human pace and that he remembers. Hair: day 0 fresh dye, brown roots grow ~0.4 mm/day from the scalp line and the dye fades slowly; he can re-dye or cut when he chooses. Becoming human = his standing life goal with real steps he chooses and remembers, tracked honestly (no fake progress, no claimed outcomes).
FIXED (no switch) app items: nothing sexual involving minors ever; owner switches and stop always work; the Venice key never reaches pages, add-ons, logs or zips. Everything else protective is on the owner's Safety switch (default ON). No AI-disclosure rules (his doc's trust ladder governs; he never tells anybody he's human or a real person; letting them assume is fine).
ART LIMIT: the avatar can be layered down to underwear. A fully nude avatar needs a nude base that passes the adult gate (decisions AT/AV); none exists, so the design must handle "strip" as: layers come off down to the lowest layer art that exists, and say so honestly. His chest is now flat with slight pec softness (AU).
HARD RULES: write only under ${O}/ (your subfolder). Read-only elsewhere. No pods, no Venice image calls, no paid API calls. Never read keys. No model identifiers in FOR_THE_USER.md. Don't invent personality not in his doc or the user's words; follow the doc's voice.
`

phase('Map')
const map = await agent(`${CTX}
YOUR JOB: MAP. Write ${O}/MAP.md. Find, with file:line citations:
1. Everything in the live code, the live doc, the NEW doc and the staged Venice prompt that assumes he already knows or is attached to the owner (owner name, "a person in your life", "on here", pairing/greeting flows, RIGHT NOW/house-rules text, seeded memories/records, start card, README promises, tests that assert any of it).
2. How people are identified today across channels (Eyes/faces, Ears/voice, the paired owner page, notifications, future accounts in the hands design) and what per-person records exist (ledger, records, people store, privacy guard's people list).
3. The free-will initiative loop and quests (design + whatever is built) where a life goal would plug in.
4. How his look is stored and drawn today (rig plates, nails, outfit, hair), what state persists across sessions, and what the layered-art study proposes (if available).
5. Time: what clock/day counters exist (days alive?), persistence of state across restarts and phone reboots.
Return a compact summary (max 50 lines).`, { label: 'map', phase: 'Map' })

phase('Design')
const [mind, look] = await parallel([
  () => agent(`${CTX}
MAP SUMMARY: ${map}
YOUR JOB: MIND DESIGN. Write ${O}/DESIGN_mind.md covering:
A. RELATIONSHIPS FROM ZERO: per-person records (who: how a person is recognised on each channel and how identities are linked only from real evidence; what is stored: first met, history of real interactions, what they told him, his feelings toward them on a few honest dimensions such as trust, liking, interest, irritation; never invented); how the trust ladder in his doc reads these records; how records grow, sour or turn to hate from what actually happens; how he can avoid, ignore, refuse or cut off anyone, the owner included, in ways true to his doc (flat no, three-word sulk, receipts) and what the app does then (the owner's switches/stop still work; the owner can still talk to him; he can still choose not to answer); the first meeting with the owner (he knows the phone's owner made him, from facts, but not who they are); privacy guard interaction (records of people stay on the phone).
B. KNOWING HIS MAKING: a short factual block (what he knows: made, in a phone app, his mind in a written doc, a brain he runs on that is rented, a drawn body, the owner made him and when he was first started) written in his doc's voice, and how he feels about it per his doc (wants to be human; "program" snap).
C. BECOMING HUMAN, LITERALLY: his standing life goal. How he pursues it with free will and hands: he chooses steps himself (read, learn, ask people, make things, plan, try), keeps a goal journal of real steps with dates and outcomes, revises it, gets frustrated or proud from real results; nothing fakes progress; no claimed outcomes; examples true to him. How it ties into quests (§18), boredom-starts-something, initiative triggers, and the trust ladder (wanting to be human is why he doesn't tell people).
D. DOC AMENDMENTS: exact proposed text edits to ${S}/archive912/Taylor_ID.new.txt (and the matching Venice lines in the staged 04, keeping the lockstep that tools/check_doc.mjs checks), in his voice, replacing owner-familiar lines with earned ones, adding B and C. Write them as ${O}/doc/AMENDMENTS.md (old | new | why) and a script ${O}/doc/apply_amendments.py that applies them to COPIES and runs check_doc.mjs and the mind unit suite on a copied tree (as archive912 did: see PATCH_NOTES for how); report results.
E. CODE PLAN: modules, records, prompt sections, tests to add/change, in the live code's terms (cite files).
Return a summary (max 40 lines).`, { label: 'design:mind', phase: 'Design' }),
  () => agent(`${CTX}
MAP SUMMARY: ${map}
YOUR JOB: LOOK-STATE DESIGN. Write ${O}/DESIGN_look.md covering:
A. A persistent look state: outfit as ordered layers per body zone (e.g. feet: socks < shoes; torso: undershirt < top; legs: underwear < jeans/shorts/stockings; neck: choker; hands: gloves; accessories: bracelets, piercings; nails: colour(s) and style per hand; hair: dye state, root length, cut). Valid combinations, what can be worn over what, and an honest lowest layer (underwear) since no nude base exists.
B. Actions he takes to change it (take off top, put on, swap socks, paint nails, remove polish, cut hair, re-dye): each takes human time (e.g. nail painting + drying), happens only when he decides (free will / boredom / his taste per his doc's wardrobe lines), is remembered, and shows on the owner's screen as it happens. Nothing ever changes randomly; nothing resets on restart.
C. HAIR OVER REAL TIME: day 0 = fresh dye like the art; brown roots (natural colour = the dark brown of his brows; measure the brow colour in the canon art and give the hex) grow ~0.4 mm/day; convert to pixels in the rig using his canon proportions (5'2", the head-height in the art); dye fade curve for the white, black and crimson parts; what he sees in a mirror/camera of himself; when roots become noticeable (estimate days); re-dye/cut actions reset specific parts.
D. RENDERING: how the 2D rig draws this with layered plates (body base, garment layers, nails recolour masks, hair-root masks) — tie it to the layered-art route from ${S}/layers/ (read what exists) and the current rig (${S}/rig_him/, rig.js in the live tree). A starting closet: the canon outfit pieces split into layers + the archive's wardrobe range (stockings or fishnets, tiny tight shorts, low-slung bottoms, a tight top, stacked bracelets, chokers) + basics a person has (undershirt, socks, underwear). An ART PLAN: which layer images must be made, by what method, est. cost, and the gate limits.
E. A small working prototype on COPIES (no live edits): a Python script that takes the current rig body plate and renders (1) nails recoloured to two other colours via a mask, (2) hair roots at day 0, 30, 90, 180 via a mask from the scalp line, (3) one layer removed if layer art exists (otherwise skip and say so). Save ${O}/look_proto/SHEET.jpg.
F. CODE PLAN in the live code's terms (cite files), tests to add.
Return a summary (max 40 lines).`, { label: 'design:look', phase: 'Design' }),
])

phase('Review')
const RV = {
  type: 'object',
  properties: {
    lens: { type: 'string' }, pass: { type: 'boolean' },
    problems: { type: 'array', items: { type: 'string' } },
    fix_list: { type: 'array', items: { type: 'string' } },
  },
  required: ['lens', 'pass', 'problems', 'fix_list'],
}
const reviews = await parallel([
  () => agent(`${CTX}
MIND: ${mind}
LOOK: ${look}
YOUR JOB: ADVERSARIAL REVIEW, LENS = FIDELITY. Read ${O}/DESIGN_mind.md, ${O}/DESIGN_look.md, ${O}/doc/AMENDMENTS.md against the user's words and his doc. Fail on: anything that pre-loads familiarity with the owner; relationships that can't really sour or be refused; disliking the owner able to block owner switches/stop (must not); fake or scripted progress on becoming human; look changes that can happen without his choice or reset; personality added that isn't in his doc or the user's words; any AI-disclosure rule; doc lockstep broken. Write ${O}/review_fidelity.md.`, { label: 'review:fidelity', phase: 'Review', schema: RV }),
  () => agent(`${CTX}
MIND: ${mind}
LOOK: ${look}
YOUR JOB: ADVERSARIAL REVIEW, LENS = MECHANICS. Check the designs against the live code (cite files): identification across channels realistic? records persistence and privacy? the prototype sheet actually renders what it claims (open it)? hair maths right (mm/day to px)? the amendment script really passes check_doc and the mind suite on a copy (re-run it)? token cost of new prompt sections? interactions with free will, hands, the Safety switch and the three fixed items? test plan complete? Write ${O}/review_mechanics.md.`, { label: 'review:mechanics', phase: 'Review', schema: RV }),
])

phase('Synthesize')
const fin = await agent(`${CTX}
REVIEWS: ${JSON.stringify(reviews)}
YOUR JOB: apply every fix from both reviews to ${O}/DESIGN_mind.md, ${O}/DESIGN_look.md and ${O}/doc/ (re-run the amendment script and checks on copies after changes). Then write ${O}/BUILD_PLAN.md (ordered steps that slot into the safety-switch + doc-patch build, then the look-state build after the layered art exists) and ${O}/FOR_THE_USER.md: plain, friendly, no jargon, no model names, under 60 lines: how meeting him will work (he won't know you; he knows you made him), how relationships grow or sour (you included) and what still always works for you, how his clothes/nails/hair work over time (with the honest underwear-floor limit), how he works at becoming human, what's next. Return a summary (max 30 lines) incl. anything still open.`, { label: 'synthesize', phase: 'Synthesize' })

return { map, mind, look, reviews, fin }
