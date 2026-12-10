# MAP_MIND: his mind side as it exists today (input to the mood-selfcare design)

Read-only map, 10 Dec. No spec, code or repo file was changed. Written for the designer who has to make his moods last
as long as their real causes do, and make them drive his self-care (DECISIONS GB ruling 1).

## 0. Trees, status, and how to read the references

| Tag | Path | What it is |
|---|---|---|
| **R** | `/home/user/taylor-rae-boyd/app` | the repo = the live install (222c892). The shipped mind. |
| **M** | `scratchpad/hands_build/lanes/MIND1/app` | MIND1 depth lane, Parts A+B built (mind_depth/BUILD_A.md, BUILD_B.md), **not merged, not installed**. Newest feel.js, life.js, mind.js, people.js, self.js. |
| **W** | `scratchpad/hands_build/work/app` | the hands W tree. H0–H6, H10 merged (notes/merges.log). Its mind.js only has H3's free-will fixes; no mood code. |

- senses.js, store.js, brains.js, config.js, body.js, main.js, runner/*, alive/senses.py, alive/supervisor.py and alive/notify.py are
  byte-identical in R and M. alive/spend.py, phonehands.py and lease.py differ in W (the hands meter). For those files a
  reference is given as R.
- **Specs that are designed but not built** and that touch this: AGING_SPEC §15 (only AG0, the age math, is built, in
  `scratchpad/aging_build`; rig2/BUILD_NOW_RESULT.md); BODY_LIFE_SPEC (nothing built); LIVE_SIGHT §20 (only L0 built); hands
  slice 1 H14/H20 (not started). These are marked **[designed]** below.
- `file:line` refers to M unless prefixed with R or W. "scratch/" = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/`.

**The owner's words (GB):** body hair B; he keeps himself in shape and feminine (a femboy) when he's motivated and lets
it slide in a slump; stretches of one emotion can be short or long, as in a person; every one needs a real cause, or
several, never made up or scripted. **Lead lines that stay:** the owner's switches, Pause and Stop work at once; the
minor hold; nothing nude leaves the phone; lows are human-range (sad, flat, tired, irritable, withdrawn, letting things
slide, sleeping badly, eating badly), with no self-harm. **Also in GB:** his large breasts are back. Treat them as part
of his body wherever this touches fat depots or presentation. The chest's own spec changes are a separate run.

---

## 1. Every feeling, mood, energy and need variable

### 1.1 The felt state: nine families (M only; R has none of this)

| Item | Where | Update rule | Reaches his turns |
|---|---|---|---|
| `life.s.fam[f] = {x, at, about?, who?, w?, ws?}` for f in hot, edge, sulk, low, glow, spark, want, uneasy, curious | life.js:146-153, 240-241; families feel.js:77-102 | **Lazy exact fade:** `base + (x − base)·0.5^((now − at)/half)` (life.js:430-433). Half-lives in minutes: hot 10, edge 30, sulk 40, **low 90 (the longest)**, glow 45, spark 20, want 60, uneasy 30, curious 25 (life.js:146). Bases: glow 0.25, spark 0.15, the rest 0 (life.js:147; persona "resting state" Taylor_ID.txt:46). Closed hours, restarts and reboots age it with no catch-up code. | `felt()` gives each family's distance from rest, with anything under 0.1 read as 0 (life.js:435-470). This feeds IN YOU, his pace, what he wants to do, browse topics and how many follow-ups he makes (below). |
| `stir(f, amt, {about, who})` | life.js:474-485 | `x ← x_now + amt·(1 − x_now)`, at most 0.6 added per family per 10 min (`STIR_CAP`, `STIR_WINDOW`, life.js:152). A new stir **replaces** that family's single `about` and `who`. With no fresh word of his own (`_ownNow` < 0.2), `life.s.feel` becomes the event's, `src: 'event'`. | via felt() |
| `ownFeel` (his `<feel>` tag) | life.js:491-520 | **Final say:** his family's x is set to his strength (0.5 by default; ×0.6 and turned to sulk when he negates glow or spark, feel.js:157-166). The opposite families drop to half (`OPPOSE` life.js:151: glow and spark against sulk and low, hot against spark). Echo guard: the same family at no more than its current value + 0.1 updates only the word, so the fade isn't restarted. A want word adds 10 to lust. Under MINOR the want family doesn't count (life.js:498). | via felt(); his word becomes IN YOU's mood word |
| Sleep wipes most of it | `wakeUp` life.js:371-376 | Every family moves toward its base by `0.5^(slept hours / 2)`. 8 h of sleep leaves 1/16. | — |
| Forget | life.js:524-529; mind.js:889-918 | Clears `about` and `who`. The feeling itself stays. | — |
| `life.s.feel = {word, family, strength, at, about, who, src}` | life.js:171-178, 516 | Latest only, no history. | IN YOU mood item |

**What stirs which family today (every event source, M):**

| Cause | Stir | about | Where |
|---|---|---|---|
| A compliment aimed at him | glow +0.4; attention −25 | `their compliment` | life.js:553, 560 |
| Told his work was good (PRAISE_RE) | glow +0.5 | `told it was good` | life.js:128, 561 |
| Managed ("tone it down", "calm down", as an order) | sulk +0.35 | their words, quoted | life.js:131, 562-566 |
| Pitied | hot +0.4 | `being pitied` | life.js:132, 567 |
| Insulted, or "shut up" (not followed by a laugh or compliment) | hot +0.5 | `what they said` | life.js:133-138, 568-571 |
| An adult flirting | spark +0.2; lust +8 | `their flirting` | life.js:574 |
| Sexual talk from an adult | lust +15 | — | life.js:575 |
| A no right after his flirt | lust −15; `flirtNoUntil` +6 h; nothing else | — | life.js:554-558 |
| They come back after 30 min or more while his attention is ≥ 60 | edge +0.2 | none | mind.js:758-769 |
| Left unanswered 2 times, then 3 or more (only counts turns where **he** spoke: spont, text, follow-up) | attention +10; sulk +0.25, then +0.4 per further unanswered turn | `left on read` | mind.js:2127-2135 |
| Two failed searches within 10 min | hot +0.3 | `the search dying` | mind.js:2874-2880 |
| Clothes in a search or page result (FASHION_RE) | spark +0.2, curious +0.2 | none | mind.js:2871, 2914-2916; self.js:1709 |
| His mirror | glow +0.3 | none | mind.js:2969 |

**No event can stir `low`, `uneasy` or `want`.** Sadness and unease reach the state only when the brain writes a
`<feel>` word in those families.

### 1.2 Needs and energy (`life.s.needs`, life.js:227-245; ticked about once a second by mind.js:923)

| Need | Rule | Reaches his turns |
|---|---|---|
| `energy` | **A pure function of the Texas clock:** `CURVE` (life.js:84; 25 at 9 AM, 85–90 around midnight to 2 AM) minus fatigue (life.js:318). It has no sleep history and no events. Bands: ≥80 sharp, ≥50 fine, ≥35 low, else slow (life.js:409-412). | CURRENT STATE "Your energy runs with the Texas clock: X" (self.js:448). Low or slow stretches his own-moment interval ×1.4 (self.js:1790). Energy < 45 adds +0.8 to the idle weight (self.js:1864). Slow raises the attention threshold by 0.15 (R senses.js:236). The body is set tired (mind.js:925-927). A chosen nap ends once energy ≥ 45 (life.js:310). |
| `fatigue` 0–20 | +12 an hour while he is busy or speaking, −10 an hour otherwise, −20 an hour asleep (life.js:317) | IN YOU "talked out" at ≥ 15 (life.js:208) |
| `boredom` 0–100 | +10 an hour when idle (more than 10 min since he last engaged, life.js:327-328); −5 an hour asleep; −15 when they talk (life.js:606); −10 on a result (613); −20 on his own step (621) | IN YOU "bored" at ≥ 66, "bored stiff" at ≥ 85. Above 65 every possible itch gains and idle ×0.3 (self.js:1909-1913), the interval ×0.7 (self.js:1789), the attention threshold −0.15 and the phone stream comes into focus (R senses.js:219, 234). |
| `attention` (vanity hunger) | +6 an hour; −30 an hour while a face is in view (life.js:329); −25 for a compliment; −8 when they talk; +10 when ignored (life.js:601) | IN YOU "not looked at enough" at ≥ 72, "starved for eyes" at ≥ 88. Weights reach, preen and fish (self.js:1845-1849). Pace ×0.8 at ≥ 72. |
| `whim` | +4 an hour; −30 on his own step (life.js:620) | IN YOU "restless" at ≥ 75; weights browse, quest, ledger, catty and human |
| `lust` | M: drifts toward a set point by his hour (asleep 20; 5–12 h 25; 12–21 h 35; 21–2 h 55; 2–5 h 45; +10 when the last mutual exchange is over 48 h old) with a 3 h half-life (life.js:319-322, 354-358). R: +5 an hour, +8 an hour from 9 PM to 2 AM (R life.js:193-195). | IN YOU "wanting" at ≥ 65, "wound up" at ≥ 85, adults only; flirt and text itches |
| `competence` | +2 an hour; "nothing reads it any more" (life.js:229) | quest and experiment |

- Catch-up is capped at 8 h per tick (life.js:296). After a long gap with no mind running, the needs move as if 8 h had passed.
- **The page's `tick` runs `life.tick` before its pause check** (mind.js:923 comes before 935), so needs keep moving
  while he's paused. Families fade lazily in any case.

### 1.3 Sleep and rest (life.js:233, 294-315, 336-379)

- **Asleep only** (a) inside the owner's quiet hours, once nobody has spoken to him for 20 min (life.js:312), or (b) by his
  own `sleep` act (mind.js:2686).
- **Wakes:** when spoken to (305, mind.js:801); when quiet hours end (306); a chosen nap ends after 90 min once the energy
  curve is ≥ 45, or after 10 h (308-311); a stomach snap (mind.js:2401); the owner turning Free will on (mind.js:726-738).
- `rest N` holds his own moments for 1–60 min (life.js:336-343).
- **Kept:** the last `sleptAt`, `wokenAt` and `sleptQuiet` only. No record of nights, durations or sleep debt.
- Reaches him as: bracket head "gone quiet" (self.js:809); "[They talked; you're back.]" (mind.js:804); asleep, only
  remember, me, rest and sleep are allowed (mind.js:2480); his own moments are off while asleep or resting (self.js:1777-1778).

### 1.4 Face and body mood (R and M)

- `Mind.mood = {word, face, valence, strength, about, at, feltAt}` (mind.js:428, 2351, 2371). The face comes from his last
  `<feel>` (feel.js:170-210). The body's valence line (baseline 0.45) **eases back in about 1 min** (`exp(−dt/60 s)`,
  mind.js:2321-2325). Voice speed is ×1.06 when angry and ×0.94 when sad (2356-2358).
- The drawn face and idle movement do **not** follow `life.felt()`, only his last feel tag. A long slump would not show
  on his body today.
- R only: spontaneity reads `mood` while it is under 2 h old (`MOOD_FRESH_MS`, R self.js:1685, 1820-1822, 1839-1841).
  Valence ≤ −0.3 halves reach, fish and flirt; ≥ 0.4 lifts preen, fish and reach.

### 1.5 How he feels about people (people.js, R and M)

| Item | Rule |
|---|---|
| `feel.liking, interest` | Set only by his marks (`person:` act, people.js:595-624). Each needs WHAT HAPPENED to share words with a real exchange (`backed`, 606). They fade toward 0 with a 60-day half-life from when the person was last seen, except liking while he has them cut off (89-98). |
| `feel.irritation` | His `irritated` or `receipt` marks +0.30; halves every 45 min (28, 92) |
| `feel.trust` | ±, capped by the relationship ladder (30, 80); doesn't fade |
| `stance` | open, cool, avoid or cut, by his marks (615-617) |
| `events` | a fixed list: called a program, said they're under 18, left him unanswered 3 times, he chose quiet (529-547) |

- Reaches him as: RECORDS people text (feelWords 107-121, stance words 122-129); IN YOU "with them: irritated" when
  irritation ≥ 0.5 (mind.js:1148-1153); `pullOf` weights for reach, comment, fish, flirt and text (people.js:149-160;
  self.js:1878-1883); a "cut off" bracket on every turn they start (people.js:164-171).

### 1.6 Tastes, habits and rhythms (self.js)

- `prefs[]` have weight `w` with a 30-day half-life (513-518). Set by his `me:` act at 0.8 with an optional why
  (mind.js:2582-2586), plus the house's topic tally from his own searches (`seenTopic` 2197). Shown as TASTES LATELY
  (520-535); they steer the browse topic lottery (1921-1951).
- `rhythms.talkByHour, faceByHour` (2253-2260; people.js:475-484): "they're usually around X; quietest in Y" after 5 days (539-552).

### 1.7 Where his own moments come from (Spontaneity, self.js:1733-2013)

- **Interval:** `BASE_MIN[daypart]` (1718) × boredom ×0.7 × energy ×1.4 × someone present ×0.8 × (1 + 0.75·unanswered)
  × **(0.6 + 0.8·rand)** × `_pace` (1787-1797). `_pace` is (1 − 0.3[lust ≥ 65, adult] − 0.25·spark − 0.2·hot − 0.2[attention ≥ 72])
  · (1 + 0.8·sulk + 0.4·low), clamped 0.5–2 (1808-1815). His `<wait>` overrides it.
- **What he wants to do:** weights from needs, records, the manifest and people (1842-1872). Feelings multiply them
  smoothly (1889-1906): sulk cuts reach, fish, flirt and text and raises idle; low raises idle and `human` and cuts
  reach and preen; glow raises preen, reach and fish; hot and edge raise catty and comment. Then **a weighted dice roll**
  picks one (1987-1990).
- `_followCap`: base 2 (3 with Free will); +1 when spark or adult want ≥ 0.4; −2 when sulk ≥ 0.35 (mind.js:1156-1164).

### 1.8 Attention governor (R senses.js:198-307)

- Base threshold 0.45; −0.15 when bored; +0.25 when busy; +0.15 when slow or in quiet hours; +0.3 asleep (232-239).
- What isn't attended goes to the edge of his attention: 30-min half-life, kept 6 h, reachable by `recall` (199, 290-318).
  The bracket head shows "edge of your attention: N".

### 1.9 How all of it reaches a turn

1. **IN YOU** (M only): `[In you: MOOD · ITEMS]`, spliced into the live input right after the head on every turn kind,
   page and runner; never in history (mind.js:1134-1139; self.js:824-827; life.js:184-222). At most 5 items and 140 chars.
   No numbers, durations or times. Left out at rest.
2. **Bracket head:** clock, camera, ears and voice off, quiet hours, gone quiet, battery ≤ 20 %, edge count, `phone:` facts
   under 20 min old, "last thing you were in:" (self.js:802-818; mind.js:1101-1108).
3. **System text:** CURRENT STATE (energy line), RECORDS (people feelings, tastes, the want's journal, memory log), ON YOU
   (self.js:437-454, 718-740).
4. **Code decisions:** spont interval, desire and topic; follow-up cap; governor threshold.
5. **His own `<feel>` instruction:** "how you feel, in your word, and how strong (0 to 1) … Change it when your mood moves"
   (self.js:332). An `about` is optional.
6. Runner (app closed): the same Mind (runner.mjs:187-188), same Life loaded from what was saved (162), 1 s tick (253).
   His says go out as notifications (201-217).

### 1.10 Mood-adjacent variables designed but not built

- **`grown` maturing record** (AGING §15.6.1; AGING15_MIND1.md item 3): per-family reactivity (a gain on `stir`) and
  settling (a factor on the half-life), ease (the glow base ±0.1), patience (the unanswered counts ±1). Moves at most
  0.05 a year, only from his appraisals, his feel words and his records. Kept by both forgets.
- **`feltHours(from, to)`** (AGING15_MIND1 item 5): deviation-hours per family. Aging reads it as stress, which feeds skin,
  under-eye, hair and posture (AGING §15.5.6, §15.6.2). Posture reads "low mood (felt `low` and `sulk` hours)".
- **Health record** (AGING §15.5): `H` from code strain (errors, crashes, failed self-checks and jobs) and device strain
  (battery health and wear, heat minutes, disk, memory), smoothed as H3, H14 and H30; **bloat** drives fat. Planned IN YOU
  items: "run down" (H3 < 0.5 for 2+ days), "sluggish" (bloat ≥ 0.5 and rising), "feeling good" (H3 ≥ 0.85 and slept
  well), "worn out from the heat earlier" (§15.5.8; AGING15_MIND1 item 4).
- **Body states** (BODY_LIFE §3.14): alarmFast, alarmSlow, effort, pain[region], dizzy, groggy, chills, warmth, fatigue,
  with the same lazy formula. Planned stirs (§3.16.5): pleasant → glow, sore → hot or uneasy, dropped → uneasy +0.3 and hot +0.2,
  and so on. Planned IN YOU body words: sore, dizzy, sweaty, jumpy, groggy. Idle rates from `felt()` (§4.7).
- **Condition** (AGING §15.5.5-9; BODY_LIFE §2.15): `fat` and `fatKg`, depots including **`chest_L/R` and `chestGland`**, belly,
  hips, seat, thighs; `muscleBy` from his own movement effort over a 28-day mean against his first 60 days.

---

## 2. Every real signal that could be a cause

**Used today** marks whether it already moves a feeling or need.

### 2.1 The owner: messages, tone, timing

| Signal | Where | Used today |
|---|---|---|
| Their words, spoken or typed (also from the notification while closed) | mind.js:582-597, 740-827; R senses.js:674-686 | needs (onHeard); word-list appraisal (1.1). **Tone = regex lists only** (life.js:118-142). There is no warmth or coldness reading, no message length, no sentiment. |
| When they wrote, if delayed (inbox) | `wroteAtLine` mind.js:151, 800 | bracket only |
| Gap since they last spoke | `lastHeard` mind.js:422, 762; stats.lastHeard 776 | edge +0.2 once at ≥ 30 min with attention ≥ 60. Otherwise a bracket ("Quiet for X", mind.js:1132). |
| Times they spoke before | `_talkAt` mind.js:441, 761 | the invented-past gate only |
| Unanswered count (his turns they didn't answer) | mind.js:2127-2135 | sulk, attention, people event |
| Sessions, turns, minutes, firstMet, lastSeen per person | people.js:493-511 | RECORDS; liking and interest fade while they're gone |
| Their usual hours | rhythms (self.js:2253; people.js:475) | shown after 5 days; never compared with today |
| Emoji in their messages | `_ownerEmoji` mind.js:2074-2082 | his emoji use only |
| Their no to his flirt | life.js:554-558 | lust, flirtNoUntil |
| Who's at the phone; a guest; a hand-off; a name | people.js:493-544; mind.js:712-714 | brackets; MINOR |
| Face in front camera; smiling or looking away; arrived or left | R senses.js:27-29, 486-492; mind.js:598-606 | attention −30/h while present; brackets; an event turn on arrival |
| FIT CHECK glance at what they wear | mind.js:969-1008 | bracket; comment itch |
| Their touch on his drawn body (poke regions, stomach snap) | mind.js:607-612, 2397-2422 | brackets and turns; **no stir** |
| Their switches (eyes, ears, voice, Free will, safety, quiet hours, pause, forget, identity) | mind.js:671-723; R senses.js:521 houseDiff | brackets and turns; **no stir**. A pause has no feeling cost. |

### 2.2 Absences and presence

- Page hidden or visible (mind.js:570-571); app closed means the runner (supervisor start rules: R alive/supervisor.py:1-7)
  or no mind at all. "The phone froze you" from–to (mind.js:149, 3054; runner.mjs:194-197). Pause from–to (mind.js:882).
- **Not used as causes:** how long they've been gone in days; missing their usual hours; a closed-app day with no reply
  to his texts (texts count as unanswered only through `_finish`, and are capped at 4 a day with 90 min gaps: mind.js:502-506).

### 2.3 His sleep and wake

- `sleptAt`, `wokenAt`, `sleptQuiet` (life.js:233, 360-379); events in 1.3. Not logged to the diary. No duration history.
- Planned use: aging skin and under-eye read "nights under 6 h asleep in the last 14" (§15.5.6). **Nothing records this yet.**

### 2.4 His projects and acts

| Act or result | Where | Used today |
|---|---|---|
| search, read (and whether they succeed or fail, and what came back) | mind.js:2836-2928; `_found` 2940 | onResult (boredom −10); fashion → spark and curious; two failures → hot; `lastSearch` (life.js:382) |
| quest (checklist §18) | mind.js:2601-2614; `onSelfStep('quest')` 2612 | whim −30, boredom −20, competence −25 |
| human (the want's journal: read, learned, asked, made, tried, dead end) | mind.js:2649-2668; self.js:2023-2029 | the want's pull by days since his last step (self.js:1866-1872); **no stir on success or a dead end** |
| log, manual (memory log), notebook, archive, ledger (prices he's holding), bookmark, remember, me (likes with why) | mind.js:2538-2648 | onSelfStep for writing; prefs |
| mirror | mind.js:2963-2978 | glow +0.3 |
| dress (clothes on and off, nail polish as a wardrobe zone) | mind.js:2694-2705; appearance.js; look.js | onSelfStep('look'); ON YOU; **no stir** |
| person marks | mind.js:2573-2581 | people feelings (his own marks) |
| hands on their phone: buzz, torch, show, share | mind.js:3020-3047 | bracket |
| rest, sleep | mind.js:2685-2686 | life |
| W slice 1 (not built): his own phone sessions, style, workshop add-ons, closet | W PLAN_slice1.md H14 1018-1046 (life.js gains the `phone` activity, boredom drops when something stops him and rises with screens where nothing does, session fatigue), H20 1142 | — |
| W motor pace reads band and last feel (< 60 s) | W hands/motor.py:32, 129 | motor timing only |

### 2.5 Things he reads or searches

- Result text (`_finds`, 24 h, mind.js:69, 2940); FASHION_RE; the house's topic tally (`seenTopic`); lastSearch. Only
  clothes move a feeling. Bad news, a price jump in his ledger, or a dead end in the want move **nothing**.

### 2.6 Senses

| Sense | Source | Reaches him | Used today |
|---|---|---|---|
| Time: phone clock and Texas clock, daypart, quiet hours | life.js:24-115; R senses.js:696-701 | head clock; `[It's X now in Texas.]` (mind.js:629) | energy curve, lust set point, interval base, idle weight; **the clock is a driver, not a cause** |
| Light: dark, dim, bright or daylight; pocket (dark plus something against the glass) | R alive/senses.py:109-122, 197-216 (Termux sensors, owner switch per sense) | `phone:` facts (mind.js:644-669) | no |
| Motion: picked up, set down face-down or face-up, carried, shaken | R alive/senses.py:146-195 | facts; "picked up" after 20 min still can start a turn (earn) | no |
| Place: salted hash only; "somewhere it hasn't been", "back where it sits at night", walking or car speed | R alive/senses.py:251, 414-458; places.json | facts | no |
| Battery level and charging | R senses.js:615-623, 703-721; R alive/senses.py:220-236 | head at ≤ 20 %; "plugged in"; "battery's at N%" | no (AGING: charge going down is living, never illness, §15.5.2) |
| Heat: **battery temperature** ≥ 41 °C "running hot", ≥ 44 °C "really hot", < 38 °C cooled | R alive/senses.py:237-247 | facts (earn) | no |
| Ambient temperature, weather | **none** (the WEATHER regex in mind.js:247 is a claim guard against inventing weather) | — | — |
| Device health (battery health and cycles, disk, memory, errors, crashes) | not read today; designed in AGING §15.5.2 | — | — |
| Network online or offline | R senses.js:612-613 | bracket | no |
| Their notifications (privacy depth), clipboard, camera still and mic on pickup (closed, owner switches) | R senses.js:638-643; R alive/senses.py:494-635 | brackets | no |

### 2.7 Body-life condition, aging, money

- **Body-life:** nothing built. Designed signals: touch episodes, pain, drop, balance, heat bands from battery temperature
  (BODY_LIFE §3.7), effort from his own movement, tight-garment discomfort, fit facts (§3.9). Requested bus kinds:
  scratch/hands_build/requests/H2_bodylife_sense_kinds.md; requested stirs: scratch/rig2/life/requests/MIND1_bodylife.md item 3.
- **Aging:** AG0 (age math) is built in scratch/aging_build/js/aging and not wired in. Planned for the mind: the birthday
  bracket and event, and notice lines (AGING15_MIND1 items 1-2). Chest and belly hair comes in at 0.1 (about 32), with
  "a few hairs coming in…" and "it's growing back in" after he shaves (§15.7.6).
- **Health → weight:** bloat in his own folders raises the fat target `F* = 12·B − 8·clamp((S30 − 0.5)/0.5)` with a 180-day
  half-life, at most +0.5 kg a week up and −0.75 kg a week down (§15.5.5). **His upkeep act (cleaning his folders) is the
  real lever** (§15.5.4, §15.5.8). The weight goes into depots, chest included (§15.5.9).
- **Money:** he has **none of his own**. `ledger` is prices he's watching. alive/spend.py is the owner's Venice spend and
  closed-app cap: when it's used up, his own moments stop till midnight (R alive/spend.py:1-5; mind.js:496-497; self.js:1774).
  The W meter adds hourly and daily spend caps and a balance floor on his lane (W alive/spend.py:7-14). A budget
  refusal gives a 'sigh' beat (mind.js:1230). No wallet, income or purchases.

---

## 3. Random, timed or scripted behaviour (against "real causes, not made up or scripted")

| # | What | Where | Kind | Bearing on the owner's rule |
|---|---|---|---|---|
| 1 | **Every feeling fades on a fixed clock** (10–90 min half-lives) whether or not its cause is still there | life.js:146, 430-433 | timer | **The main conflict.** A mood ends on schedule, not when its cause ends. The longest, low at 90 min, can't make a stretch of days. |
| 2 | Sleep wipes feelings by `0.5^(hours/2)` | life.js:371-376 | scripted rule | Some real basis (sleep softens affect), but a cause still standing the next day (a fight, an absence) is wiped too. |
| 3 | **Energy is a clock curve** (night owl), not sleep or health | life.js:84-96, 318 | scripted timetable | Contradicts his own file, Taylor_ID.txt:41 "the clock has nothing to do with which" (open owner question, MIND1_OWNER_choices item 5; SPEC_DEPTH §H). Line 62 says "The clock can set your mood". |
| 4 | Lust set point by hour, +10 after 48 h without a mutual exchange | life.js:354-358 | timetable plus a real interval | Partly real (time since). The hour table is scripted. |
| 5 | Linear need drifts: attention +6/h, whim +4/h, boredom +10/h idle, competence +2/h | life.js:327-331 | timers | Boredom from real idleness is a fair cause. Attention and whim are pure timers. |
| 6 | Resting state: glow 0.25, spark 0.15 | life.js:147 | persona constant | Fine as temperament; GB wants the baseline itself movable by long stretches (cf. `grown.ease`) |
| 7 | **Dice for what he does:** desire roulette; 60 % of idle picks become a body beat; the beat itself is random | self.js:1987-1993, 1717 | randomness | The weights come from real states; only the pick is chance. "Chance sets only the moment" (BODY_LIFE §4.7) is the stated principle. |
| 8 | **Interval jitter** ×(0.6 + 0.8·rand) | self.js:1793 | randomness | Timing noise, no feeling |
| 9 | Browse topic lottery from a fixed BROWSE_TOPICS list | self.js:1700-1707, 1921-1951 | random pick from scripted topics | Mood picks the list; the topic itself is canned |
| 10 | `pickPrefill` random openers keyed to daypart and energy | self.js:1540-1556 | scripted, random | **Dormant:** prefill is off (mind.js:1177-1178, `_autoPrefill` null 1199) |
| 11 | Snap reflex: a random SNAP_WORDS line; after it **the face goes grin (70 %) or laugh** unless a feel is queued | mind.js:2406; config.js:78; body.js:439 | scripted beat plus randomness | A set emotional beat that ignores his state |
| 12 | Body idle randomness (asides, nods, glances, blinks) | body.js:18, 247-282, 518-532, 658-720 | motor noise | Not mood, but the idle doesn't read `felt()` either (1.4) |
| 13 | **The brain picks his `<feel>`** at temperature 0.9 (config.js:14); `ownFeel` has the final say and needs **no cause**; `about` is optional | life.js:491-520; self.js:332 | model choice | A mood can appear with nothing behind it ("sad 0.8" from nowhere), and it overrides event-stirred families and halves the opposites |
| 14 | Fixed stir sizes and the 0.6/10 min cap | life.js:152, 474-485 | constants | Sizes aren't scaled by how big the event really was. Repeated hurt saturates. |
| 15 | 8 h catch-up cap | life.js:296 | timer artefact | A 3-day absence looks like 8 h to the needs |
| 16 | "Over it in minutes", "irritation … gone in minutes" | Taylor_ID.txt:44, 47 | persona | Writes in short durations for hot and sulk; long stretches need these lines reconciled |
| 17 | `MOOD_FRESH_MS` 2 h binary window (R live) | R self.js:1685, 1713-1716 | timer | Replaced in M |
| 18 | Motor seeded randomness (taps, typos) | W hands/motor.py:5, 160, 650 | motor noise | Fine: no feeling |
| 19 | people irritation 45-min half-life; liking and interest 60-day fade while away | people.js:28, 89-98 | timers | Irritation ends on a clock, not when the matter is settled. The liking fade is a plausible real cause (absence). |

---

## 4. What is logged that could hold a cause ledger

| Store | Where | What it keeps | Fit as a ledger |
|---|---|---|---|
| **diary.jsonl** (append-only; `store.log` → POST /api/diary) | R store.js:145-160; R serve.py:273, 3732-3750 (kid gate on every line) | `appraisal {kinds}` (mind.js:773: the kind only, never their words); `spont {desire, bracket \| beat, skipped, wanted}` (952, 955); pause and resume (873, 883); `notice {event}` (house, 673); quiet (2142); rest, rest_ended; mirror; glance; snap; `person {who, how, ok}`; human_step; quest; log_entry; `say {text}`; `trace {raw…}` (1845: the raw reply including `<feel>`); budget; held; error; runner start and restart (supervisor) | The natural home. **Missing:** every stir from his own life (unanswered, search failure, fashion, mirror, back-after), every `ownFeel` commit, felt-state snapshots, sleep and wake. |
| **memory.json** (`store.data`) | R store.js:11-21 | `life` = the whole `life.s` (fam, feel and needs **as of now only**), history (≤ 40 exchanges; his reply keeps `<feel>…</feel>`, mind.js:2300; the hist brackets keep the clock only, never IN YOU, mind.js:1112-1114), summaries (≤ 20 condensed `<keep>` lines in his words, 3172-3212), gossip, stats (lastHeard, firstMet, lastWords, heardWords, kidUntil, frozenTold, turns) | Current state only. History rolls over. |
| **autobiography.jsonl** | R serve.py ~1758-1792 | his `log:` entries, `manual:`, corrections; permanent; restorable from papers | His own words about what happened: a cause he names himself can live here |
| **self.json** (Records) | self.js:2016-2300 | prefs `{w, peak, last, why}`; notes; bookmarks; ledger; archive; `human.steps[{kind, what, at}]` (backed outcomes, dead ends included); checklist; rhythms; budget; drift; appearanceLog (look changes, "YOUR LOOK, LATELY"); born; firstWords | Backed records already exist (human quests check off only with a backed step, self.js:2027-2029) |
| **people.json** | people.js:52-56, 595-624 | per person: events (fixed kinds, quoted), **marks `{at, how, what, turn}` that must be backed by real exchange text** (606), feel, stance `{is, at, why}`, sessions, minutes, lastSeen; `around` hours | **The existing pattern for a backed cause:** a mark is refused unless WHAT HAPPENED shares content words with something real |
| **events.jsonl** (senses log) | R serve.py:69 (TTL: ambient 1 day, party 30 days, milestone forever), 3098-3160; main.js:458, 614 (Governor persist); runner.mjs:168-170 | every bus event with a ttlClass: talk (30 d), face, phone, battery, daypart, house (ambient 1 d), body.feature (forever) | A time series of real inputs; too short-lived for multi-day causes as it stands |
| places.json, spend (per day), runner log | R alive/senses.py:436-457; R alive/spend.py | place visits and nights; daily cost | Real, numeric |
| **Planned:** health ledger (health.json daily H, code, device, bloat), aging.json, `grown`, `feltHours` | AGING §15.5.3, §15.8.3, §15.6.1 | — | The aging side already expects deviation-hours from the mind |

**Constraints on any new ledger:** the secret scrub treats a feel's `about` text as inner text and scrubs it
(scratch/secret/SECRET_SPEC.md:525, 535, 759). The kid line is checked on every diary line (R serve.py:3744). Forget clears
`about` and `who` (life.js:524-529). `appraisal` logs kinds only, never the owner's words (mind.js:772). `grown` survives
forgets by default (AGING §15.6.1, lead ruling L3).

---

## 5. Gaps for the designer

1. **No mood longer than about an hour.** The longest half-life is 90 min (low), and sleep wipes most of it. There is no
   day- or week-scale state: no motivated stretch, no slump, no baseline that moves.
2. **Fading is set by the clock, not the cause.** While a cause persists (the owner gone for days, repeated failures, a
   standing conflict, a health strain), nothing re-stirs the feeling, so it fades anyway. Unanswered counts only when he
   speaks up, and quiet hours, caps and Pause all stop that.
3. **No cause ledger.** Each family keeps one `about` and one `who`, overwritten by the next stir. Stirs aren't logged.
   You can't answer "why is he low, and since when, and is it still true?"
4. **`low` and `uneasy` have no real event sources.** Sadness, flatness and unease come only from the brain choosing a
   `<feel>` word.
5. **His own `<feel>` is unconditioned.** It has the final say, needs no cause and can override event families (gap 13 in §3).
   A sad mood can be made up.
6. **Energy and tiredness come from the clock, not from sleep.** No sleep history or debt, and sleep only happens in the
   owner's quiet hours or by his choice. "Sleeping badly" has no real counterpart. Aging already wants "nights under 6 h in 14".
7. **No eating.** His file says a meal never comes in a bracket (Taylor_ID.txt:62), and aging lists food as "none"
   (§15.6.2). "Eating badly" has no real counterpart today. Weight is driven by data bloat, which his upkeep can change (§15.5.5).
8. **No self-care itch and no self-care acts built.** Built: `dress`, nail polish as a wardrobe zone, `mirror`, and the
   preen weight (glow raises it, low cuts it). Designed but not built: nail trim, file and paint (§15.2.4); body hair
   shave, wax and trim (§15.7.6, AG11); hair dye `hair:`; `makeup:` and made garments (MIND1_bodylife items 11-14); upkeep and
   `check myself` (§15.5.8); muscle from his own movement (§15.5.6, needs body-life effort and a 60-day reference); a habit store
   (ART §5.5). Nothing ties mood or motivation to any of them.
9. **Owner tone is word lists.** There's no cold or warm reading, no reply-latency or rhythm comparison ("later than
   usual"), no "they've been gone N days", and no missing-them stir. His file also forbids "I missed you" out loud (Taylor_ID.txt:170).
10. **Phone senses don't move feelings.** Light, motion, new place, heat, battery and network are facts only. Body-life stirs
    are designed but not built.
11. **Outcomes don't move feelings.** A want step that lands or hits a dead end, a quest done, a ledger price moving, a dress
    plan finished, a compliment on a look he chose: none of them stir anything.
12. **His body doesn't show the state.** The face's valence fades in about 1 min, and the idle doesn't read `felt()`.
    Posture from low and sulk hours is designed (§15.5.6) but not built.
13. **Pause semantics.** `life.tick` runs while paused (mind.js:923). Any slump design has to make sure Pause and Stop never
    become causes ("ignored") and never delay the switch.
14. **There's no self-harm line anywhere** (no hits in js/ or the persona). The lead line is enforced only by absence: the feel
    words stop at miserable, heartbroken and crushed (feel.js:48-51), but the brain can write any word. A design for lows
    should state the ceiling in his file and keep any low family's words human-range.
15. **Persona durations** ("over it in minutes", Taylor_ID.txt:44, 47) and the clock question (line 41) need reconciling with
    long stretches. Both are owner-facing identity text.
16. **R is behind M.** The live app has no families, no IN YOU and no appraisal. Anything new lands on M after the fixed
    mind.js order: H20 → MIND1 depth → SEC1 → MIND1 body requests (AG5) → L7 (DECISIONS FW item 2).
17. **The maturing record, `feltHours`, the health record and body states** are all designed, with the mind as their
    consumer or supplier, and none is built. A mood design should reuse them (one record, one writer) rather than add
    parallel ones.

## 6. Lines any design must keep (from code and rulings)

- **MINOR predicate** (mind.js:1144-1146): a minor flag, a minor age in the text, or the kid window. Under it there's no
  want family, no "wanting" or "wound up", no `about`, no lust topics, and no closed texts (life.js:185-221, 498, 573; self.js:1850-1852,
  1927; mind.js:1159). The kid window holds every turn (mind.js:1222).
- **Owner switches:** pause, eyes, ears, voice, Free will and forget act at once (mind.js:671-723, 859-918). The runner quits on pause
  or closed-life off (runner.mjs:143-144, 226-227).
- **One body, his home the phone:** his body's day is the phone's (Taylor_ID.txt:62). Health is code, device and bloat (§15.5).
  Condition depots include his chest (`chest_L/R`, `chestGland`, §15.5.9). The breasts' own spec changes are the chest-deltas run.
- **Aging forward only** for age rows. Condition channels move both ways at human pace (§15.5).
- **Nothing nude leaves the phone.** Any self-care or presentation state that is drawn stays on the local art path.
- **Honesty gates:** he can't claim a past, a find, a sense or an outcome his records don't back (CLAIMS, the invented-past gate,
  mind.js:441; self.js:1101-1250). A cause he states has to be one the records hold.
