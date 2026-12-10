# MAP_PAGE: the page, his mind and the lanes in flight (mapper B, for "his secret")

Tree read: `W = scratchpad/hands_build/work/app` (slice 1 integration tree, 10 Dec 06:37 UTC). All `file:line`
references are W's unless marked LANE (`hands_build/lanes/MIND1/app`, not merged). serve.py is mapper A's; it is
touched here only where the page depends on it.

---

## 1. How his memory works now

### 1.1 What `data/memory.json` holds (js/store.js)

`freshMemory()` store.js:7-17, version 3:

| key | what | cap (`LIMITS` store.js:21, `trim()` :98-103) |
|---|---|---|
| `life` | his Life state (js/life.js); with MIND1 also `life.s.feel` / `fam`, whose `about` can quote their words (BUILD_A A10, SPEC R8) | — |
| `gossip` | `{who, what, at, told}`, written only by his `<do>gossip:` (mind.js:2325) | 30 |
| `history` | the raw conversation as chat messages: their turns (`They type: "…"` / `They say: "…"` plus the bracket head, mind.js:805, :1156) and his turns as `<think>…</think><say>…</say><feel>…<do>…` (`_writeRecord` mind.js:2063-2075) | 80 backstop; condensed at 40 |
| `summaries` | older conversation condensed in his words, `{who, at, text≤600}` | 20 |
| `stats` | `turns, firstMet, lastHeard`, plus `lastWords` (their latest message, ≤600 chars, mind.js:763) and `heardWords` (their last 40 messages that name people/places/work, mind.js:764-770) | — |

Saved 2 s after a change (`save()` store.js:106-134), at once on `save(true)`; the server's second kid gate can answer
`kid`, and the page then `kidScrub`s its copy (store.js:126). `reset()` :137-142 on the owner's forget.

What he knows **about people** is not here: data/people.json (js/people.js): names, facts (`remember:`), their people,
events **with their words quoted** (people.js:510-521: "called you a program", "said they're under 18", the minor flag
quote people.js:440-452), marks and standing.

His **own records** are not here: data/self.json (notes, ledger, archive, tastes, bookmarks, the want, appearanceLog,
identity) and data/autobiography.jsonl (his `log:` memory log, `manual:`), through `Records` self.js:1916-2195.

### 1.2 How chat turns become memories

1. **Their words.** `typed.text` → `Bus.emit` (senses.js:131-170) → governor → `Mind.notice` (mind.js:575-591) →
   `Mind.hear` (mind.js:733-…): writes `stats.lastWords`/`heardWords` and saves **at once** (mind.js:763-771), runs
   `people.onHeard` (events with quotes, names, minor flag; people.js:476-521), `life.hear` (word lists; MIND1 adds
   appraisal with a quoted `about`), then `turn('They type: "<words>"')` (mind.js:805).
2. **The turn.** `turn()` pushes the user message (`ev.hist`: bracket head + their quoted line) and an empty
   assistant slot (mind.js:1156-1158); `_writeRecord` fills the slot with his whole reply, **thoughts included**
   (mind.js:2063-2075). `_lastThinkSentence` reads old `<think>` back (mind.js:1098-1111).
3. **Condensing.** `_maybeCondense` (mind.js:2859-2911): when history passes 40 messages, the oldest 16 go to his brain
   with his own system text and `CONDENSE_LINE` (mind.js:258) — "2 to 5 lines in `<keep>`, your words, only what
   happened". Kept lines pass `kidHit`/`kidSexual` (:2900) and, with Honesty on, `_honestSummary` (:2915-2925, cuts
   sentences claiming an unbacked past). Stored as one `summaries` entry `{who, at, text}` (:2906) and the 16 messages
   are spliced out. A kid hit drops the stretch with no summary (:2885-2891). MIND1 Part B adds `repairThought` on each
   kept line (BUILD_B B3 / SPEC B3 last row).
