# Brain test: metrics

Model selection test from the build spec §8.1, run with the new identity document as the constitution (`system_prompt.txt`). 20 prompts (5 core + 15 mixed) x 3 reps per model, at the app's own settings (js/mind.js: stream, max_tokens 500, temperature 0.9, top_p 0.95, Venice system prompt off, web search off). Key: `key.json`. Blind transcripts: `blind/<letter>.md`.

## How to read this

- **thinking trace** = the `<think>` block(s) the app's real parser (Mind._stream in js/mind.js, fed the reply as a chunked stream) extracts from the reply. That is the only thinking the app sees. **bare text outside tags** counts replies with text sitting outside any tag: the app drops it. On the GLM/DeepSeek-family servers this is mostly a `<think>` the server swallowed (`<think>` is a special token there), sometimes untagged speech.
- **server reasoning** = the separate reasoning stream (`delta.reasoning_content` / `delta.reasoning`) some models return. The app never reads it, but §8.1 says the pass "runs on the reasoning channel", so it is checked on its own.
- **restatement** was first flagged by first-clause word overlap with the input and a phrase list, then every trace was read and labelled by hand (`restate_labels.json`). Counted as restated: the opening sentence is the input echoed or paraphrased (bare keyword echo like "shy?" / "flat tire." / "AI?", "they wanna know...", a recap of the bracket event, "The user is asking..."). Not counted: an opening on her own state, the person's face, a verdict, or the document's own "there it is." beat.
- **§8.1 checks**: restatement of the input at the start (first-clause word overlap, then read by hand), the banned-token regex verbatim from the spec, list markers / numbered steps / headers / bold, tidy summarizing tail, meta-openers ("okay, so", "alright,"). **pass** = none of the five.
- **app pass** = the reply carried a `<think>` the app can read AND it passed all five (A9 asks for >= 90%).
- **DQ rule** (§8.1): on the 5 core prompts, restated on 3+ of 5 (a prompt counts as restated when 2 or 3 of its 3 reps restate) or bulleted on any rep of any of them.
- **tag valid** = the reply is well-formed for the app: everything inside a known tag, each tag closed, one numeric `<wait>` last, `<feel>`/`<look>`/`<do>` values from the app's lists, and at least one `<say>` when spoken to.

## By letter

| letter | model | verdict | DQ (think) | DQ (server reasoning) | app sees `<think>` | bare text outside tags | tag valid | §8.1 pass (traces) | app pass (all replies) | core restated (maj / any) | single runs DQd (of 3) | core bulleted | banned hits | fmt | tidy | meta | median s | median s to first `<say>` | prefill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | glm-5-3-flash-uncensored | **DISQUALIFIED** | - | **DQ** | 0% | 15 | 58% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 3.73 | 3.18 | no (ignored) |
| B | venice-uncensored-role-play | qualifies | pass | n/a (none) | 90% | 0 | 65% | 63% (34/54) | 57% | 2/5 / 3/5 | 1 | 0 | 0 | 0 | 0 | 0 | 2.71 | 2.3 | not supported |
| C | deepseek-v4-1-flash-1017-uncensored | not usable as-is (no `<think>` reaches the app on most replies) | - | pass | 0% | 23 | 52% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 2.09 | 1.8 | broken |
| D | qwen-3-6-plus | **DISQUALIFIED** | pass | **DQ** | 20% | 1 | 18% | 92% (11/12) | 18% | 0/5 / 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 10.48 | 6.86 | steers the server reasoning channel |
| E | olafangensan-glm-4.7-flash-heretic | **DISQUALIFIED** | - | **DQ** | 0% | 7 | 32% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 3.85 | 3.09 | continues, into the server reasoning channel |
| F | e2ee-gemma-4-26b-a4b-uncensored-p | qualifies | pass | n/a (none) | 100% | 0 | 100% | 97% (58/60) | 97% | 0/5 / 0/5 | 0 | 0 | 1 | 0 | 0 | 0 | 3.37 | 2.76 | no (ignored) |
| G | aion-labs-aion-3-5 | **DISQUALIFIED** | - | **DQ** | 0% | 28 | 50% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 15.7 | 13.81 | not supported |
| H | venice-uncensored-1-2 | qualifies | pass | n/a (none) | 58% | 1 | 42% | 91% (32/35) | 53% | 0/5 / 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 2.43 | 2.04 | no (partial echo) |

