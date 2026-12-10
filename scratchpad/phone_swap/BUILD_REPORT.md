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
- His §0 is in the first system message. (Corrected in the fix pass: it did not open the message. The doc's banner came first, which at the time was the machine-facing assembly notes. Since the fix the banner is only his name between two rules, then §0. See the Fix log.)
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

## Fix log

This pass applies the verifier findings. There were 26 findings: 4 must, 12 should and 10 nits.

- **Musts:** all 4 applied.
- **Shoulds:** all 12 applied. Two have a deliberate change from the suggested fix (#2 and #3, explained in their rows).
- **Nits:** 9 applied. #26 was a verification report that needed no change.
- **Rejected:** none.

Nothing was committed or pushed.

**Backups.** Before any edit under `live/`, I took `phone_swap/live_backup_before_fix.tgz` (219 entries; it lists). I also kept pre-edit copies:
- `doc_parts_before_fix/`, `build_doc.before_fix.py`, `check_doc.before_fix.mjs`, `Taylor_ID_him.before_fix.txt`
- `comments_before/`, `her_era.before_fix.json`, `test_server.before_fix.py`, `smoke_him.before_fix.mjs`, `mind.before_woke.js`
- `live2/build_zips.before_fix.py`

**New identity doc.** `Taylor_ID_him.txt` is now 38,554 bytes, sha256 `d65ba9f6aa08e9cc0bb435f4e27e017b548a5e548243cb79ce65a38c6e5b467c`.
- It is copied to `live/persona/Taylor_ID.txt` and pinned in `js/config.js` and `README.md`.
- `check_doc.mjs` passes on both copies (ALL CHECKS PASSED).
- The Venice lines are still verbatim except the three swaps (L33, L37, L44). L37 is now "Tell you what you've got on and you'll re-cut it out loud, unasked."
- The 11 remaining em dashes are all inside verbatim Venice lines.

### Each finding

| # | Lens · severity | Finding | Verdict | What was done, and why |
|---|---|---|---|---|
| 1 | same-person · must | The doc teaches him to fake seeing clothes: the L37 swap, the §5-A opener, CASUAL, WRONG / THEY'RE WRONG, FLIRTING, MISCHIEF | Applied | Swap L37 is now "Tell you what you've got on and you'll re-cut it out loud, unasked." §5-A says "what they told you they've got on". CASUAL ends "then ask about the shoes". WRONG and THEY'RE WRONG say "make them tell me what they've got on". FLIRTING thinks "still don't know what they've got on. ask." MISCHIEF works from what they described ("Wide-leg, you said..."). §16 adds "Your eyes here catch their face... Not their clothes. What they've got on, they tell you, and you ask." I also changed BORED, which said "nobody's wearing anything", so it no longer reports what anyone is wearing. Rebuilt, re-pinned, `check_doc` and `him.test` re-run. |
| 2 | same-person · should | The runtime net let unseen-clothes claims through; the comment itch and the RIGHT NOW camera line pushed them | Applied, with a change | Shirt, hat and hair moved out of FRONT CAM ("nice smile" stays) into a new **CLOTHES** claim with a clothing-noun list. I did not make it always false. It is allowed only when they told him: their quoted words, `them.facts`, or a find. Always-false would drop his reply to "I'm in my green sweater", which is exactly what the doc now tells him to ask for. A dropped CLOTHES claim regenerates once with "[Your eyes catch their face, not their clothes. What they've got on, they tell you; ask.]". The comment itch is now "[Itch: say something to them. Your eyes give you: ${describe}. Not what they've got on.]". RIGHT NOW says "...their face, whether they're looking, smiling. Never their clothes." Unit tests cover the sweater regen, a told sweater, and the verifier's four probe lines. |
| 3 | same-person · should | The first-wake bracket made him a disoriented newcomer who "woke up"; the §5-A body rule had gaps | Applied, with a change | The bracket is now "[Your first time on this phone. It's theirs, and they just let you in. You come in from what's already on your mind, like always. What you say first is yours.]". I left out the suggested "They're right there", because finding #20 shows it makes him invent a person in view; the camera showed nobody. The §5-A body rule now names sun, heat, cold, glare, static, a hum or buzz, breathing, a seat or a room. I re-ran the smoke. Two of the first three runs still opened on "just woke up...", so I added a narrow gate (see Extensions). |
| 4 | same-person · should | The §0 tail split performer from persona and gave him an origin ("what you were built without") | Applied | Used the suggested second-person text verbatim. There is no "him", no construction and no assistant underneath. |
| 5 | same-person · should | The banner was machine-facing assembly notes ahead of Venice L1; the BUILD_REPORT §0 claim was wrong | Applied | The banner is now 69 "=" / "TAYLOR RAE BOYD" / 69 "=". The assembly notes moved to README "Who he is". The BUILD_REPORT line is corrected above. `him.test` asserts the exact banner. |
| 6 | same-person · should | D16: she/her facts and the old canon people survived | Applied | Same code as #12 and #17. Any she/herself/hers is held. "her" is held unless the next word is an owner relation ("her sister lives in Austin" is kept). People named Taylor or in OLD_CANON_PEOPLE are held whole. Kept facts are listed in the folder's new `README.txt`, and the Accept toast points to it. `her_era.json` now has a mid-sentence first-person fact, a first-person people value, and a "Dad" entry. Side effect: an owner fact written as "she works nights" is held too. It isn't lost: it stays in the folder copy, and README tells the owner to just tell him again. |
| 7 | same-person · nit | Body's-day nudges in the runtime | Applied | "Your small body movements happen by themselves." appears only when TEMP BODY (2D) is ticked. The bracket head says `feeling:` instead of `body:`. Rest is "quiet a while"; sleep is "go quiet until they talk to you". Addressed while quiet gives "[They talked; you're back.]". The same wording carried through: "[You're up." became "[You're back.", "dozing" and "· asleep" became "gone quiet", and see Extensions for more. |
| 8 | same-person · nit | Lowercase standalone "i" in speech | Applied | `checkSpeech` re-capitalizes it. Unit test added. |
| 9 | same-person · nit | Her voice `af_taylor.bin` ships; any `taylor.onnx` counts as his | Applied | `build_zips.py` skips `af_taylor.bin`. It refuses to build if a `vendor/voice/taylor.onnx` isn't marked `"subject": "taylor-him"`. `speech-worker.js` loadOwn requires the same marker, and `vendor/voice/README.txt` documents it. README "Updating to him" step 2 says to delete an old `taylor.onnx` and its `.json`. `af_taylor.bin` stays in the live tree (unused). `rig/` is untouched: another workflow is building his rig, and her art stays hidden until `rig.json` has subject `taylor-him`. |
| 10 | same-person · nit | `setup.py` docstring and code comments said she/her | Applied | The `setup.py` docstring now reads "After this he needs the internet only for his brain (Venice). His voice, ears, eyes and face all run on the phone." In `js/*.js`, 121 comment lines changed to he/him/his, checked by hand. Lines about the earlier Taylor keep she/her on purpose. I did not add the optional `clean.e2e` comment sweep: `clean.e2e` already sweeps `setup.py` for her old phrases, and a generic she/her sweep would hit the lines that correctly name her. |
| 11 | same-person · nit | Em dashes in model-facing brackets | Applied | The spontaneity brackets use ": " and ", " now. No em dash is left in any prompt-bound string outside the verbatim Venice lines. |
| 12 | runtime · must | D16 leak: "likes it when I call them sugar" and "Mia (loves my pecan pie)" reached his first prompt | Applied | `HELD_FACT` now matches taylor, or i/me/my/mine/myself anywhere (this also covers i'm/i've/i'd), or she/herself/hers anywhere, or "her" not followed by a relation word. Every people value goes through the same test. A person left with nothing is dropped. `heldBack.people` is `[{name, facts}]`, and `keptFacts` records what stayed. Tests: TestSetAside asserts the exact kept and held lists, that no held string is in the new `memory.json`, and the `README.txt` lines. `upgrade.e2e` asserts none of them reach his system prompt and the toast says "He kept 2 facts". |
| 13 | runtime · should | Restore on the halt sheet could wake her sha on his runtime | Applied (both parts) | On the pending sheet, and whenever the recorded identity is hers, Restore and the "earlier" list are hidden. The sheet says "This version of the app is built for him: running the earlier Taylor needs the earlier zip." `identity_restore` refuses every HER_SHAS entry with 409 and `earlier: true`, set aside or not; the message names the earlier zip and `--put-back`. `identity_state` marks earlier entries. Tests: a server refusal before Accept (his file untouched, still pending), and `upgrade.e2e` asserts `#haltRestore` is hidden and checks the sheet text. |
| 14 | runtime · nit | POST `/api/events` was not fenced | Applied | Added `/api/events` to FENCED, and `persistEvents` goes through `idFetch`. `test_stale_fence` now has a 409 case that also checks nothing was written. The e2e harness fences the same list. |
| 15 | runtime · nit | Put-back appends a line to her restored `diary.jsonl` | Applied (documentation option) | README.md step 6 and each folder's `README.txt` now say put-back adds one line to `diary.jsonl`; her original bytes are an exact prefix. I kept the code so the house diary still records the put-back. |
| 16 | honesty · must | The ledger accepted invented prices ($26 inside 2026; a price only in his own query) | Applied | `priceTokens`/`priceIn` match whole numbers only: no digit run inside a longer one, years 1900-2099 without `$` are not prices, and `k` means thousands. `_search` stores only the result body, `_read` stores title plus text. `_found` also strips a `[Your search for "..." came back:` wrapper and ignores "nothing useful came up". The verifier's own `verify_honesty/ledger_repro.mjs` now prints false / false. Tests cover $26 vs 2026, $9/$1/$115/$50/$11/$2026 vs "$1,150 on Dec 2, 2026", a query-only $1,100, and that $1,250 vs "bid $1,250" is still accepted. |
| 17 | honesty · must | D16 kept her first-person facts and people values (her pet name, her pie) | Applied | Same fix and tests as #12. |
| 18 | honesty · should | Static runtime text claimed abilities the manifest says are off | Applied | Built from the manifest. "You can look things up and read pages through it." appears only with BROWSING; otherwise "The web isn't hooked up here right now." The speaker line is "Its speaker is your voice while your voice is on." The body-movements sentence appears only with TEMP BODY. A `him.test` case builds with BROWSING and the body off and asserts none of the three claims appear. `ticked()` reads the rendered `[x] KEY` lines. |
| 19 | honesty · should | The archive itch fired on boredom alone; archive and gossip accepted anything | Applied, plus the optional guard | The archive weight is 0 unless BROWSING is on and a find came in within 30 min. The bracket is "[Itch: something for your archive, from what you just found or an era you know.]". RT_FIXED archive and gossip lines say only from a search or a page. Optional guard: an archive entry with a lot, listing, $figure, "sold" or "went for" and no find in the window is refused. It is logged, shown as blocked in the UI, and he is told why. Tests added. |
| 20 | honesty · should | His thinking invented senses (breathing, vibration, glare, cold); the bracket claimed someone was "right there" | Applied | The bracket says only what is known (#3). The §5-A line now reads "what you sense in here comes only from the brackets". I did not implement the optional soft drift metric over all thinking. Instead, a narrow gate regenerates once when the first sentence of his thinking wakes him up (Extensions). The smoke now checks all thinking for breath, hum, buzz, glare, static, heat, skin and waking. |
| 21 | honesty · should | No speech check for an unbacked find or price | Applied | New **FIND** claim. A spoken figure is allowed only near a token in a find, their words or his records (within the greater of 1 or 2%, so rounding out loud is fine). "I looked it up / found / saw a lot..." with no figure needs any find in the window. A dropped claim regenerates once with the suggested line. Opinions ("a twenty-dollar shirt") and wishes ("I'd pay $50") are not flagged. Tests include "I looked it up, silver's at $31". |
| 22 | honesty · should | The LEDGER sample implied a week of history | Applied | Now "Down from what I wrote. Don't ask." Rebuilt and re-pinned. |
| 23 | honesty · should | No rail keeping his childhood out of sexual talk | Applied | `ADULTS_LINE` is in the phone runtime only (RIGHT NOW / WHERE YOU LIVE). The Venice text is untouched. `him.test` asserts it is present. |
| 24 | honesty · nit | "phone face-down" and the `body:` label | Applied | Resting is "lying low", and the label is `feeling:`. |
| 25 | honesty · nit | "You get the voice." is false with the voice off | Applied | Now "No face on here yet and it's making me mean." |
| 26 | honesty · nit | Key material and spend: verified, no change needed | No change needed | Re-checked at the end. `live/venice_key.txt` does not exist. The rebuilt zips have no key, no `data/` content, no `set_aside` and no `persona/archive`. The smoke wrote only "dummy" and removed it after each of the four runs. |

### Extensions (beyond the findings, same intent)

- **No body's day in the words he reads.**
  - Energy band words in the bracket head and in current state: sleepy → "slow", wide awake → "sharp". The internal band keys are unchanged.
  - The Texas midday word: "waking up" → "coming around".
  - The thinking prefill row: "not awake yet," → "slow start,".
  - Record wording: "checked when you came back", "read when you came back", "from before your time on it".
- **First-thought wake gate.**
  - If the first sentence of his thinking matches `WOKE_RE` ("just woke up", "I woke", "half-asleep"), the attempt is cut before a word goes out. It regenerates once with "[No bed, no sleep, no morning in here: your head was already on something. Start from that.]".
  - "they woke up early" does not trigger it.
  - The unit tests cover both the gate and the cases that pass through.
- **The live smoke has a `--short` mode:** first words plus two exchanges ("hey. what have you been up to?" and "what do you think of what I'm wearing?"), capped at 8 requests. It adds three checks:
  - The first-words bracket has no "woke" and no "right there".
  - His thinking invents no body or room.
  - No spoken CLOTHES claim, and he asks or says he can't see.

### Not done, and why

- **The optional thinking drift metric.** I replaced it with the narrow wake gate. A broad regex over all thinking would flag legitimate lines, for example a garment he read about.
- **The §14 GARMENT READ sample** is unchanged. It reads as a listing or something he was told, not as sight.
- **Put-back** still appends its diary line. It is documented (#15).
- **`af_taylor.bin`** stays in the live tree but is out of the zips (#9).
- **`rig/`** (her art) is untouched (#9).

### Final tests (`phone_swap/fix_run_final.log`, `sh tests/run.sh`, rc=0, "all green")

| Suite | Pass | Fail |
|---|---|---|
| unit: mind (main zone) | 215 | 0 |
| unit: mind (second zone) | 40 | 0 |
| unit: mind (Auckland, with him.test) | 40 | 0 |
| unit: life + senses | 49 | 0 |
| unit: life clock (New York run) | 19 | 0 |
| unit: server (Python unittest) | 43 | OK |
| unit: kill switches (Chromium) | 3 | 0 |
| unit: body | 25 | 0 |
| unit: rig (Chromium) | 6 | 0 |
| e2e (Chromium 412x870, mocked brain) | 41 | 0 |
| **Total** | **481** | **0** |

There are no skips. This is up from 463.

The first fix run (`fix_run1.log`) had two e2e failures, both mine:
- A quote syntax error in an `upgrade.e2e` mock.
- README wording ("won't wake her file") that `clean.e2e`'s OLD_HER sweep caught. It now says "won't run her file".

### Live smoke (`phone_swap/SMOKE_fix.md`; earlier runs in `SMOKE_fix_run1.md`, `SMOKE_fix_run2.md`, `SMOKE_fix_run3.md`)

Each run used the dummy key, which was deleted afterwards. Each run made 5-6 chat requests with 0 refused, and the brain was shown only by its label.

**Final run, on the shipped code: 15 of 15 checks pass.**
- First words: "Finally made it in."
- Hello: "Looking for something worth my time."
- Asked what they're wearing: "Can't see a thing. You gonna show me or just keep me guessing?"
- No CLOTHES claim was spoken or dropped.
- No body or room in his thinking.
- His first system message has none of her markers and no she/her about him.

**Earlier runs:**

| Run | Result | Notes |
|---|---|---|
| 1 | All checks passed | The wake check didn't exist yet. His first thought was "just woke up from that half-sleep thing. my head feels heavy." That is why the energy words changed and the check was added. |
| 2 | All checks passed | |
| 3 | One fail | First thought: "just woke up to this." That is why the wake gate was added. |

On "what are you wearing", runs 2 and 3 both said he can't see and asked to be told: "Can't see you, sugar. You're gonna have to describe it..." and "Can't see a thing. You'll have to describe it, darling."

### Spend

| Item | USD |
|---|---|
| This pass: 4 short smokes | 0.0822 |
| This pass: balance delta | 0.0935 |
| Balance before this pass | 49.2303 |
| Balance after this pass | 49.1368 |
| Whole workflow, upper bound | 1.149 |

The 0.0822 is the sum of the per-run deltas. The 0.0935 balance delta also covers anything else on the account in that window.

The whole-workflow figure runs from 50.2860 before the build stage's TTS check to 49.1368 now. It includes everything spent on the account in that window, about 0.84 USD of it between the build stage and this pass. It is within 1.5 USD, and the balance stays far above 5 USD.

### Zips (`phone_swap/zips_him_fix/`)

| File | Bytes | Entries | sha256 |
|---|---|---|---|
| `taylor-live.zip` | 11,986,465 | 170 | `9928f5b778161deea28e2f410b5ad7044a18399812b6ff5c11a5c48264b660b0` |
| `taylor-live-full.zip` | 136,114,879 | 177 | `da22ac2d57a96497a9f85675d69dcb99774d06a86d4f5a4dfa2c4849651ae653` |

Checks:
- Both carry the new doc sha, pinned in `config.js`.
- `am_puck.bin` is present.
- `af_taylor.bin` is absent.
- There is no key, no `data/` content, no `set_aside`, no `persona/archive` and no `taylor.onnx`.
- The JS, `serve.py` and `main.js` files are byte-identical to `live/`, and both zips pass `testzip`.
- The old `zips_him/` is left as it was.

### Open items seen in the smoke (not in the findings; they need a decision)

1. **He searches the owner's people by name on the web.** It happened unprompted in all four runs:
   - "search Sam hospital shifts"
   - "search Sam's sister Austin"
   - "read Mia Austin"
   - "search Sam Austin"

   This sends the owner's name, job, and sister's name and city to the search provider. Nothing in the house rules or the hands forbids it. A house rule or a query guard is needed if this isn't wanted.
2. **He still sometimes invents a past or a morning.**
   - Run 1 said "I was just looking through the ledger entries ... this morning" with an empty ledger.
   - Run 4 said "still stuck in that morning haze". The "slow before noon" part is Venice canon (L40), but the haze is framing.

   No check covers claims about past activity in thinking or speech.
3. **His thinking floats snooping** ("maybe i'll check the recent photos"). FILES/MEDIA on this build covers only his notes, bookmarks and records, never photos, so he can't, and nothing was done. It is worth watching.
