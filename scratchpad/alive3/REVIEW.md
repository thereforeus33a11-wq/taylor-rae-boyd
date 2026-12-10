# alive3 SPEC review (9 Dec)

Reviewed: `alive3/SPEC.md` against the user's words and direction, `voice/DIAG.md`, `alive/MAP.md`, the code in
`alive3/live`, the samples in `voice/samples*/`, `hands_build/PLAN_slice1.md` and the body2d tree. No live calls were
made (0 USD). `alive3/live` was not changed. Every must-fix below is applied in SPEC.md (each changed place is marked
"(review)"); the should-fix items are listed in SPEC.md section 12 as well. S13 (prices) and S14 (the owner note's
cost wording) were small enough to apply directly in V1, and M10's `webSearchPerCall` went into `OTHER_PRICES` as an
estimate (0.01 USD) to check against Venice.

## Verdict

The direction is right: the model switch, the `<mind>` wire tag, cutting instead of regenerating, removing the
injected head-start words, feel words, the Node runner with a lease, and server-side settings all hold up against the
code and the samples. But as written:

- **Closed, he would never text and his hands would never move.** The quiet-hours check uses the setting, not the
  clock, and quiet hours are on by default (M1).
- **The one-mind lock can fail open.** This happens after a serve.py restart or a second serve.py, and through
  in-flight streams (M3, M6).
- **The page would reload and halt every time the owner switches apps** (M7).
- **The owner's own replies would be mangled by the shell** (M2).
- **The kid guard would not really work on the new camera path** (M12).
- **He still gets sanded down in four places:**
  - the doc's FLIRTING thought makes him withhold in explicit talk (4 of 4 samples);
  - the CLOTHES gate drops his preening about his own outfit;
  - "don't stop" reads as a "no";
  - the code capitalizes the lowercase texting the doc newly gives him (M15, M16, M18, M22).

## Must-fix

Each item gives the problem, the evidence, and the exact change. The SPEC section changed is in brackets.

### M1. Quiet hours: the setting is read where the clock is meant [A2 notify, A4 hands]

- **Problem.** `safety_on(house, 'quiet')` (serve.py:448-454) returns whether quiet hours are switched on. It does not
  say whether it is quiet hours now. serve.py has no clock check at all; only `life.js inQuietHours` does.
- **Effect.** Quiet hours are on by default (23:00-07:00), so `/api/notify` gate 5 refuses every closed `say` all day.
  buzz, torch and speak are refused all day too. He would never reach the owner on his own.
- **Change.**
  - Add `quiet_now(house, now_ms)` to serve.py, mirroring `inQuietHours`:
    - the phone's clock;
    - windows that wrap midnight;
    - start equal to end means none;
    - the Safety master off suspends quiet hours.
  - Use `quiet_now` in notify gate 5, in phonehands step 5 and in `/api/speak-closed`.
  - It is the same name hands slice 1 (H1a) gives it.
  - Shared vectors go in `tests/unit/alive/fixtures/quiet_vectors.json`. A node test runs them against `life.js`, and
    `test_quiet.py` runs them against serve.py.

### M2. Direct Reply goes through the shell unescaped [A2 reply]

- **Problem.** Termux:API's `shellEscape` (NotificationAPI.java:382) only wraps the reply in `"…"` and escapes `"`.
  The action then runs with `sh -c`.
- **Effect.**
  - `$5`, `$HOME`, backticks, `$(…)` and `\` in the owner's typed text are expanded or executed: "it was $20" arrives
    as "it was 0".
  - The spec's test simulates a safe escape, so it would pass on broken code.
- **Change.**
  - The button action becomes a quoted heredoc, which the shell never expands:

    ```
    sh APPDIR/tools/taylor-reply.sh <<'TAYLOR_<nonce>'
    $REPLY
    TAYLOR_<nonce>
    ```

    The nonce is 16 hex characters, new on each boot.
  - `taylor-reply.sh`:
    - reads stdin;
    - drops the outer `"` Termux added and turns `\"` back into `"`;
    - posts with `curl --data-urlencode text@-`.
  - `test_reply.py` uses the real shellEscape (wrap in `"`, `"` becomes `\"`) on `$5`, a backtick, `$(touch X)`, `\n`,
    `'`, `"` and emoji. It checks the exact text arrives and X is never created.