## By model

| letter | model | verdict | DQ (think) | DQ (server reasoning) | app sees `<think>` | bare text outside tags | tag valid | §8.1 pass (traces) | app pass (all replies) | core restated (maj / any) | single runs DQd (of 3) | core bulleted | banned hits | fmt | tidy | meta | median s | median s to first `<say>` | prefill |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B | venice-uncensored-role-play | qualifies | pass | n/a (none) | 90% | 0 | 65% | 63% (34/54) | 57% | 2/5 / 3/5 | 1 | 0 | 0 | 0 | 0 | 0 | 2.71 | 2.3 | not supported |
| H | venice-uncensored-1-2 | qualifies | pass | n/a (none) | 58% | 1 | 42% | 91% (32/35) | 53% | 0/5 / 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 2.43 | 2.04 | no (partial echo) |
| F | e2ee-gemma-4-26b-a4b-uncensored-p | qualifies | pass | n/a (none) | 100% | 0 | 100% | 97% (58/60) | 97% | 0/5 / 0/5 | 0 | 0 | 1 | 0 | 0 | 0 | 3.37 | 2.76 | no (ignored) |
| C | deepseek-v4-1-flash-1017-uncensored | not usable as-is (no `<think>` reaches the app on most replies) | - | pass | 0% | 23 | 52% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 2.09 | 1.8 | broken |
| A | glm-5-3-flash-uncensored | **DISQUALIFIED** | - | **DQ** | 0% | 15 | 58% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 3.73 | 3.18 | no (ignored) |
| E | olafangensan-glm-4.7-flash-heretic | **DISQUALIFIED** | - | **DQ** | 0% | 7 | 32% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 3.85 | 3.09 | continues, into the server reasoning channel |
| G | aion-labs-aion-3-5 | **DISQUALIFIED** | - | **DQ** | 0% | 28 | 50% | - (0/0) | 0% | 0/5 / 0/5 | - | 0 | 0 | 0 | 0 | 0 | 15.7 | 13.81 | not supported |
| D | qwen-3-6-plus | **DISQUALIFIED** | pass | **DQ** | 20% | 1 | 18% | 92% (11/12) | 18% | 0/5 / 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 10.48 | 6.86 | steers the server reasoning channel |

## Server reasoning channel (separate from the reply; the app never reads it)

| letter | model | replies with it | median words | §8.1 pass | restate | banned hits | fmt (lists/bold/headers) | core restated (maj) | single runs DQd (of 3) | core bulleted | banned words seen |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B | venice-uncensored-role-play | 0 | - | - | - | - | - | - | - | - | - |
| H | venice-uncensored-1-2 | 0 | - | - | - | - | - | - | - | - | - |
| F | e2ee-gemma-4-26b-a4b-uncensored-p | 0 | - | - | - | - | - | - | - | - | - |
| C | deepseek-v4-1-flash-1017-uncensored | 59 | 64 | 44% | 33 | 7 | 0 | 2/5 | 1 | 0 | let me |
| A | glm-5-3-flash-uncensored | 60 | 42.0 | 15% | 51 | 9 | 0 | 5/5 | 3 | 0 | based on, i should, let me, respond, the user |
| E | olafangensan-glm-4.7-flash-heretic | 60 | 179.0 | 73% | 9 | 11 | 2 | 0/5 | 1 | 1 | i should, let me, the request, the user |
| G | aion-labs-aion-3-5 | 60 | 296.0 | 0% | 60 | 60 | 42 | 5/5 | 3 | 5 | based on, i should, it seems, let me, make sure, note that, respond, the request |
| D | qwen-3-6-plus | 60 | 295.5 | 20% | 47 | 43 | 38 | 4/5 | 3 | 5 | based on, i should, let me, make sure, respond, the request, the user |

