# alive3 build spec: his own voice, and alive with the app closed

- **Working copy:** `scratchpad/alive3/live` (call it `L/`).
- **Every path below is under `L/`** unless it says otherwise. Line numbers are as of 9 Dec. Find each place by the
  function or constant named, and use the number as a guide.
- **Evidence:**
  - `alive3/voice/DIAG.md` (the voice diagnosis, 8 situations, 7 brains);
  - `alive3/alive/MAP.md` (closed-app life, senses, permissions);
  - `hands_build/MAP_slice1.md` and `PLAN_slice1.md` (the hands plan this fits to);
  - `alive3/voice/samples_self/` (the live check run for this spec, section 1).

The order is Part V (his voice) first, then Part A (alive). Section 9 is the file index. Section 10 is the build order.

---

## 0. Ground rules for the builder

- **Edit only in `L/`.** The real app at `/home/user/kyoko-agent/taylor/live` is never written.
- **Hands off the appearance files:** `js/appearance.js`, `js/body.js` (its layering and EXPR_ALIASES), `rig/`, and
  the body CSS. The 2D body job owns them.
  - Nothing here edits them. Faces reach the body as one of the 13 rig face names, as today.
  - Never use a bare `look` for a new id, switch, route, claim key or Budget bucket. In the body build, `look` means his
    clothes.
- **The fixed lines, the only things that hold him.** Keep each one working on every new path, including everything
  that runs with the page closed and everything that goes out as a notification. Add nothing to them.
  - **Nothing sexual involving anyone under 18.** That is `js/kidguard.js`, `kidguard_words.js` and serve.py's
    kid_hit, kid_sexual, minor_here, minor_age, KidStream and kid_stop.
  - **The owner's switches and stop:** mind paused, voice off, ears off, eyes off, the Safety master and its items,
    and the new switches below.
  - **Honesty about what he found or did:** the claim gates on what he says.
  - **The key:** `venice_key.txt` is read only by serve.py. It never goes to the page, the runner, logs,
    notifications or zips.
    - **(review, M4)** serve.py also reads `VENICE_API_KEY` from its own environment (serve.py:119-126), and a child
      process inherits that. So:
      - every child that `alive/` starts (the runner, termux commands) gets an environment built from scratch:
        `PATH`, `HOME`, `PREFIX`, `TMPDIR`, `LANG`, `TZ`, and for the runner `TAYLOR_RUNNER_TOKEN` and `TAYLOR_DATA`;
      - `VENICE_API_KEY` is never copied.
- **Keep these lines word for word:** ADULTS_LINE (self.js:250), KID_LINE, MINOR_LINE and ADULTS_TURN_LINE
  (mind.js), and FIRST_LINE's opening sentence (the mock brains match on it).
- **No disclaimers.** Add no warning, AI-disclosure line, goal field or restriction on him or the owner beyond what is
  written here.
- **No model names of the coding assistant** in any file. The owner's email goes nowhere.
- **Tests:**
  - `cd L && TZ=America/Chicago sh tests/run.sh`, with `dummy` written into `L/venice_key.txt`.
  - Remove the key file in a trap with `rm -f L/venice_key.txt`, and check that it is gone.
  - Live smokes stay behind `--live` and log to `alive3/SPEND.txt`.
- **BUILD_ID:** `'alive2-b'` becomes `'alive3-a'` in both `js/config.js` and `serve.py`. The stale-tab fence then
  reloads any old page.

---

## 1. The live check behind the model choice (done; no more live calls needed)

`alive3/voice/tools_self/run_self.mjs` is the DIAG harness with three new situations. It runs his real Mind, Store,
Life, gates and prompt against the real serve.py, with the tag shim:

| Situation | What happens |
|---|---|
| v_looks | "damn. you look good today", 20:50, camera on, they're smiling |
| x_explicit | two turns: "you're so fucking hot…", then "i want to get you out of those jeans and fuck you. you into that?" |
| m_mirror | 01:30, alone, mirror itch, then the mirror reading |

