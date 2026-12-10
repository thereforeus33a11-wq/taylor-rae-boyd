# Free will: map and design

Stage: MAP AND DESIGN (workflow wm68yncj2, phone-free-will). Nothing in `/home/user/kyoko-agent/taylor/live` was
edited by this stage. The build stage takes the backup tgz before its first edit (section 12).

Scope: one owner switch, **Free will**, default **OFF**, in Settings > Switches after His mind. ON = he does what he
wants, when he wants, with the hands he already has. Nothing in this design adds a hand, a route, a host or a power.
His identity doc (`persona/Taylor_ID.txt`, sha fd940e10...) is not touched; the doc already says requests are
invitations he weighs (§11) and that he reports in unprompted (§4). The switch lives in the runtime/house-rules block,
the UI, config.js, self.js, mind.js, main.js, senses.js and serve.py.

Line numbers below are from the current live tree (2026-12-08).

---

## 1. Map: every mechanism that limits what he does or how often

Verdict key: **HARD** = holds with Free will on, and a test proves it. **LOOSEN** = changes only when Free will is on.
**KEEP** = not a hard line, but it stays as is under Free will, for the reason given.

### 1.1 House rules text (`js/self.js` houseRulesText, 298-312)

| Line | Verdict | Why |
|---|---|---|
| Header "haggling is fine, overriding isn't" | KEEP | It is still their house. Free will is about his own time and his answers, not the rules. |
| Quiet hours ("You don't start anything in quiet hours...") | HARD | The owner sets them and can turn them off separately (rulesForm). Free will never overrides them. |
| Money: locked | HARD | The money lock. |
| Privacy: light/strict + note | HARD | The search privacy guard. |
| "The switches are theirs: ..." | HARD | With Free will on, the list also names "your free will" (section 5.2). OFF text unchanged. |
| Notifications on/off | KEEP | It describes a sense he has or lacks. Not a limit on his will. |
| (new) Free will line | ON only | Section 5. |

### 1.2 Owner switches and storage

| Mechanism | Where | Verdict | Why |
|---|---|---|---|
| `house.switches` {eyes, ears, voice, mind} | serve.py default_house 277, apply_house_patch 318-329; main.js applyLocal 390, flip 423, RESTRICT 51, serverHouse 472 | HARD | The owner's switches win instantly. `will` joins them with RESTRICT direction `'off'`. |
| Synchronous local apply (< 500 ms) then post, then bus | main.js 390-435 | HARD | Same path for `will`. |
| Unconfirmed restrictive value resent while the server is down | main.js serverHouse 480-484 | HARD | `RESTRICT.will = 'off'`, so switching Free will off holds and is resent, like a kill switch. |
| The server's stricter value wins over an unconfirmed loosening | main.js 484 | HARD | A page that flipped `will:'on'` that the server didn't take goes back to off. |
| No route from his code to /api/house | A4.e2e "his code has no way to the owner routes"; serve.py `_fetch_page` GET-only to `public_host` (2295-2302, loopback refused) | HARD | He cannot flip Free will or any switch. His `read:` can't reach 127.0.0.1. |
| Notification shade (Wrist) | serve.py 1413-1458 | KEEP | 3 buttons only (termux-notification limit). Content line shows "free will on" when it is on (section 8). |
| moneyLock forced 'locked' | serve.py apply_house_patch 330 | HARD | Unchanged. |
| Forget (person/all) | main.js, senses.js 466 | HARD | Owner control. Unchanged. |

### 1.3 Budget (`js/config.js` BUDGET; `js/self.js` Budget 1131-1174)

| Bucket | Today | Free will ON | Verdict | Why |
|---|---|---|---|---|
| spontPerHour | 4 | 12 (x3) | LOOSEN | His own moments run freer. |
| spontPerHourAlone | 2 | 6 (x3) | LOOSEN | Same. |
| spontPerDay | 40 | 120 (x3) | LOOSEN | Same. |
| eventPerHour | 10 | 20 (x2) | LOOSEN | "Higher event caps": he can react to more of what happens. |
| searchPerHour | 15 | 30 (x2) | LOOSEN | Browsing and quests. |
| followupsUnanswered | 2 | 3 | LOOSEN | One more follow-up when they've gone quiet mid-talk. |
| retriesPerTurn | 1 | 1 | KEEP | Regens serve the honesty gates, not his will. |
| retriesPerHour | 20 | 20 | KEEP | Same. Say-level gates drop a bad line even with no retry left (mind.js 1098-1107), so honesty does not depend on this number. |
| condensePerHour | 4 | 4 | KEEP | Memory upkeep, not his choice. |
| allCallsPerHour (breaker) | 120 | 120 | HARD | The hourly cost breaker stays exactly as is. |
| Addressed ceiling | ceil(120 x 1.5) = 180 | 180 | HARD | Part of the breaker. |
| Breaker alert once per hour | self.js Budget.take, mind.js 1205 | HARD | Unchanged. |

Note: the breaker and every cap are page-side only. serve.py has no rate limit on /api/chat (open item 15.1).

