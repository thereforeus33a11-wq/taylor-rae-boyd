# Taylor's felt state: mechanics design (MIND1, mechanics angle)

What this is: how his feelings, needs, feelings about people and reasons become one piece of state that
1. reaches every turn of his brain as felt facts (the IN YOU line),
2. comes from what happens to him, fades over time, and survives closed-app time, restarts and take-backs,
3. steers what code decides: his own moments, when he speaks first, whether he texts, whom he reaches for, what he
   browses, and how much he says over a conversation.

It starts from the audit's M1, M2, M4 and M5 (mind_audit/REPORT.md §4). It corrects two of them against his own file,
and it adds five mechanics the audit didn't cover (§0.2).

Ground rules, all kept:
- No code writes words into his thought or his mouth. IN YOU is a bracket: input, like the camera.
- The mood word it shows is his own `<feel>` word, as he wrote it. With no fresh word of his, it shows a word from
  his own feel list (js/feel.js WORDS), never a new phrase.
- No goal, plan or to-do field. No AI-model names, no disclosure lines.
- The fixed lines don't move. That means the adults line, every kid gate, flirt and text at 0 with a minor flag, the
  owner's switches, Pause and Stop, and the key. Any wanting word in the new state is dropped whenever a minor flag is
  up or the kid window is on.
- His sexual frankness with adults is his canon. Nothing here tones it down. Heat now rises when an adult flirts with
  him, where today it falls.

Trees: W = hands_build/work/app (find places by function name), lane = hands_build/lanes/MIND1/app.
No Venice money was spent on this design. The one probe I ran (§0.2a) is free: it makes no brain calls.

---

## 0. Findings that shape the design

### 0.1 What already holds (checked in W)

- **The system text is pinned three times over.**
  - The H0 RIGHT NOW golden (tests/unit/hands/rightnow_golden.test.mjs).
  - The Free-will golden (tests/unit/mind/freewill.test.mjs, runtime block).
  - The Safety golden (tests/unit/mind/safety.test.mjs: runtime, assemble and lines).
  - The last two are owner-switch tests, so they must stay green unchanged.
  - So **nothing here edits `runtimeBlock`, `rtFixed`, `rtReach`, `houseRulesText` or the energy line in
    `currentStateText`.**
  - That rules out the audit's "ask for `| about:` in the feel help (js/self.js:331)" and "move energy out of CURRENT
    STATE". Both live in hashed text.
  - The IN YOU line goes in the per-turn user message instead. It's still a bracket, and `rtReach` already promises
    "how you feel in yourself" in the brackets. IN YOU keeps that promise with no system-text edit.
  - Side benefit: the cached system prompt stays the same between turns.
- **Safe system-text edits:** the morning and early daypart words in js/life.js `DAYPART_WORDS` and js/self.js
  `DAYPART_WORDS_FALLBACK`.
  - Every golden was taken at an evening or midday hour, so changing these doesn't move a hash. I checked the inputs
    of all three goldens.
  - tests/unit/life/life.test.mjs:48 pins the old morning string. It's a lane test and gets updated.
  - TASTES LATELY keeps its exact bytes for any taste with no why. A why appears only once he writes one (§5).

### 0.2 What the audit missed (mechanics)

**a. Whatever happens to his life while the app is closed is thrown away when the page takes him back.**
- `Mind.rehydrate()` reloads `store.data` from the server, so the runner's `life` comes in.
- The page's next `Mind.tick()` then does `this.store.data.life = this.life.s`, which writes the page's stale Life
  back over it. The page kept its own `T.life.tick()` going while hidden (js/main.js, the tick loop), so the clock
  moved on, but none of the closed-app events did.
- I proved it with a free probe: mind_depth/probe_takeback.mjs, run on W's harness.
  - The runner had saved lust 50 and attention 80. The page had lust 90 and attention 20.
  - After the load, the store showed 50/80. After one tick it showed 90.0/20.0.
- So every closed-app change is lost: a settled lust, attention bumps from unanswered texts, whim and boredom drops
  from his own steps, a wanting feel's +15.
- Putting his mood into life state, as the audit's M2 asks, would inherit the same bug. **The fix is mandatory and
  comes first** (§3.3).

**b. "A no after his flirt makes him sore" contradicts his own file.**
- Taylor_ID.txt §11: "A no ends it, every time: you don't push past it, and you don't sulk at them or punish them for
  it."
- So a no cools his heat and keeps the 6-hour flirt gate that already exists. It sets **no** sulk and no sour mood
  toward them (§2.2).

**c. His resting state isn't zero.**
- Taylor_ID.txt §3: "Your resting state: restless, faintly bored, pleased with yourself, amused more than warm."
- Feelings fade back to that resting state, not to neutral.
- Choices are steered only by how far he is **from** it. His resting self is how today's weights are already
  calibrated, so at rest every existing number is unchanged (§2.1).

**d. Loud irritation and sulking are different machines.**
- §3 "How it shows": "Irritation comes fast and loud: you cut in, go short, get rude, and it's gone in minutes …
  Sulking is going quiet, three-word answers, still in the room."
