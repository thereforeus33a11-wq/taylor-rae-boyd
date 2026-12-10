# MAP_SERVER: the server, the runner and the native side, for "his secret"

Mapper A. Read-only map of the slice 1 integration tree
`W = /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/hands_build/work/app`
and the Phase 2 tree `P2 = /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/trb_p2/android/app/src/main`.
All `serve.py:N` references are to `W/serve.py` (6128 lines, 10 Dec 04:32). Nothing in W, live, trb_p2 or mind_depth was
edited.

The point of the secret: the owner gives it, it becomes his memory, nothing in the app shows its words, the owner can
add, replace or take it back without reading it. The files sit on the phone like his other memories; his brain on Venice
gets it in the requests the way it gets every memory.

---

## 0. Short answer

- **His mind is built in the page, not the server.** The page (and the runner, which runs the same `js/mind.js` under
  Node) builds the whole `messages` array, system text included, from what it reads over `GET /api/memory`, `/api/self`
  and `/api/people`. Anything the server returns on those routes can be read by the page, so it shows up in the builder
  view, the diary, DevTools and the papers.
- **One choke point covers every brain call that carries his mind:** `Handler._proxy` in serve.py
  (`serve.py:4409-4516`, streamed tail `_stream` `serve.py:4543-4604`) for path `/api/chat`. The page's turns
  (`js/mind.js:1200`), his searches (`js/mind.js:2581`), the condenser (`js/mind.js:2879`) and every runner call go
  through it. The runner sets `BRAIN.base = http://127.0.0.1:<port>` (`runner/runner.mjs:24,44`), and its own comment
  says no Venice key reaches it (`runner/runner.mjs:11-12`). The server already parses and re-serialises the body there
  (`serve.py:4426-4431`, `4476-4479`), so it can add a block before `urllib.request.Request` is built at
  `serve.py:4488`. The page never sees that block.
- **Brain calls that skip `_proxy`** use fixed prompts and carry no memory: the fit glance (`serve.py:1049-1117`, direct
  `urlopen` at `1076-1080`), the closed-camera look (`alive/senses.py:521-540` through `venice_post`), transcription
  (`serve.py:1138-1157`), his closed-app voice (`alive/phonehands.py:250`) and the balance read
  (`alive/spend.py:554`). None of them needs the secret.
- **Leak paths.** Any of these would show the words. Each is listed in section 2.
  1. Storing the secret in `memory.json`, `self.json` or `people.json`. All three are returned whole over GET
     (`serve.py:4133-4136`, `4149-4150`, `4153-4154`) and copied into the papers export (`serve.py:2484-2492`).
  2. Giving it through chat or a notification Reply. The owner's words then land in `memory.json` history (page write),
     `diary.jsonl`, `inbox.jsonl` (`alive/notify.py:187-195`) and the SSE `heard` broadcast (`alive/notify.py:196`).
  3. His thoughts and speech coming back on the stream. The page logs raw thought text and every `say` to
     `diary.jsonl` (`js/mind.js:1461,1629,1839,1843` through `POST /api/diary`, `serve.py:4285-4300`) and shows thoughts
     in the builder view. Whatever he thinks about the secret reaches those places unless something holds it back.
  4. Putting the secret into the condenser call. The summary would then carry it into `memory.json` summaries
     (`js/mind.js:2870-2890`).
  5. Adding its words to the privacy model. A held search would then write the matched terms into `diary.jsonl` and
     into the 403 body (`serve.py:4452-4455`, `4625-4628`).
  6. A web-search call. Venice runs the search from the whole conversation, and the server's privacy gate reads only
     the last user message (`search_text`, `serve.py:5783-5795`).
  7. Native: the WebView has no `onConsoleMessage` override, so page console output goes to logcat
     (`PHASE2_REVIEW.md` safety-13, `P2/java/app/taylor/page/PageHost.kt:90`).
  8. Smaller ones: runner stderr kept as `lastErr` (`alive/supervisor.py:129-134`, `261`), exception text in
     `data/boot.log`, and `runner.log` passing short plain strings (`runner/shims.mjs:16-17`).