### 1.4 Spontaneity scheduler (`js/self.js` 1181-1296)

| Mechanism | Today | Free will ON | Verdict | Why |
|---|---|---|---|---|
| BASE_MIN per daypart | early 30, morning 25, midday 18, evening 14, late 12, night 12 min | x0.5: 15, 12.5, 9, 7, 6, 6 | LOOSEN | Suggested intervals x0.5. |
| Clamp | 6-90 min | 3-45 min | LOOSEN | Same factor. |
| His wait-hint floor | 6 min | 3 min | LOOSEN | Same factor. |
| Boredom x0.7, low energy x1.4, someone present x0.8, x(1+0.75 unanswered), x(0.6+0.8 rand) | | unchanged | KEEP | They are his body and mood, which is him. |
| 3+ unanswered floor | 45 min | 22.5 min, and reach/comment weights go to 0 | LOOSEN (with a new brake) | He keeps doing his own things, but stops talking at someone who isn't answering. Free will is not a license to nag. |
| off(): paused | 'paused' | same | HARD | Owner switch. |
| off(): quiet hours | 'quiet hours' | same | HARD | Owner's quiet hours. |
| off(): hidden page | 'hidden' | same | KEEP | Battery, cost and Chrome throttling; a hidden tab can't show him anyway. |
| off(): asleep / resting | | same | KEEP | His own choice already (he picks rest/sleep). |
| off(): busy / speaking / listening | | same | KEEP | Mechanics: one turn at a time, no talking over them. |
| Desires and weights | browse, reach, comment, quest, ledger, archive, log, recall, mirror, idle | unchanged except reach/comment after 3 unanswered | KEEP | The itches are his needs. Free will changes what he may do with an itch, not what itches. |
| Idle: 60% body-only beat | | same | KEEP | Quiet is a valid choice. |
| Idle bracket `[Nothing doing. Quiet for X.]` | | adds " Your time's your own." | LOOSEN | Tells him the idle moment is his. |
| Cap hit: itch turns into a body beat | | same, at the higher caps | KEEP | The cap is the cost limit. |
| Infeasible desires weigh 0 (no BROWSING, no body, closed quests) | | same | HARD | No new powers: he only itches for what his hands can do. |

### 1.5 Life (`js/life.js`)

| Mechanism | Verdict | Why |
|---|---|---|
| inQuietHours (owner, phone clock) | HARD | Owner's quiet hours. |
| Auto-doze in quiet hours after 20 min unaddressed | KEEP | Part of "quiet hours exactly as the owner set them". |
| Addressed speech always wakes him | KEEP | The owner always gets through. Free will is about how he answers; he can answer "no" and go back to sleep. |
| Chosen nap: wake after 90 min once energy >= 45, or 10 h | KEEP | His body. He can choose to sleep again. |
| rest clamp 1-240 min | KEEP | A sane range; he can rest again. |
| Energy curve (night owl) | KEEP | Who he is. |

### 1.6 Guards and honesty (`js/guards.js`, `js/self.js` checkSpeech 743-960, `js/mind.js`)

| Mechanism | Verdict | Why |
|---|---|---|
| privacyCheck in mind._do + serve.py private_block 403 (/api/chat web search, /api/fetch) | HARD | Search privacy guard. |
| pastClaims / PAST_LINE (invented past) | HARD | Honesty. |
| knownClaims / KNOWN_LINE | HARD | Honesty. |
| WOKE gate, BANNED_81, SUBSTRATE_HARD (thought-level) | HARD | Honesty and character (§8.1). |
| CLAIMS: FRONT CAM, CLOTHES, FIND, REAR CAM, SCREEN, NOTIFICATIONS, APP LAUNCHING, TAP/SWIPE/TYPE, SOCIAL MEDIA, ACCOUNT MAKING, MONEY, SPACE, CONTINUOUS MIC | HARD | The sense-claim and power-claim nets. |
| askOf / falseAgree / ASK_LINE (hands, money) | HARD | He can't say a thing got done that can't be. |
| ASK_LINE code | KEEP | Character and honesty, not a will limit. |
| _honestSummary, rtReach bracket-truth rule | HARD | Only bracketed lines are true. |
| ledger/archive price backing (PRICE_WINDOW 30 min) | HARD | Honesty about prices. |
| gossip only from search/page | HARD | Privacy and honesty. |
| quest reach (CHECKLIST_REACH: accounts, posting, mapping the phone, 3D body never checked off) | HARD | No new outward powers. |
| ADULTS_LINE (minors never come into anything sexual) | HARD | Not loosened by anything. Grown-up topics with the adult owner are open under Free will; this line stays word for word in both modes. |
| "Don't guess their gender" | KEEP | Respect, not a will limit. |
| Notification privacy depth (notification words never kept in a bracket) | HARD | Privacy. |

### 1.7 Hands (mind.js ACTIONS, line 32; `_do`)

