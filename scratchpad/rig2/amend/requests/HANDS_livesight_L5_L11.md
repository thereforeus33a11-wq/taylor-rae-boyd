# Request to the hands builders: live sight server parts (L5, and L11 if it goes ahead)

From `rig2/LIVE_SIGHT_SPEC.md` §20 (owner answers, 10 Dec) with its review (§20.10) and cross-check. For after H29, when `serve.py`, `js/config.js`, `alive/spend.py` and `alive/senses.py` are free. Nothing here loosens a fixed line.

## L5: `serve.py`
- `POST /api/livesight/read`:
  - takes a crop (at most 768 px on its long side) from `grabCrop`, never a full frame; age read first for every person in it (§5.3, §19.1, §19.2), unchanged;
  - **no hourly cap** (`BUDGET.sightReadsPerHour`, `senses.sightReads`, `liveSight.readsPerHour` retired);
  - the daily ceiling `house.liveSight.looksPerDayCents`, whole cents 0–500, **default 25**, on the spend meter's day (the phone's local midnight, `spend.py _day`). At the ceiling: refuse with `eyes.lookout` once a day ("your close looks are used up for today; they're back after midnight. Your eyes work as normal.");
  - **safety reads** (a new person, §20.2.3) are outside the ceiling but not the floor;
  - when the answer comes back, check the eyes switch, Pause, Stop and the kid window again; if any changed while it was in flight, drop it (nothing to him, nothing to the senses log);
  - 451 in a kid window or with a minor flag, as now.
- `house_loosens`: `liveSight.heFlips` leaves it (missing = `'on'`; either way accepted from any page). Raising `looksPerDayCents` joins it (a spend ceiling raised), refused from an unpaired page; lowering it is accepted.
- **`senses.camClosed` stays `'off'` at L5, and is not moved.** Today `'on'` starts the pickup still that writes to `data/tmp`. Its default turns `'on'`, with a one-time move of a stored `'off'` (log line), only when L10 installs, or L11 if the lead's item 2 says yes.
- Serve `alive/senses.py`'s light reading to the page as a number (lux), or nothing when the `light` sense is off.
- The senses-log fallback: if the runner holds his mind while the page is detached, the page posts sight event summaries (words only) to the senses log, read by the runner like any sense.

## L5: `alive/spend.py`
- Add lane `sight` to `LANES`. Looks and safety reads settle there from their own `usage` at the Eyes row's price. They never count toward the breaker's calls an hour, his talk budget, the closed-life 0.50 USD, or the hands ceilings.
- **The Venice floor for `sight` is a fixed line, not a Safety item:** max(500 cents, `hands.balanceFloorCents`), applied whatever the Hourly cost breaker and the Safety master say. `balance_wanted()` is true for `sight` whenever the lane was used since the last reading, even with `page_cap() is None`. With no good reading (none in the last 30 minutes) no look or read is made until one comes.

## L5 tests (Python, §20.8.1 items 4–5)
100 reads an hour pass under the ceiling; the ceiling stops reads and gives `eyes.lookout` once while on-phone sight goes on; the floor holds with the breaker on and off; no reading in 30 minutes → no read, a reading asked for; safety reads pass the ceiling, not the floor; lane totals stay separate; unpaired raise refused; an answer after Pause/Stop/eyes off/kid window dropped; MINOR on the back → `kid_stop` and the kid window, no owner flag, nothing to him; front → the flag; not-read person in a sexual thread → UNSURE pause; ADULT → "somebody else came into view" only; `camClosed` still `'off'` after L5 installs.

## L11: Termux stills (only if lead item 2 says yes and STUDY_SIGHT A3 checks 1–2 pass)
`alive/sight_still.py` (new), replacing today's `on_pickup` camera still:
- runs only while the runner holds his mind, eyes on, `camClosed` on, awake, not paused, no kid window or minor flag;
- his chosen camera, id from `termux-camera-info` by `facing` (lowest id each); the hard-coded `-c 1` goes;
- read the bytes, **delete the file before decoding**, decode in memory (Pillow; add its row to `alive/perms.py`), keep a 160 × 120 grey copy in memory for the difference, a JPEG of at most 768 px for a read, drop the full size at once;
- rate: one a minute while the phone is in use (pickup or motion in 5 min), one every 5 minutes when still, none asleep or face-down in the dark (proximity near and under 1 lux), one at once for his `<look>`; never two at once;
- three 0-byte results in a row stop the stills until the next pickup or app open, told once;
- eyes off, Pause or Stop: no new shot; a shot in flight has its file deleted and its result dropped.
- Tests: file deleted before decode; nothing left under `data/` after a run, including on a decode error; the 0-byte rule; no shot when paused, eyes off, kid window or minor flag; rate by pickup, stillness and sleep; id by facing.
- If item 2 says no: today's pickup still (`alive/senses.py camera()`) also goes off, since it writes and deletes a full-size picture the same way (§20.10 lead item 9).
