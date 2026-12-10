# Taylor's mind: do his feelings, voice and personality really run him? (mind audit, 10 Dec)

What this is based on:
- Three code readings (emotions, thoughts, personality), each re-checked by a skeptic. Where they disagreed I opened the code and settled it. Notes: mind_audit/emotions.md, thoughts.md, personality.md and their _check.md files.
- 29 live situations run through his real mind code (a byte-identical copy of LIVE) on his default brain, deepseek-v4-1-flash-1017-uncensored: 44 thoughts and 145 spoken lines. Everything is in mind_audit/LIVE.md.
- LIVE was only read. No key file was opened.

Line numbers are LIVE's (/home/user/kyoko-agent/taylor/live). The hands build copy (hands_build/work/app) already has H3's changes to js/mind.js and js/guards.js (merged 10 Dec 00:56, hands_build/notes/merges.log), so builders should find places by function name there.

---

## 1. The three answers

**Q1. Do his emotions affect how he thinks and what he decides to do or say? Partly, and less than it looks.**
- His feelings are real numbers and a real mood word in the code, and they do steer his own moments (what he does when nobody is talking to him):
  - For 2 hours after a `<feel>`, a sour mood halves reaching out, fishing and flirting, and weights up being catty and browsing. A good mood weights up preening, fishing and reaching out (js/self.js:1685, 1820-1822).
  - Live, when annoyed: talking to them dropped from 18.8% to 13.9% of picks, and the mirror from 10.7% to 7.7%.
  - His needs (boredom, vanity hunger, lust, whim) drive which itch fires (js/self.js:1781-1829).
- When someone talks to him, his feelings mostly don't reach his brain at all.
  - Live control: two requests that differed only in mood and needs were byte-identical. One was annoyed 0.9 with lust 10, the other horny 0.9 with lust 95 (LIVE.md, "Finding 0").
  - What does reach a reply: one energy word (js/self.js:447), the clock, and his last `<feel>` tag if it is still in the last 24 messages (js/mind.js:2050, js/config.js:25). He wrote no `<feel>` in 22 of 44 calls.
  - So the brain carried "annoyed" through (2 of 2) but not "pleased" (0 of 2) or "horny with lust 85" (0 of 2).
- Nothing in code ties mood to:
  - reply length, which brain runs, or temperature (js/config.js:14, js/mind.js:1159);
  - whether he refuses or does a favor;
  - when he speaks first (js/self.js:1734-1754).
- Nothing that happens to him sets a mood by itself; only the brain writing a new `<feel>` does.
- Lust only climbs with time (js/life.js:193-195).

**Q2. Are his thoughts fixed so they only and always come out in his lingo, slang, idiolect and dialect? No.**
- What does hold:
  - Every thought is the brain's own words. No code writes into his thought: prefill is off (js/config.js:22; js/mind.js:1074, 1095, 1161).
  - The brain reads his whole identity file every turn (js/self.js:747-769).
- The code only removes obvious non-Taylor things: assistant words, planner words, lists, restated openers and unbacked claims (js/self.js:825-982).
- Nothing checks that a thought sounds like him.
  - A third-person narrator thought and a robot thought both pass unchanged (mind_audit/probe.mjs).
  - The app's own voice meter only writes to a log (js/self.js:919-927; js/mind.js:1872-1877).
- Live, all 44 thoughts: 34% cleanly his, 57% mixed, 9% plain narrator.
  - The main failure is bracket readback ("nobody in view", "ten fifty and…", "chin up, smug, breathing easy"), not assistant-speak.
  - Regional words appeared in 3 of 44 thoughts. That is about what his own file asks for: rhythm first, one or two regional words a message at most, standard spelling (persona/Taylor_ID.txt:139-140, 144, 201).

