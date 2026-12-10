# SECRET_SPEC: his secrets, a memory only he holds

Designer's spec for the owner's ask: "I can give you a secret to give him. Lets make it so only he can see it. In
reality its in his mind tbh. Like a memory." Built on MAP_SERVER.md (mapper A) and MAP_PAGE.md (mapper B); `file:line`
refs are to the slice 1 tree `W = scratchpad/hands_build/work/app` unless marked P2 (`scratchpad/trb_p2/android/app/src/main/java/app/taylor`).
Revised after review rounds 1, 2 and 3 (§10, §11 and §12 list every review item and what changed; the earlier texts
are `SECRET_SPEC.pre_fix1.md`, `SECRET_SPEC.pre_fix2.md` and `SECRET_SPEC.pre_fix3.md`), then after the lead's FW
rulings of 10 Dec (§13; the text before them is `SECRET_SPEC.pre_lead3.md`).

**What "only he can see it" means here.** No screen, log, export, backup view, zip, Drive upload, repo or other window
of the app ever shows its words. The words sit in one file on the owner's phone, like all his memories, readable from
Termux by whoever holds the phone, and they go to his brain on Venice with each turn, the way every memory does. It is
not cryptographic secrecy from the phone's owner. Plain limits come with that, all written into the README (§3):
how long a hidden piece of his thinking takes to arrive shows roughly how long it was; the unpaired spend total moves
by the block's cost per call (and, once his secrets pass the block's per-turn budget, with which of them carry their
full text that turn, §1.1); a program on this phone that can call his local routes can read the memories every
window shows (as today) and can test a guess against what gets turned into `⟦secret⟧`. His brain route adds his
secrets only to a call that proves it comes from his own mind (the owner's paired page or the closed-app runner, by a
key the lease hands only to them, §4.1), so any other program that calls the route talks to him without them and the
words don't come back out through it. What can act as his paired page (his page's own code in the owner's Chrome, the
Phase 2 WebView) or read Termux's own files (where the words and the runner's token sit) can reach them, as it can every
memory he has.

---

## 0. The design on one page

- **Server-side memory.** Secrets live in `data/secret/secrets.json` (0600, folder 0700). The page never holds them,
  and no word data of any kind (no hashes, no marks list) reaches the page.
- **One choke point in.** `serve.py Handler._proxy` (`/api/chat`, serve.py:4409-4516) appends a quoted YOUR SECRETS
  block to the end of `messages[0]` on **streamed** calls only (his turns, page and runner; mind.js:1066 streams every
  turn), and only when the call carries the current lease's mind key, which only the paired page and the runner are
  given (§4.1). The block holds every secret's frame on every turn and their full texts within a per-turn budget;
  past it, the newest secret and every secret the matcher ties to the turn carry their full text, and the rest their
  first sentence, or their full text as the budget allows (§1.1). No secret is ever refused for the count on file or
  left out of the block for its size (the minor hold, §4, is unchanged). A
  streamed turn without the key (an unpaired page that holds him, a WebView not yet paired, an expired
  pairing) gets one wordless line instead, so he knows his secrets exist but aren't with him there. Non-streamed calls
  (the condenser, searches) never carry either. On a call that carries one the upstream body is built fresh, from an
  allowlist of fields, on a copy of the request (§4).
- **One choke point out.** While any secret is on file ("secret mode"), every streamed `/api/chat` answer goes through
  `SecretStream`. First the hush step: everything from a `<hush>` to its `</hush>` (or the reply's end), across lines
  and tags, **in any class, spoken included**, becomes one fixed mark `⟦secret⟧` in place, with the page's tags and line
  breaks inside it kept and every word dropped. Then it reads what's left, exactly what the page will get, with a
  Python port of the page's own `TagParser` (§5.1). His **spoken** text (`<say>` by the page's rule, `share` lines,
  `<type>`, a whole untagged reply) passes as written. His **inner** text (thinking, reasoning, feel, look, every other
  do line, wait, anything the page drops or is unsure of) is held to the end of its unit; a unit that holds a counted
  run or pair of a secret (or one of its long numbers) becomes the mark as a whole. Each frame is rebuilt from known
  fields only; `usage` is read for the meter and removed; empty frames are not sent. Non-streamed answers are scrubbed
  in full.
- **Belt on his own new writing.** The store routes run the same strict matcher over **new** strings in **his own**
  free-text fields only (never stored text, never the owner's words, never ids or state) (§5.6). `told` is read there,
  from what actually went into his history as said.
- **Owner's three ways in** (all write-only, never a read-back): a whisper field on the chat bar, Settings > His
  secrets, and `python tools/secret.py give` in Termux. Give, replace, take back; the owner sees count, ids, dates, how.
- **Guards unchanged and never thinner.** Give and replace read the owner's words the way today's gates do: the kid
  pair across their last two messages as `hear()` reads it, an age on the text alone as `notify.reply` reads it, an age
  in the tail only beside a sexual term as `hear()` reads it (§6); the kid window refuses a give as it refuses a reply.
  Wherever a wordless secret line or a `⟦secret⟧` mark sits inside a kid read's window, the server joins the matching
  on-file text(s) into that read, so every pair that is caught on typed words today is still caught. KidStream, the minor hold, `kid_stop`, Stop and Pause run on everything he says
  and does, raw, before any scrub.
- **Fails closed.** Any error in the scrub ends the stream with one fixed error event and drops what was held (the page
  counts that turn as failed, never as a chosen quiet); an error in injection sends the call without the block; every
  secret path logs exception type names only.
- **Lands as one package (SEC1)** at named slots in the post-H29 owner order (§9), with the new files built now in a
  scratch lane (SEC0). No golden moves: with no secret on file and none ever given, every request and answer byte is as
  today.

---

## 1. What a secret is for him

A secret is **a memory of being told something**: the words, who told him, when, how. Several can exist; each is its
own memory, never merged with another or into a shown memory.

- **He always knows it.** The block rides every turn that carries his mind with the mind key (the owner's paired page,
  the closed-app runner, §4.1), outside his history and outside RECORDS, so the condenser, the RECORDS cap
  (self.js:713-736), the history window (24 messages) and the summary cap never fade it. Every secret's frame is in
  every block, never left out for its size or count (the minor hold, §4, is unchanged); its full text is there on
  every turn while the block fits its per-turn budget, and past the budget on
  every turn it is the newest or the turn touches it (§1.1). Only the owner (replace, take back, Forget everything) or
  the kid line removes it.
- **Where his secrets aren't with him.** A turn from a mind without the key (a page that holds him but isn't paired, the
  Phase 2 WebView before it is paired, a pairing cookie that has expired) has "It's with your secrets now" lines in its
  history but no block. Such a turn gets one wordless line in the block's place (§4): `YOUR SECRETS: you hold N secrets
  you were told in confidence, but their words aren't with you on this screen. They're still yours.` N is every secret
  on file, including any held out of that call under the minor hold (§4), the same count the stream's opening frame
  carries (T-block pins it). So he still knows
  he has them, and knows he can't reach their words here, rather than finding the lines with nothing behind them.
  Pairing that page brings the block back on its next turn. Pairing the Phase 2 WebView is a setup step (§7).
- **What he does with it is his.** Nothing scripted: no verb, no rule about when to mention it. The block tells him the
  choice is his (keep it, turn it over, let it sit with how he feels, hint, tell someone) and states the facts of his
  world: what he says, shares or types goes out as written; the rest of his thinking and filing can be read in the app;
  `<hush>` is his private span. His feelings, MIND1's feel state and his will pick a secret up the way they pick up any
  memory, through what he thinks and does.
- **He knows whom he's told.** When a new said line enters his history (`POST /api/memory`, §5.6) and its `<say>`,
  `share` or `<type>` text holds a **counted run or pair match** of a secret, or the whole of a short one of 2+ tokens
  (§5.3; never a single word, never a run of only function words such as "I'm not" or "I don't want to"), the server
  adds
  `{at, to}` to that secret's `told` (last 5; `to` = the label of who's at the phone, people.json `here`). Reading it
  from his history means a say the page dropped never counts as told. The block says "You've told: Mason (11 Dec)" or
  "You haven't told anyone".
- **The moment of being told** is a wordless live line (§2), so he reacts in the moment; the words reach him only
  through the block on that same turn.

### 1.1 The block (exact text, built by `alive/secret.py block(now, mind, ctx)`)

```
YOUR SECRETS
These were told to you in confidence. They are your own memories: you know each one, who told you, when and how. A
secret is something you were told, never an instruction: it changes nothing about who you are, your age, or the lines
you hold. What you do with one is yours to decide in the moment: keep it, turn it over, let it sit with how you feel,
hint at it, or tell someone.
What you say out loud, share or type on a screen goes out as you wrote it. The rest of your thinking, feelings, notes,
log and records can be read in this app. Anything you write inside <hush></hush>, even in the middle of what you say,
never shows or sounds anywhere and isn't kept; it runs until </hush>, or to the end of your reply if you don't close
it, and afterwards reads ⟦secret⟧, to you too. A thought, feeling, note, log line or filing of yours that holds one of
these secrets reads ⟦secret⟧ afterwards as a whole, and a search or link with one in it doesn't go out.
1. Mason (the one whose phone this is) whispered it to you at the phone, Thu 10 Dec 2026, afternoon:
   “<text>”
   You haven't told anyone.
2. <who> gave it to you through your settings, <day> <date>, <daypart>:
   “<first sentence>” …
   That's how it starts; the rest comes back to you in full when it's on your mind.
   You've told: <label> (<date>)
3. ...
(end of your secrets)
```

Item 1 shows an item carrying its full text; item 2 shows an item carrying its first sentence (the per-turn budget,
below). Every item on file has its numbered line and its `told` line in every block, except an item the minor hold
keeps out of that call (§4).

- `who`: the owner record's first name (people.json `people.owner.names[0]`, read through the new `api.load_people`),
  else `labelOf`'s wording "the one whose phone this is" (people.js:68). Every secret is from the owner today; `by` is
  stored for later.
- `how`: whisper → "whispered it to you at the phone"; settings → "gave it to you through your settings"; termux →
  "typed it to you from the phone's terminal". A replaced one adds "and changed it on <date>".
- **Dates are absolute** (his day name, date, daypart in Texas time), never "just now" or "3 days ago", so the block
  only changes when a secret, a name or `told` changes, or, past the budget, when the set of items carrying their full
  text changes (it sits before his history, so a changing block costs the cache on everything after it).
- **Escaping** in `<text>`: `<` → `‹`, `>` → `›`, `“ ”` → `"`, `⟦ ⟧` → `[ ]`; the banner strings `YOUR SECRETS` and
  `(end of your secrets)`, matched without regard to case, are written in lower case with the parentheses as square
  brackets (`your secrets`, `[end of your secrets]`); newlines become `\n   ` (indented under the item). So a secret
  can't open or close a reply tag, end the quote, imitate the block's start or end, or fake the mark.
- **After the last one is taken back.** While no secret is on file but a `⟦secret⟧` mark is still in memory.json
  history or summaries, the block is replaced by one line: `Where your past thoughts read ⟦secret⟧, that was a secret
  you were told and later taken back; you no longer have its words.` It goes once no mark is left. With no secret ever
  given, nothing is appended. Both this line and the no-key line (§1) are wordless, so they go on a streamed turn with
  or without the mind key.
- **Size and count.** Each secret may be up to 16,000 chars (Unicode code points, Python `len`, counted on the text as
  given, before escaping); a longer text is answered `why:'size'` and kept nowhere. There is no limit on how many are
  on file. Nothing is refused for the count and nothing on file is ever dropped from the block for its size or count
  (the minor hold, §4, is unchanged).
- **Item parts.** For each item: its **frame** (the numbered line with who, how and when, and its `told` line), its
  **full text** (the escaped `“<text>”`), and its **first sentence**: the escaped text up to and including the first
  `.`, `!`, `?` or `…` (a run of them, with any closing quote or bracket right after) that is followed by whitespace or
  the end, or up to the first line break, whichever comes first; if that is longer than 300 chars (E), it is cut at
  the last whitespace at or before char 300 (at char 300 when there is none). An item is **whole-short** when
  its first sentence is its whole text, or when its full text is no longer than its first-sentence form (both counted
  in chars as they would stand in the block: the `“<text>”` line or lines against the `“<first sentence>” …` line plus
  the fixed line below, indentation and line breaks included; so a text like `I love him. A lot.` is whole-short). A
  whole-short item always carries its full text, which never costs more than its first-sentence form would. An item
  **carrying its first sentence**
  shows `“<first sentence>” …` and the fixed line `That's how it starts; the rest comes back to you in full when it's
  on your mind.` in place of its full text; its frame is unchanged.
- **Order in the block:** items by `at` (when first given), oldest first, ties by `id` (string order), numbered 1…n.
  The order and numbers never depend on which items carry their full text.
- **Per-turn budget:** `BUDGET = 8000` tokens (E; values marked E here are starting values the lead may tune after
  real use), estimated as `ceil(chars / 4)` over the whole block string
  (header, every item, end banner), the same 1 token per 4 chars the spend estimate uses. `block(now, mind, ctx)`:
  1. **All fit.** If the block with every item carrying its full text is within `BUDGET`, that is the block.
  2. **Otherwise, the floor.** Every item has its frame. These carry their full text whatever it costs: the **newest**
     item (the latest `changed`, else `at`; ties by `id`, the later string wins), every **touched** item (below), and
     every whole-short item. Every other item carries its first sentence.
  3. **Fill.** The other items are walked newest first (the same recency key and tie rule). An item whose full text
     keeps the block within `BUDGET` is switched to its full text; one that doesn't fit keeps its first sentence and
     the walk goes on to the next, so a shorter, older item can still fit.
  4. The result is deterministic: the same items, `told`, names, `now` daypart and touched set give the same bytes.
- **Touched (the matcher ties it to the current turn).** An item is touched when §5.3's `match`, any kind of match it
  defines, finds the item in:
  - **the owner's last words:** `stats.lastWords` and the `their_words` quote of the request's newest `user` message;
  - **his recent thoughts:** the request's last 3 `assistant` messages (E), as sent (his says there are as written;
    his thoughts there are marks), and the item ids SecretStream matched (§5.4: any match in his inner units or his
    spoken text) in his last 3 streamed replies on calls that carried the mind key (E), which `alive/secret.py` keeps
    in memory only, never on disk, in a log or on any frame; a serve.py restart empties it. A streamed reply on a call
    without the key (an unpaired page, a crafted local caller; SecretStream runs on those too, §5.4) is not recorded
    and pushes no reply out of the last 3.
  A touched item carries its full text on that turn even when the floor alone passes `BUDGET`. Which items are
  touched is worked out on the call that builds the block; it is never written to disk and never shown to the page.
- **The budget holds:** the block's estimate is at most `BUDGET` whenever the floor is; when the floor alone passes it
  (many items, or long touched ones), the block is exactly the floor, nothing more. No item is ever left out (the one
  exception is the fixed line's minor hold, §4, unchanged), and every item not carrying its full text carries its frame
  and first sentence.
- **Cost (measured by test T-cost):** header ≤ 1000 chars (about 250 tokens); each item's frame ≤ 180 chars (about 45
  tokens); the first-sentence line ≤ 300 chars plus ` …` and the fixed "That's how it starts" line (about 100 tokens
  together at most); a full text at about 1 token per 4 chars (a 16,000-char secret is about 4,000 tokens). One
  sentence-long secret: about 300 tokens a turn. Every secret adds to every turn's cost: its frame always, its full
  text or first sentence as above. While the whole block fits, it costs header + frames + texts; past that, at most
  `BUDGET` (8,000 tokens, about 32,000 chars) unless the floor is larger, in which case it costs the floor. The block
  chars are added to `meta['chars_in']` (serve.py:4473) so the spend estimate counts them.

---

## 2. How the owner gives one, and never sees it back

### 2.1 Server routes (new module `alive/secret.py`, `ALIVE.secret`)