4. **Forgetting.** No time decay of history or summaries: only the caps (oldest summary falls off after 20), the
   condenser, the owner's Forget (`_forgotten` mind.js:872-894: one person = `dropWho` + their summaries; person/all =
   `store.reset()`, `records.reset`, `people.reset`), and the kid purge of a turn (`_kidPurge` mind.js:2036-2049).
5. **His own filing** from a reply's `<do>` (mind.js:2201-2420): `remember:` → people facts / their people / a notebook
   line (:2282-2302); `gossip:` (:2325); `notebook:` (:2327); `log:` → autobiography (:2328-2334); `me:` → tastes
   (:2320-2324); `person:` → a mark (:2311-2318).

### 1.3 How memories reach the prompt

- **System text** `Mind._system` (mind.js:1013-1026) → `assemble` (self.js:747-769): banner, §0-§19 verbatim,
  RUNTIME, §20, §21, **RECORDS** (generated, last before the end banner), end banner. Verbatim parts must rebuild the
  doc byte for byte (:766). RECORDS is absent entirely when `recordsEmpty` (self.js:624-636).
- **RECORDS** `buildRecords` (self.js:638-688): people block top (`peopleText`, people.js:158-…, with each person's
  facts, events and **quotes** (people.js:199), and **the last 6 summaries per person** (people.js:174, :200)); YOUR
  MEMORY LOG (last 12 autobiography entries); manual; ledger; archive; own things; THE WANT; tastes; notes; look;
  bookmarks; GOSSIP YOU HAVEN'T TOLD (self.js:681-682).
- **Cap** `recordsBlock` (self.js:713-736): `RECORDS_MAX` 9000 chars; over the cap it trims other people, the want,
  the memory log, **summaries** (`lim.sums` to 0), ledger, archive, facts, notes, look, then hard-cuts the tail.
  The "at-the-phone lines sit at the top, where the last-resort cut never reaches" (:719-720).
- **Conversation** `turn()` sends `system + d.history.slice(-24)` (`BRAIN.historyMessages` config.js:25) + the live
  event (mind.js:1151, :1175). His own past `<think>` text rides back in every history message.
- **Live-only lines** (`_pend(live, hist)` mind.js:474): the live copy goes to this request, the `hist` copy to
  history. Precedent for "reaches him, never kept": a notification's words (mind.js:557-559, :608-610; `_recall`
  :2671-2683 "a notification's words reach this moment only; his history, diary and senses log keep 'a notification'";
  `_result` :2700-2716).

### 1.4 What would fade, summarise or rewrite a secret into a memory that IS shown

If the secret came in as an ordinary typed message, or he later thinks or speaks about it:
- **`stats.lastWords` / `heardWords`** keep the owner's words verbatim (mind.js:763-770) — in memory.json, exported.
- **history** keeps `They type: "<secret>"` and every `<think>` that mentions it (mind.js:1156, :2074); the next
  condense turns it into a **summary** line in his words (mind.js:2906) — the summary then also reaches every later
  prompt via peopleText, and memory.json/papers.
- **people.json**: `onHeard` quotes into events (people.js:511) and the **minor flag quote** (people.js:442), which the
  owner's People view shows (main.js:1494).
- **life.s.feel.about** (MIND1) can quote their words; shown in the builder by H23's request (MIND1_H23_builder_mind).
- **his own hands**: `remember:`/`notebook:`/`log:`/`gossip:` put it into people facts, notes, the memory log or
  gossip, all shown in the builder Records panel and exported (see §2).
- **The honesty gates would fight him.** `_knownCtx` (mind.js:1524-1536) and `_pastCut` (:1579-1591) cut thought
  sentences naming people/places nothing on record backs; `_historyIn` (:2523-2539) cuts "you told me…" claims not in
  their history/facts/heardWords. A secret held outside those sources would get his own mentions of it cut, and each cut
  **logs the sentence text** to the diary (`past_cut` :1566/:1589/:2922, `history_cut` :1791, `claim` and
  `speech_violation` :1796-1797). So a secret store must be read as backing by these gates, and those logs must not
  carry its words.
