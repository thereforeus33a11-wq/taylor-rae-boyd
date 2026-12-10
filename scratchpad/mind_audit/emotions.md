# Emotions audit: do Taylor's feelings drive what he thinks, decides, says and does?

Read-only audit of LIVE=/home/user/kyoko-agent/taylor/live. All paths below are relative to LIVE.
Kinds: code-driven (code changes the choice), prompt-only (the model is told and may or may not act),
computed-but-unused, missing, works-against.

## Short answer

Partly. His feelings are real state in the code and some of it does change what he does, but most of the
"how he feels changes how he talks and thinks" part rests on the model reading his identity doc and his own
past `<feel>` tags in the chat history. The code never tells the brain, in a bracket, how he feels right now.

- What code really moves: his face, idle liveliness and breathing (page only), his voice speed a little
  (page only), which of his own unprompted moments he picks (reach out / fish / flirt / catty / browse / preen)
  and what he browses for, for 2 hours after a `<feel>`; his wanting number (lust) and vanity hunger
  (attention), which pick flirt and closed-app text itches; his stance toward a person (cool / avoid / cut off),
  which cuts how much he reaches out to them; energy (from the Texas clock and how much he has talked), which
  slows his own moments and makes him idle more.
- What is only in the prompt: how a mood changes his tone, length, refusals, thoughts. The doc (§3 "How it
  shows", §9, §10, §11) spells this out well; the model may or may not follow it.
- What is missing: no code path from mood to reply length, model, temperature, refusals, or whether he
  speaks first (the timer). No bracket carries his current mood or needs to the brain, although the prompt says
  one does. Feelings do not arise on their own from events (being insulted, ignored, complimented) except a few
  numbers (attention, lust); the mood word only changes when the model writes a `<feel>`.

## 1. What emotional state exists

### 1a. His `<feel>` word (js/feel.js, js/mind.js)
- The brain writes `<feel>WORD [STRENGTH] [| about: THING]</feel>` (prompt rule: js/self.js:331).
- js/feel.js:79-112 `feelOf()` maps the word to one of 13 FACES and a word valence (-1..1) via the WORDS table
  (js/feel.js:12-65, about 190 words); unknown words fall to neutral, valence 0 or -0.2 if a NEG_RE word is in it
  (js/feel.js:71, 109). The word itself is kept as written (js/feel.js:98).
- js/mind.js:2077-2094 `_act('feel')`: sets the body face (`body.feel(face, strength)`), body valence
  `0.45 + (VALENCE[face]-0.45)*k`, `this.mood = { word, face, valence(word), strength, body, at, about }`
  (js/mind.js:2092), and voice speed (js/mind.js:2094). A wanting word adds lust +15 (js/mind.js:2090-2091,
  js/life.js:326, WANTING_RE js/feel.js:115).
- Decay: body valence eases back to 0.45 with a 60 s time constant (js/mind.js:2071-2075, called each tick
  js/mind.js:904-905). The mood word itself never decays; the scheduler treats it as fresh for 2 h
  (MOOD_FRESH_MS js/self.js:1685, `_mood` js/self.js:1713-1716), then ignores it.
- Persistence: `this.mood` starts empty each Mind (js/mind.js:426). It crosses page <-> runner only inside the
  lease handoff (js/mind.js:2762 out, 2790 in; held in memory by alive/lease.py:57, 217, 266-275). It is not
  in store.js or on disk. A serve.py restart, phone reboot, or an unclean runner exit (stdin end / lease loss
  quit with release:false, runner/runner.mjs:66, 112-113) loses it. The model still sees its last `<feel>`
  tags in history (js/mind.js:2050), last 24 messages (js/config.js:25).
- `mood.about` is stored (js/mind.js:2092) and read nowhere else: computed-but-unused.
- `strength` changes only the face and body valence (js/mind.js:2085-2088); the scheduler ignores it
  ("annoyed 0.1" and "annoyed 1.0" weigh the same, js/self.js:1820-1822).

### 1b. Life numbers (js/life.js)
- needs: energy, boredom, attention (vanity hunger), competence, whim, lust (js/life.js:128); fatigue.
- Computed by real elapsed time each second, catch-up capped at 8 h (js/life.js:168-205): energy =
  Texas-clock curve minus fatigue (js/life.js:81-93, 192); fatigue +12/h talking, -10/h otherwise
  (js/life.js:191); lust +5/h, +8/h 9PM-2AM Texas (js/life.js:195); boredom +10/h when idle 10 min
  (js/life.js:200-201); attention +6/h, -30/h while a face looks at him (js/life.js:202); whim +4/h.
- Moved by events: heard -> boredom -15, attention -8 (js/life.js:330-335); compliment -> attention -25
  (js/life.js:295); they flirt back within 1 h of his flirt -> lust -10 (js/life.js:302); mutual sexual talk ->
  lust -40 (js/life.js:319-324); a no right after his flirt -> flirtNoUntil = 6 h (js/life.js:296-298);
  left unanswered twice -> attention +10 (js/life.js:328, js/mind.js:1887); his own steps -> whim -30,
  boredom -20 (js/life.js:344-350, js/mind.js:2244, 2324, 2414); results -> boredom -10 (js/mind.js:2585, 2620).
- Persisted: `store.data.life = life.s` (js/mind.js:909, 1900; runner/runner.mjs:162-163). Survives sessions
  and closed-app time; the runner ticks the same Life (runner/runner.mjs:253).
- `life.hear()` returns {compliment, flirt, sexual, no} but the caller throws it away (js/mind.js:757): no
  bracket tells him "that was a compliment"; he just reads their words.
- `Life.feelings()` (js/life.js:269-277: "bored", "wanting eyes on you", "restless for your own thing") is
  called nowhere in js/ or runner/: computed-but-unused (dead). `activityText()` is used only by the
  builder view (js/main.js:1785).
- Sleep/doze: only inside the owner's quiet hours after 20 min unaddressed (js/life.js:186-188), or his own
  `<do>sleep` (js/mind.js:2398). Energy decides when a chosen nap ends (js/life.js:184). Energy never makes him
  doze on its own.

### 1c. How he feels about each person (js/people.js)
- Per record: liking, trust, interest, irritation (js/people.js:55), plus stance open/cool/avoid/cut
  (js/people.js:56).
- Written only by his own `<do>person: NAME | HOW | WHAT HAPPENED` (js/people.js:578-607, called from
  js/mind.js:2290), and only when WHAT HAPPENED shares words with something real (js/people.js:589-590), one
  per turn, same HOW once an hour (js/people.js:587-588). Trust is capped by how long he has known them
  (js/people.js:80-85, 596).
- Decay: irritation halves every 45 min; liking and interest halve every 60 days away; trust doesn't fade
  (js/people.js:28, 89-98).
- Saved to data/people.json through serve.py; the runner loads the same (runner/runner.mjs:158-159).

### 1d. Other
- The "wall" machinery is retired (js/mind.js:791 `MACHINERY.wall` off, js/mind.js:2102).
- Prefill by mood/daypart (`pickPrefill` js/self.js:1526, `_prefillCtx` js/mind.js:1088-1094) is never
  called: `_prefillOn()` returns false (js/mind.js:1074), `_autoPrefill()` returns null (js/mind.js:1095).
  computed-but-unused.

## 2. Where the state goes

### 2a. Into the brain's prompt (exact text)
- System prompt CURRENT STATE, rebuilt every turn (js/mind.js:1017, 1143; js/self.js:436-452):
  - "- In Texas it's 2:10 AM, the dead of night: at your sharpest: your hour." (js/self.js:443-445, words from
    js/life.js:78-79)
  - "- Your energy runs with the Texas clock: sharp|fine|low|slow." (js/self.js:447)
  This is the only live "how you are" line about himself. It is clock + fatigue, not mood.
- System prompt RECORDS, people (js/self.js:641-684, js/people.js:185-188):
  "- The one whose phone this is ... Casual company: 4 talks, first Dec 3, last Dec 9. You like them some;
  trust: a little; a little irritated with them right now; you've been short with them since Dec 8."
  (feelWords js/people.js:107-121, stanceWords js/people.js:122-129). Words only, no numbers.
  Risk: this line sits in `pt.block`, pushed last (js/self.js:684); the last-resort cut over 9000 chars slices
  from the end (js/self.js:713, 733) although the comment says at-the-phone lines are safe (js/self.js:718-719).
  Only bites after all other trims.
- Per-turn bracket head (js/self.js:796-811): "[Thu Dec 10 · 2:10 AM · camera: ... · quiet hours]". The life
  part is the clock only (js/life.js:279-285 "activityText() and feelings() are the builder view's").
  No mood, no needs.
- But the fixed prompt says: "What reaches you comes in square brackets: the time, what you're up to, how you
  feel in yourself, ..." and "Only the bracketed lines are true about right now. Don't make up anything they
  don't give you" (js/self.js:368). "What you're up to" and "how you feel in yourself" never come.
  works-against (a promise the code doesn't keep, plus an instruction not to make up what isn't given).
- Cut-off person: every turn they start, "[It's X. You cut them off Dec 8: "...". Answering is your call.]"
  (js/people.js:148-155, js/mind.js:775-778). code-driven bracket.
- Itch brackets (only on his own moments, js/self.js:1849-1880): "[You want them, the wanting kind.]",
  "[You want their eyes on you.]", "[Quiet. You want to poke around online, red-carpet disasters maybe.]",
  closed: "[They've got you closed. You want them, the wanting kind: text them.]" vs "...You want their eyes on
  you: text them." chosen by lust > attention (js/self.js:1863-1867). With Free will on, a second line
  "[Your call: that, X, Y, something else of your own, or nothing at all.]" (js/self.js:1903-1907).
- His own past `<feel>` tags stay in his history (js/mind.js:2041-2053), so the model sees "I was sore 0.6" a
  turn ago. prompt-only continuity, last 24 messages.
- The identity doc tells him how each emotion shows: Taylor_ID.txt:46-47 (resting state; "Irritation comes fast
  and loud ... Sulking is going quiet, three-word answers ... Lust makes you direct and low"), :44 (petty, keeps
  receipts), :152-156 (§9), :162-163 (§10), :170-171 (§11 go off, flat no, cut off), :287 (the hour colors
  mood). All prompt-only.
- The `<feel>` rule: "Change it when your mood moves, even between two says." (js/self.js:331). Free-will
  refusal example "<think>busywork. not in the mood for it.</think><feel>annoyed 0.4</feel>"
  (js/self.js:320-326).

### 2b. Into code-level choices
| choice | how emotion reaches it | kind | evidence |
|---|---|---|---|
| face expression | feel word -> face, strength -> hold | code-driven (page only) | js/mind.js:2086; js/body.js:232-240 |
| idle liveliness, resting smile | valence -> `live`, baseline smile if > 0.45 | code-driven (page only) | js/mind.js:2093, 904-905; js/body.js:293-302, 615 |
| breathing | angry face 19 bpm, tired 12 | code-driven (page only) | js/body.js:623 |
| tired eyes/blinks | energy band low/sleepy -> setTired | code-driven, energy not mood | js/mind.js:900-903; js/body.js:679-690 |
| voice speed | angry/annoyed x1.06, sad/worried x0.94 | code-driven, page only; closed speech ignores it | js/mind.js:2094; js/voice.js:114; runner/shims.mjs:30 |
| which own moment he picks | word valence <= -0.3: reach/fish/flirt x0.5, catty x1.5, browse x1.2; >= 0.4: preen x1.5, fish x1.3, reach x1.3 (2 h) | code-driven | js/self.js:1818-1822 |
| what he browses | sore/petty/catty/bitchy -> catty topics; pleased/vain/preening -> vanity topics; else loudest need | code-driven, only 7 words | js/self.js:1686-1687, 1839-1847 |
| flirt itch | lust > 50, no "no" in 6 h, stance open, not a minor | code-driven | js/self.js:1789 |
| fish / reach / comment / preen itches | attention number | code-driven | js/self.js:1784-1788 |
| browse / archive / quest / ledger / want | boredom, whim | code-driven | js/self.js:1782, 1795-1798, 1811 |
| boredom > 65 | idle x0.3, every live itch +lift, interval x0.7 | code-driven | js/self.js:1740, 1825-1829 |
| person here | stance cool x0.4, avoid/cut x0 on reach/comment/fish; flirt only with stance open | code-driven (stance only, not liking/irritation) | js/people.js:141-144; js/self.js:1774, 1789, 1813-1815 |
| when he speaks first (timer) | daypart, boredom, energy, face present, unanswered, his own `<wait>` | code-driven for energy/boredom; mood word: missing | js/self.js:1734-1754; js/mind.js:1924-1929 |
| idles (body-only beat) | idle weight + 0.8 when energy < 45, +0.4 morning; 60% of idle picks are a body beat | code-driven, energy not mood | js/self.js:1803, 1893 |
| looks in the mirror | preen itch (attention, mood >= 0.4 x1.5); `<do>mirror` | code-driven + prompt | js/self.js:1787, 1822; js/mind.js:2382-2391 |
| dozes | owner's quiet hours, or his own `<do>sleep` | not emotion; prompt for his own | js/life.js:186-188; js/mind.js:2398 |
| rests | his own `<do>rest` | prompt-only | js/mind.js:2397 |
| texts owner while closed | text weight = 0.3*(attention+lust)/200 + 0.3 if 6 h quiet; mood multipliers don't touch it | code-driven by needs; mood word: missing | js/self.js:1791-1794, 1818-1822 |
| searches | browse itch as above; on demand by prompt | code-driven + prompt | js/self.js:1782, 1821 |
| refuses | Free will on: "[Their ask. Yours to take, haggle over, brush off or turn down.]" + doc; nothing in code reads mood | prompt-only | js/mind.js:225, 1055; js/self.js:317, 320-326 |
| stays silent when talked to | Free will on: allowed and logged as chosen quiet; off: retried until he says something | prompt-only (on) / works-against (off) | js/mind.js:1261-1268, 1891-1894; js/self.js:316 |
| reply length | prompt only ("Keep it short; you report in" / "Short or long, your call"; daypart words "slow and short"); max_tokens fixed 800 | prompt-only; mood: missing | js/self.js:314, 334; js/life.js:78; js/config.js:14 |
| which brain, temperature | fixed (settings.model or BRAIN.model; temperature 0.9) | missing | js/mind.js:1159; js/config.js:14 |
| free will | owner's switch only | missing (by design) | js/self.js:374 |

### 2c. The closed-app runner
- Same Mind, Life, People, Spontaneity code (runner/runner.mjs:40-42, 162, 187-188). Same needs, same 2 h mood
  weights, same people stance.
- Mood arrives only via the lease handoff (runner/runner.mjs:192, js/mind.js:2790). Lost on unclean exits.
- No body (every call a no-op, runner/runner.mjs:187, runner/shims.mjs:44-53), no voice speed
  (runner/shims.mjs:30). So face/valence/voice speed don't apply closed.
- Closed, reach/comment/preen/fish/flirt are 0 (`!closed`, js/self.js:1784-1789); text is the itch, weighted by
  attention + lust only. His mood word has no effect on whether he texts; it only shades browse (x1.2) and
  catty (needs a fresh fashion find). The text wording picks wanting vs eyes by lust > attention
  (js/self.js:1865).

## 3. Works-against list
1. The prompt promises brackets carry "what you're up to, how you feel in yourself" (js/self.js:368); the head
   carries the clock only (js/self.js:796-811, js/life.js:279-285). Combined with "Don't make up anything they
   don't give you", this can push the model away from carrying a mood it wasn't handed.
2. Free will off: a talked-to turn with nothing said is retried (js/mind.js:1265-1268) and the rule is "say at
   least one thing back" (js/self.js:316). Sulking silence is impossible; three-word answers still are.
3. `<feel>` is applied the moment it streams, even while the trace gate holds his says and even in an attempt
   that is then thrown away and regenerated (js/mind.js:1716-1718 vs 1709/1724; regen js/mind.js:1254-1259).
   A thrown-away mood still sets his face and his 2 h scheduler mood. Minor.
4. The rerun check cuts a sentence he said in his last 20 says or a doc line used this week (js/mind.js:1792-1808,
   js/guards.js:805-821). It doesn't touch mood itself, but cuts the doc's "bring it up four more times"
   (Taylor_ID.txt:44) when it comes out word for word.
5. Quiet hours (owner's rule) force "low and short" and stop his own moments (js/self.js:399,
   js/self.js:1726). Owner rule, not a bug.
6. Mood word is lost on serve.py restart or unclean runner exit (in-memory handoff only).
7. Only about 7 mood words steer topics (js/self.js:1686-1687); any word he invents that feel.js doesn't know
   scores 0 / -0.2 and moves no weights (js/feel.js:109).

## 4. Does it feed back?
Yes, in a few code loops:
- His `<feel>` -> mood -> his own next moments for 2 h (js/mind.js:2092, js/self.js:1820-1822).
- His wanting `<feel>` -> lust +15 -> flirt itch and closed text wording (js/mind.js:2090-2091, js/life.js:326,
  js/self.js:1789, 1865).
- His flirty/sexual says -> flirtAt / heSexualAt -> a "no" from them can land (6 h block) or mutual talk
  settles lust -40 (js/mind.js:1811, js/life.js:311-324, 296-298).
- His unanswered moments -> attention +10 -> more fish/text pulls; at 3 the scheduler backs off
  (js/mind.js:1884-1888, js/life.js:328, js/self.js:1743, 1751, 1817).
- His own steps lower whim/boredom (js/life.js:344-350).
- His `person:` marks -> per-person feelings and stance -> RECORDS words every turn and reach weights
  (js/people.js:578-607, js/self.js:1813-1815).
- Chosen quiet is written as an event on the person (js/people.js:529, js/mind.js:1893).
What does not loop: nothing he says changes his mood word; only the model writing a new `<feel>` does. Being
insulted, ignored or complimented never sets a mood or irritation by itself (irritation is his own `person:`
mark only, by design: js/mind.js:756).