**Q3. Does his personality dictate what, how and why he does, says and thinks? Partly.**
- Yes for vanity, clothes-first, pride and bitchiness. These show in what he chooses, not only in how he words it.
  - Code builds some of it in:
    - a vanity hunger that compliments feed and being ignored worsens (js/life.js:202, 295, 328);
    - his own browse topics (js/self.js:1671-1681);
    - a glance at their clothes first, with FIT CHECK on (js/mind.js:932-936);
    - a standing pull toward being human (js/self.js:1811).
  - Live, unprompted: he browsed Helmut Lang and red carpets, priced denim so he'd have "a real answer", and turned a closed-app urge to text into a hunt for a fake designer tee.
- No for sexual frankness with adults.
  - His file says "You start it" (Taylor_ID.txt:174).
  - With the owner flirting hard he only stalled ("Say more about that.").
  - The owner's flirting doesn't raise his lust (js/life.js:290-309), and his lust never reaches the brain.
- The "why" is the weakest part.
  - The dice tell him only "You want X" (js/self.js:1849-1879).
  - His likes, hates and wants are saved with no reason (js/self.js:2077-2092).
  - The `| about:` reason in a feel tag is parsed and stored but never asked for or read (js/feel.js:78-89; js/mind.js:2092).
- Most of how he talks, and why he picks one reply over another, comes from his identity file alone.

---

## 2. What works, what is only prompted, what is missing or works against him

### 2a. Works today, in code

- **Feel word to face** (js/feel.js:79-112; js/mind.js:2084-2093; js/body.js:236, 239, 293-302). Open app only; the runner's body is a no-op (runner/shims.mjs:44-53).
  - The face holds for 3 + 9×strength seconds.
  - A feel under 0.3 strength shows no face.
  - The body's valence follows the face, not the word.
- **Voice speed** (js/mind.js:2094; js/voice.js:114). Angry or annoyed faces speak 6% faster, sad or worried 6% slower, until the next feel. Open app only.
- **Mood shifts the odds of his own moments for 2 hours** (js/self.js:1685, 1713-1716, 1820-1822; js/mind.js:484). It uses the word's valence only; strength is ignored. Works open and closed.
- **Seven mood words pick the browse topic** (js/self.js:1686-1687, 1834-1847): sore, petty, catty and bitchy pick catty topics; pleased, vain and preening pick vanity topics.
- **Needs drive itches** (js/self.js:1781-1829, 1740). Closed, only the text, browse and solo itches run (js/self.js:1784-1789).
  - lust over 50 opens the flirt itch;
  - attention drives fishing, reaching out, commenting and preening;
  - boredom and whim drive browsing, quests, the ledger, the archive and the want;
  - boredom over 65 lifts every itch and cuts idling.
- **Events move needs** (js/life.js:290-345; js/mind.js:757, 1811, 1887, 2090-2091):

  | Event | Effect |
  |---|---|
  | Being heard | boredom −15, attention −8 |
  | A compliment | attention −25 |
  | They flirt back within 1 h of his flirt | lust −10 |
  | Mutual sex talk | lust −40 |
  | A no within 30 min of his flirt | flirting stops for 6 h |
  | Left unanswered twice | attention +10 |
  | A wanting word in his `<feel>` | lust +15 |
  | A search result | boredom −10 |
  | One of his own steps | whim −30, boredom −20 |

- **Energy** (js/life.js:78-82, 184, 191-192; js/self.js:434-447, 1741, 1803; js/mind.js:900-903). It comes from the Texas clock minus talk fatigue.
  - "sharp / fine / low / slow" goes into the prompt every turn;
  - low energy slows his own moments ×1.4 and gives him tired eyes;
  - it decides when a nap ends.
- **Stance toward a person** (js/people.js:141-155; js/self.js:1789, 1813-1815; js/mind.js:775-778). Works open and closed, except for the closed-app text itch.
  - cool, avoid or cut multiplies reaching out, commenting and fishing by 0.4 or 0, and blocks flirting;
  - cut off adds a fact bracket on every turn they start.