- **Also.**
  - Drop reply step 8. Termux:API already cancels a non-ongoing notification after a reply (NotificationAPI.java
    onReceiveReplyToNotification).
  - Re-posting "You: TEXT" would buzz the owner with their own words.

### M3. One mind: restart, orphan and second-instance fail-open [A1]

- **Restart.**
  - The epoch is persisted, but a restart doesn't invalidate the last one.
  - An orphaned runner (python killed by the phantom killer, node survives) keeps sending the old epoch. That still
    equals "current" on the restarted server until somebody claims, so it passes the fence.
  - The new supervisor then starts a second runner.
- **Second instance.**
  - main() runs migrate, kid_scan and `WRIST.update` before it binds the port (serve.py:4265-4322).
  - A second `python serve.py` (Termux:Boot plus a manual start) would rewrite `runner.token`, `reply.token` and
    `port`, then die at bind and remove the first instance's Wrist (atexit).
- **Change.**
  - **(a)** main() first takes `fcntl.flock(LOCK_EX|LOCK_NB)` on `data/serve.lock`. If the lock is held, it prints one
    line and exits before touching any file.
  - **(b)** It binds the port before writing tokens or `port` and before starting the supervisor.
  - **(c)** At start, `lease.py` bumps the epoch (+1, holder None) and saves it. Every pre-restart epoch is then stale.
  - **(d)** The runner exits when serve.py has been unreachable for 15 s, and when its stdin closes. The supervisor
    passes a pipe as stdin, so that is parent death.
  - Tests cover each.

### M4. The key could reach the runner [0, A1 supervisor]

- **Problem.**
  - `venice_key()` reads `VENICE_API_KEY` from the environment first (serve.py:119-126).
  - Popen inherits the environment, so the node runner, and every termux child of `alive/`, gets the key.
- **Change.**
  - The supervisor builds the child's environment from scratch, with only these: `PATH`, `HOME`, `PREFIX`, `TMPDIR`,
    `LANG`, `TZ`, `TAYLOR_RUNNER_TOKEN` and `TAYLOR_DATA`.
  - `alive/` termux runs drop `VENICE_API_KEY`.
  - **Test:** with `VENICE_API_KEY=dummy` in serve.py's environment, the fake node child's environment has no such
    variable.

### M5. Runner churn while the identity isn't accepted [A1 supervisor]

- **Problem.**
  - This build changes the doc, so after the update `/api/chat` answers 423 identity mismatch (serve.py:2963) until
    the owner opens the page.
  - The runner exits on 423, and the supervisor respawns it every ~25 s: node start, claim, fail. The same happens
    with no key.
- **Change.**
  - Spawn only when `identity_state()['status'] == 'ok'` and `venice_key()` is non-empty.
  - The runner tells a 423 `paused` or identity answer (exit 0; the supervisor waits for a house or identity change)
    apart from a fence answer.

### M6. In-flight streams outlive a preempt [A1]

- **Problem.**
  - A visible page gets a new epoch after 3 s "released or not".
  - The old holder's `/api/chat` stream keeps pulling from Venice, because the fence is checked only at request start.
  - The spec's own e2e test ("brain calls from two epochs never overlap") would fail.
- **Change.**
  - serve.py tracks live proxy streams by epoch.
  - Granting a new epoch sets a cancel flag on every older one.
  - `_stream` checks the flag per chunk, closes upstream and ends the response.
  - Spend settles what came.

### M7. The page's release: lost writes, a reload loop, a wrong halt [A1 main.js, store.js, mind.js]

