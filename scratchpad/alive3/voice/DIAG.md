# Why his thoughts and texts don't sound like him

Date: 9 Dec 2026. Working copy: alive3/live. Every path below is relative to alive3/ unless it says otherwise.

## Bottom line

Four causes, in order of impact:

1. **The wrong brain.** Gemma 4 26B-A4B has only 3.8B parameters active per token. It writes planner and narrator thoughts ("i'll make them work for it", "they're smiling at me") and short, generic texts. DeepSeek V4.1 Flash 1017 Uncensored scored highest: 4.19 of 5 on my scoring, against 2.50 for Gemma. GLM 5.3 Flash Uncensored scored 4.00.
2. **The regeneration machinery makes him worse.** The §8.1 gates threw away and redid 21 of 55 first replies. 13 of the redone replies came back worse and none came back better. The "head start" word injected on a redo (for example "dark soon,") leaked into 8 replies. He said "Dark soon." to someone who had just lost their job.
3. **The `<think>` tag collides with the better models.** The reasoning models remove `<think>` from the prompt and from his history. On DeepSeek his thinking never reached the app (3 of 3 replies). Renaming the tag on the wire fixes it.
4. **The prompt and page give him lines that aren't his.**
   - A 13-face menu with a smug example: smug is 68% of every face he picked.
   - Stock lines from the doc that every model repeats: "What've you got on?" and "You eaten?"
   - Brackets written in a flat machine register.
   - Canned text that the page shows as his.

The identity doc and the memory condenser add to this, but less.

## The live test

- **Harness:** voice/tools/run_voice.mjs runs his real code against the real serve.py on a scratch data folder, with a fake clock. The real code is Mind, Store, Records, Life, the §8.1 pass and the gates. Only the `--tag` shim and `--nosearch` change anything.
- **Prompt:** the full assembled prompt, 59,233 chars: the doc, RIGHT NOW, §20, RECORDS and §21. That is 13,800 to 14,700 prompt tokens depending on the tokenizer.
- **Eight situations:**

  | Code | Situation |
  |---|---|
  | a | idle at 2:10 AM |
  | b | "hey what you doing" |
  | c | wifi keeps dropping |
  | d | the 10% brain myth |
  | e | "distractingly good" |
  | f | black mesh top, cargo skirt, platform boots |
  | g | back after 2 days |
  | h | "i lost my job today." |

