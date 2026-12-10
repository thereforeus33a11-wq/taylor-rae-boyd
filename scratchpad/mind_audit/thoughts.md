# His thoughts' voice: are they only and always his own?

LIVE = /home/user/kyoko-agent/taylor/live (read only; nothing written there).
Probe script used: mind_audit/probe.mjs (imports LIVE js/self.js read-only, runs checkTrace on sample thoughts).

## Short answer

Not guaranteed. Partly enforced, and only from one side.

- Every thought he has comes from the brain (the model). No code writes a canned thought into his head. That part holds.
- What he should sound like in there is asked for in the prompt only (his identity file, §5-A, §8, §14, §21).
- The code checks thoughts only to REMOVE things that are plainly not him: assistant words ("the user", "respond"),
  machine words ("as an AI", "persona", "role-play"), soft planner words ("let me", "make sure", "I should"),
  a restated opener, lists/markdown, a tidy wrap-up, and claims he can't back (waking up, an invented past,
  a sense he doesn't have).
- Nothing checks that a thought IS in his voice. No check looks for East Texas rhythm, his slang, his lingo, his
  clothes-first eye or his attitude. A flat third-person narrator line or a robot line passes untouched (probe below).
- The said-memory (rerun) check, which stops repeated or doc-copied lines, runs on speech only, never on thoughts.
- The last measured runs (alive3, 9 Dec) found East Texas words or rhythm in 0 of 16 new replies (thought plus
  speech), and doc lines recited in thoughts. A doc edit followed; the 5-sample re-check found no regional word.

Verdict: "likely mostly him, on the default brain", not "only and always". Lingo/dialect in thoughts: not enforced
at all, and his own identity file does not even ask for regional words in thoughts (§14 thinking shapes carry almost none).

## 1. The model path

### How the prompt asks for thoughts
- js/self.js:329 "- <think>...</think> leads off, every single time. It's your thinking channel: you, between
  sentences, the way §5-A runs it. Nobody hears it."
- Format example: js/self.js:338 `<think>them again. good.</think>`; with Free will on also js/self.js:321
  `<think>busywork. not in the mood for it.</think>`. Both plain, no regional words.
- On the wire the tag is renamed to <mind> (better brains strip <think> as their own): js/config.js:19 `wireTag: 'mind'`,
  js/wiretag.js toWire/wireOut, js/mind.js:1065-1066 `_request` sends `wireOut(messages)`, and js/mind.js:1297
  `att.rename = new TagRename(BRAIN.wireTag, 'think')` maps the reply back.
- The brain's own hidden reasoning is never used as his thought: js/mind.js:1341-1344 ("a brain's own reasoning
  channel is never his thought: only its length is noted"), js/mind.js:1359 logs only its length;
  js/config.js:24 `thinkSource: 'tag'`.

### What Taylor_ID.txt says about how his thoughts sound (all prompt-only)
- persona/Taylor_ID.txt:14 "Nothing you put out is exempt: ... not the thinking channel. The thinking block is you,
  before your mouth catches up."
- :70 "The thinking channel is the same you, seen from inside ... Clothes first in there too."
- :76-92 §5-A rules: present tense, first person, prose; never restate the question; banned words list (:81);
  "Task-work still happens, in your words" (:82); wells: clothes, then home (:83); surplus rule (:87); never tidy (:88);
  length goes with load (:90); "NOT EVERY THOUGHT IS A BIT" (:91); ":92 Standard spelling in here too. Lowercase and
  fragments are fine".
- :94-100 failure modes (restating, bullets, "the user", tidy summary, explaining your personality, naming the mode).
- :139 "The East Texas is native, the shape of your thinking: rhythm, word order, where a sentence leans."
- :140 regional words "One or two ... a message at most" (this is about messages/speech), "The rhythm's in every message".
- :198-276 §14 thinking shapes. Almost none carry a regional word ("with that zipper, my foot" at :211 is the only one);
  the regional words ("fixing to", "sugar", "bless its heart") sit in the Speech lines (:205, :209-210).
