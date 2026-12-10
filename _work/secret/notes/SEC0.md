# SEC0: his secrets, the new files (notes)

Branch `work/secret-SEC0` from `work/secret-s0`. Only new files under `_work/secret/build/` and this note; `app/` is
byte-identical to `work/secret-s0`'s. Tests run on the overlay copy `_work/secret/build/overlay.sh` makes.

## What was built, by function name

`build/app/alive/secret.py` (the module; `init(api)` → `Secrets`, reached as `ALIVE.secret`):

- **Words (spec §5.3).** `_norm` (NFKD, marks dropped, casefold, apostrophe look-alikes straightened, offset map),
  `_fold` (apostrophe between letters dropped, `'em` written onto a word split, every other apostrophe a space),
  `tokens` (letter/digit runs, digit runs joined across one space or dash, dropped-g read as `-ing` when that form is
  common, `_stem`), `contracted_forms` (rule (a)-(d) → `GEN_FORMS`, belt pieces → `BELT_PIECES`), `STOP_BASE`,
  `STOP_ALL`, `FOLD_WORDS`, `WORD_PIECES`, `load_common`, `Words.base_class`.
- **Matcher.** `Secret` (per-secret tokens and classes; digit runs classed in the secret: long number, year with the
  code-word exception, time, date; `short`), `Matcher.match(text)` → `[(start, end, kind, item_id)]` with kinds `run`,
  `pair`, `whole` (a short secret's 2+ token sequence), `one` (a one-token rare secret), `number` (a long number alone);
  `COUNTED = {run, pair, whole}` for `told` and the flag. `Secrets.matcher(extra)` builds it over what's on file with
  the known set (`_known`, cached on memory.json/people.json mtimes; `request_words` adds a request's own quotes).
- **Hush step.** `Hush` (streaming: `push`/`end`, split openers and closers carried), `scrub_hush` (one shot).
- **Grammar.** `Grammar` (reads `ACTIONS` and `TAG_NAMES` from js/mind.js, `wireTag` from js/config.js, the feel words
  from js/feel.js; a failed read → every span inner and one `secret: grammar` line), `Walk` (TagParser by position, as
  it streams: `raw`, `spoken`, `unit` segments that concatenate back to the input), `spans`, `spoken_of`.
- **Scrubbers.** `_unit` (scrub_unit's core: a match anywhere → the whole unit is the mark, edge whitespace kept),
  `_line_units`, `Secrets.scrub_unit`, `scrub_inner`, `scrub_reply` (one-shot of the stream: `(text, flagged, ids,
  told_ids)`), `speech_strip`, `has_mark`.
- **SecretStream** (`Secrets.stream(req, mind, fail)` → `SecretStream`, or None with nothing on file): `feed(bytes)` /
  `feed(b'')`, byte buffer and line split, opening frame with `taylor_secrets`, frames rebuilt from known fields, hush
  then Walk, inner units held to their end, spoken text streamed, reasoning run held as one unit, `taylor_secret` flag on
  the frame that ends a counted spoken match, `bytes_out`, fail-closed, `record_reply` on keyed calls only.
- **Non-streamed.** `Secrets.rebuild_nonstream(bytes)`.
- **Store and routes.** `_load`/`_save` (0600 file, 0700 folders), `give`/`replace`/`take`/`forget_all`/
  `forget_owner`/`listing`, `guard` (the §6 reads), `route_get`/`route_post`, `ROUTES`.
- **Drops.** `apply_drops`, `_apply_drop`, `_done`, `start`/`stop` (the 2 s thread).
- **Block.** `escape_text`, `first_sentence`, `Secrets.parts`, `plan` (all-fit / floor / fill), `_assemble`,
  `build_block`, `block(now, mind, ctx)`, `no_key_line`, `AFTER_LINE`, `day_long`/`day_short` (Texas time),
  `num_words`.
- **Touched.** `touched(req)` (the newest user quote, `stats.lastWords`, the last 3 assistant messages, the in-memory
  record of the last 3 keyed replies), `record_reply`.
- **inject.** `inject(req, minor, mind)` → `(body bytes, chars added, items carried)` or None; `_allowed` (allowlist),
  `_hold_kid` (a stored hit removed, diary counts it), `RefuseN`.
- **Belts.** `belt_memory`, `told_from_history`, `add_told`, `belt_self`, `belt_people`, `belt_autobiography`,
  `belt_diary`, `belt_note`.
- **Kid joins.** `kid_ctx_join(window_texts)`.

Other files: `alive/secret_common.txt` (10,000 forms from wordfreq 3.1.1's English list, source and licence in line 1),
`tools/secret.py` (the Termux tool), `tests/unit/hands/test_secret.py`, `tests/unit/hands/secret_grammar.test.mjs`,
`tests/unit/hands/fixtures/secret_grammar.json`, `tests/unit/hands/lib/secret_canary.{py,mjs}`,
`build/e2e/hands_secret.e2e.mjs` (draft), `build/overlay.sh`, `build/api_extra.py`.

## Where the spec could be read two ways, and how I read it

1. **Header lines.** The §1.1 code block's wrapping is the doc's: the header is three lines (`YOUR SECRETS`, the first
   paragraph, the second). 969 chars.
2. **Frame wording.** With an owner name: `Mason (the one whose phone this is) …` as the example shows; without: `the one
   whose phone this is …`. A replace adds `, and changed it on 11 Dec` (short date) before the colon. Several `told`
   entries are joined with `, ` (last 5).
3. **Dayparts.** life.js's six, worded: night, early morning, morning, afternoon (midday), evening, late evening.
4. **Stop list and folds.** `one` is stop; `ones` is a FOLD word (common). The generator was run against the common list:
   every generated form there is either a FOLD word or a contraction typed plain (`dont`, `im`, `thats`, `hes` …), so no
   FOLD word was added. `don` and `haven` stay belt-stop as the spec lists them; `can` and `won` keep their own class.
5. **Stems.** Suffixes tried in the order `ing`, `es`, `ed`, `ly`, `s`, first that leaves 4+ letters.
6. **Runs and pairs.** One gap per run in total (one inserted text word or one skipped secret word). A pair's two tokens
   are at most 4 text positions apart. Classes for counting come from the secret.
7. **Long numbers in the text.** Matched when the long number's digits appear inside a joined digit run of the text.
   A dash-joined digit run of the secret is a date only when every join is a dash and the groups read as a date.
8. **Feel units.** The name-and-strength rule needs a `|`; the strength is optional. With no `|` the body is one unit.
9. **Units keep their edge whitespace;** a do line keeps `verb:`; a feel keeps `name strength |`.
10. **Inner writing that isn't a reply** (non-streamed answers, summaries, notes, facts, diary traces, hands notes):
    the hush step, then every line an inner unit, its leading and trailing tags kept (so `<keep>…</keep>` survives as
    `<keep>⟦secret⟧</keep>`). History entries go through the grammar (says stay as written).
11. **SSE framing.** Spec §5.4 says blank lines pass unchanged; passing upstream blank lines would make the page's byte
    count follow the hidden token count, so SecretStream drops upstream blank lines and ends each frame it writes with
    its own blank line. `event:` and comment lines pass.
12. **Frame batching.** Decided output is held until it holds something visible (spoken text or a finished unit), so
    the frames never depend on how the hidden part was chunked. The reasoning run is one frame, sent when content
    starts or at the finish, under the field name upstream used.
13. **Upstream error event** → `data: {"error":"brain"}`; the rest of that reply is dropped (`[DONE]` still passes).
    **Fail-closed** replaces everything of that read, including frames already built in it.
14. **n ≠ 1.** `inject` raises `RefuseN` (only on a call that would carry the block or a wordless line); serve.py must
    catch it before its generic `except` and answer 400 `{error: 'n'}`.
15. **Every item minor-held on a keyed call** → the no-key line (N counts them all), not an empty block.
16. **`how`** other than whisper/settings on the route reads as settings. **Termux tool counts** are digits, as the spec
    example; its refusal words are mine (`Not kept: that crosses his fixed line.` etc.).
17. **The kid joins** keep an id-only event log (`log`: `{at, id, op}`, no words, last 200) in secrets.json, so "the
    n-th newest line ↔ the n-th newest give or replace" still works after a take back (a taken-back one joins nothing).
18. **`type`** is spoken only when it is in `ACTIONS` (it isn't in this tree yet; read as landed).
19. **Known words** also take a record's `label`.
20. **Guards:** the sexual-term-with-age case calls `flag_minor(…, stop=False)` then `kid_stop('heard')`, so one stop.
21. **Termux drops in the kid window:** the `.done` refusal is written once per drop; stale `.done` files are removed
    after 60 s.

## Tests (on the overlay copy)

- `python3 -B tests/unit/hands/test_secret.py`: 70 tests, green (T-store 6, T-block 7 with T-cost, T-budget 11 with the
  2,000-store check, T-scrub 9, T-stream 10 with every byte offset, T-store-belt 4, T-allow 4, T-guards 12, T-drop 6,
  the helpers' agreement 1).
- `node --test tests/unit/hands/secret_grammar.test.mjs`: 2 tests, green: the fixture (24 cases, the review's three and
  the hush examples included) and the fuzz at 5,000 replies, seed 20261210. Also green with `SECRET_FUZZ_SEED` 7, 99,
  12345 and 424242.
- T-cost on this run: header 969 chars; frames 132-166 chars; first-sentence lines ≤ 153 chars; a one-sentence secret
  287 tokens.
- The mind-key cases, T-aside and every serve.py-path case are SEC1's.

## Suite on the overlay copy

SUITE_RESULT

## Requests filed

None. The existing requests cover what SEC1 needs.

## Open points for SEC1

1. Wire-up names: `ALIVE.secret.inject(req, minor, mind)` (catch `RefuseN` first), `ALIVE.secret.stream(req, mind,
   fail)` (None with nothing on file; `fail='unit'` is the knob for `TAYLOR_TEST_SECRET_FAIL`), `stream.feed`,
   `stream.bytes_out` for boot.log, `rebuild_nonstream`, `kid_ctx_join(window_texts)` at the three kid reads,
   `belt_memory`/`told_from_history(before, after)` on POST /api/memory, `belt_self`, `belt_people` (only on the page's
   own POST /api/people: the module can't tell an owner-set fact), `belt_autobiography`, `belt_diary`, `scrub_unit`
   for `_hands_init`, `speech_strip`, `forget_all`, `forget_owner`, `on_file()` for `handle_error`.
2. The POST route's opts are the spec's `{'pair': True, 'max': 196608}`; serve.py's `_call` answers invalid UTF-8 with
   400 `bad json` before the module sees it. For `why:'text'` on invalid UTF-8 through serve.py, add `'raw': True` to
   that route (the module already parses bytes) or accept the 400.
3. `test_secret.py` builds its api from serve.py's own `_alive_init` once it has `load_memory` and `their_words`, else
   from `api_extra.py` (the overlay puts it in `tests/unit/hands/lib/`); after SEC1 `api_extra.py` isn't needed.
4. The e2e draft names harness and mock helpers that don't exist yet (`pairPage`, `sseRecorder`, `stderrText`,
   `venice.script`, `sideReply`, Settings helpers); they follow `requests/H25_secret_harness.md`.
5. A note on this build: one early failing assertion printed two derived everyday-worded test secrets (not the canary)
   into this session's transcript. Every assertion in `test_secret.py` now masks test secrets in its failure message;
   no file or commit holds them.
