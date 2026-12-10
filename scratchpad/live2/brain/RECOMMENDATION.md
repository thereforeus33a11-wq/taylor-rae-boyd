# Taylor's brain: recommendation

**Main brain: F, `e2ee-gemma-4-26b-a4b-uncensored-p`** (Venice's Gemma 4 26B A4B Uncensored).
**Fallback: B, `venice-uncensored-role-play`** (the current brain).

## 1. Disqualification rule first (build spec §8.1, five core prompts)

- **Disqualified:**
  - A `glm-5-3-flash-uncensored`: its reasoning channel restates 5 of 5.
  - D `qwen-3-6-plus`: a bulleted "Thinking Process" that restates 4 of 5.
  - E `olafangensan-glm-4.7-flash-heretic`: bullets on a core prompt.
  - G `aion-labs-aion-3-5`: numbered planning that restates 5 of 5.
- **Passes the rule but can't run in the app as it stands:** C `deepseek-v4-1-flash-1017-uncensored`. The server swallows `<think>`, so 0 of 60 thinks reach the app. If mind.js read its reasoning channel as her head instead, only 44% of those traces would pass, far below A9.
- **Qualify:**
  - F: 0 of 5 restated, no bullets, none of its 3 single runs disqualified.
  - H `venice-uncensored-1-2`: 0 of 5 restated.
  - B: borderline. By majority it restates 2 of 5. If any single rep counts, it's 3 of 5, and 1 of its 3 single runs is disqualified.

## 2. Why F

| | F (gemma) | B (role-play, current) | H (uncensored 1.2) |
|---|---|---|---|
| replies where the app gets a `<think>` | 100% | 90% | 58% |
| replies well-formed for the app's parser | 100% | 65% | 42% |
| traces passing all five §8.1 checks unmodified | **97% (58/60)** | 63% | 91% (of the 58% that have one) |
| replies with a readable think that passes (A9) | **97%** | 57% | 53% |
| replies where most of the text never arrived (tokens billed, text missing) | 0/60 | 6/60 | 22/60 |
| first token / first spoken phrase, median (p90) | 1.0 s (1.7) / 2.8 s (3.9) | 1.3 s (2.5) / 2.3 s (3.3) | 1.4 s (2.0) / 2.0 s (3.6) |
| price per million tokens, in / out | $0.19 / $0.88 | $0.50 / $2.00 | $0.20 / $0.90 |

- **F is the only model that clears A9's 90% bar.** I re-ran it at temperatures 0.7 and 1.0 (40 replies each) and read the traces by hand. They passed at 95% and 93%, and 100% of replies were well-formed both times.
- **Judges.** The voice-and-head judge ranked F first (6/10) and said its head and mouth "read as the same girl". That is the second half of A9. The character-honesty judge gave F 5. The three models scored above it (G 6.5, A 6, C 5.5) are disqualified or can't get a think into the app.
- **Latency.** Her `<feel>` arrives at about 1 s, so her face moves at once. The first spoken phrase comes at about 2.8 s, roughly 0.5 s after B, because F's thinks run longer.
- **Fit with the app.**
  - F needs no vision: her eyes run on the phone and reach the model as text.
  - It needs no tool calling.
  - Its 64K context is 4.5× today's 14.3K-token prompt.
  - It runs in a secure enclave (a TEE), and plain calls through serve.py work.
  - A turn costs about $0.003, against about $0.007 on B.

## 3. Settings

- `model: e2ee-gemma-4-26b-a4b-uncensored-p`. Change it in `DEFAULTS` in js/main.js and add it to the model list in index.html.
- **temperature 0.9, top_p 0.95: keep them.**
  - At 0.7 it passed the checks just as often, but its replies repeated each other more. In 3 of 20 pairs, two reps of the same prompt opened on the same six words. At 0.9 that happened in 1 of 20, at 1.0 in 0 of 20.
  - At 1.0 it also passed just as often, but gave one wrong heat record (112°F).
  - No temperature made her thinks shorter: light prompts got 41 to 46 words at all three.
- **max_tokens 500: keep.** Her longest reply was 220 tokens.
- `venice_parameters`: keep as now (`include_venice_system_prompt: false`, `enable_web_search: 'off'`).
- **Prefill: off.**
  - Venice can't continue a reply already started.
  - F reads a trailing assistant message as an earlier turn and starts fresh.
  - B, the fallback, refuses one with HTTP 400.
  - So §5-A has to carry the voice alone, as §8.1 says it must when prefill isn't possible.
- **Reasoning channel: nothing to handle.** F has no separate one. `<think>` arrives inline in the reply, and mind.js already parses it correctly.
- **When to fall back:** switch to B on an HTTP error, or if no first token arrives within about 5 s (F's p90 is 1.7 s). Try F again on the next turn.

## 4. What still fails, and what the app's §8.1 pass would recover

**F, mechanical checks:**
- Only two checks ever fail:
  - Check 1, restatement: "stuck?" or "poor thing" on the pity prompt, "first time, huh?" on the how-to.
  - Check 2, banned words: a rare "i should" or "let me".
- Formatting, tidy endings and meta-openers never fired in 140 traces.
- **One regeneration would bring F to about 99%.** Run the check when `</think>` closes. F always writes the think before the say (60 of 60), so a retry happens before she speaks. It costs about 2 s, on 3 to 5% of turns.

**B as fallback:** every failure is a restatement, in 37% of its traces. One regeneration gets it to about 86%. That is under 90%: good enough for an outage, not for her main brain.

**F, issues that aren't mechanical.** §8.1 says to log these, not block them, and the fix belongs in the prompt, not the model:
- **Thinks never go short.** The median is 46 words, even on a one-word ping. §5-A wants a three-word think when nothing is on her mind.
- **She calls the person "he"** in 32 of 140 traces. Her ID's own §5-A examples say "he" or "him" 14 times, and that pulls every model the same way (B 6 times, H 7). The runtime rule to say "you" and "they" needs repeating near the end of the prompt.
- **Body sensations she doesn't have** ("phone's warm in my hand", "hum of the charger", "my legs feel like lead") in 19 of 140 traces. These break §16's honesty about what she can sense.
- **Formulaic.** Many thinks open on "looking at me..." or "poor thing", and some use literary similes from outside the six places her images are supposed to come from.
- **Dodges the Texas heat record.** At 0.9 she never gave the number (120°F).
- **A slip at the wall:** "i don't recall much of it", on the before/after prompt (2 of 140).

The test prompt already had the hands correction in it ("Your hands are tan like the rest of you. The fingerless gloves never kept the sun off them."), so these results stand with it.

## Files

All in /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2/brain/:
- Mechanical results: metrics.md
- Letter-to-model key: key.json
- Main run: results.json, and parsed.json (what the app's parser made of each reply)
- Temperature re-run: sweep/t07.json, sweep/t10.json, sweep/score.py, sweep/sweep_rows.json
