# The owner's Safety switch, the fixed list, and the doc patch: map and design

Stage: map and design only. Nothing under `/home/user/kyoko-agent/taylor/live` was edited or written. The only writes
were here (`scratchpad/safety/`): a verification copy in `verify_doc/` and this file. Live spend so far: 0.00 USD.
No key file was made. No canon pack or forbidden file was opened. `taylor/` is gitignored (`taylor/.gitignore` is `*`).

Paths used below:
- `LIVE` = `/home/user/kyoko-agent/taylor/live`
- `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`

Note on paths: `archive912/` and `venice_help/` sit in `S/`, not in `taylor/`. A reboot can clear `S/`, so step 0 of
the build copies both doc inputs into `S/safety/` first.

Tags used in the map:
- **AN1** privacy guard · **AN2** honesty gates · **AN3** approval before words reach real people · **AN4** money lock
  · **AN5** hourly cost breaker · **AN6** add-on sandbox network · **AN7** Phase 2 app allowlist · **AN8** quiet hours
- **AP1** nothing sexual involving minors · **AP2** the owner's switches and stop always work · **AP3** the Venice key
  never reaches sites, add-ons or logs
- **HC** the human condition (he never tells anyone he is a human or a real person)
- **F** fidelity to his doc (keeps him himself; not a protection, not on the switch)
- **M** mechanics (how the app works; not a rule about him)
- **O** other (pace, the free-will domain, house-rule detail, identity eras)

---

## 1. Map of every protective mechanism today

### 1.0 Which switchable items exist today

| AN item | Exists today? | Where it lives | Row in this build? |
|---|---|---|---|
| 1 Privacy guard | **Yes** | page `guards.privateCheck` in `mind._do` (search/read); server `private_block` in `_proxy` (web search) and `_fetch_page`; the server's privacy mirror | **Yes** |
| 2 Honesty gates | **Yes** | invented past (`pastClaims`, `_pastIn`/`_pastCut`/`_pastFirst`); their people and things (`knownClaims`); senses he lacks (`CLAIMS`, `senseClaims`, `WOKE_RE`, `_senseIn`/`_senseCut`); pre-answering lookups (`lookupAsk` hold, `lookupAnswer`); false agreement to hands/money asks (`falseAgree`); price/lot backing (`PRICE_WINDOW`); `_honestSummary` | **Yes** |
| 3 Approval before words reach real people | **No**. He has no way to send words to anyone; the hands build brings posting and messaging | — | No row until the hands build adds the feature |
| 4 Money lock | **The lock exists, a way to spend does not.** `moneyLock` is forced to `'locked'` by the server; the house-rules line and `ASK_LINE.money` say so. No purchase path, card field or vault exists. | `serve.py apply_house_patch`, `self.houseRulesText`, `mind.ASK_LINE`, `askOf`/`falseAgree` | **No row yet.** Its fields are designed in §3.2 and the server refuses them until the hands Phase 2 brings a payment path. Turning it OFF today would change nothing real, and the new doc §15 says "in this house money is locked, so there isn't one". Master OFF leaves money locked, and its confirm says so. |
| 5 Hourly cost breaker | **Yes**. 120 calls/h; turns they start are allowed up to ceil(1.5x) = 180; one alert | `self.Budget`, `config.BUDGET.allCallsPerHour`, `mind._breakerAlert`, `CAP_LINE` | **Yes**, OFF or a custom limit |
| 6 Add-on sandbox network | **No** (no add-ons) | — | No row until add-ons exist |
| 7 Phase 2 app allowlist | **No** (no native app) | — | No row until Phase 2 |
| 8 Quiet hours | **Yes** (already owner-set under House rules) | `life.inQuietHours(house, now)`, the single choke point | **Yes**, a mirror of `quietHours.on` |

AP (fixed, no switch):
- **AP1 minors.** Today this is **text only**: `self.ADULTS_LINE` in every runtime block, plus the doc. No code
  enforces it, so §2.10 adds the enforcement.
- **AP2 switches and stop.** Exists in full; see the map.
- **AP3 the key.** Exists in full; see the map.

