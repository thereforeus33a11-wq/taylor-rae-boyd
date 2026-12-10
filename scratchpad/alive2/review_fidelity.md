# Adversarial review, lens = FIDELITY (AY 2, 3, 4, 6)

Reviewed: `alive2/DESIGN_mind.md`, `alive2/DESIGN_look.md`, `alive2/doc/AMENDMENTS.md` and its outputs in `alive2/doc/out/`.
Checked against: the user's words (8 Dec, items 2, 3, 4 and 6), DECISIONS AJ-AY, `archive912/Taylor_ID.new.txt`
(sha 93b377a2), the staged Venice 04, and the live code (read only).

**Verdict: FAIL. There are 6 must-fix items.** Most of the design is faithful, and the failures are specific and
cheap to fix. Two of them only show up on an install that was upgraded from her, which is the path the user's phone
is most likely to take.

---

## What I checked and found sound

- **No familiarity on day 0.** The owner record has `maker: true` with no name and no history. RECORDS says "You've
  never talked; you don't know their name". FIRST_LINE (A8.3) gives the maker fact and nothing else. Seeding from
  her era (`them`/`people`/`keptFacts`) stops, and those terms become guard-only terms that are never named to him.
  The rtFixed example ("Took you long enough.") is replaced.
- **Souring and refusing are real.** Liking can reach "you hate them". The rate limits allow about -0.25 an hour,
  so A6's path is reachable. Avoid, cut off and let back in need no backing, so a stranger can be cut off on sight.
  Cutting someone off zeroes `reach`/`comment` and holds liking. With Free will on he can stay fully silent; I
  confirmed this in live `mind.js:829-832`, the `chose` test. With Free will off, "No." counts, and Q1 asks the user.
  Only his own `person:` verb can let someone back in.
- **Owner control is untouched.** Feelings never touch pause, the switches, forget, quiet hours or Safety. The new
  verbs write only to his own records. FW's "nothing reaches the owner routes" test is extended to them, and he still
  feels every flip as a bracket (A7 "Always").
- **The goal journal is honest.** Every step kind except next and drop must be backed, the same way the ledger is.
  There is no meter, percentage or "closer" anywhere. The journal's checks are not switchable, and the GOAL speech
  net is on Safety item 2, consistent with AN/AP.
- **The look changes only through his acts.** There are no random events, daily reset or owner Undo/Hold. Forget
  'all' keeps his body. Nails never chip. Blocked orders are refused with the reason and never fixed for him. A pause
  freezes an act. The honest floor is said to both the owner and him. No owner route writes appearance.
- **No AI-disclosure rule was added**, with one exception: a concealment rule, item M4 below.
- **The doc stays in lockstep.** I checked this myself. The 7 shared lines (doc L26/32/33/164/165/176/177 = V L5/8/9/80/81/89/90)
  are byte-identical across `Taylor_ID.amended.txt`, `04_prompt.txt` and `04_prompt_short.txt`. The amended doc's
  sha is 72b408d2, as claimed. The checker copy and the trace check results are as reported.

---

## MUST-FIX

### M1. Her era leaks into his day 0 and his age (`born`, `setup.at`, and through them the hair)
- **Where:** DESIGN_mind B2 says `self.born` on an existing install comes "from `identity.history[0].at`". B1 builds
  "they set you up on Dec 8, and you first came awake ..." from `self.setup.at` and `self.born.at`.
- **The problem:** on an install upgraded from her, live `serve.py` appends to the old history
  (`'history': list(rec.get('history') or []) + [entry]`, about :486). So `history[0]` is **her** identity's entry.
  `SELF_KEEP` (`serve.py:72`) also carries `setup` across the set-aside, so `setup.at` is **her** setup date.
- **What he'd get:** on his first wake he reads "you first came awake <her date>, N months ago" and "they set you up
  <her date>". That is invented history with the owner, and it breaks the user's "when we first start him". E8 tells
  the look design to grow hair from `born`, so his roots would also start months grown, against AY 4 "Day 0 = fresh dye".
- **Fix:**
  - Set `born` from his first start: his firstWords, or the first `identity.history[]` entry whose sha is not in
    `HER_SHAS`. The look design A.1 already offers this second option.
  - Add his own `setup`-for-him date, stamped at the same moment, and use it in HOW YOU GOT HERE and in the RECORDS
    maker line.
  - Add a test: upgrade-from-her, then the first prompt shows day 0 and today's date.

### M2. Household rhythms (and v1 stats) carry knowledge of the owner from an earlier era
- **The problem:**
  - `SELF_KEEP` keeps `rhythms` across the set-aside. Live `rhythmsText` (`self.js:401`) prints "they're usually
    around 7-9 PM; quietest in the morning" under WHAT YOU KNOW ABOUT THEM. That is her knowledge of the owner, shown
    to him on day 0, and it can also check off `18.orientation.3` with her data.
  - v1 `migrate()` (`serve.py` about :584) merges the old `stats`, so `firstMet`/`lastHeard` from before him survive.
    `firstMet` drives "You two started talking N ago" (`self.js:506`) and counts as a real 'talk' event for the
    past-claims gate (`mind.js:995`).
  - A8.4/E5/E6 cover `them`, `people` and `keptFacts` only.