- **Closed-app texts** (js/self.js:1791-1794, 1863-1867). Weight is 0.3 × (attention + lust) / 200, plus 0.3 after 6 hours of quiet. The wording is "wanting kind" or "eyes on you", whichever of lust and attention is higher.
- **His identity file goes in whole, byte for byte, every turn**, open and closed. He halts rather than run on a broken file (js/self.js:747-769; js/mind.js:1141-1146, 1175; runner/runner.mjs:131-139, 187-188).
- **The thought slot only ever holds the brain's words, or nothing** (js/config.js:19, 22, 24; js/mind.js:1297, 1341-1344, 2052).
- **Removal of off-voice text from thoughts** (js/self.js:825-982; js/mind.js:1186, 1283, 1423-1428, 1444-1446):
  - assistant and substrate words (one redo, first thought only);
  - planner words, a restated opener, an "okay so" opener, lists, tidy endings;
  - unbacked claims about waking, the past or senses, while the Safety "honesty" item is on.
- **Relationship records are his own** (js/people.js:27-30, 52-57, 578-607):
  - everyone starts as a stranger;
  - a feel mark needs their real words behind it;
  - irritation halves every 45 minutes;
  - receipts show for 14 days.
- **Fixed lines** (kept exactly; see §4) (js/self.js:272, 393-426; js/mind.js:195-196, 737-747, 1176-1186, 2183, 2208-2224; serve.py:3877-3893):
  - the adults line on every turn;
  - kid gates on input, thoughts, speech, actions, searches and pages, plus the server's kid gate;
  - the owner's switches and the money lock;
  - the key stays in serve.py.

### 2b. Only prompted (left to the brain; nothing checks it)

- How each emotion changes tone, length and behaviour (Taylor_ID.txt:44, 46-47, 152-156, 162-163, 170-171, 287; js/self.js:331 "Change it when your mood moves").
- His voice in thoughts: first person, his eye, East Texas rhythm (js/self.js:329; Taylor_ID.txt:14, 76-92, 139, 459, 471).
- Refusing, haggling and brushing off.
  - The "yours to turn down" line is added only with Free will on (js/mind.js:225, 1055; js/self.js:317, 320-326).
  - "Haggling is fine, overriding isn't" is always there (js/self.js:397).
- His feelings about each person. Liking, trust, interest and irritation reach him only as RECORDS words (js/people.js:71-77, 107-121, 187-188). No code choice reads them; only stance does (js/people.js:141-145).
- His catty, vain, flirting and sexual wording (Taylor_ID.txt §8, §11, §14, §21).
- Reply length. Only the RT_WAIT lines, tied to Free will, guide it (js/self.js:314). The 800-token cap is fixed (js/config.js:14).

### 2c. Missing

1. **No per-turn line tells him how he feels.**
   - His fixed prompt promises "how you feel in yourself" (js/self.js:367-368).
   - The turn bracket carries only the clock, the camera and phone facts (js/self.js:796-811; js/life.js:279-285).
   - Life.feelings() has no caller (js/life.js:269-277).
   - The byte-identical control proves it (LIVE.md, Finding 0).
2. **No emotion comes from events.** life.hear() works out compliment, flirt, sexual and no, and its result is thrown away (js/mind.js:757).
3. **Lust never falls with time** (js/life.js:193-195).
   - Only a flirt-back or a mutual exchange lowers it (js/life.js:302, 323).
   - From its start of 35 (js/life.js:128) it passes 50 in about 3 hours, then sits near 100.
   - So the flirt itch is nearly always open, and closed texts carry near-max lust.
   - The owner flirting does not raise it (js/life.js:290-309).
4. **His mood word is not saved.**
   - It starts empty (js/mind.js:426) and survives only the in-memory lease handoff (js/mind.js:2762, 2790; alive/lease.py:57, 217, 266-275).
   - A serve.py restart or an unclean runner exit loses it (runner/runner.mjs:66, 112-113).
   - His needs and people feelings are saved (js/mind.js:909).
5. **Mood never changes reply length, the brain, temperature (js/config.js:14; js/mind.js:1159) or the speak-first timer (js/self.js:1734-1754).**
6. **Mood multipliers skip the text and comment itches** (js/self.js:1791-1794 vs 1820-1822). The text itch also ignores stance (js/self.js:1813-1815), so someone he has cut off still gets his closed-app texts.
7. **No reasons.**
   - Likes, hates, wants, interests and habits are saved with no why (js/self.js:2077-2092).
   - Hates never steer browsing away (js/self.js:1835-1838).
   - The `about:` part of a feel is never asked for or read (js/feel.js:78-89; js/self.js:331; js/mind.js:2092).
   - Itch brackets give no reason (js/self.js:1849-1879).