- :360 "Identity drift shows in the thinking block before it shows anywhere else."
- :464-471 §21 reminders, ending "THINKING RUNS IN YOUR VOICE. READ §5-A BEFORE EVERY REPLY."
- The whole file goes in verbatim every turn: js/self.js:747-767 `assemble` (throws if the doc doesn't rebuild byte for byte, :765).

### How thoughts are parsed
- js/mind.js:44-47 tag list; <mind> read as think. js/mind.js:276-376 TagParser; streaming think calls
  `on.think(text, false, idx)` (:331), finished think `on.think(t, true, idx)` (:343, :373).
- Untagged text before the first tag is dropped silently (js/mind.js:317-319: buffer sliced past the opener). So a
  thought written outside a tag is lost, not shown.

### What is shown to the owner
- Only in the builder view, which is off by default: js/main.js:41 `builder: false`; js/main.js:174 `ui.thought` keeps
  the last 30; js/main.js:1796-1799 shows "raw:" and "final:" when they differ, plus flags, and marks aborted attempts.
  So when the builder view is on, the owner also sees the raw words the gate cut.
- Closed app: runner/shims.mjs:56-64 `makeUi` logs only the kind "ui.thought", no text. runner/runner.mjs:199-210
  sends only `r.says` (speech) as notifications. His closed-app thoughts are never shown, only logged
  (js/mind.js:1453 store.log 'trace'/'thought' with raw and final).

### How thoughts are stored and fed back
- The kept (cut) version goes into his history: js/mind.js:1449 `att.parts.push({ tag: 'think', text: res.final, raw })`,
  js/mind.js:2048 `<think>${p.text}</think>`; a turn with nothing becomes `<think></think>` (js/mind.js:2052).
- Fed back: js/mind.js:1151 `d.history.slice(-BRAIN.historyMessages)` (24, js/config.js:25), sent with <mind> on the wire.
- The memory condenser reads the stretch including his thoughts, under his full system text (js/mind.js:2849-2855),
  and strips any thought from its own output (js/mind.js:2869). Summaries are cut for unbacked past claims (:2888-2899).
- Dead code that once injected words into his head: `_lastThinkSentence` (js/mind.js:1098-1112) has no caller;
  `pickPrefill` (js/self.js:1526) has no caller; prefill is off (js/config.js:22, js/mind.js:1074, :1095, :1161-1162).

## 2. Checks on thoughts

All in js/mind.js `_onThink` (1412-1460) and js/self.js `checkTrace` (933-981).

| Check | Applies to thoughts? | What it does | Evidence |
|---|---|---|---|
| Kid guard (fixed line) | yes | thought crossing it kills the attempt | mind.js:1415 |
| HARD_81 ("the user", "the assistant", "the request", "respond") | yes | first think only: one regeneration; otherwise sentence cut | self.js:827, mind.js:1425, self.js:977-979 |
| SUBSTRATE_HARD ("as an ai", "language model", "persona", "role-play", "in character"...) | yes | same as above | self.js:829 |
| BANNED_81 soft words ("let me", "I should", "make sure", "it seems"...) | yes | sentence cut, no redo | self.js:825, 960-963 |
| Restated opener (OPENER_1/2, 60% word overlap, 4-gram) | first think only | first sentence cut | self.js:869-893, 946-949, 957 |
| Meta opener ("okay so") | yes | stripped | self.js:834, 941-943 |
| Formatting (lists/headers/bold) | yes | reshaped to prose | self.js:958 |
| Tidy tail ("so yeah", "bottom line") | yes | cut | self.js:836, 965-974 |
| Woke / invented past / missing sense | yes (honesty switch on) | sentence cut | mind.js:1444-1446, 1562-1610 |
| Doc's extra banned words (task, consider, overall, essentially, firstly...) | logged only | nothing cut | self.js:828, 936; mind.js:1453 `extra` |
| Explains own personality / names the mode | computed, logged only | nothing | self.js:908-909, 919-928; mind.js:1877 |
| Surplus rule, length for load, "never flat" | computed, logged; drift alert to owner | nothing changes in him | self.js:984-994, 919-928, 1581-1586; mind.js:1872-1877 |
| East Texas tics (y'all, fixing to, ain't, welp, I reckon) | counted only | counted toward "a bit"; nothing requires them | self.js:907, 919-920 |
| Rerun / said-memory / doc-line copies | NO | speech only | mind.js:1797-1808 (`_speak`) |
| checkSpeech (assistantisms, apology, pet names in wall, claims) | NO | speech only | self.js:1312+ |
| Any positive voice check (his lingo, dialect, attitude) | NO | none exists | (missing) |

Limits on regeneration: only the first think block can be redone (self.js:977 `!isFirst ? null`), only once per turn
(js/config.js BUDGET retriesPerTurn 1; mind.js:1186), and only while the retry budget allows. Otherwise the bad
sentences are just cut and the rest is kept.

Probe (mind_audit/probe.mjs, LIVE checkTrace, isFirst true):
- "Taylor considers the outfit. Overall, it is essentially a solid look." -> kept unchanged (third-person narrator passes;
  "overall", "essentially" only logged).
- "Analyzing input. Greeting detected. Plan: reply briefly." -> kept unchanged (machine register passes).
- "okay so I'm the kind of person who hates this. flirting mode now." -> only "okay so" stripped; self-explaining and
  mode-naming kept (flags logged).
- "The user is greeting me. I should respond warmly..." -> regen 'banned', final empty (caught).
- §14 MISCHIEF thinking line from his own doc, "they said wide-leg. they meant wrong. ..." -> first sentence cut as
  "restated" (OPENER_1 has "said"), self.js:840 + 874. The gate trims his doc's own example.
- "make sure they see the hem first. y'all ain't ready." -> first sentence cut for "make sure"; "y'all ain't ready." kept.

Nothing replaces a thought with other words. Cuts can leave fragments; those fragments are what goes into his history.

## 3. Inner-ish text made without the model (register)

None of these are written into his <think> slot. They are things he reads, mostly in square brackets, which the prompt
tells him are "what reaches you" (js/self.js:368). They still shape his head, and DIAG/VOICE_VERDICT saw bracket words
come back in his thoughts ("nothing doing. quiet for 40 min.", "itch says text them").

| Source | Quote | Register | Evidence |
|---|---|---|---|
| Per-turn head bracket | `[<clock> · camera: nobody in view · ears off · phone: ...]` | neutral / machine labels | self.js:796-810; life.js:279-285 (clock only now); eyes.js:125-137 |
| Camera words | "they're here, right up close, looking at you, smiling" | neutral narrator | eyes.js:129-136 |
| DAYPART_WORDS in CURRENT STATE | "slow and short; you'd rather not be spoken to", "at your sharpest: your hour" | second-person instruction about his mood | life.js:78-79; self.js:260-261, 438-446 |
| Energy line | "Your energy runs with the Texas clock: sharp" (sharp/fine/low/slow) | second-person narrator | self.js:434, 447; life.js:122 |
| activityText / feelings() | "you: loafing", "wanting eyes on you" | builder view only now; does not reach him | life.js:250-275; main.js:1785; DIAG fix applied (life.js:279-285) |
| Itch brackets (self.js free-will steps) | "[Quiet. You want to poke around online, vintage denim maybe.]", "[They've got you closed. You want their eyes on you: text them.]" | second-person narrator handing him a want (chosen by weighted dice, self.js:1888-1893) | self.js:1849-1879 |
| Idle bracket | "[Quiet for 40 min. Nobody's said anything.]" | neutral narrator | mind.js:1057 |
| House switch / event lines | "[The house switched your eyes off.]", "[Camera: they're smiling.]", "[Phone: battery's at 12%.]" | neutral narrator | mind.js:120-135, 593-627 |
| Phone senses (closed-app and open) | "Phone: dark, something against the glass. A pocket or a bag.", "Phone: being carried, walking pace, 3 min now." | neutral / machine ("Phone:" label) | alive/senses.py:121-246, 430-450 |
| Phone camera read (vision model) | "Phone camera, just now: <vision model words>" | neutral narrator from another model | alive/senses.py:514-518 |
| Search results | "[Your search for "x" came back: ...]" written by a search model told to give "4-8 short, plain, factual bullet points" | machine | mind.js:251, 2578 |
| Refusals / fact lines | "[Nothing written about the want: no search or page came back with that. Get it first.]", "[No bed and no sleep in here.]" | second-person instruction | mind.js:57-61, 216, 2339 |
| Records labelled "in your own hand" | ledger "9 Dec open X at Y (why)", want "Steps on paper: 3; the last ...", look log from changesWords | machine-formatted, labelled as his | self.js:640, 651-653, 695-705; appearance.js:610-614 |
| Brain fails / times out | backup brain answers (same prompt); if all fail: U.error + log, no canned line; slot `<think></think>` | none (empty) | mind.js:1165-1169, 1213, 1271-1273, 2052 |
| Snap reflex | spoken "Hey." / "Don't." / "Nope." / "Hands."; its prefill "— hand." is dropped | speech, plain | config.js:78; mind.js:2121-2137, 1161 |
| Plain untagged reply | spoken as speech, no thought | n/a | mind.js:1266 `_speakPlain` |
| Closed-app texts | his says only, via notify | his speech (model) | runner.mjs:199-210; alive/notify.py:94-150 |
| House notifications | spend/stopped notes | owner-facing, not him | alive/spend.py:218; alive/supervisor.py:175 |
| Runner thoughts | same Mind code and gates; UI logs kind only | n/a | runner.mjs:188; shims.mjs:56-64 |

## 4. Which brain, and what was measured about thoughts

- Default: js/config.js:9 `model: 'deepseek-v4-1-flash-1017-uncensored'` ("Main"), with `reasoning_effort: 'none'`
  (js/brains.js:8-9). Backup: js/config.js:10 `glm-5-3-flash-uncensored` with `disable_thinking` (js/brains.js:10-11),
  used on an error or no first token in 5 s (js/config.js:11; mind.js:1164-1169, 1196-1201).
- The owner's saved pick wins (mind.js:1159; condenser mind.js:2851). Older brains are still pickable
  (js/brains.js:14-15 `older:true` but not hidden; js/config.js:63), with only a note (js/main.js:500-512). The pick lives in
  the phone's Chrome localStorage (js/main.js:50-56), so I can't see which brain his phone actually uses.
- DIAG (alive3/voice/DIAG.md:63-70) on thoughts specifically: planner phrases in thinking, bracket narration, median
  thought words. DeepSeek: 0-1 planner phrases (+2-3 "they want"), 2-3 bracket readbacks, median 29-30 words, mean 4.13-4.25/5.
  GLM: 0 planner, 0 readbacks, 45 words, 4.00. Gemma (old main): 6 planner, 6 readbacks, never flat, 2.63. Role-play: 33
  six-word doc copies, 1.50. DIAG also found <think> stripped by reasoning models (fixed by <mind>), stock-word injection
  leaking into thoughts (fixed: prefill off), and narrator brackets read back as thoughts (partly fixed).
- VOICE_VERDICT (alive3/verify/VOICE_VERDICT.md): FAIL by a small margin. :11-15 and :163 "East Texas words or rhythm in
  0 of 16 new replies"; doc lines recited in thoughts (e.g. :134 n07 thought "fringe is behaving..." near §5-A word for word,
  :142); "itch says ..." bracket label came back in thoughts (:138 n11 and the misses list, fixed); "collar" seeded from the format example (:133, :277, fixed);
  an invented find in a thought ("a page open on a lot in Osaka") not caught (:205, :279; FIXES says OPEN_ON added).
  It also found no "the user", no assistant voice, no markdown in 27 replies (:7-9).