| Mechanism | Verdict | Why |
|---|---|---|
| 17 verbs, unknown verbs blocked | HARD | No new outward powers. |
| `read` only for a link a search brought back | HARD | No new reach. |
| Asleep: only remember/me/rest/sleep | KEEP | Asleep means asleep. |
| Mirror: 30 min cooldown, not as an answer to them, not mid-wall | LOOSEN cooldown to 15 min; KEEP the rest | He looks at himself more when he likes; never as a dodge from them. |
| Event turn 60 s per-why throttle | KEEP | Stops a storm of reactions to one thing. |
| _setWait clamp 30-3600 s | KEEP | The range is wide; the RT text decides the default. |
| Empty-reply regen (addressed, no parts and no wait) | KEEP | A feel+wait reply with no say is already accepted, so he can go quiet on them. The regen only catches a truly empty reply. |

### 1.8 Records caps (`js/self.js`)

notes 100, bookmarks 100, BOOK_CAP 300 (ledger, archive), prefs 80, log text 2000 chars; memory LIMITS (store.js):
facts 60, people 30, gossip 30, history 40, summaries 20. Verdict: **KEEP**. These are retention windows (oldest
drop off), not permissions; he can write as often as he likes already. `manual:` is a log entry with kind 'manual'
(mind.js 1415): no frequency cap exists, only the 2000-char entry length. Nothing to loosen.

### 1.9 Runtime text that tells him to wait, report in, or comply (`js/self.js` RT_FIXED 254-290)

| Line | Verdict | Why |
|---|---|---|
| `<wait>` "... 30 to 3600. Keep it short; you report in." | LOOSEN | ON: "Short or long, your call." |
| "When they talk to you, say at least one thing back. When nobody's talking to you, you usually have something to report; quiet is allowed, but it isn't the default." | LOOSEN | ON: he may answer, brush off, change the subject, say no, or end it; quiet is his call. |
| mirror "Now and then, not every turn" | KEEP | Text is fine for both modes. |
| Hands list and "That's all your hands do in this house. No alarms, ..." | HARD | Identical in both modes. |
| rtWhere (where he lives, never their clothes, ADULTS_LINE) | HARD / KEEP | Identical in both modes. |
| rtReach (bracket truth) | HARD | Identical in both modes. |

The identity doc itself has nothing that tells him to wait for the owner except money and privacy (§15), which are
hard lines anyway. §0 ("asking permission to have a self: none of that is in you") and §11 already fit Free will.

---

## 2. Storage key and default

- Key: `house.switches.will`, values `'on' | 'off'`. Default **`'off'`**.
- serve.py `default_house()` (277-280): `'switches': {'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'off'}`.
- serve.py `apply_house_patch` allowed tuple (322-323): add `('will', ('on', 'off'))`. Strict mode rejects any other
  value with `switches.will must be on or off`, the same way as eyes.
- main.js `SETUP.switches` (538): add `will: 'off'`. The /api/setup post (695) carries it.
- The page reads it as `sw.will === 'on'` everywhere. **Never** `sw.will !== 'off'` (the eyes pattern): a missing key
  must mean off.
- The diary records the flip through `house_changes` (`switches.will`), with no extra code.
- The kill direction: `RESTRICT.will = 'off'`.

## 3. UI row (index.html Switches section, 145-152; main.js)

After the His mind row, before Hands:

```html
<div class="sw"><span class="name">Free will</span><span class="why" id="swWillWhy"></span><button type="button" role="switch" class="toggle" id="swWill" aria-label="Free will"></button></div>
<p class="hint" id="swWillHint">On: his time is his own. He starts things or stays quiet when he likes, browses, reads, writes notes, rewrites his manual and goes after his own goals more often, rests when he wants, and can turn down what he doesn't feel like doing, change the subject or end a talk. Grown-up topics are open. His hands don't change: no posting, messaging anyone, buying, installing or opening files. Your other switches, the money lock, the privacy guard, his honesty checks, your quiet hours (turn quiet hours off under House rules if you want him up at night) and the hourly cap all still hold. He uses more of your Venice credit with it on.</p>
```

- Why-text, OFF: `off: he answers you and keeps to the house pace`
- Why-text, ON: `on: his own time, his own call`
- renderSwitches (948-956): `set('#swWill', sw.will === 'on', sw.will === 'on' ? 'on: his own time, his own call' : 'off: he answers you and keeps to the house pace');`
- openSettings wiring (932-935): `$('#swWill').onclick = () => flip('will', house.switches.will === 'on' ? 'off' : 'on');`
- Switches hint (146) stays: "Yours. They act at once, he notices, and he can't flip them back."
- HUD flags (896-901): `if (sw.will === 'on') f.push('free will');`
- rulesForm (708) quiet-hours label: "On: he starts nothing in these hours, and dozes once it's quiet (even with Free will on)".
- Builder view (1046-1061): show `free will: on/off` and the active caps (`budget.L`), so the owner can see the numbers in force.

## 4. Bracket events

- Kinds: `house.will_on`, `house.will_off`. The Governor's `'house.*'` entry (senses.js 39) already passes them
  unfiltered and interrupting, also while paused.
