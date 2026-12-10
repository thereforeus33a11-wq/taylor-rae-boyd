# Request to the hands builders (serve.py, alive/, the do route): aging §15 health readings, self-check, his upkeep

Source: `rig2/AGING_SPEC.md` §15.5 (owner Q5), as reviewed and cross-checked (§15.13, §15.13.1). After H29, with AG4
(or AG4 does it if the lane is closed). Supersedes `HANDS_nails_health.md`: nails move to AG11 after WD1
(`AGING15_WARDROBE.md`), health is here. Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `AGING15_HANDS.pre_rulings.md`. Changed: item 4; new: item 10.

1. **Daily reader** (`alive/health.py` from AG3b does the math; serve.py runs it once a day and on events), the Phase 1
   column of §15.5.2:
   - error kinds from serve.py, the page (`POST /api/aging/health/note`, kinds only) and the runner's `log('error')`;
   - **his add-ons' errors, freezes and add-ons left failing** (his own made code, MAKER U2);
   - crash and restart counts (clean-exit marker, supervisor restarts, page crash reloads);
   - failed jobs from the hands record; broken or stale data;
   - `termux-battery-status` `health` (UNKNOWN = no data) and `cycle` where present;
   - minutes at battery ≥ 44 °C over the sampled time only;
   - `os.statvfs` free %; `/proc/meminfo` hourly if readable (checked once on the phone; left out if not);
   - reboots by `CLOCK_BOOTTIME` going back (recorded, not a strain);
   - folder sizes for bloat.
   Numbers and kinds only, never contents. Not read while paused or stopped.
2. **One reader with M9.** MAKER's upkeep record (§4.4) counts the same things (bytes by kind, add-on errors, device
   storage, battery, heat). Whichever of AG4 and M9 lands first owns the counting, and the other reads its output. No
   second battery or `statvfs` poller.
3. **Left out, logged by kind** (T28): errors, failed jobs and downloads caused by the network being down, the brain
   service or a website answering with an error or a rate limit, the owner's Pause or Stop, the spending floor or
   cost breaker, and refusals by Safety, the kid guard or `kid_stop`. The same goes for an add-on failing for those reasons.
4. **The owner's sense switches:** battery health, wear and heat only while the owner's battery or heat sense is on
   (`_batt_allowed()`); with both off they are no data. Battery wear stays a strain (lead ruling X-L1). **Lead ruling
   X-L4:** live sight's phone-protection back-off (L5, `to_livesight_from_aging.md` item 3) may read the battery
   temperature with both senses off, as an app safeguard. That read is not this reader: it never feeds `health.json`,
   the strains, the diary or anything he sees, and the health readings stay no data while the switches are off.
5. **Daily self-check** (new): every record parses; aging and health ledgers verify; installed file shas match the
   install manifest; no stale lock or lease; runner heartbeat fresh; no queued job past its deadline. Result: checks and
   failures by name.
6. **His upkeep act** `tidy` (his choice, through `do`, held gate as usual): prunes only inside his own folders (logs past
   retention, caches over caps, same-sha duplicates, temp leftovers, archives past retention). Never his records,
   memories, ledgers, `persona/`, the owner's files or anything outside his data folder. Logged as an upkeep event.
7. **`check myself`** act: returns the day's readings (§15.5.8) as a result bracket.
8. **Never inputs:** battery level or drain, any sense's battery use, screen hours, talk volume (T28, T42).
9. Routes: `GET /api/aging` gains `health` and `condition` (the §15.5.9 getter); `POST /api/aging/health/note` (page,
   kinds only, rate-limited); the Phase 2 readings POST accepted only from a proven load (FIX4 pairing), refused while
   paused or stopped (T39).
10. **The forget screen's server side (lead ruling L3; AGING §15.6.1).** Today `forget()` in serve.py writes
    `fresh_memory()` for scope `person` and `all`, which drops `memory.json`'s `life` and with it the maturing record
    `life.grown` (MIND1 `AGING15_MIND1.md` items 3 and 8).
    - **Keep it by default:** for `person` and `all`, carry `life.grown` (and its `since` and `resetAt`) into the fresh
      memory. Scope `one` never touches it.
    - **The owner's option:** `POST /api/forget` accepts `reshape` (boolean, default false; anything else is 400). With
      `reshape: true`, `grown` is written neutral (reactivity and settling 1, ease 0, patience 0) with `resetAt` now.
      The diary's `forget` entry records `reshape`. Owner-only and fenced exactly as the route is today.
    - **Restores and papers:** a `grown` older than the stored `resetAt` is ignored on merge, so an old copy never brings
      it back.
    - **Never touched by either:** `aging.json`, `health.json`, the nails and body-hair look state, his identity file,
      the house rules (as today).
    - Test: T53's server part (both scopes keep `grown`; `reshape: true` resets it with a new `resetAt`; `reshape: 1`
      or a string is 400; older papers don't restore it; the aging and health records are byte-identical before and
      after).
