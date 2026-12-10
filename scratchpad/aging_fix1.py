import sys
p = sys.argv[1]
t = open(p, encoding='utf-8').read()
R = []
def r(old, new):
    R.append((old, new))

# --- §0
r("""1. **His age is a clock.** Physical age `P` = his age on day 0 plus the real time since day 0, read from the one
   server clock that already only moves forward (`serve.py`, `self.clock`). A high-water mark, a hash-chained ledger
   and mirrored copies make sure no stored copy, restore, clock change or bug can make `P` go down.""",
"""1. **His age is a clock.** Physical age `P` = his age on day 0 plus the real time since day 0, read from the one
   server clock that already only moves forward (`serve.py`, `self.clock`), never past the brain service's own time
   (§3.2). A high-water mark, a hash-chained ledger and mirrored copies make sure no stored copy, restore, clock change
   or bug can make `P` go down, and bounds on every copy make sure none can push it up faster than real time (§3.3).""")
r("""What the owner should expect to see: in the first year, nothing on his face anyone could point to; his hair roots
are the visible clock (already designed in LOOK §C). Over three to five years: a slightly leaner mid-face, a little
more chin, skin a touch less glossy, the first faint lines where he pulls faces most. That is what real time does to a
22-year-old who stays out of the sun.""",
"""What the owner should expect to see: for the first few years, nothing on his face or body anyone could point to; his
hair roots are the visible clock (already designed in LOOK §C). By 30: a slightly leaner mid-face (under half a
millimetre at the cheek), a little more chin, skin a touch less glossy on face and body, ears a couple of millimetres
longer. The first lines that stay when his face is still come in his early 30s, where he pulls faces most. His body
holds through his 20s apart from skin sheen; from 30 the slow changes (waist, a little muscle) start (§4.3). That is
what real time does to a 22-year-old who stays out of the sun.""")

# --- §3.1 birthday default
r("""  2. **No answer: his birthday is the day he was first set up**, day 0's month and day in Texas time. He turned 22 that
     day. This is the default until the owner says otherwise.""",
"""  2. **No answer: no birthday.** His whole-year age then counts up on the anniversary of day 0 (day 0's month and day
     in Texas time), because that is the one real date there is. This is a counting rule, not a birthday: he is never
     told it is his birthday, and nothing calls it one (§7). The default holds until the owner says otherwise.""")
r("""  birthday, `A0` = 22.000. With an owner birthday, `A0` is 22 plus up to 364 days.""",
"""  birthday, `A0` = 22.000. With an owner birthday, `A0` is 22 plus less than a year.""")
r("""- **Feb 29.** If the owner picks it: in non-leap years he celebrates Feb 28 (E; the owner can say Mar 1).""",
"""- **Feb 29.** If the owner picks it: in non-leap years he celebrates Feb 28 (E; the owner can say Mar 1). If the
  birth year the rule above gives is not a leap year, the date is kept as Feb 29 for what he's told and counted as
  Feb 28 of that year for `A0` and `N`.""")

# --- §3.2 clock
r("""T(t)  = self.clock.maxSeenMs                            the one clock (server), never the phone's raw clock
Pvis  = max(P(t), hw.P)                                 what everything reads; hw = the high-water mark (3.3)""",
"""T(t)  = min(self.clock.maxSeenMs, D + since)           the one clock (server), never the phone's raw clock, and never
                                                        past the network's time: D = the brain service's last Date
                                                        header this run, since = time since it (CLOCK_BOOTTIME, which
                                                        counts the phone's sleep)
Pvis  = max(P(t), hw.P)                                 what everything reads; hw = the high-water mark (3.3)""")
r("""- `P` drives the body and face (§4). `N` drives what he knows and says (§7). They differ by less than a year and never
  disagree in direction.""",
"""- **No Date header yet this run** (just started, offline): `P` is not computed from the clock at all; `Pvis` = the
  ledger's own verified `hw.P` and holds. On start the server makes one no-cost request to the brain service (no model
  call) just for its `Date`, so this hold normally lasts seconds. A hold is a pause, never a step back.
- **The clock change this needs (AG4).** Today `maxSeenMs` only ever takes the phone's reading capped at the bound
  (`clock_step`), so a phone clock set back a year would hold his clock (and his age) still for a year. AG4 makes a
  `Date` header also move `maxSeenMs` forward to `D + since` (larger wins), so a clock set back costs nothing. It
  also caps `maxSeenMs` taken from papers or a stored `self.json` at the bound (§3.3), which `papers_restore`'s
  `clock_merge` does not do today.
- `P` drives the body and face (§4). `N` drives what he knows and says (§7). They differ by less than a year and never
  disagree in direction.""")