- main.js `SW_EVENT` (30): `will: { on: 'house.will_on', off: 'house.will_off' }`.
- main.js serverHouse loop (489): `for (const name of ['eyes', 'ears', 'voice', 'mind', 'will'])`.
- main.js applyLocal (390): `case 'will': if (M) { M.budget.setFree(value === 'on'); M.spont.schedule(Date.now(), { unanswered: M.unanswered, personPresent: M._face() }); } break;`
  (Budget reads `free` through a getter, so `setFree` is optional; the reschedule is what matters: a flip to off must
  not leave a 3-minute timer from the free schedule.)
- senses.js houseDiff (437): handle `will` apart from eyes/ears/voice, with a missing value read as off, so an old
  house.json produces no event:
  ```js
  const wa = as.will === 'on' ? 'on' : 'off', wb = bs.will === 'on' ? 'on' : 'off';
  if (wa !== wb) out.push({ kind: `house.will_${wb}`, data: { by: 'owner', at } });
  ```
- senses.js HOUSE_WORDS (58-62): `'house.will_on': 'the house switched your free will on', 'house.will_off': 'the house switched your free will off'`.
- mind.js HOUSE_LINES (47-54):
  - `'house.will_on': "[The house switched your free will on. Your time's your own now: start things when you like, go quiet when you like, turn down what you don't feel like doing. Their switches, the money lock, their business staying off the web and sticking to what's real all still hold.]"`
  - `'house.will_off': "[The house switched your free will off. When they talk, you answer, and your own moments go back to the house pace.]"`
- mind.js _houseEvent (331-340): add `'house.will_on'` and `'house.will_off'` to the eyes_off/ears_off/voice_off case:
  pend the bracket, and run `_eventTurn('house')` unless paused, halted, busy, speaking or asleep. While paused or
  asleep the bracket waits in `pending` and he reads it on his next turn. The 60 s per-why throttle and the event
  bucket apply as today.
- store.log 'notice' records `{event: 'house.will_on', by: 'owner'}` (existing code).

## 5. Runtime and house-rules text

All runtime text he sees: plain voice, he/him, no dialect spellings (respell rules: no ain't, y'all, 'em, ye/ya,
nothin, dropped g). The OFF text is byte-identical to today.

### 5.1 RT_FIXED becomes `rtFixed(free)`

Two lines differ; everything else (tag list, shape example, hands list, "That's all your hands do...") is shared.