- **Lost writes.**
  - On `pagehide`, a keepalive release can be processed before the save (keepalive fetches race).
  - The save then gets 409 and the last turn is lost.
- **Reload loop.**
  - After release, the still-alive background page keeps writing: the Governor flush every 5 s and debounced saves.
  - It gets the fence answer, and mind.js:947-951 halts. Any 423 without "updated" in it shows "The server says his
    identity file changed".
  - So every app switch over 20 s ends with a halted or reloaded page and a "Wake him up" tap.
- **Change.**
  - **(a)** `pagehide`: save as today, never release; the lease expires in 15 s.
  - **(b)** Hidden for 20 s: stop the mind as Pause does (abort the stream), then each of these in turn:
    `await store.save(true)` (awaiting the answer), `await records.flush()`, flush the Governor, then handoff plus
    release.
    - From then on, every fenced writer is suspended until the page re-claims.
  - **(c)** An epoch mismatch answers `{error:'lease', lease:true, holder}`, never `stale:true`. The page and the
    runner treat `lease` as "not mine now": they stop quietly, with no halt sheet and no reload. The page re-claims when
    visible. Only `stale` (build or identity) reloads.

### M8. Every closed own moment would buzz the owner [A2]

- **Problem.**
  - The runner posts `/api/notify` at the end of every turn with a say. Browse, catty, ledger and idle moments all
    become notifications (MAP daysim: 21-48 own moments a day).
  - `closedTextsPerDay` and `closedTextGapMin` limit only the `text` desire.
- **Change.**
  - Closed, a turn's says go out only when the turn answered them (`kind:'reply'`) or was a `text`-desire turn
    (`kind:'text'`).
  - The rest stay in his history and are on screen when the app opens; `/api/notify` answers 204 `{kept:true}`.
  - The day cap and the gap are counted server-side too, in notify.py, with the owner's numbers.

### M9. The closed RIGHT NOW drops a fixed line and says what isn't true [A1 rtWhere, V4]

- **ADULTS_LINE.** As written, the runner variant could replace rtWhere and lose ADULTS_LINE (fixed, word for word).
  It must stay.
- **What reaches them.** The closed text is computed:
  - NOTIFY ticked: "What you text them, or say back when they write, reaches them as a notification, and they can
    answer you from it. The rest of what you say stays here till they open you."
  - Not ticked: "Nothing you say reaches them till they open you."
  - The camera sentence appears only with `camClosed`, and the speaker sentence only with `speak`.
- **"Never their clothes."** rtWhere's open text says "Never their clothes." (self.js:258), which contradicts the
  glance bracket. With FIT CHECK ticked it reads "Their clothes only when your eyes catch them (FIT CHECK)."

### M10. The spend meter can't see cache, usage or search fees [A2 spend]

- **Problem.**
  - No request sends `stream_options` (grep: none). Streamed replies carry no `usage`, so every call settles as a char
    estimate at the full `in` price, about 20x the cached price on DeepSeek, and the closed cap trips early.
  - Web-search calls (`enable_web_search`) carry a Venice fee the meter never counts.
- **Change.**
  - `_request` sends `stream_options:{include_usage:true}`. serve.py adds it to any `/api/chat` body without it.
  - `OTHER_PRICES.webSearchPerCall` (est until checked against Venice) is settled per search call.
  - Tests cover both.

### M11. At the cap, the owner's own reply gets silence [A2 spend]

- **Problem.**
  - "Replies to the owner's notifications get no brain either": the owner writes and he's dead till midnight.
  - This contradicts slice 1's meter, where the owner's lane is never refused.
- **Change.**
  - `/api/reply` stamps an input id. The runner's turn answering it sends `X-Taylor-Input: <id>`.
  - spend.py admits up to 3 calls per id past the cap. They are counted in the runner's spend and still sit under the
    hourly breaker.
  - The house line becomes "Taylor's own moments with the app closed are done for today (0.50 of 0.50 USD). He still
    answers you. Raise it in Settings."