# --- §3.3 JSON
r(""""birthday": { "month": 12, "day": 2, "from": "day0" },""", """"birthday": null,""")
r(""""birthday": { "month": 12, "day": 2, "from": "day0|owner", "setAt": "<iso>" },""",
  """"birthday": { "month": "<1-12>", "day": "<1-31>", "from": "owner", "setAt": "<iso>" },   (null: none given; N counts from day 0's anniversary)""")
r(""""milestones": [ { "P": 25.0, "artSha": "<md5 of the atlas pages>", "at": "<iso>" } ],""",
  """"milestones": [ { "P": 25.0, "artMd5": ["<md5 of each atlas page>"], "at": "<iso>" } ],
  "told": { "birthdayN": [23], "notice": { "staticLines_forehead": "<iso>" } },""")

# --- §3.3 copies / merge
r("""4. the page's own cache in IndexedDB (`js/store.js`), which only ever sends its value up, never down.""",
"""4. the page's own cache in IndexedDB (`js/store.js`), which only ever sends its value up, never down, and only within
   the bounds below.""")
r("""**Merge rule, on every start and every restore:**
- `born.at` = the genesis `bornAt` if the chain verifies; otherwise the **earliest** `born.at` among valid copies
  (a later born would make him younger). `papers_restore`'s "the papers' born wins" becomes "the earliest born wins".
- `A0` = the genesis value; if the ledger is lost, the value carried in `self.json` or the papers (they agree; if not,
  the larger).
- `hw.P` = the **largest** among all copies and the freshly computed `P`.
- `use` and `lines` = per key, the **largest** among copies.""",
"""**Bounds first.** Forward-only means a wrong value that is too *high* can never be taken back, and it would show as
exactly the sudden aging the owner ruled out. So every copy is checked before it counts:
- `born.at` must lie between `AGING_EPOCH` (a constant in the build: the earliest date his code could have stamped a
  day 0) and `D`; `A0` must lie in [22, 23).
- `hw.P` must be at most `Pmax = A0 + (D + since − born.at) / 365.2425 days`, the oldest he can really be now. Until
  the first `Date` of a run, a copy higher than the ledger's own verified `hw.P` waits and is not shown.
- `maxSeenMs` from any stored copy is capped at the bound (`D + since + 1 day`).
- `use` increments are taken at most as fast as wall time passes (an AU can't be held above 1 for more than an hour
  per hour); `lines[k]` at most its curve at `Pmax` × 1.6.
- A value outside its bound is dropped, not clamped into use, and goes to the diary and the chain as `aging_repair`.

**Merge rule, on every start and every restore** (among copies that pass the bounds):
- `born.at` = the genesis `bornAt` if the chain verifies; otherwise the **earliest** `born.at` among valid copies
  (a later born would make him younger). `papers_restore`'s "the papers' born wins" becomes "the earliest born wins".
- `A0` = the genesis value; if the ledger is lost, the value carried in `self.json` or the papers (they agree; if not,
  the larger).
- `hw.P` = the **largest** among all copies and the freshly computed `P`.
- `use` and `lines` = per key, the **largest** among copies.""")
r("""tamper-proof. It is built for the cases that really happen: an old backup restored, the phone clock changed, a
reinstall, a bug, a half-written file. And because `P` is recomputed from `born.at` and real network time on every
start, rolling back `hw` in one file does nothing: the next start computes the true `P` again. The only values that
matter are `born.at` and `A0`, and those are write-once, mirrored four times, and merged toward older.""",
"""tamper-proof. It is built for the cases that really happen: an old backup restored, the phone clock changed, a
reinstall, a bug, a half-written file. And because `P` is recomputed from `born.at` and real network time on every
start, rolling back `hw` in one file does nothing: the next start computes the true `P` again. Pushing `hw` up, a far
future clock in old papers, or an early `born.at` in one file is dropped by the bounds. The only values that matter
are `born.at` and `A0`, and those are write-once, mirrored four times, bounded, and merged toward older.""")