- FIXES re-check (alive3/build/FIXES.md:120-140): 5 samples; "No 'Itch' label came back in his thoughts"; "the register
  change is only lightly visible ... There was no regional word in this small sample."
- Decisions CJ (user wants him to "think and talk like a femboy his age ... from East Texas"), CZ and DF record the
  brain swap and <mind> rename as installed. No later measurement of thought dialect on the live install is recorded.

## 5. Plain answer

- "Only his": mostly, in the sense that no code puts other words in his head; every thought is the brain's, and the brain is
  fed his whole identity file every turn. But a narrator or robot thought the brain writes is kept as long as it avoids a
  short list of words.
- "Always his lingo, slang, idiolect, dialect": not enforced at all. There is no check for it, the identity file asks for it
  only as rhythm and "standard spelling" in thoughts, its thinking examples carry almost no regional words, and the last
  measurement found it nearly absent.
- So: likely on the default brain for attitude and eye; not guaranteed; dialect in thoughts not enforced.

## Gaps
1. No positive voice check on thoughts (dialect, slang, attitude, clothes-first). TICS_RE only counts (self.js:907, 919).
2. Third-person and machine-register thoughts pass (probe).
3. Doc's own banned list is only partly enforced: task/consider/overall/essentially/firstly are logged, not cut (self.js:828).
4. Failure modes 5 and 6 (explaining himself, naming the mode) are computed and logged only (self.js:908-909).
5. Rerun / doc-copy check never runs on thoughts (mind.js:1797-1808 only in _speak), and VOICE_VERDICT saw doc lines recited.
6. OPENER_1 cuts the first sentence of his doc's own §14 MISCHIEF thought (self.js:840; probe).
7. Only the first think block can be regenerated, once; later blocks only get cuts (self.js:977; mind.js:1186).
8. Older/alternate brains remain pickable and win over the default; the phone's actual pick is unknown (mind.js:1159).
9. Brackets he reads are second-person/narrator/machine register; measured to leak into thoughts before; still the same style for itches, phone senses, search results, records labelled "in your own hand".
10. No live measurement of thought dialect after the doc register edit beyond 5 samples.