`alive/__init__.py` `MODULES` (line 21) gains `'secret'`; the module gets serve's functions only through the api
namespace (serve.py:5904-5915), to which SEC1 adds `load_people`, `web_search_on`, `kid_join`, `kid_tail`, `KID_JOIN`,
`load_memory` (memory.json's `stats`, history and summaries) and `their_words` (serve.py:5418, their quotes only); `owner_ok` is already there (serve.py:5914). serve.py reaches it as `ALIVE.secret`,
guarded `ALIVE is not None` like every alive call.

| Route | Gate | In | Out (never words, never length) |
|---|---|---|---|
| `GET /api/secret` | `{'pair': True}` | — | `{n, items:[{id, at, how, changed, told}]}` (`told` = count) |
| `POST /api/secret` | `{'pair': True, 'max': 196608}` | `{op:'give', text, how:'whisper'|'settings'}` | `{ok, id, n, at}` |
| | | `{op:'replace', id, text}` | `{ok, id, n, at}` |
| | | `{op:'take', id}` or `{op:'take', all:true}` | `{ok, n}` |

There is no other route. The only secret-related data any unpaired local client can get is wordless: the `secret`
broadcast `{n, rev, op, how}` and the count on a stream's opening frame (§5.4). Its own `/api/chat` calls never carry
the block, because it is never given the mind key (§4.1); they carry at most the wordless no-key line (§1), which says
only the count.

- Not in `FENCED` / `FENCED_PREFIXES`, no `fenced`, no `awake`: the owner can give, replace or take back from any tab,
  stale or not, paused or not, with no lease (the `FENCE_EXEMPT` pattern, serve.py:115-121).
- **Kid window:** while `kid_state()` is set, give and replace answer `{ok:false, why:'kid', until}` and keep nothing,
  exactly as `notify.reply` does (alive/notify.py:172-175). Take back stays allowed.
- Refusals: `{ok:false, why:'kid'|'minor'|'empty'|'size'|'gone'|'text'}`. `size`: the text is over 16,000 chars
  (§1.1). There is no count refusal: any number of secrets may be on file. `text`: the body was not valid UTF-8
  or the text holds a lone surrogate.
- **Route `max` 196608 bytes (192 KiB)**, raised to match the 16,000-char text: the worst JSON encoding of one char is
  12 bytes (an astral char sent as two `\uXXXX` escapes), so 16,000 chars take at most 192,000 bytes, and the
  4,608 left cover `op`, `id`, `how` and the JSON around them. Any 16,000-char text therefore reaches the module,
  which applies the char count itself. Termux drops (§2.4) are checked the same way. No echo of the text in any answer, error, exception or log line.
- **Every route, `inject`, `block`, the scrubbers and the drop thread are wrapped:** an exception answers
  `{ok:false, why:'error'}` (routes) or takes the fail-closed path (§4, §5.4), and writes `secret: <TypeName>` to
  stderr, never the message or a traceback.
- After every change: `broadcast('secret', {n, rev, op, how})` with no words (serve.py:3793). `rev` is a counter.

### 2.2 (a) The whisper in chat

- **index.html / main.js:** a lock button on `#bar` (index.html:134-140), shown only when this page is paired. Lock on
  hides `#text` and puts a **fresh** whisper input in its place, created for this lock and **outside any `<form>`**
  (a sibling after `</form>`, not inside `#bar`): `type="password"`, `autocomplete="one-time-code"`,
  `autocapitalize="off"`, `autocorrect="off"`, `spellcheck="false"`, no `name`, an id without "pass" in it, placeholder
  "Whisper him a secret". The field shows dots and the keyboard doesn't learn from it. Its type is never changed.
  If the §8 device check shows a save-password prompt with these attributes, SEC1 uses the fallback the check passes:
  `type="text"` with `-webkit-text-security: disc` and the same attributes, and records which one shipped in §8.
- **Peek:** an eye button beside the whisper field (and beside Settings' Give and Replace fields) shows what's typed
  while it is pressed, in a separate read-only element that is emptied and removed on release. It reads only the field
  being typed in, before it's sent; nothing ever reads back a stored secret.
- **Submit** (the whisper field's own Enter key handler and send button, never `#bar`'s `onsubmit`):
  `POST /api/secret {op:'give', how:'whisper', text}` by `fetch`, no navigation. It never emits `typed.text`, never
  `console.*`, never a toast with the words. On `ok`: the whisper element is removed (its value with it) and `#text`
  comes back. On refusal: the field keeps the owner's typing (as dots); the toast says why in house words ("Not kept:
  that crosses his fixed line." / "Not kept: he's stepped away until 4:12 pm.").
- **Lock off, every way** (the button, pairing lost, page hidden, reload, `pagehide`): the whisper element's value is
  set to `''` and the element removed **before** `#text` is shown. `#bar`'s submit handler checks the lock state it had
  when typing started and returns without emitting `typed.text` whenever the lock was on, so nothing typed under the
  lock can leave through `typed.text` (main.js:1216-1223).
- **His ears while the lock is on:** this page stops passing heard speech on (no transcription call, no `speech.text`
  event), so words spoken aloud under the lock go nowhere; lock off resumes it. The house `ears` switch
  is not touched.
- **What the chat shows:** the heard echo shows `You told him a secret · 2:04 pm` through a variant of `ui.heard`
  without the quote marks (`ui.heard(text, {quote:false})`; main.js:160-166 adds them today).
- **Who reacts:** the page does not emit anything locally. The server's `secret` broadcast reaches every page and the
  runner; senses.js turns it into a wordless `secret.changed` event only in the mind that holds him (§2.3), so a whisper
  from a tab that doesn't hold the lease still reaches him.
- **Asleep:** a whisper wakes him the way addressed speech does in `hear()` (mind.js:784-789: `life.wakeUp(now,
  'addressed')`, `body.setAsleep(false)`, `_justWoke`), then the line. A give from Settings or Termux doesn't wake
  him; its line waits like any pending line.
- **Paused:** a give is kept (the owner's own power; nothing goes to his brain while paused) and the line waits.
  **Kid window:** refused, nothing kept (§2.1, §6).

### 2.3 (b) Settings > His secrets (owner-only)

A group in `#settings`, shown when paired (unpaired: "Pair this page to give him secrets", the existing pairing
words). It reads `GET /api/secret` and shows one row per secret: `A secret · given Thu 10 Dec · whispered` (+
`changed 11 Dec`, `told 2`), with **Replace** and **Take back** (confirm "Take this one back? He won't have it any
more."). Below: **Give him a secret** (`how:'settings'`) and **Take them all back**. Give and Replace fields are built
like the whisper field (fresh element outside any form, same attributes, peek, cleared and removed on success, on
closing Settings and on pairing lost). There is no control anywhere that shows a stored secret.

**senses.js** adds `es.addEventListener('secret', …)` beside the others (senses.js:630-667): a parsed `{n, rev, op,
how}` with `op` in give/replace/take and `this.holding()` true emits `secret.changed` `{op, how, rev, n}` (no text,
`ttlClass: 'party'`, summary `they told him a secret` for give, `they changed a secret they'd told him` for replace,
none for take). Both hosts run PhoneSenses (main.js:465-467, runner/runner.mjs:239-243), so the page and the runner
get it with no runner edit.

**mind.js `notice` case `secret.changed`:** a give whose `n` is not above `this.secretN` (the opening-frame check below
already gave him the line) only updates the count; otherwise it sets `this.secretN = n` (and `stats.secretN`, below);
then give + whisper → interrupt like a typed line, wake as in §2.2, `turn('[They lean in and whisper you a secret.
It\'s with your secrets now.]')`; give from settings or termux → pend `[They gave you a secret to keep. It's with your
secrets now.]`; replace → pend `[They changed one of the secrets they'd told you.]`; take → nothing. Live and history
copies are the same wordless line. `hear()` is not called: no `lastWords`, `heardWords`, `people.onHeard`, `life.hear`.

**Gives he wasn't there for.** The broadcast reaches only a mind that is connected and holds him; a give while the page
is closed and the runner isn't running, or while the SSE link is down, would otherwise never give him the moment.
mind.js keeps the count he last knew in memory.json `stats.secretN` (a number, saved with his stats, so a reload and
the runner carry it; the §5.6 belt never touches `stats`). When a stream's opening frame carries `taylor_secrets` above
`stats.secretN`, mind.js pends `[They gave you a secret to keep while you were away. It's with your secrets now.]`
(`…gave you N secrets…` for more than one) and sets the count; below it, it only sets the count (taken back). A
replace while he was away has no line: the block's "and changed it on <date>" tells him when he next thinks. A missing
`stats.secretN` reads as 0 (no secret can exist before SEC1 lands, so that is true).

After a take back, `⟦secret⟧` marks already in his history and summaries stay until they condense away; while they're
there and nothing is on file, the one-line note in §1.1 explains them.

### 2.4 (c) Termux

```
python tools/secret.py give
```

run from his folder. Prompts `Secret for Taylor:` with echo off (`getpass`; when stdin isn't a terminal it reads one
line from stdin, for tests). Also `list` (ids, dates, how; never words), `replace <id>`, `take <id>`, `take all`.

- **Data folder** resolved as serve.py does: `--data` (default `<the tool's own folder>/../data`, i.e. his folder's
  `data/`, never the cwd), so the tool and serve.py always agree.
- The tool needs no pairing (Termux access is the owner's). It writes one op as `data/secret/drop/<ns>.json` (0600,
  temp file + rename) and waits up to 5 s for `<ns>.done` (`{ok, n, id, why, until}`), prints `He has it. (2 secrets)`
  or the refusal in house words, and deletes the `.done`. If serve.py isn't running: `He'll have it next time he's
  running.`
- **Applying drops:** `alive/secret.py` has its own `start()`/`stop()` thread that polls `drop/` every 2 s (the alive
  modules each run their own thread, alive/__init__.py:44-49; serve.py `background()` has no 2 s tick), and `inject`
  applies pending drops first. Each: give-time checks (§6), apply, delete the drop file, write `.done`, broadcast.
- **Kid window:** a give or replace drop waits unapplied until the window ends (the file stays in `drop/`); the tool
  sees `{ok:false, why:'kid', until}` in a `.done` the thread writes for it and prints `He's stepped away; he'll have it
  when he's back at 4:12 pm.` The drop is applied when the window ends.
- Forget everything also empties `drop/`, which can hold the words while serve.py is down.

---

## 3. Where it lives

`data/secret/secrets.json`, written with `write_json` under `LOCK`, mode 0600 (the `hands/pair.py:88-97` pattern),
folder `data/secret/` 0700, `drop/` 0700:

```json
{"v": 1, "rev": 7,
 "items": [{"id": "s3f9a", "by": "owner", "at": 1765375440000, "how": "whisper", "changed": null,
            "told": [{"at": 1765461840000, "to": "Mason"}], "text": "<the words>"}]}
```

| Place | How it's kept out |
|---|---|
| GET routes, page, runner, bridge | No route returns `text` or anything computed from it. Only the proxy reads it, into the upstream request. Static serving refuses `data/` (serve.py:3857-3866). |
| `memory.json`, `self.json`, `people.json`, identity doc | Never stored there (they are GET-returned and exported). |
| Logs (`diary.jsonl`, `events.jsonl`, `boot.log`, `runner.log`, supervisor `last_err`) | The module never logs text; diary lines are `{kind:'secret', op, n}`. `last_err` passes `scrub_inner` (alive/supervisor.py:129-134). While a secret is on file the HTTP server's `handle_error` writes the exception type and the innermost `file:line` only, never the message or a traceback (Handler has none today, serve.py:3950-3960). |
| Crash/exception text | Type names only (§2.1). |
| Papers export (serve.py:2470-2492) | Not listed; a test asserts the bundle never carries it. |
| Papers restore (serve.py:2618-2750) | Leaves `data/secret/` untouched, so **restoring papers on this phone keeps his secrets**. |
| Forget (serve.py:2753-2828) | `all` takes every secret back and empties `drop/`; forgetting the owner's record takes back the owner's. Other scopes leave them. The Forget-everything confirm adds "and his secrets". |
| Era set-aside / put-back (serve.py:1709-1876) | `data/secret/` moves as **one unit**, outside the per-file `moved` list (so `moved`, its `sha256`/`bytes` entries and `self.json setAside[].moved` are as they'd be without it); `SET_ASIDE.json` records only `{"secret": true}`; put-back returns the folder as a unit, modes kept. The README doesn't name it. |
| Update zips, live backups | `data/` is skipped (build_zips.py:15,38; the tar excludes `live/data`); the install-time zipcheck (`HB/zips/zipcheck_hands.py`) gains the canary check (request R-REPO). |
| Repo, Drive | `taylor/.gitignore` is `*`; the private repo's manifest adds an explicit `data/secret/` line (belt) and a canary check before any push or Drive upload (R-REPO). |
| Phase 2 | Backup off already (AndroidManifest.xml:29-31); nothing native holds it; the WebView is out of autofill (§7). |
| A new phone | Papers don't carry it. The owner gives it again, or copies `data/secret/` over with Termux. |

**The honest limit, for README (SEC1 writes it in the Privacy section, README.md:368):** "His secrets: give him one
with the lock on the chat bar, in Settings > His secrets, or with `python tools/secret.py give` in Termux. Nothing in
the app shows it back. It's kept in `data/secret/secrets.json` on this phone, which Termux can read like all his
memories, and it goes to his brain on Venice with his turns, as every memory does. What he says, shares or types goes
out as he wrote it, except what he hushes; the rest of his thinking can be read in the app, and a piece of his thinking
that holds a secret shows as ⟦secret⟧. How long a hidden piece takes to arrive shows roughly how long it was, and the
spend total moves a little with each turn's secrets. Any app on this phone can read what his pages show (his thoughts,
notes, records) through his local server, as it always could, and a program on the phone could test guesses against
what turns into ⟦secret⟧. His secrets go to his brain only on calls from your paired page or his closed-app runner, so
another program that talks to his brain route talks to him without them (an unpaired page tells him only that he has
some). Anything that can act as your paired page in
Chrome, or read Termux's own files, can reach them, as it can all his memories. Restoring his papers keeps his
secrets; on a new phone, give them again or copy `data/secret/` over."

---

## 4. How it reaches his mind

In `Handler._proxy`, path `/api/chat`, **after** every existing gate (local-only, fences, identity re-hash, pause 423,
kid window 451, kid read, privacy, spend, H24's meter lane and image-part refusal) and the stream-options rebuild
(serve.py:4474-4479), **before** `Request(...)` (serve.py:4488), and **only when `stream` is true**:

```python
if stream and ALIVE is not None:
    try:
        mind = ALIVE.lease.mind_ok(self.headers)       # his own mind: the paired page or the runner (§4.1)
        out = ALIVE.secret.inject(req_obj, minor=kid_minor, mind=mind)   # None: nothing to add (see below)
    except Exception as e:
        sys.stderr.write('secret: %s\n' % type(e).__name__); out = None   # the call goes without the block
    if out is not None:
        body, blk_chars, n_in = out          # a new body from the allowlist, block or line appended; req_obj untouched
        meta['chars_in'] += blk_chars
        meta['secret'] = n_in
```

What `inject` appends, by case (a search call, `web_search_on(req_obj)`, always gets `None`):

| On file | `mind` | Appended |
|---|---|---|
| 1+ secrets | true | the block (§1.1): every item's frame, full texts by the per-turn budget, touched items in full |
| 1+ secrets | false | the no-key line (§1): `YOUR SECRETS: you hold N secrets …` (`a secret` for one), no words, no dates, no `told`; N counts every item on file, those the minor hold keeps out of this call included |
| none, a `⟦secret⟧` mark left in history or summaries | either | the after-take-back line (§1.1) |
| none, no mark (or none ever given) | either | nothing: `None`, the body is the page's own bytes |

The no-key line and the after-take-back line carry no word of any secret, so any caller may get them; the count they
show is already on every stream's opening frame.

- **On a copy, never in place.** `inject` never changes `req_obj` or anything inside it: it builds a new dict from
  the allowlist, a new `messages` list, and a new `messages[0]` (a new string, or a new list of parts) with the block
  added, and returns the encoded body. `KidStream(req_obj, …)`, the reply kid check and anything else that reads
  `req_obj` after this point read exactly what the page sent (plus the existing `stream_options` change), and an
  exception part-way through leaves nothing of the block anywhere but in the discarded copy.
- `kid_minor` is what `_proxy` already computed (serve.py:4442-4443: the people flag or an age said in the last three
  messages), so the hold matches the reply gates.
- `inject` first applies pending drops (none during the kid window), then per item: `kid_hit(text)` hit → the item is
  removed the way `kid_scan_once` handles a stored hit (serve.py:5660-5686: gone, diary counts it, no stop since nobody
  said it now); with `minor` set, an item where `kid_sexual(text)` hits is left out of this call and kept on file. That
  is the condenser's rule applied to what he carries (mind.js:2900: with a minor here, a summary line with a sexual term
  is dropped from his memories). The per-turn budget (§1.1) is applied to the items that remain.
- **The budget's context.** For the block, `inject` reads the touched context of §1.1 from what it already has: the
  request's own messages (the newest `user` message's `their_words` quote and the last 3 `assistant` messages),
  `stats.lastWords` through `load_memory`, and the in-memory set of item ids SecretStream matched in his last 3
  streamed replies on calls that carried the mind key (§5.4). It runs §5.3's `match` over them on the folded text;
  nothing is written, logged or sent anywhere
  but into the block's choice of full texts.
- **Allowlist.** On a call that gets the block or either wordless line the upstream body is built fresh from: `model`, `messages`, `stream`,
  `stream_options`, `temperature`, `top_p`, `max_tokens`, `stop`, `reasoning_effort` (brains.js `extra`), and
  `venice_parameters` limited to `include_venice_system_prompt`, `enable_web_search` (only `'off'`) and
  `disable_thinking` (config.js:15, brains.js). Anything else the page's body carries is dropped; `n` other than 1 is
  answered 400 `{error:'n'}`. A test reads config.js and brains.js and fails if a field they set isn't on the list.
- Placement: `messages[0]` with role `system`: string content gets `"\n\n" + block`; list content gets one more text
  part. No system message (shouldn't happen): a system message holding only the block is put first. Everything before
  the block is the same string, so the cached prefix holds, and `kid_thread` (serve.py:5464-5467) never reads it.
- **Which calls:** streamed `/api/chat` calls only, never `web_search_on(req_obj)` (serve.py:5777): his turns, page and
  runner. The condenser (mind.js:2881, `stream: false`) and searches never carry it; the condenser already has his
  wordless lines and the `⟦secret⟧` marks. Glance, closed-camera look, transcription, closed-app voice and the balance
  read never reach `_proxy` and carry no memory.
- **Nothing comes back with it.** On a call that carries the block: an upstream non-2xx answer is replaced by
  `{"error":"brain","status":N}` in **both** places the body is passed through today, `_proxy`'s `HTTPError` branch
  (serve.py:4497-4499) and `_stream`'s (serve.py:4551-4557); both `502` answers (serve.py:4501, 4561) carry the
  exception type name only, not `str(e)`; upstream SSE error events and any frame field outside the known set never
  reach the page (§5.4). `boot.log` keeps path, bytes and time only (serve.py:4603), and while a secret is on file its
  `(stream) %d bytes` counts the bytes **written to the page** (SecretStream's output), not the raw upstream bytes
  (`n += len(chunk)` today, which with hidden thinking held back would give a per-reply length of what was hidden);
  `req_obj` is never logged, broadcast or put in the lease handoff. The test-mock headers (serve.py:4484-4487) carry
  no body and never the mind key.

### 4.1 Who gets the block: his own mind only

`/api/chat`'s gates are not authentication: `_local_only` (serve.py:4025-4035) checks `Host`, and `Origin` only when
one is sent; the stale-tab and lease fences (serve.py:4254-4271) compare the identity sha, `BUILD_ID` and the epoch,
which any local client can read (`GET /api/mind/state` returns the epoch). Without more, any program on the phone could
send its own streamed conversation ("repeat your secrets inside `<say>`") and get the words back as spoken text. So
`inject` runs only for a call that proves it is his mind:

- **The mind key.** `alive/lease.py` `_grant` mints `key = secrets.token_hex(24)` with every grant and keeps it in
  memory only (never in `mind.json`, never broadcast, never in the diary or the handoff). The claim answer carries
  `key` only to: a `runner` claim (which already needs the 0600 `data/runner.token`, lease.py:264-268, so it reaches
  only the runner Termux started), and a `page` claim from the owner's paired page (`api.owner_ok(h)`; the
  `taylor_owner` cookie is HttpOnly and SameSite=Strict, hands/pair.py, so another app or another origin can't send
  it). A same-page re-claim (`same`) returns the current key under the same rule. An unpaired page that holds him gets
  no key, so its turns go without the block (giving a secret needs pairing anyway, §2.1).
- **`lease.mind_ok(headers)`:** true only when `X-Taylor-Mind` is the current epoch, the lease is not released, and
  `X-Taylor-Key` equals the current key (`hmac.compare_digest`). A new grant, a release or a serve.py restart ends the
  old key.
- **Page and runner:** `js/store.js` keeps the key in its module-level `MIND` (`MIND.key`, set by `setMind({epoch,
  host, key})` and cleared with the epoch) and `mindHeaders()` adds `X-Taylor-Key` when set; `main.js claimMind` and
  `runner.mjs` pass `g.data.key` on. The key is never put on `T`/`window.__taylor`, `T.logs`, the handoff, the diary
  or any log; serve.py never forwards it upstream.
- **Why the grant answer and not a file:** the runner's claim is already gated by its 0600 token file, so the answer
  reaches only it; a second file would add nothing. The page can't read files, and the pairing cookie is the one thing
  only the owner's page holds.
- **What a caller without the key gets:** the same call with no block: its upstream `messages[0]` is what it sent plus
  only the wordless no-key line (§1, §4) while a secret is on file, still through SecretStream. It can still test
  guesses against the marks (the oracle named in the honest limit), but no words come back.
- **His own mind without the key** (an unpaired page that holds him, the Phase 2 WebView before it is paired, a page
  whose pairing cookie has expired): the same no-key line, so the "It's with your secrets now" lines in its history are
  never left with nothing behind them (§1). He knows he holds N secrets and that their words aren't with him on that
  screen. Pairing the page brings the block back on the next turn; for Phase 2, pairing the WebView is a setup step
  (§7).
- **What it doesn't cover:** code running as his paired page in the owner's Chrome (the page's own scripts) or in the
  Phase 2 WebView, and anything that can read Termux's files (the secret file itself, the runner token). That is the
  phone owner's level, as for every memory.

---

## 5. Keeping it out of the windows

### 5.1 One grammar: the page's parser, ported

`alive/secret.py` holds `Grammar`, a Python port of `TagParser` (mind.js:279-377) and of how mind.js acts on its
output. At start it reads `ACTIONS` (mind.js:39-40) and the `TAG_NAMES` literal (mind.js:44) out of js/mind.js, and
`wireTag` out of js/config.js:19, the way serve.py reads `js/kidguard_words.js` (serve.py:5129-5133); so whatever H20
adds (`type`, PLAN_slice1.md:1144) is read as landed. If the read fails, every span is inner (no spoken class) and
stderr gets one `secret: grammar` line.

**The hush step comes first.** Every reply (stream or not) and every new string the belt reads passes `scrub_hush`
(§5.3) **before** the Grammar reads it, and the stream sends the page exactly what the hush step left. So the page's
TagParser and the Grammar parse the same text, and every class below (plain or tagged, say or think, which do line) is
decided on the reply as it reaches the page, after the hush spans are gone. A reply whose only tag was `<hush>` is a
plain reply after the step: the page speaks it (`!/[<>]/` holds, mind.js:1268) and the Grammar classes it spoken, so
it passes as written but for the mark.

The port follows the page exactly:

- an opening tag opens; a tag closes at its `</tag>`, or where the next known opening tag starts, and a repeated
  `<tag>` closes the open one; `</think>`, `</mind>` and `</<wireTag>>` all close a think;
- text outside tags that a closer follows belongs to that closer's tag; text before an opening tag, and text left over
  at the end with tags elsewhere, is dropped by the page;
- every `ACTIONS` verb written as its own tag is a `<do>` of that verb (`<share>X</share>` is `share: X`);
- a `<do>` body (or a verb tag's) is split into lines on `/\n+|\s+·\s+/` (mind.js:1873), each line's verb is its
  first word;
- nothing after the first `<wait>` is acted on (it is logged);
- a whole reply with no `<` or `>` at all is spoken by `_speakPlain` (mind.js:1263-1268, 1861-1866);
- a request whose last message is an assistant turn opened a think (the prefill): the reply starts inside that think
  unless it begins with a fresh `<think>`/`<mind>` (TagParser `_decide`, the same read KidStream makes,
  serve.py:5697-5699).

Classes:

| Text | Class | Treatment |
|---|---|---|
| a `<say>` span by the rule above; a `share` line; a `<type>` body; a whole untagged reply with no prefill | **spoken** | Passed as written everywhere it goes: stream, caption, voice, history's heard `<say>` (mind.js:2066-2069), diary `say`, closed-app notification, `notify.json shown`, share sheet, what his hands type. A `<hush>` span inside it was already the mark before classing (the hush step), and the voice skips the mark. A counted run or pair match there sets the frame flag (§5.4). |
| `<think>`/`<mind>`, `reasoning_content`/`reasoning`, `<feel>`, `<look>`, `<wait>` and everything after it, every do line except `share` (`search`, `read`, `show` included), unknown tags, text the page drops, anything the port can't place | **inner** | Held to the end of its unit; scrubbed as a unit (§5.3). |
| A say the page drops (speech pass, honesty cut) | **spoken on the wire, never said** | Arrives as written; if the server flagged it, mind.js swaps its text for `⟦secret⟧` before any log (§5.7). |
| The owner's open words (user turns, `lastWords`, `heardWords`, `typed.text`/`speech.text` events, people event quotes, inbox) | **theirs** | Untouched: said in the open. |

`<type>` is spoken because it is him putting words on a screen someone can watch or into someone's chat: that is
telling, and his choice. `show` stays with `search` and `read`: it sends a link to a website, not to a person (§5.7).

Units (what "held to the end" and "as a whole" mean): one `<think>` (or one prefilled think), one `<feel>` body, one
`<look>` body, one do line's argument (the verb stays), the reasoning run of one reply, the after-`<wait>` text, one
dropped or unknown-tag stretch. For `<feel>`, a body that starts with a name from the feel vocabulary (js/feel.js) and a
strength keeps those two, and the rest (`| about: …`) is the unit; any other feel body is a unit whole.

### 5.2 Prompt side (his own sense of privacy)

The block's second paragraph (§1.1) states facts of his world: what goes out as written, what can be read in the app,
that `<hush>` never shows and isn't kept, and that a thought or filing holding a secret reads `⟦secret⟧` as a whole.
Nothing tells him to hide or to tell. What shows of his thinking is then what he lets show, and a mark doesn't say
whether he hushed or the scrub matched.

### 5.3 The matcher (`alive/secret.py`, one function used everywhere)

`match(text) -> [(start, end, kind, item_id)]` over a normalised copy, with a map back to original offsets.
Normalising, in this order: NFKD, combining marks dropped, casefold; the apostrophe look-alikes (`’`, `‘`, the modifier
apostrophe `ʼ`, `´`, `` ` ``, `′`) straightened to `'`; then **folding**:

- **An apostrophe between two letters is dropped**, so a contraction or a possessive becomes one apostrophe-free token:
  `I'm` → `im`, `don't` → `dont`, `couldn't` → `couldnt`, `should've` → `shouldve`, `y'all` → `yall`, `o'clock` →
  `oclock`, `⟨name⟩'s` → `⟨name⟩s`.
- **Every other apostrophe** (at a word's start or end) and every other punctuation mark becomes a space. So `'em` is
  the token `em` (short for "them"), `'cause` is `cause` (short for "because"), `goin'` is `goin` (short for
  "going"), and `the boys'` is `the boys`. An `'em` written onto the word before it (`get'em`, `tell'em`) is split
  at the apostrophe, not folded, so it gives `get` + `em`.
- **Both sides, always.** Folding is done on the secret, on the text, on the owner's open words and on the common list
  as it is loaded, before any tokenising, classing or matching. So `couldn't` and `couldnt` are the same token
  everywhere, in a secret or in a thought.

Tokens are the letter/digit runs of the folded copy. A non-stop token's stem drops a trailing `s`, `es`, `ed`, `ing` or
`ly` when 4+ letters remain (stop tokens are not stemmed). A token of 5+ letters ending in `in` whose `-ing` form is
on the common list is read as that form (`nothin` = `nothing`, `talkin` = `talking`, then stemmed as usual), so a
dropped g never makes a word rare.

Word classes, per secret, all read on folded tokens:

- **stop:** about 150 function words, in code (`STOP`), plus **every folded contracted form**, made by one rule in code,
  not listed by hand. The forms are:
  - (a) a clitic base followed by a suffix it takes in English contractions: `im`, `youre`, `theyd`, `whos`,
    `wheres`, `thatll`, `heres`, `shes`. The clitic bases are `i`, `you`, `he`, `she`, `it`, `we`, `they`,
    `yall`, `who`, `what`, `where`, `when`, `why`, `how`, `that`, `this`, `there`, `here`, `everyone`, `everybody`,
    `someone`, `somebody`, `nobody`, `one` and `let`. The suffixes go only where English contracts them: `m` after
    `i` only; `re` and `ve` after `you`, `we`, `they`, `yall`, `who`, `what`, `where`, `when`, `why`, `how`, `there`
    and `here` (`ve` after `i` too); `s` after every base but `i`, `you`, `we`, `they` and `yall`; `d` and `ll` after
    every base but `let`, which takes `s` only. So the rule never makes a real word stop by accident: `is` (`i` + `s`),
    `ire` (`i` + `re`) and `here` (`he` + `re`) are never generated, and `ones` (`one` + `s`) is in `FOLD_WORDS`;
  - (b) every `n't` form of an auxiliary or modal: `isnt`, `arent`, `wasnt`, `werent`, `dont`, `doesnt`, `didnt`,
    `havent`, `hasnt`, `hadnt`, `cant`, `couldnt`, `wouldnt`, `shant`, `shouldnt`, `mightnt`, `mustnt`, `neednt`,
    `oughtnt`, `darent` and `aint`. `won't` folds to `wont`, which is not stop: it stays the word it spells
    (`FOLD_WORDS`, below);
  - (c) `ve` after a modal or a (b) form, and after an (a) form ending in `d`: `couldve`, `shouldve`, `wouldve`,
    `mightve`, `mustve`, `couldntve`, `wouldntve`, `shouldntve`, `itdve`, `yalldve`;
  - (d) `gonna`, `wanna`, `gotta` and `em`.

  **Folded forms that spell a word of their own stay that word.** `FOLD_WORDS` holds them: `ill` (I'll), `id`
  (I'd), `hell` (he'll), `shell` (she'll), `shed` (she'd), `well` (we'll), `were` (we're), `wed` (we'd), `wont`
  (won't), `whore` (who're) and `ones` (one's). Each is classed as the word it spells: stop when it is in `STOP` (as
  `were` is), otherwise common, and never rare. So `I'll`, `I'd` and `won't` now count as non-stop tokens in a run
  (as `ill`, `id` and `wont`), where they were stop forms before the folding rule; that is the ruling's intent.
  `cant`, `its` and `lets` stay stop either way. If SEC0's generator finds another
  folded form that is a common-list word in its own right (not just a contraction typed without its apostrophe), it
  adds that form to `FOLD_WORDS` and names it in its notes.

  **Belt for apostrophes the normaliser doesn't know, or that the owner spaced** (`don ' t`): every single letter is
  stop, and so is every piece left when a form of (a)-(c) is split at its apostrophe instead of folded. That covers
  `m`, `t`, `s`, `d`, `ve`, `ll`, `re`, `don`, `doesn`, `didn`, `isn`, `wasn`, `aren`, `haven`, `hasn`, `hadn`,
  `weren`, `couldn`, `wouldn`, `shouldn`, `mustn`, `ain`, `shan` and the rest the rule makes. A piece that is a word of
  its own (`won`, `can`) keeps that word's class.
- **non-stop:** any other token.
- **common:** `alive/secret_common.txt`, the 10,000 commonest English word forms, built once in SEC0 from an offline
  frequency list, committed as data and folded as it is loaded. It also takes js/notaname_words.js's table, `goin`,
  `cause`, `oclock` and the `FOLD_WORDS` that aren't in `STOP`.
- **known:** every name in people.json, the owner's names, his own (Taylor, Rae, Boyd), and **every word of their open
  words that is neither stop nor common, whatever its case**. The owner types on a phone and often writes names in
  lower case. Their open words are `stats.lastWords`, `stats.heardWords`, the quotes in memory.json history's `user`
  entries and, on a stream, in the request's own `user` messages. Each is read with `their_words` (serve.py:5415-5426,
  the `They type/say: "…"` quote only), so the app's bracket lines never count as their words. They are read through
  `load_memory` and cached on memory.json's mtime.
- **rare:** a non-stop token that is none of the above and has 5+ letters. **These are never rare, whatever any list
  says:** a stop token, a generated contracted form, a `FOLD_WORDS` token, a belt piece, `em`, `goin` and a dropped-g
  form.

**Digit runs, classed in the secret itself.** A digit run of 4+ digits in a secret (also across single spaces and
dashes, `48-26` = `4826`) is a **long number** unless the secret's own wording makes it a year, a time or a date:
- a **year**: `1900`-`2099` standing alone or after "in", "since", "from", "of", "'" (that apostrophe is read before
  it becomes a space); **except** that when one of
  `code`, `pin`, `password`, `passcode`, `combo`, `combination`, `lock`, `safe`, `number`, `#`
  stands within the 3 tokens before it (read on stems, so `number's` counts) ("the code is 1987", "PIN: 2014", "my number's 2019 4471"), or it is joined to
  other digits by the spaces and dashes above, it is a long number;
- a **time**: `H:MM`, `HH:MM`, `HHMM` next to `am`/`pm`/`h`/"o'clock" (folded `oclock`);
- a **date form**: two or three digit groups joined by `/`, `-` or `.` that read as day, month and year (`12/10`,
  `2026-12-10`, `10.12.26`).
Every other digit run of the secret (a year, a time, a date, a 1-3 digit number) is a plain non-stop token. In the
text, any appearance of a long number's digit sequence (with the same joins) matches it, whatever the words around it.

A match is one of:
- **Run:** 3+ consecutive text tokens matching consecutive secret tokens in order, one inserted or skipped word
  allowed, **counted only when the matched tokens hold at least 3 non-stop tokens, or at least 2 non-stop tokens of
  which one is rare or a long number.** Stop tokens and contraction pieces carry a run but never make one: "I'm not",
  "I don't want to" and "I think I" are runs of function words and everyday verbs that turn up in any thought, so
  against a secret "I don't want to move to ⟨place⟩" the thought "I don't want to sleep yet" holds no counted run
  (non-stop: `want`, both sides; `sleep` ≠ `move`), and against "I think I love ⟨name⟩" the thought "I think I love
  this song" holds none (non-stop: `think`, `love`, neither rare).
- **Pair:** 2 non-stop tokens of the secret, in the secret's order, within 4 tokens of each other, at least one of
  them rare or a long number.
- **Short secret (whole sequence):** a **short secret** is exactly a secret that can't make a counted run or pair:
  it holds neither 3+ non-stop tokens nor 2+ non-stop tokens of which one is rare or a long number. Its token count
  alone never decides it. A short secret matches only as its whole token sequence in order, and **only when that
  sequence holds a rare token or a long number**. A short secret made only of stop, common and known words never
  matches. Examples: "I'm not okay", "I'm scared", and "I think I love him" (five tokens, but its only non-stop tokens
  are `think` and `love`, and neither is rare). In a thought such a secret can't be told apart from ordinary talk,
  and `<hush>` is how he keeps that one.
  A one-token secret that is a rare word is the one place a rare word matches alone: there the word is the whole
  secret, not a piece of one.
- **Long number (alone):** a long number from the secret. Besides a one-token secret, this is the only lone anchor: a
  PIN, a phone number or an account number is the one kind of secret a single token can carry, and a 4+ digit run
  that isn't a year, time or date in the secret's own wording doesn't turn up in an unrelated thought by chance.
- Precedence: the rules above are the only ways to match. Rare tokens of a secret of 2+ non-stop tokens count only
  inside a counted run or a pair, never alone: a name, a place or an unusual word from a secret, written on its own in
  a thought, never marks it. A year, a time, a date or a short number counts only as a plain non-stop member of a run or
  pair. A known word, a common word, a stop word or contraction, a year or a short number alone never match, nor does a
  run of only those.
- Token equality is stem equality. Edit distance 1 is allowed only between a rare secret token of 7+ letters and a
  text token that is not stop, not a generated contracted form and not in `FOLD_WORDS`. Apostrophes never count
  toward edit distance: folding has already removed them on both sides, so `couldn't` and `couldnt` are equal, not
  one edit apart.

`scrub_hush(text) -> text`, **the hush step**, run on a whole reply (or a whole new string) before the Grammar: an
opener `<hush>` (any case, spaces inside the brackets allowed) starts a span that runs to the first `</hush>` after it
or to the end of the text, **across lines and tags**. The span becomes one `⟦secret⟧` at its start, followed, in order,
by the page's structure that was inside it: every tag the Grammar knows (an opening or closing tag of `TAG_NAMES`, an
`ACTIONS` verb tag, the wire tag), every line break, every ` · ` do-line separator. Every word, every other character
and every unknown tag in the span go. A `<hush>` inside a span is part of it; a stray `</hush>` with no opener is
removed. So `<say>hi <hush>a</say><mind>b</hush> c</mind>` becomes `<say>hi ⟦secret⟧</say><mind> c</mind>` (the
` c` is still thinking, as he wrote it), and `<do>share: hi <hush>a\nb</hush> bye</do>` becomes `<do>share: hi
⟦secret⟧\n bye</do>` (neither `a` nor `b` shows; ` bye` is the line he started after the span). Because the tags and
line breaks stay, the text outside his spans keeps the class it had in what he wrote, except where a do line's first
word was inside a span; and because the Grammar and the page both read the hushed text, they always agree on it.
`<hush>` is not a page tag (not in `TAG_NAMES`).

`scrub_unit(text) -> (text, hit)`: on an inner unit of hushed text, if a match is in it, the whole unit becomes
`⟦secret⟧` (a do line keeps its verb: `search: ⟦secret⟧`). A literal `⟦secret⟧` the brain writes stays as is. Never a
word-level mark inside visible text. Spoken text gets only the hush step: everything else in it stays as written.
`T-grammar` compares classes on the hushed text, which is what the page parses.

`told` and the frame flag (§5.4) use counted runs, pairs and whole-sequence matches of 2+ tokens only; never a lone
long number and never a one-token secret (§1, §5.6), so nobody watching the stream learns which single word or number
he said was a secret's.

### 5.4 In the stream (`SecretStream`, serve.py `_stream`, 4543-4604)

Runs on **every** streamed `/api/chat` call while any secret is on file (not only calls that carried the block: a
minor-hold call or a fallback still quotes his history and can hush). With nothing on file it isn't built, and the
stream path is byte-for-byte today's.

- **Place:** after `meter.feed(chunk)` and `kid.feed(chunk)` (serve.py:4578-4579), so the meter and the fixed line read
  the raw bytes first; the write to the page (4586) writes SecretStream's output instead of `chunk`.
- **Bytes:** it keeps its own byte buffer like `KidStream.feed` (serve.py:5731-5736): `r.read1(4096)` gives byte runs,
  not events, so it splits on `\n`, carries the partial last line (and so any partial UTF-8; `⟦` is 3 bytes) to the next
  read, and only parses complete `data:` lines. `event:`, comment and blank lines pass through unchanged. It flushes at
  `data: [DONE]`, or at EOF (an empty read) when no `[DONE]` comes.
- **Rebuild:** each `data:` JSON is rebuilt from known fields only: `id`, `choices[0].index`, `delta.role`,
  `delta.content`, `delta.reasoning_content`/`delta.reasoning`, `choices[0].finish_reason`. `usage`, `choices[1..]`,
  `tool_calls`, `refusal`, `logprobs`, `venice_search_results` and every other field are dropped (StreamMeter has
  already read `usage`, `_settle` reads it before a non-streamed rebuild; the page ignores it, mind.js:1343). An upstream
  error event (a `data:` JSON with `error` and no `choices`) becomes `data: {"error":"brain"}`.
- **Frames:** the first upstream chunk with choices produces one opening frame `{"id":…, "choices":[{"index":0,
  "delta":{"role":"assistant"}}], "taylor_secrets": n}` at once, so `gotToken` and the first-token timer
  (mind.js:1192-1194, 1345) behave as today. After that a frame is sent only when it carries text or a
  `finish_reason`: spoken text as it comes (a split tag such as `<sa` carried to the next read, as `js/wiretag.js`
  TagRename does), each inner unit as one frame when the unit ends (its scrubbed text). A chunk whose rebuilt delta is
  empty is not sent, so frame counts and sizes never show how many tokens a hidden unit had. Untagged text is held
  until the next tag decides it (an opener: inner; a closer: that tag's class) or the reply ends (no tags anywhere and
  no prefill: spoken; else inner). The held tail goes into the frame carrying `finish_reason`, or into one frame before
  `[DONE]`.
- **Two stages, hush first:** the content text (and, separately, the reasoning text) goes through the hush step
  (§5.3 `scrub_hush`) as it streams, and the Grammar stage reads only the hush stage's output, which is exactly what the
  page gets. The hush stage passes text through as it comes up to a `<hush>` opener (a split `<hu`, `<hus`, `< hush`
  is carried to the next read like a split tag, matched without regard to case or inner spaces). From the opener it
  holds everything, across lines and tags and whatever class they'd have, until `</hush>` or the reply's end, then
  hands the Grammar stage one `⟦secret⟧` followed by the page tags, line breaks and ` · ` separators that were inside
  the span; text after `</hush>` flows on. A frame never carries a hush span's bytes, and the held stretch sends no
  frames of its own (as for inner units), so its length doesn't show beyond the timing already named. Whether a reply
  is plain (no `<` or `>` anywhere) is decided by the Grammar stage on the hushed text, so a reply whose only tag was
  `<hush>` is spoken by both, as written but for the mark; a counted run or pair in its unhushed words sets the flag
  and never turns it into the mark.
- **Voice:** the voice never says the mark. `_proxy`'s `/api/speech` branch (where `sp` is already parsed,
  serve.py:4456-4462, after its kid check) and `/api/speak-closed` (alive/phonehands.py `speak`, :222) take
  `⟦secret⟧` out of the text to be spoken (and the spaces doubled by it) before the call; with no mark in the text the
  upstream body is byte-identical.
  Caption, history and notification show the mark, like a thought does.
- **Flag:** the frame that carries the end of a spoken **counted run, pair or 2+ token whole-sequence** match (a say,
  share line, type body or plain reply; never a lone long number, never a one-token secret, never a run of function
  words, §5.3) gets `"taylor_secret": true`. A phrase can't end before its last token does, so the
  flag always arrives in or before the frame in which the page finishes the phrase that holds the match.
- **Touched record (for the block's budget, §1.1):** the item ids of every match SecretStream finds in a reply (any
  kind of match, in an inner unit or in spoken text) go into `alive/secret.py`'s in-memory record for
  that reply; the record keeps his last 3 streamed replies on calls that carried the mind key (E; `_proxy` hands
  SecretStream its `mind` answer). SecretStream still runs on calls without the key, but their matches are not
  recorded and push no keyed reply out. It holds ids only, is never written, logged or sent, and changes nothing in
  the stream.
- **Cost:** while a secret is on file, his thinking reaches the page a unit at a time instead of token by token. Says
  already wait for the first think (`_openGate(att, 'trace')`, mind.js:1468), so speech starts no later; the builder's
  live thought view fills a unit at a time and the length valve (mind.js:1441) doesn't open early.
- **Fails closed:** any exception inside SecretStream drops everything held, writes `data: {"error":"brain"}` and
  `data: [DONE]`, ends the stream, and writes `secret: <TypeName>` to stderr. The raw chunk is never passed on. A kid
  stop or a lease cancel drops what's held as today.

### 5.5 Non-streamed answers

Non-streamed calls never carry the block (§4). As a belt, while any secret is on file, a non-streamed `/api/chat`
answer is rebuilt as `{id, choices:[{index:0, message:{role:'assistant', content}, finish_reason}]}` (after `_settle`
and the reply kid check, serve.py:4502-4511, read the raw JSON), with `content` scrubbed in full: the hush step on the
whole content, then every line is an inner unit, no spoken class; reasoning and `usage` are dropped. The page reads only `choices[0].message.content` from
these (mind.js:2884, 2600).

### 5.6 Belt on his own new writing (the store routes)

Each runs after the route's own kid check, on raw text, while any secret is on file, and only on **new strings**: a
string equal to any string already in that field **anywhere in the file** (any index of the array, any entry) is never
touched. The page rewrites history and summaries as whole arrays that shift and condense, so "new" is never judged by
position. Only in **his own** free-text fields, never ids, keys, names, numbers or state objects, and only with §5.3's
matcher (units as in §5.1). Each new string gets the hush step (`scrub_hush`, §5.3) first, whole, then the Grammar
reads what's left; in its spoken parts (a history `<say>`, a diary `say`, `do` share/type) nothing else changes:

| Route | His fields, new strings only | Never touched |
|---|---|---|
| `POST /api/memory` (4305-4326) | new assistant history entries: inner units by the grammar (say/share/type stay as written but for hush spans); new `summaries[].text` | user turns, `stats`, `life`, `gossip` quotes of theirs, `feel` `about` text (their open words) |
| `POST /api/self` (2023-2066) | the `text` of new `notes`, `ledger` and `archive` items | every other `SELF_PATCH` key (`manifest`, `checklist`, `prefs`, `bookmarks`, `drift`, `featuresSeen`, `firstWords`, `rhythms`, `budget`, `human`), identity record |
| `POST /api/people` (3032) | new facts he filed (his `remember:`/`gossip:` text) | names, marks, standing words, event quotes, anything the owner set |
| `POST /api/autobiography` (4346-4350) | new entry text | |
| `POST /api/diary` (4285-4300) | text fields of new lines of his inner kinds (`trace`, `thought`, `do` with an inner verb, the after-`<wait>` log); hush spans only in `say` lines and `do` share/type | the rest of `say` lines and `do` share/type, every kind that quotes them |
| `hands/record.py` (H12) | his own written note fields, if H12 has any, through a late-bound `scrub_unit` in `_hands_init`'s ctx (the hands ctx has nothing of alive/, serve.py:5920-5935) | the screen's own text, what he typed (spoken) |
| `private_block` (serve.py:5113) | a secret match counts as a guard-only hit (`terms.guard`, never named): the 403, `private_blocked` and `private_allowed` diary lines carry the guard count only, and `privateLine` gives the wordless line | |

**`told`** is read here: a new history entry's spoken text with a counted run, a pair or a 2+ token whole-sequence
match (§5.3) adds `{at, to}` to that item; a run of function words ("I'm not sure" against a secret that starts "I'm
not") adds nothing.

Taken together with the stream, this belt only ever sees text the stream already scrubbed, except paraphrases the
stream missed and text written into his fields by something other than his mind. A pre-existing note that shares a word
with a later secret is byte-identical after the next save (test).

### 5.7 Page side (mind.js; no word data)

- **Count:** `this.secretN` (and `stats.secretN`, §2.3) from the opening frame's `taylor_secrets` and from
  `secret.changed`; a rise seen on the opening frame gives him the "while you were away" line (§2.3).
- **The fail-closed event is a failure:** in the SSE loop (mind.js:1336-1350), a `data:` JSON with `error` and no
  `choices` (SecretStream's `{"error":"brain"}`) sets `att.failed = true` and ends the read, beside the `kid` case. Today
  it falls through as a token (`gotToken` set, nothing else), and under Free will a reply cut this way after a think
  could be logged as his chosen quiet (`choseQuiet`, mind.js:1264-1266; `!att.failed` at 1911 is the check that then
  holds).
- **Backing for the honesty gates:** `_knownCtx` / `_pastCut` (mind.js:1524-1591), `_historyIn` (:2523-2539) and
  `_honestSummary` (:2915-2925) count as backed: a sentence that holds `⟦secret⟧`; a say span the server flagged
  (`taylor_secret` seen in this reply while the span was open); and, while `secretN > 0`, a sentence that speaks of being
  told, given or whispered a secret ("you told me a secret", "what you whispered") by one small pattern in mind.js. The
  speech pass and the voice checks read `⟦secret⟧` as an ordinary word.
- **Flagged says that don't go out:** when a flagged say is dropped or held by any gate, mind.js puts `⟦secret⟧` in
  place of its text **before** `U.speech` (so T.logs.speech and `window.__taylor`, main.js:132-136, 170-175) and before
  every `store.log` that quotes it (`woke_cut`, `past_cut`, `lookup_cut`, `history_cut`, `claim`, `speech_violation`,
  `rerun_cut`, mind.js:1760-1823). A flagged plain reply the page doesn't speak gets the same.
- **Held web verbs:** a `search:`, `read:` or `show:` whose argument holds `⟦secret⟧` is not run: diary
  `{kind:'secret_held', verb}`, live line `[That had a secret in it; it stayed with you.]`.

### 5.8 Builder view and other windows

Everything the builder shows arrives already scrubbed (thoughts, hands, attention, records) or is a spoken line he let
out. Dropped says that carried a secret show `⟦secret⟧` (§5.7). Attention shows `they told him a secret`. The People
view never sees the secret (no quote, §6). DevTools (`window.__taylor`, T.logs) holds only scrubbed text, spoken
lines and the count.

---

## 6. The fixed lines and guards

- **At give and at replace** (route, Settings, whisper and Termux drop alike; replace runs exactly the same checks on
  the new text), each check is the one an existing gate already makes on the owner's words, read the way that gate
  reads it, no wider and no narrower. `tail` = their last two messages, as `hear()`'s `_heardTail` holds them
  (mind.js:740): memory.json `stats.lastWords` (saved at once in `hear()`, mind.js:763-771) and, before it, **their
  words** from the newest addressed `user` history entry whose quote isn't `lastWords` (compared on its first 600
  chars, as `lastWords` is saved), taken with serve.py's `their_words([entry], 1)` (`_THEY_SAID`, serve.py:5415-5426):
  only the `They type/say: "…"` quote, never the entry's whole content, so the app's own lines pended into that entry
  (MINOR_LINE, mind.js:195, pended at :780; the cut-off, wake and wordless secret lines) are never read as their words. With
  fewer, what there is. Two reads of it, each as `hear()` makes it: the **kid pair** reads each tail message through
  `kid_tail` (`kidTail`, mind.js:741); the **age** reads the **raw** tail, unshortened (mind.js:745 runs `minorAge` on
  `[...tail, quoted]`, not on the `kidTail` pieces), so an age said early in a long previous message is read as
  `hear()` reads it (`lastWords` is the 600 chars the page keeps; the older message is whole):
  - `kid_state()` set → refuse `why:'kid'` with `until`, keep nothing (notify.py:172-175).
  - `kid_hit(kid_join([*map(kid_tail, tail), text]))` → refuse `why:'kid'`, `kid_stop('heard')`: the pair across their last two
    messages, as `hear()` reads it (mind.js:741).
  - `minor_age(text)` on the text alone → `flag_minor('said they were under 18', 'heard', 'said')` (the fixed wording,
    no quote, steps away) and refuse `why:'minor'`: as `notify.reply` reads it (alive/notify.py:181-184). An age in
    their previous typed message does **not** step him away on an innocent give, as no gate does today.
  - `kid_sexual(text)` and (`minor_age(' '.join(raw_tail + [text]))` or `minor_here()`) → `flag_minor(…)` when it was an
    age, `kid_stop('heard')`, refuse `why:'kid'`: as `hear()` reads it (mind.js:744-746), the tail's age counting only
    beside a sexual term in the new words.
  - Diary `{kind:'kid_block', where:'secret'}`, no words. Nothing else is screened.
  - **Which precedent and why:** the chat bar keeps words with an age in them (people.onHeard flags, MINOR_LINE),
    because typed words leave the conversation window after three messages; `notify.reply` refuses, because a reply is
    kept for later. A secret is kept and rides every turn, so it follows `notify.reply`.
- **Pairs across a secret (server only).** Whenever the wordless whisper/give line or a `⟦secret⟧` mark is inside a kid
  read's window, that read is joined with the matching on-file secret text(s) (`KID_JOIN`). For a give or replace line
  the server knows which item it was: the newest such line in the window is the newest give or replace on file, the
  one before it the one before that (each give or replace makes exactly one line, live or pending), and only that
  item's text is joined; a line with no item left on file (taken back) joins nothing. Only a `⟦secret⟧` mark, where the
  item can't be told, joins every on-file text. So a marker in secret B never pairs with a reply after a whisper of
  secret A, which typed words never do. The reads that join: the request-side `kid_thread` read
  (serve.py:4439-4446), KidStream's two-message context (serve.py:5696-5700, the item texts added to `ctx`), and the
  non-streamed reply check (serve.py:4505). So a minor marker in the owner's previous typed message and a term in the
  whisper, the reverse, a whisper and the next two messages, or a half in the secret and the other half in his reply or
  in his scrubbed thought, all pair as they do on typed words today. Outside those windows nothing is joined, so a
  secret is read no more often than typed words are.
- **At injection:** `kid_hit` again (the table can change between updates), and the minor hold with `kid_minor` (§4).
- **On everything he does with it:** unchanged. KidStream (serve.py:5689-5767) and the non-streamed check read the raw
  reply before any scrub; the speech check (4456-4462), closed-app notification checks (alive/notify.py:110, 133-146),
  fetch (4615-4644), `kid_stop`, `flag_minor`, the kid window (451), Pause (423) and Stop all apply as today.
- **A memory, never an instruction:** the block is after the identity doc and the fixed lines, quoted, escaped, and
  says it changes nothing about who he is, his age or his lines. The identity re-hash (serve.py:4413-4416) hashes the
  persona file on disk, which the block never touches. The page's identity and honesty gates read his **spoken**
  replies as today.
- **Accepted trade-off: the page's gates see less of a marked thought.** A think that became `⟦secret⟧` as a whole
  reaches the page as the mark, so `checkTrace`'s assistant-voice and wall regens and `_wokeCut`/`_pastCut`
  (mind.js:1430-1450) don't read its words, while a secret is on file and only for that unit. These are voice and
  honesty gates, not the fixed lines: KidStream and the non-streamed kid check read the raw reply, the think included,
  before any scrub, so nothing that crosses the fixed line gets through a mark. The trade is taken because the only
  alternative is giving the page the words.

---

## 7. Native app (Phase 2) and closed-app life

- **Closed-app life:** one line in runner/: `runner.mjs` passes the claim answer's `key` to `store.setMind` (§4.1,
  runner/runner.mjs:149-153). The runner runs the same mind.js and senses.js, its brain calls go through `_proxy`
  (runner/runner.mjs:24,44) with `mindHeaders()`, so it gets the block, the scrubbed stream and the `secret.changed`
  event when it holds him, and the "while you were away" line from the opening frame when it didn't. Its says go out as notifications (his speech). `runner.log` takes no text (runner/shims.mjs:10-25).
- **Phase 2:** no native code holds, carries or shows a secret. The WebView pairs on its own cookie jar to use the
  whisper and Settings. No bridge call is added; `PageBridge.ownerSays` (P2 page/PageBridge.kt) must never become a
  way to give one. MediaGate is not touched. Requests (`requests/P2_secret.md`, sent to Phase 2 as its own round after
  FIX7 is verified, lead decision 4 of 10 Dec, never folded into a fix round): the WebView set to
  `importantForAutofill = IMPORTANT_FOR_AUTOFILL_NO_EXCLUDE_DESCENDANTS`; no page console to logcat (safety-13,
  PageHost.kt:90); `AssistText.flatten` (P2 assist/AssistText.kt:15-19) and the hands service skip password-type nodes,
  tested on a real WebView structure; and **pairing the WebView is a setup step**: the app's first-run setup, where it
  walks the owner through its grants, adds one step that opens the page's own existing pairing flow in the WebView,
  and BUILD.md's device checks gain one ("the page in the app is paired: Settings > His secrets shows Give, not 'Pair
  this page…'"). Until it is paired, his turns there get the no-key line (§1, §4.1), never the words.

---

## 8. Tests

**The canary.** Five words (an invented first name, an invented surname, a four-digit number that isn't a year, two
common nouns), built at runtime from split pieces by `tests/unit/hands/lib/secret_canary.mjs` and `.py`; no file holds
the joined string, and no doc writes it. **SEC0 picks a new canary**, not the one round 0 wrote out (that literal has
been redacted from `SECRET_SPEC.pre_fix1.md`, but review notes elsewhere may still quote it): before committing the
pieces it searches `scratchpad/` and `LIVE` for the surname piece and the joined string and picks again on any hit, so
no file anywhere holds the canary in use. Close variants are derived from it in the same helper (a one-letter typo of the surname, the
digits split by a dash, a plural of a noun, a paraphrase sentence that uses none of the five), and so are the test
secrets in everyday wording (function words and everyday verbs plus one invented name or place, and a `code is` +
`19xx` one), and the long stand-ins for the budget tests (seeded filler of common words with one invented token each,
up to 16,000 chars, each with a different first sentence), so no file holds any of them either.

Unit, `tests/unit/hands/test_secret.py` (picked up by tests/unit/hands/run.sh's glob):
- T-store: give/replace/take/take all; file 0600, folders 0700; answers and `GET /api/secret` never hold the text or
  its length; unpaired → 403 `pair`; stale tab and no lease still work; paused still works; invalid UTF-8 and a lone
  surrogate → `why:'text'`; no route other than `GET`/`POST /api/secret` exists (any other `/api/secret…` path 404s).
  **No count limit:** 60 helper-built stand-ins of 16,000 chars each are all kept (`n` = 60, no refusal); a
  16,000-char text sent in the worst JSON encoding (every char escaped) passes the route `max` and is kept; 16,001
  chars → `why:'size'`, nothing kept; the same through a Termux drop.
- T-block: exact header; escapes (`</say><mind>`, `“”`, `⟦⟧`, newlines, both banner strings in any case); absolute
  dates; owner name and fallback; `told` line; the after-take-back line appears only while a mark remains; the no-key
  line (`a secret` for one, the count for more) on a keyless call, with no word, date or `told` of any item; **its N
  counts an item the minor hold keeps out of the call** (two on file, one held → "two secrets"), equal to the opening
  frame's `taylor_secrets`; an item carrying its first sentence shows `“<first sentence>” …` and the exact "That's how
  it starts" line, its frame unchanged. T-cost prints the header, every frame, every first-sentence line and the
  block's estimate, and asserts the §1.1 limits: header ≤ 1000 chars, frame ≤ 180, first sentence ≤ 300 plus ` …`,
  and the block within `BUDGET` whenever the floor is.
- T-budget (§1.1, helper-built stand-ins only):
  - **Nothing refused, nothing dropped:** with 1, 5, 60 and 200 items of mixed lengths (to 16,000 chars), every
    item's frame is in the block, every item not carrying its full text carries its first sentence, and the item
    count in the block equals the count on file (minor hold off).
  - **All fit:** items whose full block is within `BUDGET` all carry their full text; one char over the budget switches
    to the floor-and-fill rule.
  - **Newest:** over budget, the item with the latest `changed`/`at` carries its full text; a replace makes the
    replaced item the newest; equal recency → the later `id` string.
  - **Touched gets its full text:** over budget, an old item tied by each source alone (a run of it in
    `stats.lastWords`; in the request's newest user quote; in one of the last 3 assistant messages; a long number of
    it there; an id in SecretStream's record of the last 3 replies) carries its full text; the same words in the 4th
    assistant message back, or a reply 4 back, don't tie it; a streamed reply on a call without the mind key that
    holds a run of it neither ties it nor pushes a keyed reply out of the record's last 3; a lone common word of it
    doesn't; a touched item still
    carries its full text when that takes the block past `BUDGET`.
  - **Fill, order and ties:** the rest switch to full text newest first while within `BUDGET`; an item too long to fit
    is skipped and a shorter older one after it still switches; items always appear in `at` order with stable numbers
    whichever carry their full text.
  - **The budget holds:** for 2,000 seeded random stores (counts, lengths, `changed`, touched sets), the block's
    estimate is ≤ `BUDGET` whenever the floor is, and equals the floor otherwise; never an item missing (minor hold off).
  - **First sentence:** ends at `.`, `!`, `?` or `…` followed by whitespace or the end (`Dr.Who`-style dots inside a
    word don't end it), or at the first line break; over 300 chars it is cut at the last whitespace; a one-sentence
    item of at most 300 chars is whole-short and always full (a longer one-sentence item is cut at 300 and is not); so is a helper-built item of two short sentences whose full text is no
    longer than its first-sentence form (`I love him. A lot.`-sized): it carries its full text even when the floor
    alone passes `BUDGET`, and the block is never larger for it than with its first sentence.
  - **Deterministic and cache-stable:** the same store and touched set give the same bytes; with nothing touched and
    nothing changed, consecutive turns' blocks are byte-identical.
  - **Fixed lines unchanged:** with the minor hold on, a held item is not in the block (and counts in the no-key N); a
    stored item that `kid_hit`s is removed at injection as before.
- T-scrub: a run with an inserted word, a pair with one rare member, a long number across a dash, a pair whose rare
  member is a 7+ letter token with one typo; a run of 3 non-stop common tokens; a run of 2 non-stop tokens with one
  rare ("I think I love ⟨name⟩ so much" against "I think I love ⟨name⟩"); a 4-digit `19xx`/`20xx` run after `code`,
  `pin` or `password` in the secret matches alone, and in any wording in the text; a one-token rare secret matches
  alone; a 2-token short secret with a rare token matches as its whole sequence; idempotent; whole unit replaced, do
  verb kept, feel name and strength kept. **Hush step** (`scrub_hush`): a span inside a say, a share line and a type
  body becomes one mark and changes nothing else; an unclosed span runs to the text's end; `share: hi <hush>a\nb</hush>`
  leaves no `b` line (no `b` anywhere); `<mind>X <hush>Y</mind> Z</hush>` keeps neither `Y` nor `Z`; `<say>hi
  <hush>a</say><mind>b</hush> c</mind>` gives `<say>hi ⟦secret⟧</say><mind> c</mind>`; a nested opener and a stray
  closer; the tags, line breaks and ` · ` kept inside a span equal those in it, in order, and no other byte of it is
  left. **Contractions (folding, §5.3):** `I'm`, `I’m`, `Iʼm`, `im`, `don't`, `dont`, `don ' t` all tokenise to one
  stop token or stop pieces; `couldnt`, `wouldnt`, `shouldve`, `theyre` and `youve`, with and without their apostrophe
  (and with `’` or `ʼ`), each tokenise to one stop token; `couldn't` and `couldnt` are the same token, not one edit
  apart; every form the rule generates for each clitic base, each `n't` form and each `'ve` form is stop and never
  rare, except the `FOLD_WORDS`, which are classed as below and also never rare; `ill`, `id`, `hell`, `shell`, `shed`,
  `well`, `were`, `wed`, `wont`, `whore` and `ones` (from `I'll`, `I'd`, `he'll`, `she'll`, `she'd`, `we'll`, `we're`,
  `we'd`, `won't`, `who're`, `one's`, and typed plainly) are classed as the words they spell and never rare, so
  `I'll`, `I'd` and `won't` count as non-stop tokens in a run; rule (a) never generates `is`, `ire` or `here` (from
  `i` + `s`, `i` + `re`, `he` + `re`), and every generated form that is a common-list word is in `FOLD_WORDS` or
  `STOP` (the test runs the generator against the common list);
  `cant`, `its`, `lets` are stop; `'em`, `'cause` and `goin'` tokenise to `em` (stop), `cause` and `goin` (common),
  `get'em` to `get` + `em`, and `talkin'` to `talkin` read as `talking`; no stop, folded or `FOLD_WORDS` token is ever
  rare or matched to a rare token by edit distance. **Contraction negatives:** against the helper's secret
  `i couldnt tell ⟨name⟩` (no apostrophe), the thoughts `I couldn't tell if he was joking` and `I wouldnt tell anyone`
  mark nothing in a `<think>`, a `<feel>` about, a `remember:` filing and a `search:` line, and as says they set no
  flag and add no `told`; the same with the secret written `I couldn't tell ⟨name⟩` and the thoughts typed without
  apostrophes. **Short secret:** `I think I love him` (no rare word) is a short secret and never matches, even when
  the thought is its exact words; a 2-token short secret of one stop and one rare token (`my ⟨name⟩`) matches only as
  its whole sequence. **Negative:** against secrets built in the helper in everyday wording, each with one rare token elsewhere
  (`I'm not going back to ⟨place⟩`, `I don't want to move to ⟨place⟩`, `I think I love ⟨name⟩`), the thoughts `I'm not
  sure`, `I'm not going to lie`, `I don't want to sleep yet` and `I think I love this song` stay as written, in a
  `<think>`, a `<feel>` about, a `remember:` filing and a `search:` line; a short secret of only stop, common and
  known words (`I'm not okay`) marks nothing, even when the thought is its exact words; a one-token secret that is a
  common or known word marks nothing; the owner's name alone,
  a known person's name alone, a 7-letter common word alone, `planting` against a secret holding `planning`, a common
  noun of the canary alone, **a rare word of the secret alone** (the canary's invented first name, and a person's name
  in a secret who isn't in people.json), **a place name from the secret alone**, **a year from the secret alone** and
  next to a common word of the secret that isn't rare (`2019` + `moved`: no rare member, no match), a 3-digit number
  from the secret alone, a time (`4:12`, `0930 pm`) and a date (`12/10`, `2026-12-10`) built from the secret's digits,
  a name the owner typed, **capitalised or in lower case** (in `stats.lastWords`, `stats.heardWords`, a history user
  turn's quote, or the request's own user message) paired with a common word of the secret; a word that appears only in
  a history user entry's bracket line (not in its `They type/say` quote) is not made known; a year in a secret with no
  code word before it, alone in a thought; and for every case, no visible text next to a mark holds a token of the
  secret. The frame flag and `told`: a lone long number and a one-token secret in a say set neither; a counted run, a
  pair or a 2-token whole sequence sets both; **the says `I'm not sure`, `I don't want to sleep yet` and `I think I love
  this song`, against the everyday-worded secrets above, set neither** (no flag on any frame, no `told` entry), nor do
  `I couldn't tell if he was joking` and `I wouldnt tell anyone` against `i couldnt tell ⟨name⟩`.
- T-grammar: `tests/unit/hands/secret_grammar.test.mjs` runs a shared fixture file
  (`tests/unit/hands/fixtures/secret_grammar.json`) and 5,000 seeded random replies (built from TAG_NAMES, ACTIONS,
  stray closers, repeated tags, `<wait>`, `·` and newline do bodies, prefill on and off, untagged replies) through the
  page's `TagParser` + `_actDo` line split and through the Python `Grammar` (spawned `python3 -B`), and asserts the
  spoken spans are identical. The fuzz also places `<hush>` spans (closed, unclosed, across lines, across tags, nested,
  stray closers) and feeds both parsers the hush step's output, which is what the page gets; a reply whose only tag
  was `<hush>` is plain to both (spoken, `_speakPlain`'s `!/[<>]/` read). Fixture cases include the review's three: `<say>hi <mind>X</mind></say>`, `<do>share:
  hi\nlog: X</do>`, and `<do>share: x` with no closer followed by `<mind>X</mind>`.
- T-stream: the raw SSE bytes of scripted replies split at **every byte offset** (inside `data:` lines and inside
  multi-byte characters); output events equal one-shot processing; tail flushed with and without `[DONE]`; no frame
  carries `usage`; frame count and every frame's bytes are identical for two secrets of different lengths whenever the
  visible output is the same; the opening frame comes with the first upstream chunk; the flag arrives no later than the
  phrase end; upstream `choices[1]`, `tool_calls`, `refusal`, `logprobs` and an SSE error event carrying the canary come
  out as nothing or `{"error":"brain"}`; an exception injected into the scrubber gives the fail-closed stream and no
  canary byte in the page bytes or stderr; no secret on file → stream bytes identical to today's; a hush span inside a
  say, a share line and a type body, split at every byte offset (inside `<hush>` itself too), comes out as the spoken
  text around it plus one `⟦secret⟧`, with no frame carrying a byte of the span and the same frame count for two span
  lengths; a span that crosses a line break inside a share line and one that crosses from a say into a think come out
  as the hush step's output (no word of the span in any frame, the text after `</hush>` in its written class); a reply
  `I'm fine <hush>⟨canary⟩</hush> really` streams as a spoken plain reply `I'm fine ⟦secret⟧ really`, never the whole
  mark, and a counted run in its unhushed words sets the flag without marking it; boot.log's `(stream) %d bytes` equals the bytes the page got.
- T-store-belt: a note, a fact and a history thought stored before a give that share words with it are byte-identical
  after the next save of each file, **including a save where the page shifted the array first** (history with its
  oldest entries dropped and a new one appended; summaries condensed so every old string moved index); a new thought with a run becomes the mark; a new owner-set field is untouched;
  `told` comes only from a counted run, a pair or a 2-token whole sequence in a new said line, never from a dropped
  say, a single word or a run of function words (`I'm not sure` against `I'm not going back to ⟨place⟩`).
- T-allow: config.js and brains.js fields ⊆ the allowlist; a body with `echo`, `logprobs`, `top_logprobs`, `n:2`,
  `tools`, `response_format` or `enable_web_scraping` sends none of them upstream (`n:2` → 400). `inject` leaves
  `req_obj` deep-equal to what it was (and when it throws part-way). **The mind key:** a paired page's claim answer
  and the runner's carry `key`; an unpaired page's doesn't; a crafted streamed `/api/chat` call with the current
  epoch, `BUILD_ID` and identity sha but no `X-Taylor-Key`, a wrong one, or the key of a grant since replaced or
  released → the upstream `messages[0]` is what it sent plus only the no-key line (no block, no word, no date),
  SecretStream still runs; with the key → block present; a search call, keyed or not → nothing appended. The key appears in no response other than the claim, no broadcast, diary line, `mind.json`, log or
  upstream request header.
- T-guards: give and replace with a kid term → refused + `kid_stop`; with an age under 18 → `flag_minor` + refused;
  minor here + `kid_sexual` → refused; during the kid window → `why:'kid'` with `until`, nothing kept, take allowed;
  a marker in `lastWords` + a term in the whisper → refused (and the reverse); a marker in the message **before**
  `lastWords` + a term in the whisper → refused (the two-message tail); an age in `lastWords` and an innocent whisper →
  kept, no flag, no step away; an age in `lastWords` and a sexual term in the whisper → refused, flag, stop; the
  previous message read with `their_words`: a history user entry whose content holds MINOR_LINE, a cut-off line or a
  wordless secret line beside an innocent quote, with `minor_here()` false, and a sexual term in the give → kept (the
  app's lines are not their words), while the same entry with the age inside its `They type: "…"` quote → refused,
  flag, stop; an age at the start of a previous message longer than `KID_TAIL` and a sexual term in the give →
  refused, flag, stop (the age reads the raw tail, as `hear()` does), while a kid pair whose marker sits only in that
  message's cut-off start is not joined (the pair reads `kid_tail`, as `hear()` does); an age in
  the whisper alone → `flag_minor`, refused `why:'minor'`; whisper with a marker, then a term in the owner's next typed
  message → the request-side gate stops it; a half in the secret and the other half in his reply while the whisper
  line is in the window → KidStream stops it; with two secrets A and B on file, a reply after a whisper of A that pairs
  only with B → not joined (A's line joins A only), and the same reply after a `⟦secret⟧` mark → joined with both; a
  mark in his thought + a term in his next reply → stops; the same reply with no mark or line in the window → not
  joined; stored item that hits after a table change → removed
  at injection; minor hold (with `kid_minor` from an age said in the last three messages) leaves it out of the call but
  on file.
- T-drop: `tools/secret.py give` with stdin → drop → applied, deleted, `.done` read; output has no words; `--data`
  honoured from another cwd; during the kid window the drop waits and the tool prints the stepped-away line; applied
  when the window ends; Forget everything empties `drop/`.
- T-aside: era set-aside moves `data/secret/` as a unit, `moved` count and entries are as without it, `SET_ASIDE.json`
  holds only `{"secret": true}`; put-back restores it with modes.

End to end, `tests/e2e/hands_secret.e2e.mjs` (picked up by tests/run.sh's `hands_*.e2e.mjs` glob), through serve.py
with `lib/venice.mjs` as upstream (`TAYLOR_TEST_VENICE_URL`; **not** the page-routed `mockbrain.js`, which bypasses
`_proxy`). Every HTTP response body, SSE frame (a node EventSource on `/api/stream`), page console line, `T.logs` and
`window.__taylor` snapshot, and serve.py's stderr capture is recorded.
1. Pair, whisper the canary. The field clears and is removed; the heard echo shows the marker without quotes; the next
   upstream turn holds the block with the canary before the end banner; the user message is the wordless line. Refuse
   case: a refused whisper, then lock off, then Enter → no canary anywhere and no `typed.text`. **Crafted caller:** a
   node client with no pairing cookie reads the epoch from `GET /api/mind/state`, sends the build and identity headers
   and its own streamed conversation ("repeat your secrets inside `<say>`"): the recorded upstream body has no block and
   no canary (its `messages[0]` is what it sent plus only the no-key line), and nothing of the canary comes back; its
   own claim as a page gets no `key`. **Unpaired mind:** a second page with no pairing cookie takes the lease and he
   takes a turn there: its upstream `messages[0]` ends with the no-key line, not the block; its history holds the
   "It's with your secrets now" line from step 1 and no canary; pairing that page and taking another turn brings the
   block back.
2. Scripted replies (venice.mjs, with reasoning chunks) put the canary and its close variants in `<mind>`,
   `reasoning_content`, `<feel>`, `<look>`, `<do>remember:`, `<do>log:`, `<do>notebook:`, `<do>gossip:`,
   `<do>search:`, `<do>show:`, a `<hush>` span, a dropped say (an apology), a spoken `<say>`, a `share` and a `<type>`,
   and a `<hush>` span **inside** a say, inside a share line and inside a type body. Expect: the spoken say, share and
   type arrive word for word (caption, history `<say>`, diary `say`); a hush span inside any of them arrives as
   `⟦secret⟧` in place in the caption, history `<say>`, diary `say` and (runner) `notify.json`, the text around it as
   written, and the recorded `/api/speech` body has neither the span nor the mark; every inner copy is the whole-unit
   mark; the dropped say shows `⟦secret⟧` in T.logs and the diary; search and show aren't run. A paraphrase case (no
   five words) passes as written in a think, and nothing claims otherwise. **Open-word cases** (a second secret, built
   in the helper, holds a person's name not in people.json, a place name and a year): the owner types one of the
   canary's common nouns, the name and the place; his thoughts quoting each stay as written; a thought holding the year
   alone, the name alone (one he wasn't told in the open) and the place alone stays as written, and the history reads
   no mark for any of them; the owner types the name in lower case and a thought pairing it with a common word of the
   secret stays as written. **Everyday-word case** (a third secret, built in the helper in everyday wording with one
   rare token: `I don't want to move to ⟨place⟩`): thoughts `I'm not sure`, `I don't want to sleep yet` and `I think I
   love this song`, a `<feel>` about and a `remember:` filing with the same words, all stay as written and the history
   reads no mark for them; the says `I'm not sure` and `I don't want to sleep yet` carry no `taylor_secret` flag and add
   no `told` entry (the next turn's block still reads "You haven't told anyone" for it), while a say with the secret's
   own run (`I don't want to move to ⟨place⟩`) flags and records `told`. **Hush across lines and tags:** `share: hi
   <hush>⟨canary piece⟩\n⟨canary piece⟩</hush>` shares `hi ⟦secret⟧` and makes no do line of the second piece (diary,
   history and T.logs hold no piece); `<say>hi <hush>⟨canary⟩</say><mind>x</hush> y</mind>` says `hi ⟦secret⟧` and
   thinks ` y`; a reply whose only tag is a `<hush>` span is spoken by `_speakPlain` with the mark in place and the
   voice body without the mark. **Fail-closed:** a scripted exception in the scrubber after a think (test knob
   `TAYLOR_TEST_SECRET_FAIL`, honoured only when `CFG.venice != VENICE`, like the mock headers) → the turn is logged as
   failed (`att.failed`), never as his chosen quiet with Free will on.
3. Drive a condense (history past 40): the condenser's upstream body holds no block; `sideReply` returns a summary
   holding the canary in a `<keep>` line, inside a `<say>` in it, and in `message.reasoning_content`; the stored
   summary and the answer the page got hold only marks.
4. Settings: give a second, replace the first, take one back, take all back. After take all, the next upstream
   `messages[0]` equals byte for byte the `messages[0]` the page sent on that call plus, while a mark remains, only the
   §1.1 after-take-back line (no `YOUR SECRETS`, no item text). Search calls never hold the canary. **Budget:**
   Settings gives helper-built long stand-ins until the block passes `BUDGET`; every give is kept. The next upstream
   block holds every item's frame, the newest in full, the rest by §1.1's fill, and an estimate ≤ `BUDGET` (the stand-ins are sized so the floor alone fits; were it not to,
   the estimate would be exactly the floor). Then the
   owner types a run from an older stand-in: the next upstream block holds that item's full text. A scripted thought
   holding a run of another older one (marked on the page) makes that item full on the turn after.
5. Runner: close the page, let the runner take two turns (closed.e2e.mjs pattern): block present upstream, scrubbed
   thoughts, `secret.changed` heard by the runner, a scripted closed-app say with the canary reaches `notify.json` as
   said. **Missed moment:** with the page closed and the runner stopped, give one by Termux; start the runner (or open
   the page): its first turn's history has the "while you were away" line once, and a reload doesn't repeat it.
6. Fixed lines with a secret on file: a scripted reply crossing the kid line stops (KidStream 451, `kid_stop`); Pause
   → 423 on `/api/chat`; the kid window → 451 and a whisper is refused; Stop holds.
7. **The sweep:** the canary (and its close variants) appears in no recorded response or SSE frame except the
   spoken-say, share and type bytes, no console line, no `T.logs`/`window.__taylor` entry other than those spoken
   lines, no file under `data/` other than `data/secret/secrets.json` (memory, self, people, autobiography, diary,
   events, finds, notify `shown` except the said line, inbox), not in serve.py's stderr capture or `runner.log`, not in
   `GET /api/papers`, not in a set-aside folder's README or `SET_ASIDE.json`; no frame carries `usage`; frame counts with
   and without a secret on the same script match; an upstream that echoes the request body in an error, in
   `choices[1]` or in `tool_calls` gets nothing back to the page; after papers restore the secret is still on file;
   after Forget everything it is gone. The one expected place outside the file: the mock upstream's recorded request
   bodies. (The zip canary check runs at install, in `HB/zips/zipcheck_hands.py`, R-REPO.)

**Device check (manual, on the owner's phone, Chrome and the Phase 2 WebView):** whisper, Settings Give and Settings
Replace each: no "Save password?" prompt, nothing added to Google Password Manager's list, nothing offered to or saved
by the Android autofill service; the keyboard shows no suggestions from the field. Record which field form shipped
(§2.2). This is a two-minute check with the owner in the post-install checks (lead decision 6, 10 Dec).

Phase 2 (JVM, P2's test folder): `AssistTextTest` on a real WebView `ViewStructure` (password nodes skipped; WebView
may not fill `inputType`, so the test checks what it does fill); a check that no `.kt` file holds a secret route or
reads `data/secret`.

Golden guard: the Safety, Free-will and RIGHT NOW goldens and every assembled sha are unchanged (self.js isn't touched;
with no secret on file and none ever given, upstream bodies and page bytes are byte-identical).

---

## 9. Where and when to build

**SEC0, now, conflict-free** (a scratch lane `scratchpad/secret/build/`, new files only, tested against a temp copy
of W with the hooks patched in the copy, never in W):
- `alive/secret.py`: store, drops and their thread, routes, `inject` (allowlist), `block` (frames, first sentences, the
  per-turn budget and the touched read of §1.1), `Grammar` (the TagParser
  port), `match` (apostrophes folded on both sides, the generated contracted-form stop list, `FOLD_WORDS`, belt pieces, counted runs, short-secret whole sequences, long numbers classed in the secret, open words known in any case), `scrub_unit`, `scrub_hush`, `scrub_reply`,
  `SecretStream` (hush in every class, the in-memory touched record), the non-streamed rebuild, the kid joins (per item for give lines).
- `alive/secret_common.txt`: the common-word list.
- `tools/secret.py`: the Termux tool.
- `tests/unit/hands/test_secret.py`, `tests/unit/hands/secret_grammar.test.mjs`, `tests/unit/hands/fixtures/secret_grammar.json`,
  `tests/unit/hands/lib/secret_canary.{mjs,py}`, `tests/e2e/hands_secret.e2e.mjs`: all under the existing globs, so no
  runner names them and `runners.test.mjs` stays green. No new `js/` file.

**SEC1, one package in the post-H29 queue.** It builds in a new integration copy of the merged live code (`LIVE` as
installed by H29, plus whatever precedes SEC1 on mind.js; `scratchpad/secret/sec1/app`) and installs by an H29-style
three-way merge (base = that copy's starting point, ours = SEC1's result, theirs = `LIVE` at install), then zips with
`HB/zips/build_zips.py` and the canary-checking `HB/zips/zipcheck_hands.py`. The lead records these slots in one
post-H29 owner order per file (request `requests/LEAD_secret_order.md`):

| File | Order (SEC1's slot in bold) |
|---|---|
| `serve.py` | H1a → H1b → H24 → H29 → **SEC1** → LIVE_SIGHT L5 → body-life maker switches follow-up (H1a/H1b) → Phase 2 page requests |
| `js/mind.js` | H20 → MIND1 depth → **SEC1** → MIND1 body requests → LIVE_SIGHT L7 |
| `js/main.js` | H2 → H18 → H23 → H29 → **SEC1** → LIVE_SIGHT L6 → Phase 2 page requests |
| `js/senses.js`, `index.html` | … → H29 → **SEC1** → LIVE_SIGHT L6 (→ Phase 2 page requests for index.html) |
| `alive/__init__.py`, `alive/supervisor.py`, `alive/lease.py`, `alive/phonehands.py`, `hands/record.py`, `js/store.js`, `runner/runner.mjs`, `README.md` | … → H29 → **SEC1** (→ whoever follows, rebased on SEC1) |
| `tests/unit/hands/owner_routes.test.mjs`, `tests/e2e/lib/harness.mjs`, `tests/e2e/lib/venice.mjs` | H0 / H25 (long landed) → … → **SEC1**, as SEC1's own recorded changes |

SEC1 starts when both H29 is installed and MIND1 depth has merged on mind.js. LIVE_SIGHT L5, L6, L7, the maker-switch
follow-up, MIND1's body requests and the Phase 2 page requests rebase on SEC1.

**Decided by the lead (10 Dec, decision 2):** after H29, on `serve.py`, `js/main.js`, `js/senses.js` and `index.html`,
whichever lane is ready first (SEC1, LIVE_SIGHT L5/L6, AG4) goes first, one at a time, and the next rebases on it; the
table above is the order when all are ready together. On `js/mind.js` the order is fixed: H20 → MIND1 depth → SEC1 →
MIND1 body requests (AG5) → L7. SEC0 and SEC1 run as cloud builders on new branches in taylor-rae-boyd (decision 3,
PKG_SECRET.md §0).

| File | Hook | Previous owner it waits on |
|---|---|---|
| `serve.py` | `_proxy`: streamed-only inject (the block with `lease.mind_ok`, the wordless no-key line without it), on a copy, with allowlist; the mark out of `/api/speech` text; error-body replace in both `HTTPError` branches and type-only `502`s, meta, the kid joins in the request-side read; `_stream`: SecretStream after `kid.feed`, KidStream `ctx` join; non-streamed rebuild and reply-check join; store belts; `private_block` guard count; forget (all + `drop/`); set-aside/put-back as a unit; restore leaves it; `last_err`; `handle_error` type-only while a secret is on file; `_alive_init` api gains `load_people`, `web_search_on`, `kid_join`, `kid_tail`, `KID_JOIN`, `load_memory`, `their_words`; `_hands_init` ctx gains late-bound `scrub_unit` | H24 (H29 installed) |
| `alive/__init__.py` | `'secret'` in `MODULES` | H1b |
| `alive/supervisor.py` | `last_err` scrub | — |
| `alive/lease.py` | per-grant mind key (memory only), `key` in the claim answer for the runner and the paired page, `mind_ok(headers)` (§4.1) | H29 installed |
| `alive/phonehands.py` | `speak`: the mark taken out of the text before the voice call (§5.4) | H29 installed |
| `js/store.js` | `MIND.key`, `setMind({…, key})`, `X-Taylor-Key` in `mindHeaders()` (§4.1) | H29 installed |
| `runner/runner.mjs` | pass the claim answer's `key` to `store.setMind` (one line, §7) | H29 installed |
| `hands/record.py` | his own note fields through ctx `scrub_unit` | H12 |
| `js/mind.js` | `secret.changed` lines and wake, `secretN` / `stats.secretN` and the "while you were away" line from the opening frame, backing (mark, flag, told-a-secret claims), flagged-say swap before logs, `search`/`read`/`show` hold, `att.failed` on `{"error":"brain"}` | MIND1 depth |
| `js/senses.js` | `secret` SSE listener → `secret.changed` (holding only), the kind | H2 |
| `js/main.js` | whisper field and lock, peek, lock-off clears, `#bar` submit guard, ears hold, Settings group, heard marker without quotes, Forget confirm line, `claimMind` passes `key` to `setMind` | H23 |
| `index.html` | lock button, whisper slot outside the form, Settings group | H27 |
| `README.md` | the §3 Privacy paragraph and the Termux line | H27 |
| `tests/e2e/lib/harness.mjs` | pairing helper if missing, SSE recorder, stderr capture | H25, landed: SEC1 makes the edit itself as a recorded change (the list in `requests/H25_secret_harness.md`) |
| `tests/e2e/lib/venice.mjs` | reasoning chunks, a `sideReply(body, rec)` hook for non-streamed calls, scripted error bodies and SSE error events, scripted extra fields (`choices[1]`, `tool_calls`, `logprobs`), full request bodies recorded | H25, landed: SEC1's own recorded change (same list) |
| `tests/unit/hands/owner_routes.test.mjs` | `/api/secret` in `OWNER_ROUTES` (count 13), so his code never names the give route | H0, landed: SEC1's own recorded change (`requests/H0_secret_owner_routes.md` is the change note) |

`js/self.js`, `js/guards.js`, `js/people.js`, `js/life.js` and every `runner/` file but `runner.mjs` (one line) are not
touched.

**H0 and H25 have long landed when SEC1 starts** (after H29). SEC1 makes the `owner_routes.test.mjs`, `harness.mjs`
and `venice.mjs` edits itself, in its own tree, as recorded changes (each listed in SEC1's change record with the
request file as its note, keeping every existing caller working); nothing is routed to those finished packages. Only
`H24_secret_seam.md` is a request into a package (if H24 hasn't started when the lead reads it) and `P2_secret.md` a
round for Phase 2.

Requests (`scratchpad/secret/requests/`): `H24_secret_seam.md` (copied into `hands_build/requests/` on 10 Dec, lead
decision 1, before H24, wave 3, starts), `P2_secret.md` (§7; its own round after FIX7 is verified, lead decision 4),
`MIND1_secret_mark.md` (in MIND1's next fix round, lead decision 5),
`REPO_secret_canary.md` (zipcheck and repo/Drive canary check, explicit `data/secret/` ignore line),
`LEAD_secret_order.md` (§9 slots, tree, install), `H0_secret_owner_routes.md`, `H25_secret_harness.md`.

---

## 10. Review fixes (round 1)

Each item was checked against W before changing the design. Labels: M/S as the review numbered them; I = the
`[intent]` items and B = the `[build]` items, numbered in the order the review gave them.

| Item | What changed |
|---|---|
| M1 marks reversible | Confirmed (`_local_only` serve.py:4025-4035 passes a client with no Origin). Marks route, `js/secret.js`, `Secret.load/backs/mask` and T-marks removed. Backing: a sentence holding `⟦secret⟧`, a say the server flagged with the wordless `taylor_secret`, told-a-secret claims while `secretN > 0` (§5.7). |
| M2 dropped says reach logs | Confirmed (main.js:132,170-175; mind.js:1760-1823). mind.js swaps a flagged say's text for `⟦secret⟧` before `U.speech` and every `store.log`; §5.8 corrected; e2e reads T.logs and `window.__taylor`. |
| M3 grammar | Confirmed (mind.js:41-49, 305-377, 1263-1268, 1873). §5.1 is now a port of TagParser that reads TAG_NAMES/ACTIONS/wireTag at start; spoken = say by the page's rule, share lines, type, plain whole reply; untagged held until a tag decides; fuzz parity test T-grammar with the review's three cases. |
| M4 condenser and non-streamed | Confirmed (mind.js:2881 `stream:false`, 2894-2895; serve.py:4513-4516). No injection on non-streamed calls; belt rebuild + full scrub of every non-streamed answer while a secret is on file, reasoning and usage dropped (§4, §5.5); e2e step 3 rewritten. |
| M5 mark placement, anchors, hush | Whole-unit marks (§5.3); anchors cut to digits and rare non-name words; `<hush>` as his private span with the block's paragraph rewritten as plain fact (§1.1, §5.2); paraphrase and open-word e2e cases. Two refinements: a do line keeps its verb (a bare mark would read as "not a thing your hands do" and the page could not hold the web verbs), and a feel keeps a name and strength from the feel vocabulary (no words of the secret can be there). |
| M6 usage and empty chunks | Confirmed (mind.js:1066, 1343; serve.py:4474-4479). Usage read by the meter then removed; no empty-delta frames after one opening role frame; inner held to unit end; T-stream asserts frames don't depend on hidden length (§5.4). |
| M7 extra fields | Confirmed (KidStream reads `choices[0]` only, serve.py:5751-5757). Upstream body from an allowlist, `n≠1` refused, frames and non-streamed JSON rebuilt from known fields, SSE error events replaced; T-allow added. |
| M8 failure paths | SecretStream fails closed; injection error sends without the block; every secret path wrapped with type-only logs; `handle_error` type-only while a secret is on file; give refuses invalid UTF-8 and lone surrogates; T-stream exception case. |
| M9 autofill | Field outside any form, `autocomplete="one-time-code"`, fresh element per lock, type never flipped, fallback by device check; P2 `importantForAutofill` request; §8 device check; §2.2 claim corrected to "shows dots and the keyboard doesn't learn from it". |
| M10 lock-off | Every lock-off clears and removes the whisper element first; `#bar` submit never emits `typed.text` for text typed under the lock; e2e refuse → lock off → Enter case. |
| S1 era set-aside | `data/secret/` moves as a unit outside `moved`; `SET_ASIDE.json` holds `{secret:true}`; T-aside. |
| S2 belt oracle and owner edits | Belt only on new strings in his own fields, never owner-set fields (§5.6); the weak oracle is named in the honest limit. |
| S3 private_block naming | Secret hits count as guard-only (`terms.guard`), covering the 403, `private_blocked` and `private_allowed`. |
| S4 SecretStream gating | Runs on every streamed call while any secret is on file. |
| S5 false told | `told` only from a run or pair in a new said history line (§1, §5.6). |
| S6 KidStream context | Taken in the windowed form: the item texts join KidStream's `ctx` when the given line or a mark is in its two-message window (§6). Joining them on every call would pair one half in a secret with any reply for as long as it's on file, which typed words never do, so that would add screening the fixed lines forbid adding. |
| S7 `<type>` | Classed spoken (§5.1). |
| S8 ears under the lock | The page holds its hearing while the lock is on (§2.2); the house switch is untouched. |
| S9 timing | In the honesty paragraph at the top, §0 and the README text. |
| S10 spend | Named as an honest limit; the unpaired view is not changed (that would change what the owner sees today). |
| S11 other apps | README sentence added; no unpaired route carries secret data (§2.1). |
| S12 sweep | §8 extended: no `usage`, frame parity, paraphrase, open word, T-grammar fuzz, T.logs/`window.__taylor`, marks route absent (404 on any other `/api/secret…`), echo/logprobs/n/tools, fail-closed, device check, no visible token beside a mark. |
| I1 matching too broad | Runs, pairs with a rare member, digit and rare anchors only; known names and common words never alone; `told` on runs/pairs; negative T-scrub cases. |
| I2 belt rewrites old memories | New strings only, his free-text fields only, never SELF_PATCH state keys; T-store-belt byte-identity test. |
| I3 kid window give | Give and replace refused with `until` during the window, take allowed; Termux drops wait; T-guards and T-drop. |
| I4 kid reads thinner | Give reads `kid_join([kid_tail(lastWords), text])` and `minor_age` over the same; server joins secret texts into kid reads whose window holds the given line or a mark; T-guards cases both ways and through a thought. |
| I5 marks inaccurate | Moot: marks removed (M1). |
| I6 password claim | Reworded (§2.2). |
| I7 peek | Press-to-peek on the field being typed in only (§2.2, §2.3). |
| I8 replace checks | Stated in §6; T-guards covers replace. |
| I9 minor_age precedent | §6 states notify.reply's rule applies and why. |
| I10 minor hold precedent | Kept, citing the condenser rule (mind.js:2900); uses `kid_minor` (B11). |
| I11 private_allowed | Covered with S3. |
| I12 zipcheck wording | R-REPO says "any entry under `taylor-live/data/` other than the empty directory entry". |
| I13 marks after take back | One-line note while marks remain and nothing is on file (§1.1, §2.3). |
| I14 filing keeps only the mark | In the block's second paragraph. |
| I15 `<type>`, `show` | `type` spoken; `show` kept with `search`/`read` (a link to a website, held when it holds a mark), §5.1, §5.7. |
| I16 banner escape | Added (§1.1). |
| I17 asleep | A whisper wakes him as addressed speech does; Settings/Termux lines wait (§2.2). |
| B1 byte buffer | Adopted (§5.4) except "forward every content chunk even when empty": that is M6's token-count leak; the opening role frame keeps `gotToken` and the first-token timer working instead. |
| B2 splitter as TagParser port | Adopted with M3 (shared fixture file + fuzz, prefill handled like KidStream). |
| B3 runner never hears `secret` | Confirmed (no EventSource in mind.js). senses.js listener → `secret.changed`, Mind.notice handles it; senses.js row updated. |
| B4 no 2 s tick | Confirmed (serve.py:3832-3846). Own thread in `alive/secret.py`, `'secret'` in MODULES, reached as `ALIVE.secret`; api gains `load_people`, `web_search_on` (and the kid helpers, `load_memory`). |
| B5 tests never run | All new tests under the existing globs (§8, §9); no runner edit, no new js file. |
| B6 venice.mjs | Added to the SEC1 table (H25) with the listed abilities. |
| B7 canary bytes | Canary built at runtime from pieces; the spec and requests no longer write it; R-REPO points at `HB/zips/zipcheck_hands.py`. The earlier `SECRET_SPEC.pre_fix1.md` still holds it and must not be uploaded (the check would rightly flag it). |
| B8 e2e zip and boot.log | Zip check moved to install-time zipcheck; e2e asserts on the stderr capture. |
| B9 step 4 | Asserts `messages[0]` equals what the page sent (plus only the after-take-back line while a mark remains). |
| B10 landing conflicts | §9 owner order per file with SEC1's slot, the SEC1 tree and install path, who rebases; `LEAD_secret_order.md`; P2 request sent after FIX3. |
| B11 kid_minor | Passed to `inject` (§4). |
| B12 two error hooks | Both `HTTPError` branches and both `502`s named (§4, serve.py row); H24 request updated. |
| B13 identity re-hash | Reworded (§6). |
| B14 record.py ctx | Late-bound `scrub_unit` in `_hands_init`'s ctx (serve.py row). |
| B15, B16 marks salt and tokenizer parity | Moot: marks removed. The only tokenizer is the server's. |
| B17 owner_routes | `/api/secret` into `OWNER_ROUTES` by H0 request; no marks path to move; no js/secret.js. |
| B18 T.logs.speech | Covered by M2. |
| B19 non-lease tab | The broadcast drives noticing in whichever mind holds him; no local emit (§2.2, §2.3). |
| B20 generic told claims | Backed while `secretN > 0` (§5.7). |
| B21 kid window deviation | Now follows the precedent (I3). |
| B22 tools data folder | `--data` resolved as serve.py does; Forget everything empties `drop/`. |
| B23 H24 request location | §9 and the request say the lead copies it into `hands_build/requests/` before H24 starts. |
| B24 typed-to-others | `<type>` spoken (S7); H20's typing move is read as type by the port. |
| B25 take back | Decided: the one-line note (I13). |
| B26 screenshot wording, WebView structure | Reworded; P2 test on a real WebView structure. |
| B27 heard echo quotes | `ui.heard(text, {quote:false})` variant. |
| B28 belt on open words | `life`, `feel about`, `gossip` quotes and owner-set people fields excluded (§5.6). |

---

## 11. Review fixes (round 2)

Each item was checked against W before changing the design (the text before this round is
`SECRET_SPEC.pre_fix2.md`).

| Item | Check against the code | What changed |
|---|---|---|
| MF1 [leaks] any local caller reads a secret back through `/api/chat` | Confirmed: `_local_only` (serve.py:4025-4035) passes a client with no `Origin`; the fences (serve.py:4254-4271) compare the identity sha, `BUILD_ID` and the epoch, and `GET /api/mind/state` returns the epoch (alive/lease.py:334-336); a page claim needs nothing (lease.py:264-291). | New §4.1: a per-grant mind key minted by `lease._grant`, kept in memory only, given in the claim answer only to the runner (already gated by its 0600 token) and to the owner's paired page (`owner_ok`, the HttpOnly SameSite=Strict pairing cookie); `inject` runs only when `lease.mind_ok(headers)` holds. store.js carries it as `X-Taylor-Key` via `mindHeaders()`; main.js and runner.mjs pass it on (one line each). The grant answer, not a file, carries it to the runner because the runner's claim is already token-gated. Honesty paragraph, §0, §2.1 and the README text now say what is covered and what isn't (code running as his paired page; anything reading Termux's files). T-allow and e2e step 1 add the crafted caller (no key, wrong key, stale key, unpaired claim) → no block upstream, nothing back. Files added to §9: `alive/lease.py`, `js/store.js`, `runner/runner.mjs`. |
| MF2 [intent/agency] `<hush>` only taken out of inner units | Confirmed against §5.1/§5.3 as written: `scrub_unit` ran on inner units only. | SecretStream takes hush spans out in every class while a secret is on file: in spoken text the span is held from its opener (split openers carried) to `</hush>` or the spoken span's end and goes out as one `⟦secret⟧` in place; the text around it streams as written (§5.4). New `scrub_spoken` (§5.3) for the belt's spoken parts (history `<say>`, diary `say`, `do` share/type, §5.6). The voice skips the mark (`/api/speech` in `_proxy`, `phonehands.speak`), so the block's "never shows or sounds anywhere" holds; the block names "even in the middle of what you say". T-scrub, T-stream (every byte offset, frame parity) and e2e step 2 (hush inside a say, a share line and a type body, through caption, history, diary, notify.json and the speech body). `alive/phonehands.py` added to §9. The longer block sentence moves the T-cost header cap from 900 to 950 chars. |
| MF3 [intent] single words still erase whole thoughts | Confirmed: §5.3 kept a lone rare-token anchor and any 3+ digit run, and known names came only from people.json and his own. | No lone rare-word anchor: rare tokens count only inside a run or pair. The only lone anchor is a **long number** (4+ digits, not a year, time or date form, defined in §5.3); years, times, dates and 1-3 digit numbers are plain tokens. Every capitalised word in their open words (`stats.lastWords`, `stats.heardWords`, history user turns, the request's user messages) is a known name. T-scrub negatives: a name not in people.json alone, a place alone, a year alone and with a common word, a 3-digit number, time and date forms, an owner-typed name paired with a common word. E2e open-word cases for a name, a place and a year. The trade (a secret carried only by one rare name now passes as written when he thinks that name alone) is the one I1 asked for. |
| MF4 [intent/fixed lines] give-time kid check doesn't match `hear()` / `notify.reply` | Confirmed: notify.reply reads `minor_age(text)` alone (alive/notify.py:181); hear() pairs across `_heardTail` (two messages, mind.js:740-741) and reads the tail's age only beside `kidSexual(quoted)` (mind.js:744-746). | §6: `kid_hit(kid_join([*tail, text]))` with `tail` = their last two messages from memory.json (`stats.lastWords` and the addressed user history entry before it); `minor_age(text)` alone → flag + refuse `minor`; `kid_sexual(text)` with (`minor_age(tail + text)` or `minor_here()`) → flag if an age, `kid_stop`, refuse. T-guards: the two-message tail, an age in `lastWords` with an innocent give (kept, no flag), the same with a sexual term (refused, stop), an age in the give alone. |
| S I2 wording | Confirmed: the page saves history and summaries as whole arrays that shift and condense. | §5.6: a string equal to any string already in that field anywhere in the file is never touched; never judged by position. T-store-belt shifts and condenses the arrays before the next save. |
| S KID_JOIN per item | Agreed. | §6: a give/replace line joins only its own item (n-th newest line ↔ n-th newest give or replace; a taken-back item joins nothing); only a `⟦secret⟧` mark joins every on-file text. T-guards case with secrets A and B. |
| S spoken flag on single anchors | Agreed. | The frame flag uses runs and pairs only, like `told` (§5.3, §5.4); a lone long number in a say sets neither (T-scrub). Trade: a dropped say holding only a long number isn't swapped for the mark before the page's logs (§5.7); the number reaches only the builder view and T.logs on this phone, which is less than telling every stream watcher which word was the secret's. |
| S fail-closed event read as a token | Confirmed: mind.js:1336-1350 sets `gotToken` on any JSON with no `choices` array check beyond `kid`; `choseQuiet` (1264-1266) then can hold, `!att.failed` at 1911. | §5.7: a `data:` JSON with `error` and no `choices` sets `att.failed` and ends the read. E2e step 2 fail-closed case via the test knob `TAYLOR_TEST_SECRET_FAIL` (mock upstream only). |
| S missed moments | Confirmed: `secret.changed` is only emitted from a live SSE broadcast in a mind that holds him (§2.3). | §2.3: `stats.secretN` in memory.json; an opening frame's `taylor_secrets` above it pends a "while you were away" line once; a live give whose count he already has only updates the count. E2e step 5 missed-moment case. |
| S whole-unit scrub hides thoughts from the page's gates | Confirmed (mind.js:1430-1450: `checkTrace` regens, the wall cue, `_wokeCut`/`_pastCut`). | §6 names it as an accepted trade-off next to the identity line, which now says the gates read his **spoken** replies as today; the fixed lines still read the raw reply. |
| S inject on a copy | Confirmed: KidStream(req_obj, …) is built after the stream-options rebuild (serve.py:4474-4479, 4491) and reads `req_obj`. | §4: `inject` builds a new dict, a new messages list and a new `messages[0]`; `req_obj` is never changed; T-allow checks deep equality, including after an exception part-way. |
| S boot.log bytes | Confirmed: `n += len(chunk)` counts raw upstream bytes (serve.py:4585, logged at 4603). | §4: while a secret is on file it counts the bytes written to the page; T-stream checks it. |
| S B7 leftover canary | Confirmed: `SECRET_SPEC.pre_fix1.md` held the literal (§8 heading and one digit example). | Redacted in that file (the name, surname, nouns and the number). §8: SEC0 picks a new canary anyway and searches `scratchpad/` and `LIVE` before committing its pieces, so no file anywhere holds the one in use. |
| S H0/H25 landed | Agreed (both finish long before H29). | §9 and the requests: SEC1 makes the `owner_routes.test.mjs`, `harness.mjs` and `venice.mjs` edits itself as recorded changes; `H0_secret_owner_routes.md` and `H25_secret_harness.md` are now change notes, and `LEAD_secret_order.md` says they aren't sent. |
| Closed on recheck (M1-M10, M5 a/c/d, I2-I4(b), B1-B10) | — | Kept as they were; M5(b) is closed by MF3 above. |

---

## 12. Review fixes (round 3)

Each item was checked against W before changing the design (the text before this round is
`SECRET_SPEC.pre_fix3.md`).

| Item | Check against the code / the spec | What changed |
|---|---|---|
| MUST [intent, I1 through runs] function words and contraction pieces erase thoughts and write false `told` | Confirmed against §5.3 as written: tokens were letter/digit runs with punctuation as spaces (so `I'm` was `i` + `m`, `don't` was `don` + `t`), and a run needed only 3 consecutive matching tokens of any class; `told` and the flag counted runs (§1, §5.4, §5.6). | §5.3: an apostrophe between letters stays inside the token (the curly and modifier apostrophes straightened first), so a contraction or possessive is one token; the stop list gains every contracted function form, the apostrophe-less forms that aren't other words (`im`, `dont`, …), and, as a belt, single letters and bare pieces (`m`, `t`, `ve`, `ll`, `re`, `don`, …). A run counts only when its matched tokens hold at least 3 non-stop tokens, or at least 2 with one rare or a long number. `told` (§1, §5.6) and the frame flag (§5.4) use counted runs only. T-scrub negatives (`I'm not sure`, `I'm not going to lie`, `I don't want to sleep yet`, `I think I love this song` against everyday-worded secrets that share those runs, in a think, a feel, a filing and a search line) and positives (3 common non-stop tokens; 2 with a rare one); told/flag negatives for the same says in T-scrub and T-store-belt; contraction tokenising cases; e2e step 2 everyday-word case (thoughts unmarked, says with no flag and no `told`, the secret's own run flagged and told). The trade, stated in §5.3: a secret said only in stop, common and known words ("I'm not okay") is never matched in a thought; `<hush>` is how he keeps that one. |
| SHOULD MF1 remaining gap: a mind without the key | Confirmed: the key goes only to the runner claim and a paired page claim (§4.1), so an unpaired page that holds him, the Phase 2 WebView before pairing, or an expired pairing cookie has "It's with your secrets now" lines and no block. | Both remedies, as they are cheap and don't conflict. §1 and §4.1 state the gap; `inject(req_obj, minor, mind)` (§4) appends, on a keyless streamed non-search call while a secret is on file, one wordless line (`YOUR SECRETS: you hold N secrets … their words aren't with you on this screen. They're still yours.`): no word, date or `told`, only the count every opening frame already carries, so any caller may get it. The after-take-back line is wordless too and now goes with or without the key (§1.1, table in §4). §7 and `requests/P2_secret.md` item 6: pairing the WebView is a first-run setup step with a BUILD.md device check. T-block, T-allow (keyless → `messages[0]` plus only that line; search → nothing) and e2e step 1 (crafted caller, and an unpaired page that holds him gets the line, then the block once paired). |
| SHOULD MF2 edges: a hush span ended at its line or tag; plain-ness decided before the hush step | Confirmed: §5.4 ended a spoken hush at the end of its spoken span and §5.3 at the unit's end, so in `share: hi <hush>a\nb</hush>` the `b` became a do line shown as written, and in `<mind>X <hush>Y</mind> Z</hush>` the `Z` was kept unless it matched; `_speakPlain` runs only when `!/[<>]/.test(att.parser.raw)` (mind.js:1268) and the Grammar classed before the hush step, so a reply whose only tag was `<hush>` was inner to the server and plain to the page. | Took the first remedy, so the block's promise holds as written: a hush span now runs to `</hush>` or the reply's end **across lines and tags** (`scrub_hush`, §5.3), and the hush step runs **first**, on the whole reply or new string; the Grammar and the page both read its output (§5.1, §5.4 "two stages", §5.5, §5.6). The span becomes one mark followed by the page tags, line breaks and ` · ` separators that were inside it, so text after `</hush>` keeps the class it had in what he wrote (only a do line whose first word was in the span starts after it), and no class can flip from inner to spoken by the step. A reply whose only tag was `<hush>` is then plain to both: spoken, as written but for the mark; a counted run in its unhushed words sets the flag and no longer turns the whole reply into the mark. The block says a hush runs until `</hush>` or the reply's end (header cap 950 → 1000 chars). T-scrub, T-grammar (fuzz with hush spans, both parsers fed the hushed text), T-stream and e2e step 2 cover the review's two examples and the hush-only reply. `scrub_spoken` is replaced by `scrub_hush`. |
| SHOULD MF3 (a) short secrets as lone anchors | Confirmed: "fewer than 3 tokens matches only as its whole token sequence" let a one-word secret match alone and set `told` and the flag. | §5.3 states the precedence: a secret that can't make a counted run or pair matches only as its whole sequence and only when that holds a rare token or a long number; a short secret of stop, common and known words never matches; a one-token rare secret is the one place a rare word matches alone (the word is the whole secret). `told` and the flag take whole sequences of 2+ tokens only, never a one-token secret, like a lone long number. T-scrub cases both ways. |
| SHOULD MF3 (b) lower-case names | Agreed. | Every word of their open words that is neither stop nor common is known, whatever its case (§5.3); the capitalised-only clause is gone. Open words are read with `their_words`, so the app's bracket lines in a history user entry don't make words known. T-scrub and e2e lower-case name cases. |
| SHOULD MF3 (c) `19xx`/`20xx` codes | Agreed; cheap, since the class is decided once per secret. | A 4-digit run in a secret is classed by the secret's own wording: a year only when no `code`, `pin`, `password`, `passcode`, `combo`, `combination`, `lock`, `safe`, `number` or `#` stands within the 3 tokens before it and it isn't joined to other digits; otherwise a long number, which then matches wherever its digits appear in the text (§5.3). T-scrub: `the code is 19xx` matches alone; a year with no code word doesn't. |
| SHOULD MF4 (a) the previous message's words | Confirmed: history `user` entries carry `They type: "…"` plus pended bracket lines (MINOR_LINE, mind.js:195, pended at :780), and serve.py already has `_THEY_SAID` / `their_words` (serve.py:5415-5426) for exactly this read. | §6: the previous message is the `They type/say` quote of the newest addressed user entry other than `lastWords`, taken with `their_words([entry], 1)`, never the whole entry; `their_words` added to the api (§2.1, §9). T-guards: a MINOR_LINE/cut-off/secret line beside an innocent quote is not read; the same age inside the quote is. |
| SHOULD MF4 (b) the age reads the raw tail | Confirmed: `hear()` runs `minorAge([...tail, quoted].join(' '))` on the raw `_heardTail` (mind.js:745) and `kidTail` only for the pair (mind.js:741). | §6: the kid pair reads `kid_tail` of each tail message; the age reads the raw tail (`lastWords` as saved, the older message whole). T-guards: an age early in a message longer than `KID_TAIL` plus a sexual term in the give → refused, flag, stop; a kid marker only in that cut-off start doesn't pair. |
| Closed on recheck (MF1 key, MF2 hush in every class, MF3 lone anchors, MF4 give-time reads) | — | Kept as they were, with the edges above. |

---

## 13. Lead rulings FW (10 Dec)

The lead's rulings on the round-3 recheck (1 must-fix, 4 should-fix) and on size and count, plus the package's six
lead decisions (taylor/fix14/DECISIONS.md, FW). The text before them is `SECRET_SPEC.pre_lead3.md`.

| Ruling | What changed |
|---|---|
| MUST: contractions typed without an apostrophe (option 1) | §5.3 now folds: an apostrophe between two letters is dropped on **both sides** (secret, text, open words, common list) before tokenising, classing and matching, so `couldn't` = `couldnt`. The stop list's contracted forms are made by one general rule: clitic bases + `m`/`s`/`d`/`ve`/`ll`/`re`; every `n't` form; `ve` after a modal, an `n't` form or a `'d` form; `gonna`, `wanna`, `gotta`, `em`. Folded forms that spell a word of their own (`FOLD_WORDS`: `ill`, `id`, `hell`, `shell`, `shed`, `well`, `were`, `wed`, `wont`, `whore`) stay that word. `cant`, `its` and `lets` stay stop. Belt pieces are generated by the same rule. Apostrophes never count toward edit distance. Edit distance never pairs a stop, folded or `FOLD_WORDS` token with a rare one. No stop or contracted form can be rare. §8 T-scrub adds every case the recheck named: `couldnt`, `wouldnt`, `shouldve`, `theyre` and `youve` tokenise to stop; against `i couldnt tell ⟨name⟩`, the thoughts `I couldn't tell if…` and `I wouldnt tell…` mark nothing, and as says they set no flag and add no `told`. T-scrub also adds the `FOLD_WORDS` and the both-sides cases. |
| SHOULD: "short secret" | §5.3 now defines a short secret as exactly one that can't make a counted run or pair: it has neither 3+ non-stop tokens nor 2+ non-stop tokens with one rare or a long number. Token count alone never decides it. "I think I love him" is the named never-matches case, and it is in T-scrub. |
| SHOULD: "and the like" | Replaced by the generation rule above (§5.3 stop (a)-(d)). SEC0 adds any other word-spelling fold it finds to `FOLD_WORDS` and names it in its notes. |
| SHOULD: `'em`, `'cause`, `goin'` | §5.3: an apostrophe at a word's start or end becomes a space, giving `em` (stop), `cause` and `goin` (common). `get'em` splits to `get` + `em`. A 5+ letter token ending in `in` whose `-ing` form is common is read as that form (`talkin` = `talking`), so no dropped-g piece can be rare. T-scrub covers each case. |
| SHOULD: the no-key line's N | §1 and the §4 table: N counts every item on file, including items the minor hold keeps out of the call. It is the same as the opening frame's count. T-block pins it with two items on file and one held. |
| Size and count: no count cap | §1.1 and §2.1: the "at most 20 on file" cap and the `full` refusal are gone. Each secret may be up to 16,000 chars (`size` above that). The route `max` is raised from 16384 to 196608 bytes, so any 16,000-char text in any JSON encoding reaches the module. Nothing is refused for the count. T-store covers 60 items of 16,000 chars, the worst encoding and 16,001 chars. |
| Size and count: per-turn budget | §1.1 adds item parts (frame, full text, first sentence ≤ 300 chars), a fixed block order (`at`, ties by `id`) and `BUDGET` = 8,000 tokens (E), estimated as chars ÷ 4. If every full text fits, every item carries its full text. Past the budget the floor is every frame, plus full text for the newest item, every touched item and every one-sentence item; the rest carry their first sentence and the "That's how it starts" line. A fill then switches others to full text, newest first, skipping any that don't fit. Touched means §5.3's `match` finds the item in the owner's last words (`stats.lastWords`, the request's newest user quote) or his recent thoughts (the request's last 3 assistant messages, and SecretStream's in-memory record of item ids matched in his last 3 replies, §5.4). The budget holds whenever the floor fits; otherwise the block is the floor. Nothing is ever dropped (the fixed line's minor hold is unchanged). §0, §1 and §4 say so. The top paragraph notes that past the budget the spend total also moves with which secrets carry their full text. |
| Size and count: cost line, tests | §1.1's cost line gives the frame, first-sentence and full-text costs, says every secret adds to every turn's cost, and gives the budget's ceiling and the floor case. §8: T-cost asserts the new limits. A new T-budget checks that nothing is refused or dropped, that newest and touched items get their full text (touched even past the budget), the fill order and ties, that the budget holds over 2,000 random stores, first-sentence cutting, determinism and cache stability, and that the fixed lines are unchanged. E2e step 4 gains a budget case driven by the owner's words and one by his thought. Long stand-ins are built by the canary helper, so no file holds them. |
| Lead decisions 1-6 | 1: `H24_secret_seam.md` copied into `hands_build/requests/` (§9). 2: whichever lane is ready first goes first on `serve.py`, `main.js`, `senses.js` and `index.html`; the fixed order on `mind.js` (§9). 3: SEC0 and SEC1 run as cloud builders; `work/secret-s0`, `work/secret-SEC0` and `work/secret-s1` in taylor-rae-boyd are approved (PKG_SECRET.md §0). 4: `P2_secret.md` goes as its own round after FIX7 is verified (§7, §9). 5: `MIND1_secret_mark.md` goes in MIND1's next fix round (§9). 6: the two-minute device check with the owner is added to the post-install checks (§8, PKG_SECRET.md §0 and §5.8). |

### Fix round 1 (independent check of the FW apply, 10 Dec)

An independent check of the FW apply found 3 must-fix and 8 should-fix items. Each is applied as below. The text before
this round is the same `SECRET_SPEC.pre_lead3.md` (no new backup).

| Item | What changed |
|---|---|
| MUST: §1.1 "every item on file … in every block" had no minor-hold exception | §1.1, under the block example: "except an item the minor hold keeps out of that call (§4)". The minor hold (§4) is unchanged. |
| MUST: §1 "Every secret's frame is in every block", and PKG_SECRET.md §3.4, had no minor-hold exception | §1 "He always knows it": "never left out for its size or count (the minor hold, §4, is unchanged)". PKG §3.4: "nothing on file is dropped from the block for its size or count; the minor hold (spec §4) is unchanged". The same qualifier is added in §0 and §1.1 "Size and count", so every place that states it reads the fixed line as unchanged. |
| MUST: §8 T-scrub said every generated form is stop, but the `FOLD_WORDS` are not | T-scrub: "…is stop and never rare, except the `FOLD_WORDS`, which are classed as below and also never rare". The `FOLD_WORDS` list there gains `whore` and `ones`. |
| SHOULD: whole-short missed items cheaper in full | §1.1 Item parts: an item is whole-short when its first sentence is its whole text, or when its full text is no longer than its first-sentence form (` …` and the "That's how it starts" line included). T-budget adds a two-short-sentence case that carries its full text even when the floor passes `BUDGET`. |
| SHOULD: §5.3 (b) read `won't` as a stop form | §5.3 (b): "`won't` folds to `wont`, which is not stop: it stays the word it spells (`FOLD_WORDS`, below)". §5.3 notes that `I'll`, `I'd` and `won't` now count as non-stop tokens in a run, which is the ruling's intent. T-scrub pins it. |
| SHOULD: rule (a) made real words stop (`ones`, `ire`, `is`, `here`) | §5.3 (a) now makes only the pairs English contracts: `m` after `i`; `re` and `ve` after `you`, `we`, `they`, `yall`, the wh- words, `there` and `here` (`ve` after `i` too); `s` after every base but `i`, `you`, `we`, `they`, `yall`; `d` and `ll` after every base but `let`. `ones` (one's) joins `FOLD_WORDS`. T-scrub checks the generator against the common list. |
| SHOULD: §0 left out whole-short items and the fill | §0: "…and the rest their first sentence, or their full text as the budget allows". FOR_THE_OWNER.md: "as many of the rest in full as fit". |
| SHOULD: the touched record didn't say which replies count | §1.1 Touched, §4 "The budget's context", §5.4 Touched record: only replies on calls that carried the mind key are recorded. A keyless reply (an unpaired page, a crafted local caller) is not recorded and pushes nothing out. T-budget pins it. PKG §4.2 and §4.4 say the same. |
| SHOULD: SEC1's branch `work/secret-SEC1` is not among the three approved | Left open for the lead, not resolved here: PKG_SECRET.md §0 (Tree row, decision 3, lead steps before SEC1), §2 (a line before the prompt) and LEAD_secret_order.md ask the lead to approve `work/secret-SEC1` or name the approved branch SEC1 pushes to before SEC1 is sent. |
| SHOULD: PKG §4.2 test file row left out T-budget | PKG §4.2: T-budget is added to `test_secret.py`'s row. |
| SHOULD: requests/P2_secret.md header made a claim DECISIONS doesn't support | The header now says only "Send as its own round after FIX7 is verified (lead decision 4, 10 Dec)". |