- **The privacy guard** (`privateCheck` guards.js:418, used mind.js:2236) builds its model from memory + people +
  `lastWords`. A secret not in that model could go out in a `search:` query. Its terms should feed the model the same
  way the owner's words do (parity, not a new screen).

---

## 2. Every window into his mind (what text can appear)

There is **no chat log view** in the page. index.html has no history pane; nothing in main.js renders
`store.data.history` or `summaries` (only their counts, main.js:1845).

| Window | Where | What text of his mind / their words it shows |
|---|---|---|
| Caption | index.html:132; `showCaption`/`ui.caption` main.js:141-159 | **His says** as he speaks (captions on by default, main.js:41; always with voice off) |
| "Heard" echo | index.html:133; `ui.heard` main.js:160-166, fed by mind.js:577 | **Their typed/spoken words**, 3.5 s on screen |
| Toasts / alerts | `ui.toast`/`ui.alert`/`ui.error` main.js:167-186 | house messages (kid stop, brain fallback, identity halt); no thought text |
| State pill | main.js:1251-1253 | his inner state words only with the builder on |
| **Builder view** (off by default, Settings checkbox index.html:257, main.js:1305-1306) | index.html:296-309; `renderBuilder` main.js:1776-1853 | **Thoughts** (`bThoughts` :1796-1799): raw and kept `<think>` of the last 14 attempts, from `ui.thought` (mind.js:1460, :1628, :1938). **Speech pass** (:1800-1802): every say, spoken or dropped, with violations. **His hands** (:1803-1804): every `<do>` verb **and its argument** (mind.js:2263; only `share` is blanked). **Attention** (:1809-1811): peripheral event summaries ("they typed "…""). **Records** (:1838-1846): last 5 memory-log entries (160 chars), notes page (last 3), tastes, people labels, history/summary counts. Drift + last 5 alerts (:1823-1825). Notifications (:1848-1852) |
| People he knows | index.html:197-202; `renderPeople` main.js:1476-1511 from GET /api/people/owner-view (serve.py:3321-3340) | labels (names), when met, his standing **words** (ladder/feel/stance/told), and the **minor flag with its quote** (main.js:1494). No facts, no summaries |
| Settings > his look | `renderLook` main.js:1734-1749 | his dress log ("Lately") |
| Papers info | main.js:1727-1730 | identity sha, installs, memory-log **count** only |
| **Export papers** | index.html:214 → GET /api/papers, `papers_bundle` serve.py:2470-2491 | **everything**: self.json, autobiography, project, **memory.json whole** (history with thoughts, summaries, lastWords, heardWords, gossip, life), people.json, house, hands files |
| GET /api/memory, /api/self, /api/autobiography, /api/people, /api/events | serve.py:4133-4171 | readable by any tab on localhost:8765: memory.json whole; events with **full typed text** (`data.text`) |
| Senses / events log | `persistEvents` main.js:613-618 (runner: runner.mjs:168) → data/events.jsonl, `typed.text` kept 30 days (senses.js:26 `ttlClass: 'party'`; serve.py:79) | summary `they typed "<90 chars>"` (senses.js:87) **and** `data.text` whole; `self.result` summaries (senses.js:47, :107; mind.js:2711-2712) |
| Diary | `store.log` store.js:145-148 → POST /api/diary → data/diary.jsonl (no GET route; on disk, set aside on identity change, deleted on forget-all serve.py:2774) | `do {verb, arg}` (mind.js:2263), `result {text}` (:2710), `past_cut/history_cut/claim/speech_violation {text}` (his thought and say sentences), `unknown_action {line}`, `held_while_asleep {arg}`, `mirror {text}` |
| Runner log | runner/shims.mjs:10-25 | numbers and ≤40-char tokens only; **no message text** (safe) |
| Closed-app texts | runner.mjs:204-213 → /api/notify, /api/speak-closed | **his says** as a phone notification |
| Devtools | `window.__taylor = T` main.js:134 (T.store.data, T.logs, T.records) | everything the page holds in memory |
| Coming in slice 1 | H13 his phone card (`js/screen.js`), H23 builder additions (His screen: "thought raw and kept, move and why"; MIND1's IN YOU line with `about`) | his `<type>` text on his own phone, more thoughts |

**Reading of the brief against this:** "only he can see it" means none of the rows above may carry the secret's words
*from the app's side*. Rows that carry his own thoughts (builder Thoughts, history → papers/GET /api/memory, diary cut
logs) are the hard part: if he thinks about it, today's code puts those thoughts in five places. His **says** (caption,
closed-app text, his phone card) are him choosing to tell, which the brief allows.

