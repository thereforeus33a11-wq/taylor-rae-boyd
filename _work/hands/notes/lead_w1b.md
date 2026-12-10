# Lead, before wave w1b (10 Dec, 02:10-02:40 UTC)

Done in `W` with no lane open. `LIVE` was only read. Scratch: `HB/live2/w1b/`.

## 1. The w1a lead edits, confirmed on the record

`diff -rq --no-dereference -x vendor -x __pycache__ HB/base/app W` lists, besides H0's files (`hands/`,
`css/his.css`, `css/his-card.css`, `js/hands_words.js`, `tests/unit/hands/`, the hands lines and `LIVE2` default in
`tests/run.sh`) and the H3/H4 merges (merges.log): `serve.py`, `tests/e2e/lib/harness.mjs`, `tests/e2e/lib/venice.mjs`,
`tests/e2e/upgrade.e2e.mjs`, `tests/unit/alive/test_hands.py`, `tests/unit/alive/test_spend.py`,
`tests/unit/mind/run.sh`, `tests/unit/mind/fixtures/freewill_golden.json`. I read each diff against `lead_w1a.md`:

| edit | what the diff does | matches the note |
|---|---|---|
| `serve.py venice_key()` | `VENICE_API_KEY` first; then `TAYLOR_TEST_KEY_FILE` if set, else `ROOT/venice_key.txt`; one docstring line names the knob | yes |
| `harness.mjs` | `NO_KEY` (`LIVE2/testdata/e2e/no_key/absent.txt`, throws if it exists), `dummyKey()` (scratch `dummy-not-a-real-key-0000`), `startServer` sets `TAYLOR_TEST_KEY_FILE = NO_KEY`, `afternoonZone()` (the `Etc/GMT±N` zone at 14:00-14:59 now) | yes |
| `venice.mjs aliveEnv` | adds `TAYLOR_TEST_KEY_FILE: dummyKey()` | yes |
| `upgrade.e2e.mjs` | both pages open with `timezoneId: afternoonZone()` (harness `open()` passes it to the context); test 3 waits for `waitForLoadState('load')` before the `#wake` click | yes |
| `test_hands.py test_off_by_default_and_per_move` | `self.at(kit.local_ms(15, 0))` first | yes |
| `test_spend.py test_the_owners_lane_past_the_cap` | `self.at(kit.local_ms(15, 0))` first | yes |
| `mind/run.sh` | `freewill.test.mjs` out of the phone-zone line, into the `TZ=UTC` line with safety and people | yes |
| `freewill_golden.json` | the six `runtime` sha256s and lengths are the note's table (190b2faa60ba/8897 ... d51bfcc973f8/8892); `houseRules` and `inputs` untouched | yes |
| `js/hands_words.js` | `paused_closed` "...paused fifteen minutes.", `refusals` "[Three refused moves ... for ten minutes.]" | yes |
| `brackets.test.mjs` | `noDigits(label, line)` (fills and `H:MM AM/PM` out, then no digit) on every `HANDS_WORDS` line and every `CANT_START_WHY` phrase | yes |

No `venice_key.txt` exists in `W` or `HB/base/app`. The w1a note's "Left open" race (review.e2e eyes-off) stays with
H2 (section 4).

### The time-of-day fixes, proven (`HB/live2/w1b/tod_w1b.log`, script `HB/live2/w1b/tod.sh`)

Run in `W` at 02:12-02:14 UTC, `TAYLOR_LIVE2=HB/live2`, the stubs on PATH as `tests/run.sh` sets them:

| | TZ=Europe/Paris (03:12-03:13, night, inside the default quiet hours) | TZ=Etc/GMT-12 (14:13-14:14, day) |
|---|---|---|
| `tests/unit/alive/test_hands.py` | 8/8 OK | 8/8 OK |
| `tests/unit/alive/test_spend.py` | 10/10 OK | 10/10 OK |
| `tests/e2e/upgrade.e2e.mjs` | 4/4 pass | 4/4 pass |

- `TZ=UTC node --test tests/unit/mind/freewill.test.mjs` (as it then stood): 55/55, including "runtime block: off is
  byte for byte the block from before (sha256 ...)", the refreshed golden. The whole `TZ=UTC` line
  (freewill + safety + people): 121/121.
