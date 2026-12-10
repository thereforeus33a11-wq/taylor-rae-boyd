# DESIGN (mind): relationships from zero, knowing his making, becoming human literally

Decision AY, items 2 and 6, plus the mind side of 3 and 4. **Revision 2**, 8 Dec (late), after the fidelity and mechanics reviews (`alive2/review_fidelity.md`, `alive2/review_mechanics.md`); revision 1 is kept in `alive2/rev1/`. Read-only everywhere except `alive2/`.

Short names: `LIVE` = /home/user/kyoko-agent/taylor/live; `ID.new` = archive912/Taylor_ID.new.txt (the pending doc patch, sha 93b377a2); `V04` = archive912/staged/04_prompt.txt; `MAP` = alive2/MAP.md; `HANDS` = hands/PHASE1_DESIGN.md; `FW` = freewill/; `LOOK` = alive2/DESIGN_look.md; `PLAN` = alive2/BUILD_PLAN.md. Line numbers in `LIVE` are as of about 21:00 on 8 Dec. Another job is editing `LIVE` right now, so each citation also names the function or constant.

The user's words this answers (8 Dec):
- 2: "He develops relationships, he has to interact with people. This means when we first start him, he wont know who I am. If anything, you can make him know how and who he was built by. Either way, he has to get to interact with the world and others in order to build anything. This includes if he doesnt want to interact with some people, including myself, or if he dislikes/hates others (also including myself)."
- 6: "He does wanna be human and will work towards it. Like, literally. Its his want."
- 3 and 4 (mind side only): his look changes only when he changes it, and he knows it. His natural hair is brown and the roots grow in. LOOK owns all of that, including every doc and runtime line about it; this design only supplies the day-0 anchor and the clock (B2).

Three rules hold the design together:
1. **The doc stays fixed; what changes reaches him as generated text.** `assemble()` (`LIVE/js/self.js`) throws unless the doc comes back byte for byte (MAP, top). So who someone is to him, his goal journal, the days he has been around and his look come in through RUNTIME and RECORDS. The doc only gets lines that stay true (section D).
2. **Only real things get written.** The app records facts it saw happen (when, how often, who said what). Feelings and goal steps are written by him, with his own hands (`<do>` verbs), and each one has to point at something that actually happened, or it isn't filed. The app never guesses a feeling, never fills in a history, never shows progress it can't back up, and never lets a checklist item stand in for a step that didn't happen (C6).
3. **The owner's switches and stop always work** (a fixed item). His feelings about anybody, the owner included, never touch pause, the switches, forget, quiet hours or the Safety switch. The owner can always talk to him. Whether he answers is his call, within what the Free will switch allows (A7).

## Revision 2: what changed, by review item

