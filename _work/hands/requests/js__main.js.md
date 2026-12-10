# Request for js/main.js (owner H23, wave 3): the meter's 429 and its routes

From: H5, fix round 1. File: `js/main.js`. For H23, alongside its row's `ownerInput` item.

- `POST /api/meter/owner-input` takes `{at, kind}` (`kind` a short lowercase word such as `say` or `type`) and answers
  `{id}` (`'p-'` + 16 hex). It is fenced (stale and lease). It answers 403 when the lease holder is the runner. Words are
  never sent or kept. An id gives 3 brain calls within 30 minutes.
- The meter's 429 body is `{error: 'meter', lane: 'his' | 'owner', why: 'calls' | 'hour' | 'day' | 'floor', until}`
  (`until` epoch ms, or null when the owner's ceiling is 0). It is a superset of RECONCILE's `{error:'meter',
  lane:'his', until}`. An owner-lane refusal exists (past 200 brain calls an hour at the default cap); anything that
  shows the meter (the builder, Settings) should read `lane` and `why`, not assume his lane.
- `GET /api/meter` (paired owner only, 403 `{error: 'pair'}` otherwise) answers
  `{day, breaker, est, balanceCents | 'unreadable', balanceFloorCents, his: {callsHour, spendHourCents, spendDayCents,
  callsCap, spendHourCapCents, spendDayCapCents}, owner: {callsHour, spendHourCents, spendDayCents, callsCap}}`, caps
  null with the breaker off.
- While the balance is under the floor, the server reads it every 10 minutes (no call of his needed), so a top-up
  opens his lane at the next reading; `until` on a `floor` refusal is that next reading.

---

# From H6 (style core): mount his style once at boot

File: `js/main.js` (H23's boot hooks; H18 or H2 if either holds the file first).

- `import { mountStyle } from './style.js';` and, once the house has loaded (next to the body build's `onAppearance`
  wiring), `mountStyle({ house: () => house });` where `house` is the page's copy of the owner's house (the one
  `serverHouse` / `applyLocal` keep current). Call it once.
- Nothing else is needed in `main.js` for his style: `mountStyle` listens to `his:switch` (Hands or His style off →
  plain in the same tick; both back on → `GET /api/style`) and to `his:sse` `style` (`{current}` → applied at once),
  which H2 already fires. It reads `house.hands.topTint` (`'on'` tints Chrome's top bar with his wall) and Safety
  `captionFloor` through `safetyOn` each time it applies.
- `mountStyle` also puts an empty `#room` div first in `body` (his room layer behind the canvas, `aria-hidden`).
- Settings' "Reset his room" (H23) posts `/api/style/owner {op:'reset'}`; the SSE `style` event that follows repaints the
  page, so `main.js` need not call `applyStyle` itself.

# From H9 (`hands/phoneset.py`, fix round 1): the owner's original pictures, and the phone rows' state

For the owner's Settings card "His phone settings" (H23).

1. **Check the picture's size before sending it.** `POST /api/phoneset/owner {op: 'originals', wallpaper?: {data},
   lock?: {data}}` sends the picture as base64. The route's body max is 28 MiB (`hands/phoneset.py OWNER_MAX`, PLAN_CHANGES
   S11). A file up to 20 MiB is taken; one a little over (21,000,000 bytes, a "21 MB" phone photo) gets
   `400 {error: "That picture's over 20 MB: pick a smaller copy", tooBig: true}`. But any file over about 21 MiB is
   past 28 MiB once it is base64, and serve.py's gate answers **413 `{error: "too big"}`** before the body is read, not
   the plain line. So: read `file.size` first, and over `20 * 1024 * 1024` show the plain line ("That picture's over
   20 MB: pick a smaller copy") without sending; on a 413 anyway, show the same line. Send one picture per request
   (wallpaper and lock separately), never both in one body.
2. **`GET /api/phoneset`** (paired only, no switches, so it reads while Hands is off; not in the plan's §3.2 table):
   `{rows: {wallpaper, brightness, volume, lockScreen}, last: {what: {value, at}}, originals: {wallpaper, lock,
   brightness, brightnessReads}, limits, putBackOnEnd}`. `brightnessReads: false` is when to show the owner's
   brightness level box (the phone's `settings get` doesn't answer).
3. Put back: `{op: 'putback', what}` and `{op: 'putbackAll'}` answer at once even while one of his changes is going
   through; his change then goes back too (he is told `phone_refused` with why `owner_back`).

# From H7 (sandbox core): mount his add-ons once at boot

File: `js/main.js` (H23's boot hooks; whoever holds the file first).

- `import { mountAddons } from './addons.js';` and, once the house has loaded (next to `mountStyle`), call it once:

  ```js
  const addons = mountAddons({
    house: () => house,                         // the page's copy of the owner's house (serverHouse / applyLocal)
    values: () => ({ face: <his face now, a short word or null>, style: <his style's six colour choices or null>,
      colors: <token name -> '#rrggbb', his style resolved>, families: <font id -> CSS family> }),
    onFact: (f) => <his line through js/hands_words.js, as every other {key, fills} fact>,
    onOwner: (o) => <the owner's toast: {kind:'kid_flag', id, name, category}>,
    onKid: ({ where }) => mind.kidStop(where),  // 'addon': the Safety build's stop outcome
    onError: (id, e) => <his bench, when H16's workshop is up>,
    onProposal: (p) => <H16's maker proposals>,
  });
  addons.refresh();
  ```
- Nothing else: `mountAddons` listens to `his:switch` (Hands off or Add-ons off removes every frame in the same tick;
  His mind paused removes the Try frame and the theme) and to `his:sse` `addons` (`{index, fact?}`), which H2 already
  fires. With no `onKid` it posts `/api/kid {where:'addon'}` itself.
- It names no owner route.