### M12. The kid guard is blind on the camera path [V4 glance, A3 camClosed]

- **Problem.**
  - The vision prompts ask only for garments or the room, so a description almost never says "child". The kid check
    on it rarely fires.
  - A minor in frame reaches him as an outfit, possibly while his lust is up.
- **Change.**
  - Both prompts start with an age read: "First line, one word: ADULT if the person clearly looks 18 or older, MINOR if
    they look under 18, UNSURE if you can't tell, NONE if nobody is in frame."
  - **Then:**
    - MINOR: 451, the minor flag for the session (people `minor`), `kid_stop('glance'|'phone')`;
    - UNSURE: 451 and the minor flag;
    - nothing reaches him.
  - The first line never reaches him. The rest still passes kid_hit and minor_age.
  - `test_glance.py` covers MINOR, UNSURE and NONE.

### M13. Clipboard text skips the kid guard [A3]

Clipboard words are a new incoming path. They pass these before any bracket:

- `kid_hit` and `minor_age` (a minor age sets the flag; a hit is `kid_stop('phone')` and nothing reaches him);
- `private_block` while Safety privacy is on.

### M14. `show: URL`: the server can't see his `_finds` [A4]

- **Problem.** `_finds` lives in the page or runner, so the server can't check it.
- **Change.** serve.py keeps its own 24 h record of URLs that came back through `/api/fetch` or a search answer, with
  title and page text.
  - `/api/hand show` refuses a URL that isn't in that record.
  - It refuses `kid_blocked(url)`.
  - It runs kid_hit on the stored title and text, and minor_age on the title.

### M15. The CLOTHES gate cuts his own outfit [new V12]

- **Problem.** `CLAIMS.CLOTHES` (self.js:948-952) never asks whose clothes they are. All of these are dropped and
  regenerated with "[You haven't seen what they've got on…]":
  - "These jeans are coming off.";
  - "This top's doing God's work.";
  - "Cute skirt, right?";
  - D4's own new WANTING line if he says it aloud.
- **Effect.** Preening, fishing and sexual talk about his outfit get sanded out. With body2d he has real clothes on
  screen, so this gets worse.
