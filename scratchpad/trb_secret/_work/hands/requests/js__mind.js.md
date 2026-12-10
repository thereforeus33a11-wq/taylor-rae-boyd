# Request for js/mind.js (owner H20, wave 3): the owner's lane for the turns that answer them

From: H5 (the meter in `alive/spend.py`). File: `js/mind.js`. For H20, alongside its row's `ownerInput` and 429 items.

The meter (design 13.3) puts a call in the owner's lane only when it carries `X-Taylor-Input` with a valid id; each id
gives **3** brain calls within 30 minutes. Everything without one is his own lane (130 brain calls an hour at the
default cap, 60 cents an hour, 300 cents a day, the balance floor). The owner's lane covers "turns addressed to him,
the look-up turns that follow". Today only the addressed turn itself carries the id:

1. **The look-up result turn.** Where: the `go` closure in the function that reacts to a finished look-up (it ends
   `this.turn(null, { kind: 'event' })` for `origin !== 'own'`). What: when the look-up came from an addressed turn
   that carried an `inputId`, start the result turn with that same id (`this.turn(null, { kind: 'event', inputId })`,
   so `_attempt` sends it on `X-Taylor-Input` as it does for `kind: 'addressed'`). Why: without it, the answer to
   "who won last night" is his lane and stops when he has spent his own hour.
2. **The retry of an addressed turn** (`_attempt`'s one retry, and the no-tags retry) keeps the record's `inputId`
   (it already rides on `rec`; check the retry builds its request from the same `rec`). The 3 calls an id gives cover
   the turn, one retry and one look-up result.
3. **The 429.** Row item "The 429 check becomes `/closed cap|meter/`": the meter's body is
   `{error: 'meter', lane: 'his' | 'owner', why: 'calls' | 'hour' | 'day' | 'floor', until}` (`until` in epoch ms or
   null). On `lane: 'owner'` (only past 200 brain calls an hour, or 20 above 1.5 x the owner's cap), log it like the
   page's own breaker.

Test idea: an addressed turn with an `inputId` whose look-up comes back starts the result turn with
`X-Taylor-Input` equal to that id; a look-up he started himself carries none.

# From H2 (page foundations): his brackets for the owner's new switches and checks

File: `js/mind.js` (H20). H2 makes the page send these bus events (`js/senses.js` houseDiff and `js/safety.js`
safetyEvents); `_houseEvent` does not pend a bracket for them yet, so today he only gets the logged notice.

1. **Hands reworded** (plan: Hands is now his hands on their phone and his own phone). `HOUSE_LINES`:
   - `'house.hands_on'`: `'[They switched your hands on.]'`
   - `'house.hands_off'`: `'[They switched your hands off: nothing on their phone, and your own phone, closet and workshop are gone for now.]'`
   The memory words in `js/senses.js` HOUSE_WORDS already read "the house switched your hands off/on".
2. **His screen, his style, his add-ons** (`house.screen_on/off`, `house.style_on/off`, `house.addons_on/off`; data
   `{by, at}`). Pend the `js/hands_words.js` line for each: `sw_screen_on`, `sw_screen_off`, `sw_style_on`,
   `sw_style_off`, `sw_addons_on`, `sw_addons_off`. Import it under another name (`import { handsLine as handsWords }
   from './hands_words.js'`): mind.js already has its own `handsLine`. Facts, told on his next turn, like
   `house.hands_on/off` (no event turn).
3. **The phone settings he may reach** (`house.phoneset`, data `{by, at, added, removed}`, each a list of
   `wallpaper | lockScreen | brightness | volume`): `added` non-empty → `phoneset_on` with `{list}` = the added ones in
   plain words (wallpaper, lock screen, brightness, volume); only `removed` → `phoneset_off`.
4. **The new Safety checks** (`house.safety.<key>_off/on` for `refusalStop`, `batteryStop`, `phoneLimits`,
   `captionFloor`, `addons`; the master's `items` may now list them too). `safetyLine` in `js/safety.js` already has
   their words (SAFETY_OFF / SAFETY_ON). The switch lists only the four old keys by name, so the new ones fall to the
   default. Replace the listed cases with one check before the switch: `k.startsWith('house.safety.')` and the key
   is in `SAFETY_KEYS` → the `_off` branch (pend plus event turn) or the `_on` branch (pend). safetyEvents only sends
   a check he could feel (`safetyNeeds`), so with his hands off nothing new reaches him.

Check: `tests/unit/hands/brackets.test.mjs` (every bracket through hands_words) and `tests/unit/mind/safety.test.mjs`
(H2 added the new keys' lines). A mind test: each of the events above pends exactly its line, and a Hands-off house
brings none of them (the RIGHT NOW golden stays byte for byte).