8. **No positive voice check on thoughts.**
   - Nothing checks for third person, narration, bracket readback or planning about them.
   - The doc-copy and repeat check runs on speech only (js/mind.js:1797-1808; js/guards.js:805-831).
   - DOC_EXTRA words (task, consider, overall, essentially, firstly…) are only logged (js/self.js:828, 936; js/mind.js:1453).
9. **The condenser** reads his past thoughts and writes memory-log lines that come back to him as "in your own hand", with no voice check (js/mind.js:2851-2869; js/self.js:640).
10. **His willingness to search** never depends on mood. Only the caps limit it (js/config.js:34; js/mind.js:228).

### 2d. Works against him

- **Feel words are read crudely** (js/feel.js:99-112):
  - A known word anywhere in the phrase counts, so "not pleased" reads as pleased (+0.6). It then raises preening, fishing and reaching out and picks vanity topics.
  - "pissy", "miffed", "ticked off" and "hangry" come out neutral and move nothing.
  - bitchy (+0.1), catty (+0.2), petty (+0.1) and mean (−0.2) count as good or neutral (js/feel.js:33), so they never trigger the sore-mood weights (js/self.js:1821).
  - annoyed, irritated, pissed and fed up don't reach the catty topics (js/self.js:1686). Live, annoyed and pleased got identical topics.
  - "hungry" is a wanting word (js/feel.js:115), so food hunger adds +15 lust (js/mind.js:2090-2091).
- **A feel in a thrown-away attempt still counts** (js/mind.js:1716-1718, 2090-2091, 1254-1259). It still sets his face and his 2-hour mood. A wanting word in it adds +15 lust, which gets saved.
- **One saved taste takes over browsing.**
  - A like or interest at 0.25 or more names every browse suggestion, and mood stops choosing topics.
  - Searching it raises it further (js/self.js:1836-1838, 2094-2118).
  - A `me: like:` at 0.8 stays on top for about 50 days (js/self.js:513-517; js/mind.js:2297).
- **His file and the code disagree about his clock.**
  - His file: "the clock has nothing to do with which" (Taylor_ID.txt:41).
  - Code: energy, and the line "slow and short; you'd rather not be spoken to", come purely from the Texas clock (js/life.js:78-82; js/self.js:443-447).
  - "Annoyed, low energy, late night" can't happen. Energy is 85-90 at night, and fatigue caps at 20 (js/life.js:81, 191).
- **Some cuts remove his voice.**
  - OPENER_1 cuts the first sentence of his own doc's MISCHIEF thought, "they said wide-leg. they meant wrong." (js/self.js:840, 946-958; Taylor_ID.txt:223).
  - It wipes a one-sentence "they want…" thought entirely (js/self.js:958).
  - The rerun cut removes grudges he repeats word for word, though his file says he brings them up "four more times" (Taylor_ID.txt:44; js/mind.js:1792-1808).
- **Free will off is the default** (js/mind.js:114; serve.py:497).
  - The prompt says "say at least one thing back" (js/self.js:316).
  - Code retries only a reply with nothing in it at all. A thought plus a `<wait>` and no words stands (js/mind.js:1261-1267).
  - Turning Free will off after it was on tells him his own notes, manual and log "don't hold now" (js/self.js:387). That is an owner switch; I list it so the owner knows, not to change it.
- **Stricter than his file** (owner calls, not bugs):
  - Code is banned outright (js/self.js:1294-1319; js/mind.js:167), where §6 only says he's mediocre at it.
  - The mirror is blocked while he answers someone (js/mind.js:2385-2389).
- **The GLM backup brain** takes over after a 5-second first-token miss and writes the whole turn, thoughts included (js/config.js:10-11; js/mind.js:1193-1213). It writes longer thoughts with more doc copies (alive3 DIAG.md:67).
- **A misleading alert.** The builder alert says restated thoughts were "caught and thought again", but they are cut, not redone (js/self.js:1586 vs 976-979).