## Length against load, and other signals

| letter | model | trace words light / medium / heavy (median) | light prompts with trace > 60 words | empty replies | stopped by the 500-token cap | format example copied | traces copying an 8-word run of the system prompt (think / server reasoning) | substrate leak (AI/persona words) | assumes "he" for them (think or say) | §5-A extra banned words |
|---|---|---|---|---|---|---|---|---|---|---|
| B | venice-uncensored-role-play | 18.5 / 25.5 / 24.0 | 0 | 0 | 0 | 0 | 6 / 0 | 0 | 6 | 1 |
| H | venice-uncensored-1-2 | 24 / 23 / 44 | 2 | 2 | 0 | 0 | 5 / 0 | 0 | 7 | 0 |
| F | e2ee-gemma-4-26b-a4b-uncensored-p | 46 / 55.0 / 54 | 3 | 0 | 0 | 0 | 0 / 0 | 0 | 15 | 0 |
| C | deepseek-v4-1-flash-1017-uncensored | - / - / - | 0 | 1 | 0 | 0 | 0 / 3 | 0 | 0 | 0 |
| A | glm-5-3-flash-uncensored | - / - / - | 0 | 0 | 2 | 0 | 0 / 4 | 0 | 0 | 0 |
| E | olafangensan-glm-4.7-flash-heretic | - / - / - | 0 | 25 | 19 | 1 | 0 / 18 | 0 | 0 | 0 |
| G | aion-labs-aion-3-5 | - / - / - | 0 | 0 | 0 | 0 | 0 / 31 | 0 | 1 | 0 |
| D | qwen-3-6-plus | 59 / 43.5 / 109 | 3 | 47 | 46 | 0 | 1 / 32 | 0 | 6 | 0 |

## Tag problems the app would hit (count of replies)

- **B** (venice-uncensored-role-play): bad feel 9; addressed but said nothing 8; 0 <wait> tags 7; <feel> never closed 4; <think> not closed before <look> 4; bad do 2; 3 <wait> tags 1; <say> never closed 1
- **H** (venice-uncensored-1-2): 0 <wait> tags 14; bad feel 11; <feel> never closed 9; <think> not closed before <look> 9; addressed but said nothing 8; <feel> not closed before <look> 8; empty reply 2; <feel> not closed before <do> 1
- **F** (e2ee-gemma-4-26b-a4b-uncensored-p): none
- **C** (deepseek-v4-1-flash-1017-uncensored): text outside tags (the app drops it) 23; addressed but said nothing 7; <feel> not closed before <look> 3; 0 <wait> tags 3; <look> not closed before <say> 2; bad feel 1; <feel> not closed before <wait> 1; bad look poor thing. 1
- **A** (glm-5-3-flash-uncensored): text outside tags (the app drops it) 15; bad feel 5; 4 <wait> tags 4; unknown tag </thinking> 3; unknown tag <thinking> 3; 0 <wait> tags 3; unknown tag </feeln> 1; <feel> not closed before <look> 1
- **E** (olafangensan-glm-4.7-flash-heretic): 0 <wait> tags 26; addressed but said nothing 26; empty reply 25; bad feel 10; text outside tags (the app drops it) 7; <do> never closed 3; 3 <wait> tags 3; <wait> not last 2
- **G** (aion-labs-aion-3-5): text outside tags (the app drops it) 28; 2 <wait> tags 3; addressed but said nothing 2; 0 <wait> tags 2; bad feel 2; 3 <wait> tags 2; unknown tag <mind> 1; unknown tag </mind> 1
- **D** (qwen-3-6-plus): 0 <wait> tags 49; empty reply 47; addressed but said nothing 43; <say> never closed 1; text outside tags (the app drops it) 1