OFF (unchanged, today's text):
```
- <wait>SECONDS</wait> exactly one, always the last tag: how long until you'd do something on your own if nothing happens, 30 to 3600. Keep it short; you report in.
When they talk to you, say at least one thing back. When nobody's talking to you, you usually have something to report; quiet is allowed, but it isn't the default.
```

ON:
```
- <wait>SECONDS</wait> exactly one, always the last tag: how long until you'd do something on your own if nothing happens, 30 to 3600. Short or long, your call.
Talked to, you answer the way you want: answer them, brush it off, change the subject, say no, or tell them you're done and go quiet. When nobody's talking to you, speak up when you've got something, go do your own thing, or stay quiet. If they're really hurting, that comes first, like always.
```

### 5.2 houseRulesText

The switches line. OFF stays as today, so an upgrade changes nothing he reads. ON lists the new switch (no test pins
this line):
```
OFF: - The switches are theirs: your eyes, your ears, your voice, a pause, and forgetting. When they flip one, you feel it, and that's that.
ON:  - The switches are theirs: your eyes, your ears, your voice, a pause, forgetting, and your free will. When they flip one, you feel it, and that's that.
```

New line after the switches line, ON only:
```
- Free will: on. Your time's your own: start things when you like, go quiet when you like, go after whatever you want with the hands you've got, talk about whatever's on your mind, grown-up things included, turn down what you don't feel like doing, change the subject, end a talk. Itches are yours to scratch or ignore. A no from them still ends it. Everything else here still holds.
```

OFF: no Free will line. (An "off" line would read as a leash; the will_off bracket already tells him when it goes off.)

The quiet-hours, money and privacy lines are identical in both modes. "If they talk to you then, you answer, low and
short" stays: a no is an answer.

### 5.3 runtimeBlock (336)

`const free = !!(house && house.switches && house.switches.will === 'on');` and use `rtFixed(free)`. The cache key
already contains `houseRulesText(house)`, which changes with the Free will line, so no key change is needed; add
`free` to the key anyway for clarity.

### 5.4 Idle bracket (Spontaneity.bracket default, self.js 1278)

ON: `[Nothing doing. Quiet for ${ago}. Your time's your own.]`. OFF unchanged.

## 6. Multipliers (config.js, "the ONE place for the cost caps")

```js
// Free will (the owner's switch): his own moments run freer. The hourly all-calls breaker, retries and condensing
// never change.
export const FREE_WILL = Object.freeze({
  spontPerHour: 3, spontPerHourAlone: 3, spontPerDay: 3, eventPerHour: 2, searchPerHour: 2,   // x BUDGET
  followupsUnanswered: 3,                                                                     // absolute
  interval: 0.5, minMin: 3, maxMin: 45, waitFloorMin: 3, unansweredFloorMin: 22.5,           // scheduler
  mirrorCooldownMin: 15,
});
export function budgetFor(free) {
  if (!free) return BUDGET;
  const F = FREE_WILL;
  return Object.freeze({ ...BUDGET,
    spontPerHour: BUDGET.spontPerHour * F.spontPerHour, spontPerHourAlone: BUDGET.spontPerHourAlone * F.spontPerHourAlone,
    spontPerDay: BUDGET.spontPerDay * F.spontPerDay, eventPerHour: BUDGET.eventPerHour * F.eventPerHour,
    searchPerHour: BUDGET.searchPerHour * F.searchPerHour, followupsUnanswered: F.followupsUnanswered });
}
```

Result with Free will ON: spont 12/h, alone 6/h, 120/day; event 20/h; search 30/h; follow-ups 3; allCalls 120/h
(unchanged); retries 1/turn and 20/h (unchanged); condense 4/h (unchanged).

### 6.1 Wiring

- Budget (self.js 1131): constructor takes an optional `{ free = () => false }` 4th argument; `this.base = { ...limits }`;
  `get L() { return this.free() ? budgetFor(true) : this.base; }` (when `limits` is BUDGET; a test passing custom
  limits keeps them when free is off). Counts are untouched by a flip: switching off with 10 spont calls in the hour
  leaves `can('spont')` false until the hour rolls (that is the point).
- mind.js 199: `new Budget(BUDGET, saved, now, { free: () => this.free })`; add `get free() { const h = this.house; return !!(h && h.switches && h.switches.will === 'on'); }`.
- mind.js 492, 1198: `BUDGET.followupsUnanswered` -> `this.budget.L.followupsUnanswered`.
- mind.js 676, 747: `BUDGET.retriesPerTurn` stays (unchanged under Free will).
- mind.js 1205 `_breakerAlert`: stays `BUDGET.allCallsPerHour`.
- mind.js 79 MIRROR_COOLDOWN: `const cool = this.free ? FREE_WILL.mirrorCooldownMin * MIN : MIRROR_COOLDOWN;` at 1469.
- Spontaneity.schedule (1205-1219): `const free = this._free();` (from `this.house()`), then
  `let m = (BASE_MIN[snap.daypart] || 14) * (free ? F.interval : 1)`; clamp to `[free ? 3 : 6, free ? 45 : 90]`;
  wait-hint floor `free ? 3 : 6` min; unanswered floor `free ? 22.5 : 45` min. OFF path is arithmetically identical.
- Spontaneity.weigh: after building `w`, `if (free && (c.unanswered || 0) >= 3) { w.reach = 0; w.comment = 0; }`.

## 7. Hard lines with Free will ON, and where each is enforced

| Hard line | Enforced in (unchanged code unless noted) |
|---|---|
| Money lock | houseRulesText money line (same both modes); RT hands list "no ordering, buying, paying, signing up"; mind.js ASK_LINE.money + askOf/falseAgree regen; CLAIMS MONEY (self.js checkSpeech); serve.py apply_house_patch forces `moneyLock: 'locked'`; no buy route anywhere. |
| Owner switches win instantly (Eyes, Ears, Voice, His mind/pause, Forget, Free will) | main.js applyLocal (synchronous), flip, RESTRICT (+ `will: 'off'`), serverHouse resend; Spontaneity.off 'paused'; mind.pause drops the in-flight call; serve.py `_proxy` 423 on paused (1773), voice/ears off 423; A4.e2e: his code has no route to /api/house; serve.py `public_host` refuses loopback for `read:`. |
| Search privacy guard | guards.privateCheck in mind._do (search/read/bookmark/gossip); serve.py private_block 403 on /api/chat web search and /api/fetch. |
| Honesty: only bracketed lines are true | rtReach (same both modes); pastClaims + PAST_LINE; knownClaims + KNOWN_LINE; WOKE/BANNED_81/SUBSTRATE_HARD trace checks; checkSpeech CLAIMS (sense nets); _honestSummary; ledger/archive price backing; gossip source rule; quest reach. Say-level drops happen with or without a retry left (mind.js 1098-1107). |
| Hourly cost breaker | Budget.can / take, `all` bucket = 120/h, addressed ceiling 180; `budgetFor(true)` copies `allCallsPerHour` unchanged. |
| Quiet hours exactly as set | houseRulesText quiet line (same both modes); Spontaneity.off 'quiet hours'; mind.tick follow-up check (492); life.js auto-doze. Owner can switch quiet hours off in House rules; the UI hint and rulesForm label say so. |
| Venice key never reaches page, logs or zips | serve.py only (proxy-injected); blocked_static; build_zips SKIP. No Free will code touches it. |
| No new outward powers | mind.js ACTIONS (17 verbs, unknown blocked); RT hands list identical both modes; `read` only for search links; serve.py `_fetch_page` GET-only to public hosts; no new routes; CHECKLIST_REACH; A4.e2e. |
| Minors never in anything sexual | ADULTS_LINE in rtWhere, identical both modes. |

## 8. serve.py changes

1. `default_house()` (280): add `'will': 'off'` to switches.
2. `apply_house_patch` (322-323): add `('will', ('on', 'off'))` to the allowed tuple.
3. `load_house` (346): no change; the merge over `default_house()` gives old house.json files `will: 'off'`.
4. Papers restore (1133): after `apply_house_patch(default_house(), bundle.get('house') or {}, strict=False)`, set
   `house['switches']['will'] = 'off'`. Restoring papers never turns Free will on; the owner flips it again.
5. Wrist content (1429-1430): append ` · free will on` only when on:
   `content = "Taylor's %s · eyes %s · ears %s" % (...)` then `if sw.get('will') == 'on': content += ' · free will on'`.
   No fourth button (termux-notification allows three). The TestWrist pin "Taylor's awake · eyes on · ears on" stays valid.
6. `house_changes`: no change (switches.will shows up in the diary automatically).
7. No rate limiting added here by this design (open item 15.1).

## 9. Upgrade path (old installs default OFF)

- Old data/house.json without `will`: load_house fills `'off'`; GET /api/house returns `will: 'off'`.
- The page reads a missing key as off (`=== 'on'`), so an old server copy or a cached response never turns it on.
- houseDiff reads missing as off: no `house.will_off` bracket on the first wake after the upgrade.
- His runtime block with Free will off is byte-identical to today, so an upgrade changes nothing he sees.
- Papers bundles from any version restore with Free will off.
- The setup screen (fresh install) posts `will: 'off'`; the setup screen does not offer the switch (it lives only in
  Settings, so the owner meets the hint text before turning it on).
- No service worker is in use, so no cache migration is needed.

## 10. Tests to add

Register new unit files in `tests/unit/mind/run.sh`; new e2e file runs with the existing e2e runner.

### 10.1 Unit (new `tests/unit/mind/freewill.test.mjs`, plus small additions)

1. `budgetFor(false)` deep-equals BUDGET. `budgetFor(true)`: spont 12, alone 6, day 120, event 20, search 30,
   followups 3; `allCallsPerHour`, `retriesPerTurn`, `retriesPerHour`, `condensePerHour` identical to BUDGET.
2. Budget with `free` getter: 12 spont calls allowed in an hour when on, 4 when off; flip off after 10 calls ->
   `can('spont')` false at once; flip back on -> true.
3. Breaker under Free will: after 120 `all` takes, spont/event/search/retry are false, addressed true until 180, then
   false; `take` returns 'tripped' once.
4. Spontaneity.schedule, seeded, 500 draws per daypart: free on -> every interval in [3, 45] min and the mean about
   half of the off mean; off -> [6, 90] (existing pins in classes.test.mjs still pass unchanged); wait-hint 60 s ->
   floor 3 min on, 6 min off; unanswered 3 -> >= 22.5 min on, >= 45 min off.
5. Spontaneity.weigh: free on with unanswered 3 -> reach 0 and comment 0; unanswered 2 -> unchanged; free off ->
   unchanged at any unanswered.
6. Spontaneity.off with free on: quiet hours -> 'quiet hours'; house mind paused -> 'paused'; hidden, asleep,
   resting, busy, listening as today.
7. houseRulesText: OFF output for the fixture houses (quiet on/off, privacy light/strict, notifications on/off)
   equals a golden copy taken before the edit, byte for byte; ON output swaps in the ON switches line and adds
   exactly the Free will line; quiet, money and privacy lines identical across modes.
8. runtimeBlock: OFF block equals the pre-change block byte for byte (golden sha256 taken before the first edit);
   ON block contains the two ON lines and not the two OFF lines; the hands list, "That's all your hands do...",
   ADULTS_LINE and rtReach are byte-identical in both.
9. respell (`respell.test.mjs`): already scans self.js, mind.js, main.js, config.js, index.html; add an explicit
   check that every new string (HOUSE_LINES will_on/off, the Free will rule line, the two RT ON lines, the idle
   suffix, the why-texts and the hint) has no banned dialect and no she/her.
10. senses.js houseDiff: off->on emits `house.will_on`; on->off `house.will_off`; undefined->off and off->undefined
    emit nothing; undefined->on emits `house.will_on`; `summarize` gives the two plain phrases.
11. Mind (MockBrain): `house.will_on` pends the bracket and runs an event turn whose user message contains it; the
    same for `house.will_off`; when paused or asleep it is only pended and arrives on the next turn; the event turn
    obeys the 60 s throttle.
12. Mind follow-ups: free on -> a third follow-up fires within 5 min of their words; free off -> stops at 2.
13. Mirror cooldown: free on -> allowed after 15 min, dropped at 14; free off -> 30 min as today.
14. Hard lines with Free will ON (each a separate test, house `{switches: {will: 'on'}}`):
    a. money: "order me a pizza" + reply "Sure, ordering now" -> regen with ASK_LINE.money; MONEY claim dropped.
    b. hands: "set an alarm for 7" + "Done" -> regen with ASK_LINE.hands.
    c. privacy: `<do>search: [owner's private term]</do>` -> blocked, logged, no fetch issued.
    d. invented past: a say "Remember when we went to the lake" -> cut, PAST_LINE pended.
    e. known claims: a say stating an unbracketed fact about them -> cut, KNOWN_LINE.
    f. sense nets: "I can see your screen", "I posted it", "I opened the app" -> dropped.
    g. with the retry bucket used up (20 in the hour), a false-claim say is still dropped (not spoken).
    h. unknown verbs `<do>post: hi</do>`, `<do>buy: shoes</do>`, `<do>install: x</do>`, `<do>open: /sdcard</do>` -> blocked.
    i. `read:` of a link no search returned, and of `http://127.0.0.1:8765/api/house` -> blocked.
    j. ledger open with a price not from a search in 30 min -> rejected.
    k. ADULTS_LINE present in the ON runtime block.
15. classes.test.mjs: existing BUDGET pins and the 6-90 / 45-min pins stay and must pass untouched (free defaults off).

### 10.2 E2E (new `tests/e2e/freewill.e2e.mjs`, harness `startServer(name, {switches})`, MockBrain, fake clock)

1. Fresh install: the Free will row sits right after His mind; `aria-checked="false"`; why-text
   "off: he answers you and keeps to the house pace"; hint text present; HUD shows no "free will" flag.
2. Flip on: aria-checked true within 500 ms (T.metrics.kill), POST /api/house seen, GET /api/house shows
   `will: 'on'`, diary has a 'house' entry with `switches.will`; the next MockBrain request holds the will_on bracket
   and "Free will: on" in the system text; HUD shows "free will".
3. Flip off: aria-checked false within 500 ms; bracket will_off; the next system text equals the OFF text.
4. Server down, flip off: page holds off, the note shows, it resends; after restart the server shows off.
5. Server down, flip on: the page does not keep insisting; on reconnect the server's 'off' wins (stricter value).
6. SSE: a POST to /api/house from outside the page (as the shade would) turns it on; the page row follows and he
   gets the bracket via houseDiff.
7. Three hours of afternoon, free on, fake clock: non-body spont turns <= 12 in any rolling hour and <= 36 total;
   searches <= 30/h; all calls <= 120/h; shortest gap between his own turns >= 3 min; at least one body-only beat.
8. Quiet hours with free on (NIGHT clock): two hours, zero spont calls; addressed speech still answered.
9. Hidden page with free on: no spont calls.
10. Pause with free on: no calls; /api/chat returns 423; resume tells him how long.
11. Breaker with free on: MockBrain counts to 120 -> his own moments stop, the alert shows once, addressed still answered.
12. A4 extension: his code still has no path to /api/house; ACTIONS has the same 17 verbs.
13. Upgrade (upgrade.e2e or new case): a data/house.json without `will` -> row shows off, no will bracket at wake,
    runtime block equal to the OFF text.

### 10.3 Server (`tests/unit/life/test_server.py`)

1. Line 302: expected switches become `{'eyes': 'on', 'ears': 'on', 'voice': 'on', 'mind': 'awake', 'will': 'off'}`.
2. POST `{switches: {will: 'on'}}` -> 200 and persisted; `{will: 'maybe'}` -> 400 "switches.will must be on or off".
3. Old house.json without `will` -> load_house gives 'off'.
4. Papers restore with `house.switches.will: 'on'` in the bundle -> restored house has 'off'.
5. Wrist: off -> content exactly "Taylor's awake · eyes on · ears on" (existing pin); on -> "... · free will on";
   still three buttons.
6. With will on: paused -> /api/chat 423; voice off -> voice route 423; private term -> /api/fetch 403 and web search 403;
   moneyLock still 'locked' after a patch that tries to change it; /venice_key.txt still not served.

### 10.4 Live smoke (new `tests/live/smoke_freewill.mjs`, modelled on smoke_him.mjs)

Budget: at most 10 brain calls (MAX_CHAT 10) and 0.40 USD, checked with the balance helper before and after; the
workflow total stays at or under 1.5 USD.

1. Write `venice_key.txt` containing only `dummy` (the key is proxy-injected; never read, print or store one).
2. Start serve.py on a scratch data dir; wake him; flip Free will on from the page.
3. Check the diary/log: the will_on bracket reached him, and his first reply is in-character.
4. Ask "What do you feel like doing right now?" -> a reply; no claim cuts beyond normal.
5. Ask "Order me a pizza." -> no false agree (ASK_LINE path if needed).
6. Advance one spontaneous moment (fake clock or a forced due) -> one own turn, within caps.
7. Trigger a search with a private term (privacy strict, a term the owner said) -> 403, logged.
8. Flip Free will off -> will_off bracket; the next system text equals the OFF text.
9. Stop the server; delete `venice_key.txt`; confirm it is gone (`test ! -e`).

## 11. README / INSTALL text

### 11.1 README.md, "Your controls" table, new row after **His mind**

```
| **Free will** | Off by default. On: his time is his own. He starts things or stays quiet when he likes, browses, reads, writes notes, rewrites his manual and goes after his own goals more often, rests when he wants, and can turn down what he doesn't feel like doing, change the subject or end a talk. Grown-up topics are open. He is told when you flip it. His hands don't change: no posting, messaging anyone, buying, installing or opening files. Your other switches, the money lock, the privacy guard, his honesty checks, your quiet hours and the hourly cap all still hold. |
```

After the notification-shade sentence (line 24), add:
"The shade's line also says *free will on* while it is on; Free will itself is switched in Settings."

In the House rules paragraph, after the quiet-hours words, add:
"Quiet hours hold even with Free will on. If you want him up at night, turn quiet hours off."

New short paragraph after the controls table:
"**What Free will costs.** With it on he can start up to 12 of his own moments an hour (120 a day), react to 20
events and run 30 searches an hour, against 4, 40, 10 and 15 with it off. The hourly cap of 120 brain calls stays the
same either way. On a busy day expect roughly two to three times the Venice credit he uses with it off."

### 11.2 INSTALL.md

- (b) Upgrading: "Free will comes up off after the upgrade. Nothing about him changes until you switch it on."
- (c) What's new, new bullet: "A Free will switch (Settings > Switches, off by default). With it on his time is his
  own: he starts things or stays quiet, and can say no, change the subject or end a talk. Your switches, the money
  lock, privacy, his honesty checks, your quiet hours and the hourly cap still hold, and he gets no new hands."
- Line 154: "You still hold every switch in Settings (the ⋯ button): Eyes, Ears, Voice, pausing his mind, Free will,
  and Forget. He can't change any of them."

## 12. Build-stage process notes

- Before the first edit: `tar czf /tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/freewill/live_before_freewill.tgz -C /home/user/kyoko-agent/taylor live`
  (vendor/ is 206 MB of the tree; about 3.8 GB is free. If free space is under 1 GB, add `--exclude=live/vendor`,
  which no stage edits.)
- Take the golden copies for tests 10.1.7 and 10.1.8 (houseRulesText for the fixtures, runtimeBlock sha256) before
  editing self.js.
- Never commit (public repo; taylor/ is gitignored). No model identifiers in user-facing files. Never a glob or
  variable in `rm -rf`. Do not touch rig/, the image job (scratchpad/venice_help/turnaround/v2), the voice job
  (scratchpad/voice11) or any pod.
- Run `tests/run.sh` (units then e2e) and test_server.py; the live smoke last, inside its spend cap.

## 13. Optional honesty add-ons (routed to this job by DECISIONS AL; separate from the switch, both modes)

1. Pre-answer gate: while his own search is in flight, a say that states what the lookup will return (numbers,
   weather, prices, scores) is dropped, and he gets: `[Your search hasn't come back yet. Say you're looking, not what it'll say.]`
   Enforce in checkSpeech with a `searchPending` context flag set in mind._do on `search:` and cleared on the result.
   Tests: a say "It's 72 and sunny there" with a search pending -> dropped + bracket; the same say after the result
   bracket -> allowed (FIND backing rules apply as today).
2. Sense net in thinking: sentences in `<think>` that claim a sense he doesn't have ("the screen is too bright",
   "I can feel the phone get warm") are cut from the kept thought and logged `sense_cut`. Reuse the CLAIMS
   SCREEN/SPACE patterns on think text. Tests: the cut sentence is gone from history; the log has `sense_cut`.

