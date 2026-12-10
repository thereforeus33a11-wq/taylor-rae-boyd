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