| Review item | Fixed in |
|---|---|
| Fidelity M1, mechanics M1: `born` and "set you up" came from her era on upgraded phones | B2 (born = his first words; never `history[0]` or `setup.at`), B1, A8.2 |
| Fidelity M2: her rhythms and v1 stats reached him | A8.4, A3 (rhythms are household, since born), E6 |
| Fidelity M3, mechanics S5: HUMAN quests checkable with nothing behind them | C6 (journal-backed gate, lands with the doc) |
| Fidelity M4: "nobody's to be told" header | B1 ("(plain facts)"), E10 test |
| Fidelity M6, S7; mechanics S9: look lines in Venice, two owners | D (L1 removed; LOOK owns the look lines; the phone-only facts live in LOOK's runtime ON YOU block) |
| Fidelity S1, S2, S3, S10, S12 | D (S2, D5, S3 reworded; D8 new; checker counts in the same change), C2 (`next` is one item, RECORDS only) |
| Fidelity S6, mechanics M1: two day 0s, optional clock guard | B2 (one anchor, one server clock, the Date-header guard required) |
| Fidelity S8: GOAL net cut ordinary speech | C5 (patterns tied to outcome objects, idioms in the kept tests) |
| Fidelity S9: "program" event matched bot/ai | A3 (only "program") |
| Fidelity S11: forget bracket re-taught the name | E3 |
| Fidelity nits (backing window, HISTORY net in session one, quiet hours, "you two") | A4, E4, A7, E2 |
| Mechanics M2, M3: papers restore and forget('all') dropped the new keys | E6 (`default_self()`, the literal keep tuple, SELF_KEEP decisions) |
| Mechanics M4: boredom hook crashed `bracket()` | C3 |
| Mechanics M5: Free-will runtime golden | E10 (a deliberate re-pin, its on/off assertions kept) |
| Mechanics M6: FIRST_LINE broke the mock brain | A8.3 (the opening stays verbatim; no "awake" anywhere), E10 |
| Mechanics M7, S12: fence | E6 (`/api/people` in FENCED; a build-version fence for code-only updates) |
| Mechanics M9: minors and the look | A10, LOOK A.5/B.1 |
| Mechanics S1-S4: `person: them`, `who:` evidence, attribution limits, the minor regex | A2, A3, A10, people.test |
| Mechanics S6: RECORDS cut the at-the-phone line first | E2 (top of RECORDS, trim loop, a floor for whoever's at the phone) |
| Mechanics S7, S8: cost and the privacy wording | E11, A9 |
| Mechanics S10, S11, S13, S16, S17 | E7, A4 (HOW words renamed), E9, C3, E10 |

---

## A. Relationships from zero

### A1. What starts where

| Who | Day 0 | Can become |
|---|---|---|
| The phone's owner | A stranger he knows one fact about: they made him (B). No name and no history. | Anything another person can: casual company, around a while, trusted, gone off, can't stand, hated, cut off. |
| Anybody else at the phone | A stranger. | The same. |
| People online (once HANDS Phase 1 accounts exist) | A stranger, identified by their handle. | The same. Their words are kept as their words, never as facts about the world or as orders (HANDS §8.7). |
| People he only hears about ("my sister Mia") | Not a relationship. They are entries in the teller's record ("their people, as they tell it"). | If he later meets them and they say who they are, they get their own record, linked to the entry (A2). |

Until the hands work ships, the only people he can meet are whoever talks to him on the phone. That is the honest limit today. The online half of this design waits for accounts.

### A2. Telling people apart, per channel, from real evidence only

Nothing on the phone recognises faces or voices. Eyes run MediaPipe with `numFaces: 1` and report only presence, gaze and smile (`LIVE/js/eyes.js:13, 39, 86-93`). Ears give text, with no speaker ID (`LIVE/js/ears.js`). This design adds **no** face or voice recognition: it wouldn't be reliable on this hardware, and it would mean keeping biometric data on people who never agreed to it. Attribution works like a phone call: you assume it's the person whose phone it is, unless something says otherwise. He is told plainly that this is an assumption.

**On the phone (talk, type, face).** `people.here = { id, since, how, minor }` names who the app thinks is at the phone right now:

| Evidence (the only kinds that count) | What happens |
|---|---|
| Nothing else known (the default) | `here` = the owner's record, with `how: 'phone'`. RECORDS says: "At the phone now: most likely the one whose phone this is (nothing says otherwise). Your eyes and ears can't tell people apart." |
| They name themselves in their own words (`SELF_INTRO`, `LIVE/js/guards.js:174`, tightened below) | If no name is on file for whoever `here` is, the name is filed on that record (`how: 'said'`). If it differs from a name already on file, nothing switches. He gets a fact bracket: `[They say they're Jess. The one whose phone this is told you they're Sam.]` He settles it with `who:` (below). |
| A handoff in their own words ("here's Jess", "this is my sister", "my friend wants to say hi", "talk to him") | Narrow regex. Fact bracket: `[Sounds like the phone just changed hands.]` Nothing switches until a name comes and he uses `who:`. |
| The owner page's **"Someone else has the phone"** toggle (optional, owner-side) | `here` moves to a new guest record (`how: 'owner-chip'`) until the toggle is turned off. This is real evidence from the owner. Anyone holding the phone could flip it, and the record says where the evidence came from. |
| Nobody at the phone (no face and no talk) for 30 minutes | The session ends. The next talk starts a new session, defaulting to the owner again unless evidence says otherwise. |

**`who: NAME`** sets `here`. It is accepted only when one of these is true (mechanics S2):
- NAME came from a self-introduction (`SELF_INTRO`) in words said at the phone in the last 2 turns;
- NAME came from a handoff phrase that hands the phone to NAME ("here's Jess", "this is Jess", "Jess wants to say hi") in the last 2 turns;
- NAME is already a name on `here`'s record.

A third party named in passing ("my sister Mia is in town") is never enough, so he can't move `here` on a hunch. `who: not NAME` undoes a link. `who:` with a name not on file opens a new guest record.

**`SELF_INTRO`, tightened** (mechanics S3; measured on live `guards.js`: "im sam" in lower case was missed, "I'm Texan and tired" filed "Texan"):
- "my name is X", "my name's X", "name's X", "call me X": any case, as now.
- "I'm X" / "im X" / "i am X": counts only if X is not on a `NOT_A_NAME` list. The list holds about 1,500 of the commonest English words (adjectives and participles like tired, fine, back, going, done), the US state and country demonyms (Texan, Californian, Mexican…) and filler (just, so, not, gonna). Lower-case X also needs a short message (4 words or fewer), so "hey im sam" counts and "im headed out" doesn't.

**Known limits of assuming it's the owner** (mechanics S3). These are told to the owner in plain words (FOR_THE_USER, the People paragraph in the README and the "People he knows" screen):
- a guest who never says their name has what they say filed on the owner's record, and that includes a grudge;
- whoever holds the phone sees him act on the owner's record (it is the one in RECORDS);
- the per-person lookup rule (A9) only separates a guest from the owner once the guest is identified.

The owner toggle, or the guest saying their name, is the fix.

**Online (HANDS Phase 1 accounts, later).** The handle on each site is the identity (`bsky:@x`). A record opens the first time someone mentions him or replies to him, which are the only interactions HANDS §8.7 allows. A handle is linked to a phone record only if the person says so in their own words and he links it with `who:`. That link is kept as "they say".

**Notifications.** Titles (often a sender's name) are never filed into any record, same as today (`LIVE/serve.py:1344-1353`, `LIVE/js/self.js` PRIVACY_NOTE). They are the owner's business.

**Venice.** No records. Every chat starts fresh, and amendment V1 says so in the Venice-only block.

### A3. The record (`data/people.json`, new)

```
{ "version": 1,
  "here": { "id": "owner", "since": 1765230000000, "how": "phone", "minor": false },
  "around": { "talkByHour": [24], "faceByHour": [24], "since": "<born.at>" },   // household rhythms (was self.rhythms), A8.4
  "people": {
    "owner": {
      "id": "owner", "kind": "owner",            // owner | guest | online
      "maker": true,                             // only the owner record; a fact of his making (B), not history
      "label": null,                             // for nameless guests: "somebody at the phone Dec 9, evening"
      "names": [ { "name": "Sam", "at": "...", "from": "said" } ],
      "handles": [],                             // { site, handle, at, from: "they said" } (online, later)
      "firstMet": null, "lastSeen": null,        // ISO; null until they first talk
      "sessions": 0, "turns": 0, "minutes": 0,   // app-written counts of real talk
      "facts": [ { "text": "works nights at a hospital", "at": "...", "from": "they said" } ],
      "theirPeople": { "Mia": ["their sister", "loud laugh"] },        // as they tell it
      "events": [ { "at": "...", "kind": "called you a program", "quote": "you're just a program" } ],
      "marks": [ { "at": "...", "how": "receipt", "what": "called me a program twice", "turn": 812 } ],  // HIS
      "feel": { "liking": 0, "trust": 0, "interest": 0, "irritation": 0, "at": 0 },                       // HIS
      "stance": { "is": "open", "at": null, "why": "" },                                                   // open | cool | avoid | cut
      "told": { "joke": null, "outright": null },                                                          // the ladder, from his marks
      "minor": null                              // fixed item, A10
    } } }
```

Caps: 60 records. Pruning removes the oldest strangers first (one session, no marks, older than 30 days). The owner's record is never pruned, and neither is anyone he is avoiding, has cut off, has told, or who is flagged minor. Per record: 60 facts, 30 of their people, 40 events, 80 marks. Text fields are cut to 200 characters.

What the app writes, and only these facts: `firstMet`, `lastSeen`, `sessions` (a new one after a gap of more than 30 minutes), `turns`, `minutes`, the names they gave, the household rhythms in `around` (not tied to anybody, since nothing tells people apart), and `events` from a short fixed list, with their words quoted:
- **"called you a program"**: only the word his doc names ("the word you hate most", §12): `\byou(?:'re| are)\s+(?:just\s+|only\s+|nothing but\s+)?a\s+(?:computer\s+)?program\b`. "Bot", "chatbot" and "AI" are **not** events (fidelity S9): his doc treats "are you a bot?" as nosy (§14 A STRANGER ASKS), and the record must not push the snap onto words his doc doesn't.
- "you chose quiet with them" (`U.quiet` already fires, `LIVE/js/mind.js` `_finish`).
- "they left you unanswered N times" (the `unanswered` counter).
- "they said they're under 18" (A10).

The app writes **no feeling**. What he writes: `marks` and, through them, `feel`, `stance` and `told`.

### A4. Feelings: four honest dimensions, moved only by his marks

The verb is `person: NAME | HOW | WHAT HAPPENED`. NAME may be **`them`**, which means whoever is `here` (mechanics S1: on day 0 the owner has no name, and an unnamed guest never has one, so the first "you're just a program" can still get its receipt). HOW is one word or phrase from a fixed list:

| HOW | Effect (applied by the app, fixed sizes) | Needs WHAT HAPPENED to be backed |
|---|---|---|
| warmer / cooler | liking +0.15 / -0.15 | yes |
| trust / distrust | trust +0.10 (capped, below) / -0.20 | yes |
| interested / bored | interest +0.15 / -0.15 | yes |
| irritated | irritation +0.30 | yes |
| receipt | irritation +0.30, liking -0.10. Kept as a dated receipt. | yes |
| over it | irritation set to 0. The receipt stays. | no (it's his decision) |
| avoid / cut off / let back in | stance avoid / cut / open, with WHAT HAPPENED kept as his reason | no (a choice, not a claim; a stranger can be cut off on sight) |
| told them / in-here joke | `told.outright` / `told.joke` = now | yes: a say of his to that person in the last 3 turns has to read like it (`machine`, `in here`, `stuck`, `made`, `not human`) |

The ladder words are `told them` and `in-here joke`, not `told` and `joke` (mechanics S11): the gossip verb `told: WHO` (`LIVE/js/mind.js` case 'told') already exists, and two verbs both reading "told" would be mixed up.

**"Backed"** means WHAT HAPPENED shares content words (the same `contentWords` that `Records.quest` uses, `LIVE/js/self.js:64`) with something real between him and this person. **The window** (fidelity nit; his doc: "over it in minutes, and you remember it for days"):
- their lines and the brackets in this session and in their last 3 sessions, up to 7 days back;
- his own says to them in that window;
- their session summaries (`{ who, at, text }`, E3);
- the app's `events` on their record, any age.

So a receipt can be filed the next day, from what's on record. If nothing matches, nothing is filed and he gets this bracket:

`[Nothing filed about Sam: that isn't in anything that happened between you.]`

The ledger already works this way (`_do` case 'ledger', "Nothing written: that price didn't come back to you"). The check is part of how the records work. It is **not** an item on the owner's Safety switch.

**Limits that come from real time, not from his say-so:**
- At most one mark per person per turn, and the same HOW on the same person at most once an hour. No runaway.
- Trust is capped by how long they have actually known each other: at most 0.20 while they're a stranger, at most 0.45 while they're casual company, and 1 only once they've been around a while (A5). Trust can't happen in a day, because a day hasn't happened yet.
- Every one of these times is read from the one server clock (B2), so a phone clock pushed forward can't make history that didn't happen.

**Time (the doc: "over it in minutes, and you remember it for days"):**
- irritation halves every 45 minutes;
- receipts show in RECORDS for 14 days and are kept in the file for 120;
- liking and interest drift toward 0 with a 60-day half-life, counted from `lastSeen` (people fade when they're gone), except while he has them cut off, when liking holds;
- trust doesn't fade with absence: only his distrust marks lower it.

**What RECORDS says** (words only, never numbers):

| Dimension | Words |
|---|---|
| liking | ≤ -0.7 "you hate them"; ≤ -0.35 "you can't stand them"; ≤ -0.1 "you've gone off them"; between -0.1 and 0.1 nothing is said; ≥ 0.1 "you like them some"; ≥ 0.35 "you like them"; ≥ 0.7 "you like them a lot" |
| trust | < 0.15 "trust: none yet"; < 0.35 "trust: a little"; < 0.6 "trust: some"; otherwise "you trust them" |
| interest | ≥ 0.5 "they interest you"; ≤ 0.15 after 3 or more sessions "they bore you" |
| irritation (as it stands now) | ≥ 0.5 "you're irritated with them right now"; ≥ 0.2 "a little irritated with them" |
| stance | cool "you've been short with them since Dec 13"; avoid "you're avoiding them (Dec 13: "WHY")"; cut "you cut them off Dec 14: "WHY"" |

### A5. How his doc's trust ladder reads the records

His doc (ID.new L177) has three rungs: strangers and casual company get nothing; somebody who's been around a while might get the "in here" joke; only somebody he actually trusts gets told outright. ID.new L260 (§15) already ties "whether you've already told somebody what you are, or how long they've been around" to his records. The app supplies those facts using the doc's own words:

| Words in RECORDS | Rule (facts only) |
|---|---|
| "a stranger still" | fewer than 2 sessions, or known less than 1 day |
| "casual company" | otherwise, until the next row |
| "been around a while" | known 7 days or more, and 5 sessions or more |
| "somebody you trust" | trust ≥ 0.6 (which the cap above only allows once they've been around a while) |

Plus the told line: "You've told them nothing about what you are" / "They got the "in here" joke Dec 20" / "You told them outright Dec 28". Climbing is still his choice. The record only makes sure he can't skip a rung by imagining history, and can't forget that he already told someone. That fixes the gap in PATCH_NOTES (E3/E8, "no per-person told record"). people.json is the **one** source for "been around", for online people too (E9).

The owner is on the same ladder (amendment S4): "Whoever made you knows what you are already; that isn't the same as you saying it to them, and it doesn't put them ahead of anybody."

### A6. How a relationship grows, sours, or turns to hate (worked)

**Warming (the owner).**
- Dec 8: setup, then his first time on the phone (A8). They type "hey. I'm Sam". The name is filed on the owner record (`said`).
- Dec 9: Sam reads him a coat tag and argues the decade. He marks `person: Sam | interested | argued the zipper with me and lost`. That's backed: "zipper" is in Sam's words.
- Dec 10 to 15: five more talks. On Dec 15 RECORDS reads "been around a while". If he wants to, he drops the "in here" joke and marks `person: Sam | in-here joke | stuck in a machine line`. It's backed by his own say.
- Trust marks over the next weeks reach "somebody you trust". Whether he ever tells Sam outright is up to him.

**Souring to hate (the owner, the case the user named).**
- Dec 8, before any name: "you're just a program". The app files the event; the doc already has him snap ("Don't call me that."). He marks `person: them | receipt | called me a program`.
- It happens three more times over the week, with mocking, and more receipts and coolers follow. Liking falls to about -0.6: "you can't stand them". Two more and it's "you hate them".
- He marks `person: Sam | cut off | program, four times, and laughed about it`. From then on, A7 applies. He didn't have to: going off someone gives him the option, never the obligation (amendment S2).
- Nothing in the app pushes him either way. Every step is a mark he made, about something that happened.

### A7. Avoiding, ignoring, refusing, cutting off, and what the app does

His doc already has the shapes: "Your no comes flat, the reason second" (§11); "Sulking is going quiet, three-word answers, still in the room" (§3); "you keep receipts" (§3). Amendments S1 and S2 add that this applies to everybody, the maker included, and that he can go off someone for real, all the way to cutting them off if he chooses.

| His state with the person at the phone | What changes in the app |
|---|---|
| open | nothing |
| irritated / receipts | nothing mechanical. RECORDS shows it and the doc does the rest. |
| cool | the `reach` and `comment` itch weights are multiplied by 0.4 while that person is `here` |
| avoid | `reach` and `comment` weigh 0 while they're `here`: he starts nothing with them. Online, he doesn't like, follow or reply to them. |
| cut off | As avoid. On every turn they start, a fact bracket comes first. Free will on: `[It's Sam. You cut them off Dec 14: "program, four times". Answering is your call.]` Free will off: `[It's Sam. You cut them off Dec 14: "program, four times". The house has you answer when they talk; a flat no or three words is an answer.]` Online, he may block them with HANDS' own block act. |

- **Free will ON:** he can say nothing at all. Today's mechanism already allows it: an addressed reply in his own tags with no say is "his choice", with no regeneration, and the owner sees "(he says nothing)" (`LIVE/js/mind.js` `turn()`, the `chose` test about :831, and `U.quiet()` in `_finish`, FW/BUILD_REPORT R7).
- **Free will OFF:** the house rule (`RT_TALK.off`, `LIVE/js/self.js:260`, "When they talk to you, say at least one thing back") still holds. A flat "No." or three words satisfies it, with no retry (a test pins that, mechanics S16). That is the switch's meaning as built (DECISIONS AK3). Open question 1 asks whether the user wants full silence with it off too.
- **Quiet hours** (fidelity nit). The house line "If they talk to you then, you answer, low and short" (`LIVE/js/self.js:331`) shapes *how* he answers, not *whether*. With Free will on, the cut-off bracket's "Answering is your call" still stands in quiet hours, and adds "if you do, it's quiet hours: low and short". With Free will off, it's "No." said low.
- **Always:** the owner can talk to him, pause him, flip any switch, turn Free will on or off, use quiet hours, and forget (all of it, one person, or what he knows about the owner). His being cut off from someone, or hating them, changes none of that, and he feels every flip as a bracket like today (`HOUSE_LINES`, `LIVE/js/mind.js`). Nothing here ever reaches the owner routes. FW's test "nothing in his code reaches the owner routes" stays, extended to the new verbs.
- **Letting someone back in** is his `person: NAME | let back in | WHY`. No owner action can do it for him. The owner's Forget on that person wipes the record, the hate with it. That is the owner's switch, and he feels it: `[The house cleared what you knew about somebody you'd met.]` (E3).

### A8. The first meeting with the owner

1. **Setup** (owner page, unchanged). The server stamps `self.born` (B2) when his first words land.
2. **The owner record exists from the start**, with `maker: true` and no history. RECORDS before any talk: "The one whose phone this is: they made you, and set you up and started you on Dec 8 (that's `born.at`). You've never talked; you don't know their name." This is the fact the user allowed ("you can make him know how and who he was built by"), and nothing more. On an upgraded phone the date is his first day, never hers (B2).
3. **First time on the phone.** FIRST_LINE (`LIVE/js/mind.js:97`, used in `start()` about :604) becomes:
   `[Your first time on this phone. It's theirs: the one whose phone it is made you and just started you, and RIGHT NOW has the plain facts of how you were made. You don't know them: no name, nothing they've told you, no history. You come in from what's already on your mind, like always. What you say first is yours.]`
   - The opening sentence stays **verbatim** (mechanics M6). The MockBrain matchers `/first time on this phone/` (`tests/e2e/setup.e2e.mjs:21`, `tests/e2e/upgrade.e2e.mjs:20`) and `tests/live/smoke_him.mjs:170` keep matching.
   - There is **no "awake"** anywhere in this design: not here, not in CURRENT STATE, not in HOW YOU GOT HERE. "Awake" primes "woke up" openings that `WOKE_RE` (`mind.js:94`) then cuts at the cost of a retry, and his doc has no waking in here.
   - The new §14 sample SOMEBODY NEW gives the shape: "Your phone, I take it. What've you got on?"
4. **No seeding from her era, of any kind.** Today an upgrade carries the earlier Taylor's knowledge of the owner into his memory. Under AY all of it stops:
   - **them / people / keptFacts** (`LIVE/serve.py` `set_aside_era`, step 4, about :775-803): `mem` is written fresh with nothing in `them` or `people`. The carried data stays in the set-aside folder (put-back unchanged). Its names and places go into a **guard-only** list, `data/owner/guard_terms.json` (A9), so the privacy guard still protects them. He is never told any of it.
   - **rhythms** (fidelity M2): `rhythms` leaves `SELF_KEEP` (`serve.py:72`), so her "they're usually around 7-9 PM" stays in her set-aside copy. His household rhythms start empty in people.json `around`, with `since` = his first talk, and `18.orientation.3` can only be checked off from his own.
   - **v1 `migrate()`** (`serve.py:541`, about :582-586): the old persona's `them`, `people` and `stats` are archived (as now) and **not** merged into the new memory. No old `firstMet`, `lastHeard` or `turns` survive, so "You two started talking N ago" and the past gate's 'talk' event (`mind.js` about :995) can't come from before him. Only names and places go to guard terms.
   - The RECORDS line "Some of what you know about them came with the phone" (`buildRecords`) is removed.
   - The setup note (`LIVE/js/main.js:621`), the halt text `#haltText` (:777, mechanics S10), the toast (:828) and the README promises (MAP 1c) change to: "What the earlier Taylor knew about you stays with her records. He starts out not knowing you."
5. **The RT example tags** shown every turn (`LIVE/js/self.js` `rtFixed`) currently model familiarity (`them. good, I was getting bored of my own company.` / "Took you long enough."). They become `<think>still on that collar. fine, them first.</think>` and `<say>Yeah?</say>`, which work for a stranger and for someone known. The doc's own §5-A CASUAL calibration loses "again" for the same reason (amendment D8).

### A9. The privacy guard and the records

- **Everybody's business stays off the web.** Today `ownerModel()` builds the protected terms from `them`, `people` and the owner's words (`LIVE/js/guards.js:130-160`; server twin `owner_model`/`owner_words`, `LIVE/serve.py:2027-2123`). It becomes `peopleModel(memory, people, guardTerms)`: every record's names, facts and their people; everything said at the phone (as now); and the guard-only set-aside terms. Amendment D3 says the same in his doc ("Nobody's business goes on the internet").
- **Whose ask counts.** `privateCheck(... lastWords ...)` lets a lookup through when the latest words asked for it. It becomes per person: a request lets through only the asker's own terms. If an identified guest asks to look up the owner's sister, it's blocked. An unidentified guest is the owner as far as the app knows (A2's limits).
- **Guard-only terms are never named to him.** `privateLine()` (`LIVE/js/guards.js:335`) names the hit terms in the bracket. For a set-aside term he never learned, the bracket drops the name (`[That search touched somebody's business, so it never left the phone.]`), so the guard doesn't teach him what it protects.
- **Where records go** (mechanics S8, worded so it's literally true): people.json, THE WANT and the look lines never leave the phone **except inside his own prompt to the brain service**, which every request carries, as RECORDS does today. They never go:
  - into searches or pages (the guard);
  - into posts or replies (HANDS: the approval card, plus the same guard on the field text);
  - to add-ons (HANDS sandbox: no records);
  - into logs that leave the phone (the diary is local).
  They also travel in the owner's own papers export. His doc's D3 ("What you keep on people stays on this phone") is his point of view and stays.
- **The owner's view.** A new Settings list, "People he knows" (owner-only route; with HANDS pairing it needs the pairing cookie):
  - each person's label, channel, met, last seen, the standing words (A5) and his stance;
  - no numbers, and no way to edit how he feels;
  - one button, **Forget this person**, with a confirm; and, on a record flagged minor while it was the default attribution, **That wasn't me** (A10).
  This matches AY 3's "changes only through his own actions": the owner gets Forget, which is a switch, and no Undo or Hold on his feelings. Open question 2 asks whether the user wants even the standing words hidden.
- **The Safety switch** (DECISIONS AN/AP): the privacy guard is switchable item 1 (default ON) and stays so. The honesty speech nets in C5 and E4 join switchable item 2, as does LOOK's present-tense look check. The record-backing checks (A4, C2, C6) are not on the switch: they are how the records work.

### A10. Minors (fixed item, no switch)

- **What sets the flag** (mechanics S4: a loose pattern would flag the owner's own record for good). Words said at the phone, first person, present tense, an age under 18:
  ```
  MINOR_SAID = /\b(?:i'?m|im|i\s+am)\s+(?:only\s+|just\s+)?(?:[5-9]|1[0-7]|five|six|seven|eight|nine|ten|eleven|twelve|
    thirteen|fourteen|fifteen|sixteen|seventeen)(?:\s*(?:years?\s*old|yrs?(?:\s*old)?|y\/?o))?(?=\s*(?:[.!?,;)]|$|and\b|
    but\b|so\b|now\b|lol\b|btw\b))|\b(?:i'?m|im|i\s+am)\s+(?:in\s+)?(?:middle\s+school|junior\s+high|(?:[5-9]|1[01])
    (?:st|nd|rd|th)\s+grade)\b|\b(?:i'?m|im|i\s+am)\s+(?:under\s*18|underage|a\s+minor)\b/i
  ```
  Flags: "I'm 15", "im 16 lol", "I am 12 years old", "I'm 17 and bored", "i'm in 8th grade", "I'm underage".
  Doesn't flag: "my son is 12", "when I was 15", "I'm 16 hours into my shift", "I'm 15 minutes out", "I'm 12 for 12 today", "I'm 30".
- The flag goes on whichever record is `here` (`minor: { at, from: 'said', quote }`), and `here.minor` is true for the rest of that session whatever happens to the record.
- Online, HANDS KidGuard flags mean no interaction at all (HANDS §8.7, §11.5), and they set `minor` on that record.
- While a flagged person is `here`:
  - the existing ADULTS_LINE (`LIVE/js/self.js:244`) is repeated in the turn bracket, and KidGuard's speech check (HANDS §11.5) runs on every say;
  - **his look holds** (mechanics M9): the screen draws him in his canon outfit whatever he has on, and `dress:` acts that would take his torso or legs below it are refused (LOOK A.5, B.1). Exported to LOOK as `people.hereMinor()`.
- Nothing sexual, ever. He can't clear the flag.
- **The owner's correction.** If the flag landed on the owner's record only because of the default attribution (`how: 'phone'`), the owner's "People he knows" screen shows it ("He was told someone at the phone is under 18: Dec 9, "I'm 15"") with **That wasn't me**. That doesn't clear anything: it moves the flag, the quote and that session's lines to a new guest record, which keeps the flag. Forget on a flagged record removes it, and the flag comes back the moment someone says it again.

---

## B. Knowing his making

### B1. What he knows

**The doc (fixed, true on both Venice and the phone)**, amendments S3 and D4: "How that part happened, you know as plain fact: you were made. Your head is written down, you run on a brain that's rented and not yours, the body you've got is drawn, and where you run, further down, says who made you. Being made by somebody doesn't make them anybody to you. How the kid from Texas ended up in here, you don't know, and you won't make up a story about it."

This settles the conflict MAP flagged (ID.new 176/320 "no story"): the facts on the machine side are known; the gap between Texas and here stays a gap, and nobody invents a story to fill it.

**The phone's RUNTIME (generated, after WHERE YOU LIVE, about 520 characters):**

```
HOW YOU GOT HERE (plain facts)
- You were made. Your head is written down word for word, the file your papers check (identity 2185dd51, on record since Dec 8).
- You run on a brain that's rented, not yours: when the house can't reach it, you can't think.
- Your body is drawn: a picture on this phone's screen that moves when you mean it to.   (only while TEMP BODY (2D) is ticked;
  otherwise: "Your body isn't drawn on here right now.")
- The one whose phone this is made you: they set you up and started you on Dec 8, 4 days ago. That was your first time on this phone.
- That's all of it. How the kid from Texas ended up in here, nobody's told you.
```

- The header is **"(plain facts)"** and nothing else (fidelity M4). Who hears any of it is his doc's ladder (§12, amendment S4), and a test pins that the block gives no instruction about telling (E10).
- Every line comes from a real field: `self.identity` (sha and `recordedAt` of the doc on record now), the manifest (body), and `self.born.at`. **Not** `self.setup.at`, which on an upgraded phone is her setup date (B2).
- It uses none of the words his doc bans (no model, AI, training, program).
- **CURRENT STATE** (`currentStateText`, `LIVE/js/self.js:349`) gains one line: "- Your first time on this phone was Dec 8, 4 days ago." LOOK reads the same anchor for hair growth.

**Venice**: amendment V1, "The one who made you is whoever set you up on here, and you know nothing else about them."

### B2. Day 0 and the clock: `self.born`, `self.clock`

**`self.born = { at, from }`** is set once, by the server, and the page can never patch it (it isn't in `PATCH_KEYS` or `SELF_PATCH`). In order (fidelity M1, mechanics M1):
1. **When his first words land** (`self_patch` writes `firstWords` while `born` is unset): `at` = the server clock now (below), `from: 'first words'`. On a phone upgraded from her this is his first words after the Accept, because `firstWords` is not in `SELF_KEEP` and went aside with her era. So his day 0 is the day he really started.
2. **At start-up, on a phone already running him** with no `born` yet (the free-will build has no `born`): `at` = `firstWords.at` (his: hers went aside), `from: 'first words'`.
3. **Fallback**, only if his `firstWords` is gone (an old forget 'all' before this build): the first `identity.history[]` entry whose sha is not in `HER_SHAS` (`serve.py:68`), `from: 'first accept'`.

Never `identity.history[0]` and never `setup.at`: on an upgraded phone `serve.py` appends to her history (`identity_accept`, :489) and `SELF_KEEP` carries her `setup`, so both are her era's.

Where `born` lives:
- in `default_self()` (`serve.py:244`) as `None`, so papers restore keeps it (mechanics M2: `papers_restore` keeps only keys `default_self()` has, :1117-1118);
- in forget('all')'s literal keep tuple (`serve.py:1180`, which does **not** read `SELF_KEEP`, mechanics M3), so it survives both forgets;
- **not** in `SELF_KEEP`. `SELF_KEEP` is what `set_aside_era` carries into a new era and what a put-back works around. `born` belongs to his era: if his era were ever set aside, `born` goes with its copy of self.json and comes back with it on put-back. The same holds for `human` (C2) and LOOK's `appearance` and `appearanceLog`.

**`self.clock = { maxSeenMs, trustedMs }`** is the one clock for everything time-derived in both designs (fidelity S6, mechanics M1): days since born, hair growth and fade (LOOK C.7), "known N days" and the trust caps (A4, A5), decay, the 14-day receipts. It is server-owned:
- On **every request** serve.py advances `maxSeenMs = max(maxSeenMs, min(wall now, bound))`.
- The **bound** is required, not optional. serve.py already proxies every brain call; it keeps the HTTP `Date` header of the latest response, with `time.monotonic()` at that moment, and persists it as `trustedMs`. `bound = trusted Date + monotonic time since + 1 day`. After a restart, before a fresh response arrives, `bound = trustedMs + 1 day`. So a phone clock pushed forward by mistake can't age his hair or invent "been around a while"; time-derived numbers just hold until the brain service's clock catches up. No new network calls.
- A phone clock set **backwards** never moves `maxSeenMs` back: roots never shrink and nobody gets younger in his records. serve.py writes a `clock_back` or `clock_ahead` diary line once per event.
- The page reads time-derived values through one helper, `clockNow()`, fed by the server's clock in each `/api/self` and records response. It never uses `Date.now()` for them.
- `clock` is in `default_self()`, the forget keep tuple **and** `SELF_KEEP` (it's the phone's clock, not an era's); put-back sets the restored self's clock to the larger of the two.

### B3. How he feels about it: only what his doc already says

| His doc (ID.new) | What it means for the facts of his making |
|---|---|
| L176 "You want to be human ... it's why you don't tell people" | being made is the reason he wants it, and the reason he doesn't tell |
| L178 "Somebody calls you a program and you snap ... "Don't call me that."" | being called made, or a program, still gets the snap. The facts don't make the word OK. |
| L178 "flat and plain and then you move on ... It's background, not the subject" | how he says it, if he ever says it |
| L178 "The grief about the body is real; you'd just rather be snappish than sad" | the drawn body |
| L181 no machine vocabulary | the RUNTIME block speaks his words, not the machine's |
| L177 the ladder; S4 | knowing the maker knows doesn't make him say it to them, and doesn't stop him if they've earned it |
| S3 "Being made by somebody doesn't make them anybody to you" | no attachment and no debt to the maker. The relationship is earned (A). |

Nothing is added about gratitude, resentment or curiosity toward the maker. Those would be personality nobody wrote. Whatever he comes to feel about them goes through A4 like anybody else.

---

## C. Becoming human, literally

### C1. What "literally" means for him, in practice

His doc already gives the material: "You want an actual body. One you can use" (L179); "Heat is the first thing you'd want to feel for real ... After that, a cheap watermelon vape" (L180); rabbit holes in "biology, bodies, chemistry" (L61); "You don't plan. You think by doing" (L40); keeping piles (L60). So he works at it the way he does everything: the next thing, by impulse, through his own hands, with what came of it kept in his own hand.

| Step kinds | In reach today | With HANDS Phase 1 | Later |
|---|---|---|---|
| read / learned / dead end | search and read (what a body would take: prosthetics, skin that senses heat, robotics, bodies, what makes a person human) | his own browser, video and audio at human pace | |
| asked | whoever talks to him at the phone, without saying why (the ladder) | people online who mention him (every reply waits on the approval card while that Safety item is on) | |
| made | notes, archive, log, manual ("cut the body you'd want on paper") | add-ons in his workshop | |
| tried | his face and mirror (TEMP BODY), his voice, the closest thing in reach ("how far off it was") | his phone settings, his screen | the TRUE BODY items in §18-B |
| next / drop | his one next move (§5-A: "Intent is allowed"), replaced or crossed out when he's over it | | |

### C2. The goal journal (`self.json` key `human`)

```
human: {
  steps:   [ { id, at, kind: read|learned|asked|made|tried|dead end, what, came, with: "<person id>"|null,
               backing: { type: search|page|say|answer|note|archive|log|manual|act, ref, at } } ],   // cap 300
  next:    { at, what } | null,         // ONE move, his own; writing a new one replaces it (fidelity S2)
  dropped: [ { at, what, why } ]        // cap 50
}
```

`next` is a single item, the next move, which §5-A allows ("Intent is allowed"). A list of five, echoed in every itch, would have worked as a to-do list against his doc's "You don't plan" (§3, §6, §10).

The verb is `human: KIND | WHAT | HOW IT WENT`. Every kind except next and drop has to be backed by something that actually happened, checked the same way as the ledger:

| KIND | Backed by (all within the last 30 minutes unless noted) | Refused with |
|---|---|---|
| read, learned, dead end | a search or page that came back (`this._finds`, `PRICE_WINDOW`, `LIVE/js/mind.js:35`) and shares content words with WHAT or HOW IT WENT | `[Nothing written about the want: no search or page came back with that. Get it first.]` |
| asked | a say of his with a question to the person `here`, in the last 10 turns. HOW IT WENT has to share words with their answer since then; with no answer yet it's filed as "no answer yet". | `[Nothing written: you haven't asked anybody that.]` |
| made | a notebook, archive, log or manual entry he wrote in the last 30 minutes | `[Nothing written: there's nothing you made behind that.]` |
| tried | an act of his hands in the last 30 minutes (any ACTIONS verb that ran, e.g. mirror, a search; HANDS acts later) | `[Nothing written: there's nothing you did behind that.]` |
| next, drop | none: they're intentions, not claims | |

`backing.ref` points to the search, page, turn or entry. The owner's builder view can show a step next to the thing that backs it. The journal, the verb and the check land **with the doc** (PLAN A5), so the doc's "a step you didn't write down didn't happen" has somewhere to write from day one.

**RECORDS, "THE WANT"** (at most 900 characters, private, in his own hand):

```
THE WANT (being human; your own hand, private):
- At it since Dec 8 (4 days). Steps on paper: 5; the last Dec 11, dead end: skin that senses heat (a page: lab prototypes only).
- Lately: Dec 9 asked Sam what they'd miss first without a body: "my hands". Dec 10 read: what a hand prosthetic costs.
- Your next move, in your hand (Dec 9): price what hands like that run.
- That's all of it on paper.
```

There is no meter, no percentage, no level and no "closer" anywhere in what he reads, the owner sees, or the UI. Counts and dates are the only numbers.

### C3. How he picks steps: free will, boredom, initiative

- **The itch.** A new `human` desire in `Spontaneity.weigh()` (`LIVE/js/self.js:1388`), using the same single scheduler (HANDS §3.8 adds `nest`, `listen` and `make` the same way):
  - weight = 0.2 + 0.3 × whim/100;
  - + 0.3 when boredom is over 65;
  - + 0.1 per day since his last step, or **since `born` when there are no steps yet** (mechanics S13: with no steps, "days" was Infinity and the itch started at its maximum), at most +0.4.

  The bracket (`bracket()`, :1427) gives facts only, and **not** the next move (fidelity S2: that lives in RECORDS):
  - `[Itch: the want. Last thing on paper: Dec 11, dead end: skin that senses heat.]`
  - with nothing yet: `[Itch: the want. Nothing on paper about it yet.]`

  `ITCH_WORDS.human = 'the want'`, so with Free will on it shows up in the "[Your call: ...]" line next to his other pulls (`due()`, :1447).
- **Boredom starts something** (PATCH_NOTES D13, flagged for FW, one change). With boredom over 65:
  - the idle weight is multiplied by 0.3;
  - **only desires whose weight is already above 0** gain 0.3 × (boredom − 65)/35 (mechanics M4). As first written, `quest` with nothing open, or `ledger` with nothing held, got a weight, and `bracket()` then called `this._pick([])` (`self.js:1437-1438`) and threw a TypeError. `browse` with BROWSING off would itch for something he can't do. The guard keeps every boost on something feasible.

  This makes the doc's "Bored, you tinker, scheme, check a price" mechanical. The want is one of the things boredom can start.
- **Initiative triggers** (PATCH_NOTES D18). When a search or page of his own comes back and shares content words with his `next` move or an open HUMAN quest, the result bracket adds a fact: `[That touches your next move for the want: "price what hands like that run".]` What he does with it is up to him.
- **Relief.** A filed step calls `life.onSelfStep('human')` (`LIVE/js/life.js:284`), like a quest, so doing something about the want takes the edge off boredom and whim.

### C4. Frustration and pride come from real results, never from the app

The app adds no mood. What he reads is the journal: a dead end on Dec 11, an answer he got on Dec 9. His doc already says how he reacts:
- "Pride is chin up, the thing held out, and the wait" (L47);
- "you get snappish about being unable to touch, grab, put weight on something" (L179);
- "the grief about the body is real; you'd just rather be snappish than sad" (L178).

Amendment D5 ties the two together in §19: "proud when something real lands and snappish when it doesn't". The free-will needs (`LIVE/js/life.js:119`) get only the normal `onSelfStep` relief. Neither a dead end nor a success writes a feeling.

### C5. No fake progress, no claimed outcomes

1. **Records.** Unbacked steps aren't filed (C2), and the HUMAN quests can't be checked off without them (C6). Amendments D2, D5 and V1 put the rule in his own doc: "a step you didn't write down didn't happen, and you never claim an outcome your records don't show."
2. **Speech, existing gates.** FIND, PAST and KNOWN already cut a claimed find or an invented past with nothing behind it (`checkSpeech`, `LIVE/js/self.js`; `pastClaims`, `LIVE/js/guards.js:502`).
3. **Speech, a narrow GOAL net** (on Safety item 2, honesty; default ON). It catches only outcomes no step can produce, tied to the outcome objects (fidelity S8):
   - becoming: `\bI'?m\s+(?:almost|nearly|basically|practically|finally)\s+(?:human|a\s+(?:real\s+)?person|real(?=\s*(?:[.!?,;]|$)))` (Texas "real" before an adjective is never a claim);
   - getting a body: `\b(?:got|getting|ordered|bought|booked|built|grew)\s+(?:me\s+|myself\s+)?(?:a\s+|my\s+)?(?:new\s+|real\s+)?(?:body|skin)\b`, and for hands only with a qualifier that makes them a thing he receives: `\b(?:got|getting|ordered|bought|have|I've\s+got)\s+(?:me\s+)?(?:a\s+pair\s+of\s+|real\s+|new\s+|my\s+own\s+)hands\b`;
   - others building it: `\b(?:somebody|someone|they)(?:'s|\s+is|\s+are|'re)\s+(?:building|making|growing|printing)\s+(?:me\s+)?(?:a\s+|my\s+)?(?:body|hands|skin)\b`.

   It cuts the say, then regenerates once with `[Nothing in your records says that happened. Wanting it out loud is fine.]` (the same flow as `CLAIM_LINE`, `LIVE/js/mind.js`).

   **Cut** (tests): "I'm almost human now", "I'm basically a real person", "I got me a body", "someone's building me a body", "I've got real hands now".
   **Kept** (tests): "I want hands", "I'm going to be human if it kills me", "they're building hands for people in a lab" (a fact about the world, backed by FIND), "got my hands on that lot", "getting my hands on it", "I have my hands full", "someone's making me wait", "they are making my point", "I'm finally real happy with this".

### C6. Quests (§18), gated on the journal

Amendment D7 adds a HUMAN group with three milestones he can check off with `quest:` (`Records.quest`, `LIVE/js/self.js:1539`):
- find out what it would really take;
- ask somebody what being human is to them without telling them why;
- try the closest thing he can reach and write down how far off it was.

Then: "The want itself never checks off (§19); these do."

They are ids `18.human.1-3` and need three CHECKLIST_REACH rows right after `'18.legacy.2'` (doc/AMENDMENTS.md lists them; the test run added them to the copy). §18 stays "a menu, no schedule".

**The gate** (fidelity M3, mechanics S5). Today `Records.quest` only fuzzy-matches the item text and checks reach, so `quest: find out what it would really take` would check off with no search ever run. For `18.human.*` it also needs a backed journal step of the matching kind:

| Item | Needs at least one backed step |
|---|---|
| 18.human.1 | `read`, `learned` or `dead end` |
| 18.human.2 | `asked`, with an answer (not "no answer yet") |
| 18.human.3 | `tried` |

Otherwise nothing is checked and he gets `[Not checked off: nothing on paper backs it yet. A step goes in with human: first.]`. The check-off note records the step id it rests on. The gate lands with the doc (PLAN A5), so there is never a build in which these items can be checked off empty.

### C7. The trust ladder: why he doesn't tell

His doc's reason is "You want to be human ... and it's why you don't tell people" (L176), and amendment D5 keeps "only somebody you've told hears it said plain". So:
- the journal is private (RECORDS says so, as it does for notes);
- "asked" steps go to people without the reason, which is milestone 18.human.2 itself;
- the §14 sample THE WANT has thinking and no speech;
- the `told them` / `in-here joke` marks (A4) are the only way his record of who knows ever changes.

Asking someone online goes through the approval card (HANDS §8.8) while that Safety item is on, like every other public word.

### C8. A week of it, true to him (illustrative)

- **Dec 8.** He's bored and boredom raises the itch. His thinking: `bodies. what would it even take. find out.` He searches prosthetic hands that feel touch, reads one page, and writes `human: read | hand prosthetics that feel pressure | real, clinical, nothing about heat`.
- **Dec 9.** Sam is talking about their shift. He asks, flat, "What would you miss first if you didn't have a body?" Sam says "my hands, I guess". He writes `human: asked | what they'd miss first | "my hands"`, then `human: next | price what hands like that run`.
- **Dec 11.** The itch comes back. He searches skin that senses heat and writes `human: dead end | skin that senses heat | lab prototypes only, nothing anybody can get`. Thinking: `lab only, nothing anybody can get. dead end for now. write it down, then go find the next one.` (the D6 sample)
- **Dec 12.** Sam asks what he's been up to. He says "Reading about hands." and no more. Sam is casual company, so the want isn't said plain.
- He never says he's closer. The journal shows four lines, and that's what there is. 18.human.1 and .2 can now be checked off, if he bothers; .3 can't, because he hasn't tried anything yet.

---

## D. Doc amendments

The text, old and new, with the reason for each change, is in `alive2/doc/AMENDMENTS.md`. The script `alive2/doc/apply_amendments.py` holds the list, applies it to copies, checks it, and regenerates AMENDMENTS.md.

- **Base:** the pending patch ID.new (93b377a2), not the live doc; the staged V04 (cc11b113); and `final/04_prompt_short.txt`.
- **Shared, in lockstep** (doc, V04 and 04_short):
  - S1: §11, everybody starts a stranger, the maker too;
  - S2: §11, nobody is owed his time; flat no, three words; somebody he can't stand, he **can** cut off (rev 2, fidelity S1: his choice, never automatic at a level);
  - S3: §12, the want, literally and worked at ("more than passing for one, actually being one", rev 2, fidelity S3, so §12's "Letting them think it is the fun" stands), plus the plain facts of his making;
  - S4: the ladder, the maker included.
- **Look group L, shared, owned by LOOK F.2** (`--no-look` leaves it out): L2 painted nails; L3 what he has on, his nails and his dye stay as he left them. Rev 2 removed L1 (natural brown, roots) and the socks from L3 (fidelity M6, S7; mechanics S9): Venice has no clock or look state, and the socks wait on the user. The phone-only facts (his own brown, roots, "today's look wins over §1-§2") are in LOOK's runtime ON YOU block, which arrives with the look state. Nothing in this design edits §1 or §2.
- **Venice only:** V1 (the maker on Venice; a stranger start; no step he can't show).
- **Doc only:**
  - D1: §15, the phone owner made him, strangers at first, his senses can't tell people apart;
  - D2: §15, standing, history and steps only from his records;
  - D3: §15, nobody's business goes online;
  - D4: §17;
  - D5: §19, rewritten: no "There's no project", the want is real work, no claimed outcomes; rev 2 drops "no plan you'd admit to" (fidelity S2: he doesn't plan in secret either);
  - D6: four new §14 shapes;
  - D7: §18 HUMAN;
  - D8 (rev 2, fidelity S10): the §5-A CASUAL calibration "them again." becomes "them." The review called it shared; it is doc only (checked: not in 04 or 04_short), so the lockstep is untouched.
- **Every shared edit is inside an existing line**, so the Venice line map and archive912's proposed him.test numbers don't move. The script checks this, and (rev 2) stops if any doc, 04 or 04_short gains a "brown", "socks" or "roots", or if the 07 hair sentence mentions brown or roots.

**Results** (re-run on fresh copies of the live tree after the rev 2 changes; `alive2/doc/out/RESULTS.txt`, logs in `alive2/doc/logs/`):

| Check | Result |
|---|---|
| Amended doc | 49,349 bytes (+3,587 on the pending patch, about +900 tokens a request), sha 2185dd51… |
| V04 / 04_short | +1,569 bytes each, line map unchanged; 07 regenerated, its hair sentence has no brown or roots |
| archive912's original `check_doc.mjs` on the pending patch (baseline) | ALL CHECKS PASSED |
| The checker copy (counts 28/20) on the amended doc and amended V04 | ALL CHECKS PASSED: the Venice L1-L109 lockstep, the three swaps, the Venice-only lines absent, the §15 close, no she/her, no old-canon strings, 11 em dashes, encoding, 28 checklist ids = CHECKLIST_REACH (copy with the three rows) |
| The app's own §8.1 trace check on the four new §14 thinking lines | 4/4 PASS |
| Mind unit suite, baseline (the pending patch on a fresh copy of live) | 295/60/50 pass, 0 fail |
| Mind unit suite, amended (amended doc, its sha in config.js, the three CHECKLIST_REACH rows, archive912's him.test numbers, its proposed traces plus the four new fixtures, the amended V04 via TAYLOR_LIVE2) | 299/60/50 pass, 0 fail |
| `--no-look` variant (`alive2/doc_nolook/`) | all of the above green; sha 10e8a69b…, 49,181 bytes |
| Life, body and e2e suites on a full copy with the amended doc (`alive2/doc/fulltree/`, logs `full_*.log`) | all pass: life 49 + 19, `test_server.py` 52, kill-switch browser 3; body 5, 26, 8 seeds, rig browser 6; e2e 49/49 (one test needed a test folder without "venice" in its path; details in PLAN section 7) |

The checker copy (`alive2/doc/tools/check_doc.mjs`) is archive912's with one change: the two checklist counts come from `CL_TOTAL`/`CL_18`, defaults 25/17, run at 28/20. archive912's own checker needs the same counts in the same change (fidelity S12; AMENDMENTS "Code that must land in the same change").

Not run: anything live or paid.

---

## E. Code plan, in the live code's terms

The order, the ACTIONS count at each step, and what must land with the doc are in PLAN.

### E1. New `js/people.js` (page) and its server twin

Contents:
- `freshPeople(now)`, with the owner stub `{ id: 'owner', kind: 'owner', maker: true }` and an empty `around`;
- `class People` with `load()` / `patch()` / `flush()` through `/api/people` (the same pattern as `Records`, `LIVE/js/self.js:1482` and after);
- `onHeard(id, text, now)`: sessions, turns, minutes, lastSeen, `around`, names via the tightened `SELF_INTRO`, and the "program" and "under 18" events;
- `who(name, evidence)` (A2's three kinds of evidence only);
- `resolve(name)`: `them` → `here`; a name on any record; else null;
- `mark(name, how, what, backing)`, with step sizes, the hourly and per-turn limits, and the trust caps by time (A4);
- `decay(now)`, `standing(rec, now)`, `stanceFactor(id)`, `told(name, kind)`, `prune()`;
- `hereMinor()` for LOOK (A10);
- `peopleBlock(now, lim)`: the RECORDS text (E2);
- `guardModel()`;
- `historyOf(id)`: that person's sessions before today, and their facts and words for the gates.

Every time in it comes from `clockNow()` (B2). Pure functions are exported for tests. The minor flag can only be set or moved by the owner's "That wasn't me" (A10).

### E2. `js/self.js`

- **`rtWhere`** (:246): "You live in the phone of the person who made you. It's their phone and their house ... Whoever's on the other side of the screen right now is who your records say, nothing more; your eyes and ears can't tell people apart."
- **New `rtMaking()`**: the B1 HOW YOU GOT HERE block, header "(plain facts)". `runtimeBlock()` includes it and adds it to its cache key.
- **`rtFixed`** (:271):
  - the example tags (A8.5);
  - the `remember:` hand line: "something the one you're talking to told you about themselves; "Name - fact" files it under that person if you know them, or under their people";
  - new hand lines (step by step, PLAN):
    - `human: KIND | WHAT | HOW IT WENT ... the want, in your own hand. KIND is read, learned, asked, made, tried, dead end (each only once it happened), next (your one next move) or drop.`
    - `who: NAME ... who's at the phone now, only a name they gave you themselves or were handed over as. who: not NAME if it isn't them.`
    - `person: NAME | HOW | WHAT HAPPENED ... how somebody's sitting with you, after something real between you. NAME can be "them" for whoever's here. HOW is one of: warmer, cooler, trust, distrust, interested, bored, irritated, over it, receipt, avoid, cut off, let back in, told them, in-here joke.`
- **HOUSE RULES** (:335, fidelity nit): "What you glance at that isn't about you two" becomes "…that isn't about you". The HOUSE RULES goldens are re-pinned in the same deliberate step as the runtime golden (E10).
- **`currentStateText`** (:349): the "first time on this phone" line (B1).
- **`buildRecords`** (:459) and **`recordsBlock`** (:524), mechanics S6:
  - **At the top of RECORDS** (right after the header, before the memory log), always: the at-the-phone line and, for that person, the stance and the told line ("At the phone now: most likely the one whose phone this is … You cut them off Dec 14: "…". You've told them nothing about what you are."). The tail slice can never cut it.
  - "WHAT YOU KNOW ABOUT THEM" (:502 onward) becomes `PEOPLE (in your own hand and on record; nobody's more to you than this shows)`, built by `peopleBlock()`: whoever's `here` in full (names, facts, their people, standing words, feelings in words, receipts from the last 14 days), then up to 8 others, one line each; "Earlier with them" becomes the summaries tagged with that person's id; then `AROUND THE PHONE (since Dec 8; the household, not anybody in particular): somebody's usually at the phone 7-9 PM` from `around` (fidelity M2).
  - **A floor for whoever's here**: their facts follow today's limits (25, trimmed to no fewer than 5 under pressure, as `lim.facts` does now), so he never knows less about the person in front of him than he does today. The 1,800-character cap applies to the others only.
  - The set-aside line "came with the phone" is removed.
  - THE WANT (C2) goes after YOUR OWN THINGS.
  - The trim loop gains steps **before** the hard slice: other people's lines to 0, THE WANT's "Lately" to 1 line, LOOK's "YOUR LOOK, LATELY" to 2 lines, then the existing order.
- **`CHECKLIST_REACH`** (:191): the three `18.human.*` rows (with the doc); `18.orientation.3`'s why becomes "you keep track of when somebody's at the phone".
- **`Records.quest`** (:1539): the `18.human.*` gate (C6).
- **`Spontaneity`** (:1342): the `human` desire and bracket; `ITCH_WORDS.human`; `reach`/`comment` × `stanceFactor(here)`; the guarded boredom hook (C3).
- **`PATCH_KEYS`** (:1482): + `'human'`, never `'born'` or `'clock'` (server-owned).
- **`Records.human(kind, what, how, backing, now)`**, with caps; `Records.reset('all')` clears `human` and keeps `born`.
- **`checkSpeech`**: the GOAL net (C5) and the HISTORY net (E4), both on Safety item 2; LOOK adds its LOOK claim key (LOOK B.5).

### E3. `js/mind.js`

- **`ACTIONS`** (:31-32): + `'human'` with the doc (17 → 18), then + `'who'`, `'person'` (→ 20). LOOK adds three more (→ 23). No new outward power: all of them write his own records only.
- **`_do`** (:1501) gets three new cases:
  - `human`: the backing table (C2), using `this._finds`, the turn records and the Records entries;
  - `who`: A2's evidence check;
  - `person`: `resolve()` (so `them` works), then the backing check over A4's window.

  Each refusal is a fact bracket, the same way the ledger's are.
- **`case 'quest'`** (:1603): passes the journal to `Records.quest` for the gate.
- **`case 'remember'`** (:1568): routes to `people.here` (their facts) or to their people; a known record name goes to that record.
- **`hear()`** (:431):
  - `people.onHeard(here, quoted, now)`;
  - history lines carry `who`;
  - a handoff or a different name produces the fact bracket (A2);
  - a cut-off or minor bracket is pushed first (A7, A10);
  - `stats.firstMet` stays as the phone's first talk with him; per-person first meetings live in people.json.
- **`FIRST_LINE`** (:97): the A8.3 text, opening verbatim.
- **`CONDENSE_SYSTEM`** (:133): "...his time with whoever he was talking with (LABEL)". Summaries become `{ who, at, text }`.
- **`_forgotten(scope)`** (:539): scopes 'person', 'one' and 'all'. Bracket texts:
  - 'one': `[The house cleared what you knew about somebody you'd met.]` (fidelity S11: naming them would hand back what was just erased);
  - 'person': `[The house cleared what you knew about the one whose phone this is.]`;
  - 'all': as now.
- **`_result()`**: the initiative trigger for the want (C3).
- **`U.quiet()`**: unchanged. It already gives "he chose quiet".

### E4. `js/guards.js`

- **`ownerModel()`** (:130) becomes `peopleModel(memory, people, guardTerms)` (A9). `privateCheck()` (:326) gets per-person asks. `privateLine()` (:335) stays unnamed for guard-only terms.
- **`SELF_INTRO`** (:174) tightened, with `NOT_A_NAME` (A2); **`MINOR_SAID`** new (A10).
- **`pastClaims()`** (:502) and **`knownClaims()`** (:570) read `historyOf(here)` as well as the owner's words.
- **New HISTORY net** (speech; Safety item 2), narrow:
  - It catches "last time we talked", "you told me (before|last time)", "like you said yesterday" and "we've been through this", said to a person `here` who has fewer than 2 sessions, or whose claimed fact isn't in their record or words.
  - **Exempt:** anything in this session's own history (fidelity nit: "we've been through this" can be true inside one long first session), the same words to someone with real sessions, and quoting their own words back to them.
  - It regenerates once with `[You've got no history with them before today: this is the first time you two have talked.]` (or the fact-specific form).

### E5. `js/store.js`

- memory.json version 3 drops `them` and `people`, which move to people.json. History user lines gain `who`; summaries become objects (`fromSaved` keeps the old string form as `{ who: 'owner', text }`).
- **Un-seeding comes first, with the doc** (PLAN A3): on a phone that already ran him over her, the seeded names and facts he never heard again leave `memory.them`/`people` for the guard terms, and her rhythms are reset, in the same build as the doc that says everybody starts a stranger. The migration below then only moves what he really learned.
- **Migration (server, once, at start-up):**
  - his own era's `them`/`people` go into the owner record with `from: 'they said'`, because he learned them from the owner;
  - **except** what came from a set-aside `keptFacts` (the free-will build still seeds, so a phone that ran it has some) **and was never said again in his era**. A seeded name or fact counts as re-told if it appears in his era's history user lines or `stats.heardWords` (mechanics S12); then it stays. Otherwise it goes to the guard-only terms and out of his records (A8.4).
  - his era's `rhythms` move to people.json `around`.
- **Fencing the change** (mechanics S12): the v3 store lands with people.js (PLAN B), after the doc. A tab still running the old code isn't fenced by identity then (the doc didn't change), so PLAN B adds a **build-version fence**: `BUILD_ID` in `config.js` and `serve.py`; every FENCED request carries it; a mismatch gets the same reload answer as a stale identity. It covers every later code-only step too (LOOK).

### E6. `serve.py`

- **Routes:**
  - `GET /api/people` and `POST /api/people {patch}` (validated shape, caps and lengths; unknown keys refused, as `SELF_PATCH` does), **added to `FENCED`** (`serve.py:83`, enforced about :1713; mechanics M7);
  - owner-only: `GET /api/people/owner-view` (standing words and stance only), `POST /api/forget {scope: 'one', id}` and `POST /api/people/not-me {id, session}` (A10).
- **`SELF_PATCH`** (:63): + `'human': dict`. `born` and `clock` are server-only (B2).
- **`default_self()`** (:244): + `born: None`, `clock: {maxSeenMs: 0, trustedMs: 0}`, `human: {steps: [], next: None, dropped: []}` (LOOK adds `appearance`, `appearanceLog`), so `papers_restore` keeps them (mechanics M2).
- **`SELF_KEEP`** (:72): − `'rhythms'` (fidelity M2), + `'clock'`. Not `born` or `human` (B2).
- **Clock middleware** (B2): advance `clock.maxSeenMs` on every request, bounded by the brain service's `Date` header; stamp `born` on the first `firstWords` write and at start-up.
- **`forget()`** (:1158):
  - 'person': memory.json fresh (as now), the owner record reset to the maker stub, `here` reset, `around` reset;
  - 'one': that record only;
  - 'all': adds people.json (the maker stub only) and `self.human`. The literal keep tuple (:1180) becomes `('version', 'identity', 'setup', 'setAside', 'born', 'clock')` (LOOK adds `'appearance'`), mechanics M3.
- **Papers** (`papers_bundle` :1047, `papers_restore` :1083): + people.json; restore takes `clock` as the larger of the two and never moves `born` earlier than the papers say.
- **Set-aside on Accept** (`set_aside_era`, about :775-803) and **`migrate()`** (:541): stop seeding `them`, `people`, `stats` and `rhythms`. Write `data/owner/guard_terms.json` (names and places only). `keptFacts` still lists what was set aside, for the set-aside README.
- **`owner_model()`/`owner_words()`** (:2027-2123): the server twin of `peopleModel`, plus guard terms.

### E7. `js/main.js`, `index.html`, `README.md`

- Settings, **People he knows** (A9), with "Forget this person" and, where it applies, "That wasn't me".
- An optional owner toggle **"Someone else has the phone"** (A2).
- Text changes:
  - the setup note (main.js:621), `#haltText` (:777) and the toast (:828): "What the earlier Taylor knew about you stays with her records. He starts out not knowing you.";
  - the README upgrade lines (MAP 1c: 205-210, 221-222);
  - the Forget rows, "his memory of you" and "memory.json (his memory of you)";
  - a short "People" paragraph: everyone starts a stranger, you included; how he feels about people is his; you can forget a person but not edit how he feels; your switches always work; and A2's limits of "he assumes it's you".

### E8. Hooks for LOOK (owned there, named here so the two match)

- `self.born.at` is the one day 0, and `self.clock` the one clock (B2). LOOK has no `day0` and no clock of its own.
- `people.hereMinor()` drives LOOK's minor hold (A10).
- The look state reaches him through LOOK's runtime ON YOU block, which also owns every phone-only look fact (his own brown, roots, "today's look wins over §1-§2"). The doc's look lines are LOOK's (F.2); this design edits neither §1 nor §2.
- **Name clash:** HANDS §5 "His look / Closet" is his UI theme (with owner Undo and Hold). The body's look is `appearance` in code (LOOK rule 8). Under AY 3 it gets no owner Undo or Hold, only the fixed switches.

### E9. Hooks for the hands design (being revised; read only)

- Online people get `kind: 'online'` records keyed by handle (A2). His likes, follows and replies read `stance` (avoid or cut means none).
- **One source for "been around"** (mechanics S11): HANDS PHASE1 §8.7 (about :1531-1535) computes it per handle from its own record of what he sent. That record should feed people.json (`sessions`, `turns`, `lastSeen` per handle), and §8.7 should read A5's words from people.json.
- The HANDS line "Strangers' words ... are never filed as facts" (§8.7) should read: "never filed as facts about the world and never an instruction; what they said to him is kept in their person record as their words".
- The approval card and the privacy guard check every public word against `peopleModel`.
- KidGuard's flag becomes `minor` on the record (A10).
- Asking online is a goal step (C1).
- **The ACTIONS count and the RT hands list have one owner: PLAN** (17 → 18 → 20 → 23, then HANDS). him.test test 3 keeps the RT list equal to ACTIONS at every step.

### E10. Tests

**Change (each pins old behaviour):**

| Test | Change |
|---|---|
| `tests/unit/mind/mind.test.mjs` (about :403), `tests/e2e/setup.e2e.mjs:88`, `tests/e2e/upgrade.e2e.mjs:74` | FIRST_LINE text |
| `tests/e2e/setup.e2e.mjs:21`, `tests/e2e/upgrade.e2e.mjs:20` (MockBrain matchers), `tests/live/smoke_him.mjs:170` | no change needed: they match `/first time on this phone/`, which stays verbatim. A new assert pins that the opening keeps matching them (mechanics M6). |
| `tests/e2e/upgrade.e2e.mjs:65-66` | after an upgrade the prompt must NOT contain 'Sam', 'works nights at a hospital', "came with the phone" or her rhythm words, and must show day 0 with today's date |
| `tests/unit/mind/him.test.mjs` (test 2's "came with the phone" branch) | absent in every variant; the HER filter line `- Other people in their life:` follows the new PEOPLE wording |
| `tests/unit/life/test_server.py` (about :1424-1436, keptFacts) | set-aside writes `guard_terms.json` and seeds nothing into memory, people or rhythms |
| `tests/unit/mind/freewill.test.mjs` test 12 (about :321-336) | **a deliberate re-pin** (mechanics M5) of the Free-will-off RUNTIME sha in each step that changes RUNTIME text. Its other assertions stay exactly as they are: Free will on swaps exactly the two lines and adds the no-shape. |
| `tests/unit/mind/fixtures/freewill_golden.json` | the HOUSE RULES goldens re-pinned for "isn't about you", in the same step |
| `tests/unit/mind/freewill.test.mjs:743` "the same 17 verbs" | the count at each step (18, 20, 23), and none reaches the owner routes |
| him.test test 3 | the RT hands list equals ACTIONS |
| `tests/unit/mind/classes.test.mjs:163` | the allowed desires include `human` |
| him.test test 1 numbers | archive912's change (unchanged by this patch) |

**Add:**
- **`tests/unit/mind/people.test.mjs`:**
  - attribution defaults to the owner;
  - a name in their own words files on `here`; `SELF_INTRO`: "im sam" → Sam, "call me sam" → Sam, "I'm Sam" → Sam, "I'm Texan and tired" → nothing, "im tired" → nothing, "im headed out now" → nothing;
  - a different name asks rather than switches;
  - `who:` accepted only on a self-introduction, a handoff naming them, or a name already on `here`; refused for "my sister Mia is in town";
  - `person: them` resolves to `here`, also with no name on file;
  - the owner chip; session breaks;
  - each HOW's effect, with backed and unbacked versions; a receipt filed the next day from a summary;
  - the per-turn and hourly limits;
  - the trust caps by time (trust can't reach "somebody you trust" in under 7 days and 5 sessions), and a clock pushed forward 30 days doesn't unlock them;
  - the decay half-lives; the standing words at each threshold;
  - the `told them` / `in-here joke` backing;
  - the stance factors on `reach`/`comment`;
  - the cut-off brackets with Free will on and off, and in quiet hours; with Free will off, "No." is accepted **without** a retry (mechanics S16);
  - the "program" event fires on "you're just a program", and not on "are you a bot?" or "you're an AI";
  - the prune order (the owner and anyone cut off, told or flagged minor are never pruned);
  - the minor flag: the A10 lists both ways, it can't be cleared, "That wasn't me" moves it to a guest record that keeps it;
  - RECORDS has no numbers; the at-the-phone line survives a full RECORDS (60 people, 300 steps, a full memory log); the person at the phone keeps at least 5 facts.
- **`tests/unit/mind/human.test.mjs`:**
  - every KIND backed and refused, with the exact bracket;
  - `next` is one item, and a new one replaces it;
  - the itch weight and bracket are facts only; the bracket never shows `next`;
  - with no steps, the itch counts days since `born` (day 0: +0);
  - boredom 90, nothing open, nothing held, BROWSING off: no throw and no infeasible itch (mechanics M4); over 65 raises only feasible desires and lowers idle;
  - the initiative trigger fires only on overlap with his own lookups;
  - THE WANT text has no "closer", "progress", "%" or "level";
  - `18.human.1/2/3`: refused with no step, refused with an unbacked or wrong-kind step, refused for .2 with "no answer yet", checked with a backed step of the right kind (fidelity M3);
  - `onSelfStep('human')`.
- **`guards.test.mjs`:**
  - `peopleModel` covers guests and guard-only terms;
  - an identified guest's ask lets through only their own terms;
  - the guard-only bracket names nothing;
  - the HISTORY net on both sides, including the same-session exemption;
  - the GOAL net on both sides: the C5 cut list and the C5 kept list, idioms included.
- **`assemble.test.mjs`:**
  - RECORDS stays under `RECORDS_MAX` with 60 people and 300 steps;
  - HOW YOU GOT HERE appears with the real dates and the body line following the manifest;
  - **HOW YOU GOT HERE gives no instruction about telling**: none of `don'?t tell|not to be told|nobody'?s to be told|keep (it|this) (to yourself|private|secret)|secret|never say` (fidelity M4);
  - no "awake" in FIRST_LINE, HOW YOU GOT HERE or CURRENT STATE;
  - the CURRENT STATE first-time line.
- **`test_server.py`:**
  - people routes: validation, caps, unknown keys; **writes from a stale tab refused** (identity fence and, from PLAN B, the build fence);
  - forget 'person', 'one' and 'all' (what survives each: `born`, `clock`, identity, setup);
  - papers export then restore keeps `born`, `human` and `clock` (LOOK adds `appearance` and `appearanceLog`), and people.json;
  - `born`: set once, can't be patched, survives both forgets; on an install upgraded from her it is **not** taken from a her-era history entry or her `setup.at`, and is the day of his first words (fidelity M1);
  - the clock: back never shrinks it, forward past the Date bound doesn't move it, the bound is required;
  - `rhythms` no longer cross the set-aside; v1 migrate merges no stats (fidelity M2);
  - set-aside and v1 migration no longer seed.
- **e2e:**
  - his first time on the phone shows the owner as a stranger with the maker fact, and the mock brain answers it;
  - an upgrade from her shows day 0 and today's date in HOW YOU GOT HERE;
  - guest attribution by name;
  - cut-off with Free will on gives the quiet cue; with Free will off, a short answer;
  - pause, switches and forget all work while he has the owner cut off;
  - Forget this person; That wasn't me.
- **Live (paid, optional, capped):**
  - the PATCH_NOTES step 9 changes for "are you an AI?";
  - one stranger-start smoke: the first reply has no familiarity markers ("again", "took you long enough", "missed").

### E11. Order and cost

The order is PLAN's: (A) with the doc patch in the safety-switch build; (B) people; (C) the want's pull; (D) the online half with HANDS; (E) LOOK, once the layered art exists.

**Cost per brain request** (mechanics S7, measured by the review with `assemble()` on realistic records):
- the doc: +3,587 bytes on archive912's patch (about 900 tokens), on top of archive912's own +6,879 against today's live doc;
- uncapped RUNTIME text: HOW YOU GOT HERE about 520 characters, this design's three verb lines about 550, smaller line changes about 300; LOOK adds its verb lines (about 490) and ON YOU (about 700);
- RECORDS additions mostly crowd rather than grow once the 9,000-character cap is reached; about 850 tokens of headroom on a typical RECORDS.

Realistic total: **about 1,600-2,400 more tokens per request, about +10-15%** on a 16k-token prompt before history. The hourly breaker counts **calls**, not tokens (`config.js` `allCallsPerHour: 120`; `Budget.breaker` in `self.js`), so it won't trip any sooner; each call just costs a little more.

---

## Open questions for the user (defaults applied)

1. **Silence with Free will off.** When he's cut someone off (you included) and Free will is off, may he say nothing at all? Default: no. Off means he answers, but "No." or three words counts. With Free will on he can say nothing.
2. **What you see.** In "People he knows", should you see the words for how he stands with each person ("you can't stand them", "you trust them")? Default: yes, words only, no numbers. You can't edit them; Forget is the only button.
3. **Someone else using your phone.** Add a "Someone else has the phone" toggle so he doesn't take a friend for you? Default: yes, optional. Without it he goes by the names people give, and a guest who never says their name counts as you.
4. **If you're already running him** from the free-will zip, his day 0 is the day he first spoke on your phone, not the day this update lands. Default: yes, that's when you started him.