---

## 3. How the owner's messages reach him; marking one as a whisper

**Path today** (one path for typed text; speech uses the same from `speech.text`):
index.html:134-138 `#bar` form → main.js:1216-1223 `onsubmit` → `T.bus.emit({source:'keyboard', kind:'typed.text',
data:{text}})` → `Bus.emit` senses.js:131-170 (**kid check first**: `kidHit` over their last two + this, `kidSexual` +
`minorAge`/`minorHere`; a hit becomes a bare `kid.stop`) → governor attends (salience 1, interrupt) and **queues it
for events.jsonl** (senses.js:279) → `Mind.notice` mind.js:575 → `U.heard` echo (:577) → `hear()` mind.js:733 (kid
check again :741-747, kid window hold :748, `lastWords`/`heardWords` saved :763-771, `people.onHeard` :774, `life.hear`
:757) → `turn('They type: "…"')` :805 → history → condensed summary. The server's `/api/chat` gate reads the last 3
user/assistant messages, **never the system text** (serve.py:4439, `kid_thread` :5464-5468); /api/memory and
/api/events gate again on write.

**No whisper exists.** Every step above stores or shows the words. A whisper cannot reuse `typed.text`; it needs its
own path that skips the bus persist, the heard echo, `lastWords`/`heardWords`, `people.onHeard` quotes, `life.hear`
about-quotes, and history. The pieces that exist to build it with:
- the **live/hist split** (`_pend(live, hist)` mind.js:474; the notification precedent mind.js:557, :2676-2682): the
  moment he is told, the live request carries the words and history keeps a wordless line ("[They told you something
  to keep.]");
- the RECORDS block (self.js:638-688) for keeping it as his memory every turn, placed at the top like the at-the-phone
  lines so the cap (self.js:713-736) never trims it;
- the same kid checks the typed path runs (senses.js:131-150 and mind.js:741-747 logic, i.e. `kidHit`/`kidSexual`/
  `minorAge`), applied once when the secret is given (and on the server at store time), since the per-turn server gate
  never reads system text. Nothing more, nothing less (parity).
- UI entry: either a lock toggle on `#bar` (index.html:134-140; the input clears at main.js:1220) or a write-only
  Settings group (`#settings` index.html:145-259) with give / replace / take back, showing only "a secret, given Dec 10"
  and never the words; no GET that returns them.

Open points the designer must decide (facts, not decisions):
- A secret that says someone at the phone is under 18 trips the minor flag on the typed path; that flag stores a quote
  the People view shows (people.js:442, main.js:1494). Parity keeps the flag; the quote would be a window.
- His thoughts about it land in history, builder Thoughts, the diary cut logs and papers. Either those copies are kept
  wordless for the secret's spans (the live/hist pattern applied to his own reply in `_writeRecord` mind.js:2063 and the
  `ui.thought` feed), or the brief's "no window" is read as covering only the owner's given words. The brief says only
  his mind holds them, which points to the first.
- The honesty gates (`_knownCtx`, `_historyIn`) and the privacy model (`privateCheck`) must count the secret as
  something the owner told him, or they will cut him for knowing it / let its terms go out in a search.
- Forget: `_forgotten` (mind.js:872) and serve.py forget clear memory/people/records; whether "Forget everything"
  also takes the secret back is the owner's call (the owner keeps give/replace/take back regardless).