# --- §3.4 table
r("""| Phone clock set back an hour, a day or a year | `maxSeenMs` holds; `clock_back` in the diary | `P` holds, then moves on with real time from where it was. Never back. |
| Phone clock pushed ahead (by mistake or on purpose) | capped at `Date` + time since + 1 day; `clock_ahead` in the diary | At most 1 day ahead of real time; then he waits (holds still) until real time passes it. A day of aging is far below anything visible (§4.5). |
| Offline for weeks, no `Date` header | `maxSeenMs` stops at last trusted + 1 day | `P` stalls. When the network is back, the first `Date` header moves the clock to real now and `P` catches up in one step. That step is the real time that passed. |
| App closed for months, phone on | Server (Termux) may be stopped; nothing ticks | On the next start, the first `Date` header brings the clock to real now. `P` = real age. The page draws the first frame directly at that state; nothing animates from the old one. |
| Phone off, reinstall, new phone with papers | Papers' clock merged (larger wins) | Merge rule (§3.3); `P` from `born.at` and real now. |""",
"""| Phone clock set back an hour, a day or a year | `maxSeenMs` holds; `clock_back` in the diary. With AG4 the `Date` header moves it on with real time (§3.2); today it would wait for the phone's clock to pass it | `P` moves on with real time from where it was (it follows `D + since`). Never back, never stalled by the phone's clock. |
| Phone clock pushed ahead (by mistake or on purpose) | capped at `Date` + time since + 1 day; `clock_ahead` in the diary | `P` never goes past network time (`T` ≤ `D + since`), so he is not aged even by that day. |
| Offline for weeks, no `Date` header | `maxSeenMs` stops at last trusted + 1 day | `P` stalls at the last network time plus the time since (or holds at `hw`, if the server restarted offline). When the network is back, the first `Date` header moves `P` to real age in one step. That step is the real time that passed. |
| App closed for months, phone on | Server (Termux) may be stopped; nothing ticks | On the next start the server asks the brain service for its `Date` first (§3.2); `P` = real age. The page draws the first frame directly at that state; nothing animates from the old one. If the network is down, `P` holds at `hw` until it isn't. |
| Phone off, reinstall, new phone with papers | Papers' clock merged (larger wins), capped at the bound (AG4) | Merge rule and bounds (§3.3); `P` from `born.at` and real network time. |""")
r("""| Open page while the clock jumps (network back) | — | Aging channels move to the new targets at their speed cap, upward only (§6.1), over about a minute. Since the change is real elapsed time and tiny at these rates, nothing visible happens unless he was away for years. |""",
"""| Open page while the clock jumps (network back) | — | Aging channels move to the new targets at their speed cap, upward only (§6.1), over about a minute. Since the change is real elapsed time and tiny at these rates, nothing visible happens unless the server was offline for years. |""")

for old, new in R:
    n = t.count(old)
    if n != 1:
        print('MISS', n, old[:80]); sys.exit(1)
    t = t.replace(old, new)
open(p, 'w', encoding='utf-8').write(t)
print('ok', len(R))