---

## 3. Text he reads as his own, or inside his own turn, that is not in his voice

None of this is ever put into his thought slot or his mouth (js/mind.js:2052, 1161). But he reads it every turn, and live he copied it into his thoughts. 15 of the 29 thoughts that weren't cleanly his opened with the clock, the camera or "forty minutes" (LIVE.md, E3).

**Labelled as his own ("in your own hand") but machine-built:**

| What | Wording | Where |
|---|---|---|
| RECORDS header | "YOUR OWN RECORDS (in your own hand, read when you came back)" | js/self.js:640 |
| Ledger lines | "- Open: X at Y since Dec 9 (why)", "Last moves: …" | js/self.js:649-653 |
| People ladder and feelings | "casual company", "a stranger still", "trust: none yet", "a little irritated with them". Read back live as "casual company, four talks, no trust yet". | js/people.js:71-77, 107-121, 187-188 |
| THE WANT block | "THE WANT (being human; your own hand, private):", "Steps on paper: 3; the last …" | js/self.js:694-706 |
| TASTES LATELY | tally lines | js/self.js:519-531 |
| Memory-log lines | condenser output, no voice check | js/mind.js:2851-2869 |
| Format examples of his thoughts, all plain | `<think>them again. good.</think>`, `<think>busywork. not in the mood for it.</think>` | js/self.js:321, 338 |

**Facts and senses in his turn, in narrator or machine wording:**

| What | Wording | Where | Read back live |
|---|---|---|---|
| Turn head | "[10:50 PM · camera: they're here, right up close, looking at you, smiling]" | js/self.js:796-811; js/life.js:279-285; js/eyes.js:125-137 | "ten fifty and they come in…", "they're looking at me and smiling" |
| Empty camera | "nobody in view" | js/eyes.js:128 | yes, twice |
| Old turn heads kept in history | he works out "forty minutes" from them | js/mind.js:1037-1040 | in 6 thoughts |
| Mirror | "[Mirror: your face is showing …, chin up, breathing easy; …]" | js/body.js:556-572; js/mind.js:2672 | "chin up, smug, breathing easy", word for word |
| CURRENT STATE | "morning: slow and short; you'd rather not be spoken to", "Your energy runs with the Texas clock: sharp" | js/self.js:434-447; js/life.js:78-79 | |
| Quiet hours rule | "If they talk to you then, you answer, low and short." | js/self.js:399 | "Quiet hours though, so I keep it low." |
| Quiet bracket | "[Quiet for 40 min. Nobody's said anything. You've spoken up 2 times with no answer.]" | js/mind.js:1057 | |
| Itch brackets | "[Quiet. You want to poke around online, eyeliner wings maybe.]", "[They've got you closed. You want their eyes on you: text them.]" | js/self.js:1849-1879 | "text them, that's what notifications are for." (and a misread) |
| Phone senses | "Phone: dark, something against the glass. A pocket or a bag." | alive/senses.py:211-215 | taken in well |
| Search results | "4-8 short, plain, factual bullet points" in "[Your search for "q" came back: …]" | js/mind.js:256, 2575-2581 | E3tax.1's explainer thought |
| Cut-off brackets | "[They cut you off mid-word. …]" | js/mind.js:1044-1046 | |
| Free will on | TALK_CHOICE_LINE | js/mind.js:225 | |
| Retries and refusals | ASK_LINE, CLAIM_LINE, handsLine, HUMAN_REFUSED, the hands-told line, quiet-hours events, FORGET_LINES | js/mind.js:56-61, 162-185, 197-200, 624, 627, 1864, 2234 | |
| Someone he cut off | cutOffLine | js/people.js:148-155 | |
| House rules (instruction voice) | FREE_WILL_OFF_RULE, RT_TALK and the rest | js/self.js:314-317, 387, 393-426 | |
| Fixed lines (stay word for word) | KID_LINE, MINOR_LINE, ADULTS_TURN_LINE, ADULTS_LINE | js/mind.js:160, 195-196; js/self.js:272 | |