- **Safe by construction** if the secret lives in a new file under `data/` that no GET returns:
  - static serving blocks `data/` (`serve.py:3857-3866`);
  - the zips skip `data/` (`scratchpad/live2/build_zips.py:15,38`);
  - git ignores the whole `taylor/` folder (`/home/user/kyoko-agent/taylor/.gitignore`: `*`);
  - the papers export lists its files explicitly, and a new file is not one of them (`serve.py:2470-2492`, `2497-2499`);
  - the era set-aside copies only `self.json`, `memory.json` and `people.json` and moves only the listed logs
    (`serve.py:1743-1757`, `1773-1776`);
  - the Phase 2 app turns backup off (`P2/AndroidManifest.xml:29-31`, `P2/res/xml/data_extraction_rules.xml`).
- **An owner-only write route** fits the existing gate as a module route with opts `{'pair': True, 'max': N}`. The gate
  is `_gate` (`serve.py:4054-4077`), and `owner_ok` is `hands/pair.py:235-237`. Keep it off `FENCED` and
  `FENCED_PREFIXES`, so a stale tab can't block the owner and no lease epoch is needed. Have it answer without ever
  echoing the text.

---

## 1. How a brain call travels

### 1.1 Who builds the messages
- **The page builds everything.** It sends `POST /api/chat` with
  `{model, messages, stream, stream_options, venice_parameters, ...}` (`js/mind.js:1064-1069` `_request`, sent at
  `js/mind.js:1200-1203`). `messages[0]` is the system text from `this._system(now)` (`js/mind.js:1013`), followed by his
  history and the bracket for the turn. `wireOut` renames `<think>` to `<mind>` on the wire (`js/wiretag.js:14-24`).
- **Side calls from the page:**
  - Search, `js/mind.js:2581-2585`: its own `SEARCH_SYSTEM` plus the query, with `enable_web_search: 'on'`.
  - Condenser, `js/mind.js:2870-2884`: the same system text as a turn plus the old stretch plus `CONDENSE_LINE`, with
    `stream: false` and `max_tokens: 300`. Its output becomes a `memory.json` summary.