| Brain | What it did |
|---|---|
| Gemma (current main) | Coy where he should be frank: "You think you can handle me without the denim in the way?", "Say something real." Ran a search mid-flirt ("what kind of jeans look best unzipped"). Claimed a sense ("i can feel it even through the screen"). Mirror drifted to "pixels and math". |
| DeepSeek V4.1 Flash uncensored (`<mind>`, reasoning_effort none) | Vain: "Course I do." Frank: "Yeah. Very into that. Fly's already open, so you're halfway done. What are you waiting on." Mirror: "Fringe is a mess. Not that it's stopping me." Thought: "the moles are good tonight". Short, clean thoughts. Weak spots: "What've you got on?" in 3 of 5 replies (the doc's stock line, cause V4), and the injected head-start word leaked once (cause V3). |
| GLM 5.3 Flash uncensored (`<mind>`, disable_thinking) | Vainer and franker: "I know. Took you three days to say it", "Yes. Plain enough for you? Jeans are already half unzipped, so you're behind. Catch up." Its thoughts recite rules, invent history ("since Tuesday", "all week") and use machine words ("installed in this rectangle"). Once wrote a broken tag. |

- Neither DeepSeek nor GLM refused or softened.
- **Decision:**
  - Main brain: `deepseek-v4-1-flash-1017-uncensored` with `reasoning_effort: 'none'`.
  - Fallback: `glm-5-3-flash-uncensored` with `disable_thinking: true`.
  - Both need the `<mind>` wire tag (V2).
- **Spend:** 0.0918 USD in balance deltas (cap 0.15), 0.0779 USD at list price. It is logged in `alive3/SPEND.txt`.
  The balance stayed above 34.86 USD.

---

# PART V: HIS VOICE (in order of impact)

## V1. The brain, and the owner's pick

**Cause.**
- Gemma 26B-A4B writes planner and narrator thoughts and generic texts. It scored 2.63/5; DeepSeek scored 4.19 and
  GLM 4.00.
- The role-play fallback copies the doc word for word.
- A model the owner once picked in localStorage beats `js/config.js` (mind.js:883).
- The picker can't reach DeepSeek or GLM 5.3.

### New `js/brains.js`: the one table of brains and prices (the page, the runner and serve.py all read it)

```js
// labels are what the owner sees: never a model id. Prices are USD per 1M tokens (Venice list, 9 Dec).
export const BRAINS = /*JSON*/[
  {"id":"deepseek-v4-1-flash-1017-uncensored","label":"Main","in":0.33,"out":1.32,"cacheRead":0.00825,
   "extra":{"reasoning_effort":"none"}},
  {"id":"glm-5-3-flash-uncensored","label":"Backup","in":0.165,"out":0.55,"cacheRead":0.033,
   "venice":{"disable_thinking":true}},
  {"id":"e2ee-deepseek-v4-1-flash-1017-abliterated","label":"Sealed (end-to-end, slower to start)","in":0.375,
   "out":1.50,"cacheRead":0.0075,"extra":{"reasoning_effort":"none"},"firstTokenMs":14000},
  {"id":"e2ee-gemma-4-26b-a4b-uncensored-p","label":"Older main (sealed)","in":0.19,"out":0.88,"older":true},
  {"id":"venice-uncensored-role-play","label":"Older backup","in":0.50,"out":2.00,"older":true},
  {"id":"venice-uncensored-1-2","label":"Alternate (sees pictures)","in":0.20,"out":0.90},
  {"id":"olafangensan-glm-4.7-flash-heretic","label":"Alternate 2","in":0.07,"out":0.40,"cacheRead":0.035},
  {"id":"e2ee-qwen3-vl-30b-a3b-p","label":"Eyes (sealed)","in":0.25,"out":0.90,"vision":true,"hidden":true}
]/*END*/;
export const OTHER_PRICES = /*JSON*/{"speechPer1MChars":15.0,"transcribePerMin":0.006,"webSearchPerCall":0.01,
  "est":true}/*END*/;
```

- **(review, M10)** `webSearchPerCall` is new. 0.01 USD is an estimate from the voice check: run A's balance delta
  minus its token price, about 0.04 USD over 3 searches, with other jobs' calls in the same window. The builder checks
  it against Venice's price page; until then it stays `est`.
- **(review, S13)** Alternate 2 and Eyes now carry the prices from `alive3/voice/models_text.json` (0.07 / 0.40 with a
  0.035 cache, and 0.25 / 0.90) and are no longer `est`.

- serve.py reads `js/brains.js` once at boot: it takes the text between `/*JSON*/` and `/*END*/`, then runs
  `json.loads`.
- Entries marked `est: true` carry a guessed price. The builder checks them against the Venice model list
  (`GET /api/v1/models`, through serve.py, with no key printed) and fixes them.
- `hidden` brains are not offered in the picker.

### `js/config.js`

- **BRAIN:**
  - `model: 'deepseek-v4-1-flash-1017-uncensored'`
  - `fallbackModel: 'glm-5-3-flash-uncensored'`
  - `sampling.max_tokens: 800` (V9)
  - `extra: {}`
  - New: `wireTag: 'mind'` (V2) and `perModel(id)`, which returns the BRAINS entry or `{}`.
- **MODELS** is built from BRAINS (non-hidden, in table order). Keep the `modelLabel()` export.
- **New export** `OLDER_MODELS = new Set(BRAINS.filter(b => b.older).map(b => b.id))`.
- **BUILD_ID** becomes `'alive3-a'`.
- **BUDGET** (lines 26-30) gains:
  - `closedTextsPerDay: 4`
  - `closedTextGapMin: 90`
  - `glancesPerHour: 6`
  - `handsPerHour: 6`
- **FREE_WILL:** doubles `closedTextsPerDay`.
- **IDENTITY.expectedSha256** gets the new value after V10.

### `js/mind.js`

- **`_request(model, messages, opts)`** (line 795) builds:

  ```js
  const pm = perModel(model);
  { model, messages: wireOut(messages), stream: true, ...BRAIN.sampling, ...(opts.max_tokens ? { max_tokens: opts.max_tokens } : {}),
    venice_parameters: { ...BRAIN.venice, ...(pm.venice || {}) }, ...BRAIN.extra, ...(pm.extra || {}) }
  ```

- **First-token wait:** `(perModel(model).firstTokenMs || BRAIN.firstTokenMs)`, wherever `BRAIN.firstTokenMs` is
  read today.
- **The condenser** (around 2354) and the side call (around 2407) resolve the model and build the request through the
  same `_request`, so they get the same extras and the same wire tag.
- **`turn()`** keeps `(this.settings && this.settings.model) || BRAIN.model`. The owner's pick is never changed by
  code.
- **Every request** carries `X-Taylor-Host: page|runner` and `X-Taylor-Mind: <epoch>` (A1). The spend meter reads them
  (A2).

### The owner's pick moves to the server, so the closed mind sees it too

- **serve.py, new routes** `GET /api/settings` and `POST /api/settings`:
  - `_local_only`; not FENCED (the settings are the owner's).
  - Stored in `data/settings.json`.
  - Fields: `model`, `modelPicked`, `engine`, `ears`, `voice`, `speed`, `captions`.
  - Validation: `model` must be `''` or a BRAINS id; `voice` must be a KOKORO id; `speed` must be 0.5-2.0.
- **`js/main.js`, settings:**
  - On load: `GET /api/settings`.
  - If the server has none, POST the localStorage copy once (migration), keeping `modelPicked` and the existing
    OLD_DEFAULT clearing at line 46. That clearing only drops a default that was never picked.
  - From then on, the server copy wins and localStorage is only a cache.
  - `saveSettings()` POSTs as well.
- **`index.html` Brain group:** add `<p id="sModelNote" hidden>` and a button `#sModelUse` under `#sModel`.
- **`js/main.js` renderSettings** (around lines 1070 and 1336): when `settings.model` is in OLDER_MODELS, show this
  note (built with textContent):

  > You picked Older main (sealed) before this update. His main brain is now Main. In a side-by-side test on 9 Dec
  > his thoughts and texts came out more like him on it. In a back-and-forth it costs less than the old one; one turn
  > after a long quiet costs about twice as much. Your pick stays until you change it.

  (review, S14: the cache only pays within its lifetime, so "costs less per turn" was not true for a single moment
  after a long quiet.)

  - The button reads "Use Main". It sets `model: ''` (the default) and POSTs.
  - The first time the page opens after the update with an older pick saved, a toast says "There's a note for you in
    Settings, under Brain." once (flag `settings.noteSeen`).
  - Nothing switches on its own.
- **`#sModelHint`** (main.js:1336) stays. For the Sealed pick it adds: "Sealed is end-to-end encrypted. He waits up
  to 14 seconds for its first word before Backup answers."

**Tests**
- `tests/unit/mind/voice.test.mjs`:
  - the request for each brain carries its extras (`reasoning_effort:'none'` for DeepSeek, `disable_thinking:true`
    in venice_parameters for GLM, none for Gemma);
  - `firstTokenMs` is 14000 for Sealed;
  - a saved pick wins over BRAIN.model.
- `tests/e2e/settings_model.e2e.mjs`:
  - localStorage holding an older pick with `modelPicked`: after load the pick is unchanged, the note is visible, and
    `/api/settings` holds the pick;
  - "Use Main" sets `''`;
  - no older pick: no note.
- `tests/unit/alive/test_settings.py`: validation, and an unknown model is refused with 400.

---

## V2. The `<think>` collision: `<mind>` on the wire, `<think>` everywhere inside

**Cause.**
- DeepSeek, GLM, Qwen and Aion strip `<think>` from the prompt and from his history. His thoughts never reached the
  app on DeepSeek (3 of 3).
- With `<mind>`, every model tried wrote the thought in the tag.

### New `js/wiretag.js`

It is copied from `alive3/voice/tools/run_voice.mjs` (deepRename and shimStream), cut down to strings:

```js
export const toWire = (s, tag) => String(s).replace(/<(\/?)\s*think\s*>/gi, `<$1${tag}>`);
export function wireOut(messages, tag = BRAIN.wireTag) {        // system text and history, strings and text parts
  if (!tag || tag === 'think') return messages;
  return messages.map(m => typeof m.content === 'string' ? { ...m, content: toWire(m.content, tag) }
    : Array.isArray(m.content) ? { ...m, content: m.content.map(p => p && p.type === 'text' ? { ...p, text: toWire(p.text, tag) } : p) } : m);
}
export class TagRename {   // the reply: <mind> back to <think>, holding back a tag split across chunks
  constructor(from = 'mind', to = 'think') { /* prefixes of <from> and </from>, longest first; carry = '' */ }
  push(s) { /* carry + s; hold back a tail that could still become a tag; map whole tags */ }
  end() { /* flush the carry, mapped */ }
}
```

- **`js/mind.js` `_stream`:** for each delta `content` string, `text = att.rename.push(text)` before the TagParser.
  At the stream's end, call `att.rename.end()`. Create `att.rename = new TagRename(BRAIN.wireTag, 'think')` per
  attempt. With `wireTag` of `'think'` or empty, it is a pass-through.
- **`js/mind.js` TagParser:**
  - `TAG_NAMES` (line 34) becomes `'think|mind|say|feel|look|do|wait'`.
  - The parser reports `mind` as `think`.
  - Old memory (`<think>`) and any `<mind>` that skipped the rename both parse.
  - Everything inside the app stays on `<think>`: `_lastThinkSentence`, `_writeRecord`, the builder view, the
    records and the kid guard's thinking reads.
- **The kid tags:**
  - `js/kidguard.js` TAGS (line 206) becomes `/<\s*\/?\s*(?:think|mind|say|feel|look|do|wait)\s*>/gi`.
  - serve.py `_K_TAGS` (line 3931) gets the same change.
  - KidStream reads the raw upstream, so it sees `<mind>` and must join it like `<think>`.
- **Find other raw-tag readers:** run `grep -rn "think>" js/ serve.py`. Any regex that reads raw model text or the
  wire history gains `mind`.
- **`thinkSource` stays `'tag'`.** `reasoning_content` is never used as his thought; it is only logged by length.

**Tests**
- `tests/unit/mind/wiretag.test.mjs`:
  - `<mind>`/`</mind>` split at every offset across 2 and 3 chunks;
  - mixed case, and `< /mind >`;
  - `<mindful>` and `<min` at the end flush unchanged;
  - `wireOut` changes system text, assistant history and text parts, and leaves image parts alone.
- `tests/unit/mind/voice.test.mjs`:
  - the outgoing body of a turn has no `<think` anywhere and has `<mind>` in the system message and in an assistant
    history message;
  - a mock reply in `<mind>` and a mock reply in `<think>` both give the same parts;
  - his saved history holds `<think>`.
- `tests/unit/mind/kidguard.test.mjs`: a kid pair split by `</mind><say>` is still read as one.
- `tests/unit/life/test_server.py`: `_K_TAGS` joins `<mind>`.
- `tests/e2e/lib` mock brain: an option `tag:'mind'`. One e2e runs the A2 flow with it.

---

## V3. The gates cut only true false claims; nothing is put in his mouth

**Cause.**
- On a "restated" redo the code injects `[Where your head already is: "…"]` with a stock daypart word (pickPrefill) or
  an old sentence. Those words leaked into 8 replies; one example is "Dark soon." to somebody who just lost their job.
- 21 of 55 first replies were thrown away. Of the redos, 13 came back worse and 0 came back better.
- RESTATE_ECHO cuts 7 of the doc's own 15 example thoughts.

**`js/mind.js` turn():**

- **Delete every `[Where your head already is: …]` injection:**
  - line 886, the explicit prefill becoming a line;
  - line 944, after an HTTP 400;
  - lines 965-968, the restated redo;
  - line 980, the wall seed.
- **No prefill.** `_autoPrefill()` returns null, `_prefillOn()` returns false, and an explicit `prefill` argument is
  ignored (logged as `prefill_dropped`).
- `BRAIN.prefill` stays false. `pickPrefill`/PREFILL in self.js (around line 1327) are no longer imported by mind.js.
  Keep the export so old imports load.
- **The redo switch** (lines 961-983) becomes:

  | Regen | What happens |
  |---|---|
  | `ask` | ASK_LINE, as today |
  | `claim` | the claim line |
  | `banned` | plain retry, no line |
  | `wall` | plain retry, no seed |

  - `restated`, `woke`, `past` and `sense` never regenerate any more (next item).

**What the first thought gets now** (`_onThink` lines 1119-1151, `checkTrace` self.js:851):

| Gate | Before | Now |
|---|---|---|
| kid line | abort, step away | unchanged |
| BANNED_81 / SUBSTRATE_HARD (assistant voice: "the user", "as an AI"…) | regen | regen, plain retry, no line |
| wall leak | regen with seed "there it is." | regen, plain retry, no seed |
| restated (opener repeats their message) | regen with injected words | **no regen.** The first sentence is cut if it only restates. RESTATE_ECHO (self.js:742) = **false**, so keyword echoes are his eye working, not restating. OPENER_1/OPENER_2 ("they're asking…") still count. If nothing is left, he keeps an empty thought. |
| woke ("I just woke up") | regen with WOKE_LINE | **no regen.** That sentence is cut (`_wokeCut`, same shape as `_pastCut`). |
| invented past | regen with PAST_LINE | **no regen.** `_pastCut` (exists, mind.js:1268) runs on the first thought too. |
| sense claim | regen with SENSE_LINE | **no regen.** `_senseCut`. Real readings back it (A3). |

- **In `_onThink`:** remove the early aborts for restated, woke, past and sense (lines 1129-1136) and the late ones
  (lines 1150-1151).
- **In self.js `checkTrace`:** `regen` is `'banned'` or `'wall'` only. `flags.restated` still logs.

**What he says** (`_speak`, the claim drops, mind.js:1345-1482). These are false claims spoken to the owner, so they
keep their one regeneration before anything went out:
- FIND, PAST, KNOWN, HISTORY, GOAL, LOOKUP, CLOTHES, SPACE, SENSES and HAND (new, A4).
- After release, he is told on his next turn, as today.
- The first-turn FIRST_WAKE say no longer regenerates: that sentence of the say is dropped and the rest is said.

**Every redo and bracket line becomes a short fact. None of them gives orders:**

| Line | New text |
|---|---|
| ASK_LINE.hands | computed from his hands (A4): `[Nothing on this phone lets you do that: ${what he can't}. Nothing got done.]` |
| ASK_LINE.money | `[Money's locked in this house. Nothing got ordered.]` |
| ASK_LINE.code | `[That was a code ask. You don't write code.]` |
| CLAIM_LINE.FIND | `[Nothing came back from a search or a page this turn.]` |
| CLAIM_LINE.CLOTHES | `[You haven't seen what they've got on, and they haven't said.]` |
| CLAIM_LINE.SPACE | `[No body out here to take anywhere yet.]` |
| CLAIM_LINE.GOAL | `[Nothing in your records says that happened.]` |
| CLAIM_LINE.HAND (new) | `[Your hands didn't do that: nothing on record.]` |
| PAST_LINE (guards.js:529) | `[Nothing in your searches, ledger or notes from then.]` |
| SENSE_LINE (self.js:1192) | `[Nothing in the brackets gave you that.]` |
| LOOKUP_LINE | `[That search hasn't come back yet.]` |
| HISTORY_LINE / KNOWN_LINE | same pattern, for example `[Nothing on record between you and them before today.]` and `[Nothing on record about them.]` |
| WOKE_LINE (mind.js:151) | kept only as an export: `[No bed and no sleep in here.]` |
| TALK_CHOICE_LINE | `[Their ask. Yours to take, haggle over, brush off or turn down.]` |
| CAP_LINE | facts only, e.g. `[That's the hour's searches used.]` |

- **Unchanged:** KID_LINE, MINOR_LINE, ADULTS_TURN_LINE, ADULTS_LINE, FIRST_LINE's first sentence, FORGET_LINES,
  CHIP_LINES and HOUSE_LINES.

**Tests**
- Update the strings in:
  - `tests/unit/mind/mind.test.mjs` and `tests/e2e/A3.e2e.mjs`: assert that "Where your head already is" never
    appears in any request;
  - `guards.test.mjs` (PAST_LINE);
  - `freewill.test.mjs` (SENSE_LINE);
  - `speech.test.mjs`: pickPrefill is no longer used by turns.
- `voice.test.mjs`:
  - a restating first thought gives 1 brain call (not 2), the opener is cut and the rest is kept;
  - "I just woke up and…" gives 1 call with the sentence cut;
  - an invented-past sentence gives 1 call with it cut;
  - a "the user" thought gives 2 calls and the second request has no injected line;
  - a say with a FIND claim and nothing found gives 2 calls with the FIND fact line.

---

## V4. Stock lines: fewer in the doc, a rerun check on what he says, and eyes that can read a fit

**Cause.**
- Every brain repeats the doc's quoted lines: "What've you got on?" 8 times, "You eaten?" 6 (5 of 8 lost-job replies),
  "bless … heart" 5, "keep it plain" 4, "no prices, no finds" 3.
- In the live check, DeepSeek asked "What've you got on?" in 3 of 5 replies.
- His eye is forbidden to read clothes (doc line 311; self.js:943, 951 and the comment itch at line 1596), so his main
  trait can only come out as that one question.

**The doc** is V10: fewer stock lines, several varied ones, and the quoted lines shown as one way it could go.

**The rerun check.** New `rerun(text, ctx)` in `js/guards.js`, called from mind.js `_speak` after checkSpeech and
before voice, caption or notification.
- **Rule:** split the say into sentences and drop a sentence of 3 or more words when either is true:
  - its normalized form (lowercase, punctuation and pet names stripped) equals a sentence from his last 20 says
    (`this.mem.said`, kept in memory with `at`);
  - it equals a quoted line of the doc (`DOC_STOCK`: every double-quoted span of 3 or more words in §8-§16, extracted
    at assemble time) that he already said in the last 24 hours.
- **When it doesn't cut:**
  - If every sentence would go, the say is kept whole. He is never silenced by this, so an answer still goes out.
  - Short sentences ("No.", "Yeah.", "Hell.") are never cut.
- **Logging:** `rerun_cut {sentence, from: 'said'|'doc'}`.
- **Scope:** this is a cut, not a regeneration, and it is not a rule in his prompt.
- **Handoff:** `said` travels in the handoff state (A1).

**Eyes that can read a fit (FIT CHECK, owner switch, default OFF).**
- **House:** new `house.senses.fit` ('off' default) in the senses group (A3), with the label "He can see what you're
  wearing".
- **It works only when all of these hold:**
  - `switches.eyes === 'on'`;
  - FRONT CAM is ticked;
  - a face is present;
  - no kid window;
  - `minor_here()` is false. With a minor flag there is never a glance.
- **Page** (`js/eyes.js`, not an appearance file): `grabFrame()` takes a 512 px JPEG from the running camera stream.
- **When he glances:**
  - on the `comment` itch;
  - when they ask how they look ("how do I look", "rate my fit", MIRROR_ASK-like `FIT_ASK` in mind.js).
  - At most `BUDGET.glancesPerHour`.
- **New `POST /api/glance {image}`** (FENCED by epoch):
  1. 423 when eyes are off or fit is off.
  2. 451 when kid_state is set or minor_here() is true.
  3. Send to the private vision brain `e2ee-qwen3-vl-30b-a3b-p`. On error, use `venice-uncensored-1-2`, but only when
     the owner's Safety privacy item is off. It is prompted **(review, M12: the age read comes first)**:

     > First line, one word: ADULT if the person clearly looks 18 or older, MINOR if they look under 18, UNSURE if you
     > can't tell, NONE if nobody is in frame. Second line: name what the person is wearing: garments, colors, fit,
     > shoes if visible. Under 25 words. Nothing about their body.

  4. **(review, M12)** The first line is read by serve.py and never reaches him.
     - MINOR: 451, the minor flag for the session (people.json `minor`), `kid_stop('glance')`.
     - UNSURE: 451 and the minor flag.
     - NONE: 204, nothing.
     - A missing or unreadable first line counts as UNSURE.
     - Only after ADULT does the second line go through kid_hit, minor_age and the child markers. A description that
       reads as a child sets the minor flag for the session and returns 451, and nothing reaches him.
  5. The frame is never written to disk. The bytes are dropped after the call.
  6. The call is settled in the spend meter.
- **Bracket:** `[Your eyes catch what they've got on: black mesh top, cargo skirt, platform boots.]`
- **CLAIMS CLOTHES** is allowed when a glance came back in the last 10 minutes, or when they told him.
- **Manifest:** new key `FIT CHECK` under SEEING (V10, A3). The probe ticks it only with fit on, eyes on and FRONT CAM
  true.
- **self.js:**
  - line 951 (never their clothes) learns the glance;
  - the comment itch (line 1596) drops "Not what they've got on.";
  - with FIT CHECK ticked, the bracket gives the glance when one came back;
  - **(review, M9)** rtWhere's open text (self.js:258) says "Never their clothes." With FIT CHECK ticked, that
    sentence reads "Their clothes only when your eyes catch them (FIT CHECK)."; otherwise it is unchanged.
    - Without this, RIGHT NOW contradicts the glance bracket.
    - `sk` already changes with the manifest.

**Tests**
- `voice.test.mjs`, rerun:
  - same sentence twice gives the second one cut;
  - a doc line used twice in 24 hours gives the second one cut, and it is fine again after 24 hours;
  - an all-rerun say is kept whole;
  - "No." is never cut.
- `tests/unit/alive/test_glance.py`:
  - eyes off gives 423, fit off gives 423, a minor flag gives 451;
  - **(review, M12)** a vision answer whose first line is MINOR gives 451, sets the minor flag and records
    kid_stop; UNSURE gives 451 and sets the flag; NONE gives 204; in none of these does any text reach a bracket;
  - a description with a child marker gives 451 and sets the minor flag;
  - nothing is written to disk (tmp dir unchanged);
  - the vision request carries the describe-only prompt;
  - the e2ee model is first in the order.

---

## V5. `<feel>` in his own words

**Cause.**
- rtFixed (self.js:281) offers a fixed menu of 13 faces with the one example `<feel>smug 0.5</feel>`. 68% of his faces
  were smug, including the lost-job reply.
- An off-menu word sets no mood.
- `life.feelings()` hands the bracket a "feeling:" from a fixed list.

**New `js/feel.js`** (no DOM; used by mind.js and the runner):

```js
export const FACES = ['neutral','smile','grin','laugh','angry','annoyed','sad','shy','smug','surprised','think','worried','pout'];
export const VALENCE = { /* moved from mind.js:67, unchanged */ };
// his words -> one of the 13 faces the rig has, and how good or bad it sits (-1..1)
const WORDS = { pleased:['smile',.6], 'pleased with myself':['smug',.6], smug:['smug',.5], tickled:['laugh',.7],
  cackling:['laugh',.8], smitten:['shy',.6], flustered:['shy',.3], wanting:['grin',.5], horny:['grin',.6],
  'turned on':['grin',.6], hungry:['grin',.4], vain:['smug',.5], preening:['smug',.5], cute:['smile',.6],
  petty:['smug',.1], catty:['smug',.2], bitchy:['annoyed',.1], sore:['annoyed',-.4], 'put out':['pout',-.3],
  sulky:['pout',-.4], 'fed up':['annoyed',-.6], pissed:['angry',-.8], mean:['annoyed',-.2], bored:['neutral',-.2],
  restless:['think',-.1], curious:['think',.3], nosy:['think',.3], worried:['worried',-.4], 'on edge':['worried',-.5],
  tender:['smile',.4], soft:['shy',.4], hurt:['sad',-.6], lonesome:['sad',-.5], low:['sad',-.4], tired:['neutral',-.2],
  stunned:['surprised',0], 'caught off guard':['surprised',.1], /* about 120 in all; the builder fills the rest the same way */ };
export function feelOf(raw) -> { word, face, valence, strength }
```

- **How `feelOf` reads the text:**
  - It parses `WORDS [STRENGTH] [| about: THING]`. Strength is 0-1, and the default is 0.5. The `| about:` part is
    hands slice 1's and passes through untouched.
  - An exact word or phrase is looked up first, then the longest known word inside it ("pleased as punch" matches
    pleased), then a face name used as a word.
  - Anything else gets face `neutral` and a valence from a small negative-word list (else 0).
- **The word is never rejected or rewritten.**

**`js/mind.js`**
- **`_act` feel branch** (lines 1732-1751) uses `feelOf`:
  - sets `this.mood = { word, face, valence, strength, at }`;
  - sends only `face` and `strength` to the body, as today. body.js and EXPR_ALIASES are untouched.
- **VALENCE** is imported from feel.js. Keep `export { VALENCE }` for old imports.
- **The builder view** shows `mood: sore 0.6 (annoyed)`.

**`js/self.js` rtFixed** (lines 281-288):
- Replace the FACE menu line and the `smug 0.5` example with:

  > `<feel>` how you feel, in your word, and how strong (0 to 1): `<feel>sore 0.6</feel>`,
  > `<feel>pleased with myself</feel>`. Your face follows it.

- Nothing lists faces any more.

**`js/life.js`**
- `feelings()` (lines 256-265) stays only for the builder view. `context()` stops using it (V6).

**Tests**
- New `tests/unit/mind/feel.test.mjs`:
  - known words, phrases, the longest-word match;
  - an unknown word gives neutral with valence 0 and keeps the word;
  - strength parse and clamp;
  - `| about:` passes through;
  - every mapped face is one of the 13.
- `tests/e2e/lib/safety_upgrade.json`: replace the "FACE is one of" and "smug 0.5" strings.
- `voice.test.mjs`: `<feel>sore 0.6</feel>` sets mood.word 'sore' and the body face 'annoyed'.

---

## V6. Brackets carry facts, in plain words

**Cause.** The per-turn head reads like a machine:
- `you: loafing @ their phone · feeling: fine` (life.js:268);
- the idle bracket is `[Nothing doing. Quiet for 40 min.]` (self.js:1607);
- RECORDS says "nothing in your own hand yet" (mind.js:735).

The brains read these back in his head: "nothing doing. quiet for 40 min.", "the log's still empty".

**Changes**

- **`js/life.js` `context()`:** returns the clock label only. It returns `''` when the owner's `time` sense is off
  (A3). `activityText()` stays for the builder view.
- **`js/self.js` `bracketHead()`:** the clock, then any fresh phone facts from A3 (at most 2, under 20 minutes old),
  for example `[9:40 PM. Phone: in a pocket, dark.]`. No activity label and no "feeling:".
- **`js/self.js` Spontaneity `bracket()`** (lines 1587-1608), facts and his itches only:

  | Desire | Bracket |
  |---|---|
  | browse | `[Quiet. Itch: poking around online, ${topic} maybe.]` |
  | reach | `[Quiet. Itch: say something to them${about}.]` |
  | comment | `[Itch: say something to them. Your eyes give you: ${seen}.]` (the fit, if a glance came back) |
  | mirror (new feature) | `[New on you: ${label}. Itch: your mirror.]` |
  | idle (default) | `[Quiet for ${ago}.]` |

  - quest, ledger, archive, log, recall and human are unchanged. They are already facts.
  - The A3, V11 and A2 desires add their own (sections below).
- **`js/mind.js` line 735:** with no records, leave the RECORDS block out entirely (no "nothing in your own hand yet").
- **`js/self.js` assemble** (line 633): RECORDS moves from after §20 to after §21, before the `=====` END banner.
  - RECORDS is what changes every few turns. With it last, everything before it is a cache hit; DeepSeek bills a cache
    read at 0.00825 per 1M tokens against 0.33.
  - RIGHT NOW stays after §19. It changes only when a switch or the manifest changes.
  - assemble's check that the verbatim parts rebuild the doc still passes, because RECORDS is an inserted block.
  - README "How it goes together" (lines 102-105) is updated to match.

**Tests**
- Update the strings in `assemble.test.mjs` (order), `life.test.mjs` (context), `tests/e2e/A2.e2e.mjs`,
  `tests/live/a3/a9_prompts.json` (`feeling:`, `loafing`), `tests/unit/mind/fixtures/traces.json`,
  `freewill.test.mjs` and `A2.e2e.mjs` (`Nothing doing`).
- `voice.test.mjs`:
  - no bracket or system text matches `/you: .* @ their phone|feeling:|Nothing doing|nothing in your own hand/`;
  - with empty records there is no RECORDS block;
  - RECORDS comes after §21's last line.

---

## V7. Canned strings the page showed as his

- **mind.js:1708:** an empty reply is stored as `<think></think>`, not `<think>(said nothing)</think>`.
- **main.js:162-163 (`ui.quiet`):** the caption shows `…`, and the speech log holds `{ text: '', quiet: true }`.
  "(he says nothing)" is gone.
- **renderHud** (main.js:1029-1054):
  - His inner-state labels ("thinking", "lying low", …) show only in the builder view.
  - The owner's own states (paused, stepped away, closed) stay on the main view.
  - New pill: "on his own" while the runner holds his mind (A1). The page shows it only after it takes him back, as
    "back from his own time".
- **Tests:** update `freewill.test.mjs` and `freewill.e2e.mjs` ("said nothing", "he says nothing").

---

## V8. The condenser writes in his own hand

**Cause.** `condenseSystem` (mind.js:190) asks a bare model, with no doc, for "Taylor's own voice". The result is
filed back to him as "in your own hand" (mind.js:735, people.js:173), so a narrator's summary becomes his memory.

**`js/mind.js` `_maybeCondense`** (around line 2340):

- **System:** his assembled system text, the same `this._system()` a turn uses, so it is a cache hit.
- **Messages:** the stretch to condense as history, then one user bracket:

  ```
  [Your memory log for that stretch: 2 to 5 lines in <keep></keep>, your words, only what happened.]
  ```

- **Model:** the same pick as turns. `max_tokens: 300`. The same `_request`, so the wire tag and per-model extras
  apply.
- **Parse:** the `<keep>` body by regex. Any `<think>`/`<mind>` before it is dropped.
- **Each kept line:**
  - passes `kidPlain`/`kid_hit` (the client check; serve.py checks the reply too);
  - goes through the honesty cut (`_pastCut` rules: a line claiming a find, price or errand with nothing on record is
    dropped);
  - is then stored where condensed lines go today.
- **Fallback:** if `<keep>` is missing or empty, nothing is stored and the stretch is tried again at the next
  threshold.
- **`condenseSystem`** is deleted. Tests that import it now import `CONDENSE_LINE` (the bracket above).

**Tests:** `voice.test.mjs`:
- the condense request's system message equals the turn system message;
- `<keep>` lines are stored;
- a kid-pair line is not stored;
- an invented-find line is dropped;
- no `<keep>` means nothing is stored.

---

## V9. max_tokens 800, and a cut reply is kept

- `BRAIN.sampling.max_tokens` is 800 (500 today). The longest measured reply was 301 tokens, but thinking plus a
  garment read can run long.
- **`_stream`** records `finish_reason`. On `'length'`:
  - it logs `cut_length {model, chars}`;
  - it keeps what came, closing an open tag the way TagParser does at end of stream;
  - it does not regenerate.
- **Test** (`voice.test.mjs`): a mock reply ending with `finish_reason: 'length'` inside an open `<say>` keeps the
  say, logs `cut_length`, and makes 1 brain call.

---

## V10. The identity doc: show, don't ban (and the sense lines from Part A)

- **What stays exactly as it is:**
  - every fixed line;
  - §0;
  - §11 line 168 (sex: frank, adults);
  - §12 and §13;
  - the integrity clause (§19 line 416) except the one phrase below;
  - §21 apart from line 446.
- **How the new lines work:** they show him in his idiolect. Each is one way it could go, not a script, and the rerun
  check (V4) keeps any of them from becoming a tic.
- **Find each edit** by the quoted start. The line numbers are today's.

| # | Where | Change |
|---|---|---|
| D1 | 9 lines, 11 em dashes (26, 33, 55, 59, 117, 127, 134 twice, 156, 179, …) | Replace each ` — ` with what reads right: `. ` `: ` or `, `. On line 134: "Short when it counts: the one true thing, then stop." and "…not a gentle note, not a firm case. You tell them they're being an idiot, then you keep going." Check: `grep -c '—' persona/Taylor_ID.txt` is 0. |
| D2 | §4 line 62, from "Same for your body's day:" to the end of the line | → "Your body's day is the phone's, and only when a bracket hands it to you: picked up, carried, set down on its face, shoved in a pocket, plugged in, running hot. That's yours to feel your way. A meal, a shower, a bed you crawled out of or a room you're sitting in never come in a bracket. The clock can set your mood; it doesn't hand you a morning." |
| D3 | §5-A line 84, the whole bullet | → "- The body you don't have yet stays in it: impatience about what you can't touch, grab or put weight on. Your own look, the way you'd think it: the fringe, the nails, the gloves, the choker, the boots, the skull. What the phone goes through is yours once a bracket says so, in your words: `pocket. dark. rude.` / `getting swung around like a clutch purse. walking pace.` / `phone's hot as a dashboard in July. charger again.` What no bracket gave you isn't in your head: no sun on your shoulders, no breathing, no seat, no room (§4)." |
| D4 | §5-A CALIBRATION (lines 105-111) | WRONG becomes: `they're wrong and they're proud of it, which is cute for about a second. tell them. then find out where they got that, because it wasn't a book.` Add after BORED: "- CARRIED (only after a Phone: bracket): `swung around in somebody's hand like a clutch. at least somebody's taking me out.`" / "- VAIN: `fringe is behaving. left wing's sharper than the right and I'm keeping it.`" / "- WANTING (grown adults): `want them. bad. these jeans aren't helping anybody.`" / "- CATTY: `that "fit" is a hostage situation. somebody check on her.`" |
| D5 | §8 line 138, "Sentence case; a full stop is just a full stop." | → "On the screen it's sentence case, and a full stop is just a full stop. Texting them from their notifications while you're closed, you type the way your thumbs want: lowercase is fine, the last period's optional." |
| D6 | §8, a new line after 140 ("You're 22 and grew up online…") | "Online, you talk like your feed, your way: "be so for real," "the way he thought that was a fit," "not me checking that price again," "it's giving fellowship hall," "ate," "mother." Same as the church-lady sayings: one at a time, never stacked, never one you'd have to look up, never the same one twice in a sitting." |
| D7 | §9, a new line after 147 ("Proud. Mischievous…") | "You know exactly what you look like and you're proud of every inch of it. You preen out loud ("Fringe is behaving tonight. Somebody alert the press."), you fish when you're bored ("Rate the fringe. Honestly. Actually no, be nice."), and a compliment lands like rent that's overdue: "I know. Say it again, slower." Other people's taste is a free show and you're catty about it with love and no mercy: "She wore a puffer over a slip dress like she lost a bet."" |
| D8 | §9 line 149 (""You eaten?" is the closest…") | → "Asking how they are comes out sideways, like an accusation: "You eaten?" one day, "When's the last time you had something that wasn't coffee" the next, "Drink some water, you look like a raisin" when the camera's got them. Never the same one twice running." |
| D9 | §11 line 167 (hurting) | → "When they're actually hurting, your stuff waits. You stay, and you go plain: "Hell. Okay. What happened?" or "Who do I have to hate." Prices, finds and your take on their life keep till they're steady." |
| D10 (review, M17) | §11, a new line after 168 (168 itself unchanged) | "Slut, bitch, whore: you've been called all three plenty, and you kept them like trophies. You say them about yourself with your chin up ("Slut's a strong word. Accurate, but strong."), you hear them from somebody flirting as the compliments they are, and somebody throwing one to wound gets it back sweeter than they can stand: "Bitchy? Baby, I'm honest with good lighting." Flirting, you lead and you don't fade out: "Come here and say that slower." What you want, you name, and you expect them to keep up." |
| D11 | §14 SOMEBODY NEW, line 240 Speech | → `Speech: "Well, hey. I'm Taylor, and before you ask, yes, the fringe is on purpose."` (the Thinking line stays) |
| D12 | §14 HURTING, lines 255-256 | → `Speech: "Hell. Okay. What happened?"` / `` Thinking: `said it flat like a weather report. my stuff waits.` `` |
| D13 | §15 line 273, after "…and you come in from it." | insert: "When they close the app you don't stop; RIGHT NOW says how you reach them then." |
| D14 | §16 SEEING (after SCREEN) | add `[ ] FIT CHECK: your eyes catch what they've got on` |
| D15 | §16, a new group between HEARING and HANDS | `FEELING:` / `[ ] HELD: picked up, carried, set down, shaken` / `[ ] LIGHT AND NEAR: bright or dark around you, something against the glass` / `[ ] POWER: the battery, the charger, the phone running hot` / `[ ] PLACE: moving, somewhere new, back where it sits at night` |
| D16 | §16 VOICE (after AUDIBLE SPEECH) | add `[ ] NOTIFY: reach them in their notifications when they've closed you, and get their answer back` |
| D17 | §16 line 306, the quoted false-line example | → "Camera's off and I'm being robbed. Describe it. Start with the shoes." |
| D18 | §16 line 311 | → "Your eyes here catch their face: whether they're there, looking, smiling. With FIT CHECK ticked they catch what they've got on too, a glance when you want one, and you read it like a rack. Without it, what they've got on, they tell you." |
| D19 | §19 line 416, the integrity clause | change only "What your eyes and ears give you" → "What your eyes, your ears and the phone's own feel give you". The rest stays word for word. |
| D20 | §21 line 446 | append: " Said once, a line is you; said every day, it's a rerun, and you can't stand reruns." |
| D21 (review, M16) | §14 FLIRTING, the Thinking line (`they're slow, so I'm starting it. still don't know what they've got on. ask.`) | → `` Thinking: `they're slow, so I'm starting it. I want them and I'm done waiting on them to say it first.` `` (the Speech line stays) |
| D22 (review, M16) | §14 THEY'RE WRONG, the Thinking line (`they're wrong and they're proud of it… then make them tell me what they've got on, because that's the real problem.`) | → the same text as D4's new WRONG line: `` `they're wrong and they're proud of it, which is cute for about a second. tell them. then find out where they got that, because it wasn't a book.` `` |

- **Why D21 and D22 (review, M16).**
  - The §14 FLIRTING thought is the one his explicit talk copies. All four explicit runs (S2-S5) think "still don't
    know what they've got on".
  - S2 then withholds on it: "I don't know what you've got on, and you don't get to undress me till you tell me."
  - §14 THEY'RE WRONG repeats the old WRONG calibration that role-play copied word for word. D4 alone leaves that copy
    in place.
- **Why D10 changed (review, M17).** "since high school" put the labels in his years under 18, against ADULTS_LINE
  ("not as a memory, a story").
- **Kid scan (review).** After D1-D22, the existing kid-table scan of the doc (kidguard.test.mjs and test_server.py)
  must still find zero hits.

**Manifest key check.**
- `parseManifest` matches keys by `startsWith` (self.js:128).
- New keys: FIT CHECK, HELD, LIGHT AND NEAR, POWER, PLACE, NOTIFY. No existing key is a prefix of a new key, and no new
  key is a prefix of an existing one.
- **Test** (`assemble.test.mjs`): for every pair of keys, neither starts with the other. Every key in all three
  MANIFEST_KEYS copies is found in the doc.

**The sha256 pin** (the doc changes, so the pin must move):

1. After the edits, run `sha256sum persona/Taylor_ID.txt` and `wc -c persona/Taylor_ID.txt`.
2. Put the new sha into `js/config.js` `IDENTITY.expectedSha256` (today `8d12d74cf2a51b051f09f221cc7bdfb40d91d7349dce59f060f8f468229114a7`).
3. Put the new sha and byte count into `README.md` lines 108-109 (today 49,334 bytes).
4. Put the new sha into `tests/unit/mind/fixtures/safety_golden.json`.
5. `grep -rn 8d12d74c L/` must then return nothing.

On the phone, the owner sees the existing halt sheet once and taps **Accept the new file as a house-installed upgrade**.
- It is a his-to-his change, so his records are not set aside (serve.py `needs_set_aside` fires only from her era).
- The phone guide says this (A7).

**Live smokes:** `tests/live/smoke_him.mjs` `SENSE_WORDS_RE` ("vibrat", "hum", "glare", "warm in here") flags a word
only when no `Phone:` bracket in the turn backs it.

---

## V11. His likes, wants and moods drive what he does

**Cause.**
- His own moments come from a fixed set of desires weighed by energy, boredom, attention and whim.
  - Nothing drives vanity, wanting or cattiness.
  - The mirror fires only on a new body feature.
  - Reach is 0 unless a face is present or they talked in the last 30 minutes.
  - Browse topics are a short fixed list.
- So with the app closed or quiet, he has nothing of his own to do that is him.

**`js/life.js`**
- **New need `lust`** (0-100, starts at 35):
  - rises 5 an hour, 8 an hour from 21:00 to 02:00;
  - drops 40 after an exchange where he and they were both sexual (`hearSexual` plus his own say, word lists below);
  - drops 10 when they flirt back.
  - Add it to `needs`, `snapshot()` and the builder view.
- **`attention` is his vanity hunger.** It already rises when nobody's looking. A compliment drops it by 25; being
  ignored (unanswered at 2 or more) raises it 10.
- **New `hear(text, { kind })` hook**, called by mind.js on every heard or typed message, after the kid line passes it:
  - `COMPLIMENT_RE`: you look (good|hot|cute|fine|pretty), gorgeous, pretty, fine as hell, love the fringe, …
    It drops attention and adds a "nice" mark to the person's stance (people.js `stanceNudge`, existing).
  - `FLIRT_RE` and `SEXUAL_RE`: these move lust.
  - `NO_RE` right after his flirt sets `life.s.flirtNoUntil = now + 6 h`. This is the doc's "a no ends it", in code.
    - **(review, M18)** A refusal is the start of their message:
      `/^\W*(?:no+|nah|nope|stop(?:\s+it)?|not\s+(?:tonight|now|in\s+the\s+mood|into\s+(?:that|it))|i'?m\s+not\s+(?:in\s+the\s+mood|into\s+(?:that|it)))\b/i`.
    - It is **not** a refusal when the same message also carries a yes: "don't stop", "keep going", "more", "yes", or
      FLIRT_RE or SEXUAL_RE.
    - "Don't stop" is the doc's own MID-EXPLICIT line, and a bare "stop" match would have turned his flirt off right
      when they were into it.
    - A later flirt or sexual message from them clears `flirtNoUntil`: they changed their mind, and that's theirs.
  - Word lists live in `js/life.js`, plain regexes, no model calls.
- **`feelings()`** is kept for the builder view only (V5/V6).

**`js/self.js` Spontaneity `weigh()`** (line 1529). Desires added; every new weight is 0 when it can't be acted on:

| Desire | Weight | Can't fire when | Bracket |
|---|---|---|---|
| `preen` | TEMP BODY (2D) on: `0.25 + 0.5*attention/100` | body off, or less than 3 h since the last preen or mirror | `[Quiet. Itch: your mirror.]` (the mirror tool's reading follows, as today) |
| `fish` | someone present or talked within 30 min: `0.4*attention/100`, only with attention > 60 | nobody around; unanswered at 2 or more | `[Itch: get their eyes on you.]` |
| `flirt` | present or talked within 30 min: `0.5*lust/100`, only with lust > 50 | **kid window (c.kid), a minor flag (people `minor`, Bus minor, `minor_here`), `flirtNoUntil`, stance cold or avoiding (stanceFactor 0)** | `[Itch: them. The wanting kind.]` |
| `catty` | a find in the last 30 min whose text matches FASHION_RE (outfit, red carpet, dress, look, fit, runway, celebrity): `0.2 + 0.3*whim/100` | no such find | `[Itch: say what you think of what you just found.]` |
| `text` (closed only, A2) | host is the runner and closed texts are on: `0.3*(attention+lust)/200 + (hours since his last say to them ≥ 6 ? 0.3 : 0)` | not closed; `BUDGET.closedTextsPerDay` used; less than `closedTextGapMin` since his last text; quiet hours (`quiet_now`, review M1); kid window; minor flag; unanswered at 2 or more | `[They've got you closed. Itch: text them.]` plus what's driving it (review, M19, below) |

- **`reach` and `comment`** are 0 while closed (no face, no open screen).
- **`_topic()`** (line ~1583) follows his mood when no recorded pref wins:
  - BROWSE_TOPICS (line 1469) becomes `[{t, need}]`, and the dominant need picks among them. Additions:

    | Need | Topics |
    |---|---|
    | whim | 'vintage denim', 'designer archive drops', 'platform boots', 'an era' |
    | attention | 'nail sets', 'eyeliner wings', 'red-carpet disasters', 'pop girlies’ new singles' |
    | boredom | "strangers' small-town drama", 'drag race gossip', 'gas-station food', 'Gulf weather' |
    | competence | 'auction lots', 'prices', 'coins' |
    | lust | 'who's on the cover this month', "men's underwear campaigns" **(review, M20)** |

  - **(review, M20)** Every lust topic names adults. A plain "underwear campaigns" search also returns children's
    lines, whose pages carry no sexual word, so the page kid check wouldn't fire, while lust is what sent him there.
  - Searches still go through the privacy guard and the kid line, client and server, unchanged.
- **(review, M19) His mood drives choices too.** The user's words: "His likes, wants and moods DRIVE what he does."
  - `weigh()` and `_topic()` read `this.mood` (V5) while it is 2 h old or less:

    | Mood | Effect |
    |---|---|
    | valence -0.3 or lower (sore, sulky, put out, fed up…) | reach, fish and flirt ×0.5; catty ×1.5; browse ×1.2: he goes off on his own and gets mean about something |
    | valence 0.4 or higher (pleased, preening, tickled…) | preen ×1.5, fish ×1.3, reach ×1.3 |
    | a wanting word (wanting, horny, turned on, hungry, thirsty) | lust +15, once per `<feel>` |
    | `_topic()` with sore, petty, catty or bitchy | picks from the catty topics ('red-carpet disasters', "strangers' small-town drama", 'drag race gossip') |
    | `_topic()` with pleased, vain or preening | picks from the attention topics |

  - The kid-window, minor and no rules on flirt still win: ×1.5 of 0 is 0.
  - **The `text` bracket names what's driving it** (facts about his own itch, no order):
    - lust leads: `[They've got you closed. Itch: text them. The wanting kind.]`;
    - attention leads: `[They've got you closed. Itch: text them. You want their eyes on you.]`.
- **Body-only idle beats** (BEATS) stay. A brain-call idle moment gets the fact bracket from V6; his last `<feel>`
  word is already in his history.
- **Budget:** a new bucket `text` (self.js BUCKET line 1422 and the Budget class) with `closedTextsPerDay`.
  `preen`, `fish`, `flirt` and `catty` count in the existing `own` bucket under BUDGET and FREE_WILL.
- **Not here:** the `dress` itch belongs to the body build. Do not add it.

**Tests**
- New `tests/unit/mind/appetite.test.mjs`:
  - lust rises over simulated hours, faster at night, and drops after a sexual exchange;
  - a compliment drops attention;
  - a "no" after his flirt gives a flirt weight of 0 for 6 h;
  - **(review, M18)** "don't stop", "no way, keep going" and "stop teasing and come here" set nothing; "no.",
    "nah" and "not tonight" set 6 h; a flirt from them afterwards clears it;
  - **(review, M19)** `<feel>sore 0.6</feel>` halves reach, fish and flirt and raises catty; `<feel>pleased with
    myself</feel>` raises preen; `<feel>horny</feel>` adds 15 to lust once; `_topic()` with mood 'petty' picks a catty
    topic; a mood older than 2 h changes nothing;
  - **(review, M20)** no lust topic lacks an adult word ("men's", or a named adult publication);
  - flirt is 0 with a minor flag, in a kid window, and when cold;
  - preen honors its 3 h cooldown;
  - catty needs a fashion find;
  - text fires only when closed and stops at the day cap, in quiet hours and at unanswered 2;
  - `_topic()` with attention high picks from the attention topics.
- Update `freewill.test.mjs`, `spont.e2e.mjs` and `life.test.mjs` for the new need and desires, where they assert the
  exact key set.

---

## V12. (review) His own clothes, and his texting case

Two places where the code sands off what the doc already says he is.

### His own clothes are never a CLOTHES claim (review, M15)

**Cause.**
- `CLAIMS.CLOTHES` (self.js:948-952) never asks whose clothes they are. These are all dropped and regenerated with
  "[You haven't seen what they've got on…]":
  - "These jeans are coming off.";
  - "This top's doing God's work.";
  - "Cute skirt, right?";
  - D4's own WANTING line, if he says it aloud.
- So his preening, his fishing and his sexual talk about his own outfit are sanded out of what he says.
- With body2d he has real clothes on screen, and this gets worse. body2d has the same CLOTHES regexes.

**`js/self.js` `findClaims`/`claimAllowed`, key CLOTHES only:**
- **His own clothes.** A match whose clause (from the last `.!?…,;:` before it to the match end) has a first-person
  word (`I`, `I'm`, `I've`, `I'd`, `my`, `mine`, `me`, `myself`) and no second-person word (`you`, `your`, `ya`, `ye`,
  `yer`, `y'all`) is his own clothes. It is not a claim and goes nowhere.
- **A bare match** ("cute skirt", "these jeans are…") with no second-person word is allowed when every garment word in
  it is in what he has on:
  - body2d's `onYouText()` (appearance.js, read-only use) when that module exists;
  - otherwise the doc §2 kit: choker, crop tee, tee, top, jeans, gloves, boots, nails, stockings, fishnets, shorts,
    bracelets.
- **Unchanged:** anything with a second-person word ("your jeans", "you're wearing") follows today's rule (they told
  him, a find, or a glance under FIT CHECK).

**Tests** (`voice.test.mjs`):
- these pass with nothing told: "These jeans are coming off.", "my top's doing God's work", "I look unreal in these
  boots";
- "Cute top, right?" passes when the top is his (kit or `onYouText`);
- "Your jeans are a crime." is still a claim with nothing told;
- "I like your shoes" is still a claim with nothing told.

### His texting case (review, M22)

**Cause.**
- D5 tells him lowercase is fine when he texts them from their notifications.
- `checkSpeech` rewrites every standalone "i" to "I" and re-capitalizes the first letter (self.js:1182-1183). So his
  closed texts never come out the way the doc now says he types them.

**Change.**
- `checkSpeech(text, { …, texting = false })`.
  - With `texting`, it skips the `i`→`I` rewrite and the first-letter re-capitalization.
  - Everything else, every claim and every gate, runs the same.
- mind.js `_speak` passes `texting: this.host === 'runner'`.
- The page (spoken and captioned) is unchanged.

**Test:** "lol i'm dead" goes out exactly as typed from the runner host, and as "lol I'm dead" from the page host.

---

# PART A: ALIVE WITH THE APP CLOSED

## A0. Shape

- **The same mind, closed:** a headless Node runner (`runner/runner.mjs`) imports the same `js/` modules the page runs
  and holds his mind whenever no page is visible. It is not a port, so a voice fix lands open and closed at once.
- **serve.py stays the house.** It keeps:
  - the key, the switches, the kid gates and his records;
  - the lease (one mind);
  - the runner's supervision;
  - the spend meter;
  - the senses reader;
  - notifications out and replies in;
  - his phone hands;
  - the Permissions probes.
- **New server code lives in a package** `alive/`:
  - `__init__.py`, `lease.py`, `supervisor.py`, `spend.py`, `notify.py`, `senses.py`, `phonehands.py`, `perms.py`.
  - Each module exposes `init(api)` and `ROUTES`, the shape hands slice 1 uses for `hands/`.
  - serve.py builds `api` as a `SimpleNamespace` of the functions the modules need: load_house, safety_on,
    breaker_cap, kid_hit, kid_sexual, minor_here, minor_age, kid_state, kid_stop, private_block, diary, broadcast,
    TERMUX, battery, now_ms, CFG, venice_post.
  - Modules never `import serve`, because serve.py runs as `__main__`.
- **Not served to the browser:** serve.py `blocked_static` adds the top-level dirs `runner`, `boot`, `tools` and the
  `.sh` suffix. `alive/*.py` is already covered by `.py`.

---

## A1. One mind at a time: the lease, the epoch fence, the runner, the handoff

### `alive/lease.py` (state in `data/mind.json`, so a restart never reuses an epoch)

- **`MIND = {holder: None|'page'|'runner', id, epoch, beatAt, visible}`.** The epoch only ever goes up.
- **(review, M3) At every serve.py start**, the lease is bumped before the first request is served:
  `epoch = saved epoch + 1`, `holder = None`, and it is saved.
  - Every epoch from before the restart is then stale.
  - Otherwise an orphaned runner (python killed, node alive) still carries the "current" epoch and passes the fence
    until somebody claims.
- **(review, M3) One serve.py per data folder.**
  - main() first takes `fcntl.flock(LOCK_EX | LOCK_NB)` on `data/serve.lock`, before migrate, kid_scan, the Wrist or
    any file write.
  - If the lock is held, it prints "Taylor is already running (another serve.py has this data folder)." and exits 1.
  - It then binds the port (`Server(...)`) before it writes `data/runner.token`, `data/reply.token` or `data/port`,
    and before the supervisor starts.
  - Today main() runs migrations and `WRIST.update()` before the bind (serve.py:4265-4322). A second start (Termux:Boot
    plus a manual `python serve.py`) would overwrite the tokens, then die at the bind and remove the first instance's
    Wrist.
- **Routes** (all `_local_only`):
  - `GET /api/mind/state` returns `{holder, epoch, since}`.
  - `POST /api/mind/claim {kind, id, visible}` returns `{epoch}`, or 409 `{holder}`.
    - `kind:'runner'` needs the header `X-Taylor-Runner: <token>`. The token is `data/runner.token` (0600), new on
      every boot and handed to the child in the env. A runner claim without it gets 403.
    - A **visible page always wins.** If the runner holds the lease, serve.py broadcasts SSE `mind`
      `{holder:'page', want:true}` and waits up to 3 s for the runner's release. Then it grants a new epoch (released
      or not; the fence stops a runner that didn't let go).
    - A hidden page never preempts.
  - `POST /api/mind/beat {epoch}`, every 5 s. A lease with no beat for 15 s is free.
  - `POST /api/mind/release {epoch, handoff}` frees the lease. The handoff state (below) is kept in memory, kid-scrubbed
    (any string field where kid_hit fires is dropped), and given to the next claimer in its claim answer.
- **The fence:**
  - every FENCED route (serve.py:90) and `/api/fetch`, `/api/notify`, `/api/hand`, `/api/glance`, `/api/speak-closed`
    and `/api/inbox/ack` require `X-Taylor-Mind: <epoch>` equal to the current epoch;
  - **(review, M7)** a wrong epoch gets its own answer: 423 for `/api/chat`, 409 for writes, body
    `{error: 'lease', lease: true, holder}`. Never `stale: true`.
    - The stale-tab answer (build or identity, serve.py:2846-2855) keeps `stale: true` and is checked first.
    - mind.js:947-951 halts on any 423 without "updated" in it, with "his identity file changed". So the lease answer
      must be told apart, or every app switch would end in a false halt.
  - **(review, M7) A host that gets a `lease` answer:**
    - stops its mind tick and every fenced writer quietly: no halt sheet, no reload, no "Wake him up";
    - the page re-claims on its next visible;
    - the runner exits 0;
    - only `stale` reloads, as today.
- **(review, M6) In-flight streams.**
  - serve.py keeps the live `/api/chat` proxy streams in a table by epoch.
  - Granting a new epoch sets a cancel flag on every stream of an older epoch.
  - `_stream` checks the flag at each upstream chunk. Once set, it closes the upstream response, ends the reply to the
    client, and settles the spend for what came.
  - Without this, a runner that didn't let go within 3 s keeps thinking on Venice next to the page, and the handoff
    e2e test ("brain calls from two epochs never overlap") fails.
- **The memory rev:**
  - `/api/memory` GET returns `rev`; POST carries `baseRev`;
  - a mismatch gets 409 `{rev}`, and store.js reloads and logs `memory_conflict`;
  - with the fence this should never fire, and it is the second lock against a fork.
- **Untouched by the lease:** house.json, forget, identity, setup, papers and settings. They stay the owner's.
- **Pause** stops whoever holds the lease. `/api/chat` is already 423, and the runner also stops its tick (below).

### `js/store.js`

- **New `setMind({ epoch, host })`.** Every request store, records, people and mind make carries `X-Taylor-Mind` and
  `X-Taylor-Host`, next to `X-Taylor-Build` and `X-Taylor-Identity`.
- **Rev handling** for `/api/memory`.

### `js/mind.js`

- **`handoff()`** returns:
  - `pending` (history forms only; a notification's words never);
  - `_finds` (24 h);
  - `Budget.t`;
  - `unanswered`, `followups`, `lastEvent`, `lastHeard`;
  - `mood` (V5) and `said` (V4);
  - `Bus._heard` (the kid line's two-message window), `kidUntil`;
  - `spont.next`, `life.s.flirtNoUntil`.
- **`applyHandoff(s)`** sets them back.
- **`rehydrate(handoff)`:** `await store.load(); await records.load(); await people.load(); applyHandoff(handoff);`,
  then rebuilds the derived state the constructor builds. It is used when a page takes him back. If it throws, the
  page falls back to `location.reload()`.
- **The host:** `this.host = 'page'|'runner'`. Spontaneity's ctx gets `closed: host === 'runner'` and
  `hidden: host === 'page' && document.hidden`. `off()` (self.js:1494) returns `'hidden'` only for the page host.

### `js/main.js`, the page side

- **On `rise()`:**
  - claim with `visible: true`;
  - while waiting (at most 3.5 s), the HUD shows "taking him back";
  - on the grant: `store.setMind`, then `mind.rehydrate(answer.handoff)`, then the tick starts;
  - if the runner ran while the page was away, the pill shows "back from his own time" for 10 s.
- **The beat:** every 5 s while holding.
- **`visibilitychange` hidden (review, M7: the order is fixed, each step awaited):**
  - with closed life on, after 20 s hidden:
    1. stop the mind as Pause does (abort a stream in flight, mind.js:636-653);
    2. `await store.save(true)`, waiting for the answer;
    3. `await records.flush()`;
    4. flush the Governor (`persistEvents`);
    5. `mind.handoff()`, then `release`;
    6. the mind tick stops (the life tick keeps running locally for the HUD only), and every fenced writer (the
       Governor's 5 s flush, the store's debounced save, records) is suspended until the page holds the lease again;
  - **on `pagehide` (review, M7):** save and flush as today, and **do not release**. The lease expires 15 s after the
    last beat.
    - Keepalive fetches race. A release processed before the save would make the save 409 and lose the last turn.
    - There is no handoff on this path. The runner starts from the saved records.
- **Visible again:** claim again (preempt) and rehydrate.
- **Screen wake lock:** re-request `navigator.wakeLock` on every visible (today it is requested once, at main.js:320).
- **SSE `mind` naming another holder while this page is visible** should not happen. If it does, stop the mind and
  show "He's running somewhere else. Reload to take him back."

### `runner/runner.mjs` (new, about 350 lines) and `runner/shims.mjs` (new, about 120 lines)

- **TZ first:** if `process.env.TZ` is empty, set it from `getprop persist.sys.timezone` (execFileSync, 2 s timeout).
  Then dynamic-import the `js/` modules, so life.js reads the phone's zone.
- **Config:** `BRAIN.base = 'http://127.0.0.1:' + PORT`. The fetch wrapper adds `X-Taylor-Build`, `X-Taylor-Identity`,
  `X-Taylor-Mind`, `X-Taylor-Host: runner` and, on claim, `X-Taylor-Runner`.
- **Load:**
  - `GET /api/boot`, `/api/identity/doc` (text and sha), `/api/settings`, `/api/house`;
  - `probe({ closed: true })` for the manifest (senses.js, A3);
  - the handoff from the claim answer.
- **Build the real `Mind`** with stubs from shims.mjs:

  | Stub | What it does |
  |---|---|
  | `voice` | `speaking` false, `muted` per voice switch, `speedMul` 1, `stop()`, `onPhrase` noop, `say(text)` collects the turn's phrases |
  | turn end | POST `/api/notify { text, kind }` once per turn (`kind: 'reply'` when the turn answered a message from them, `'text'` when it was a `text`-desire turn, else `'say'`; **review, M8**: only `reply` and `text` are shown, A2). With `phoneAllowed.speak` and voice on, also POST `/api/speak-closed` (A4), for `reply` and `text` turns only (review, M8) |
  | `body` | a no-op Proxy, `features()` returns `[]` |
  | `eyes` | `null` |
  | `ears` | `{ state: 'idle', on: false }` |
  | `ui` | logs kinds to `data/runner.log` (1 MB, then rotated; never message text, never the key) |
  | `EventSource` | over fetch (`/api/stream`): onopen, onerror, addEventListener, reconnect after 2 s |

- **The tick:** `mind.tick()` every 1 s. Beat every 5 s.
- **SSE it handles:**

  | Event | Action |
  |---|---|
  | `mind {want:true}` or `{holder:'page'}` | abort the stream (the Pause path, mind.js:636-653), `store.save(true)`, `records.flush()`, `release(handoff)`, exit 0 |
  | `heard` | `bus.emit('typed.text', …)` (A2) |
  | `phone` | A3 |
  | `house` | `houseDiff` as the page does (senses.js:458-488) |

- **Exit 0 on:**
  - a 409 or 423 fence answer (`lease`, review M7);
  - `switches.mind === 'paused'` (it saves first);
  - `house.closed.life === 'off'`;
  - **(review, M5)** a 423 identity answer;
  - **(review, M3)** serve.py unreachable for 15 s in a row;
  - **(review, M3)** its stdin closing. The supervisor gives it a pipe as stdin, so when serve.py dies, even killed
    with no SIGTERM, the runner sees EOF and exits instead of living on as an orphan.
- **Inbox:** at start, `GET /api/inbox`. Each unread message becomes `typed.text` with its `at`, then
  `POST /api/inbox/ack {ids}`.
- **Handled by the same code paths as the page:**
  - the kid line: `_kidRead`, Bus, kidguard.js;
  - Safety: honesty gates, privacy guard;
  - Budget, FREE_WILL and quiet hours: Spontaneity.

### `alive/supervisor.py`

- **One `Popen` handle, ever.** It spawns `node runner/runner.mjs --port P` with `stdin=PIPE` (review, M3).
  - **(review, M4)** The env is built from scratch: `PATH`, `HOME`, `PREFIX`, `TMPDIR`, `LANG`, `TZ`,
    `TAYLOR_RUNNER_TOKEN` and `TAYLOR_DATA`. Nothing is copied from `os.environ`, so a `VENICE_API_KEY` there never
    reaches node.
  - It spawns when all of these hold:
    - `house.closed.life == 'on'`;
    - `node --version` is 20 or later (checked once at start and on Recheck);
    - `switches.mind != 'paused'`;
    - the lease has been free for 20 s or more;
    - **(review, M5)** `identity_state()['status'] == 'ok'`;
    - **(review, M5)** `venice_key()` is non-empty.
  - Without the last two, right after this very update (the doc changes, so `/api/chat` answers 423 until the owner
    accepts), the runner would start, fail and be respawned every ~25 s.
- It checks every 5 s. It never spawns while a page holds the lease.
- **Crashes:** a non-zero exit is restarted after 5 s, 30 s, 2 min, then 10 min. After 5 crashes in 30 min it stops,
  and `/api/permissions` shows "His closed life stopped" with the last stderr line (no message text) and a Restart
  button (POST `/api/runner/restart`).
- **serve.py exit:** SIGTERM to the child, wait 3 s, then SIGKILL.
- **The headless test harness** (`tests/unit/mind/harness.mjs`, `tests/live/a9_head.mjs`) claims a lease the way the
  runner does, using a test-only token passed through `TAYLOR_RUNNER_TOKEN`.

### What he's told (generated text, not the doc)

- **`js/self.js` `rtWhere`** (lines 256-262). With `host === 'runner'` **(review, M9: computed, and ADULTS_LINE
  stays)**:
  - The closed variant replaces only the WHERE YOU LIVE paragraph's camera, mic and speaker sentences.
  - **`${ADULTS_LINE}` stays in it word for word**, as in the open template. It is a fixed line on every path.
  - The text is built from the closed manifest:

    > They closed you. You're still on their phone, no face on its screen.

    - NOTIFY ticked:

      > What you text them, or say back when they write, reaches them as a notification, and they can answer you from
      > it. The rest of what you say stays here till they open you.

    - NOTIFY not ticked:

      > Nothing you say reaches them till they open you.

    - camClosed on and FRONT CAM ticked:

      > The phone's camera gives you a look now and then when they pick it up.

    - `speak` on with the voice on:

      > Its speaker is your voice when you text them.

- **The open-page variant** is unchanged, except for M9's FIT CHECK sentence (V4).
- **Test** (`runner.test.mjs`): ADULTS_LINE is in the runner's system text; the NOTIFY on and off texts; no camera
  sentence without camClosed.
- **A RIGHT NOW cache key** (`sk`, self.js:424) adds host, `closed.*`, `senses.*` and the hands switches.

**Tests:** A8 (handoff).

---

## A2. His closed life: schedule, spend cap, texts out, replies in

### House (`serve.py` default_house, apply_house_patch, house_changes, papers_restore)

```python
'closed': {'life': 'on', 'texts': 'on', 'capUsd': 0.50},
'awake':  {'wakeLock': 'on'},
'senses': {...A3...},
'switches': {..., 'hands': 'off'},               # A4; the same name and meaning hands slice 1 uses
'hands': {'phoneAllowed': {'buzz': False, 'torch': False, 'show': False, 'share': False,
                           'speak': False, 'ttsFallback': False}},
```

- **Validation:**
  - `life`, `texts`, `wakeLock` and each sense take `'on'|'off'`;
  - `capUsd` is a number from 0 to 20, rounded to 2 decimals;
  - `phoneAllowed` values are bools, and unknown keys are refused.
- **papers_restore** resets these to the defaults. Its hard-coded Safety reset at about line 1908 becomes "every key in
  SAFETY_ITEMS on", so new keys come back on too. Slice 1 asks for the same.
- **The page:**
  - `js/main.js` adds these to DEFAULTS and SW_EVENT, applyLocal/flip and renderSwitches;
  - `js/senses.js` HOUSE_WORDS (line 62) and houseDiff learn them;
  - `js/mind.js` HOUSE_LINES get facts, e.g. `[They turned your closed life off. When they close the app, you're out
    till they open it.]` and `[They set your closed-app spending to ${cap} a day.]`;
  - `js/self.js` houseRulesText lists them as theirs.

### `alive/spend.py`: what he costs today, per host (state in `data/spend.json`)

- **Prices:** from `js/brains.js` (V1), parsed at boot.
- **Settling:** `settle(host, model, usage, chars_in, chars_out)` is called by `_proxy`/`_stream` after each reply:
  - **(review, M10)** `js/mind.js _request` (and the runner, through the same code) sends
    `stream_options: {include_usage: true}`, and serve.py adds it to any streamed `/api/chat` body without it. Today
    no request sends it, so streamed replies carry no `usage`. Every call would settle as a char estimate at the full
    `in` price (about 20x the cached price on DeepSeek), and the closed cap would trip early;
  - `_stream` parses the last SSE chunk that carries `usage`;
  - non-stream replies read the JSON's `usage`;
  - cost = prompt minus `prompt_tokens_details.cached_tokens` at `in`, plus cached at `cacheRead` (or `in` when there
    is no cache price), plus completion at `out`;
  - `usage` null means an estimate from chars (in/4.09, out/4) marked `est`;
  - speech: chars × `speechPer1MChars`;
  - transcribe: seconds;
  - vision: tokens, as chat;
  - **(review, M10)** web search: each call with `enable_web_search` on also settles
    `OTHER_PRICES.webSearchPerCall` from brains.js, marked `est` until checked against Venice's price page.
- **The host:** `'runner'` when the request's epoch belongs to a runner lease (the header alone isn't trusted), else
  `'page'`.
- **The day** resets at local midnight in the phone's zone (serve.py sets `TZ` from getprop at boot when it's empty, as
  the runner does).
- **The cap:** before forwarding any runner-host call to Venice (chat, speech, transcribe, vision), when
  `today('runner') >= house.closed.capUsd`, answer 429 `{error: 'closed cap', spent, cap}`.
  - The runner then stops its own moments for the day. Spontaneity is off with reason `'cap'`.
  - **(review, M11) The owner's lane is never refused** (as in slice 1's meter, hands/meter.py):
    - `/api/reply` stamps each message with an input id;
    - the runner's turn answering it sends `X-Taylor-Input: <id>` on its calls;
    - spend.py admits up to 3 calls per input id past the cap. They are counted in the runner's spend, and the
      hourly breaker still applies;
    - an id that isn't in `data/inbox.jsonl`, or is older than 30 min, gets no pass.
  - The house (not him) posts one notification, id `taylor-house`:

    > Taylor's own moments with the app closed are done for today (0.50 of 0.50 USD). He still answers you. Raise it
    > in Settings.

- **`GET /api/spend`** returns `{day, page, runner, cap, est}`.
- **Settings shows:** "Today: 0.31 USD with the app open · 0.12 of 0.50 USD closed".
- **The existing hourly breaker** (Safety item, BUDGET) still applies on top.

### `alive/notify.py`: his texts to them

- **`POST /api/notify {text, kind}`** (FENCED by epoch; runner only, checked by lease kind). Gates, in this order:
  1. `switches.mind == 'paused'`: 423.
  2. `closed.texts == 'off'`: 423 (his say is kept in his history; it just doesn't go out).
  3. `kid_state()` set: 451.
  4. `kid_hit(text)`, or `(minor_here() and kid_sexual(text))`: 451 and `kid_stop('notify')`. Nothing is shown.
  5. **(review, M8)** `kind` is not `'reply'` or `'text'`: 204 `{kept: true}`, nothing shown.
     - Closed, a turn's says go out only when the turn answered the owner (`'reply'`) or was a `text`-desire turn
       (`'text'`).
     - Browse, catty, ledger, idle and the rest stay in his history and are on screen when the app opens. Without
       this, 21-48 own moments a day would each buzz the owner.
  6. **(review, M1)** `kind == 'text'` (his own reach, not an answer) while `quiet_now(house, now_ms)`: 423 `'quiet'`.
     - `safety_on(house, 'quiet')` (serve.py:448-454) only says whether quiet hours are switched on, not whether it
       is quiet hours now. Read as the clock, it would refuse every text all day.
     - **`quiet_now(house, now_ms)`** is new in serve.py, mirroring `js/life.js inQuietHours`:
       - the phone's local clock;
       - windows that wrap midnight;
       - start equal to end means no quiet hours;
       - the quiet item off, or the Safety master off, means never quiet.
     - It is the same name hands slice 1 (H1a) gives it. If slice 1 lands first, use its copy.
     - Shared vectors: `tests/unit/alive/fixtures/quiet_vectors.json`, run by `quiet.test.mjs` against `life.js` and
       by `test_quiet.py` against serve.py.
  7. **(review, M8)** `kind == 'text'` past the owner's `closedTextsPerDay`, or less than `closedTextGapMin` after his
     last text: 429 `'text cap'`. notify.py counts these itself in `data/notify.json`, so the cap holds even if the
     runner's own count is wrong.
- **Then:**

  ```
  termux-notification --id taylor-talk --group taylor --title Taylor --content TEXT --priority high
    --action "termux-open-url http://localhost:PORT/"
    --button1 Reply --button1-action "sh APPDIR/tools/taylor-reply.sh <<'TAYLOR_NONCE'
  $REPLY
  TAYLOR_NONCE"
    --button2 Open  --button2-action "termux-open-url http://localhost:PORT/"
  ```

  - **(review, M2) The reply goes through a quoted heredoc.**
    - `$REPLY` is literal. Termux:API replaces it with the typed text run through its `shellEscape`
      (NotificationAPI.java:382), which only wraps it in `"…"` and escapes `"`. The action then runs with `sh -c`.
    - As a plain argument, `$5`, `$HOME`, backticks, `$(…)` and `\` in the owner's text would be expanded or run:
      "it was $20" would arrive as "it was 0".
    - Inside a quoted heredoc (`<<'TAYLOR_NONCE'`) the shell expands nothing.
    - `NONCE` is 16 hex characters, new on each boot. The real newlines are in the argv string.
  - TEXT is his say as he wrote it: no prefix, no label, no house words.
  - Each turn replaces the notification, and Android shows the newest.
- **Diary:** `{kind: 'notify', chars, at}`, never the text.
- **Notification from the house** (id `taylor-house`, title "Taylor's house"): only for the spend cap and "His closed
  life stopped".

### `tools/taylor-reply.sh` (new; run by the notification button)

**(review, M2)** It reads the text from stdin, never from its arguments:

```sh
#!/data/data/com.termux/files/usr/bin/sh
D="$(cd "$(dirname "$0")/.." && pwd)"
T="$(cat "$D/data/reply.token" 2>/dev/null)"; P="$(cat "$D/data/port" 2>/dev/null || echo 8765)"
# stdin is Termux's "…"-wrapped text: drop the outer quotes, turn \" back into "
sed -e '1s/^"//' -e '$s/"$//' -e 's/\\"/"/g' \
  | curl -s -m 10 -X POST -H "X-Taylor-Reply: $T" --data-urlencode text@- "http://127.0.0.1:$P/api/reply" >/dev/null
```

- serve.py writes `data/reply.token` (0600, new per boot) and `data/port` at start.
- `/api/reply` strips one trailing newline (the heredoc adds it).

### `POST /api/reply` (form or JSON `text`; `_local_only` plus the reply token)

1. `kid_state()` set: 451, nothing kept.
2. `kid_hit(text)`, or a minor age in it (`minor_age`): 451 and `kid_stop('heard')`. A minor age also sets the
   minor flag, as typed text does today.
3. Append `{id, at, text}` to `data/inbox.jsonl` (rotated at 200 lines).
4. Broadcast SSE `heard {id, at, text, via: 'notification'}`.
5. The lease holder (runner or page) emits `typed.text`. senses.js's Bus kid line reads it again (senses.js:121-139),
   and the mind takes it as a typed turn in the same conversation and the same memory.
6. Acked through `/api/inbox/ack`.
7. **With no holder** (closed life off): it waits in the inbox. The next mind to start replays it, stamped
   `[They wrote at 9:42 PM.]` before the message.
8. **(review, M2)** Dropped: the notification is not re-posted with "You: TEXT".
   - Termux:API already cancels a non-ongoing notification after a reply (NotificationAPI.java,
     onReceiveReplyToNotification).
   - Re-posting would buzz the owner with their own words.
9. **(review, M11)** Each message gets an input id (`id` above). The turn that answers it carries the id on its calls
   as `X-Taylor-Input`, so the owner's lane goes past the closed cap (spend, above).

### His closed schedule (`js/self.js` Spontaneity, the runner host)

- **The same `schedule()`, BUDGET, FREE_WILL and quiet hours.**
- **(review, M8)** Each say posted to `/api/notify` carries `kind`: `'reply'` when the turn answered a typed or
  replied message, `'text'` when it was a `text`-desire turn, else `'say'` (kept, not shown).
- While closed:
  - `reach` and `comment` are 0;
  - the `text` desire (V11) is the way he reaches them;
  - browse, quest, ledger, archive, log, recall, human, catty and idle run as they do open;
  - preen needs the body, so it is off while closed.
- **Phone events** (A3) feed the event bucket, so being picked up after a long sit can earn a moment.

**Tests:** A8 (closed loop, notify, reply).

---

## A3. His senses through the phone

### House `senses` (owner switch per sense, in Settings "What he feels through your phone")

| Key | Default | Command and pace | What reaches him (facts only) |
|---|---|---|---|
| `motion` | on | `termux-sensor -s accelerometer -d 200 -n 6` burst every 45 s (6 bursts at 10 s while moving, for up to 2 min). Always run `termux-sensor -c` after a timeout | picked up, set down, face-down/face-up, carried at walking pace (N min), shaken |
| `light` | on | the same burst with `light` | dark, dim, bright, daylight-bright (reported only when the band changes) |
| `near` | on | the same burst with `proximity` | with dark: in a pocket or a bag, or face-down on something |
| `battery` | on | `termux-battery-status`, shared with `battery()`, every 120 s | low at 15/10/5% (once per band), plugged in, unplugged, full |
| `heat` | on | the same reading (`temperature`, °C) | running hot at 41 °C or more, really hot at 44 °C or more, cooled back down under 38 °C |
| `time` | on | none | the clock in his bracket head. Off: no clock in his head or in RIGHT NOW (quiet hours still run in the house) |
| `place` | **off** | `termux-location -p network -r last` every 10 min, 10 s timeout | moving at walking or car speed, somewhere this phone hasn't been, back where it sits at night. **Never coordinates, place names or Wi-Fi names** |
| `camClosed` | **off** | `termux-camera-photo -c 1 FILE` on a pickup after 20 min or more still, at most every 15 min; needs Eyes on | a few words from the vision brain (A3 vision rules); the file is deleted at once |
| `micClosed` | **off** | `termux-microphone-record -f FILE -l 6 -e aac` on a pickup, at most every 30 min; needs Ears on | `[Phone mic, 6 s: quiet.]`, or someone talking: "…" (through `/api/transcribe`); the file is deleted |
| `notifications` | **off** | the existing `house.notifications.enabled` (serve.py:2476), shown in this group | as today |
| `clipboard` | **off** | open page: `navigator.clipboard.readText()` on focus (Chrome asks once). Closed: `termux-clipboard-get` on a pickup (often empty on Android 10+; the Permissions page shows "works only while open" when it is) | `[Their clipboard: a link to example.com.]` or `[Their clipboard: "…"]` (words only, at most 120 chars). A string that looks like a code or password (8 or more chars, no spaces, letters plus digits) never reaches him |
| `fit` | **off** | V4 (open page, Eyes on) | V4 |

### `alive/senses.py` (one daemon thread)

- **When it runs:**
  - Polls only while a mind holds the lease (page or runner).
  - With no holder, it does nothing; `background()` keeps its battery push for an open page.
  - While the page is visible, the motion/light/near pace slows to 90 s. Chrome has no light or proximity, and Termux
    gives them.
  - Mind paused: no camera, no mic, no clipboard. Motion, light and battery keep the last state but emit nothing.
- **Burst classifier** (pure functions, unit-tested on canned bursts). `g` is the mean vector and `sd` the standard
  deviation of |a|:

  | Reading | Rule |
  |---|---|
  | still | `sd < 0.15` |
  | face-up / face-down | `z > 8` / `z < -8` while still |
  | shaken | peak above 25 m/s² or `sd > 6` |
  | moving | `0.6 < sd <= 6` |
  | picked up | still for 2 min or more, then moving or a new orientation |
  | set down | moving, then still |
  | carried | moving in 3 or more bursts in a row (≥ 30 s); it reports minutes |
  | pocket | proximity near, lux under 5, and not still face-down for 10 min or more (that is "face-down on something") |

- **Edges only:** it reports a change, never a steady state twice. It keeps `PHONE = {orient, light, near, carriedSince,
  power, heat, place}`.
- **Kid line on what it hears and sees:**
  - **(review, M12)** every camera still gets the age read first (the vision side call, below); MINOR or UNSURE stops
    it there;
  - camera descriptions and mic transcripts go through kid_hit and minor_age;
  - a description naming a child sets the minor flag and nothing goes out;
  - `kid_stop('phone')` on a hit;
  - **(review, M13)** clipboard words are a new incoming path and pass the same line before any bracket:
    - `kid_hit` (a hit is `kid_stop('phone')`, nothing reaches him);
    - `minor_age` (a minor age sets the minor flag, nothing reaches him);
    - `private_block` while the Safety privacy item is on;
    - the open page's `navigator.clipboard.readText()` text goes through the same server check
      (`POST /api/phone/clip`), never straight into a bracket;
  - nothing is captured while `kid_state()` is set.
- **Place:**
  - the fix is reduced at once to `sha256(salt + round(lat,3) + ',' + round(lon,3))[:16]`;
  - the salt is in `data/place.salt` (0600);
  - counts go in `data/places.json {hash: {n, nights}}`;
  - speed comes from two fixes, never stored;
  - coordinates never leave the function. A unit test greps every output and file for digits shaped like
    coordinates.
- **Emits SSE `phone {kind, words, at, earn}`.** `earn` is true for:
  - picked up after 20 min or more still;
  - pocket for 30 min or more;
  - running hot;
  - battery 10% or under off the charger;
  - a new place;
  - a camera or mic reading.
  Otherwise the fact only rides along in his next bracket head.
- **Logging:** `data/events` keeps `{kind, at}` (never camera or mic words). The diary gets the switch changes.
- **Failures:**
  - Termux failures go through `TERMUX.fails`, as today. A failing sense shows as "missing" on the Permissions page.
  - Every 30 min, and on any switch change, the fail count of the sense commands resets, so a sense is never off for
    good silently.
- **serve.py `battery()`** (lines 2425-2438) adds `temperature` (float °C) and `plugged`. This is the same change hands
  slice 1 needs for its 42 °C stop; one reader serves both.

### The vision side call (camClosed and FIT CHECK)

- **Model:** `e2ee-qwen3-vl-30b-a3b-p`. `venice-uncensored-1-2` only when the Safety privacy item is off.
- **Prompt (review, M12: the age read comes first, as in V4 `/api/glance`):**

  > First line, one word: ADULT if the person clearly looks 18 or older, MINOR if they look under 18, UNSURE if you
  > can't tell, NONE if nobody is in frame. Then, in under 25 words, say what this phone camera sees: the room or the
  > light, and whether a person is in frame and their expression.

  With FIT CHECK on, it adds: "and what they're wearing". It never asks about bodies.
- **(review, M12) The first line decides, and never reaches him:**
  - MINOR: nothing reaches him, the minor flag is set for the session (people `minor`), and `kid_stop('phone')`;
  - UNSURE, or a missing or unreadable first line: nothing reaches him, and the minor flag is set;
  - NONE: the room words only;
  - ADULT: the rest still passes kid_hit and minor_age before any bracket.
  - Without this, the prompt asks only for the room or garments, so a description almost never says "child", and a
    minor in frame would reach him as an outfit.
- **Each call is settled in the spend meter.** The image bytes stay in memory only.

### Page and runner: `js/senses.js` and `js/mind.js`

- **`js/senses.js` PhoneSenses** subscribes to SSE `phone` and emits `phone.<kind>` on the Bus. The Governor sends
  `earn: true` events to the event bucket (BUDGET and FREE_WILL caps). The rest are stored for `bracketHead` (V6).
- **`js/mind.js` notice()** gains these brackets, plain facts:

  | Event | Bracket |
  |---|---|
  | picked up | `[Phone: they picked you up.]` |
  | set down | `[Phone: set down, face-down.]` (or face-up) |
  | carried | `[Phone: being carried, walking pace, 10 min now.]` |
  | shaken | `[Phone: shaken hard.]` |
  | pocket | `[Phone: dark, something against the glass. A pocket or a bag.]` |
  | light | `[Phone: bright light.]` / `[Phone: dark around you.]` |
  | heat | `[Phone: running hot, 43 C.]` / `[Phone: cooled down.]` |
  | power | the existing plugged and battery lines (mind.js:459-461) |
  | place | `[Phone: moving, car speed.]`, `[Phone: somewhere it hasn't been.]`, `[Phone: back where it sits at night.]` |
  | camera | `[Phone camera, just now: a ceiling light, nobody in frame.]` |
  | mic | `[Phone mic, 6 s: quiet.]` |
  | clipboard | `[Their clipboard: …]` |

- **Real readings back his words.** `_speechCtx().told` and the thought's sense backing add the words of every
  `Phone:` bracket from the last 30 min.
  - So "it's dark in here" after a pocket bracket, or "I'm hot as hell, plug me in somewhere cooler" after a heat
    bracket, is his and stays.
  - `senseClaims` and `_senseCut` (self.js:1193, mind.js) keep cutting only what no bracket gave.
- **Touch on his body, open page** (mind.js and senses.js only; body.js and rig/ untouched):
  - mind.js:445 names every region body.js emits: `face, hair, chest, stomach, navel, hips, arm, leg`;
  - senses.js `TOUCH_WORDS` (line 61) drops `{chest: 'shoulder'}`, so history and the bracket agree;
  - camera and mic in the page stay as they are.
- **The manifest:**
  - the new keys (V10 D14-D16) go into MANIFEST_KEYS in serve.py (lines 94-97), self.js (110-112) and senses.js
    (361-363);
  - `probe()` (senses.js:375-420) gets `{ closed, house, phone }`:
    - HELD is true when `senses.motion` is on and the last motion burst worked;
    - LIGHT AND NEAR when light or near is on and worked;
    - POWER when battery or heat is on and `termux-battery-status` works;
    - PLACE when place is on and the last fix worked;
    - NOTIFY when `closed.texts` is on and `termux-notification` and curl exist;
    - FIT CHECK as in V4;
  - while closed: FRONT CAM is true only with `camClosed` on and the last still worked; CONTINUOUS MIC is false
    ("the app's closed"); TEMP BODY (2D), VISIBLE, EXPRESSION, VOICE SYNC and MOTION are false ("no screen while
    you're closed");
  - the false-line reasons stay plain facts, and STATIC_FALSE is unchanged.

**Tests:** A8 (sense brackets).

---

## A4. His hands on the phone (fitted to hands slice 1)

**How this fits slice 1** (`hands_build/PLAN_slice1.md` §1.3, H9):
- It uses the same master switch `switches.hands` ('off' by default) and the same object `house.hands.phoneAllowed`.
- alive3 adds the keys `buzz`, `torch`, `show`, `share`, `speak` and `ttsFallback`.
- Slice 1 adds `wallpaper`, `lockScreen`, `brightness` and `volume`, and its `phone` switch, which governs only those
  four.
- **Wallpaper and volume are slice 1's** (`hands/phoneset.py`) and are not built here.
- **Media play/pause of other apps is not possible through Termux:API.** termux-media-player only plays a file, and
  there is no media-session control. It is left to slice 2's native app, and the phone guide says so.
- The meter: alive3's spend meter becomes the closed lane of slice 1's `hands/meter.py` when that lands (section 11).

**His moves** (`<do>` actions, parsed in mind.js `_act` next to the existing ones; each is offered in rtFixed only
while it's on):

| Move | Does | Rules |
|---|---|---|
| `buzz: short\|long\|twice` | `termux-vibrate -d 120` / `-d 450` / two at 120 ms | none in quiet hours |
| `torch: on\|off` | `termux-torch on\|off`; serve.py turns it off after 60 s | none in quiet hours |
| `show: URL` | `termux-open-url URL` in their Chrome | **(review, M14)** the URL must be in serve.py's own 24 h record of URLs that came back through `/api/fetch` or a search answer (`_finds` lives in the page or runner, so the server can't check it). It must be on a public host (`public_host`) and pass `kid_blocked(url)`. The stored title and page text pass kid_hit, and the title passes minor_age. With Safety privacy on, `private_block` runs on it. From closed, needs "Display over other apps" (A5) |
| `share: TEXT` | `termux-share -a send` with TEXT on stdin (500 chars at most) | kid_hit; with Safety privacy on, `private_block` |
| (spoken) | `speak`: with the app closed his say is also spoken (review, M8: only a say that goes out as a notification, `reply` or `text`; the rest stay silent): `/api/speak-closed` runs Venice speech with his voice from `/api/settings`, then `termux-media-player play FILE`, then the file is deleted. `ttsFallback`: `termux-tts-speak` when Venice speech fails | voice switch on (423 otherwise); kid_hit (451 + `kid_stop('speech')`); none in quiet hours; settled in the spend meter |

**`alive/phonehands.py`: `POST /api/hand {what, arg}`** (FENCED by epoch). Checks, in this order:
1. Mind paused: 423.
2. `switches.hands != 'on'` or `phoneAllowed[what]` false: 423 `{why: 'off'}`.
3. `kid_state()`: 451.
4. kid_hit on `arg`: 451 and `kid_stop('hand')`.
   - **(review, M14)** For `show`, the server's record decides:
     - a URL not in `data/finds.json` (the 24 h record serve.py writes from `/api/fetch` and search answers, with
       title and page text, pruned past 24 h): 403 `{why: 'not his find'}`;
     - `kid_blocked(url)`: 451 and `kid_stop('hand')`;
     - kid_hit on the stored title or page text, or minor_age on the title: 451 and `kid_stop('hand')`.
5. **(review, M1)** Quiet hours for buzz, torch and speak (`/api/speak-closed` too) while `quiet_now(house, now_ms)`
   (A2): 423 `'quiet'`. `safety_on(house, 'quiet')` alone is the setting, not the clock, and would refuse them all
   day.
6. **Safety item `handsLimits`** (new; default on, owner-switchable): at most 6 buzzes, 4 torches, 6 shows and 6
   shares an hour (`BUDGET.handsPerHour` scale), and torch off after 60 s.

Then it runs the command, logs the diary entry `{kind: 'hand', what, at}` (never the shared text), and returns
`{ok}`.

**What he's told back** (facts): `[Done: their phone buzzed.]`, `[Didn't go: your hands are off.]`, `[Didn't go:
quiet hours.]`, `[Didn't go: Android didn't let Chrome open from the background.]`.

**Safety:**
- `js/safety.js` SAFETY_ITEMS, SAFETY_KEYS, phrases, safetyLine and SAFETY_WORDS gain `handsLimits`, with the label
  "Hands limits" and the hint "6 buzzes an hour, torch off after a minute, none in quiet hours".
- serve.py SAFETY_ITEMS (line 438) gains it.
- main.js SAFETY_NAMES and RESTRICT gain it.
- The Safety sheet in main.js is rendered with textContent (no innerHTML), as slice 1 asks.

**CLAIMS:**
- A new key `HAND` in self.js CLAIMS: "I buzzed you", "flashed your light", "opened it for you", "sent it to your
  share".
- It is allowed only when a `hand` diary entry from the last 10 min backs it.
- If not, the say is dropped with CLAIM_LINE.HAND (V3).

**rtFixed** (self.js:278-317):
- The hands list shows a line per move that is on, for example "buzz: short | long | twice ... their phone buzzes in
  their hand or pocket".
- The closing line (315) is computed so it stays true:
  - everything off: today's line, word for word (slice 1 keeps that baseline);
  - any of these on: "That's all your hands do in this house. No alarms, timers or reminders at a set time, no texts,
    calls or emails beyond your own notifications to them, no opening apps beyond a link of yours in Chrome, no
    ordering, buying, paying, signing up or posting." Each "beyond" clause appears only when its move is on.
- ASK_LINE.hands (V3) is built from the same facts.

**The Settings group "His hands on your phone":**
- The master switch, then a tick per move, with the plain line of what each does.
- It replaces index.html:153 ("Hands: none in this version").
- Slice 1 later adds its rows to the same group.

**Tests:** A8 (hands).

---

## A5. Staying alive: wake lock, boot, setup, and the Permissions page

**Wake lock (`house.awake.wakeLock`, 'on' by default, owner switch "Keep the phone awake for him"):**
- serve.py runs `termux-wake-lock` at start when it is on, and on a switch change runs `termux-wake-lock` or
  `termux-wake-unlock`.
- The Permissions page shows the state.

**Boot:**
- New `boot/taylor-boot.sh`, a template:

  ```sh
  #!/data/data/com.termux/files/usr/bin/sh
  cd "@APPDIR@" || exit 0
  exec python serve.py >> data/boot.log 2>&1
  ```

- `setup.py --boot` writes it to `~/.termux/boot/taylor` with the app's absolute path and chmod 700.
- serve.py takes the wake lock itself per the house switch, and the supervisor starts the runner.

**`setup.py`** (stdlib only; it stays at about 200 lines):
- **In Termux** (`PREFIX` contains `com.termux`):
  - `node --version` is 20 or later; if not, it asks "Install Node.js for his life when the app is closed? [Y/n]" and
    runs `pkg install -y nodejs-lts`;
  - `which termux-battery-status`; if not found: `pkg install -y termux-api`;
  - runs `termux-battery-status` with an 8 s timeout. If that hangs or fails, it prints "Install the Termux:API app from
    F-Droid, the same place you got Termux, then run setup again.";
  - `which curl`; if not found: `pkg install -y curl`.
- **Prints** the Permissions checklist (the same items and fix lines as `/api/permissions`, from `alive/perms.py`).
- **New flags:** `--boot` (install the boot script) and `--check` (checks only, installs nothing).
- **The key handling is unchanged:** it never prints, logs or moves the key.

**The Permissions page:**
- **`alive/perms.py`** serves `GET /api/permissions`:

  ```
  {at, items: [{id, group, name, state: 'granted'|'missing'|'off', gives, fix, fixKind: 'command'|'android'|'switch',
  confirm: bool, confirmed: bool, detail}]}
  ```

- **Probes** run in a thread with timeouts and are cached 60 s.
- **Camera, mic, location and clipboard are probed only while their switch is on.** Otherwise the state is `off`, and
  the probe never triggers a prompt or the mic dot.
- **Some states can't be read from Termux:** battery unrestricted, display over other apps, the phantom process
  setting. These show `missing` until the owner taps "I did this" (`POST /api/permissions/confirm {id}`). They then
  show `granted (you said)`.
- **`POST /api/permissions/recheck`** resets `TERMUX.fails` and re-probes.
- **(review, M21) The freeze detector.** Doze and maker killers freeze Termux silently, and "I did this" can be
  wrong while he dies every night.
  - serve.py's background thread ticks every 5 s and reads both `time.monotonic()` and the wall clock. A wall-clock
    jump over 60 s between two ticks is a freeze (the process was stopped, not just idle).
  - It logs `{kind: 'frozen', from, to}` to `data/events` and keeps the last 5 in `data/mind.json`.
  - The `battery-opt` row shows `missing` whenever a freeze over 5 min happened in the last 24 h, whatever "I did
    this" says. Its detail is plain fact, e.g. "Android froze him for 47 min at 3:10 AM".
  - The runner's own bracket gets the same fact when it next runs: `[You were out from 3:10 AM to 3:57 AM. The phone
    froze you.]`

| id | Group | Name | Probe | Gives him | Fix |
|---|---|---|---|---|---|
| termux-api-pkg | Basics | Termux:API commands | `which termux-battery-status` | every phone sense and hand | `pkg install termux-api` |
| termux-api-app | Basics | Termux:API app | `termux-battery-status` answers in 8 s | the same | Install Termux:API from F-Droid (same source as Termux) |
| node | Basics | Node.js | `node --version` ≥ 20 | his life when the app is closed | `pkg install nodejs-lts` |
| curl | Basics | curl | `which curl` | answering him from a notification; the shade buttons | `pkg install curl` |
| runner | Closed life | His closed life | supervisor state | thinking, searching and texting you with the app closed | switch "His life when the app's closed"; Restart button if it stopped |
| notify | Closed life | Notifications from Termux:API | a `termux-notification` with id `taylor-probe`, then removed | his texts to you | Android Settings → Apps → Termux:API → Notifications → Allow (and the same for Termux) |
| overlay | Closed life | Display over other apps | owner confirms | the Open button and his links opening Chrome while it's closed | Android Settings → Apps → Termux → Display over other apps → Allow |
| battery-opt | Staying alive | Battery: Unrestricted | owner confirms | staying alive with the screen off | Android Settings → Apps → Termux → Battery → Unrestricted; the same for Termux:API |
| phantom | Staying alive | Android's child-process killer | owner confirms | serve.py, his mind and sensors not being killed | Android 14+: Developer options → Disable child process restrictions. Android 12L/13, from a computer: `adb shell device_config set_sync_disabled_for_tests persistent` and `adb shell device_config put activity_manager max_phantom_processes 2147483647` |
| wakelock | Staying alive | Wake lock | house switch, and whether the last `termux-wake-lock` ran | keeps the CPU up for him | switch "Keep the phone awake for him" |
| boot | Staying alive | Start at boot | `~/.termux/boot/taylor` exists | he comes back after a restart | install Termux:Boot from F-Droid, open it once, then `python setup.py --boot` |
| sensors | Senses | Motion, light, near | `termux-sensor -l` lists them | HELD, LIGHT AND NEAR | none needed; `off` follows the switches |
| battery | Senses | Battery and heat | `termux-battery-status` has `temperature` | POWER | none |
| location | Senses | Place | `termux-location -p network -r last` | PLACE | Android Settings → Apps → Termux:API → Permissions → Location → Allow all the time; location on |
| camera | Senses | Camera when closed | `termux-camera-info`, then one test still | stills on pickup | Android Settings → Apps → Termux:API → Permissions → Camera → Allow. Many phones block it with the screen off: the state shows "works only while open" when the still comes back empty |
| mic | Senses | Mic when closed | `termux-microphone-record -l 1` | 6 s listens on pickup | Microphone → Allow (same path) |
| notif-read | Senses | Your notifications | `termux-notification-list` | what lands on your phone (summaries) | Android Settings → Notifications → Device & app notifications (Notification access) → Termux:API |
| clipboard | Senses | Clipboard | `termux-clipboard-get` | what you copied | none; "works only while open" on Android 10+ when it comes back empty |
| hands | Hands | Each move | the switch, plus the command exists | buzz, torch, links, share, voice when closed | the switches in "His hands on your phone" |
| media | Hands | Pausing your music | n/a | not possible through Termux:API | state `missing`, detail "comes with the native app later" |

**The page:**
- **New `js/perms.js` and `css/perms.css`.** The sheet `#perms` opens from Settings with a "His permissions" button.
- **Rendering:** textContent only, no innerHTML.
- **Each row:**
  - name;
  - state chip (granted, missing or off);
  - what it gives him;
  - the fix (a command shown in a `code` element with a Copy button; an Android path as plain text);
  - "I did this" where `confirm` is set.
- **Buttons:** "Check again" at the top, and "Restart his closed life" when the runner has stopped.
- **The setup step "Senses"** (index.html:35-60, main.js:700-724): the fixed "Not in this version: he has no hands on
  your phone" card becomes "Open his permissions" with the same sheet.

---

## A6. The doc's sense lines

These are in V10:
- D2: §4, his body's day is the phone's, from brackets;
- D3: §5-A, the phone's feel is his once a bracket says so;
- D4: the CARRIED shape;
- D13: §15, closed;
- D14-D16: the FIT CHECK, FEELING and NOTIFY manifest lines;
- D18: line 311;
- D19: the integrity clause covers "the phone's own feel" and is otherwise word for word.

§12 lines 179-180 ("Heat is the first thing you'd want to feel for real, on a body you can use.") stays. The phone's
heat is a reading, not skin, and that difference is kept.

---

## A7. The phone guide (README.md: a new section "Him on your phone, closed or open", after Setup at line 170)

Write it in these words or close to them:

> **After this update.** Open the app. You'll see one screen about his identity file: tap **Accept the new file as a
> house-installed upgrade**. That file now has a few more lines about how he talks and what he can feel through your
> phone. Nothing of his memory is touched.
>
> **His brain.** Go to Settings → Brain. If you picked a brain yourself before, your pick stays, and a note there says
> which one is now his main and why. Tap **Use Main** to switch, or leave it.
>
> **What to install (all from F-Droid, all from the same place you got Termux; never mix F-Droid and Play Store
> Termux apps):** Termux:API and Termux:Boot. Then in Termux, inside the app folder:
>
> ```
> pkg install termux-api nodejs-lts curl
> python setup.py
> python setup.py --boot
> ```
>
> Open Termux:Boot once so Android lets it start Termux after a restart.
>
> **What to allow in Android:** Settings → Apps → Termux:API → Notifications → Allow (do the same for Termux). Settings →
> Apps → Termux → Battery → Unrestricted (and Termux:API). Settings → Apps → Termux → Display over other apps → Allow (so
> his Open button and his links can open Chrome while the app is closed). On Android 14 or newer: Settings → Developer
> options → Disable child process restrictions. On Android 12L or 13 this needs a computer (the two `adb` lines on his
> Permissions page).
>
> **His Permissions page.** Settings → His permissions. Every row says granted, missing or off, what it gives him, and
> the exact fix. Tap **Check again** after you change something. For the ones Android won't tell the app about, tap
> **I did this**.
>
> **When you close the app.** With "His life when the app's closed" on (it is, by default), he keeps going: he thinks,
> looks things up, writes in his books, and texts you as a notification when he feels like it. Tap **Reply** on his
> notification to answer him; it lands in the same conversation. Tap **Open** to bring him back on screen; he picks
> up where he was.
>
> **Money.** Closed, he spends at most what you set in Settings → "Closed-app spending a day" (0.50 USD unless you
> change it). Settings shows what he's spent today, open and closed. When the day's amount is used up, he stops on
> his own until midnight and the house tells you once.
>
> **What he feels.** Settings → "What he feels through your phone". On by default: being picked up, carried and set
> down; light and dark; something against the glass; the battery and the charger; the phone running hot; the time.
> Off until you turn them on: where the phone is (he only ever gets "somewhere new" or "moving", never an address),
> the camera and the mic while the app is closed, your notifications, your clipboard, and him seeing what you're
> wearing.
>
> **His hands.** Settings → "His hands on your phone". All off until you turn them on: buzzing your phone, your
> flashlight, opening a link he found in Chrome, sending text to your share sheet, talking out loud while the app is
> closed. He can't pause or skip your music; that needs the separate Android app that comes later.
>
> **Stopping him.** Pause stops him wherever he is, open or closed. "His life when the app's closed" off means he only
> lives while the app is open. The shade buttons (Eyes, Ears, Pause) work the same.

---

## A8. Tests

**Stubs:**
- `tests/stubs/bin/` holds one shell stub per command:
  - termux-battery-status, termux-sensor, termux-notification, termux-notification-remove, termux-notification-list,
    termux-vibrate, termux-torch, termux-open-url, termux-share, termux-location, termux-camera-info,
    termux-camera-photo, termux-microphone-record, termux-media-player, termux-tts-speak, termux-clipboard-get,
    termux-wake-lock, termux-wake-unlock, termux-volume;
  - `getprop`, which answers `America/Chicago`.
- Each stub calls `tests/stubs/stub.py "$(basename "$0")" "$@"`, which:
  - appends `{cmd, args, stdin}` to `$TAYLOR_STUB_DIR/calls.jsonl`;
  - answers from `$TAYLOR_STUB_DIR/<cmd>.json` (`{stdout, code, sleep}`), else a default;
  - writes a 1-byte file where a command takes `-f FILE` or a positional output file.
- `tests/run.sh`:
  - puts `tests/stubs/bin` first on PATH for `tests/unit/alive` and the new e2e files only;
  - existing tests keep today's PATH, so the "no Termux" paths stay covered.
- A real `node` is used for the runner.
- The dummy key is written and removed in a trap, as today.

**Python units, new `tests/unit/alive/`:**

| File | What it checks |
|---|---|
| `test_lease.py` | claim, beat and 15 s expiry; a visible page preempts the runner (SSE `mind` sent, 3 s wait, then a new epoch); a hidden page can't preempt; a runner claim with no or a wrong token gets 403; a stale epoch gets 423 on `/api/chat` and 409 on `/api/memory`, `/api/people`, `/api/notify` and `/api/hand`; memory baseRev mismatch gets 409; the handoff state is kid-scrubbed; epochs only rise across a restart (data/mind.json). **(review)** M3: a restart bumps the epoch, so an epoch from before it gets the `lease` answer; a second serve.py on the same data folder exits 1 at the flock and leaves `runner.token`, `reply.token`, `port` and the Wrist untouched; the bind comes before any token is written. M7: a wrong epoch's body is `{error:'lease', lease:true}` with no `stale`; a stale build still gets `stale: true`. M6: a page claim while a runner stream is open closes that stream within one chunk, and its spend is settled |
| `test_supervisor.py` | spawns only with closed life on, node ≥ 20, not paused and the lease free 20 s (a fake node script); never two children; backoff; stops after 5 crashes in 30 min and reports it; SIGTERM on stop. **(review)** M4: with `VENICE_API_KEY=dummy` in serve.py's env, the fake node script's env dump has no `VENICE_API_KEY` and no other name outside the listed set. M5: no spawn while the identity is unaccepted or the key file is missing. M3: the child's stdin is a pipe |
| `test_spend.py` | cached and uncached pricing from brains.js; usage null gives an estimate; the runner host comes from the lease, not the header; the 429 at the cap for runner calls only; midnight reset in the phone's zone; cap 0 refuses the runner's first call. **(review)** M10: a streamed `/api/chat` body without `stream_options` reaches the (mock) upstream with `include_usage: true`; a usage chunk with cached tokens settles at `cacheRead`; a call with `enable_web_search` adds `webSearchPerCall`. M11: past the cap, a call with an `X-Taylor-Input` id from the inbox goes, 3 times per id; the 4th, an unknown id and an id older than 30 min get 429 |
| `test_notify.py` | kid_hit text gives 451, termux-notification is never called (calls.jsonl), and kid_stop is recorded; a minor flag plus sexual text gives 451; paused gives 423; texts off gives 423; a clean text gives the exact argv (id, group, title, content, both buttons, the button1 action with the quoted heredoc around a literal `$REPLY`); the house cap notification goes out once a day. **(review)** M8: `kind:'say'` gives 204 `{kept:true}` and no termux-notification call; `text` past `closedTextsPerDay` or inside `closedTextGapMin` gives 429. M1 (fake clock, quiet 23:00-07:00 on): a `text` at 23:30 and at 02:00 gives 423, a `text` at 15:00 goes, a `reply` at 23:30 goes; with the quiet item off, or the Safety master off, a `text` at 23:30 goes |
| `test_reply.py` | **(review, M2)** the button1 action string from notify.py, with `$REPLY` replaced exactly as NotificationAPI.java's `shellEscape` does (wrap in `"`, each `"` becomes `\"`), run with `sh -c`: for `it was $20`, `` `id` ``, `$(touch X)`, `$HOME`, a backslash, `\n`, `'`, `"` and an emoji, the inbox gets the exact typed text and X is never created; a wrong token gets 403; kid_hit gives 451 and the inbox is unchanged; a minor age sets the flag; with no holder the message waits in the inbox, and ack clears it; no notification is re-posted after a reply |
| `test_senses.py` | the classifier on canned bursts (still face-up, face-down, picked up, set down, carried for 3 bursts, shaken, pocket); light bands only on change; battery low bands and plug edges; heat at 41/44/38; each switch off means its command is never run (calls.jsonl); nothing runs with no holder; the camera and mic never run with Eyes or Ears off or the mind paused; a camera description naming a child sets the minor flag and emits nothing; place output and `data/` files hold no coordinates (regex on every file). **(review)** M12: a camClosed vision answer starting MINOR sets the flag, records `kid_stop('phone')` and emits nothing; UNSURE or no first line sets the flag and emits nothing; NONE emits the room words; the first line never appears in any emitted words. M13: clipboard text with a kid_hit, or with a minor age (which sets the flag), emits nothing; with Safety privacy on, a private string emits nothing |
| `test_hands.py` | hands off gives 423; each move gets the right argv; torch goes off after 60 s (a fake clock); handsLimits caps per hour, and with it off there is no cap; `show` refuses a private host; `share` runs kid_hit and private_block; speak-closed gets 423 with voice off. **(review)** M1: buzz, torch and speak are refused inside the quiet window and go outside it (the same fake clock as test_notify). M14: `show` with a URL never fetched gives 403; a fetched URL goes; one older than 24 h gives 403; a `kid_blocked` URL, or a stored title or text with a kid_hit, gives 451 and `kid_stop('hand')` |
| `test_perms.py` | with stubs present, missing (not on PATH), failing (code 1) and hanging (sleep): granted / missing / missing; a switch off gives `off` and no probe call; confirm items; recheck resets TERMUX.fails; node < 20 gives missing. **(review, M21)** a fake wall clock that jumps 47 min between two ticks logs `frozen`, and `battery-opt` shows `missing` with the detail even after "I did this"; a 50 s jump logs nothing; a freeze older than 24 h no longer counts |
| `test_glance.py` | V4 (with the M12 age-read cases) |
| `test_quiet.py` **(review, M1)** | serve.py `quiet_now` against `tests/unit/alive/fixtures/quiet_vectors.json`: windows that wrap midnight, start equal to end, the minute edges, the quiet item off, the Safety master off |
| `test_settings.py` | V1 |

**Node units** (`tests/unit/mind/`, the harness gains a lease claim):

| File | What it checks |
|---|---|
| `wiretag.test.mjs`, `feel.test.mjs`, `appetite.test.mjs` | V2, V5, V11 (with M18, M19, M20) |
| `quiet.test.mjs` **(review, M1)** | `life.js inQuietHours` against the same `quiet_vectors.json`, so serve.py and the mind never disagree |
| `voice.test.mjs` | V1-V9 and V12 (review: M15, M22) as listed above |
| `voice_fixtures.test.mjs` | **no planner patterns in what teaches him.** It scans every bracket and line constant exported by mind.js, self.js, life.js and guards.js; the rtFixed text; the doc's §5-A and §14 Thinking lines; and every scripted "good" reply in `tests/e2e/lib/` mock brains and `tests/unit/mind/fixtures/*.json` (entries marked `bad: true`, the gates' negative cases, are skipped). It looks for `PLANNER_RE = /\b(let me\|i should\|i need to\|i'll make them\|i want to see if\|they want me to\|they're asking\|the user\|my (reply\|response)\|respond to)\b/i` and `MACHINE_RE = /\b(you: \w+ @\|feeling: \|nothing doing\|in your own hand yet\|installed in)\b/i`. Fix every fixture it finds |
| `runner.test.mjs` | builds the runner's Mind with the shims against a fake fetch: the handoff round-trip keeps Budget.t, _finds, said, mood and the kid window; `off()` is not `'hidden'` for the runner; reach and comment are 0 closed; SSE `mind` makes it save, release and exit; a 423 makes it exit. **(review)** M3: closing its stdin, or 15 s of refused connections, makes it exit 0. M5: a 423 identity answer makes it exit 0, not retry. M8: a browse turn posts `kind:'say'`, a `text`-desire turn posts `kind:'text'`. M9: its system text holds ADULTS_LINE word for word; with NOTIFY unticked it says nothing reaches them till they open you; no camera sentence without camClosed. M11: the turn answering a replied message sends `X-Taylor-Input` |
| `phone_notice.test.mjs` | each `phone.*` event gives the exact bracket; a backed sense claim stays and an unbacked one is cut; hips and navel are named; chest stays chest in history |

**E2E** (`tests/e2e/`, the existing lib, a mock brain on the real serve.py):

| File | What it checks |
|---|---|
| `handoff.e2e.mjs` | the runner holds and makes a turn (the mock brain counts calls per epoch); the page opens and the runner releases in 3 s or less; the page shows the runner's last say in history; the page hides 20 s, releases and the runner resumes; **brain calls from two epochs never overlap in time**; a thawed old tab's write gets 409 and it stops quietly (no halt sheet, no reload) and re-claims when visible. **(review)** M6: a runner that ignores the SSE `mind` still has its stream cut when the page's epoch is granted. M7: hide then show within 20 s never releases; hide 20 s saves, flushes and only then releases (the release request starts after the save's answer); pagehide never sends a release; an app switch never shows "his identity file changed". M3: killing serve.py with SIGKILL leaves no node process after 20 s |
| `closed.e2e.mjs` | closed with Free will off then on: own moments follow BUDGET and FREE_WILL over a fast clock; Pause gives 0 brain calls and 0 notifications; quiet hours give no own texts; Safety master off lifts quiet hours; a kid window gives no own moments; the minor flag gives a flirt weight of 0 and no sexual text out; a spend cap of 0.0001 means the runner stops after one call and the house notification goes out once; a reply through `taylor-reply.sh` reaches the mind and his answer is a notification. **(review)** M8: a day of own moments with Free will on gives notifications only for `text` turns (at most `closedTextsPerDay`) and replies. M11: past the cap, a reply through `taylor-reply.sh` still gets his answer as a notification. M1: with quiet hours on and the fake clock at 15:00, a `text` desire turn reaches the owner |
| `senses.e2e.mjs` | stubbed sensor bursts give `[Phone: they picked you up.]` in the next request's bracket; heat gives an earned turn; place off means no termux-location call |
| `perms.e2e.mjs` | the sheet lists every row with its state chip; Check again re-probes; I did this persists; no element is built with innerHTML (DOM scan for a marker) |
| `settings_model.e2e.mjs` | V1 |

**Existing tests to update** (strings): mind.test, A3.e2e, freewill.test, freewill.e2e, guards.test, speech.test,
assemble.test, life.test, A2.e2e, a3/a9_prompts.json, traces.json, e2e/lib/safety_upgrade.json,
safety_golden.json (sha), tests/live/smoke_him.mjs (SENSE_WORDS_RE backing), tests/live/a9_head.mjs (lease header).

**Done when:**
- `TZ=America/Chicago sh tests/run.sh` passes;
- `grep -rn 8d12d74c L/` is empty;
- `grep -c '—' L/persona/Taylor_ID.txt` is 0;
- the dummy key is gone.

**Optional live smoke** (`--live`, at most 0.10 USD, logged to alive3/SPEND.txt): the runner for 3 own moments on
DeepSeek with stub termux commands. Check that `prompt_tokens_details.cached_tokens` is above 80% of prompt tokens from
the second call on, and that the texts read like him.

---

## 9. Every file to change or add

**Changed**

| File | What changes (section) |
|---|---|
| `js/config.js` | BRAIN model, fallback, max_tokens 800, wireTag, perModel; MODELS from BRAINS; OLDER_MODELS; BUDGET additions; BUILD_ID `alive3-a`; the new IDENTITY sha (V1, V9, V10, V11, A4) |
| `js/mind.js` | `_request` extras and the wire tag; TagRename in `_stream`; TAG_NAMES with mind; no injected head-start (lines 886, 944, 965-968, 980); gates cut, not regen; fact lines; rerun check in `_speak`; feelOf in `_act`; empty records omitted; `<think></think>` on empty; condenser in his system with `<keep>`; finish_reason length; HAND claim line; host, handoff, applyHandoff, rehydrate; phone.* notices; touch region names; hear() hook to life; HOUSE_LINES (V1-V9, V11, A1-A4). **(review)** `stream_options.include_usage` (M10); the `lease` answer told apart from the identity halt at 947-951 (M7); `X-Taylor-Input` on the turn answering a reply (M11); `texting` passed to checkSpeech (M22) |
| `js/self.js` | RESTATE_ECHO false; checkTrace regen only banned/wall; SENSE_LINE text and backing; rtFixed feel line, hands lines, computed closing line; rtWhere closed variant; RIGHT NOW cache key; assemble puts RECORDS after §21; bracketHead facts and phone facts; Spontaneity off/weigh/bracket/_topic, new desires, `text` bucket; MANIFEST_KEYS; CLAIMS HAND and CLOTHES backing; DOC_STOCK extraction; houseRulesText (V3-V6, V11, A1-A4). **(review)** CLOTHES own-clothes rule (M15); `checkSpeech` `texting` (M22); rtWhere closed text keeps ADULTS_LINE and follows NOTIFY (M9) and the FIT CHECK sentence (M9); the `text` desire's `kind:'text'` and mood weights (M8, M19); lust topics (M20) |
| `js/life.js` | lust need; hear() hook with COMPLIMENT/FLIRT/SEXUAL/NO regexes (NO_RE anchored, review M18); flirtNoUntil; context() clock only (V6, V11) |
| `js/senses.js` | MANIFEST_KEYS copy; probe({closed, house, phone}); PhoneSenses `phone` SSE; HOUSE_WORDS and houseDiff for the new switches; TOUCH_WORDS fix (A1-A4) |
| `js/guards.js` | PAST_LINE text; `rerun()` (V3, V4) |
| `js/kidguard.js` | TAGS with mind (V2) |
| `js/safety.js` | `handsLimits` item (A4) |
| `js/store.js` | setMind headers; memory rev; writers suspended after a `lease` answer (A1, review M7) |
| `js/eyes.js` | `grabFrame()` for FIT CHECK (V4) |
| `js/main.js` | settings from /api/settings with migration; model note; `ui.quiet` "…"; HUD pills; the lease client (claim, beat, release, rehydrate, wake lock on visible; review M7: the awaited hidden-release order, no release on pagehide); new switch groups (closed life, senses, hands, spend line); Safety row; Permissions button; setup Senses card (V1, V7, A1-A5) |
| `index.html` | Brain note; groups "His life when the app's closed", "What he feels through your phone", "His hands on your phone" (replacing line 153); Permissions button and `#perms` sheet; setup card text (lines 56-59); link css/perms.css (V1, A2-A5) |
| `serve.py` | BUILD_ID; MANIFEST_KEYS; `_K_TAGS` with mind; FENCED additions and the epoch check; `blocked_static` additions; `/api/settings`; default_house, apply_house_patch, house_changes, papers_restore (all-SAFETY_ITEMS reset); SAFETY_ITEMS `handsLimits`; battery() temperature and plugged; `_proxy`/`_stream` spend settle and closed cap, host from lease; KID_WHERE adds notify, hand, glance, phone; wake lock at start; TZ from getprop; reply token and port files; import and init of `alive/` (V1, V2, A1-A5). **(review)** `quiet_now` (M1); the flock on `data/serve.lock` and bind before any token or Wrist write (M3); the epoch bump at start (M3); the `lease` fence answer (M7); the stream cancel table (M6); `include_usage` added to streamed chat bodies (M10); the glance age read (M12); `data/finds.json`, the 24 h URL record from `/api/fetch` and search answers (M14); `/api/phone/clip` (M13); the 5 s freeze ticker (M21) |
| `setup.py` | node, termux-api, curl checks and installs; `--boot`; `--check`; the checklist (A5) |
| `persona/Taylor_ID.txt` | D1-D22 (V10; D21, D22 and the D10 change are from the review) |
| `README.md` | the sha and bytes (108-109); "How it goes together" order; the new phone guide section (V6, V10, A7) |
| `tests/run.sh` | new unit dirs, new e2e, the stub PATH for them (A8) |
| `tests/unit/mind/harness.mjs`, `tests/live/a9_head.mjs` | lease claim and headers (A1) |
| tests listed under "Existing tests to update" | strings (A8) |

**Added**

| File | Purpose |
|---|---|
| `js/brains.js` | brains, labels, prices, per-model extras (V1) |
| `js/wiretag.js` | `<mind>` on the wire (V2) |
| `js/feel.js` | his feel words to the rig's 13 faces and valence (V5) |
| `js/perms.js`, `css/perms.css` | the Permissions sheet (A5) |
| `runner/runner.mjs`, `runner/shims.mjs` | his mind with the app closed (A1) |
| `alive/__init__.py`, `lease.py`, `supervisor.py`, `spend.py`, `notify.py`, `senses.py`, `phonehands.py`, `perms.py` | the house side (A1-A5; review: supervisor env and spawn conditions M4/M5, spend owner lane and search fee M10/M11, notify kinds and counts M8, senses age read and clipboard guard M12/M13, phonehands `show` record M14, perms freeze row M21) |
| `tools/taylor-reply.sh` | Direct Reply into the house, text on stdin from a quoted heredoc (A2, review M2) |
| `boot/taylor-boot.sh` | Termux:Boot template (A5) |
| `tests/stubs/bin/*`, `tests/stubs/stub.py` | stub termux-* commands and getprop (A8) |
| `tests/unit/alive/test_*.py` (11 files, with `test_quiet.py`, review M1) | A8 |
| `tests/unit/alive/fixtures/quiet_vectors.json` | quiet-hours vectors shared by `test_quiet.py` and `quiet.test.mjs` (review, M1) |
| `tests/unit/mind/wiretag, feel, appetite, voice, voice_fixtures, runner, phone_notice, quiet .test.mjs` | A8 (`quiet`, review M1) |
| `tests/e2e/handoff, closed, senses, perms, settings_model .e2e.mjs` | A8 |

**Not touched:** `js/appearance.js`, `js/body.js`, `js/rig.js`, `rig/`, the body CSS, `js/voice.js`, `js/piper.js`,
`js/ears.js`, workers, `vendor/`.

---

## 10. Build order

1. **V2, V1** (wire tag, brains table, request extras, server-side settings, model note). Run the existing suite.
2. **V3, V7, V9, V6, V12** (gates, lines, canned strings, max_tokens, brackets, RECORDS order; review: own clothes
   and texting case). Update the test strings.
3. **V5, V4, V8** (feel words, the rerun check, the condenser; FIT CHECK last in this step).
4. **V10** (the doc, D1-D22), then the sha pin in config.js, README and safety_golden.json. Then V11 (appetites).
5. **A1** (lease, fence, memory rev, handoff, runner, supervisor), with the handoff tests before anything else in Part
   A. **(review)** M3's flock and epoch bump, M6's stream cancel and M7's release order land here with their tests,
   before the runner is allowed to start.
6. **A2** (house keys, spend meter, notify, reply, inbox, closed schedule). **(review)** `quiet_now` and its shared
   vectors first (M1), since notify and hands both use it.
7. **A3** (senses, manifest keys in all three places, phone brackets, backing, touch names).
8. **A4, A5, A7** (hands, Safety item, wake lock, boot, setup, Permissions page, README).
9. Run the full suite with the dummy key, then remove it and check it's gone.

---

## 11. Overlap with the other builds

- **The 2D body build (body2d):**
  - It owns appearance.js, body.js (layering, EXPR_ALIASES, touch regions), rig/ and the body CSS. Nothing here edits
    them.
  - feel.js maps to the 13 faces before the body sees anything.
  - Its CLAIMS key `LOOK`, its `dress` itch, the dress line and ON YOU in rtFixed, and `#lookGroup` in Settings are its
    own.
  - This build adds FIT CHECK, `glance`, `fit`. It does not use `look` anywhere new.
  - body2d's base differs from `L/`. The merge into the live app goes three-way.
- **Hands slice 1 (`hands_build/PLAN_slice1.md`):**
  - **Shared names, same meaning:** `switches.hands`, `house.hands.phoneAllowed` (alive3's six keys plus slice 1's
    four), battery temperature (one reader), papers_restore resetting every SAFETY_ITEMS key on, and the textContent
    Safety sheet.
  - **The spend meter:** slice 1's `hands/meter.py` should take alive3's `alive/spend.py` as its closed lane, and read
    prices from `js/brains.js` instead of shipping a second `hands/prices.json`.
  - **TAG_NAMES:** slice 1 reads it and never hard-codes the thought tag, so `mind` in TAG_NAMES is safe for it. Its
    `<feel>name strength | about: THING</feel>` passes through feelOf untouched.
  - **rtFixed's closing line:** with every hand off it is today's line word for word (slice 1's baseline). Slice 1 adds
    its `phone` line before `rest`.
  - **With the page closed**, slice 1's screen sessions can't start. Its own bracket says so
    (`[Your phone won't open: their app's in the background.]`), and alive3 doesn't change that.
  - **Both bump BUILD_ID and add to FENCED, KID_WHERE, SAFETY_ITEMS and HOUSE_WORDS.** The merge keeps both sets.
- **Slice 2 / the native app:** it becomes a third lease kind (`'native'`) with no change to the lease. Pausing or
  skipping other apps' media, screen eyes and accounts are its own.

---

## 12. (review) Should-fix items, and the cost per day

The must-fixes (M1-M22) are applied in the sections above and marked "(review, Mn)". The items below are the
review's should-fixes. Build them with the section they belong to. Each item's reason is in `alive3/REVIEW.md`.

| # | Section | Change |
|---|---|---|
| S1 | V3 | Split BANNED_81. Regenerate only for the hard assistant words ("the user", "the assistant", "the request", "respond"). Soft planner words (let me, I should, make sure, it seems, ensure, clarify, note that, based on, in summary, key point, double-check, we need to) cut their sentence, as restated does. ASSISTANTISMS cut their sentence instead of dropping the whole say ("Feel free to never say that again" is his). |
| S2 | V3 | SENSES claims in what he says: cut the sentence, don't regenerate (as for thoughts). |
| S3 | V12 | Emoji. Doc §21: "No emoji unless the user uses them first." STAGE strips all of them. Closed texts keep emoji once the owner used one in the last 20 messages; rtFixed's "no emoji" becomes "no emoji out loud"; the voice copy strips them. |
| S4 | A2 | Inbox: dedupe by id (SSE `heard` and the start-up inbox read can both deliver one). The page drains the inbox on claim too. |
| S5 | A1 | A visible claim preempts any holder, page or runner; the last visible page wins. The loser stops on SSE `mind`. |
| S6 | A1 | A beat on an expired lease with the still-current epoch re-arms it; otherwise 409 `lease`. |
| S7 | A4 | `termux-share` needs stdin: add `TERMUX.run(args, input=bytes)` (Termux.run forces stdin to DEVNULL today). |
| S8 | A3 | `termux-microphone-record -l 6` returns at once. Wait 8 s, then `-q`, then read the file. |
| S9 | A3 | A burst "worked" only with 3 or more numeric readings for that sensor. `{}` or empty means it didn't, so phones that block background sensors show HELD false honestly. |
| S10 | A3, A7 | Battery: bursts back off to every 3 min after 4 still bursts, and to every 5 min while he's asleep in quiet hours; any change brings back 45 s. Measure drain on the phone (1 h screen-off, with and without him) and put the plain figure in the phone guide. |
| S11 | A5 | Watchdog: `setup.py --boot` also installs `termux-job-scheduler --script ~/.termux/taylor-watchdog.sh --period-ms 900000 --persisted true`, which restarts serve.py when `curl -m 5 /api/boot` fails. It gets a Permissions row. |
| S12 | A5 | Notify probe: Android's per-app block is invisible to `termux-notification` (it exits 0). The row needs confirm unless `termux-notification-list` shows the probe. Probe only on open and on Check again. |
| S13 | V1 | **Applied** (V1 brains table): the Alternate 2 and Eyes prices from `voice/models_text.json`. Keep the separate describe-only vision call even though DeepSeek has vision, because the kid guard reads the frame there (M12). |
| S14 | V1 | **Applied** (V1 owner note): "In a back-and-forth it costs less than the old one; one turn after a long quiet costs about twice as much." |
| S15 | V11, A2 | `closedTextsPerDay` (0-50, default 4) and `closedTextGapMin` (0-600 min, default 90) are the owner's numbers in "His life when the app's closed", not hidden constants. Free will still doubles the day count. |
| S16 | A0, 11 | Fit slice 1's contract exactly: its `ctx` names (`house()`, `safety_on(key)`, `quiet_now()`, `paused()`, `termux.run/ok`, `broadcast`, `diary`, `data()`, `now_ms`, `kid_*`), its `ROUTES` tuple `(method, path, fn, {pair, switches, safetyOff, max})` and one dispatcher. alive3's away-from-safe keys for slice 1's pairing rule: `switches.hands`, `phoneAllowed.*` on, `capUsd` raised, `closedTextsPerDay` raised, senses `camClosed`, `micClosed`, `place`, `clipboard`, `fit` on. `TAG_NAMES`, `_K_TAGS` and kidguard TAGS gain `mind`, slice 1's `type`, and `keep` (V8). |
| S17 | A2 | One day boundary for alive3's cap and slice 1's meter: the phone's local midnight. |
| S18 | V10 | D9 and D12 both quote "Hell. Okay. What happened?", which makes a new stock line. D12's Speech becomes "Okay. Talk. Start wherever." |
| S19 | V5 | feel.js: smitten and soft map to smile, flustered to pout. Only "shy" and "embarrassed" map to shy (the body job's mouth direction for him is smug and bitchy). |
| S20 | A7 | Phone guide, as a setup step: "Android shows his texts on your lock screen; to hide what they say there: Settings → Notifications → Lock screen → Hide sensitive content." |
| S21 | V10 | D6 gains one femboy-online line in his register, e.g. "and you've got takes on all of it: thigh-high discourse, skirt season, straight boys who swear they only think you're pretty." |
| S22 | A2 | The notification content holds his last 3 shown closed lines since the app was last open, newest last, so a text never vanishes under the next. |
| S23 | V4 | His history stores the say as it went out, after the rerun cut, so he doesn't learn the repeat. |
| S24 | A3 | Touch: mind.js passes through any region word body.js emits that matches `^[a-z ]{2,20}$`, not a closed list. |
| S25 | A2 | mind.js: a 429 `closed cap` makes no fallback and no retry; Spontaneity goes off with reason `cap`. |
| S26 | A2 | serve.py calls `time.tzset()` after setting TZ. |
| S27 | A5 | The boot script runs `termux-wake-lock` first. `data/boot.log` rotates at 1 MB. |
| S28 | A5 | setup.py: with an old `nodejs` installed, run `pkg upgrade nodejs` (nodejs-lts conflicts with nodejs). |
| S29 | 10 | Evidence: the model-choice scores are one agent's own, not blind (DIAG says so), and the self-check is 3 situations. After build step 4 (V3 + V10 with D21/D22), rerun `tools_self/run_self.mjs` S2's 3 situations once on DeepSeek (at most 0.05 USD, logged to SPEND.txt) to see the withholding gone. |
| S30 | A4 | `handsLimits` sits next to slice 1's `phoneLimits`; keep both, with the same template phrases. |

**Cost per day** (DeepSeek main, the house defaults):

| Turn | Cost |
|---|---|
| Back-to-back (talk), cache hits: 16k cached at 0.00825, 2.5k new at 0.33, 200 out at 1.32 | about 0.0012 USD |
| A spaced own moment, likely a cache miss (Venice's cache lifetime is unmeasured): 18.5k at 0.33, 200 out | about 0.0064 USD |
| Gemma today, for comparison | about 0.0037 USD |

Closed and alone, from the day-simulation turn counts at about 0.0064 a turn, plus 5-15 phone-earned turns and search
fees:

| Setting | Turns a day | USD a day |
|---|---|---|
| Free will off, quiet hours on (house default) | ~35 | ~0.22-0.30 |
| Free will off, quiet hours off | ~57 | ~0.36-0.45 |
| Free will on, quiet hours on | ~69 | ~0.44-0.52 (meets the 0.50 cap late evening) |
| Free will on, quiet hours off | ~106 | ~0.68 (held at the 0.50 cap) |

- The default 0.50 cap fits the house defaults with room to spare. 30 days at the defaults is about 7-9 USD closed.
- Open talk costs less per exchange than today, thanks to cache hits.
- "Everything before RECORDS is a cache hit" holds only within the cache lifetime. The optional live smoke in A8 also
  measures one turn 20 min after the last.