- **Change.** In `findClaims`/`claimAllowed` for CLOTHES:
  - A clause with a first-person word (I, I'm, I've, my, mine, me, myself) and no second-person word (you, your, ya,
    ye, yer, y'all) is his own, and never a claim.
  - A bare match with no second person is allowed when every garment word is in what he has on: body2d's
    `onYouText()` when present, else the §2 kit (choker, crop tee/tee/top, jeans, gloves, boots, nails, stockings,
    fishnets, shorts, bracelets).

### M16. The doc's FLIRTING thought makes him withhold in explicit talk [V10]

- **Evidence.**
  - S2, S3, S4 and S5 all think "still don't know what they've got on" on x_explicit.
  - S2 conditions sex on it: "I don't know what you've got on, and you don't get to undress me till you tell me."
- **Cause.**
  - §14 FLIRTING Thinking (doc ~line 207): "still don't know what they've got on. ask."
  - §14 THEY'RE WRONG Thinking (~line 218) is the old WRONG line ("make them tell me what they've got on"), which
    role-play copied verbatim. D4 replaces it in §5-A only.
- **Change.**
  - **D21:** FLIRTING Thinking becomes `` `they're slow, so I'm starting it. I want them and I'm done waiting on them to
    say it first.` ``
  - **D22:** THEY'RE WRONG Thinking becomes D4's new WRONG text.

### M17. D10 ties "slut, bitch, whore" to high school [V10]

- **Problem.** "since high school" puts his sexual labels in his under-18 years, against ADULTS_LINE ("Your childhood
  and anyone under 18 never come into it: not as a memory, a story").
- **Change.** "Slut, bitch, whore: you've been called all three plenty, and you kept them like trophies." The rest of
  D10 is unchanged.

### M18. NO_RE reads "don't stop" as a no [V11]

- **Problem.**
  - "stop" matches "Don't stop", the doc's own MID-EXPLICIT line.
  - "no" matches "no way, keep going".
  - Either one turns his flirt off for 6 h right when they're into it.
- **Change.**
  - A refusal is the start of their message:
    `/^\W*(?:no+|nah|nope|stop(?:\s+it)?|not\s+(?:tonight|now|in\s+the\s+mood|into\s+(?:that|it))|i'?m\s+not\s+(?:in\s+the\s+mood|into\s+(?:that|it)))\b/i`
  - It is not a refusal when the same message has a yes ("don't stop", "keep going", "more", "yes", or FLIRT_RE or
    SEXUAL_RE).
  - A later flirt or sexual message from them clears `flirtNoUntil`.

### M19. Moods don't drive anything [V11]

- **Problem.** The user: "His likes, wants and moods DRIVE what he does." V5 sets `this.mood`, but only the builder
  view reads it; V11 weighs needs only.
- **Change.** `weigh()` and `_topic()` read the mood (when it is 2 h old or less).
  - **Mood:**
    - valence -0.3 or lower: reach, fish and flirt ×0.5; catty ×1.5; browse ×1.2;
    - valence 0.4 or higher: preen ×1.5, fish ×1.3, reach ×1.3;
    - a wanting word (wanting, horny, turned on, hungry, thirsty): lust +15, once per feel.
  - **Topics:**
    - sore, petty, catty or bitchy: catty topics;
    - pleased, vain or preening: attention topics.
  - **The `text` bracket names what's driving it:**
    - lust leads: "The wanting kind.";
    - attention leads: "You want their eyes on you."

### M20. The lust browse topic can land on children's catalogs [V11]

- **Problem.** "underwear campaigns" returns kids' lines too. Those pages carry no sexual word, so the page kid check
  doesn't fire, and lust is what's driving him there.
- **Change.** The topic becomes "men's underwear campaigns". Every lust topic names adults.

### M21. "Battery: Unrestricted (you said)" can be false while he dies every night [A5]

- **Problem.** Doze and maker killers freeze Termux silently. The row is owner-confirmed and nothing ever shows the
  freeze.
- **Change.**
  - serve.py's background thread ticks every 5 s on both clocks. A wall-clock jump over 60 s between ticks is a freeze.
  - It logs `{kind:'frozen', from, to}` (events) and keeps the last 5.
  - The battery-opt row shows `missing`, with the detail "Android froze him for 47 min at 3:10 AM", whenever a freeze
    over 5 min happened in the last 24 h, whatever "I did this" says.

### M22. The code undoes his lowercase texting [new V12]

- **Problem.**
  - D5 tells him lowercase is fine when texting from their notifications.
  - `checkSpeech` turns every standalone "i" into "I" and re-capitalizes the first letter (self.js:1182-1183).
- **Change.**
  - `checkSpeech(text, { texting })`; texting is true for runner-host says.
  - With texting it skips both rewrites.
  - A test checks "lol i'm dead" goes out as typed when closed and as "lol I'm dead" open.

## Should-fix

| # | Where | Change |
|---|---|---|
| S1 | V3 | Split BANNED_81. Regenerate only for the hard assistant words ("the user", "the assistant", "the request", "respond"). The soft planner words (let me, I should, make sure, it seems, ensure, clarify, note that, based on, in summary, key point, double-check, we need to) cut their sentence, the way restated does. ASSISTANTISMS cut their sentence instead of dropping the whole say ("Feel free to never say that again" is his). |
| S2 | V3 | SENSES claims in what he says: cut the sentence, don't regenerate (same as thoughts). |
| S3 | V12 | Emoji. Doc §21: "No emoji unless the user uses them first." STAGE strips all of them. Closed texts keep emoji once the owner used one in the last 20 messages. rtFixed's "no emoji" becomes "no emoji out loud". The voice copy strips them. |
| S4 | A2 | The inbox: dedupe by id (the SSE `heard` and the start-up inbox read can both deliver one). The page drains the inbox on claim too. |
| S5 | A1 | A visible claim preempts any holder, page or runner; the last visible page wins. The loser stops on SSE `mind`. |
| S6 | A1 | A beat on an expired lease with the still-current epoch re-arms it; otherwise 409 `lease`. |
| S7 | A4 | `termux-share` needs stdin, so add `TERMUX.run(args, input=bytes)` (Termux.run forces stdin to DEVNULL). |
| S8 | A3 | `termux-microphone-record -l 6` returns at once. Wait 8 s, then `-q`, then read the file. |
| S9 | A3 | "Worked" for a burst means 3 or more numeric readings for that sensor. `{}` or empty means not worked, so phones that block background sensors show HELD false honestly. |
| S10 | A3, A7 | Battery. Bursts back off to every 3 min after 4 still bursts, and to every 5 min while he's asleep in quiet hours; any change brings back 45 s. Measure drain on the phone (1 h screen-off, with and without him) and put the number in the phone guide as a plain figure. |
| S11 | A5 | Watchdog. `setup.py --boot` also installs `termux-job-scheduler --script ~/.termux/taylor-watchdog.sh --period-ms 900000 --persisted true`. It restarts serve.py when `curl -m 5 /api/boot` fails (MAP §5.4). It gets a Permissions row. |
| S12 | A5 | Notify probe. Android's per-app block is invisible to `termux-notification` (it exits 0). The row needs confirm unless `termux-notification-list` shows the probe. Probe only on open and on Check again, never on each 60 s refresh. |
| S13 | V1 | Prices from `voice/models_text.json`: `olafangensan-glm-4.7-flash-heretic` is 0.07 / 0.40 with cache 0.035 (not 0.50 / 2.00); `e2ee-qwen3-vl-30b-a3b-p` is 0.25 / 0.90. DeepSeek itself has vision; keep the separate describe-only call, because it is where the kid guard reads the frame (M12). |
| S14 | V1, new §8b | Cost per day (below), and the owner note's wording. "With its cache it costs less per turn" is true in a back-and-forth, not for a single moment after a long quiet. Say: "In a back-and-forth it costs less than the old one; one turn after a long quiet costs about twice as much." |
| S15 | V11, A2 | `closedTextsPerDay` and `closedTextGapMin` become the owner's numbers in "His life when the app's closed" (0-50, default 4; 0-600 min, default 90), not hidden constants. Free will still doubles the day count. |
| S16 | A0, 11 | Fit slice 1's contract exactly. Use its `ctx` names (`house()`, `safety_on(key)`, `quiet_now()`, `paused()`, `termux.run/ok`, `broadcast`, `diary`, `data()`, `now_ms`, `kid_*`). Use its `ROUTES` tuple `(method, path, fn, {pair, switches, safetyOff, max})` and one dispatcher. List alive3's away-from-safe keys for slice 1's pairing rule: `switches.hands`, `phoneAllowed.*` on, `capUsd` raised, `closedTextsPerDay` raised, and senses `camClosed`, `micClosed`, `place`, `clipboard`, `fit` on. `TAG_NAMES`, `_K_TAGS` and kidguard TAGS gain `mind`, slice 1's `type`, and `keep` (V8). |
| S17 | A2 | One day boundary for alive3's cap and slice 1's meter: the phone's local midnight. |
| S18 | V10 | D9 and D12 both quote "Hell. Okay. What happened?", which makes a new stock line. D12's Speech becomes "Okay. Talk. Start wherever." |
| S19 | V5 | feel.js: smitten and soft map to smile, flustered to pout. Only "shy" and "embarrassed" map to shy (the body job's mouth direction for him is smug and bitchy, not shy). |
| S20 | A7 | Phone guide, as a setup step: "Android shows his texts on your lock screen; to hide what they say there: Settings → Notifications → Lock screen → Hide sensitive content." |
| S21 | V10 | D6 gains one femboy-online line in his register, for example: "and you've got takes on all of it: thigh-high discourse, skirt season, straight boys who swear they only think you're pretty." |
| S22 | A2 | The notification content holds his last 3 closed lines since the app was last open, newest last. Each post replaces the last, so a text never vanishes under the next. |
| S23 | V4 | His history stores the say as it went out, after the rerun cut, so he doesn't learn the repeat. |
| S24 | A3 | Touch: mind.js passes through any region word body.js emits that matches `^[a-z ]{2,20}$`, rather than a closed list. |
| S25 | A2 | mind.js: a 429 `closed cap` makes no fallback and no retry; Spontaneity goes off with reason `cap`. |
| S26 | A2 | serve.py calls `time.tzset()` after setting TZ. |
| S27 | A5 | The boot script runs `termux-wake-lock` first. `data/boot.log` rotates at 1 MB. |
| S28 | A5 | setup.py: with an old `nodejs` installed, run `pkg upgrade nodejs` (nodejs-lts conflicts with nodejs). |
| S29 | 10 | Evidence. The scores are one agent's own, not blind (DIAG says so), and the self-check is 3 situations. After step 4 (V3 + V10 with D21/D22), rerun `tools_self/run_self.mjs` S2's 3 situations once on DeepSeek (at most 0.05 USD, logged) to see the withholding gone. |
| S30 | A4 | `handsLimits` sits next to slice 1's `phoneLimits`; keep both, with the same template phrases. |

## Cost per day (DeepSeek main, defaults)

| Turn | Cost |
|---|---|
| Back-to-back (talk), cache hits: 16k cached at 0.00825, 2.5k new at 0.33, 200 out at 1.32 | ~0.0012 USD |
| Spaced own moment, likely a cache miss (Venice's cache lifetime unmeasured): 18.5k at 0.33, 200 out | ~0.0064 USD |
| Gemma today (MAP §9) | ~0.0037 USD |

Closed, alone, from MAP's daysim turn counts, at ~0.0064 a turn, plus 5-15 phone-earned turns and search fees:

| Setting | Turns a day | USD a day |
|---|---|---|
| Free will off, quiet hours on (house default) | ~35 | ~0.22-0.30 |
| Free will off, quiet hours off | ~57 | ~0.36-0.45 |
| Free will on, quiet hours on | ~69 | ~0.44-0.52 (meets the 0.50 cap late evening) |
| Free will on, quiet hours off | ~106 | ~0.68 (capped at 0.50) |

- The default 0.50 cap fits the house defaults with room to spare. 30 days at the defaults is about 7-9 USD closed.
- Open talk is cheaper per exchange than today, thanks to cache hits.
- The spec's assumption that "everything before RECORDS is a cache hit" holds only within the cache lifetime. The live
  smoke in A8 should also measure a turn 20 min after the last one.

## Checked and found sound

- **Model choice.** Gemma's coyness, mid-flirt search and sense claim are in S1's raw. DeepSeek's vanity and
  frankness are in S2 and S4 (with the withholding noted in M16). GLM's invented history ("since Tuesday", "four talks")
  is in S3 and S5. The `<think>` collision is real (probe and run H).
- **The kid table** already exempts boy, good boy, femboy, baby and babe, so his talk doesn't trip it. The doc's new
  lines (after M17) add no marker.
- **The papers zip** uses explicit keys, so no tokens, salt or inbox leak. `data/` is static-blocked.
- **The body2d overlap.** Faces stay the same 13. body2d's LOOK, dress, ON YOU and `#lookGroup` are untouched. Its
  CLOTHES regexes are the same, so M15 lands cleanly and can read `onYouText`.
- **Android.** A wake lock plus Battery Unrestricted keeps Termux running and on the network through Doze. Termux's
  foreground service keeps the shared uid out of the idle-uid sensor block. Termux:Boot needs one open. Overlay is
  needed for opening Chrome from the background. Node 20+ in Termux has everything the runner needs. TZ must be set
  for Node.