- **Headers the page sends:**
  - `Content-Type`;
  - `X-Taylor-Input` on the owner's lane (`js/mind.js:1202`);
  - on every call from the store's fetch (`js/store.js:28-32`): `X-Taylor-Host`, `X-Taylor-Mind` (epoch),
    `X-Taylor-Identity` (sha) and `X-Taylor-Build`.
  - **Nothing in the request tells a turn apart from a condense call or a search.** The server can see only shape:
    `web_search_on(req)` (`serve.py:5777-5780`) identifies a search. A condense call is non-streamed with
    `max_tokens: 300`, which is not a reliable marker. If the secret goes into turns only, the page needs to add an
    explicit marker such as `X-Taylor-Turn: turn` at `js/mind.js:1200` (mapper B's side). The runner runs the same
    mind.js, so it would send the marker too.

### 1.2 What `/api/chat` does to the request, in order (`serve.py:4234-4272` then `_proxy` `4409-4516`)
1. `_local_only` (`serve.py:4025-4035`) checks that the Host is this server, any Origin is this page, and
   `Sec-Fetch-Site` is not cross-site or same-site. Otherwise the answer is 403 (`4236-4237`).
2. The route's size cap (`4241-4248`), then `MAX_BODY` of 32 MB (`4229-4232`, `76`).
3. The stale-tab fence (`4255-4263`): `X-Taylor-Identity` must match the recorded sha and `X-Taylor-Build` must equal
   `BUILD_ID` (`131`). Otherwise 423.
4. The lease fence (`4266-4270`): `ALIVE.lease.check` (`alive/lease.py:198-207`) requires the current epoch.
5. `_proxy`:
   1. Identity re-hashed (`4413-4416`).
   2. Mind paused gives 423 (`4419-4420`).
   3. The body is parsed into `req_obj` (`4426-4431`).
   4. Kid window: 451 (`4435-4437`).
   5. Kid read of the last 3 user and assistant messages, **never the system text** (`kid_thread`, `5464-5467`), plus
      the minor flag (`4439-4446`).
   6. Privacy gate on search (`4449-4455`).
   7. The spend gate, using the lease's host and not the header (`4465-4469`).
   8. Meta (`4470-4473`).
   9. On a streamed call, `stream_options.include_usage` is added and **the body is re-serialised from `req_obj`**
      (`4474-4479`).
   10. Headers, then the key added here and only here (`4480-4483`).
   11. Test mock headers (`4484-4487`).
   12. `Request(CFG.venice + '/chat/completions', data=body)` (`4488`).
- **Yes, the server can add a block.** Between `4479` and `4488` it holds `req_obj` and rebuilds `body`.
  - Today it re-serialises only when streaming. An injection must set `body = json.dumps(req_obj, ...)` on the
    non-streamed path too.
  - Append to the end of the first system message (or add a second system message right after it). That keeps the
    cached prefix, which is the same system text the condenser reuses for cache hits (`js/mind.js:2875-2876`).
  - Avoid `<think>`, `<mind>` and the reply tags in the block (`serve.py:5450` `_K_TAGS`; `js/wiretag.js`).
  - Slice 1 H24 also plans `_proxy` edits: the meter lane, and a 403 for any image part
    (`hands_build/PLAN_slice1.md:1269-1281`). The injection belongs after those checks.
  - `meta['chars_in']` is computed at `4473`, before the block is added, so the spend estimate would undercount the
    block slightly. It is minor and only used when no `usage` comes back.

### 1.3 How the reply comes back
- **Streamed** (every turn): `_stream` (`serve.py:4543-4604`) passes Venice's SSE chunk by chunk to the page.
  - Each chunk first goes through `KidStream.feed` (`4579-4582`, class at `5689-5767`), which reads `reasoning_content`
    and `content` deltas. If they cross the fixed line, the stream ends with a 451 error event and `kid_stop('reply')`.
  - `StreamMeter` reads usage and the reply text for search links. That text stays in memory only
    (`alive/spend.py:170-210`).
  - A newer lease epoch cancels the stream (`4568`, `4575-4577`).
  - `data/boot.log` gets one line per call: path, byte count and time, never content (`4603`).
- **Not streamed** (condenser, search): the reply is read whole (`4493-4501`). The kid check on the reply is at
  `4505-4511` and spend is settled at `4503-4504`.
- **The stream is a window.** His reasoning and his reply both reach the page, which logs and shows them (section 2,
  row D). If anything on the server is going to hold back the secret's words in his *thinking* before they reach the
  page, this loop is the only place: next to `kid.feed` at `4579`. It could only match words verbatim, and it is a
  design choice for the lead. It must not touch what he chooses to *say*.

### 1.4 The runner (app closed)
- The supervisor starts it (`alive/supervisor.py:112-127`) with a minimal environment, `stdout` to `/dev/null` and
  `stderr` kept as `last_err`.
- `runner/runner.mjs` imports the page's own modules (`:39-42`), points `BRAIN.base` at `http://127.0.0.1:<port>`
  (`:24,44`), and wraps every fetch in `hfetch`, which adds the build, identity and lease headers (`:53-72`).
- Its brain calls go to `POST /api/chat` on serve.py, so they pass the same `_proxy`. `host_of` marks them as runner
  calls by the lease epoch (`alive/lease.py:209-213`).
- What he says while closed goes out as a notification through `POST /api/notify` (`runner/runner.mjs:200-217`,
  `alive/notify.py:94-151`).

### 1.5 The single choke point
- **`Handler._proxy`, branch `path == '/api/chat'` (`serve.py:4409`).** The injection belongs after the kid, privacy
  and spend gates and the body rebuild (`4479`), and before `Request(...)` (`4488`). Both the page and the runner reach
  it.
- Skip the injection when:
  - `web_search_on(req_obj)` (`5777`), because Venice searches from the whole prompt (leak 6);
  - the call is not a turn (condenser, leak 4), which needs the page's marker (1.1);
  - the secret file is empty or missing.
- `kid_state` and a paused mind already refuse the call before this point (`4419`, `4435`), so Stop, Pause and the kid
  window carry over unchanged.

---

## 2. Every place the server writes or returns his memories and words

Who can read each one:
- **Page**: any tab of his page on this phone, after the `_local_only` check. That includes the Settings and builder
  views and DevTools.
- **Owner view**: the same page's owner screens.
- **Bridge**: the Phase 2 WebView, which runs the same page.
- **Termux**: the Termux user, or anyone with the unlocked phone, reading files in `data/`.

| # | Where | What it holds | Who reads it | Would a new memory kind leak here? |
|---|---|---|---|---|
| A | `data/memory.json`; `GET /api/memory` (`serve.py:4133-4136`); `POST` (`4305-4326`) | his history, summaries, gossip, life, stats (`fresh_memory` `326-329`); written whole by the page | page (whole object), papers, set-aside copy (`1743`), Termux | **Yes, if stored here or if the page puts it in history.** Never store the secret here. His own later words about it land here too (history) |
| B | `data/self.json`; `GET /api/self` (`4149`, `self_get` `2017-2020`); `POST` (`2023-2066`) | identity record, notes, ledger, archive, prefs, `human`, look | page, papers (`2484`), set-aside copy, Termux | **Yes if stored here.** `SELF_PATCH` (`81-83`) limits the keys the page may write, so a secret key could be kept server-only, but `GET` returns `self_or_default()` whole, so it would be read back. Don't |
| C | `data/people.json`; `GET /api/people` (`4153`); `/api/people/owner-view` (`4155`, `3321-3339`); `POST` (`3032`, kid scrub `3068`) | the people he knows: names, facts, marks (`'told them'`), stance, minor flag | page, owner view (labels and standing only), papers (`2491`), set-aside copy, Termux | **Yes if stored here.** The owner view shows names and standing, not facts |
| D | `data/diary.jsonl`; `POST /api/diary` (`4285-4300`); `diary()` (`304-305`) | page-written lines including **raw thoughts** (`trace`/`thought`, `js/mind.js:1461,1629`), **every `say`** (`1839,1843`), cut sentences (`1564-1615,1670,1760-1796`); server lines (house, kid_block, private_blocked **with terms** `4452,4455,4625,4628`, notify chars, mind, runner) | no GET route. Termux; moved into the set-aside folder on an identity change (`93`, `1773`); deleted by Forget (`2774`). The page's builder view shows its own in-memory copy of the same logs (`js/main.js:137,174`) | **Yes, through his thoughts and speech** (leak 3) and through privacy terms (leak 5). The server writes no secret words itself unless it is made to |
| E | `data/autobiography.jsonl`; `GET /api/autobiography` (`4157-4160`); `POST` (`4346-4350`, `ab_append` `1980-1996`) | his memory log, append-only | page, papers (`2490`), set-aside move, Forget all (`2780`), Termux | only if he writes it there (his choice). Never as storage |
| F | `data/project.jsonl` (retired writes `4351-4352`); `GET /api/project` (`4161`) | old project notes | page, papers | no |
| G | `data/events.jsonl` (the senses log); `GET /api/events` (`4171-4173`, `get_events` `3500`); `POST` (`4385-4394`); the runner's governor persists here (`runner/runner.mjs:168-170`) | event summary and data from the page's bus, phone senses | page, set-aside move, Forget (`2775`), Termux | only if a page event's summary carries it |
| H | SSE `GET /api/stream` (`4169`, `_sse` `4203-4226`, `broadcast` `3793-3800`) | `house`, `mind`, `kid`, `people` (rev), `forget`, `heard` (**inbox text**, `alive/notify.py:196`), `phone` (sense words, `alive/senses.py:302`), `battery` | every open page and the runner | **Yes, if the secret is ever broadcast**, or if the owner gives it through the notification Reply |
| I | `data/inbox.jsonl`, `inbox_ack.json`; `GET /api/inbox` (`alive/notify.py:155-169,220-221`); `POST /api/reply` (`209-218`, from `tools/taylor-reply.sh`) | the owner's typed answers from his notification | page and runner (`runner/runner.mjs:246-249`), Termux | **Yes, if the secret is typed there.** It needs its own route |
| J | `data/notify.json` (`alive/notify.py:37-66`) plus the Android notification shade | the last few lines he sent while closed (`shown`) | Termux, the lock screen | only if he chooses to say it while closed (his speech) |
| K | `data/finds.json` (`alive/phonehands.py:49-67`) | search-result titles and text, and links from replies (24 h) | Termux; used by "show" | only through search results. Searches skip the injection |
| L | `data/spend.json` (`alive/spend.py:237-272`); `GET /api/spend` (`627`), `GET /api/meter` (paired, `47`, `630`) | costs and counts only; `StreamMeter.text` stays in memory (`206-207`) | page, owner | no |
| M | `data/mind.json`, the lease handoff (`alive/lease.py:103,127,307-318`) | lease state on disk. The handoff (page-built mind state, kid-scrubbed `27-51`) is kept **in memory only** and handed to the next `claim` (`258`, `278`) | the next holder (page or runner) | only if the page ever holds the secret. With server-side injection it doesn't |
| N | `data/boot.log` (`boot/taylor-boot.sh:8-10`, `boot/taylor-watchdog.sh:12-13`) | serve.py stdout and stderr: request lines (`3958-3960`), proxy lines (`4502`, `4603`), error type names, startup notes, socketserver tracebacks | Termux | only if secret code puts the text in an exception message or a print. Keep messages to type names, as the house already does (`4541`, `4602`) |
| O | `data/runner.log` (`runner/shims.mjs:10-24`) | kinds plus numbers, booleans and short plain strings (`/^[\w .:\/-]{0,40}$/`) | Termux | a short plain-word secret **would pass that regex** if ever handed to `log()`. Never pass it |
| P | `alive/supervisor.py` `last_err` (`129-134`), shown in `/api/runner/state` once stopped (`256-262`) | the last stderr line of the runner (`runner/runner.mjs:265` writes `e.message`, 200 chars) | page | only if an exception message carries it |
| Q | Papers export `GET /api/papers` (`4163-4166`, `papers_bundle` `2470-2492`) and restore `POST /api/papers/restore` (`2618-2750`) | identity text, self, autobiography, project, memory, house, guardTerms, people, hands files (style, addons, screen_history). A downloadable JSON | page (**not pair-gated**), the owner's Downloads, wherever they keep it | **Not unless added.** The bundle lists its keys explicitly. Leave the secret out: the papers are a file the owner can open, so including the words breaks "only he". As a result a restore on a new phone comes back without the secret, and the owner gives it again |
| R | Era set-aside (`set_aside_era` `1709-1845`) and put-back (`1876`) | byte copies of self, memory and people, plus moved logs and hands files, in `data/set_aside/<era>/` with a README listing kept facts | Termux | **Not unless added.** `data/owner/` is "never an era's" (`96-98`). Decide whether the secret belongs to this self (move it with the era) or to the owner's gift (stay). Either way the README and `SET_ASIDE.json` must never list it |
| S | Forget (`POST /api/forget`, `2753-2828`; not pair-gated) | clears memory, people, diary, events and the hands record; `all` also clears autobiography, project, screen history and archive; `data/owner/` stays (`2786-2792`) | page | **A secret in `data/owner/` would survive "Forget everything".** If the secret counts as a memory (it does), `forget()` has to remove it explicitly in the scope the lead picks, and the `forget` broadcast (`2827`) tells pages and runner to drop it |
| T | One-time migrations: `migrate` (`1436`), `unseed_once` (`1515`), `people_migrate_once` (`3377`), `kid_scan_once` (`5660-5686`) | read and rewrite the listed files | none | no: each reads named files only |
| U | Guard-only terms `data/owner/guard_terms.json` (`4789-4812`), sent in `/api/boot` (`1338-1339`) and the papers (`2491`) | the reverse precedent: words kept from him, given to the page and the papers | page, papers | it shows that a `data/owner/` file still leaks if a GET or the papers carry it. The secret is the opposite case (his, not the page's) and must not go into either |
| V | Update zips (`scratchpad/live2/build_zips.py:15,18,38`; PLAN H29 `hands_build/PLAN_slice1.md:1443-1452`) and live backups (`PLAN_slice1.md:1429`) | code only; `data/` skipped (an empty entry); `venice_key.txt` skipped; the tar excludes `live/data` | whoever gets the zip | no, as long as the secret file is under `data/`. Add a canary check to the zipcheck |
| W | Repos and Drive | `/home/user/kyoko-agent/taylor/.gitignore` is `*`; the private repo's `.gitignore` lists `data/` (`scratchpad/taylor_repo_work/tools/build_manifest.py:36-38`) | | no, as long as the secret file is under `data/`. Only the canary ever exists off the phone |
| X | `persona/Taylor_ID.txt`; `GET /api/identity/doc` (`4137-4148`) | his identity doc, sha-checked; also in the papers | page, runner, papers | **Never write the secret here.** It would change the sha (identity mismatch, set-aside) and be served whole. A secret is a memory, not identity |
| Y | Phase 2 bridge (`P2`) | `PageBridge` (`page/PageBridge.kt:9-22`) is native-to-page only: `fact`, `ownerSays`, `stopped`, `calledUp`, `window`, JSON-quoted, run with a `null` callback (`page/PageHost.kt:63`). No `addJavascriptInterface`, no Log or println calls (`PHASE2_REVIEW.md:263-267`). SharedPreferences hold flags only (`service/RunState.kt:8`, `check/DeviceChecks.kt:14-22`). `allowBackup=false`, `fullBackupContent=false`, and the data extraction rules exclude every domain (`AndroidManifest.xml:29-31`, `res/xml/data_extraction_rules.xml`). `HostChannel` (`host/HostChannel.kt`) is a contract only: `/api/native/stop`, `pause`, `wake`, `/api/assist/look` | the WebView; logcat | **Logcat**: no `onConsoleMessage` override (`page/PageHost.kt:90`, review safety-13), so page `console.warn` text reaches logcat. **WebView storage**: `domStorageEnabled` (`page/PageHost.kt:81`) gives the page localStorage in app-private storage (excluded from backup), so the page must not keep the secret there either. `ownerSays` has no callers today; it must not become the way the secret is given (it would enter the page) |

Every file in `data/` can be read by the Termux user and by anyone holding the unlocked phone; the README already says
so (`README.md:368`, Privacy). The brain on Venice gets the secret in every turn it's injected into. "Only he can see
it" means no window of the app shows it. It does not mean cryptographic secrecy from the phone's owner, and the doc for
the owner should say exactly that.

---

## 3. How owner-only routes are authenticated

| Layer | Where | What it checks | Applies to |
|---|---|---|---|
| Local only | `_local_only` `serve.py:4025-4035`; refused at `4124-4125` (GET `/api/*`) and `4236-4237` (every POST) | Host is this server; Origin, if sent, is this page; `Sec-Fetch-Site` not cross-site or same-site. Sandboxed `/space/` and `/addon/` frames have an opaque origin, so they are refused (`3897-3916`) | everything |
| Stale-tab fence | `serve.py:4255-4263`; lists at `115-121` | `X-Taylor-Identity` == recorded sha, `X-Taylor-Build` == `BUILD_ID` | POST to `FENCED`, `FENCED_PREFIXES` (by segment), except `FENCE_EXEMPT` |
| Lease fence | `serve.py:4266-4270`; `alive/lease.py:198-207` | `X-Taylor-Mind` epoch is the lease's (no epoch: only while nobody holds him) | the same set, plus `/api/fetch` and routes with opt `fenced` |
| Route gate | `_gate` `serve.py:4054-4077`, `_gate_after` `4079-4088`; the opts list is in `alive/__init__.py:8-17` | `pair`, then `switches`, then `awake` (paused, kid), then `pageMind`, then `writeToken`, then `safetyOff` | module routes (alive/, hands/) |
| Owner pairing | `owner_ok` `serve.py:5969-5971` calls `hands/pair.py:235-237`; pairing flow `hands/pair.py:1-18`, `154-176`, `243-252` | `_local_only` **and** the `taylor_owner` cookie (256 bits, HttpOnly, SameSite=Strict, a year), whose sha256 is in `data/owner/pair.json`. The six words come only from `python serve.py --pair` in Termux | GET module routes with `pair` (`serve.py:4187-4189`); POST module routes through `_gate`; `/api/house` (`4357-4368`) and `/api/setup` (`4342-4343`) pass `owner=owner_ok(self)` |
| Safety and the direction rule | `set_house` `serve.py:1205-1243`; `house_loosens` `656-698`; `safety_loosens` `627-648`; `SAFETY_ITEMS` `559-560` | a move toward safe is open to all; away from safe raises `PairNeeded` (403 `pair`) unless paired; a Safety item turned off also needs `confirm: 'safety'` (`ConfirmNeeded`) | the house |

- **Owner routes that are not paired today:**
  - `/api/forget` (`4377`);
  - `/api/papers` GET (`4163`) and `/api/papers/restore` (`4353`);
  - `/api/people/owner-view`, `/guest` and `/not-me` (`4155`, `4381-4384`);
  - `/api/identity/accept` and `/restore` (`4338-4341`).
- **Paired today:** only `GET /api/meter` (`alive/spend.py:47`) and house moves away from safe. The hands owner routes
  under `FENCE_EXEMPT` (`/api/style/owner`, `/api/addons/owner`, `/api/phoneset/owner`) are named but not built in this
  tree: every `hands/*.py` other than `pair.py` has `ROUTES = ()`.
- **Adding an owner-only write route the same way:**
  - Register it in a module's `ROUTES` (the alive/ pattern `alive/__init__.py:21-36`, or a hands module through
    `hands/__init__.py:29`): `('POST', '/api/secret', 'r_give', {'pair': True, 'max': <bytes>})`.
  - `serve.py` looks it up in `do_POST` (`4239-4243`) and calls `_call`, then `_gate`, which answers 403 `pair` for an
    unpaired page.
  - Do not add `fenced` and keep the path out of `FENCED` and `FENCED_PREFIXES`. The owner can then give, replace or
    take back from any tab, stale or not, with no lease epoch, the same way `FENCE_EXEMPT` treats the owner's hands
    routes. If it ever does go under a fenced prefix, `js/store.js:34-36` and the e2e harness keep copies of the lists
    (`serve.py:117-119`, `tests/unit/hands/test_mount.py`).
  - Shape: give (append), replace, take back (one or all). Answer with metadata only, for example
    `{ok, count, at}`. **Never echo the text and offer no GET of the text.** A `GET` with `pair` may return
    `{count, given:[{id, at}]}` so the owner can take one back by id.
  - Write with `write_json` under `LOCK` into its own file, for example `data/owner/secret.json` or `data/secret/`.
    (`write_bytes` `258-263` writes a temp file and replaces atomically. Pair files use 0600 through
    `hands/pair.py:88-97`; do the same.)
  - Tell the mind with a broadcast that carries no words, for example `broadcast('secret', {'n': count, 'at': ms})`,
    so the page or runner can let him notice something was given (a fact without the words). The words reach him only
    through the injection at `_proxy`.
  - **The bridge:** the native app has no owner pairing of its own yet (`host/HostChannel.kt:1-8`: slice 2 `--pair-app`
    is planned). The secret should be given from the paired page in Chrome or the WebView. The WebView shares the
    origin `127.0.0.1:8765`, but it has its own cookie jar, so it pairs once on its own.

---

## 4. Where the server's guards run

### On the owner's words
- **Chat.** Their words reach the server only inside `/api/chat` messages.
  - Kid window refusal (`serve.py:4435-4437`).
  - `kid_hit` over the last 3 user and assistant messages read as one, with `kid_minor` set from people.json or an age
    in them, plus `kid_sexual` (`4439-4446`). A hit gives `kid_stop('chat'|'query')`.
  - The page checks first (`js/mind.js:740-747`).
- **Notification Reply.** `kid_hit` or `minor_age`: refused; `flag_minor('said they were under 18')` or `kid_stop('heard')`
  (`alive/notify.py:171-185`). **This is the closest precedent for a secret given by the owner as text.**
- **Writes that store their words:**
  - `kid_scrub` on memory (`4320`), self (`2033`), people (`3068`), papers restore (`2648-2651`), hands restore
    (`2580-2600`) and the lease handoff (`alive/lease.py:27-51`);
  - `kid_hit` on the diary (`4295-4296`), autobiography (`4347-4349`) and events (`4391-4393`).
- **Privacy, a Safety item and not a fixed line:** `private_block` on searches and fetches (`4449-4455`, `4623-4628`;
  model `4776-4787`, `5085-5135`). It reads `memory.json` and the guard terms. A secret kept elsewhere is not in this
  model.

### On his replies and actions
- **Streamed replies:** `KidStream` (`serve.py:5689-5767`, fed at `4579`). It reads reasoning and reply together with
  the last two messages; with `minor` set, `kid_sexual` alone is enough. On a hit: error event, then `kid_stop('reply')`.
- **Non-streamed replies:** `4505-4511`.
- **Speech:** `4456-4462`.
- **Closed-app notifications:** `alive/notify.py:110` (kid_hit, or minor_here plus kid_sexual) and `133-146` (the shown
  lines read together).
- **Fetch:** `4615-4644`.
- **Glance and the closed-camera look:** age-read first, then `kid_hit`, `minor_age` and `CHILD_RE` (`1100-1113`,
  `alive/senses.py:548-560`).
- **Stopping him:**
  - `kid_stop` (`5517-5533`) writes `kid.json`, broadcasts `kid`, runs the hooks and clears the shown notification
    lines.
  - `flag_minor` (`1024-1042`) sets the person's minor flag, which can't be cleared by the page (`3032`, lines
    `3049-3062`).
  - `minor_here` (`5429-5437`).
- **Pause and Stop:** `switches.mind == 'paused'` gives 423 on `/api/chat` (`4419-4420`) and the `awake` gate
  (`4066-4072`); the runner quits on pause (`runner/runner.mjs:144,226`). Phase 2's native Stop and Pause are planned
  through `HostChannel` (`host/HostChannel.kt:13-17`).

### What this means for the secret
- **The injected block is not read by the request-side kid check.** `kid_thread` skips system text (`5464-5467`), and
  the block would sit in the system text.
- To keep the same screening the owner's words already get, and add nothing:
  - At give time, apply what `notify.reply` and chat apply to the owner's typed words:
    - `kid_hit(text)`: refuse and `kid_stop('heard')`;
    - `minor_age(text)`: `flag_minor` and refuse;
    - with `minor_here()`, `kid_sexual(text)`: refuse (the page's rule for typed words, `js/mind.js:744-747`).
    - Nothing else. The diary gets `{'kind': 'kid_block', 'where': ...}` with no words, as everywhere.
  - At injection time, `kid_hit(secret)` again before adding the block. The table can change between updates
    (`kid_scan_once` exists for exactly that, `5660`); `kid_scan_once`'s file list (`5666`) could include the secret
    file instead.
- **Anything the secret makes him say or think** goes back through `KidStream` or `4505`, with `kid_minor` set when a
  minor is here (`4442-4443`). The fixed line, the minor hold, `kid_stop`, Stop and Pause all hold unchanged.
- **A secret is a memory, never an instruction.** Frame it as something he remembers being told, by whom and when.
  The fixed lines and his identity facts come from the identity doc and the page's system text, and the server block
  must sit after them, inside a clearly bounded memory frame. The server can't verify the brain's behaviour; the page's
  honesty and identity gates (mapper B) still apply to what he says.

---

## 5. Test hooks for a canary
- `TAYLOR_TEST_VENICE_URL` points `_proxy` at a local mock (`serve.py:182-192`), and the mock gets `X-Taylor-Epoch` and
  `X-Taylor-Host` (`4484-4487`). It can assert:
  - the canary arrives in a turn's upstream body;
  - it does not arrive in search or condense bodies.
- The slice 1 `hands_key.e2e.mjs` sentinel pattern (`hands_build/PLAN_slice1.md:1398`) is the model. The canary must
  never appear in:
  - any HTTP response, including `/api/memory`, `/self`, `/people`, `/papers`, `/boot` and the owner's GET;
  - any SSE frame;
  - `diary.jsonl`, `events.jsonl`, `runner.log`, `boot.log` or `inbox.jsonl`;
  - the papers bundle or a set-aside folder's README or manifest;
  - the built zip.
  The one expected exception is the mock upstream body of a turn.