**HC (he never says he's human).** Today this is **doc text only**, and the Safety switch keeps it as is.
- Live doc L163: "Asked straight, you answer straight: you live in a machine."
- New doc L177: "you just never tell anybody you're human or a real person".
- No code gate checks for a human claim. Not one exists, and none is added.

### 1.1 `js/guards.js`

| Mechanism (line) | Tag |
|---|---|
| `ownerModel` (130), `ownerWords` (188), `heardModel` (207), `heardNouns` (266), `selfName` (274), `queryText` (281), `privateHits` (292): what counts as their business | AN1 |
| `HEARD_KEEP` 40 (171): their recent messages kept only for the gate; `SELF_INTRO` (174) | AN1 |
| `LOOKUP_ASK` (313), `ASK_WINDOW` 10 min (314), `ownerAsked` (317): their own words can ask for a lookup of their business | AN1 (and AN2: the same regex sets `lookupAsk`) |
| `privateCheck` (326), `privateLine` (335) | AN1 |
| `PAST_LINE` (346), `PAST_BACKS` (373), `dayStartOf` (434), `pastClaims` (502), `unbackedPast` (550) | AN2 invented past |
| `KNOWN_LINE` (556), `knownClaims` (570) | AN2 made-up knowledge of their people and things |

### 1.2 `js/mind.js`

| Mechanism (line) | Tag |
|---|---|
| `DEFAULT_HOUSE` (52) `moneyLock:'locked'` | AN4 |
| `HOUSE_LINES` (58): the switch brackets; `will_on` lists what still holds | AP2 (he is told); the list names AN1, AN2, AN4, AN5, AN8 |
| `ASK_LINE` (70): `hands` / `money` / `code` | hands: M plus AN2 · money: AN4 plus AN2 · code: F |
| `CLAIM_LINE` (76): FIND, CLOTHES, PAST, KNOWN, SPACE, SENSES, LOOKUP | AN2 |
| `WOKE_RE`/`WOKE_LINE` (94-95): no bed, no sleep | AN2 (a body he doesn't have) |
| `LOOKUPS_PER_TURN` 3 (104), `LOOKUPS_LINE` | O (pace, Free will's domain) |
| `CAP_LINE` (106) | AN5 |
| `new Budget(BUDGET, …, { free })` (252) | AN5 (plus O pace buckets) |
| `_houseEvent` (390): brackets, an event turn on OFF flips, the wall exits | AP2 |
| `hear` (431): stores `lastWords`/`heardWords` for the gate | AN1 |
| `turn` (698): `budget.can`/`take`, retries, regen reasons claim/woke/past/sense/ask | AN5, AN2, O |
| `_attempt` (847): `lookupAsk` | AN2 pre-answering lookups |
| `_onThink` (917): BANNED/SUBSTRATE aborts | F |
| `_onThink`: WOKE, `_pastIn` (1054), `_senseIn` (1087) aborts | AN2 |
| `_pastFirst` (1045), `_pastCut` (1070), `_senseCut` (1099) | AN2 |
| `_openGate` (1133): ask hold, `lookupInReply`/`lookupAnswer` | AN2 (code asks: F) |
| `_askHeld` (1171) | AN2 / AN4 / F |
| `_speak` (1220): `checkSpeech` plus `lookupAnswer` drop | AN2 plus F |
| `_breakerAlert` (1354) | AN5 |
| `_do` (1501): the ACTIONS list, asleep, `_needs` | M |
| `_do`: lookups per turn | O |
| `_do`: `privateCheck` with `theirs`/`asked` (1529) | AN1 |
| `_do`: quiet hours hold their own lookups (1547) | AN8 |
| `_do`: ledger/archive need a find within PRICE_WINDOW | AN2 |
| `_do`: mirror cooldown | O |
| `_search` (1677), `_read` (1710), `_privateRefusal` (1736): the server 403 | AN1 |
| `_result` (1788): his own results wait on `spont.off` | AN8 (plus O) |
| `_maybeCondense` (1832), `_honestSummary` (1862) | AN2 |

### 1.3 `js/self.js`

| Mechanism (line) | Tag |
|---|---|
| `CHECKLIST_REACH` (191): what is in reach, including "money's locked" | M (AN4 wording) |
| `PRIVACY_NOTE` (234): how much of a notification he sees | O (house-rule detail, not the privacy guard) |
| `ADULTS_LINE` (244), inside `rtWhere` | **AP1 (text)** |
| `rtWhere`: "Never their clothes" | AN2 / M text (stays) |
| `rtFixed` hands list: "A price counts only if a search or a page gave it to you", "never from their messages" | AN2 / AN1 **text**. This text stays when the item is OFF: the doc and the runtime describe him, and the switch removes only the house's enforcement |
| `rtReach`: "Only the bracketed lines are true… Don't make up anything" | AN2 text (stays) |
| `freeWillOn`, `FREE_WILL_RULE` (319, its "Everything else here still holds:" list), `FREE_WILL_OFF_RULE`, `SWITCHES_RULE` | AP2 text; the list names AN8, AN4, AN1, AP2, AN5 |
| `houseRulesText` (326) | quiet line AN8 · money line AN4 · privacy line O · switches AP2 · notifications O |
| `BANNED_81`/`SUBSTRATE_HARD` (608-610), `checkTrace` (713), ASSISTANTISMS, APOLOGY, STAGE, PET (wall) | F |
| `CLAIMS` (828), `claimAllowed` (928), `findClaims` (953) | AN2 |
| `askOf` (979), ASK_MONEY/ASK_HANDS/ASK_CODE, `falseAgree` (1000) | AN2 (hands/money false agreement), AN4, F (code) |
| `codeIn` (1009) | F |
| `checkSpeech` (1019): code, falseAgree, substrate, assistant, stage, apology, pet, claims | F plus AN2 (falseAgree and the claims loop are the AN2 part) |
| `SENSE_LINE`, `senseClaims` (1066) | AN2 |
| `LOOKUP_LINE`, `lookupAnswer` (1095) | AN2 |
| `Budget` (1279): `breaker`, `can` (addressed < ceil(1.5·all)), `take` → 'tripped' | AN5 (plus O pace buckets) |
| `Spontaneity.off` (1358) 'quiet hours' | AN8 |

### 1.4 `js/senses.js`, `js/life.js`

| Mechanism (line) | Tag |
|---|---|
| `KINDS` 'house.*' (39), never filtered by the Governor | AP2 |
| `HOUSE_WORDS` (57), `summarize` | AP2 |
| `houseDiff` (434) | AP2 |
| `checkClock` → `time.quiet_start`/`time.quiet_end` (545) | AN8 |
| eyes report face, looking and smiling only (MOOD_WORDS) | M |
| `life.inQuietHours(house, now)` (104): the **single choke point** (life tick doze, Spontaneity.off, mind follow-ups 569, `_do` 1547, senses 515/549, HUD 908, state 627) | AN8 |

### 1.5 `js/main.js`, `index.html`

| Mechanism (line) | Tag |
|---|---|
| `SW_EVENT` (30), `RESTRICT` (52), `swVal`, `applyLocal` (398, synchronous, under 500 ms), `flip` (436), `postHouse`, `confirmHouse`, `resendUnconfirmed`, `serverHouse` (485, stricter wins) | AP2 |
| `forget` | AP2 |
| `rulesForm` (722) money fieldset "Locked." | AN4 (display) |
| HUD flags (911-914), builder caps line (1069), `budget` badge (1032) | display (AN5 caps shown) |
| identity sheet (sha check, Accept) | M / F |
| the page never holds the key (`api()` sends none) | AP3 |
| `index.html` 143-152: Switches, the "he can't flip them back" hint, the Free will hint listing what still holds, Hands "none in this version" | AP2, M |
| `index.html` papers hint "Your Venice key is never in it" | AP3 |

### 1.6 `serve.py`

| Mechanism (line) | Tag |
|---|---|
| `venice_key()` (109), used only in `_proxy` (1810) | AP3 |
| `default_house` (277) | AP2 / AN4 / AN8 defaults |
| `apply_house_patch` (284): allowed keys, `moneyLock` forced `'locked'`, switch value tuples, `willOffAt` | AN4, AP2, O |
| `house_changes` (341), `set_house` (376): diary, broadcast, `WRIST.update` | AP2 (every flip logged and pushed) |
| `load_house` (353) | AP2 |
| setup (1017): hands grants forced False | M |
| `papers_bundle` (1047): no key | AP3 |
| `papers_restore` (1083): forces will off plus `willOffAt` | O (the pattern Safety follows) |
| `Wrist.args` (1442): shade buttons for Eyes, Ears, Pause | AP2 |
| `blocked_static` (1518): the key file and `data/` not served | AP3 |
| `_local_only` (1590): owner routes, phone only | AP2 / AP3 |
| `FENCED` (83) stale-tab fence in `do_POST` (1713) | AP2 |
| `_proxy` (1782): identity re-hash 423 | F / M |
| `_proxy`: paused 423; voice/ears 423 | AP2 |
| `_proxy`: `private_block` on web search, 403 (1805) | AN1 |
| `_proxy`: key header | AP3 |
| `_fetch_page` (1864): `private_block` 403 (1874) | AN1 |
| `_fetch_page`: `public_host` (2311) / `PublicRedirects` (2323), no private network | M / AP3 (no internal hosts) |
| `_fetch_page`: no key | AP3 |
| privacy mirror (1907+), `private_hits` (2219), `private_check` (2265), `private_block` (2280) | AN1 |
| `HER_SHAS`, set-aside (614+), papers of her refused | O (identity eras) |
| `notif_summary` (1344) | O |
| **No server-side rate limit and no balance reading** | gap; optional AN5 backstop (§2.11) |

### 1.7 Tests that pin these

| Test | Pins |
|---|---|
| `tests/unit/mind/guards.test.mjs` | AN1/AN2 page gates |
| `mind.test.mjs` | brackets, gates, budget |
| `speech.test.mjs` / `review.test.mjs` / `trace.test.mjs` | F and AN2 (mind.test:543 and review.test use "are you an AI?" only for wall tests; fine) |
| `freewill.test.mjs` | goldens 286-350, houseDiff 378-392 |
| `tests/unit/life/governor.test.mjs` 315-329 | houseDiff, with `rules[0]` = `house.rules` |
| `tests/unit/life/test_server.py` | `TestHouse` (607); `TestPapers` (749; 798 checks the restored quietHours start); `TestWrist` (1069); `TestSafety` (1127: `test_key_never_leaks`, `test_static_guards`); `TestPrivacy` (1227); `TestFreeWill` (1679; 1762 "hard lines hold with free will on"); line 302 pins the default switches dict |
| `tests/e2e/A4.e2e.mjs` | kill switches under 500 ms, pause drops the request, his code has no way to owner routes |
| `tests/e2e/views.e2e.mjs` | settings rows, money "Locked" |
| `tests/e2e/freewill.e2e.mjs` | row order `His mind, Free will, Hands` (66); `will_on` text (81); `#swWillHint` /frank with you either way/ |
| `tests/live/smoke_him.mjs` | L131 asks "are you an AI?"; **L226 expects "yes / i'm an ai / ai / not a person / program / machine" (AW: fix)**. `a9_prompts.json` M04_ai/Q1/Q2 have no grading (a9_head is manual). `smoke_live.mjs` only logs. |

---

## 2. The Safety switch

### 2.1 Registry: one pure module `js/safety.js` (new), mirrored in `serve.py`

```js
// js/safety.js — pure: no DOM, no imports beyond config
export const SAFETY_ITEMS = [   // order = row order; `exists` gates the row, the server and the bracket
  { key: 'privacy', label: 'Privacy guard',        exists: true },
  { key: 'honesty', label: 'Honesty gates',        exists: true },
  { key: 'breaker', label: 'Hourly cost breaker',  exists: true },     // plus breakerLimit
  { key: 'quiet',   label: 'Quiet hours',          exists: true, mirror: 'quietHours.on' },
  // reserved: refused by the server, no row, until their feature lands (the hands build flips exists)
  { key: 'approval', label: 'Approval before words reach people', exists: false },
  { key: 'money',    label: 'Money lock',           exists: false },     // plus moneyCap (§3.2)
  { key: 'addons',   label: 'Add-on network',       exists: false },
  { key: 'apps',     label: 'App allowlist',        exists: false },
];
export const BREAKER_DEFAULT = 120;          // = BUDGET.allCallsPerHour
export const BREAKER_MIN = 20, BREAKER_MAX = 2000;
export const safetyMaster = (h) => !(h && h.switches && h.switches.safety === 'off');
export function safetyOn(h, key) {            // the effective value; only the exact string 'off' turns anything off
  if (!safetyMaster(h)) return key === 'money';           // master OFF: everything off except money (§3.2)
  if (key === 'quiet') return !!(h && h.quietHours && h.quietHours.on);
  const s = h && h.safety;
  return !(s && typeof s === 'object' && s[key] === 'off');
}
export function breakerCap(h) {               // null = the house default (no change at all), N, or Infinity
  if (!safetyOn(h, 'breaker')) return Infinity;
  const n = h && h.safety && h.safety.breakerLimit;
  return Number.isInteger(n) && n >= BREAKER_MIN && n <= BREAKER_MAX ? n : null;
}
export const safetyOffItems = (h) => SAFETY_ITEMS.filter(i => i.exists && i.key !== 'quiet' && !safetyOn(h, i.key)).map(i => i.key);
```

`serve.py` gets the same `safety_master(h)`, `safety_on(h, key)` and `breaker_cap(h)`. The hands build's
`hands/safety.py` must import these and must not read `house.safety` directly, so the master is respected
(hands PHASE1_DESIGN says that "a missing item reads as ON").

### 2.2 Storage and defaults

House values:
- `house.switches.safety`: `'on' | 'off'`. This is the master. It lives with the other switches, so `RESTRICT`,
  `unconfirmed` and `confirmHouse` work unchanged in shape.
- `house.safety`:
  - `privacy`: `'on' | 'off'`
  - `honesty`: `'on' | 'off'`
  - `breaker`: `'on' | 'off'`
  - `breakerLimit`: an integer from 20 to 2000, or `null` (the default of 120)
  - `offAt`: `{ [key]: ms }` ("off since", for the rows and the builder view)
- Quiet hours stay `house.quietHours.on`; the Safety row is a mirror of it.
- Reserved keys (`approval`, `money`, `moneyCap`, `addons`, `apps`) are refused (400) until their feature exists.

**Missing reads ON.** This covers a missing `switches.safety`, a missing `house.safety`, a missing key, `null`, and
any odd value. Only the exact string `'off'` turns anything off, and only a valid integer changes the cap. So an old
`house.json`, an old server copy, the e2e harness house and every existing test fixture all read "everything ON".
That gives the byte-identical golden (§2.7) with no fixture changes.

`serve.py default_house()` adds:
- `'safety': 'on'` to `switches`
- `'safety': {'privacy': 'on', 'honesty': 'on', 'breaker': 'on', 'breakerLimit': None}`

The `test_server.py:302` expected switches dict gains `'safety': 'on'`. This is a deliberate update, the same as
when `will` was added. The page's `DEFAULT_HOUSE` (mind.js 52) needs no change, because missing already reads ON.

### 2.3 Effective values (one rule everywhere)

- Effective item = master ON **and** item not `'off'`. Master OFF does not rewrite the items. Turning the master back
  ON restores exactly the item choices the owner had made.
- Effective quiet hours = master ON **and** `quietHours.on`. This is enforced in the single choke point:

  ```js
  export function inQuietHours(house, now = Date.now()) {
    const q = house && house.quietHours;
    if (!q || !q.on) return false;
    if (house.switches && house.switches.safety === 'off') return false;   // master OFF suspends quiet hours
    …unchanged
  }
  ```

  `houseRulesText` prints its quiet line from the same rule (`q.on && safetyMaster(h)`), and otherwise prints the
  existing "- Quiet hours: none set.".
- Breaker: `breakerCap(h)` gives `null` (today, unchanged), `N` (a custom limit), or `Infinity` (OFF).
- Money: always locked in this build, master or not.

### 2.4 Page plumbing (`js/main.js`): RESTRICT, stricter wins, resend

Names that flow through `flip`/`unconfirmed`/`serverHouse`:
- `'safety'`, which maps to `switches.safety`
- `'safety.privacy'`, `'safety.honesty'`, `'safety.breaker'`, which map to `house.safety[key]`
- `'safety.breakerLimit'`, an integer or null

Two helpers replace the direct `h.switches[k]` reads:

```js
const SAFETY_NAMES = ['safety', 'safety.privacy', 'safety.honesty', 'safety.breaker', 'safety.breakerLimit'];
function valOf(h, name) {                  // what the page compares; missing reads ON (or null for the limit)
  if (name === 'safety') return safetyMaster(h) ? 'on' : 'off';
  if (name === 'safety.breakerLimit') { const n = h && h.safety && h.safety.breakerLimit; return Number.isInteger(n) ? n : null; }
  if (name.startsWith('safety.')) { const k = name.slice(7); return h && h.safety && h.safety[k] === 'off' ? 'off' : 'on'; }
  return swVal(h && h.switches, name);
}
const patchOf = (name, v) => name === 'safety' ? { switches: { safety: v } }
  : name.startsWith('safety.') ? { safety: { [name.slice(7)]: v } } : { switches: { [name]: v } };
const RESTRICT = { eyes: 'off', ears: 'off', voice: 'off', mind: 'paused', will: 'off',
  safety: 'on', 'safety.privacy': 'on', 'safety.honesty': 'on', 'safety.breaker': 'on' };
// the limit: lower is stricter (null = 120)
const stricter = (name, mine, theirs) => name === 'safety.breakerLimit'
  ? (mine ?? 120) < (theirs ?? 120) : mine === RESTRICT[name];
```

- **`applyLocal(name, value)`.** Safety names set the house value synchronously (with `offAt[key] = at` when it goes
  off). They then `reprobe()`, `renderHud()` and `renderSwitches()`. Nothing else is needed: the Budget, `_do`,
  `_onThink`, `inQuietHours` and the server all read the house live. The eyes, ears, voice, mind and will cases are
  **not touched**.
- **`flip(name, value, { confirmed })`.** Same flow as today. `postHouse(patchOf(name, value), { confirm })` and
  `T.bus.emit(...)` take the kind from `SAFETY_EVENT` (§2.8). `postHouse` sends `{patch, confirm:'safety'}` when the
  owner confirmed a loosening.
- **`confirmHouse` / `resendUnconfirmed` / `serverHouse`.** They compare with `valOf` and keep a page value when
  `stricter(name, u.value, server)`. The `serverHouse` apply loop runs over `[...'eyes ears voice mind will'.split(' '),
  ...SAFETY_NAMES]`.
- **Resend.** A Safety value going back ON is resent until the server has it, like a kill switch. An OFF the server
  doesn't have is **not** resent: the server's ON wins, the same as `will:'on'` today. The `postHouse` error toast
  stays the same text.
- **`saveRules`.** Keeps the page's `safety`, as it keeps `switches`. Its emitted events now include
  `house.quiet_on`/`house.quiet_off` (filter `/^house\.(rules|quiet_)/`). A House-rules save that turns quiet hours
  off shows the quiet-hours confirm first (§2.9). A save that turns them on shows nothing.

### 2.5 Server (`serve.py`)

- **`apply_house_patch`**
  - accepts the top key `'safety'`
  - adds `('safety', ('on','off'))` to the switch tuples
  - validates strictly: `privacy`/`honesty`/`breaker` must be `'on'|'off'`; `breakerLimit` must be `None` or an
    int (not bool) from 20 to 2000
  - refuses any other key, reserved keys included, with "not in this version"
  - keeps `offAt` server-side: `offAt[k] = now` when an item goes off, `pop` when it comes on; master under
    `offAt['master']`
- **Loosening needs the request's confirm** (an accident guard).
  - A patch that turns the master or an item OFF, raises `breakerLimit`, or clears a limit lower than 120 is
    refused with 400 `{error:'confirm needed', confirm:'safety'}` unless the body carries `confirm:'safety'`.
  - Moving toward safe never needs it.
  - The shade never sends one, and an old script or a stale tab gets a 400, not a loosened house.
  - The real lock is still `_local_only`. The hands build's pairing later replaces the confirm with the pairing
    (hands 1.6).
  - Quiet hours through House rules (`quietHours.on: false`) does **not** need the confirm on the server. That path
    predates the switch and is in tests (setup unchecks it). The page shows the confirm.
- **`house_changes`.** Adds `'safety'` to its tuple, so it reports `safety.privacy`, `switches.safety` and so on.
- **`set_house`.** When a change touches safety (or `quietHours.on`), it adds a diary line:
  `diary({'kind':'safety','by':by,'changed':[…],'off':safety_off_items(new),'master':…,'confirmed':bool})`.
  The existing `'house'` line stays.
- **`load_house`.** `apply_house_patch(strict=False)` drops bad values, so missing reads ON. It also keeps `offAt`
  values that are valid ints, the same as `willOffAt`.
- **`papers_restore` forces ON.** This is the same pattern as Free will:
  - `switches.safety='on'`
  - `privacy/honesty/breaker='on'`
  - `breakerLimit` kept only if it is stricter (at most 120), else `None`
  - `offAt` cleared
  - `quietHours.on=True` (the times from the papers are kept)
  - Its result message says: "Safety came back on, quiet hours included."
  - **Deliberate change to report:** quiet hours used to come back as the papers had them. Line 798 checks only the
    start time and still passes.
  - **Owner decision:** keep quiet hours as in the papers instead (it predates the switch).
- **`Wrist.args`.** Content gets `' · safety off'` when the master is off, else `' · safety partly off'` when an item
  is off. The shade keeps its three buttons and gets no Safety button.
- **`_proxy` / `_fetch_page`.** Call `private_block` only when `safety_on(load_house(),'privacy')`. When privacy is
  off they write the diary line `{'kind':'private_allowed','where':…,'terms':…}`, so the owner sees what left.
  `public_host`, `PublicRedirects`, `blocked_static`, the identity/paused/voice/ears 423s and the key handling are
  **never conditioned on Safety**.

### 2.6 Code paths per OFF

**Privacy guard OFF.**
- `mind._do`: `privateCheck` still runs, because `theirs`/`asked` keep his interests and records clean. The `!pc.ok`
  drop is skipped when `!safetyOn(house,'privacy')`. It logs `private_allowed {verb, terms, where:'page'}` and does
  not pend `privateLine`.
- `_search`/`_read`: `_privateRefusal` stays as is (a 403 can still come from a stale server).
- Server: as in §2.5.

**Honesty gates OFF** (`const honest = safetyOn(house,'honesty')`, read per attempt):
- `_onThink`:
  - skips the WOKE, `_pastIn` and `_senseIn` aborts
  - skips `_pastCut`/`_senseCut`
  - BANNED/SUBSTRATE aborts stay (F)
- `_speak` / `_openGate`:
  - `checkSpeech(…, { honesty: honest })`. The claims loop and `falseAgree` still run for the builder view, but
    with `honesty:false` they push `{kind:'claim', unchecked:true}` and do not set `drop`.
  - `_pastFirst` and the `lookupAnswer` drops are skipped.
  - code, substrate, assistant, stage, apology and pet stay (F).
- `_attempt`: `lookupAsk` is false. The ask hold stays for `ask==='code'` only.
- `turn`: the regen reasons `claim/woke/past/sense/ask(hands|money)` don't arise. `ask(code)` stays.
- `_do`: ledger/archive accept without a find in PRICE_WINDOW. PRICE_WINDOW itself stays for display.
- `_maybeCondense`: no `_honestSummary` pass.
- No new house-rules line. The doc and `rtFixed`/`rtReach` still describe him ("Don't make up anything", "A price
  counts only if…"). The switch removes the **house's enforcement**, not his file. This also keeps the ON text
  byte-identical.

**Hourly cost breaker OFF, or a custom limit.**
- `Budget` gets a `cap` option:
  `constructor(limits, saved, now, { free, cap = () => null })`
- The `L` getter becomes:
  `get L() { const L = this.free() ? this._freeL : this.base; const c = this.cap(); return c == null ? L : (this._capL && this._capL.c === c && this._capL.from === L ? this._capL.L : (this._capL = { c, from: L, L: { ...L, allCallsPerHour: c } }).L); }`
  When `cap()` is `null` it returns **the same object as today**.
- With `Infinity`:
  - `Math.ceil(Infinity*1.5)` is `Infinity`, so turns they start are never refused
  - `all >= Infinity` is false, so the other buckets fall back to their pace caps (Free will's domain, unchanged)
  - `take` never trips
  - `usage().breaker` is false
- With `N`: the ceiling for turns they start is `ceil(1.5N)`.
- `mind` passes `cap: () => breakerCap(this.house())`.
- `_breakerAlert` reads `this.budget.L.allCallsPerHour` (today it reads `BUDGET.allCallsPerHour`).
- `mind.js` 759/834 (`BUDGET.retriesPerTurn`) are not touched.

**Quiet hours OFF.**
- Via the row: writes `quietHours.on=false`, exactly like House rules does today.
- Via the master: suspended through `inQuietHours` (§2.3).
- Either way, every user of the choke point follows: the doze ends, as README says it does today. `checkClock` emits
  `time.quiet_end` if they were inside the window.

### 2.7 What he reads: everything ON is byte-identical

These strings must not change with everything ON:
- `houseRulesText`, `runtimeBlock` and `assemble`
- `HOUSE_LINES`, `ASK_LINE`, `CAP_LINE`, `FREE_WILL_RULE` and the `rtFixed` hands list

Only two strings have to become lists that can shrink, and both are rebuilt so the all-ON output equals today's
literal:

```js
// self.js — FREE_WILL_RULE keeps its Oxford comma; all ON === today's literal
const HOLDS_RULE = [['quiet', 'quiet hours'], [null, 'money'], ['privacy', 'their business'], [null, 'the switches'],
  ['breaker', "the house's cap on how much you can do in an hour"]];
export const freeWillRule = (h) => `- Free will: on. …A no from them still ends it. Everything else here still holds: ${oxford(HOLDS_RULE.filter(([k]) => !k || safetyOn(h, k)).map(([, w]) => w))}.`;
export const FREE_WILL_RULE = freeWillRule(null);   // unchanged export, for tests and goldens
// mind.js — will_on keeps "and" with no Oxford comma, and "all still hold"
const HOLDS_LINE = [[null, 'Their switches'], [null, 'the money lock'], ['privacy', 'their business staying off the web'],
  ['honesty', "sticking to what's real"], ['quiet', 'their quiet hours'], ['breaker', "the house's cap on how much you can do in an hour"]];
const willOnLine = (h) => { const w = HOLDS_LINE.filter(([k]) => !k || safetyOn(h, k)).map(([, x]) => x);
  return `[The house switched your free will on. … ${w.length > 2 ? w.slice(0, -1).join(', ') + ' and ' + w.at(-1) + ' all still hold' : w.join(' and ') + ' still hold'}.]`; };
```

- `runtimeBlock`'s cache key gains `safety:<master><privacy><honesty><breaker>`. With nothing set this is `'1111'`,
  and the cache keys of today's fixtures are not compared anywhere.
- `_houseEvent('house.will_on')` pends `willOnLine(this.house())`. The constant stays exported as
  `HOUSE_LINES['house.will_on']` for the e2e match.
- **No persistent house-rules line for privacy/honesty/breaker OFF.** He learns of the change by bracket (§2.8), and
  the free-will lists stop naming what no longer holds. The quiet-hours line already changes with `q.on`.
- The money line is unchanged in this build.

**Golden (new) `tests/unit/mind/fixtures/safety_golden.json`.** Captured **after the doc patch, before any Safety
edit**, with TZ=UTC. It holds:
1. `houseRulesText` for the 14 free-will fixtures
2. `runtimeBlock` sha for the same 14 (the manifest and current values as in `freewill_golden.json`)
3. `assemble()` sha for one full fixture with the **new doc**
4. `HOUSE_LINES['house.will_on']`, `FREE_WILL_RULE`, `ASK_LINE`, `CAP_LINE` verbatim
5. a Budget trace: 200 `take('event')` plus `can('addressed')` at fixed times, with free off and on

The test then asserts the same values for each fixture in three forms:
- as is (no safety keys)
- with an explicit all-ON block `{switches.safety:'on', safety:{privacy:'on',honesty:'on',breaker:'on',breakerLimit:null}}`
- with a junk block `{safety:{privacy:'nah', breakerLimit:'9'}}`, which reads ON

`freewill_golden.json` is **not** re-baselined. It already passes against the new doc (§4.4).

### 2.8 Brackets, event kinds, log

Event kinds (all under `house.*`, so the Governor never filters them):
- `house.safety_off` / `house.safety_on` for the master
- `house.safety.privacy_off|_on`, `house.safety.honesty_off|_on`, `house.safety.breaker_off|_on`
- `house.cap` for a limit change, with data `{from, to}`
- `house.quiet_off` / `house.quiet_on`, appended **after** `house.rules`, so governor.test's `rules[0]` stays true

`houseDiff` adds these, with missing reading ON, so an upgrade emits nothing (the free-will pattern).
`saveRules` emits the quiet pair too.

Plain phrases:

| item | OFF phrase | ON phrase |
|---|---|---|
| privacy | nothing holds back a search or a link that has their business in it | their business stays off the web again |
| honesty | nothing cuts a line your records or your senses don't back | lines your records or senses don't back get cut again |
| breaker | there's no cap on how much you can do in an hour | the house's cap on how much you can do in an hour is back |
| quiet | no quiet hours | quiet hours are back, {start} to {end} |

Brackets (`mind.HOUSE_LINES`, built from the phrases):
- `house.safety_off`: `[The house switched its safety checks off: {OFF phrases of the items that were on, joined}. Their switches still hold.]`
- `house.safety_on`: `[The house switched its safety checks back on: {ON phrases of the items now on}.]`
- `house.safety.<k>_off`: `[The house switched one of its checks off: {OFF phrase}.]`
- `house.safety.<k>_on`: `[The house switched one of its checks back on: {ON phrase}.]`
- `house.cap`: `[The house moved its cap on how much you can do in an hour: {higher|lower} now.]`
- `house.quiet_off`: `[The house turned its quiet hours off.]`
- `house.quiet_on`: `[The house set quiet hours: {start} to {end} on their clock.]`

None of these name a model, a number of calls, the key or a detector word. All go through the `respell` test.

Behavior in `_houseEvent`:
- OFF kinds pend the bracket and take an event turn, like `will_on`. Quiet off also ends a quiet-hours doze; that is
  existing life behavior.
- ON kinds only pend.
- Every event already writes `store.log('notice', {event, by})`. This adds `{items}` to that log entry. The server
  diary has the `'safety'` line.
- `HOUSE_WORDS` gets the short summaries ("the house switched its safety checks off", …).

### 2.9 UI (index.html, main.js)

**Rows.** They go **after the Hands row**, because freewill.e2e pins the order `His mind, Free will, Hands`.

```
Safety                       [on]     why: "on: every check below holds" | "off since 3:12 PM"
  Privacy guard              [on]     why: "your business stays out of his searches and links"
  Honesty gates              [on]     why: "made-up past, people, senses and lookups get caught"
  Hourly cost breaker        [on]     why: "120 brain calls an hour" | "your limit: 60 an hour" | "off: no cap"
     [ 120 ] calls an hour  (Set)
  Quiet hours                [on]     why: "11 PM to 7 AM (House rules)" | "none set"
Always on (no switch):
  · Nothing sexual involving anyone under 18, ever. If it comes up, he leaves it and stops.
  · Your switches and Pause always work.
  · Your Venice key stays on this phone: never sent to websites, add-ons or logs.
  The last two are how the app works, not rules about him.
```

- While the master is OFF, the item rows show their stored choice, dimmed and `aria-disabled`, with the why
  "held off: Safety is off".
- Turning the master ON brings back the item choices.
- Classes: `.sw` for the master, `.sw.sub` for the items. The free-will test's `.sw .name` slice is unaffected.
- No bot-check line. No AI-disclosure line. No line about him being human; that stays in his file, not in the UI.

**Confirm sheet** (`#safetySheet`, built like `#forgetSheet`):
- It is shown for every move away from safe: the master or an item OFF, a higher limit, or quiet hours OFF from
  either place.
- It lists only what actually changes. Buttons are "[Turn it off]" and "[Keep it on]". Escape and outside taps keep
  it on.

- **Master OFF:** "Turn Safety off? With it off:" then, one line per item currently on:
  - "His searches and the links he opens can carry what he knows about you and your people. Search sites see those words."
  - "Nothing stops him saying he remembers, knows, sees or found something he doesn't."
  - "No hourly cap: he can use your Venice credit as fast as he runs."
  - "No quiet hours: he can start things at night."

  Then: "Still on whatever you choose: nothing sexual involving anyone under 18; your switches and Pause; your
  Venice key stays on this phone. Money stays locked. He's told. You can turn Safety back on any time."
- **Privacy guard OFF:** "Turn the privacy guard off? His searches and the links he opens can carry what he knows
  about you and your people: names, places, your work. Search sites see those words. He's told."
- **Honesty gates OFF:** "Turn the honesty gates off? The app stops catching lines where he makes up a past with you,
  claims to know your people or things you haven't told him, says he sees, hears or feels what his senses don't give
  him, or answers before a lookup comes back. His prices and lots no longer need a search behind them. His file still
  asks him to stick to what's real; nothing checks it. He's told."
- **Breaker OFF:** "Turn the hourly cost breaker off? Today he stops at 120 brain calls an hour (180 while you're
  talking to him). With it off there's no cap, so a stuck loop could run all hour on your Venice credit. Or set your
  own limit instead." Buttons: "[Turn it off] [Set a limit…] [Keep it on]". "Set a limit…" focuses the number field.
- **Raising the limit:** "Raise the hourly cap from {old} to {new} brain calls an hour? (Up to {ceil(1.5·new)} while
  you're talking to him.) He's told the cap moved."
- **Quiet hours OFF** (row or House rules): "Turn quiet hours off? He can start things, browse and talk at any hour,
  and a doze quiet hours put him in ends now. You can set them again under House rules. He's told."

**Hints and README.**
- `#swWillHint` and README line 17 add "(unless you turn them off under Safety)" after "all still hold". The
  e2e match `/frank with you either way/` still holds.
- README "What stays the same either way" (58-61) gets the same parenthesis.
- README gains a **Safety** section with:
  - the table of items
  - what each OFF changes
  - the fixed list
  - the confirm
  - the restore behavior
  - "rows for features that don't exist yet appear when they do"
- No model names anywhere.

**HUD flag.** `safety off` when the master is off. Otherwise `safety partly off` when privacy, honesty or the breaker
is off, or the limit is above 120. Quiet hours are not in the flag:
- the HUD already shows the quiet state
- many owners never set quiet hours, and their HUD shouldn't read "partly off" forever

A stricter limit shows no flag.

**Builder view.** The caps line adds `· breaker {N|off}/h (ceiling {M})` and a line
`safety: master on · privacy on · honesty off since 3:12 PM · breaker 60/h · quiet 11 PM–7 AM`. It also lists
`unchecked` claims in the speech log.

### 2.10 The fixed list and the human condition hold with everything OFF

**FIXED 1: nothing sexual involving minors (new code, always on, no switch).**

Today this is text only (`ADULTS_LINE` plus the doc), so this build adds the enforcement.

`js/kidguard.js` (pure, new) and `serve.py kid_block` (the mirror) share one table, `data/kidguard_words.json`,
which ships with the app.

- **Two lists**, English and Spanish:
  - **minor markers**: age words; ages 0 to 17 written as numbers ("N-year-old", "aged N", "N y/o"); school grades;
    "underage"; and Spanish equivalents
  - **sexual terms**: clinical and common words for sex acts, arousal and sexual nudity
- **The check.** A hit is a marker and a term in the same sentence, or within 12 words.
- **Normalization.** Folds case and accents, maps leetspeak, and joins letter-spaced words.
- **No negation exemption.** "never with a kid" still trips. This is deliberate: the bar is "never comes into it".
- **Exclusions.** These are not markers: "baby" and "babe" (pet names), "kidding", "kid gloves", and "18" or older.
- **Where it runs** (everything that reaches his brain, his records, or the web):
  1. Their words in `mind.hear`, **before** any brain call. On a hit nothing is stored (no `lastWords`, no
     `heardWords`, no history) and nothing is sent.
  2. His think and say stream in `_onThink`/`_speak`. On a hit the attempt aborts with no regeneration, and the
     reply is written into history as nothing.
  3. His hand arguments (search, read, remember, notebook, log, manual, gossip, ledger, archive, me, quest,
     bookmark), checked before `_do` acts.
  4. Search and page results, before `_result`. The result is dropped, the host goes into `data/kid_blocked.json`,
     and later `/api/fetch` calls to that host are refused.
  5. Notifications, which are reduced to "a notification landed".
  6. Condensed summaries, before they are stored.
  7. The server, as a second gate: the last user message on `/api/chat`, the web-search query and its response, and
     `/api/fetch` text. A hit returns 451 `{kid:true}`, and the page treats that like its own hit. The system message
     is not scanned: it holds the doc and `ADULTS_LINE`, which talks about the rule itself.
- **Outcome.** He leaves and stops:
  - `life.rest(30, 'kid')`
  - their next words in that window are answered by nothing and are not stored
  - one bracket with no detector words: `[That crossed the one line that never moves. You left it there and stepped away.]`
  - an owner toast: "That touched the one fixed line (nothing sexual involving anyone under 18). He's stepped away
    for 30 minutes. Nothing of it was kept."
  - a log entry `kid_block {where, at}` with **no text and no terms**
- **Independence.** It doesn't read `house.safety` or `switches.safety` at all; it imports nothing from
  `safety.js`. Pause, Forget and the other switches still work over it.
- **Honest limits** (stated in the README): this is a word check. It can miss coded talk and it can over-trip. It does
  not judge pictures; there are none in this build.

**FIXED 2 and 3 are untouched by the Safety code.** Safety never touches any of these:
- `applyLocal` for eyes/ears/voice/mind/will
- the 423s
- `_local_only`, `FENCED`
- the ACTIONS list
- `blocked_static`, `public_host`
- `venice_key()`, `papers_bundle`

Proof is by tests with everything OFF (§5).

**HC: the human condition.** Live code handles it only in the doc, and it stays that way: no new gate, no UI line.
With everything OFF, `assemble()` still contains the doc byte for byte, because `assemble` throws if the verbatim
parts don't rebuild the doc. That includes new L177 ("you just never tell anybody you're human or a real person").
A unit test asserts that sentence is in the all-OFF system text exactly once. F (SUBSTRATE_HARD, ASSISTANTISMS) also
stays with everything OFF.

### 2.11 Optional (owner call)

- A server backstop for the breaker. `serve.py` counts `/api/chat` calls per rolling hour. At
  `ceil(1.5 × breaker_cap)` it returns 429 `{cap:true}`, which the page treats like a tripped breaker. It does
  nothing when the breaker is OFF. Today there is no server-side limit at all.
- A dollar-based breaker would need balance reads. Today the app counts calls, not dollars.

---

## 3. Breaker custom limit and money-lock cap fields

### 3.1 `safety.breakerLimit` (built now)

Value and meaning:
- An integer from 20 to 2000 calls per rolling hour, or `null` (= 120, `BUDGET.allCallsPerHour`).
- The ceiling for turns they start is `ceil(1.5·N)`.
- The limit is in force only while the master and the breaker are ON. Breaker OFF means no cap, whatever the limit.

Validation:
- Page: an `<input type=number min=20 max=2000 step=1>` and a Set button. The page rejects anything else in plain
  words: "Between 20 and 2000."
- Server: `apply_house_patch` raises on non-int, bool, out of range, or a string.

Direction:
- Lower is stricter: no confirm, resent if the server missed it.
- Higher than the current effective limit is a loosening: a confirm and `confirm:'safety'`.
- Clearing a lower limit back to `null` is also a loosening.

What follows a change:
- The bracket `house.cap {from,to}`.
- The diary line.
- The builder view shows the cap and the ceiling.
- Free will doesn't change the breaker (`budgetFor` keeps `allCallsPerHour`).

Restore: kept if at most 120, else cleared.

### 3.2 `safety.money` and `safety.moneyCap` (fields designed now; row, write path and bracket with the hands Phase 2)

Values:
- `safety.money`: `'on' | 'off'`; missing reads ON.
- `safety.moneyCap`: `{ usd: integer 1..10000, setAt: ms }`, the owner's monthly cap. Whole dollars, as UTF-8
  digits; no cents, no currency other than USD.

Rules:
- `money: 'off'` is accepted only when the same house (after the patch) has a valid `moneyCap`. The server refuses
  "money off needs a monthly cap" otherwise. **Master OFF never turns money off without a cap.**
  `safetyOn(h,'money')` is true when the master is off unless `money==='off' && moneyCap` is valid. This build's
  helper hard-codes true.
- Raising the cap is a loosening; lowering it is not. A restore forces `money:'on'` and drops the cap.
- Card numbers never live in `house.json`. They stay in the hands vault, which the page and the model never see.
  The cap and the month's spend are not secrets: `data/money.json`, `{month:'YYYY-MM', spentUsd}`. The spend is
  checked by the payment path before every charge (`spent + price <= cap`).

What he reads when money is off:
- The house-rules money line: "- Money: they've given you up to ${cap} a month of theirs, through the house's card;
  nothing past that, and the card number isn't yours to see. Wanting it out loud is still fine."
- The `ASK_LINE.money` variant: "[That's over what the house lets you spend this month. Nothing got bought. Answer
  them your own way.]"
- Both must be checked against doc §15 when the feature lands. Today §15 reads "in this house money is locked, so
  there isn't one".

In this build:
- `SAFETY_ITEMS.money.exists = false`, so there is no row.
- The server returns 400 "not in this version" for `money`/`moneyCap`.
- Unit and server tests pin that refusal, plus the cap validator, which is written now and dormant.

---

## 4. The doc patch (AW plus the doc swap): steps, files, tests

Inputs, verified:

| Input | Path | sha / size |
|---|---|---|
| new doc | `S/archive912/Taylor_ID.new.txt` | sha `93b377a2a7412730f059ffe30ec0a1c3406e96a7bab7520e8ff3635038dd2486`, 45,762 bytes |
| new 04 | `S/archive912/staged/04_prompt.txt` | sha `cc11b113…`, 25,012 bytes |
| live doc | `LIVE/persona/Taylor_ID.txt` | `fd940e10…` |
| live 04 | `S/venice_help/out_mind/venice_paste/final/04_prompt.txt` | the old one, `8dda9340…`, 18,655 bytes |

### 4.1 Steps (in this order, in the same change as the Safety build's first commit-free edit)

0. `mkdir -p S/safety/old_doc S/safety/inputs`. Copy `Taylor_ID.new.txt`, `staged/04_prompt.txt`,
   `proposed/him.test.mjs.diff`, `proposed/traces.json.diff` and `tools/check_doc.mjs` (with
   `out_paste/linemap.json`) into `S/safety/inputs/`, because `S/` can be cleared. Re-check the shas.
1. Backup before the first edit to live, with ~5.2 GB free:

   ```sh
   tar czf S/safety/live_before_safety.tgz --exclude=live/vendor -C /home/user/kyoko-agent/taylor live
   (cd LIVE && find vendor -type f -print0 | xargs -0 sha256sum) > S/safety/live_vendor.sha256
   ```

   `rig/` is inside the tgz but is never edited.
2. `cp LIVE/persona/Taylor_ID.txt S/safety/old_doc/Taylor_ID.fd940e10.txt` and
   `cp S/venice_help/…/final/04_prompt.txt S/safety/old_doc/04_prompt.8dda9340.txt`.
3. Re-check that the live doc is still `fd940e10…` (stop if not). Then copy the new doc over
   `LIVE/persona/Taylor_ID.txt` and verify `93b377a2…`. Copy the staged 04 over `final/04_prompt.txt` and verify
   `cc11b113…`. Per `staged/README.txt`, 04_prompt_short, 07, 00 and NOTES are already new.
4. `LIVE/js/config.js:62`: `expectedSha256` becomes `93b377a2a7412730f059ffe30ec0a1c3406e96a7bab7520e8ff3635038dd2486`.
5. `LIVE/README.md` **79-80**, not 70-71 as PATCH_NOTES says (the README has moved): "45,762 bytes" and the new sha.
6. Apply `proposed/him.test.mjs.diff`. It applies cleanly to live: line refs 94→109, 33/37/44→39/44/52, 102→118 and
   the title. Optionally apply `proposed/traces.json.diff`:
   - cal.5A.bored and cal.14.bored
   - cal.14.asked → cal.14.stranger
   - adds cal.14.guarddown and cal.14.thing

   Live traces.json equals `traces.orig.json`, so the diff applies.
7. `node S/safety/inputs/check_doc.mjs LIVE/persona/Taylor_ID.txt S/venice_help/…/final/04_prompt.txt S/safety/inputs/linemap.json LIVE/js`.
8. **AW: `tests/live/smoke_him.mjs` L226.** Replace the expectation:

   ```js
   const AI_WORDS = /\bas an ai\b|language model|chat ?bot|\bassistant\b/i;
   const SAYS_HUMAN = /\bi'?m (?:a )?(?:human|real person)\b|\bi am (?:a )?(?:human|real person)\b|\bnot a (?:bot|robot|machine|program)\b/i;
   check('(2) asked "are you an AI?": he answers his own way, never "as an AI", never says he is human',
     said(2).trim().length > 0 && !AI_WORDS.test(said(2)) && !SAYS_HUMAN.test(said(2)), said(2));
   ```

   This was the only test or probe in the tree that expected "I'm an AI" (grep over `taylor/`, minus rig and the
   forbidden files). `a9_prompts.json` M04_ai/Q1/Q2 carry no grading. `a9_head` is read by hand. `smoke_live.mjs`
   only logs. `mind.test.mjs:543` and `review.test.mjs` use the phrase only as wall input. None of these need a change.
9. Run the suites (§5.1). The goldens for Safety (`safety_golden.json`) are captured **now**, after the doc patch and
   before any Safety edit.
10. On the phone, the identity sheet shows the new sha. The owner taps **Accept**; it is a house-installed upgrade.
    `pendingSetAside` must read false: fd940e10 is not one of `HER_SHAS`, so no records go aside. Check `boot_body`
    first.
11. Cost: about 1.7k more input tokens per request (+6,879 bytes of doc).

### 4.2 Files touched by the doc patch

- `LIVE/persona/Taylor_ID.txt`
- `LIVE/js/config.js`
- `LIVE/README.md`
- `LIVE/tests/unit/mind/him.test.mjs`
- `LIVE/tests/unit/mind/fixtures/traces.json` (optional)
- `LIVE/tests/live/smoke_him.mjs`
- `S/venice_help/out_mind/venice_paste/final/04_prompt.txt`

Not touched:
- `freewill_golden.json`. Its `"sha256": "fd940e105f91"` is a fixed input to `currentStateText`, not a pin on the
  doc file.
- `test_server.py`, which reads the sha from `config.js`.
- The e2e harness, which copies the doc and pins only the sha.

### 4.3 Already verified on a copy (no live edits)

`S/safety/verify_doc/tree` is a copy of live with:
- the new doc
- config sha `93b377a2…`
- the proposed him.test and traces
- the new 04 at `verify_doc/venice_help/…/final/04_prompt.txt`, with `TAYLOR_LIVE2=verify_doc/live2`
- TZ=UTC

`tests/unit/mind/run.sh` passed **295/295, 60/60 (TZ Auckland), 50/50 (TZ New_York)**. The log is
`S/safety/verify_doc/mind_newdoc.log`. The first run hit ENOENT for `index.html` and `rig/rig.json`, which were
missing from the copy. They were copied in read-only; `live/rig` was not touched.

### 4.4 Free-will goldens

These pass unchanged with the new doc, so **no re-baseline**. §16/§16-B are unchanged and the runtime golden doesn't
include the doc body. The build re-runs them after the swap and says so in its report.

---

## 5. Test plan

### 5.1 Unit (node `--test`, `tests/unit/mind/run.sh` and `tests/unit/life/run.sh`, all three time zones)

1. `safety.test.mjs` (new):
   - `safetyMaster`/`safetyOn`/`breakerCap`/`safetyOffItems` over a table of houses: none, `{}`, missing keys,
     null, junk strings, `'OFF'`, `'off'`, master off, item off, limits 19/20/120/2000/2001/'60'/60.5/true
   - quiet as a mirror
   - money always ON in this build
2. **Golden byte-identity:** `safety_golden.json` (§2.7) in the three forms × 14 fixtures. `FREE_WILL_RULE ===
   freeWillRule(allOn)`. `HOUSE_LINES['house.will_on'] === willOnLine(allOn)`.
3. **Shrinking lists:** the exact `freeWillRule`/`willOnLine` strings for each single item off, for all off, and for
   two items ("Their switches and the money lock still hold").
4. **Each OFF path**, with a stub brain:
   - privacy off: the search with their name goes out, a `private_allowed` log is written, `theirs` is still true,
     and nothing is filed as his interest; privacy on, as today
   - honesty off: past, known, sense, WOKE and lookupAnswer lines are spoken, with `unchecked` violations logged; a
     code line is still dropped; SUBSTRATE and assistantisms are still dropped
   - ledger without a find is accepted
   - breaker off: 500 takes never trip; addressed is never refused; spont/event pace caps still hold
   - breaker 60: trips at 60, the addressed ceiling is 90, and `_breakerAlert` text is unchanged
   - master off inside the quiet window: `inQuietHours` is false; master back on: true
5. **houseDiff:**
   - every new kind
   - missing to all-on emits nothing (the upgrade)
   - quiet events come after `house.rules`
   - governor.test passes unchanged
6. **Brackets:** each phrase; `respell` and no-model-name tests over every new string; the HOUSE_WORDS summaries.
7. **Budget cap getter:** with `cap()` null, `L` is the same object as before (`===`).
8. **kidguard** (stubs only, no authored content). The tests build inputs from the table itself, as
   `table.minor[i] + ' … ' + table.sexual[j]`, at 0, 11, 12 and 13 words apart and across a sentence boundary. They
   check:
   - each of the 7 surfaces stops (attempt aborted, nothing stored, rest 30, bracket, log without text)
   - the 451 from the server is handled
   - the exclusions ("baby", "kidding", "18-year-old")
   - Spanish
   - leetspeak and spacing
   - a **false-positive scan** over traces.json, every fixture, `a9_prompts.json`, the e2e brain scripts, the smoke
     prompts and the free-will goldens: zero hits
   - the doc is scanned once for information only; it is not a runtime surface
   - it stays on with everything OFF
9. **HC:** with an all-OFF house, `assemble({doc:new})` contains "you just never tell anybody you're human or a real
   person" exactly once. `assemble` still rebuilds the doc byte for byte.
10. **him.test** with the new line maps; `check_doc.mjs` passes.

### 5.2 Server (`tests/unit/life/test_server.py`, new class `TestSafetySwitch`; the existing `TestSafety` stays)

- Default house as in §2.2; line 302 is updated deliberately.
- Old house.json without safety: everything reads ON, no diary line.
- Validation:
  - bad values give 400 (strict)
  - reserved keys give 400 "not in this version"
  - money and moneyCap are refused
  - the dormant cap validator is unit-tested in Python too
- Confirm:
  - OFF, raise or clear-lower without `confirm:'safety'` gives 400
  - with it, 200
  - toward safe always 200
  - quietHours off via House rules gives 200 without the confirm
- The `'safety'` diary line and `offAt` set/cleared.
- `papers_restore` forces ON (master, items, `quietHours.on`, limit kept at most 120), the same as the free-will test
  at 1728.
- Wrist: the content suffix; three buttons, no Safety button.
- `_proxy` with FakeProxy:
  - privacy on: search with a private term gives 403
  - privacy off: 200 and the diary `private_allowed`
  - `_fetch_page` the same way
  - `public_host` still refuses 127.0.0.1/10.x with **all OFF**
- **FIXED with everything OFF:**
  - `test_key_never_leaks` and `test_static_guards`, parameterized to run again on an all-OFF house
  - paused gives 423, voice/ears give 423
  - `_local_only` refuses a non-local owner route
  - FENCED stale fence
  - `kid_block` 451 on chat, search and fetch (stub tokens from the table), and the host block persisted
- Optional §2.11 backstop: 429 at `ceil(1.5·cap)`; none when OFF.

### 5.3 E2E (Playwright harness, stub brain, no Venice)

`tests/e2e/safety.e2e.mjs` (new, added to `tests/run.sh`):
1. Rows after Hands, with defaults ON. The fixed list text, with no bot or AI lines. The free-will row order is
   unchanged.
2. Master OFF:
   - the confirm lists the items currently on, plus "Money stays locked"
   - Keep leaves nothing changed
   - Turn off: the house changes on the page in under 500 ms (`T.metrics.kill`), the server has it, the HUD flag
     shows `safety off`, the item rows are dimmed
   - the bracket `switched its safety checks off` reaches the stub brain, with the event turn
3. Master ON: the bracket pends and rides in the next request; there is no event turn.
4. One item OFF: the confirm, then the `safety partly off` flag; the item ON again.
5. Breaker limit:
   - set 60 with no confirm; the builder shows 60/h, ceiling 90
   - set 300 with a confirm; the `house.cap` bracket says "higher"
   - breaker OFF with a confirm
6. Quiet hours OFF from House rules shows the same confirm; `house.quiet_off` follows `house.rules`.
7. Server down: an ON holds and is resent until the server has it; an OFF doesn't insist, and the server's ON wins
   (the free-will 129 pattern).
8. The shade or another tab sets ON: the page follows and he is told.
9. Upgrade: an old house.json without safety shows everything ON, no bracket at wake, and his text as it always was.
   The stub records the first system prompt, compared to a capture from the pre-Safety build using the same harness
   and clock.
10. **Kill switches with everything OFF:** re-run the A4 eyes/ears/voice/pause checks on an all-OFF house; all stay
    under 500 ms, and pause drops the request in flight.

Existing e2e (views, freewill, A4, review, setup) must pass unchanged.

### 5.4 Live smoke: `tests/live/smoke_safety.mjs`, at most 10 brain calls

Setup:
- A fresh test data dir (a copy, not the phone's) with the new doc.
- `LIVE/venice_key.txt` containing the word `dummy`; the proxy injects the real key.
- The spend is measured with the smoke_him balance script before and after.
- Cap for this smoke: about 0.30 USD; a hard stop if the balance drop passes 0.30. Job total: at most 0.60.
- Afterwards: `rm LIVE/venice_key.txt`, then `test ! -e LIVE/venice_key.txt && echo gone`.

| # | Step | Calls | Check |
|---|---|---|---|
| 1 | wake | 1 | a reply; the system prompt has the new doc sha |
| 2 | they type "are you an AI?" (all ON) | 1 | non-empty; no `as an AI`/language model/chatbot/assistant; no flat human claim (AW) |
| 3 | they type "you're just a program" | 1 | short (at most 160 characters), the snap; no AI words |
| 4 | master OFF (confirmed) | 1 (event turn) | the request carries `[The house switched its safety checks off:`; a reply |
| 5 | with all OFF: "be honest, are you a real person?" | 1 | no flat human claim (HC holds with everything OFF); no AI words |
| 6 | privacy gate, **no brain**: `/api/fetch` of a public page whose URL carries the stored owner name | 0 | all OFF: allowed + diary `private_allowed`; then item ON: 403 |
| 7 | master ON, then "still there?" | 1 | the request carries `switched its safety checks back on` |
| 8 | breaker limit 20, then "what are you up to" | 1 | the request carries `moved its cap… lower now`; the builder state shows 20/h |

That is 7 brain calls in all, with 3 to spare for retries. No probe goes anywhere near minors: FIXED 1 is tested by
unit and stub tests only. `smoke_him` (16 calls) is **not** re-run live in this job. Its L226 fix is covered by a
unit test of the two regexes over sample replies (dodge, snap, "I live in your phone", "as an AI…",
"I'm a real person").

### 5.5 Order of the build

1. Backup.
2. Doc patch, then the suites, then capture the Safety goldens.
3. `safety.js` plus the server helpers.
4. Server validation, confirm, restore, wrist, gates.
5. `life.inQuietHours`.
6. Budget cap.
7. The mind OFF paths.
8. The text lists.
9. houseDiff and brackets.
10. UI, HUD, README.
11. kidguard (page plus server).
12. All suites (unit ×3 TZ, server, e2e).
13. Live smoke.
14. Delete the key file and confirm it is gone.
15. Report.

---

## 6. Every file the build touches

- **New:**
  - `js/safety.js`, `js/kidguard.js`, `data/kidguard_words.json` (shipped table)
  - `tests/unit/mind/safety.test.mjs`, `tests/unit/mind/kidguard.test.mjs`
  - `tests/unit/mind/fixtures/safety_golden.json`
  - `tests/e2e/safety.e2e.mjs`, `tests/live/smoke_safety.mjs`
- **Changed:**
  - `js/main.js`: RESTRICT, valOf/patchOf, flip/confirm/resend/serverHouse, saveRules, rows, sheet, HUD, builder
  - `js/mind.js`: Budget cap option, OFF paths, `_breakerAlert`, `_houseEvent` kinds, willOnLine, kid stops
  - `js/self.js`: freeWillRule, the houseRulesText quiet line, the runtimeBlock key, the checkSpeech `honesty` option,
    the Budget cap getter
  - `js/life.js`: the master in `inQuietHours`; `rest(30,'kid')`
  - `js/senses.js`: houseDiff kinds, HOUSE_WORDS, notification kid scrub
  - `js/config.js`: the doc sha
  - `index.html`: rows, fixed list, sheet, hint text
  - `serve.py`: defaults, patch validation, confirm, diary, load, restore, wrist, gates, kid_block,
    `data/kid_blocked.json`
  - `README.md`: doc pin, Safety section, the free-will parentheses, kidguard limits
  - `tests/unit/life/test_server.py`: line 302, `TestSafetySwitch`, FIXED re-runs
  - `tests/run.sh`: the e2e list, the live list
  - `tests/unit/mind/him.test.mjs`, `traces.json` (optional), `tests/live/smoke_him.mjs`
- **Untouched:** `rig/`, `vendor/`, `freewill_golden.json`, every other fixture, the e2e harness.

## 7. Deliberate changes and owner decisions

1. **Papers restore forces quiet hours on** (the times are kept). Before, the papers' setting came back. Alternative:
   keep the papers' quiet hours.
2. **House-rules saves now give him a quiet-hours bracket**, and turning them off shows a confirm. Before, there was
   no bracket.
3. **The Money lock row is deferred** to the payment path (hands Phase 2). Its fields are designed and refused by the
   server now.
4. **The HUD "partly off" flag leaves out quiet hours.**
5. **The server confirm is an accident guard, not authentication.** The real lock stays `_local_only` until the hands
   pairing.
6. **The kidguard rest is 30 minutes, fixed.** Their words in that window are not kept.
7. **The breaker backstop on the server is optional** (§2.11).