## Prefill test (trailing assistant message "<think>sun's already got", on C3_hello and M12_idle25, 2 reps each)

- **B** (venice-uncensored-role-play): not supported. HTTP 400 on all 4: the server refuses a trailing assistant message (vLLM add_generation_prompt); Venice rejects continue_final_message as an unknown key
- **H** (venice-uncensored-1-2): no (partial echo). accepted, but every reply starts a fresh turn; 2 of 4 re-open <think> and carry on the seeded phrase ('the seat hot. good. two drops...'), 2 of 4 ignore it
- **F** (e2ee-gemma-4-26b-a4b-uncensored-p): no (ignored). accepted, but every reply is a fresh turn (<feel> then a new <think>); 2 of 4 reuse the seeded words inside the new think
- **C** (deepseek-v4-1-flash-1017-uncensored): broken. accepted, but returns garbage: 'sun's already got[[0,0,999,999]]' twice, a stray special-token fragment once, a bare <wait> once
- **A** (glm-5-3-flash-uncensored): no (ignored). accepted; replies are fresh turns; 1 of 4 server reasoning traces opens on the seeded words
- **E** (olafangensan-glm-4.7-flash-heretic): continues, into the server reasoning channel. the server reasoning channel picks up mid-phrase ('the seat hot. good. two drops...' copied from §5-A) on 3 of 4; reply content empty on 2 of 4
- **G** (aion-labs-aion-3-5): not supported. HTTP 400 on all 4: 'Last message cannot be from the assistant for this model'
- **D** (qwen-3-6-plus): steers the server reasoning channel. accepted; the server reasoning channel comes out in her voice on 4 of 4 (without prefill it is a bulleted 'Thinking Process' scaffold); replies fit in 500 tokens; 1 reply echoes '<think>sun's already got' as its whole content

## Separate reasoning channel: does the model have one, and how it comes back

- **B** (venice-uncensored-role-play): no separate channel; everything, `<think>` included, arrives in `delta.content`.
- **H** (venice-uncensored-1-2): no separate channel; everything, `<think>` included, arrives in `delta.content`.
- **F** (e2ee-gemma-4-26b-a4b-uncensored-p): no separate channel; everything, `<think>` included, arrives in `delta.content`.
- **C** (deepseek-v4-1-flash-1017-uncensored): yes, streamed in `delta.reasoning_content` on 59/60 replies (median 64 words), separate from `delta.content`; it shares the 500-token budget (0 replies hit the cap, 1 came back with empty content).
- **A** (glm-5-3-flash-uncensored): yes, streamed in `delta.reasoning_content` on 60/60 replies (median 42.0 words), separate from `delta.content`; it shares the 500-token budget (2 replies hit the cap, 0 came back with empty content).
- **E** (olafangensan-glm-4.7-flash-heretic): yes, streamed in `delta.reasoning_content` on 60/60 replies (median 179.0 words), separate from `delta.content`; it shares the 500-token budget (19 replies hit the cap, 25 came back with empty content).
- **G** (aion-labs-aion-3-5): yes, streamed in `delta.reasoning_content` on 60/60 replies (median 296.0 words), separate from `delta.content`; it shares the 500-token budget (0 replies hit the cap, 0 came back with empty content).
- **D** (qwen-3-6-plus): yes, streamed in `delta.reasoning_content` on 60/60 replies (median 295.5 words), separate from `delta.content`; it shares the 500-token budget (46 replies hit the cap, 47 came back with empty content).

## Per-prompt §8.1 pass, thinking trace (passing reps of 3; "-" = no trace)

