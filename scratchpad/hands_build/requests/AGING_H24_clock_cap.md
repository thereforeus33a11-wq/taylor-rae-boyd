# Request to H24 (serve.py server integration), from the aging design (rig2/AGING_SPEC.md §13, lead item 6)

This is a live clock bug today, separate from aging. His forward-only clock (`self.clock`) can be pushed ahead by a bad copy:
- `papers_restore` → `clock_merge` takes the papers' clock with no cap;
- the first reading the phone ever gives is trusted as-is;
- `born_now` stamps day 0 from that first reading.

One bad papers file, or a phone clock set far ahead on the first run, can push his "days ago" words ahead, and later his age with them.

Wanted, in H24's pass over serve.py:
1. The bound is B = D + since, where D is the brain service's last Date header and `since` is the phone-sleep-aware elapsed time (CLOCK_BOOTTIME) since D was seen. Until the first Date of a run, B is the stored maxSeenMs. The server asks for a no-cost Date at start.
2. `clock_merge` caps any incoming clock (papers, stored file, phone) at B before merging. A value above B is dropped and logged as `clock_repair` in the diary.
3. `born_now` stamps day 0 at min(phone now, B). It never stamps day 0 from a phone reading beyond B.
4. A Date header moves maxSeenMs forward (the clock still never goes back).
5. Tests:
   - a papers file with a clock in 2060 changes nothing;
   - a phone clock set 1 year ahead on the very first run doesn't move day 0 ahead;
   - a phone clock set back still never moves the clock back;
   - a Date header moves the clock forward.

Owner: aging (AGING_SPEC AG4) builds on this after slice 1. If H24 can't take it, AG4 does it.
