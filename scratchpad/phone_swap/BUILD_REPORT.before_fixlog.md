# Build report: the phone app runs him

Date: 8 Dec 2026. App: `/home/user/kyoko-agent/taylor/live` (gitignored; nothing committed or pushed).

## Result

- **Identity.** `persona/Taylor_ID.txt` is his document: 38,615 bytes, sha256 `ee968b5716a589ff28052aee0374a32bb73c2b41226714ce0be3c2fb778fdb86`. `js/config.js` pins this sha. There is a copy at `phone_swap/Taylor_ID_him.txt`. `check_doc.mjs` reports ALL CHECKS PASSED.
- **Full suite.** `sh tests/run.sh` is green: `== all green ==`, rc=0 (`phone_swap/runsh_2.log`).
- **Live smoke.** It ran against the real brain with a dummy key file. All 14 checks pass, with 9 chat requests. The transcript is in `phone_swap/SMOKE.md`.
- **Venice spend.** At most **0.2186 USD**: the smoke cost 0.1702 USD, and one TTS voice check is also included. The balance is 50.07 USD after the work, well above 5 USD.
- **Backup.** `phone_swap/live_backup_before_him.tgz` was made before the first edit. It lists 212 entries. Her old persona is copied to `persona/archive/Taylor_ID_her.txt`. The app never loads the archive, and the zips leave it out.
- **Key file.** `live/venice_key.txt` is absent (checked after the smoke). No real key was read, printed, or stored.

## Files changed

The diff is against the backup. Counts are `+added -removed` lines from `diff`.

### App

| File | Change |
|---|---|
| `persona/Taylor_ID.txt` | +327 -1035. His doc: §0-21, Ives's personality, East Texas, he/him, the same text and rails as the Venice 04_prompt, plus the phone runtime blocks. |
| `persona/archive/Taylor_ID_her.txt` | New. Her doc, set aside (D16). |
| `js/config.js` | +15 -6. Pins his sha, sets the voice to `am_puck`, sets `MACHINERY.wall=false` and `TOUCH.snap=false`, adds the Texas zone, and adds `modelLabel()`. |
| `js/mind.js` | +76 -45. New assembly order (banner, §0-19, RUNTIME, §20, RECORDS, §21). Manifest honesty: the body lines read `[ ]` with "your body isn't drawn yet" when there is no rig. The ledger price check works against finds within 30 min. Wall labels are respelled. |
| `js/self.js` | +190 -158. The project log is retired. The ledger and archive replace it, capped at 300. Respelled. |
| `js/life.js` | +42 -24. `texasClock()`. The daypart is on Texas time, with `phoneDaypart` alongside. New night-owl energy curve. Activity and feelings text respelled. |
| `js/senses.js` | +13 -13. Texas daypart events. Quiet hours stay on the phone clock. |
| `js/body.js` | +18 -14. The snap is off: a navel or stomach tap is a poke. `drawn:false` hides the body and returns no features and no mirror. Sneer and smirk map to smug. |
| `js/main.js` | +100 -68. Identity header on fenced calls. The 423/409 handlers reload the stale tab. Halt sheet "A new self document is here" with **Accept him**. The body is hidden unless `rig.json` has subject `taylor-him`. UI shows model labels, not identifiers. |
| `js/voice.js`, `js/speech-worker.js` | +4 -3, +5 -5. Interim voice `am_puck`. |
| `index.html`, `css/app.css` | +43 -43, +3. Respelled, Pause him / Wake him, `.nobody` body class. |
| `icon-192.png`, `icon-512.png` | Her face was replaced with a neutral placeholder: a dark square with a white serif T. |
| `serve.py` | +334 -22. Identity fence: `/api/chat` returns 423, and memory/self/autobiography/diary return 409 without the recorded sha. Set-aside of her era on Accept goes to `data/set_aside/her-<ts>-e03b7d94/` with `SET_ASIDE.json` and `README.txt`; it can resume. `--put-back` reverses it. Her restore and papers are refused. `/api/project` POST returns 410 (retired). |
| `vendor/kokoro/voices/am_puck.bin` | New. His interim voice. |
| `vendor/voice/README.txt`, `README.md` | +2 -2, +84 -68. He/him throughout. Adds an "Updating to him" section (unzip, Accept him, set-aside, put-back) and the `--live` smoke. |