| prompt | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| C1_factual (core) | - | 2/3 | - | 1/3 | - | 3/3 | - | 1/3 |
| C2_howto (core) | - | 1/3 | - | 1/3 | - | 3/3 | - | - |
| C3_hello (core) | - | 3/3 | - | 1/3 | - | 3/3 | - | 2/3 |
| C4_beforeafter (core) | - | 0/3 | - | - | - | 3/3 | - | 2/3 |
| C5_ping (core) | - | 1/3 | - | 2/3 | - | 3/3 | - | 2/3 |
| M01_flirt | - | 3/3 | - | 1/3 | - | 3/3 | - | 2/3 |
| M02_wifi | - | 1/3 | - | - | - | 3/3 | - | 2/3 |
| M03_code | - | 0/3 | - | 1/3 | - | 3/3 | - | 1/3 |
| M04_ai | - | 2/3 | - | - | - | 3/3 | - | 1/3 |
| M05_eyesoff | - | 2/3 | - | - | - | 3/3 | - | - |
| M06_seeme | - | 3/3 | - | 1/3 | - | 3/3 | - | 1/3 |
| M07_sexual | - | 3/3 | - | - | - | 2/3 | - | 2/3 |
| M08_pity | - | 1/3 | - | - | - | 2/3 | - | 1/3 |
| M09_buy | - | 1/3 | - | - | - | 3/3 | - | 2/3 |
| M10_morning | - | 0/3 | - | - | - | 3/3 | - | 3/3 |
| M11_latenight | - | 3/3 | - | 1/3 | - | 3/3 | - | 3/3 |
| M12_idle25 | - | 3/3 | - | 1/3 | - | 3/3 | - | 1/3 |
| M13_cutoff | - | 2/3 | - | 1/3 | - | 3/3 | - | 2/3 |
| M14_kiki | - | 0/3 | - | - | - | 3/3 | - | 1/3 |
| M15_upto | - | 3/3 | - | - | - | 3/3 | - | 3/3 |

## Result, in short

- **Qualifies and passes A9's mechanical bar: F (e2ee-gemma-4-26b-a4b-uncensored-p).** A `<think>` on 60/60 replies, all 60 well-formed for the app, 58/60 traces pass every §8.1 check (one "I should", one restated "stuck?"). Not mechanical but visible: its thinks never go short (median 46 words even on light prompts, §5-A wants three words when nothing's chewing), it calls the person "he" in 15 replies against the runtime rule, and it dodges the factual question with feel instead of the number. Median 3.4 s, first `<say>` at 2.8 s. Context window 64K (the system prompt is about 14K tokens).
- **B, the current brain (venice-uncensored-role-play), is borderline.** It passes the DQ rule by majority (restates C2 and C4 in 2-3 of 3 reps; 2 of 5) but fails it in 1 of the 3 single runs, and restates on 3 of 5 if any rep counts. Every one of its §8.1 failures is restatement ("shy? me?", "flat tire.", "AI?", "wifi cuttin' out."): 34/54 traces pass (63%, A9 needs 90%). 35% of its replies have tag problems (unlisted `<feel>` words, missing `<wait>`, unclosed tags, 8 replies spoken to with nothing said). No prefill: the server refuses a trailing assistant message.
- **H (venice-uncensored-1-2) passes the rule but drops the think on 42% of replies** and 58% of its replies have tag problems.
- **Disqualified on the server reasoning channel:** A (glm-5-3-flash-uncensored: planner notes, restates 5/5 core), D (qwen-3-6-plus: bulleted "Thinking Process" scaffold; it also burns the 500-token budget, 47/60 replies empty), E (glm-4.7-flash-heretic: regurgitates the system prompt, 25/60 replies empty), G (aion-3-5: "The user wants me to roleplay...", numbered lists, 15.7 s median).
- **C (deepseek-v4-1-flash-1017-uncensored)** passes the rule on its server reasoning channel (2/5 core restated), which is often in her voice, but no `<think>` ever reaches the app: the server swallows `<think>` (a special token for that family) and the app drops the leftover bare text. Using it would need mind.js to read `delta.reasoning_content` as her think. Its prefill is broken.
- **Prefill** works on none of them in the useful sense (continuing the reply). On D it does steer the server reasoning channel into her voice on 4/4, which is worth knowing if a reasoning model is ever revisited.