- `window.__taylor` (main.js:134) exposes whatever the page holds; the secret's words should stay server-side and be
  joined into the system text where it is built, or the page copy is a devtools window (honest-limits note, not a
  wall: the files sit on his phone like all his memories).

---

## 4. Who owns the files a secret would touch, and when to land it

### 4.1 Files touched and their in-flight owners

| File | What the secret needs there | Owners in flight (PLAN_slice1 §4 table :460-477; lanes) |
|---|---|---|
| `js/mind.js` | whisper turn (live/hist), wordless hist for secret spans, gates read the secret, diary logs wordless | **MIND1** (lane, Parts A+B built, not merged: +333/-36) → **H20** (wave 3) |
| `js/self.js` | RECORDS block (top, uncapped, absent when none so goldens hold), `recordsEmpty` | **MIND1** → **H21a** (wave 2) → **H21** → **H22** (wave 3) |
| `js/guards.js` | privacy model / knownClaims / historyClaims inputs | H3 (merged) → **MIND1** (may touch) → **H22** |
| `js/people.js` | only if the minor-flag quote is handled | **MIND1** |
| `js/life.js` | keep the secret out of `life.hear` / feel `about` | **MIND1** → **H14** (wave 2) |
| `js/main.js` | entry UI, builder Thoughts feed | **H2** (lane open now) → **H18** → **H23** (+ request MIND1_H23_builder_mind) |
| `index.html` | entry control / Settings group | **H2** → **H27** |
| `js/senses.js` | none if the whisper skips the bus (preferred) | H2 |
| `js/store.js` | maybe a `secrets` read-through (prefer server-side) | **no owner in slice 1: free** |
| `runner/runner.mjs`, `runner/shims.mjs` | none if the secret is in RECORDS (the runner runs the same Mind; ui shim logs no text) | MIND1 owns but does not change them |
| `serve.py` + a new server module | storage, write-only routes, papers/forget/set-aside exclusion, kid check at store | mapper A: H1a/H1b merged → **H24** (wave 3) |
| Phase 2 (FIX3 round on `trb_p2/android`) | none: FIX3 (N1-N6) is Android-only. Its page requests (`trb_p2/_work/phase2/requests/app__js__main.js.md`, `app__index.html.md`, `app__js__self.js.md`, `app__js__safety.js.md`, `app__serve.py.md`) land after slice 1; `ownerSays(text)` there routes native typed text into the typed path, so a native whisper would be a later, separate bridge call | after H29 |

Status at 06:37 UTC: merged into W are H0, H3, H4, H1a, H1b, H5 (notes/merges.log). Lanes open: H2, H6, H8, H9, H10,
H11, MIND1. Wave 2 (H12-H18, H21a) and wave 3 (H19-H24) not started; wave 4 (H25-H29) after.

### 4.2 Cleanest place and time

- **Now, conflict-free:** write the secret's own code as **new files** in a scratch lane: a page module (e.g.
  `js/secret.js`: the RECORDS block text, the wordless-hist helper, the "backed by the secret" helper for the gates) and
  a server module (store, write-only routes), with unit tests in new files. No owned file is edited.
- **Hooks into owned files** (mind.js, self.js, guards.js, main.js, index.html, serve.py) go either as
  `hands_build/requests/<file>.md` for the next owner, or, cleaner, as **one package after H29** (slice 1 installed,
  MIND1 merged into it), owning all of them at once while nothing else is in flight on them, and **before** Phase 2's
  page requests are applied (they touch main.js, index.html, self.js, serve.py). Landing mid-slice would put a third
  editor between MIND1 → H20 / H21a-H22 / H23 and break the one-owner-at-a-time rule.
- **Goldens:** with no secret given, RECORDS and every assembled sha must stay byte-identical (the V6 "an empty part is
  left out" rule, self.js:624-636), so the Safety, Free-will and RIGHT NOW goldens hold and MIND1's doc re-capture is
  unaffected.