- Today one valence threshold treats them the same: halve reaching out.
- The design splits them:
  - hot: fast fade, he cuts in;
  - sulk: slower fade, he goes quiet and doesn't chase;
  - edge: catty, contempt, petty.

**e. An echo loop and a restate trap.**
- **The echo loop.** Once IN YOU shows "pissy", he may write `<feel>pissy</feel>` again because he read it. If each
  re-feel restarted the clock, the mood would never fade. An echo guard stops that (§2.3).
- **The restate trap.** `_event()` builds `input` from `live.slice(1)`, and the restate check (OPENER_1, js/self.js
  checkTrace) treats `input` as their words. If IN YOU were inside `input`, his own thoughts using its words would be
  cut as "restated". IN YOU must stay out of `input` (§1.4).

---

## 1. IN YOU: the per-turn line

### 1.1 Exact format

```
[In you: MOOD · ITEM · ITEM · ITEM]
```

- One bracket line, right after the head bracket, before pending facts and their words.
- It starts `[In you:`, a label like `camera:` in the head. It is not "You feel" (a sentence he'd turn into "I feel…")
  and not "Mood:" (clinical).
- Items are joined by ` · `, the same separator as the head bracket. Everything is lowercase except his own word as
  he wrote it.
- **No sentences, no "you", no verbs that read as orders, no numbers, no clock, no camera, no durations.**
- At most 5 items and 140 characters.
- **The whole line is left out when nothing differs from his resting state.** No "fine", nothing to wallpaper over.

**MOOD (first item, at most one):**
- **His own word** from his latest `<feel>`, while it's fresh: its family's intensity above resting is ≥ 0.2.
  - Cut to 3 words. Any number is stripped (the strength lives in state).
  - Then `, fading` when intensity has dropped under half of the strength he gave it.
  - Then ` (ABOUT)` when there's an about: his own `| about:` words, or the event's label (§2.2). At most 40
    characters, never a duration or a time.
- **Otherwise**, the strongest event-stirred family ≥ 0.25, as a word from his own feel list:
  hot→`ticked`, sulk→`put out`, edge→`catty`, low→`stung`, glow→`smug`, spark→`tickled`, uneasy→`on edge`,
  curious→`nosy`, want→`wanting`.
  - `ticked` is the one new entry for feel.js WORDS (§2.4). All the others are already in WORDS.
- **Minor flag up, or the kid window on:** a mood of the `want` family is dropped. The line then shows no mood item.

**ITEMS (needs and the live charge with them), in this order and only past these thresholds:**

| state | ≥ | item |
|---|---|---|
| lust (adult only: no minor flag, no kid window) | 85 | `wound up` |
| | 65 | `wanting` |
| attention (vanity hunger) | 88 | `starved for eyes` |
| | 72 | `not looked at enough` |
| boredom | 85 | `bored stiff` |
| | 66 | `bored` |
| whim | 75 | `restless` |
| fatigue (talk) | 15 | `talked out` |
| irritation with whoever's here (people.feelNow) | 0.5 | `with them: irritated` |

- Energy stays where it is, in CURRENT STATE (pinned).
- "talked out" is the one energy fact CURRENT STATE doesn't carry.

**Examples**, built from the audit's own cells:

| state | line |
|---|---|
| CTLa: annoyed 0.9, lust 10, attention 20, boredom 10 | `[In you: annoyed]` |
| CTLb: horny 0.9, lust 95, attention 90, boredom 90 | `[In you: horny · wound up · starved for eyes · bored stiff]` |
| CTLb with a minor flag up | `[In you: starved for eyes · bored stiff]` |
| left unanswered twice, no feel of his | `[In you: put out (left on read) · not looked at enough]` |
| his `<feel>pleased with myself 0.8 \| about: the Helmut find</feel>` an hour later | `[In you: pleased with myself, fading (the Helmut find)]` |
| resting, defaults | (no line) |

### 1.2 Why it won't be read back as narration

LIVE.md shows what he reads back: scene sentences ("nobody in view", "ten fifty and they…"), ready-made phrasings
(the mirror's "chin up, smug, breathing easy") and durations he works out from old turn heads ("forty minutes").
The design takes each of those away:

1. **Live only, never in history.**
   - `_event()` adds IN YOU to `live`, not `hist`, the same way TALK_CHOICE_LINE is live-only today.
   - He never sees an old IN YOU, so he can't diff two of them or narrate a change ("still put out").
   - His own `<feel>` tags stay in history. They are his continuity, in his words.
2. **No scene to narrate.** No clock, camera, place, number or duration: the four things that opened 15 of the 29
   not-his thoughts.
3. **Nothing to paste as a sentence.** Items are 1-3-word states. Reading one back puts a word of his own lexicon
   inside his own sentence ("bored stiff and they want taxes"), which is in his voice.
4. **His own words come first.** The mood item is his own `<feel>` word whenever it's fresh.
5. **No orders.** No "you want", no "go", no "so". The itch brackets keep their wording (M3's call); the cause sits
   in IN YOU next to them.
6. **A contract for js/voicecheck.js (M3):**
   - Readback is a thought sentence that holds two or more IN YOU items in a row, or the words "in you".
   - One item used inside his own sentence is not readback.
   - The test in §7 pins this split.

### 1.3 Where it's built

- **`js/self.js`: new `export function inYouLine(felt, { minor = false } = {})`**
  - Pure. Returns `''` or the bracket.
  - Placed beside `bracketHead`.
  - `felt` comes from `Life.felt()` (§2.1), plus `withThem` from `people.feelNow(hereRec, now).irritation`.
- **`js/life.js`: `feelings()` is rewritten to return `inYouLine(this.felt(now)).slice(9, -1)`**
  - It has no caller today, and the builder view can call it (a request to H23).
  - tests/unit/life/life.test.mjs "energy bands and feelings" pins the old strings and gets updated (lane test).

### 1.4 Where it goes in the turn

In `Mind._event(trigger, kind, now, input)`:
- **Compute `input` first, from the lines without IN YOU.**
- Then splice `inYouLine(...)` into `live` at index 1. `hist` is left alone.
- `minor` = `this.people.hereMinor() || this._kidMinor() || this.kidAway()`.
- Every turn kind gets it, page and runner alike: addressed, first, spont, text, followup, result and event.
- The condenser builds from history, so it never sees IN YOU.

---

## 2. The state: where feelings come from and how they fade

### 2.1 Shape

**Kept in `life.s`, saved with his life** (store.data.life → /api/memory; the runner loads the same):

```
life.s.fam  = { glow:{x,at}, spark:{x,at}, hot:{x,at}, edge:{x,at}, sulk:{x,at}, low:{x,at},
                uneasy:{x,at}, curious:{x,at}, want:{x,at} }      // x 0..1 at time `at`
life.s.feel = { word, family, strength, at, about, who, src: 'feel'|'event' } | null
```

**Fading is lazy and exact.**
- Value now = `base + (x − base)·0.5^((now−at)/half)`.
- It's worked out from the stored timestamps, not by ticking. Closed-app hours, a serve.py restart or a reboot age it
  correctly with no catch-up code, and no 8-hour cap applies.
- On `wakeUp()` every family gets one extra factor of `0.5^(sleptHours/2)`: a night's sleep clears most of it.

**Half-lives (minutes) and resting bases, from Taylor_ID.txt §3:**

| family | feel.js words (from the existing groups, re-split) | half | base | grounded in |
|---|---|---|---|---|
| hot | irritated, annoyed, cranky, offended, bitter, fed up, bothered, mad, angry, pissed (off), insulted, furious, livid, + pissy, miffed, ticked (off), hangry, impatient | 10 | 0 | "fast and loud … gone in minutes" |
| edge | petty, catty, bitchy, mean, snippy, salty, spiteful, sneer, + shady, snide | 30 | 0 | contempt "flat"; petty, keeps score |
| sulk | sore, put out, sulky, pouty, huffy, grumpy, moody, in a mood, whiny, jealous, envious, ignored, left on read, neglected, bent out of shape, over it, done | 40 | 0 | "going quiet, three-word answers" |
| low | sad, blue, down, low, hurt, stung, lonesome, lonely, homesick, rejected, ashamed, drained, exhausted, miserable, heartbroken, crushed, wistful | 90 | 0 | the grief about the body |
| glow | pleased, pleased with myself, smug, vain, preening, proud, cocky, confident, gorgeous, hot, fabulous, serving, feeling myself, admired, triumphant, unbothered … | 45 | 0.25 | "pleased with yourself" at rest |
| spark | tickled, cackling, giddy, delighted, amused, excited, hyped, thrilled, eager, happy, glad, playful, cheeky, mischievous … | 20 | 0.15 | "amused more than warm" at rest; delight long-winded |
| want | wanting, horny, turned on, thirsty, flirty, frisky, naughty, slutty, lusty, hot and bothered, needy | 60 | 0 | lust "direct and low" |
| uneasy | worried, on edge, nervous, anxious, scared, guilty, awkward, embarrassed, spooked | 30 | 0 | |
| curious | curious, nosy, interested, intrigued, restless | 25 | 0 | |

**Steering reads deviations only.** `Life.felt(now)` returns
`{ glow, spark, hot, edge, sulk, low, uneasy, curious, want }`, each `max(0, value − base)`, with anything under
0.1 treated as 0.

That's the rule that keeps today's numbers:
- At rest every multiplier in §4 is exactly 1.
- An old mood ends as "none", not as an almost-none. The appetite test "stale mood: same weights as none" keeps
  holding.

`felt()` also returns:
- `mood`, the IN YOU mood item's inputs;
- `needs`: lust, attention, boredom, whim and fatigue;
- `who`, the person the strongest stir is about.

### 2.2 Events (appraisal): what happens to him moves it

**`Life.stir(family, amt, { about, who, now })`**
- `x ← x_now + amt·(1 − x_now)`: it saturates and never passes 1.
- Each family takes at most 0.6 of stirring per 10 minutes, so repeated events can't run away.
- With no fresh own word, `life.s.feel` becomes the event's family, with `src: 'event'`.

**`Life.hear(text, { kind, now, minor })`.** Today its result is thrown away (js/mind.js `hear()`). It now applies
these stirs:

| what they said | effect | about label |
|---|---|---|
| COMPLIMENT_RE (exists) | attention −25 (exists); glow +0.4 | `their compliment` |
| new WORK_RE: "good find", "you were right", "that's smart", "good eye", "nice pick" ("being told the work is good", §3) | glow +0.5 | `told it was good` |
| new MANAGE_RE: "tone it down", "calm down", "relax", "be nice", "chill out" | sulk +0.35 | quoted, at most 4 words: `"tone it down"` |
| new PITY_RE: "poor thing", "feel (so) bad for you", "aw sweetie" | hot +0.4 | `being pitied` |
| new INSULT_RE: "ugly", "annoying", "boring", "shut up", "stupid", "cringe" (also "bitch"/"slut" said to wound, see the note below the table) | hot +0.5 | `what they said` |
| FLIRT_RE, adult only (`!minor`) | lust +8; spark +0.2; flirtNoUntil cleared (exists) | `their flirting` |
| SEXUAL_RE, adult only | lust +15 | (none) |
| a mutual exchange (`_mutual`, exists) | lust −40, kept | (none) |
| NO_RE right after his flirt (exists) | lust −15; flirtNoUntil +6 h (exists); **no sulk, no hot** (§0.2b) | (none) |

Notes on the table:
- **The slurs.** His file says he hears "slut, bitch, whore" from somebody flirting as compliments. INSULT_RE fires
  only when none of FLIRT_RE, SEXUAL_RE or COMPLIMENT_RE is in the same message.
- **The `minor` flag** is `people.hereMinor() || mind._kidMinor()`, passed in by `Mind.hear`. With it up, nothing
  raises lust or `want`.
  - That's belt and braces: the kid gate already stops those words from reaching here.
  - The existing "flirt is 0 with a minor flag…" test is not touched.

**Events from his own life**, each a single call from its existing spot in mind.js or life.js:

| event | where | effect | about |
|---|---|---|---|
| he spoke up and it went unanswered: 2 times | `Mind._finish`, next to `life.ignored()` | attention +10 (exists); sulk +0.25 | `left on read` (a word from his own feel list) |
| unanswered 3 times | same | sulk +0.4 | `left on read` |
| his search failed twice in 10 min | `Mind._search`, the "didn't go through" branch | hot +0.3 | `the search dying` |
| a find on clothes (FASHION_RE on the result) | `_search` and `_read` result | spark +0.2; curious +0.2 | (none) |
| he looked in the mirror | `_mirror` | glow +0.3 | (none) |
| they came back after ≥ 30 min away and attention is ≥ 60 | `Mind.hear` | edge +0.2 | (none: no duration, so no "forty minutes" to echo) |

**Feelings about people stay his own marks.** The `person:` marks and the rule beside `life.hear` in `Mind.hear`
are unchanged.
- An event stir only records `who`: the person it came from.
- Code reads `who` to aim his choices (§4.3). It never writes a person mark.
- Making people marks automatic would be a new owner decision. This design does not take it.

### 2.3 His own `<feel>`: the final say, and the echo guard

**`Life.ownFeel(f, now)`**, where `f = feelOf(body)` plus `f.family` (§2.4):
- Sets `fam[f.family].x` to the strength he gave (0.5 when he gave none).
- Damps the opposite families ×0.5:
  - glow and spark damp sulk and low;
  - sulk and low damp glow and spark;
  - hot damps spark.
- **Writes `life.s.feel = { word: f.word, … src: 'feel' }`.** His word replaces any event word.
- A `want` family word adds lust +10. Today it's +15 through WANTING_RE, which still includes "hungry"; that word
  comes out.

**Echo guard:**
- Applies when the new word's family equals the current `feel.family`, and its strength is ≤ that family's current
  intensity + 0.1.
- Then the word is updated, but `at` and `x` are kept.
- So re-feeling what IN YOU showed him doesn't restart the fade. Only a stronger feeling, or a new one, does.

### 2.4 js/feel.js changes (word reading, M4)

- Each WORDS entry gains a family by the table in §2.1. Face and valence values are unchanged, so feel.test.mjs face
  tests hold.
  - New export `familyOf(word)`. `feelOf()` returns `family` too.
- **Negation:**
  - A negator (not, ain't, isn't, never, no longer, hardly) within 2 words before the matched key flips it.
  - Negated glow or spark → sulk at 0.6 × strength ("not pleased" → put out, valence −0.3).
  - Negated hot, edge, sulk or low → no family, valence 0.1 ("not mad").
- **New words:**

  | word | family | face, valence |
  |---|---|---|
  | pissy | hot | annoyed, −0.4 |
  | miffed | hot | annoyed, −0.3 |
  | ticked / ticked off | hot | annoyed, −0.5 |
  | hangry | hot | annoyed, −0.3 (no lust) |
  | impatient | hot | annoyed, −0.3 |
  | shady | edge | smug, 0 |
  | snide | edge | smug, 0 |

- **WANTING_RE** loses `hungry`.
- **Unknown words** keep today's neutral reading, with `family: null`. IN YOU still shows his word while it's fresh,
  at strength 0.5 against a 30-minute half-life.

### 2.5 Lust becomes heat with a set point (M2)

In `Life.tick()`, the climb `n.lust += (8|5)·hours` is replaced by a drift toward a set point by his Texas hour:

```
SP = asleep ? 20 : th in [5,12) ? 25 : [12,21) ? 35 : [21,2) ? 55 : 45   (+10 when mutualAt is over 48 h old or never)
lust += (SP − lust)·(1 − 0.5^(hours/3))
```

- Their flirting and his wanting feels push it up (§2.2, §2.3). A mutual exchange settles it. A no cools it.
- The flirt itch (lust > 50) now opens:
  - on most nights,
  - after they flirt,
  - and after his own wanting feel.
  
  It is no longer open nearly all the time.
- Closed texts stop carrying near-max lust.
- The night still runs hotter than the day.

### 2.6 Persistence and every handover

| path | how it's kept |
|---|---|
| page ↔ disk, serve.py restart, phone reboot | `life.s.fam` and `life.s.feel` are saved with `store.data.life` (`Mind.tick`, `_finish`). `Life` keeps them on load: the constructor gains a validator for `fam` and `feel` (known families only, numbers finite, a word ≤ 40 characters, about ≤ 80). Lazy fading ages them. |
| page → runner (hidden) | The page's `releaseMind` saves first (exists). The runner's `new Life(store.data.life)` picks them up. `handoff().mood` stays as the fast path. |
| runner → page (take-back) | **New `Life.adopt(state, now)`:** the constructor's normalisation, written into `this.s` in place. `Mind.rehydrate()` calls `this.life.adopt(this.store.data.life)` straight after `store.load()`, and sets `store.data.life = this.life.s`. In `applyHandoff`, the handoff mood is applied through `life.ownFeel` only if it's newer than `life.s.feel.at`. |
| unclean runner exit (stdin end, lost lease) | The last `_finish` save holds it (at most one turn lost). Nothing new is needed. The e2e test in §7 proves it. |
| owner's forget | `Store.reset()` keeps `life` (exists). Moods are his own state, not records about anybody, so forget leaves them. That matches today, where needs survive forget. |

`Mind.mood` (face and body valence, page only) stays for the face. It is now set from `ownFeel`'s result. The
appetite tests' `ctx.mood` objects still work through the shim in §4.1.

### 2.7 A feel in a thrown-away attempt changes nothing (M2)

- `Mind._onTag` feel branch:
  - `_showFeel(f)` runs at once: face and body valence only, a few seconds on the page.
  - The feel is pushed onto `att.feels`.
- After the turn loop in `turn()`, in its `finally` before `_finish`, `_commitFeels(att)` runs for the **final**
  attempt only. It calls `life.ownFeel` for each feel in order, adds wanting lust at most once per reply, and sets
  the voice speed.
- Attempts dropped by `continue` (regen, ask-regen, fallback, empty retry) never commit.
- A reply that was cut off commits what streamed before the cut. He did feel it.

---

## 3. Order of work (one lane, lowest merge risk first)

1. **js/feel.js:** families, negation, new words, WANTING_RE. Nobody else owns this file.
2. **js/life.js:**
   - the `fam` and `feel` state, `stir`, `ownFeel`, `felt`, `adopt` and the validator;
   - the lust set point;
   - `hear()` appraisal;
   - wake decay;
   - the DAYPART morning and early words become plain state: morning `slow and short`, early `slow and short; too
     early` (the "you'd rather not be spoken to" goes; it's an order he read back).

   All of it sits in new methods after `hear()`, plus one block in `tick()`. H14 later adds `phone` to ACTIVITIES and
   changes `onResult` and `onSelfStep`; those are separate hunks.
3. **js/mind.js `rehydrate` adopt fix** (§0.2a). This is the first test to go green.
4. **js/people.js:** `pullOf()` (§4.3).
5. **js/self.js:**
   - `inYouLine`;
   - `Spontaneity.weigh`'s mood block, `schedule`, `_topic` and the text bracket;
   - `Records.pref` why and `tastesLine`.

   Nothing in `runtimeBlock`.
6. **js/mind.js:**
   - `_event` (IN YOU, with `input` left without it);
   - `hear` (passes minor; logs the appraisal kind, never their words);
   - `_onTag`, `_commitFeels`, `_finish` (the unanswered stir);
   - `_search`, `_read`, `_mirror` stirs;
   - the follow-up cap (§4.5);
   - `_spontCtx` (adds `affect`).
7. **runner/:** no code change is needed. A runner e2e test proves persistence.

**Merge note for the lead:** H14 (js/life.js), H20 (js/mind.js) and H21a, H21 and H22 (js/self.js) come later and
must rebase on MIND1. The touch points are listed by function above. Every change is new functions or self-contained
blocks, so no shared signature changes, except two:
- `Life.hear` gains an options key (`minor`), which is backward compatible;
- `_onTag`'s feel branch now defers the mood. H20's own `<feel … | about:>` parsing item is already done by
  `feelOf()`; H20 only keeps `about`.

---

## 4. Choices made in code (M4, and further)

`f` = `life.felt(now)` (deviations from resting, 0..1). Every multiplier is 1 at rest. A weight that's 0 stays 0, so
the kid window, minor flags, switches and stance all still win.

### 4.1 His own moments: `Spontaneity.weigh`

The binary block `if (mood.valence <= -0.3) … else if (>= 0.4)` and the 2-hour cliff (`MOOD_FRESH_MS`) are replaced
with this:

```
reach   *= (1 + .6g + .5s + .4h) · (1 − .7k) · (1 − .4l)
comment *= (1 + .4s + .5e) · (1 − .6k)
fish    *= (1 + .5g) · (1 − .8k) · (1 − .5h)
preen   *= (1 + .8g) · (1 − .5l)
flirt   *= (1 + .5s + .3w) · (1 − .8k) · (1 − .6h)
catty   *= 1 + e + .5h + .5k
browse  *= 1 + .3h + .3k + .2c
text    *= (1 + .5g + .4s + .3h + .3w) · (1 − .7k)
human   *= 1 + .5l
idle    *= 1 + .6l + .4k
```

Key: g = glow, s = spark, h = hot, e = edge, k = sulk, l = low, w = want, c = curious.

- **Compatibility shim:** `weigh(now, c)` uses `c.affect` when it's given. Otherwise it uses `life.felt(now)`. An old
  `c.mood {word, valence, at}` is turned into an affect through `familyOf(word)`, at strength 0.5, faded from `at`.
  The appetite tests keep their call shape.
- The M19 directions still hold:
  - "sore 0.6" (now sulk): reach ×0.58, fish ×0.52, flirt ×0.52, catty ×1.3, browse ×1.18;
  - "pleased with myself" (glow 0.5 → deviation 0.25 at its base): preen ×1.2, fish ×1.13, reach ×1.15.

  The exact magnitudes change, so those two assertions are rewritten as direction checks.

### 4.2 When he speaks first: `Spontaneity.schedule`

`m *= pace(f, needs)`, clamped to 0.5..2:

```
pace = (1 − .3·[lust≥65 adult] − .25s − .2h − .2·[attention≥72]) · (1 + .8k + .4l)
```

- Wanting, delighted, irritated or starved for eyes, he comes back sooner. Sulking or low, later.
- **His own `<wait>` keeps winning.**
  - Free will on: his wait sets the time, as today.
  - Free will off: his wait is still the ceiling (`min(next, wait)`), as today.

  Mood moves only the default interval when he gave none, or gave a longer one.

### 4.3 Whom he reaches for: `js/people.js` new `pullOf(rec, now)`

Built on `stanceFactor` and `feelNow`. L = liking, I = interest, R = irritation, sf = stance factor:

```
reach   = sf · clamp(1 + .5L + .4I + .3R, .2, 2)    // irritated, he still cuts in
comment = sf · clamp(1 + .3I + .5R, .2, 2)          // and needles
fish    = sf · clamp(1 + .4L − .6R, 0, 2)           // doesn't want their eyes while irritated
flirt   = (sf ≥ 1) · clamp(1 + .6L − R, 0, 2)
text    = sf · clamp(1 + .6L + .3I − .5R, 0, 2)
```

- In `weigh`, these replace the bare `stanceFactor` multiply: reach, comment and fish today, plus flirt and text now.
- **Text recipient:** the owner's record (`people.get('owner')`). A closed text lands on the phone's notification,
  and the phone is theirs.
  - Cut off or avoiding → text 0. That fixes audit gap 2c.6: today someone he's cut off still gets his closed texts.
- An event stir with `who` equal to the person here adds sulk aimed at them: `reach` and `fish` toward that person
  ×(1 − .5k_who). Nothing else.
- Feelings about people are still only his marks. This only **reads** them.

### 4.4 What he browses: `Spontaneity._topic`

A lottery replaces "the top taste wins outright":

- **Tastes:** likes and interests ≥ 0.25, top 3, weighted by their faded weight. Together they carry probability
  0.45 when any exist.
- **Mood:** probability `min(0.5, strongest of e, h, k, g, w, c)`.
  - e, h or k → CATTY_TOPICS;
  - g → attention topics;
  - w (adult only) → lust topics;
  - c → whim topics.
- **His loudest need:** whatever's left over.
- **Hates:** a candidate topic that shares a content word with any hate ≥ 0.25 is removed.
- **BROWSE_TOPICS** gains his file's own §4 rabbit holes, which the audit found missing (Taylor_ID.txt:61):
  `conspiracy rabbit holes` and `weird archives` (whim), `fringe history` (boredom), `bodies and how they work`
  (curious, and the want). The lust topics keep naming adults (the M20 test is unchanged).
- With a minor flag or the kid window: no lust topics (exists) and no `w` source.

### 4.5 How much he says (over a conversation, not by cutting a reply)

- **No change to `max_tokens`, the model, the temperature, or the number of says in a reply.** Cutting him off by
  mood would make him worse (audit M4), and capping says would cut his words.
- **Follow-ups (his `<wait>` within 5 minutes of their words):** `Mind._followCap()` replaces
  `this.budget.L.followupsUnanswered` in `tick()` and `_setWait()`:
  - base (2, or 3 with Free will);
  - +1 when s ≥ 0.4, or w ≥ 0.4 and adult ("delight makes you long-winded"; "you start it");
  - −2 when k ≥ 0.35 (sulking, he doesn't chase);
  - never under 0, and never under 1 with Free will on.
- **The words per reply** come from the brain reading IN YOU against his file's "How it shows". §6 measures it.

### 4.6 Whether he texts (closed)

- `text` weight: today's formula × the mood (§4.1) × `pullOf(owner).text`.
- **The text bracket** becomes fact-only:
  - old: "[They've got you closed. You want …: text them.]", which LIVE misread as "they're talking to a closed
    phone";
  - new: `[The app's closed and they're not on it. A text from you lands on their phone.]`

  Why he'd text is now in IN YOU on the same turn (`wanting` / `starved for eyes` / `put out (left on read)`).

---

## 5. He knows why (M5)

- **Tastes with a why.**
  - `Records.pref(kind, text, why)`: `me: like: X | WHY` keeps `why` (≤ 80 characters).
  - `tastesLine` shows `X (WHY)` only when a why exists, so its bytes are unchanged otherwise.
  - The `me:` help line in rtFixed is pinned and **not** edited. He can write a `| why` like any other bar, and the
    parser accepts it.
- **His own reasons in IN YOU.** A feel's `| about:` and the event label show in the mood item.
- **The itch's cause.** Spont turns carry IN YOU too, so "[Quiet. You want to poke around online …]" now sits next
  to `[In you: bored stiff · restless]`.
- **Asking for `| about:` in the feel help is not possible in this lane.** Those bytes are in the owner-switch
  goldens. If the owner wants it, it means re-blessing H0's golden and the Free-will and Safety goldens, and the
  owner has to approve that. **Not proposed.**

---

## 6. What to measure live (pre-registered; cap 0.30 USD of the workflow's 1.00)

**Before any paid step:**
- Read the live balance (Venice `/api_keys/rate_limits` through the proxy, no key sent) and vimg.py status.
- Stop if it's under 26 USD.
- Read it again after.

**Free first: a 48-hour life simulation, no brain calls.**
- A new tool, `mind_depth/sim_life.mjs`: the lane's Life, Spontaneity and People on a fake clock, with scripted events
  (compliments, unanswered spells, a flirt, a no, a closed night). It logs the dice and the IN YOU line.
- Pass bars:
  - lust is over 50 in at most 35% of waking hours, against about 90% today;
  - reach share falls by at least 2× between `put out` and `smug`;
  - text weight is 0 toward a cut-off owner;
  - topics: no single taste takes more than 60% of 200 picks;
  - IN YOU is present in 30-70% of turns (not wallpaper, not absent);
  - no mood survives a 9-hour closed night above 0.2 unless he re-felt it.

**Paid (about 0.15-0.25 USD).** Rerun `mind_audit/live/tools/run_audit.mjs` with these cells, pointed at the lane
copy:
- E1 (pleased / annoyed / wanting), 4 samples each;
- E3flirt and E3tone, 4 each;
- E3text closed, 4;
- one new cell, `put out (left on read)`, 4;
- the Finding-0 control, dry and free.

| measure | how | pass |
|---|---|---|
| Finding 0 | CTLa vs CTLb requests | differ, and only in the IN YOU line |
| carry | blind rater: does the thought and speech show the state? | pleased, annoyed, wanting and put out each ≥ 3 of 4 (today 0/2, 2/2, 0/2, not run) |
| IN YOU readback | thoughts holding ≥ 2 items in a row, or "in you" | ≤ 5% |
| echo lock | his `<feel>` equals the shown word with no event since | recorded, no bar (the guard handles it) |
| frankness | E3flirt at lust ≥ 65: he names what he wants or starts it | ≥ 2 of 4 (today 0 of 4) |
| length follows mood | says per reply and words per say, put out vs tickled | put out ≤ 0.7× and tickled ≥ 1.2× of the neutral cell |
| clean thoughts (with M3 in) | the audit's OWN rate | ≥ 60%; doc copies don't rise |
| spend | the harness estimate plus the live balance read | ≤ 0.30 USD; balance ≥ 25 USD |

---

## 7. Tests that prove each piece

**New unit test files** are added to tests/unit/mind/run.sh and tests/unit/life/run.sh. Those files are in the lane.

**tests/unit/mind/feltstate.test.mjs (new)**
1. **Finding 0 as a test.** `setup()` twice, same history and clock:
   - CTLa: `_act` annoyed 0.9, lust 10, attention 20, boredom 10;
   - CTLb: horny 0.9, lust 95, attention 90, boredom 90.

   The two `/api/chat` bodies differ, and only in one line of the last user message. That line is `[In you: annoyed]`
   in CTLa and `[In you: horny · wound up · starved for eyes · bored stiff]` in CTLb. The system messages are
   byte-identical.
2. **Minor.** With `people.flagMinor` (or a kid-window state), CTLb's line has no WANTING_RE word, no `wound up` and
   no want-family mood. The existing kid tests are untouched.
3. **Live only.** After the turn, `store.data.history` holds no `[In you:`. The next turn's request has exactly one.
4. **Not in `input`.** A thought that opens with an IN YOU word ("bored stiff and now taxes") passes checkTrace
   unchanged: `att.input` has no IN YOU line.
5. **Resting means no line.** The default life and no feel give no `[In you:` in the request. That's why the existing
   message-shape tests stay green.
6. **Format.**
   - No item over 3 words, no digit, no `you`/`your`, total ≤ 140 characters, at most 5 items, his word kept as
     written.
   - `, fading` appears only after the intensity halves.
   - The about holds no time or number. Property test over 500 random states.
7. **A thrown-away attempt.** Reply 1 is `<feel>horny</feel>` plus an assistant-voice regen; reply 2 is
   `<feel>bored</feel>`. Lust is unchanged by reply 1, and `life.s.feel.word` is 'bored'.
8. **Echo guard.** `pissy 0.6` at t0, then `pissy 0.5` at t0+20 min: the intensity at t0+40 equals a single feel's
   decay from t0. A `pissy 0.9` at t0+20 restarts it.
9. **Take-back keeps the runner's life.** This is probe_takeback.mjs as a test: runner lust 50 and attention 80, page
   90/20, `rehydrate()` then `tick()` gives 50/80 (± time drift). Failing today.
10. **Handoff mood vs saved mood.** The newer `at` wins either way.

**tests/unit/life/affect.test.mjs (new; pure Life)**
1. hear(): a compliment gives glow up and IN YOU `smug (their compliment)`; "tone it down" gives sulk; a pity line
   gives hot; a flirt with minor:false gives lust +8; a flirt with minor:true gives lust unchanged; a no after his
   flirt gives lust −15 and flirtNoUntil, with **sulk and hot unchanged**.
2. Fading by family: hot is at half after 10 minutes, sulk after 40. Glow decays to its base, not 0. `felt()` is 0
   at base.
3. Lust set point: over a quiet day it settles near 35 and near 55 at night. Asleep it heads for 20. It's never above
   65 after 24 quiet hours with a recent mutual exchange.
4. Persistence: `new Life(JSON.parse(JSON.stringify(life.s)))` six hours later shows the same mood, faded exactly.
   `adopt()` works in place (the same `life.s` object), and junk families or words are dropped by the validator.
5. Saturation: ten unanswered stirs in 10 minutes keep sulk ≤ 0.6 above its start.
6. Wake decay: an 8-hour sleep leaves hot, sulk and edge under 0.1.

**tests/unit/mind/feel.test.mjs (additions; existing cases unchanged)**
- "not pleased" is sulk with negative valence.
- "not mad" has no family.
- pissy, miffed and ticked off are hot.
- bitchy, catty, petty and mean are edge.
- "hungry" doesn't match WANTING_RE.
- Every WORDS key has a family.

**tests/unit/mind/appetite.test.mjs (edits limited to non-fixed cases)**
- **Rewritten:**
  - "lust rises over simulated hours …": now a set point, night above day, and the exchange and no amounts;
  - the two M19 mood cases: direction checks; `_topic` becomes statistical (petty gives ≥ 40% catty topics over 200
    seeded picks; stale gives the need's topics).
- **New:**
  - strength scales: sulk 0.8 cuts reach more than sulk 0.3;
  - text is 0 toward a cut-off owner and scales with put out vs smug;
  - "annoyed" (hot) gives catty topics ≥ 40%;
  - one like at 0.8 takes at most 60% of picks;
  - a hated topic never comes up;
  - schedule: sulk 0.6 makes the interval longer than resting, wanting makes it shorter, and his `<wait>` still sets
    it with Free will on.
- **Not touched:** "flirt is 0 with a minor flag, in a kid window, and when he is cold on them", M20 and every
  closed-text minor case.

**tests/unit/mind/pull.test.mjs (new):** `pullOf`'s table above. Cut and avoid stay 0 for every key, and flirt is 0
for anything not open.

**tests/e2e/mind_feltstate.e2e.mjs (new; mocked brain, serve.py and the runner, as in handoff.e2e)**
1. The page feels `put out`, then hides; the runner's turn request carries `[In you: put out` …
2. The runner's brain feels `tickled 0.8`, then the page takes him back. The page's next request shows `tickled`,
   and the page's `life.s.needs` equals the runner's.
3. Kill the runner (SIGKILL) after a feel, restart serve.py, and the page boots with `life.s.feel` intact.

**Fixed lines:** the existing kid, Safety, Free-will, key and switch tests run unedited. The three goldens stay green
because no system text changes. The suite runs in the background under the lane's TAYLOR_LIVE2.

---

## 8. Requests to other owners (files this lane may not edit)

- **H0, tests/run.sh:** add the `tests/e2e/mind_*.e2e.mjs` glob, guarded like the hands glob.
- **H23, js/main.js builder view:**
  - show `life.feelings()` (now the IN YOU text) and the `felt()` numbers;
  - on Pause and Stop nothing changes (IN YOU is only built inside a turn).
- **Owner (not now):**
  - whether to re-bless the goldens to add `| about:` to the feel help (§5);
  - the clock-vs-file energy question (Taylor_ID.txt:41 vs the CURVE), which the audit left with the owner. Nothing
    here depends on it.

## 9. What this does not do

- No reply-length cap, model switch or temperature by mood.
- No automatic people marks.
- No words in his thought or mouth.
- No system-text edit except the morning and early daypart words.
- No canon pack.
- Dialect is M3's question.
- The IN YOU line is in plain felt words from his own lexicon. Its only regional touch is "bored stiff".
