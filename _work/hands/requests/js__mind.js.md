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