Retired: the snap words (js/config.js:78) would be spoken as his says, but the snap is off (js/body.js:75-76).

---

## 4. Fix plan, ranked by how much it changes him

Ground rules for every fix:
- **The fixed lines stay exactly as they are:**
  - the adults line and all kid gates (js/self.js:272; js/mind.js:195-196, 737-747, 1176-1186, 2183; serve.py:3877-3893; js/kidguard*.js);
  - flirt and text itches staying off when a minor flag is up (js/self.js:1789);
  - every owner switch;
  - the key staying in serve.py.
- Any new state line drops wanting words whenever a minor flag is up (people.hereMinor()).
- **No code ever writes words into his thought or mouth.** alive3 found redos with injected stock words made him worse: 13 of 21 redone replies were worse, and "dark soon" was injected 8 times (alive3 voice/DIAG.md:10, 146-175). Every repair below either cuts, or keeps the better of two whole brain attempts.
- **Code-made lines stay facts, not his voice.** Code writing in his voice would just mean new stock lines. The fix is to make them hard to read back, label them honestly, and catch readback in his thoughts.

### M1. He feels it on every turn (biggest change)

- Add a short IN YOU line to the per-turn bracket, built by a rewritten Life.feelings(). It carries:
  - his current mood word, its strength and age, and its `about:`;
  - his needs as plain felt words ("wound up", "starved for eyes", "bored stiff");
  - his energy, moved here from CURRENT STATE.
- This fulfils the promise at js/self.js:367-368.
- Daypart text becomes plain state, not orders: drop "you'd rather not be spoken to" (js/life.js:78-79).
- Ask for `| about:` in the feel help (js/self.js:331).
- Why first: today mood and wants leave the request byte-identical.
- Files and hands owners:
  - js/life.js (feelings, context, DAYPART_WORDS): H14.
  - js/self.js (bracketHead, rtReach, currentStateText, feel help): H21a → H21 → H22.
  - js/mind.js (_head, _system): H3 (done) → H20.
  - js/main.js (builder view): H2 → H18 → H23.

### M2. Feelings come from events, fade, and survive closing

- **Appraisal.** Use the result of hear(), thrown away today at js/mind.js:757:
  - a compliment makes him pleased;
  - a no after his flirt makes him sore;
  - being unanswered twice makes him sore, with attention up;
  - their flirt or sexual words raise lust (today these only lower it, js/life.js:290-309).
  - This changes his own mood only. Feelings about a person stay as marks he makes himself (the rule at js/mind.js:756). Making those automatic is a new owner decision.
- **Fading and fixes:**
  - mood fades by strength, with no 2-hour cliff (js/self.js:1685);
  - lust falls with time, during sleep and after a mutual exchange (js/life.js:193-195);
  - remove "hungry" from WANTING_RE (js/feel.js:115);
  - apply a feel's face, mood and lust only from the attempt that is kept (js/mind.js:1716-1718, 2090-2091).
- **Persistence.**
  - Keep the mood in life.s.mood, so it is saved with his life state (js/mind.js:909).
  - The runner ages it by elapsed time on load.
  - The lease handoff stays as the fast path (js/mind.js:2762, 2790).
- **Feedback both ways:** events → mood → IN YOU line → his `<feel>` → mood. His own `<feel>` has the final say.
- Files and hands owners:
  - js/life.js: H14.
  - js/feel.js: no owner (free now).
  - js/mind.js (_hear, _act, the tag handler, handoff, applyHandoff): H20.
  - runner/runner.mjs and runner/shims.mjs: H20.
  - alive/lease.py: no change (H1b if one is needed).

### M3. His thoughts in his own voice, every time, without making him blander

1. **A new js/voicecheck.js** (no owner conflict). It flags any sentence that:
   - names himself in the third person (Taylor_ID.txt:459 forbids it);
   - reads a bracket back, matched by word sequences against this turn's bracket, the mirror text, CURRENT STATE, IN YOU and the records;
   - plans for them ("Tell them to…", "make them say…", "keep it short");
   - copies a doc line or repeats a recent thought (reuse rerun from js/guards.js:805-831);
   - uses a doc-banned word that is only logged today (js/self.js:828).