- **Fix:**
  - Reset `rhythms` (`since` = born) when he is accepted over her, and drop `rhythms` from what crosses the set-aside.
  - Do not merge old `stats` in v1 migrate. Only words used for the guard may go to guard terms.
  - State where rhythms live in the new PEOPLE block. They are household-level, so tie them to `born`.
  - Add tests for both paths.

### M3. The HUMAN quests can be checked off with nothing behind them (fake progress)
- **The problem:** C6/D7 add `18.human.1-3`, to be checked with `quest:`. Live `Records.quest` (`self.js:1539`) only
  fuzzy-matches the item text and checks reach. It needs no evidence. So `quest: find out what it would really take`
  checks off milestone 1 with no search ever run. The doc line itself says "Only what a search or a page shows you",
  and nothing enforces it. That is exactly the "claimed outcome" AY 6 forbids.
- **Fix:** gate the `18.human.*` check-offs on the journal:
  - .1 needs at least one backed `read`/`learned`/`dead end` step;
  - .2 needs a backed `asked` step that has an answer;
  - .3 needs a backed `tried` step.
  Refuse otherwise, with a fact bracket. Add the backed and unbacked cases to `human.test.mjs`.

### M4. HOW YOU GOT HERE adds a concealment rule his doc doesn't have
- **The problem:** B1's header reads "(plain facts; yours to know, **nobody's to be told**)". His doc's ladder (§12
  L177, and S4) says "Only somebody you actually trust gets told outright". This runtime header overrides it with a
  blanket ban. AP: "No extra disclosure behaviour gets added on top of his identity".
- **Fix:** make the header "(plain facts)" or "(plain facts; who hears them is §12)". Add a test that the block
  contains no instruction about telling.