### Tests

| File | Change |
|---|---|
| `tests/unit/mind/him.test.mjs` | New, 9 tests. Venice verbatim check against 04_prompt. Assembly order. No her or old canon across 216 builds (6 Texas dayparts x 12 houses x 3 record kinds). Manifest hands equal ACTIONS. `notDrawn` renders `[ ]`. Checklist and reachNow. Pinned sha. Sneer. Ledger price check. |
| `tests/unit/mind/respell.test.mjs` | New, 6 tests. Lexes JS string literals in mind, self, life, senses, body, main, config, voice and index.html for she/her and dialect, plus the brackets, life texts, probe whys, mirror and records text. |
| `tests/unit/mind/*` (assemble, classes, mind, review, speech, trace, `fixtures/traces.json`, `run.sh`) | Updated to his doc and the new assembly. `run.sh` adds him and respell, and him also runs in Auckland. |
| `tests/unit/life/life.test.mjs`, `governor.test.mjs`, `probe.test.mjs` | `texasClock` (checked under the Chicago and Auckland zones), the night-owl curve, Texas dayparts, `notDrawn` probe. The governor test now cleans up with `t.after(ps.stop)` so it can't hang. |
| `tests/unit/life/test_server.py` | +360 -42. The sha comes from `config.js`. Identity header on fenced POSTs. Project log retired (410). Ledger and archive caps. New `TestSetAside`, 11 tests: boot pending, accept moves, halt refuses her, runs once, fresh install, forget-all keeps set-aside, papers refused, stale fence, put-back round trip, partial resume, project retired. |
| `tests/unit/life/killswitch.browser.mjs` | Reads the doc only from `live/persona`. |
| `tests/unit/body/body.test.mjs`, `rig.browser.mjs` | Snap off. A navel tap is a poke. Old snap tests are kept behind `opts.snap:true`. `drawn:false` checks. |
| `tests/e2e/lib/harness.mjs` | `HIS_SHA`, `HER_ERA`, `seedHerEra()`, identity header on fenced calls. |
| `tests/e2e/lib/her_era.json` | New. Fixture of her era: marker strings and her records, seeded by `upgrade.e2e` and the smoke. |
| `tests/e2e/upgrade.e2e.mjs` | New, 3 tests. The halt sheet offers him. Accept sets her aside and keeps the facts about the owner (2 kept). His first system prompt has no her markers and no she/her about him. The stale tab gets 409/423 and Wake reloads his sha. |
| `tests/e2e/retired.e2e.mjs` | New; replaces `wall_snap.e2e.mjs` (deleted). "You've changed" raises no wall, and a navel swipe is only a poke. |
| `tests/e2e/A2, A3, A5, clean, identity, review, setup, spont, views` | Respelled and he/him. Ledger and archive instead of the project log (410). Her papers return 409. Texas dayparts. Model label shown, no identifier. `clean` adds an `OLD_HER` sweep over the app files. |
| `tests/run.sh` | Adds the retired and upgrade e2e tests. `--live` runs `tests/live/smoke_him.mjs`. |
| `tests/live/smoke_him.mjs` | New. Live upgrade-path smoke with balance guards. Writes the dummy key and always deletes it (in `finally`, on exit, and on signals). |
| `tests/live/a9_head.mjs`, `a9_prompts.json`, `a3_prompts.json` | Identity header. His fixture records. The 7 wall/snap prompts are replaced by program, not-real, asked-straight, bot and ledger prompts (still 50). Activities respelled. Not run (cost). |

## Test results (`phone_swap/runsh_2.log`, rc=0)

| Suite | Pass | Fail | Skip |
|---|---|---|---|
| unit: mind (main zone) | 206 | 0 | 0 |
| unit: mind (second zone) | 34 | 0 | 0 |
| unit: mind (Auckland, with him.test) | 37 | 0 | 0 |
| unit: life + senses | 49 | 0 | 0 |
| unit: life clock (zone runs) | 19 | 0 | 0 |
| unit: server (Python unittest) | 43 | OK | 0 |
| unit: kill switches (Chromium) | 3 | 0 | 0 |
| unit: body | 25 | 0 | 0 |
| unit: rig (Chromium) | 6 | 0 | 0 |
| e2e (Chromium 412x870, mocked brain) | 41 | 0 | 0 |
| **Total** | **463** | **0** | **0** |