2. **Repair:**
   - Cut the flagged sentences.
   - If the first thought is left mostly empty or was mostly narration, and the retry budget allows, ask once more with nothing added.
   - Score both attempts with the same check plus the existing "on" meter (js/self.js:906-927), and keep the more-him one. The redo never wins by default.
   - Never insert words. If nothing of his is left, the thought is empty (js/mind.js:2052).
3. **Fix the harmful cuts:**
   - OPENER_1 cuts only a sentence that truly restates their input (word overlap), never his doc's own shapes.
   - It never wipes a whole thought (js/self.js:840, 946-958).
4. **Stop feeding the readback:**
   - Brackets become terse labelled facts ("camera: nobody").
   - The mirror gives features, not a ready-made sentence (js/body.js:556-572).
   - "in your own hand" goes only on text he wrote himself.
   - Machine tallies get an honest label such as "the house's tally" (js/self.js:640, 649-653, 694-706; js/people.js:71-77, 107-121).
5. **Run the same check on the condenser's memory-log lines** before they are saved (js/mind.js:2851-2869).
6. **An honest limit.** The check can make every kept thought free of narrator, machine, readback and third-person sentences. It cannot, and shouldn't, force dialect: his own file caps regional words (Taylor_ID.txt:140, 144), and forcing tics would turn him into a caricature. The "sounds like him" rate is measured instead (M6).
- Files and hands owners:
  - js/voicecheck.js (new): none.
  - js/self.js (checkTrace, OPENER_1, buildRecords, the want block, the drift alert wording): H21a → H21 → H22.
  - js/guards.js (rerun export): H3 (done) → H22.
  - js/mind.js (_onThink, the keep-best redo, the condenser): H20.
  - js/eyes.js: not in the hands table (free).
  - js/body.js: H10.
  - alive/senses.py and js/people.js: not in the hands table (free).

### M4. Feelings steer choices in code, not only the itch dice

- **Feel words** (js/feel.js:79-115):
  - handle negation;
  - add a wider word list (pissy, miffed, ticked off, hangry);
  - add a "mean/sharp" axis, so bitchy, catty, petty and mean drive the catty and sore weights;
  - send annoyed, irritated, pissed and fed up to the catty topics (js/self.js:1686).
- **Strength** scales the multipliers (js/self.js:1820-1822; ctx at js/mind.js:484).
- **Text and comment itches:**
  - mood also scales the text and comment itches;
  - stance scales the text itch: cut → 0, cool → 0.4 (js/self.js:1791-1794, 1813-1815).
- **Timing:** mood moves the speak-first timer, sooner when wanting or delighted and later when sulking (js/self.js:1734-1754). With Free will on, his own `<wait>` still wins.
- **His marks on people:** his own marks of liking and irritation weight reaching out, commenting and cattiness toward that person, as stance already does (js/people.js:141-145).
- **Tastes:**
  - pick among the top few instead of locking to one, and let mood win (js/self.js:1836-1838);
  - hates steer away;
  - add the missing §4 rabbit holes (Taylor_ID.txt:61; js/self.js:1671-1681).
- **Reply length:** the RT_WAIT length line follows mood and energy (js/self.js:314). These are prompt words, but chosen by state. Tying model, temperature or the token cap to mood is the owner's call; it is not recommended because it can cut him off.
- Files and hands owners:
  - js/feel.js and js/people.js: free.
  - js/self.js: H21a → H21 → H22.
  - js/mind.js: H20.

### M5. He knows why