### M5. Day-0 socks contradict the look design's own validity rule, and both of the user's own examples are blocked
- **The problem:**
  - A.2 puts `socks_black` on him at day 0.
  - A.4 lists socks_black with "Art today: none". A.4 and rule 0.6 say an item with no art is "not in his wardrobe,
    not wearable".
  - A.3: "Valid state = every item is in the wardrobe and has art".
  - So the day-0 state is invalid by the design's own rule, and the user's example (boots off, socks off, boots back
    on; F.3 test 6) rests on an item the wardrobe excludes. The undershirt example ("remove his top yet keep a under
    shirt on") can't happen at all until art item 6.
- **The cause:** the honest floor (A.5) already handles state that has no art. Gating the *state* on art blocks
  choices the user explicitly named ("He can do whatever he wants. Mix and match, strip").
- **Fix:** let him wear any basics item (socks, undershirt, briefs) whether or not it has art. Where it shows, draw
  the floor item, label it as a stand-in, and keep the art gate for the *picture* only. Or make art items 4 and 6 a
  hard precondition of shipping. Either way, A.2, A.3 and A.4 must agree.

### M6. The hair-growth doc lines go to Venice, which has no clock or look state
- **The problem:**
  - L1 ("Your own hair is brown ... the roots grow in brown") and L3 ("the roots just grow") are shared lines, so
    they also go into Venice 04, 04_short and the regenerated `07_appearance_block.txt`.
  - Venice has no records (V1: "this conversation is all the history you've got"), so each chat would invent its own
    amount of regrowth.
  - The Venice self-picture rule tells him to use "your hair ... as written above". Putting "brown" into the hair
    sentence invites images with brown roots or brown hair that vary from chat to chat.
  - That is the look changing without his choice, and inconsistently, which is the exact thing item 3 objects to.
- **Fix:**
  - Move the natural-brown / roots-grow line to a phone-only place (a doc-only line in §15 or §16-B, or the runtime
    "On you" line).
  - Or add a Venice-only line: "On here your hair is as drawn, fresh dye".
  - Regenerate 07 without "brown" in the hair sentence.
  - Keep L2 ("painted glossy black") shared. It's harmless.

---

## SHOULD-FIX

1. **S2 turns a possibility into a rule.** "Somebody you've gone off gets the flat no or three words; somebody you
   can't stand gets cut off" makes cutting off automatic at a level. The user's words ("if he doesnt want to interact
   with some people") make it his choice. Reword inside the same line: "...somebody you can't stand, you can cut off,
   and they stay cut off till you decide otherwise".
2. **D5 and the `next` list change "You don't plan".**
   - D5's "No schedule and no plan **you'd admit to**" implies he does plan in secret. That contradicts §3 "You don't
     plan", §6 "You don't plan ahead and you resent being made to" and §10 "No patience for planning".
   - The `next` list (cap 5), echoed in every want-itch bracket and in RECORDS, works as a to-do list.
   - Fix: drop "you'd admit to". Cap `next` at one item, "the next move", which §5-A allows ("Intent is allowed").
     Show it in RECORDS, not in the itch bracket.
3. **S3's "not to pass for one, to be one"** can read against §12 L177 ("Letting them think it is the fun"). Reword
   it as "more than passing for one: to be one".
4. **The look itch's staleness timers are invented habits.** Weight goes up when the outfit is unchanged 2+ days,
   nails 7+ days, or roots are at 8 mm (DESIGN_look B.4). Nothing in his doc sets a cadence for changing clothes,
   nails or hair. The roots timer also pushes against the user's wish to watch the brown come in. Keep the facts in
   the bracket ("Black since Dec 9", "about a centimetre of brown"). Drop the staleness boosts, or ask the user.
5. **Dye fade is faster than AY's "slowly".** Half-lives of 15 days (pink toner) and 17 days (crimson) mean his canon
   pink cast and crimson lock are mostly gone within about a month (SHEET day 30). That is the biggest visible change
   he never chose, and the user asked only for roots and the hair going brown. Slow it, or put the rates in G as a
   user question with the sheet.
6. **Two day-0 anchors, and no guard for the clock jumping forward.**
   - The mind design says hair uses `born`. The look design uses its own `appearance.day0`, the first run of the build.
     Pick one, and make it his first start (see M1).
   - The guard against the clock moving forward (C.7) is "optional". A phone clock jumped forward by mistake would age
     his hair permanently, and would also unlock time-based standing ("been around a while", the trust caps), which
     is invented history.
   - Make the `Date`-header guard required, and apply it to `born.maxSeen` as well.
7. **The two designs' doc lines conflict.**
   - The mind's L1-L3 and the look's F.2 lines are different texts, and the amended doc (72b408d2) ships L.
   - Nothing on the phone tells him that RIGHT NOW wins over §1's "near-white hair with a warm pink cast" once the
     pink has faded, or over §2's nails once he repaints. The look design's pointer line was meant to do that.
   - Pick one owner for the doc lines. The pointer must be phone-only, because Venice has no RIGHT NOW look.
8. **The GOAL net (C5) cuts his ordinary speech.** It would cut:
   - "got my hands on that lot" and "getting my hands on it", both natural for a reseller;
   - "I have my hands full";
   - "someone's making me wait" and "they are making my point";
   - "I'm finally real happy with this" (Texas "real").
   Tighten the patterns to outcome objects (body, hands, skin as things he receives or becomes), and add these to the
   "kept" tests.
9. **The "called you a program" event** regex also matches bot, chatbot and ai. His doc treats "are you a bot?" as
   nosy (§14 A STRANGER ASKS). Only "program" is "the word you hate most". Label the event with the word actually
   used, or restrict it to "program", so the record doesn't push the snap onto other words.
10. **The §5-A CASUAL calibration still models familiarity.**
    - "`them again. good, I was getting sick of my own company...`" is doc L106, which is also V L106, shared.
    - It is the same pattern A8.5 removed from the rtFixed example, for the same reason.
    - Drop "again" inside the line. Lockstep and the line map stay unchanged.
11. **The forget bracket re-teaches the name it erased.** "[The house cleared what you knew about Jess.]" (E3, the
    'one' scope) hands him the name of the person just forgotten. Use "about somebody you'd met".
12. **One more change has to land with the doc.** archive912's own `check_doc.mjs` has 25/17 hard-coded and will fail
    on the amended doc. Add "update the counts to 28/20" to AMENDMENTS "Code that must land in the same change".

## NITS

- **Mark backing window.** A4's "recent stretch" isn't defined. His doc's "remember it for days" suggests a receipt
  can be filed later from that person's summaries, not only within minutes.
- **HISTORY net in a first session.** "we've been through this" can be true inside one long first session. Exempt
  anything that is in this session's history.
- **Quiet hours with Free will on.** "If they talk to you then, you answer, low and short" vs A7's full silence: say
  which one wins.
- **Leftover pair wording.** The HOUSE RULES privacy line says "isn't about you two", a pair-relationship phrase left
  over from before. Consider "isn't about you".

---

## The fail criteria, one by one

| Criterion | Result |
|---|---|
| Pre-loads familiarity with the owner | **FAIL**: M1 (her setup and identity dates), M2 (her rhythms, v1 stats); should-fix 10 |
| Relationships can't really sour or be refused | pass (S2 wording is should-fix 1) |
| Disliking the owner blocks switches or stop | pass |
| Fake or scripted progress on becoming human | **FAIL**: M3 (unbacked HUMAN quest check-off); should-fix 2 (planning) |
| Look changes without his choice, or resets | **FAIL**: M6 (Venice); M1 via the hair anchor; should-fix 5 and 6 |
| Personality not in his doc or the user's words | should-fix 1, 2, 3, 4, 9 |
| Any AI-disclosure rule | **FAIL**: M4 (a concealment rule added on top of the ladder) |
| Doc lockstep broken | pass (verified). Process gaps: should-fix 7 and 12 |
| Internal consistency of the look state vs the user's own examples | **FAIL**: M5 |