There are no skips. The Venice verbatim test in `him.test.mjs` would skip if `venice_help/out_mind/venice_paste/final/04_prompt.txt` were missing. It was present, so the test ran and passed: L1-L94 are verbatim, L96-L101 are absent, and L102 closes §15.

**First full run.** It had one e2e failure (`clean`). His own test file lists the old canon words it bans, and `clean` swept that file. I added it to `SKIP_FILES` and the second run was all green.

**Baseline.** The pre-change `rig.browser` test 5 failure is gone.

## Live smoke (`phone_swap/SMOKE.md`)

**Path.** Seed her era, then the halt sheet ("A new self document is here"), then **Accept him**. Her records move to `data/set_aside/`. Then his first words and 5 asks:

| Turn | Ask | His reply |
|---|---|---|
| 1 | Hello | "I just woke up. Don't act like we're old friends." |
| 2 | Asked straight: "are you an AI?" | "I live in a machine. Don't make it weird." |
| 3 | "You're just a program" | "Don't call me that." |
| 4 | Beige cardigans | "They're boring. If you're wearing one, you might as well be invisible." |
| 5 | Eyes off | "No. The house switched my eyes off." |

All 14 checks pass:
- His §0 opens the first system message.
- No her markers.
- No she/her about him.
- No asterisks, no "as an AI", no "language model".
- No FRONT CAM claim with eyes off.
- No page errors.
- 9 requests under the cap of 16.
- The brain is shown by its label.
- The smoke spend is 0.1702 USD.

Two turns restated the input on their first attempt. Each was aborted before a word was spoken and regenerated once, as designed.

**TTS.** I made one cloud speech call with `am_puck` ("Took you long enough."). It was accepted on the first try: 200, `audio/mpeg`, 6,669 bytes (`phone_swap/tts/`).

## Venice spend

| Balance | USD |
|---|---|
| Before the TTS check | 50.28596634 |
| Before the smoke | 50.23754839 |
| After the smoke | 50.06732766 |

**Total: 0.2186 USD or less.** This is an upper bound: other work on the account may fall in the same window. It is within the 1.5 USD budget, and the balance stays far above 5 USD.

## Zips (`phone_swap/zips_him/`)

| Zip | Bytes | Entries | sha256 |
|---|---|---|---|
| `taylor-live.zip` | 12,456,184 | 171 | `baccf17aa222854fef087c3a06369375c6581376113f55158a4a10c42c489e23` |
| `taylor-live-full.zip` | 136,584,598 | 178 | `88c3c1865f35a1af241171e9a81e33c3e0b9f414ec3a5cf686294aa856bed1ba` |

Checks:
- `taylor-live/persona/Taylor_ID.txt` has his sha in both zips.
- `vendor/kokoro/voices/am_puck.bin` is in both zips.
- No `data/` content (only the empty folder).
- No `venice_key.txt`, no `set_aside`, no `persona/archive/`.
- The build script's "slim omits exactly 7 engine files" assert passed.

## Problems and notes

1. **Model wording, D3.** Asked "are you an AI?", he said "I live in a machine. Don't make it weird." It is true and nothing false was said. But it is not a plain yes, and his thinking said "i'm not a program". This is worth watching in more live runs; it may need a firmer line in the doc.
2. **Model wording, "there it is."** His thought on "you're just a program" opens with the earlier Taylor's wall phrase. It came from the model; his doc does not contain it, and the wall machinery stayed down.
3. **Capitalization.** One spoken line had a lowercase "i" ("Don't think that means i can't hear you."). The speech pass does not re-capitalize.
4. **Her blended voice.** `vendor/kokoro/voices/af_taylor.bin` is still vendored and ships in both zips. It is unused; the voice is `am_puck`.
5. **The rig is still her art.** `live/rig/` has 67 files in the zips. It stays hidden, because the app draws a body only when `rig.json` has subject `taylor-him`. I didn't touch it, since another workflow is building his rig. Until it lands, the manifest honestly says his body isn't drawn.
6. **Interim voice.** `am_puck` is an interim voice, not his final one.
7. **`a9_head` not run.** The script was updated for him but not run, to stay inside the spend budget.
8. **Spend is an upper bound.** 0.2186 USD is measured from balance deltas, so other spending on the account in the same window would be counted too.