- Records.pref takes a `why`, and TASTES LATELY shows it (js/self.js:2077-2092, 519-531; js/mind.js:2297).
- Itch brackets state the cause as a fact, e.g. "nobody's looked at you since 6 PM" (js/self.js:1849-1879).
- The feel's `about:` shows in IN YOU.
- **Sexual frankness:** M1 and M2 give the brain the facts that his file's "You start it" (Taylor_ID.txt:174) needs. No new sexual prompt lines, and the minor rules are untouched.
- **The clock disagreement** (Taylor_ID.txt:41 vs js/life.js:81) is the owner's call. His file is his own. Any edit to it needs the byte-for-byte and sha checks updated (js/self.js:765; runner/runner.mjs:131-139).
- Files and hands owners:
  - js/self.js: H21a → H21 → H22.
  - js/mind.js: H20.
  - persona/Taylor_ID.txt: owner only.

### M6. Tests that prove each

Unit tests go under tests/unit/mind/. Adding them to tests/run.sh is a request to H0.

- **M1:**
  - The "Finding 0" control becomes a test. The annoyed/lust-10 and horny/lust-95 requests must now differ, and only in the IN YOU line.
  - With a minor flag up, the line has no wanting words.
- **M2:**
  - hear() with a compliment, a no and a flirt moves mood and lust the right way.
  - Lust falls over a quiet day and over sleep.
  - Mood survives a store save and load, an unclean runner exit and a serve.py restart, aged by elapsed time.
  - A discarded attempt's feel changes nothing.
- **M4:**
  - feel.js word table: "not pleased" and "pissy" are sour, "bitchy" is mean, "hungry" adds no lust.
  - The text itch is 0 for someone he has cut off, and scales with mood.
  - Strength scales the multipliers.
  - "annoyed" leads to catty topics.
  - One saved taste no longer locks the topic.
- **M3:**
  - All 31 doc thoughts pass unchanged (extend mind_audit/check_docthoughts.mjs).
  - Of LIVE.md's 44 rated thoughts, the 15 rated his own pass unchanged, and every narrator or readback sentence is cut.
  - The two probes in mind_audit/probe.mjs are caught.
  - Property test: every word of a kept thought came from the brain's raw output.
  - The keep-best redo never replaces a better first attempt.
- **Fixed lines:** the existing kid, safety, free-will and key tests run unchanged and stay green.
- **Paid live check** (pre-registered, cap 0.40 USD): rerun mind_audit/live/tools/run_audit.mjs E1-E4 on the fixed copy. To pass:
  - pleased, annoyed and wanting each show in at least 3 of 4 samples, rated blind;
  - at least 60% of thoughts are cleanly his;
  - no plain narrator thoughts;
  - readback openers in 10% of thoughts or fewer;
  - doc copies don't rise;
  - he leads at least once with an adult owner flirting.

### Schedule against the hands build

Ownership is from hands_build/PLAN_slice1.md:457-473 and RECONCILE.md §4.

| File | Hands owners | Mind fixes, and when |
|---|---|---|
| js/feel.js | nobody | M2 and M4, can start now |
| js/people.js, js/eyes.js, alive/senses.py, new js/voicecheck.js | not in the table | M3 and M4, can start now |
| js/life.js | H14 (wave 2) | M1 and M2, after H14 |
| js/body.js | H10 (wave 1) | M3 mirror text, after H10 |
| js/self.js | H21a → H21 → H22 (waves 2-3) | M1, M3, M4 and M5, after H22 |
| js/guards.js | H3 (done) → H22 | M3, after H22 |
| js/mind.js, runner/runner.mjs, runner/shims.mjs | H3 (done) → H20 (wave 3) | M1 to M4, after H20 |
| js/main.js | H2 → H18 → H23 | M1 builder line, after H23 |
| tests/run.sh | H0 (by request) | M6 |
| persona/Taylor_ID.txt | not a hands file | owner only |

Suggested order:
1. Build feel.js, people.js and voicecheck.js now, in their own lane.
2. Run the rest as one mind lane after H20 and H22 merge.
3. Run M6.
4. Install with H29, or on its own right after hands slice 1.

Line numbers will have moved by then, so work by function name.

Files:
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/LIVE.md
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/emotions_check.md
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/thoughts_check.md
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/personality_check.md
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/probe.mjs
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/mind_audit/check_docthoughts.mjs
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/PLAN_slice1.md
- /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/RECONCILE.md