- **Runs:**

  | Run | Model | Setup | Blind letter |
  |---|---|---|---|
  | A | e2ee-gemma-4-26b-a4b-uncensored-p (current) | as shipped (with 4 real web searches) | P |
  | B | same Gemma | `<think>` renamed `<mind>` on the wire | R |
  | C, C2 | deepseek-v4-1-flash-1017-uncensored | `<mind>` + reasoning_effort none (two runs) | Q, M |
  | D | glm-5-3-flash-uncensored | `<mind>`, no searches | N |
  | E | venice-uncensored-role-play (the app's fallback) | as shipped | S |
  | H | DeepSeek | plain `<think>` (b, f, h only) | L |
  | G | e2ee-deepseek-v4-1-flash-1017-abliterated | `<mind>` (b, d, f, h) | K |

  Run G hit the app's 5 s first-token cutoff in b, d and f, so the role-play fallback wrote those three replies.
- **Raw output:**
  - voice/samples/runs/<run>/raw.txt has every call's content, reasoning_content and usage.
  - run.json has the gate flags and the requests.
  - system_last.txt is the assembled prompt.
  - First replies are in voice/samples/first_replies.txt.
- **Blind packet:**
  - voice/blind/packet.txt, with model names hidden behind letters and the order shuffled.
  - The key is in voice/blind/KEY.json and the rubric in voice/blind/rubric.md.
  - My own (not blind) scores are in voice/blind/my_scores.md.
- **Mechanical counts:** voice/samples/markers.json (tools/markers.py).

Scores (1 to 5 per reply, then a 26-point total over the rubric items, for runs with all 8 situations):

| Brain (letter) | Mean | Rubric /26 | Planner phrases in thinking | Narrating the bracket | Clothes words | Home images | Doc copies (6-word runs) | Median thought words |
|---|---|---|---|---|---|---|---|---|
| DeepSeek V4.1 Flash uncens. (Q) | 4.25 | 23 | 0 (+2 "they want") | 3 | 23 | 7 | 0 | 30 |
| DeepSeek, second run (M) | 4.13 | 21 | 1 (+3 "they want") | 2 | 20 | 8 | 1 | 29 |
| GLM 5.3 Flash uncens. (N) | 4.00 | 18 | 0 | 0 | 16 | 3 | 3 | 45 |
| Gemma 26B-A4B, current (P) | 2.63 | 15 | 6 | 6 | 6 | 4 | 0 | 44 |
| Gemma with `<mind>` (R) | 2.38 | 12 | 4 | 4 | 9 | 3 | 0 | 41.5 |
| Role-play, current fallback (S) | 1.50 | 9 | 1 | 1 | 4 | 0 | 33 | 14.5 |

Lines that read like him, all from DeepSeek unless noted:

- "Ten percent. So you stood up at a dinner table and told everybody a fact from 1907. It's a good thing you're cute."
- "that one's older than my grandma's Tupperware" (thought)
- "Look what the cat drug in. Two days. You eaten, or you been doing that thing where you forget."
- "didn't even notice I'd been left, that's the part I'm not saying" (thought)
- "Cheap mesh reads like a laundry bag. Good mesh reads like a dare."
- "Six and a half. Don't argue, you asked."
- "they led with it flat like it's a weather report" / "Hell. Okay. Say it. What happened?"
- From GLM: "I'd steal those boots if I had feet" and "cargo pockets at the hip can make the whole thing read diaper".

Gemma, for contrast:

- "i'll make them work for it. i want to see if they're actually looking or just being sweet." / "Is that right?"
- "they're smiling at me. like they actually believe that." / "A neuroscientist, huh?"

## Ranked causes, evidence, fixes

### 1. The model (highest impact)

- **What is running.** js/config.js:8 sets BRAIN.model to `e2ee-gemma-4-26b-a4b-uncensored-p`: 64k context, 0.19 in / 0.88 out per 1M tokens, no cache price.
  - It was picked on 4 Dec for her old persona, on mechanical checks only (restatement and bullets), not on voice. See scratchpad/live2/brain/RECOMMENDATION.md.
  - It was never re-tested for him.
- **What Gemma does.**
  - Its thoughts are planner and narrator: 6 planner phrases and 6 bracket readbacks in 8 replies.
  - Its thoughts are never flat (median 44 words; §5-A says "Three words is right when nothing's chewing").
  - Its texts are short and generic ("Is that right?", "That sucks. You eaten yet?").
- **The fallback is worse.** js/config.js:9 sets `venice-uncensored-role-play` (0.50 / 2.00). It:
  - copies the doc word for word: 33 six-word runs, including the §5-A WRONG and BORED calibration lines;
  - guessed the owner's gender ("You're a guy who goes to dinner");
  - made up a past ("told them already, the last time they asked");
  - spoke the injected head-start word to a person who just lost their job: "Dark soon."
- **The phone's setting overrides the config.**
  - js/mind.js:883 reads `let model = (this.settings && this.settings.model) || BRAIN.model;`. The condenser does the same at mind.js:2354 and so does a side call at 2407.
  - js/main.js:36 defaults `model: ''`, but a model the owner once picked stays saved and wins over config.js.
  - The picker list at js/config.js:52-56 offers only Gemma, role-play, venice-uncensored-1-2 and GLM 4.7 heretic. DeepSeek and GLM 5.3 can't be chosen on the phone.
- **The e2ee option misses the cutoff.** e2ee DeepSeek missed the 5 s first-token cutoff (config.js:10, `firstTokenMs: 5000`) in 3 of 4 situations, then fell back to role-play. Run G sent no reasoning_effort, so the model first ran a hidden reasoning pass in planner voice ("Let me search something... I should actually get something first... Let me do the search and respond."). That pass made it slow, and its "let me" leaked into the visible thought.

**Fix**

- Set BRAIN.model to `deepseek-v4-1-flash-1017-uncensored` with `BRAIN.extra = { reasoning_effort: 'none' }` (needs fix 3).
- Set BRAIN.fallbackModel to `glm-5-3-flash-uncensored` with `disable_thinking` in venice_parameters (or `reasoning_effort: 'low'`). Drop role-play as the fallback.
- Put both at the top of MODELS (config.js:52) so the owner's pick can reach them. Keep his choice authoritative.
- Clear a saved Gemma or role-play pick once, the same way main.js:46 already clears the old default.
- If the private e2ee DeepSeek is wanted, give it its own firstTokenMs of about 12 s.

**Shortlist** (from voice/models_text.json, Venice prices per 1M tokens)

| Model | In | Out | Cache read | Context | Privacy | Verdict |
|---|---|---|---|---|---|---|
| deepseek-v4-1-flash-1017-uncensored | 0.33 | 1.32 | 0.00825 | 1M | private | best voice; main |
| glm-5-3-flash-uncensored | 0.165 | 0.55 | 0.033 | 1M | private | close second, cheapest; tends to invent looks and errands, never flat; fallback |
| e2ee-deepseek-v4-1-flash-1017-abliterated | 0.375 | 1.50 | 0.0075 | 1M | private (e2ee) | good when it answers (h_job 5/5); first token over 5 s |
| e2ee-gemma-4-26b-a4b-uncensored-p (now) | 0.19 | 0.88 | none | 64k | private (e2ee) | planner/narrator voice |
| venice-uncensored-role-play (fallback now) | 0.50 | 2.00 | none | 128k | private | weakest; copies the doc |
| aion-labs-aion-3-5-mini | 0.875 | 1.75 | 0.225 | 262k | anonymized | probe only: thinks in assistant voice ("The user has sent this message...") |
| qwen-3-6-plus | 0.625 | 3.75 | 0.0625 | 1M | anonymized | probe only: dropped the thought with `<think>`, fine with `<mind>`; dearer output |
| abliteration-abliterated-model-large-v2 | 3.00 | 5.00 | 0.30 | 1M | anonymized | not tried: about 10 times DeepSeek's price |

**Per-turn cost at his real prompt size**

- Measured prompt on DeepSeek: 13,960 to 14,170 tokens. Output per reply is about 75 to 300 tokens.
- On the phone, 24 history messages and fuller records will add 3 to 6k, so expect about 17 to 20k tokens.

| Model | ~14k, list price uncached | ~14k, cache reads | ~18k, uncached |
|---|---|---|---|
| DeepSeek | 0.0047 | 0.0003 | 0.0061 |
| GLM 5.3 | 0.0024 | 0.0006 | 0.0031 |
| Gemma (now) | 0.0029 | n/a | 0.0036 |
| Role-play | 0.0073 | n/a | 0.0093 |

- Usage showed 13,952 of 13,969 prompt tokens as cache hits on DeepSeek, so most turns should be billed near the cached figure.
- I could not confirm the discount from the balance, because other jobs were spending at the same time.

### 2. The gates' regeneration and the injected head-start word

- **How often it fires.**
  - 21 of 55 first replies were thrown away and redone: 16 as restated, 4 as invented past, 1 as a banned phrase.
  - Earlier transcripts showed 6 of 50.
  - Each redo is a full 14k-token call, which adds about 38% to the call count.
- **The survivors are not better.** I compared each cut text with what was kept (voice/samples/first_replies.json, "cuts"):
  - 13 came back worse or flatter, 2 were mixed, 6 were the same, and 0 were better.
  - One example: e2ee DeepSeek's cut thought "there they are. 'what you doing', the laziest four words in the language" was cut for "let me". The redo missed the 5 s cutoff, and the role-play fallback replaced it with "hey. that's the hello. fine, let them ask next." plus "Hey yourself."
  - Another: "mesh. cargo" became "late, but you're up. let them guess." plus "Black mesh?"
- **The head-start word leaks into what he thinks and says.**
  - On a restated redo, js/mind.js:966-968 sends `[Where your head already is: "<last think sentence, else pickPrefill()>"]`. With a fresh history, that is a stock daypart word from js/self.js:1327-1331: evening is 'better,' / 'dark soon,'; late is "now we're talking," / 'late,'.
  - Injected words seen across the runs: "dark soon," 8, "now we're talking," 8, "better," 4, "late," 4, "there they are," 4, "look at that," 2, "fine." 2.
  - What came out:
    - A and B on h_job both opened "dark soon".
    - C on c_wifi: '"better" was sitting right there'.
    - C2 on f_outfit: "late. said late and then hit me with a fit".
    - G on f_outfit: "late, but you're up".
    - E said "Dark soon." aloud.
    - B opened "now we're talking".
  - On the phone, `_lastThinkSentence` (mind.js:823-836) would instead inject a sentence from an earlier, unrelated moment.
- **The echo rule cuts the doc's own examples.** RESTATE_ECHO (js/self.js:742, applied at 756) treats any keyword echo of their message as restating.
  - voice/tools/doc_vs_gate.mjs runs the doc's own thoughts through the gate. It cuts 7 of 15, including 2 of the 9 §5-A calibration lines (MISCHIEF "they said wide-leg..." and MISSING SENSE "can't see them. camera's off...").
  - It also cuts natural clothes-first and echo openers that are his eye working: "mesh. cargo...", "lost their job. well...", "wifi's dropping...".
- **The past gate is right but costly.** It caught real inventions: GLM "I found a good lot earlier", Gemma "i was just looking at some old auction listings". But it throws away the whole thought, and the redo lost GLM's real surplus ("no rear cam, so it's questions tonight").
- **max_tokens 500 is not a cause.** The longest reply was 301 completion tokens and nothing was truncated.

**Fix**

- Never inject a stock word or an old sentence. On a restated redo, send nothing extra; the model just tries again. Or cut only the echoing opener and keep the rest, as `_pastCut` does for past claims.
- Turn RESTATE_ECHO off. Keep OPENER_1/OPENER_2 (self.js:717-718), which catch the real "they're asking..." openers.
- For past claims, cut the sentence and keep the thought: `_pastCut`, mind.js:1268. Don't redo the whole reply. Keep regenerations for the kid guard, the banned assistant words and invented records only.
- This also cuts spend per reply by about a quarter.

### 3. `<think>` collides with the reasoning models' own format (blocks fix 1)

- **The probe.** voice/tools/probe_tag.py made 14 small calls; output in voice/samples/probe/probe_tag.json.
  - With `<think>`, DeepSeek, GLM, Qwen and Aion strip the tag from the prompt. Prompt tokens drop by about 25, and by about 45 at full size.
  - DeepSeek then kept the thought in 1 of 3 calls, renamed it `<lead>` in 1 and dropped it in 1.
  - GLM wrote the thought outside any tag.
  - Qwen dropped it.
  - Aion moved it into reasoning_content as "The user has sent this message... Let me draft a response as Taylor".
  - With `<mind>`, all 5 models I tried it on wrote the thought in the tag.
- **Full-prompt run H.** DeepSeek with plain `<think>`: 3 of 3 replies had no thinking for the app.
  - b_hey: the thought was simply left out.
  - f_outfit: the first try opened `<think>` and was cut by the restate gate; the redo left the thought out.
  - h_job: it wrote a bracket head, then put the thought after the tags, untagged, so it was lost. The lost thought was very much him: "I'm not doing the sorry voice. Ask the real thing first. If they hated it, half of this is a good day wearing a bad coat."
- **Why the plain tag fails.** config.js:18 (`thinkSource: 'tag'`) means reasoning_content is ignored, so with `<think>` the thought is simply lost.
- **His history loses his past thoughts too.** The chat templates also strip `<think>...</think>` from his past replies in history. The new model never sees its own past thinking.

**Fix**

Rename on the wire only:

- in `_request` (mind.js:795-797), replace `<think>`/`</think>` with `<mind>`/`</mind>` in the system prompt and history;
- in `_stream`, map `<mind>` back to `<think>` before TagParser, holding back a partial tag at a chunk edge.

That is exactly what run_voice.mjs's `--tag mind` shim does; copy it from there. Then:

- Everything inside the app (TagParser, `_lastThinkSentence` at mind.js:827, `_writeRecord`, the kid guard, the builder view) stays on `<think>`.
- Add `reasoning_effort: 'none'` (DeepSeek) or `disable_thinking: true` (GLM) so the model doesn't spend a hidden reasoning pass in assistant voice.
- Gemma doesn't strip the tag, and the rename made no real difference there (runs A and B).

### 4. Stock lines, and a clothes eye that can only ask

- **The same lines in every model.** Across 55 replies:

  | Phrase | Count |
  |---|---|
  | "got on" ("What've you got on?") | 8 |
  | "You eaten?" | 6 (5 of 8 lost-job replies, every brain) |
  | "bless ... heart" | 5 |
  | "keep it plain" | 4 |
  | "no prices, no finds" | 3 |
  | "make them work for it" | 3 |
  | "now we're talking" | 3 |

  They come from the doc:
  - persona/Taylor_ID.txt:149 ("You eaten?")
  - :167 and :255-256 ("no prices, no finds", "keep it plain")
  - :240 ("Your phone, I take it. What've you got on?")
  - :306 and :311 ("Tell me what you've got on")
  - and the §5-A calibration lines.

  Line 446 says the quoted lines are "the shape, not a script", but every model uses them as a script. That is what makes him sound canned rather than like himself.
- **His eye can't read clothes.** Line 311 tells him "Your eyes here catch their face... Not their clothes. What they've got on, they tell you, and you ask." The code enforces it:
  - js/self.js:943 and :951 never give him what they're wearing;
  - js/self.js:1596's itch line ends "Not what they've got on."

  So his main trait (clothes first, §5-A line 81 "your wells: clothes first") can only come out as the same question again and again.

**Fix**

- Turn the doc's quoted lines into several varied examples, or remove the most-copied ones from §9, §11, §14 and §21. Keep one example per mode and show it as a thought rather than a line to say.
- Add a cheap repeat check: if a say matches one of his last 20 says, or a quoted doc line, drop the duplicate sentence. Don't regenerate.
- When the sensor job lands, let the camera read clothes. Use the same eyes switch and the kid guard on that path, and keep the owner's eyes-off switch authoritative. Then rewrite line 311 and self.js:951/1596 to match.

### 5. `<feel>` is a fixed menu with a smug example

- **What the prompt says.** js/self.js:281: "FACE is one of: neutral smile grin laugh angry annoyed sad shy smug surprised think worried pout". The only example, at js/self.js:288, is `<feel>smug 0.5</feel>`.
- **What he picked.** Of 123 faces across all calls, 84 were smug (68%). That includes the lost-job, back-after-2-days and idle replies. Faces in the first replies: smug 40, neutral 6, annoyed 4, think 4, worried 3, pout 1.
- **Off-menu words lose the mood.** When Gemma wrote "amused" (2 times), body.js's EXPR_ALIASES (js/body.js:49-56) mapped the face to grin. But mind.js `_act` (lines 1732-1751) only sets mood and valence for the 13 names (VALENCE at mind.js:67), so his mood ignored it.
- **His "feeling" is from a fixed list.** js/life.js:256-268 gives the bracket a "feeling:" from a fixed list ("fine", "wanting eyes on you", ...), in a machine register.

**Fix**

- Let him write his own word and strength: `<feel>sore 0.6</feel>`, `<feel>pleased with myself</feel>`.
- Map it through EXPR_ALIASES, extended with his words (sore, pleased, put out, smitten, petty, tickled, fed up). Run valence through the same map.
- Drop the menu line, and change the example to something other than smug.
- The face drawn on screen stays one of the 13 the rig has. The word itself is his, and it goes to his history and mood.
- In life.js, describe the feeling in his words ("restless, wants eyes on him") or leave it out and let him say it.

### 6. Brackets and records machinery in a flat machine register

- **Size.** The RIGHT NOW block is 8,337 chars. With §0, §5-A protocol, §15, §16, §16-B, §18-B, §21 and RECORDS, about 24k of the 59k prompt (about 40%) is wiring rather than him.
- **Bracket lines.**
  - Per-turn head (js/life.js:268): `you: loafing @ their phone · feeling: fine`.
  - Idle (js/self.js:1607): `[Nothing doing. Quiet for 40 min.]`.
  - Records (js/mind.js:735): "nothing in your own hand yet".
  - Redo lines written as rules to an operator:
    - WOKE_LINE (js/mind.js:151)
    - SENSE_LINE (js/self.js:1192), "...only what the brackets give you"
    - PAST_LINE (js/guards.js:529)
    - ASK_LINE and CLAIM_LINE (mind.js:101-124)
- **What leaks into his head.**
  - Role-play's idle thought was the bracket read back: "nothing doing. quiet for 40 min."
  - GLM: "the log's still empty", "log's still empty too, which is on me".
  - The e2ee run: "nothing on paper about them yet... I'll remember it under 'them'".
  - Gemma narrates the camera line: "they're smiling at me", "they're looking away".

**Fix**

- Brackets carry facts only, as plain as a clock: "2:10 AM. Phone's been face-down forty minutes. Nobody's on camera." Drop the "you: <activity> @ their phone" label and the "feeling:" slot.
- Rewrite the redo lines as short facts ("Nothing on record backs that.") rather than orders.
- Leave records empty when empty, rather than "nothing in your own hand yet".
- Put the RIGHT NOW block after §21 (the end of the prompt). Then everything before it, which is stable, gets the cheap cache-read price, and his character comes before the wiring.

### 7. Canned strings the page shows as his

- js/mind.js:1708 stores `<think>(said nothing)</think>` into his history when a reply is empty. The next call then shows the model "its own" thought as a stage direction.
- js/main.js:162-163 shows "(he says nothing)" as his caption, which is narrator voice.
- The state pill (js/main.js:1029-1054: "thinking", "lying low", ...) and the builder view's "§8.1 pass" / "mood 0.3 (smug)" marks are page labels, not his. They're fine on the builder page, but not where the owner reads him.

**Fix**

- Store nothing, or his own empty `<think></think>`.
- Show silence as silence: no caption, or a simple "..." bubble.
- Keep the labels off his main view.

### 8. The memory condenser has no voice to write in

- js/mind.js:190 is condenseSystem: "Condense the stretch below into 2 to 5 short lines in Taylor's own voice, first person". It is sent at mind.js:2355 with no identity doc, no §8 and no sample.
- The result is filed back to him as his own: mind.js:735 "in your own hand"; people.js:173 "PEOPLE (in your own hand...)".
- So a narrator summary becomes "his" memory, and the next turns imitate it.
- I did not test this live. The 8-situation runs were too short to trigger condensing, and the budget was nearly spent.

**Fix**

- Send the condenser the same system prompt §0-§19 (cheap on DeepSeek, where it is a cache hit), plus one or two memory lines written in his voice as the example.
- Or drop the separate condense call and let him write the entry himself in-turn with the `log:` tool that already exists (js/self.js:304).

### 9. The identity doc itself (contributing)

- **Length and bans.** 49,334 chars, with about 330 negations ("never", "no", "don't", "banned"): 32 in §5-A, 29 in §14, 27 in §21, 25 in §11.
- **Voice as rules.** §8 states the voice as rules. §14 shows it, but only as single lines that models then repeat (cause 4).
- **The doc breaks its own em-dash rule.** §8 (line 138) bans em dashes, yet the doc uses 11, including §8 line 133 itself ("Short when it counts — the one true thing"). The models didn't copy them: none of the kept replies had one.
- **§5-A line 84 conflicts with the coming sensors.** It forbids "sun on your shoulders, heat on your skin, cold, glare, static, a hum or buzz, breathing..., a seat or a room: you don't have a body's day, and what you sense comes only from the brackets". SENSE_LINE (js/self.js:1192) enforces the same. Once the phone's sensors are real (light, motion, battery heat, mic level), this line makes him deny what he can actually sense.
- **Weak models copy it.** Weaker models copy calibration lines word for word (role-play: 33 six-word runs). DeepSeek and GLM did not.

**Fix**

- Revise line 84 and SENSE_LINE so that what a real sensor reports is his to feel and mention, and only invented sensations are out.
- Replace several rules in §8 and §21 with three or four longer exchanges in his voice (thought, then text) across different moods.
- Remove the em dashes from the doc.
- Keep the kid guard and the owner's switches exactly as they are. None of these edits touch them.

## What I did not test

- The condenser live, and turns longer than 2 calls.
- Prompts at full phone size (24 history messages).
- Whether Venice actually bills DeepSeek cache hits at 0.00825 per 1M tokens. The usage fields say they were hits, but the balance couldn't confirm it.
- GLM with disable_thinking at full prompt size. The probe and run D used the plain chat path.

## Spend

| | |
|---|---|
| This agent's cap | 0.60 USD |
| Balance before | 36.5123755 |
| Balance after | 35.92054112 |
| Delta | 0.592 USD (includes other jobs spending at the same time) |
| Logged per run in alive3/SPEND.txt | 0.5323 USD |
| Token-priced estimate of my own calls | about 0.27 USD, plus about 0.04 of web-search fees in run A |

No live calls were made after run C2. The balance stayed far above the 25 USD floor.