- Contrast at the same night hour: `HB/base/app tests/unit/alive/test_hands.py` under `TZ=Europe/Paris` (03:14)
  FAILED `test_off_by_default_and_per_move` with `423 != 200` (`HB/live2/w1b/test_hands_base_paris.log`).
- `test_spend.py`'s base failure needs the 31-minute move to cross local midnight (23:29-23:59 local); none of these
  zones was in that window, so its before/after stays the w1a evidence (`HB/live2/w1a/test_spend_base_2344utc.log`).

## 2. H3's should-fix items: the lead's calls, and the work

Calls:
- (a) **The `_openGate` deviation is accepted.** `guards.js checkableAnswer` and the no-retry cut in `_openGate`
  (RECONCILE §6 said `_openGate` stays "unchanged otherwise") stay: `self.js lookupAnswer` returns null on "Nah, clear."
  and "Dallas won.", so the plan's own test cannot pass without them.
- (b) **Holding every `kind !== 'addressed'` turn is the rule** (the plan's prose and the map). PLAN_CHANGES M3's
  formula (`honest && kind === 'addressed' && (...)`) is the error. `mind.js _attempt` stays as H3 built it: his own
  moments, results, events and first words hold their says to the end of the reply while honesty is on.
- The `this._intents` turn check in `_finish` overlaps `lookedUp`; it stays as a second guard.

Work (no change to `js/mind.js` was needed; the tests pin what it does):
- `js/guards.js CHECKABLE_ASK`, narrowed to a fact asked of a thing. New `WHAT_BE`, `NOT_US` (not "you", "u", "ya",
  "we", "i", "me", "us" right after the verb) and `GAME`. Now: a game's score ("what's the score", "final score", "the
  score of the Cowboys game", "score right now"), not any "score"; "how much is/are/was/were X" and "how much for/money"
  but not about him or them, nor "how much is too much / enough / that true"; "what/how much does X cost / run / go for"
  ; "what are gas prices"; "price of X ...?" as a question; "when does/do/did" not of him or them; "is/are X open/closed"
  not of him or them and not "open to / with / about / up", "closed off", "open-minded"; "what time" but not "what time
  do you / should we". The weather, "opens at", "open today" and "who won" are as H3 had them. The comment above it
  names the talk it leaves alone. `LOOKUP_ASK` is untouched (its sha256 pin passes).
- `tests/unit/mind/guards.test.mjs` +1: "CHECKABLE_ASK, narrowed": 14 real checkable asks hit (pearl snap buttons, who
  won last night, a new truck's cost, the boots, tickets, the final score, the Cowboys game, a curly-apostrophe
  "what’s the score", "score right now?", the post office closed today, the bank open, when they close, the price of
  eggs, the time in Tokyo); 14 everyday lines miss, the three named ones ("how much do you love me", "are you open to
  that", "I love the score of that movie") among them. H3's own hit and miss lists still pass.
- `tests/unit/mind/freewill.test.mjs`:
  - "his own moments" test: the honesty-off case now records when each say went out and asserts
    `[{ text: 'Nah, clear.', done: false }]` (out before the stream ended), and a second honesty-off case on his own
    moment (`kind: 'spont'`, Free will on) asserts `[{ text: 'Huh.', done: false }]`.
  - new "the quiet cue (lead w1b): a reply cut at the length limit ...": his own tags only, streamed with
    `finish_reason: 'length'`: no cue, no diary `quiet`, `cut_length` logged, nothing asked again; the same reply with
    `finish_reason: 'stop'`: the cue once (the control).
  - new "... a reply with no tags ...": an empty reply (twice: the one retry) gives no cue; plain words with no tags are
    spoken and give no cue.
  - new "... the lease, the closed cap and a pause from the server ...": the chat call answers 423 `{"lease":true}`,
    429 "closed cap", 423 "paused": each logs `held` with its why, one call (no fallback, no retry), no cue, no error.
  - new "answer-then-search (lead w1b): everyday talk streams; ...": the three named lines, addressed with Free will on:
    his first say goes out before the stream ends; "how much does a new truck cost", "is the post office open today",
    "what's the score of the Cowboys game": every say waits for the end.
- Mutations (a throwaway copy, `HB/live2/w1b/mutations.log`; the copy is deleted): `_finish` without `att.choseQuiet`
  fails the length, no-tags and lease/cap/pause tests; `choseQuiet` without `finish !== 'length'` fails the length test;
  "any silent turn is quiet" (`att.choseQuiet || !rec.spoke`) fails all three; the hold ignoring the honesty switch fails
  the honesty-off case (the old case passed on that mutant); H3's wide `CHECKABLE_ASK` put back fails both new
  narrowing tests.
- `freewill.test.mjs` 59/59 at `TZ=UTC`; `guards.test.mjs` 32/32.

Not changed: `checkableAnswer` still cuts a plain opener ("Sure thing") said ahead of a search on a checkable turn, and
that cut uses up the retry. With the ask narrowed, that only happens when they asked a fact a search answers. Left to
H22 (`guards.js`) if it shows up in use.

## 3. H4's should-fix items

- `hands/motor.py take_in_ms`: new `SCREENFUL_MAX_MS = 90000`; the take-in time is capped at 90 s after his pace is
  applied, in every mode (a skim of a very long screenful too). The `read` base keeps its 3-90 s range. Docstring says
  "Never over 90 s a screenful, his pace applied."
- `tests/unit/hands/test_motor.py` +1, `test_at_most_90_s_a_screenful_after_his_pace`: at the slowest pace (slow band,
  fresh sad face, 600 phone minutes, `read` x 1.74) a 5,000-word and a 300-word read are 90,000 ms; a 20,000-word skim
  is 90,000 ms; 2,000 seeded runs of every mode on a new page stay at or under 90 s; under the ceiling his pace still
  multiplies (110 words slow = 30 s x 1.45; 5,000 words sharp = 90 s x 0.85). On the merged motor it fails
  (`156600 != 90000`, `mutations.log` M6). 25/25 pass.
- The module docstring's last paragraph is now the one fact: "It is there so his time on a screen takes a body's time."
- `SETTLE_STILL_MS` / `SETTLE_MAX_MS`: left in place; `HB/requests/H8_H12_motor_settle.md` for H8 (space.js look's
  settle) and H12 (send them with the look, or a matching test, or remove them).
- `WEIGHTY`: left as the five labels; `HB/requests/H12_slice2_motor_weighty.md` for H12 (leaving a long page) and the
  slice 2 package that adds a post's Send.
- The typing-rate test's lead (H4 verifier note) is left as it is: without the lead the rate is still about 3 a second.

## 4. H2's request

`HB/requests/H2_house_post_order.md` (the owner's last click must win: `js/main.js` house posts in click order, a test
that holds the first POST back) is left for H2, which owns `js/main.js` this wave. I did not edit `main.js`.
**For the H2 builder's queue: H2 must apply `HB/requests/H2_house_post_order.md`.**

## 5. Full suite on W

`sh tests/run.sh` in `W`, `TAYLOR_LIVE2=HB/live2`, `PYTHONPYCACHEPREFIX=HB/live2/pycache`, no lane, no key file,
02:18-02:39 UTC (night in the phone's zone): **exit 0, "== all green ==", 11 sections; 1241 tests, 0 failures**: node
1006 (1003 pass, 3 skipped, the same three self-skips as the base), Python 235. Against gate w1a's 1234: +4 freewill,
+1 guards (run twice by `mind/run.sh`, the second time in `TZ=Pacific/Auckland`), +1 motor. The review.e2e eyes-off race
did not show. Log: `HB/live2/w1b/run_w1b.log`.

LIVE untouched: `sha256sum -c --quiet HB/notes/LIVE_sha_before.txt` in `LIVE` returned rc=0 with no output before the
run (02:18) and after it (02:40); 281 entries. Disk after: 3.1G free on /, `HB` 250M.

## Files changed in W by this step

- `js/guards.js` (`CHECKABLE_ASK` and its comment; `WHAT_BE`, `NOT_US`, `GAME`)
- `tests/unit/mind/guards.test.mjs`, `tests/unit/mind/freewill.test.mjs`
- `hands/motor.py` (`SCREENFUL_MAX_MS`, `take_in_ms`, module docstring), `tests/unit/hands/test_motor.py`

New requests: `HB/requests/H8_H12_motor_settle.md`, `HB/requests/H12_slice2_motor_weighty.md`.