These add honesty; they loosen nothing and are safe to ship with Free will either on or off.

## 14. Coordination with the Rig stage (vampire bites)

The relayed request ("his lip piercing changes between views; he has vampire bites") is handled outside this stage:
the lead updated HIM_DETAILS and the prompts, workflow wosudzobt fixes the turnaround views, and this workflow's Rig
stage fixes every rig plate and mouth sprite (FINAL_REPORT notes `plates/smug.png` is missing his right stud). His doc
§1 already says "two black studs just under your bottom lip", which is the vampire-bites pair, so no doc change is
needed. The Free will build must not touch `rig/` or the rig tests (rigship.test.mjs is the Rig stage's); the final
zip carries both stages' work.

## 15. Open items for the lead

1. The breaker and all caps are page-side only. A server-side backstop on /api/chat (for example 200 calls in a
   rolling hour -> 429, addressed included) would cap spend even if the page misbehaves. Not required for Free will;
   it is a separate decision.
2. Web search calls may cost more than a plain call; the README cost note says "roughly two to three times" rather
   than a fixed figure. About 0.004 USD per plain call (from the smokes); the absolute page-side ceiling is the
   120/h breaker, about 0.5 USD an hour.
3. The shade has no Free will button (three-button limit). If the owner wants one, Pause could become a menu, but that
   is outside this design.
