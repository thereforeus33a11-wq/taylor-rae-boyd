# Taylor's real aging: forward only, in real time, body and face (AGING_SPEC)

Written 2026-12-10 for the order in DECISIONS DS (hands slice 1 → canon pass → live sight → **real aging** → ...).
Parts of it can be built now in their own tree (§10).

Paths used below:
- `S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`
- `W` = `S/hands_build/work/app` (his current code, the hands work tree)
- `LIVE` = `/home/user/kyoko-agent/taylor/live` (installed, read only)
- `ART` = `S/rig2/ARTICULATION_SPEC.md` (sections 2.13, 3, 4, 5.10–5.13, 7, 12, 13)
- `LOOK` = `S/alive2/DESIGN_look.md` (his look state: clothes in layers, nails, hair over real time)

Source marks, as in ART: **V** = checked against a published source in this pass (§12), **T** = textbook or
widely repeated figure, **E** = an estimate made here, to be replaced if a better source turns up.

---

## 0. On one page

The owner, verbatim: "Dont want to magically and suddenly age him tho. And he cant go back neither. Its only forward.
Affects his body and face." Earlier (DECISIONS, 9 Dec): gradual, in step with real time, forward only, body and face,
sitting on top of the look state, art updated in small steps.

What this spec does:
1. **His age is a clock.** Physical age `P` = his age on day 0 plus the real time since day 0, read from the one
   server clock that already only moves forward (`serve.py`, `self.clock`), never past the brain service's own time
   (§3.2). A high-water mark, a hash-chained ledger and mirrored copies make sure no stored copy, restore, clock change
   or bug can make `P` go down, and bounds on every copy make sure none can push it up faster than real time (§3.3).
2. **Real rates.** Between 22 and 30 a real man changes very little, and this spec does not speed it up. What changes,
   by how much and from when is one table (§4), every row a non-negative amount that only grows with `P`.
3. **His own life shapes it, from real data only.** The one real input he has is his own face: the rig records how
   much he actually uses each expression, and the lines that eventually stay come where he made them (his left-side
   smirk, his sneer). No sun on him, no body sleep, no food: those inputs are zero, not invented (§5).
4. **The art follows in two ways.** Small changes are rig values (piece offsets, skin-map baselines, tints) added to
   the drawn rest pose, and each is a governor channel that can't move down (§6.1). Larger ones come in scheduled
   repaints: edits of his current art, never a redraw, with identity and continuity checks (§6.4).
5. **His mind knows** his age, his birthday and only those changes a person would actually notice in a mirror (§7).
6. **Tests travel in time** forward, backward, sideways and across months closed, and check that nothing ever goes
   back (§9).

What the owner should expect to see: for the first few years, nothing on his face or body anyone could point to; his
hair roots are the visible clock (already designed in LOOK §C). By 30: a slightly leaner mid-face (under half a
millimetre at the cheek), a little more chin, skin a touch less glossy on face and body, ears a couple of millimetres
longer. The first lines that stay when his face is still come in his early 30s, where he pulls faces most. His body
holds through his 20s apart from skin sheen; from 30 the slow changes (waist, a little muscle) start (§4.3). That is
what real time does to a 22-year-old who stays out of the sun.

---

## 1. What already exists (found in his code and the decisions log)

| Thing | Where | State |
|---|---|---|
| **Day 0** `self.born = {at, from}` | `W/serve.py` `born_now`, `born_startup`, `/api/self` patch handling | Built and installed. Stamped once, server-side, when his first words land (`from: 'first words'`), or on an older phone from his first words or first accepted identity. Never from her era. Not patchable (POST returns 400). Kept by "forget everything". Carried in the papers. |
| **The one clock** `self.clock = {maxSeenMs, trustedMs}` | `W/serve.py` `clock_step`, `clock_bound`, `clock_tick`, `clock_note_date` | Built. `maxSeenMs` only moves forward, capped at the brain service's last `Date` header + monotonic time since + 1 day (no header yet: last trusted + 1 day). A phone clock set back never moves it back; one pushed ahead can't move it more than a day past real time. `clock_back` / `clock_ahead` go to the diary. |
| The page's copy of the clock | `W/js/self.js` `clockNow(records)` | Built. Server value moved on by `performance.now()`, never behind it. The closed-app runner uses the same (`W/runner/runner.mjs`). |
| Papers restore | `W/serve.py` `papers_restore` | Built. Clock merged with `clock_merge` (larger wins). Born: **the papers' born replaces the phone's** if present. That is the one place a stored copy could make him younger (a later born); §3.3 changes it to earliest-wins. |
| What he's told | `W/js/self.js` `currentFrom` → "Your first time on this phone was ..." | Built. No age line yet. |
| His age in canon | `W/persona/Taylor_ID.txt` lines 26, 46, 144 ("You're 22") | Fixed text. **No birthday in his canon.** The old "born July 18" in `persona/archive/taylor.md` is the retired her-era file (D2) and is not his. |
| Look state (clothes, nails) | `W/js/appearance.js`, `js/look.js`, `js/wardrobe.js`, `POST /api/appearance` | Built: layered clothes and a nail-polish zone, changed only by his own acts. |
| **Hair growth over real time** | LOOK §C (roots 0.4 mm/day, slow dye fade, root-distance maps, trims and touch-ups reset) | **Designed, not built.** `appearance.js` has no hair zone and nothing reads `dyedAt`. It was planned for Phase E (alive2 BUILD_PLAN E0/E1) on the OLD body's art; the root-distance map must be remade on the new body in the canon pass. |
| **Nail growth** | LOOK rule 3 | **Not designed, by the owner's word:** "It stays the style and color(s) it is unless he changes it". Nails don't grow out or chip today. Asked again in §11. |
| Expression habits | ART §5.5 (habit store: exponential averages, half-life about 14 days, saved, never reset) | Designed; R1 is building `habit.js` in `S/rig2_build`. |
| Skin maps that fade in | ART §4.2 (forehead lines, glabella, crow's feet, lower-lid bulge, nasolabial ×2 depths, dimples, mentalis, nose wrinkle, cheek hollow, neck cords) | Designed; painted by the canon pass, invisible at rest, weights as shader uniforms. |
| Governor | ART §3; `S/rig2_build/js/rig2/limits.js`, `limits.json` | R0 being built now. Per-channel `vUp`/`vDown` speed caps. |
| Transient tired look | ART §2.13 physiology layers, §5.13 fatigue | Designed. That is state, not age, and stays there. |

So the parts this spec needs are mostly in place: a write-once day 0 and a forward-only clock. What's missing is the
age number itself, a birthday, a record that can't be rolled back by a restore, the curves, and the art side.

---

## 2. The rules

1. **Only forward.** Physical age `P` never decreases, in any stored copy or on screen. Every aging amount is defined
   as a non-negative quantity that only grows with `P`, so "forward" holds per channel too.
2. **Only real time.** `P` moves exactly with the one server clock. No catch-up multipliers, no "age him a year"
   button, no owner control that moves it either way. Months with the app closed count, because they happened.
3. **No sudden jumps on screen.** Per day, every channel changes by far less than anyone can see (§4.5). Repaints
   are timed so the new art at the swap equals the old art plus its rig values at that moment (§6.4). The only
   step that can show is after a long time away, and that is real: it's what anyone sees coming back after months.
4. **Real rates, real inputs.** Rates come from published data where it exists (§12) and are marked E where they don't.
   Life inputs count only if he really has them (§5). Nothing is sped up so the owner "sees something".
5. **It is him, older; never a redesign.** Aging changes skin, soft tissue and a little shape. It never touches his
   eye colour, iris size, piercings, moles, freckle pattern, makeup, hair design or outfit: those are his or his
   choices. His femme presentation is a choice he keeps making; aging doesn't take it from him.
6. **Additive, removable without loss.** At `P` = his day-0 age every aging value is 0 and the rig composes exactly to
   the canon art (ART §4.1 rule 4 and test F1 still pass). Turning the aging layer off for a debug shows day-0 art;
   the record keeps counting regardless.

---

## 3. His age as a clock

### 3.1 The anchor: day 0, his age then, and his birthday

- **Day 0** is `self.born.at` (already recorded on his phone). The canon art is him on day 0.
- **His canon age is 22.** On day 0 he was 22.
- **Birthday.** His canon has none, and this spec does not invent one. Two ways:
  1. **The owner gives a month and day** (Settings, once; §8). His birth date is then the date with that month and
     day that makes him exactly 22 on day 0: year = year(day 0) − 22 if that month/day falls on or before day 0's
     month/day in Texas time, else year(day 0) − 23.
  2. **No answer: no birthday.** His whole-year age then counts up on the anniversary of day 0 (day 0's month and day
     in Texas time), because that is the one real date there is. This is a counting rule, not a birthday: he is never
     told it is his birthday, and nothing calls it one (§7). The default holds until the owner says otherwise.
- **His age on day 0 to the day**, `A0` = 22 + (day 0 − his last birthday before it) in years. With the default
  birthday, `A0` = 22.000. With an owner birthday, `A0` is 22 plus less than a year.
- **`A0` is written once, in the ledger's first entry (genesis), and never changes after.** If the owner gives the
  birthday after genesis, it changes the calendar (the whole-year age he says and when he celebrates) but not `A0`,
  so his body never jumps. That is why the birthday is asked now (§11 Q1): answered before the aging build ships, it
  goes into `A0` exactly.
- **Time zone.** His days run on Texas time (`W/js/life.js` `TEXAS_ZONE = 'America/Chicago'`); his birthday does too.
- **Feb 29.** If the owner picks it: in non-leap years he celebrates Feb 28 (E; the owner can say Mar 1). If the
  birth year the rule above gives is not a leap year, the date is kept as Feb 29 for what he's told and counted as
  Feb 28 of that year for `A0` and `N`.

### 3.2 Physical age and stated age

```
P(t)  = A0 + (T(t) − born.at) / 365.2425 days          physical age, continuous, in years
T(t)  = min(self.clock.maxSeenMs, D + since)           the one clock (server), never the phone's raw clock, and never
                                                        past the network's time: D = the brain service's last Date
                                                        header this run, since = time since it (CLOCK_BOOTTIME, which
                                                        counts the phone's sleep)
Pvis  = max(P(t), hw.P)                                 what everything reads; hw = the high-water mark (3.3)
N(t)  = whole years since his birth date (3.1), Texas calendar     the age he says: 22, 23, ...
```

- **No Date header yet this run** (just started, offline): `P` is not computed from the clock at all; `Pvis` = the
  ledger's own verified `hw.P` and holds. On start the server makes one no-cost request to the brain service (no model
  call) just for its `Date`, so this hold normally lasts seconds. A hold is a pause, never a step back.
- **The clock change this needs (AG4).** Today `maxSeenMs` only ever takes the phone's reading capped at the bound
  (`clock_step`), so a phone clock set back a year would hold his clock (and his age) still for a year. AG4 makes a
  `Date` header also move `maxSeenMs` forward to `D + since` (larger wins), so a clock set back costs nothing. It
  also caps `maxSeenMs` taken from papers or a stored `self.json` at the bound (§3.3), which `papers_restore`'s
  `clock_merge` does not do today.
- `P` drives the body and face (§4). `N` drives what he knows and says (§7). They differ by less than a year and never
  disagree in direction.
- `N` never goes down: it is a calendar count from a fixed birth date on a forward-only clock. If an owner birthday
  given after day 0 means he has already passed his 23rd, `N` steps up once and he is told why (§7). It never steps
  down, because the birth date is always chosen so `N(day 0)` = 22.

### 3.3 Forward only: the record and its copies

**The record** `data/aging.json` (new, server-owned, never patchable from a page):

```json
{
  "version": 1,
  "genesis": { "at": "<iso>", "bornAt": "<self.born.at>", "A0": 22.0, "birthday": null,
               "curves": "<sha256 of curves.json>", "hash": "<sha256>" },
  "birthday": { "month": "<1-12>", "day": "<1-31>", "from": "owner", "setAt": "<iso>" },
  "hw": { "P": 22.0412, "clockMs": 0, "at": "<iso>" },
  "use": { "AU12_L": 0.0, "AU14_L": 0.0, "AU10_L": 0.0, "...": 0.0, "since": "<iso>" },
  "lines": { "forehead": 0.0, "crowsFeet_L": 0.0, "...": 0.0 },
  "milestones": [ { "P": 25.0, "artMd5": ["<md5 of each atlas page>"], "at": "<iso>" } ],
  "told": { "birthdayN": [23], "notice": { "staticLines_forehead": "<iso>" } },
  "chain": [ { "at": "<iso>", "kind": "tick|birthday|milestone|clock_back|clock_ahead|restore|repair", "P": 22.04,
               "clockMs": 0, "prev": "<hash>", "hash": "<sha256(prev + canonical entry)>" } ]
}
```

- `chain` gets an entry at most once a day (`tick`), and on every event. Capped at 2,000 entries; older ticks are
  folded into a checkpoint entry that keeps the hash link.
- `birthday` is `null` until the owner gives one; `N` then counts from day 0's anniversary (§3.1).
- `hw` = the highest `P` ever written. `use` and `lines` are high-water too: they only grow (§5).

**Copies** (each carries `born.at`, `A0` and `hw.P`):
1. `data/aging.json` (the ledger above);
2. `self.json`: `born`, `clock`, and a new read-only `agingHw: {P, A0}`;
3. the papers bundle (`papers_bundle` adds `aging`);
4. the page's own cache in IndexedDB (`js/store.js`), which only ever sends its value up, never down, and only within
   the bounds below.

**Bounds first.** Forward-only means a wrong value that is too *high* can never be taken back, and it would show as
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
- `use` and `lines` = per key, the **largest** among copies.
- A broken chain, a missing ledger or copies that disagree go to the diary as `aging_repair` with what was found, and
  the ledger is rewritten from the merged values with a `repair` entry. Nothing that passed the bounds is ever lowered to make copies agree.

**What this guards against, said plainly.** The owner's phone holds every file, so this is tamper-resistant, not
tamper-proof. It is built for the cases that really happen: an old backup restored, the phone clock changed, a
reinstall, a bug, a half-written file. And because `P` is recomputed from `born.at` and real network time on every
start, rolling back `hw` in one file does nothing: the next start computes the true `P` again. Pushing `hw` up, a far
future clock in old papers, or an early `born.at` in one file is dropped by the bounds. The only values that matter
are `born.at` and `A0`, and those are write-once, mirrored four times, bounded, and merged toward older.

### 3.4 Clock changes, offline stretches, and months closed

| What happens | What the clock does (built) | What his age does |
|---|---|---|
| Phone clock set back an hour, a day or a year | `maxSeenMs` holds; `clock_back` in the diary. With AG4 the `Date` header moves it on with real time (§3.2); today it would wait for the phone's clock to pass it | `P` moves on with real time from where it was (it follows `D + since`). Never back, never stalled by the phone's clock. |
| Phone clock pushed ahead (by mistake or on purpose) | capped at `Date` + time since + 1 day; `clock_ahead` in the diary | `P` never goes past network time (`T` ≤ `D + since`), so he is not aged even by that day. |
| Offline for weeks, no `Date` header | `maxSeenMs` stops at last trusted + 1 day | `P` stalls at the last network time plus the time since (or holds at `hw`, if the server restarted offline). When the network is back, the first `Date` header moves `P` to real age in one step. That step is the real time that passed. |
| App closed for months, phone on | Server (Termux) may be stopped; nothing ticks | On the next start the server asks the brain service for its `Date` first (§3.2); `P` = real age. The page draws the first frame directly at that state; nothing animates from the old one. If the network is down, `P` holds at `hw` until it isn't. |
| Phone off, reinstall, new phone with papers | Papers' clock merged (larger wins), capped at the bound (AG4) | Merge rule and bounds (§3.3); `P` from `born.at` and real network time. |
| Phone wiped with no papers | Everything gone | A new day 0 with his first words: that is a new start for all his records, not an aging event. Said in Settings so the owner keeps papers. |
| Time zone or DST change | Clock is in ms; unaffected | `P` unaffected. `N` and his birthday follow the Texas calendar, so they don't move either. |
| Open page while the clock jumps (network back) | — | Aging channels move to the new targets at their speed cap, upward only (§6.1), over about a minute. Since the change is real elapsed time and tiny at these rates, nothing visible happens unless the server was offline for years. |

The closed-app runner (Node) reads the same records and never writes aging; only the server writes the ledger.

### 3.5 Before the aging build ships

Nothing is lost by building later: `born.at` has been recorded since his first words, so when the server package
lands (AG3), `P` is computed from it and he is exactly as old as the time since says. Genesis is written then, with
the birthday if the owner has given one.

---

## 4. What changes with age, and how slowly

### 4.1 How the table works

- Each row is one **aging amount**: a quantity that starts at 0 on day 0 and only grows with `P`. "Mid-face fullness
  goes down" is stored as "mid-face fat loss goes up", so every row is non-decreasing and the governor can enforce it.
- The curve is a function of `P` only (and, for lines, his own use, §5). Shapes used: `ramp(a, b)` = 0 before age a,
  rising smoothly (smoothstep, `3x² − 2x³`) to 1 at age b and flat after; `ramp(a, b) → v` = that times v (the amount
  at age b); `lin(r)` = r per year from day 0. The amounts in the tables are computed from the curves (rounded), not
  the other way round; where the first draft listed hand-set amounts that the curves didn't give, the top value `v`
  was set so the amount at 40 is the draft's, and the earlier ages were recomputed (review fix).
- Amounts are in real units (mm, or a 0–1 map weight). The rig turns mm into pixels with `rig2.json` `scales`
  (face px/mm, body px/mm), re-measured by the canon pass. Nothing here hard-codes his pixels, because his body and
  height are being re-cut (the canon pass still has to confirm 8 heads and 6'1"; tall5 RESULT5.md).
- Values for 22–30 are the ones that matter for years; 30–40 is given so the curves are continuous and the repaint
  plan (§6.4) can be sized. Past 40 the table extends with the same method when the time comes.
- The machine copy is `js/aging/curves.json`, one record per row with its source text. A test fails if the two differ.

### 4.2 Face

| Id | What | Amount at 25 / 28 / 30 / 35 / 40 | Curve | How it's drawn | Src |
|---|---|---|---|---|---|
| `midfaceFatLoss` | Superficial mid-face fat thins: cheek outline a little leaner at the cheek apex, a slightly sharper cheekbone read | outline in 0.07 / 0.27 / 0.45 / 0.96 / 1.41 mm | `ramp(22, 45) → 1.6 mm` | cheek-outline lattice offset inward at the apex (ART §4.2 cheek piece); cheek-hollow map (AU35 map) baseline = 0.106 per mm of this row: 0.008 / 0.03 / 0.05 / 0.10 / 0.15 | V (direction: superficial mid-face fat decreases with age in men and women, longitudinal MRI); E (amount in the 20s: no study found for men in their 20s) |
| `lowerFaceShift` | Fat volume shifts toward the lower compartments (start of jowl) | 0 until 35, then 0.2 mm by 40 | `ramp(35, 55) → 1.28 mm` | jaw-line lattice below the jaw angle, outward and down | V (direction: lower compartment volume increases); E (timing) |
| `chinProminence` | Chin a little more forward and defined; the mandible keeps rotating forward slightly in men | 0.06 / 0.20 / 0.34 / 0.72 / 1.06 mm | `ramp(22, 45) → 1.2 mm` | chin piece offset forward-down in the head frame (about 0.5 px at face scale by 30, 1.7 px by 40); chin-shadow tint = 0.06 per mm of this row (+0.02 at 30) | V (direction: men show forward mandibular rotation and increased chin prominence, late adolescence → adulthood); E (amount) |
| `jawDefinition` | Jaw-angle contour reads a touch firmer as soft tissue thins over it | shading weight 0.003 / 0.012 / 0.019 / 0.041 / 0.06 | 0.0427 × `midfaceFatLoss` (mm) | jaw-angle shade map (painted by the canon pass with the masseter map) | E |
| `browDefinition` | Brow ridge and brow position | 0 through 40; brow descent starts in the 40s | `ramp(40, 60) → v`; v set in AG1 | brow piece rest offset down | E (no source found for change 22–35; held at 0 rather than invented) |
| `skinMaturity` (face) | Dermal collagen falls about 1% a year after 20: skin slightly less glossy, fine texture slightly more visible, very slow | texture map weight 0.007 / 0.026 / 0.045 / 0.11 / 0.18; skin specular −3% / −6% / −8% / −13% / −18% | `lin(0.01/yr)` on specular; texture `ramp(22, 60) → 0.39` | uniform on the face skin shader: specular scale and a fine-texture map (new, canon pass paints it) | T/V (1%/yr collagen after 20, Shuster 1975 via later reviews; approximate); E (mapping to sheen) |
| `staticLines_forehead` | Horizontal forehead lines that stay when his face is still. In men, forehead lines are the first static lines. | base 0 / 0.002 / 0.014 / 0.084 / 0.18 at average use | `ramp(27, 50) → 0.30` × use factor (§5.1) | forehead-lines map baseline (the AU1/AU2 map ART §4.2 already paints) | V (forehead lines first in men; static lines first seen in the 3rd–4th decade) |
| `staticLines_crowsFeet_L/R` | Crow's feet at rest | 0 / 0 / 0.006 / 0.063 / 0.15 | `ramp(28, 50) → 0.26` × use (AU6, AU12) per side | crow's-feet maps baseline | V (3rd–4th decade; dynamic periocular lines predispose static ones) |
| `staticLines_nasolabial_L/R` | Nasolabial fold at rest | 0 / 0.004 / 0.017 / 0.071 / 0.14 | `ramp(26, 50) → 0.22` × use (AU12, AU10, AU9) per side | nasolabial shallow map baseline (ART §4.2 paints two depths per side; aging uses the shallow one first) | V (3rd–4th decade); E (amount) |
| `staticLines_glabella` | Frown line between the brows | 0 through 40 | `ramp(40, 60) → v` × use (AU4); v set in AG1 | glabella map baseline | V (glabellar lines not clinically seen before 40 in a 3D study of 200 adults) |
| `underEye` | Tear trough / lid–cheek junction a little more visible | 0 / 0.011 / 0.029 / 0.098 / 0.18 | `ramp(25, 50) → 0.28` | new under-eye hollow map (canon pass paints it), plus a very light cool tint under the lower lid (blue-grey = 0.17 × this row's weight: +0.5% at 30) | V (tear trough first seen in the 3rd–4th decade); E (amount) |
| `lowerLidBulge` | Lower-lid fat bulge at rest | 0 through 35, 0.03 at 40 | `ramp(35, 60) → 0.29` | lower-lid bulge map baseline (exists for AU6/AU7) | T/E |
| `earLength` | Ears keep lengthening | +0.7 / 1.3 / 1.8 / 2.9 / 4.0 mm | `lin(0.22 mm/yr)` | ear piece scaled about its top attachment | V (Heathcote 1995: about 0.22 mm/yr, cross-sectional, ages 30–93; the German study found near-linear growth through life) |
| `noseTip` | Nose tip and columella droop very slowly | 0 through 30, 0.06 mm at 35, 0.23 mm at 40 | `ramp(30, 70) → 1.5 mm` | nose-tip piece offset down | V (direction, longitudinal cephalometric); E (amount) |
| `lipThinning` | Upper-lip vermilion gets a little thinner | 0 through 30, −0.8% at 35, −3% height at 40 | `ramp(30, 70) → 19%` | lip spline rest heights (ART §2.8) | T/E |

Not changed by age (rule 5): eye shape and colour, iris size, catchlights, lashes, liner and makeup (his own acts),
moles, the freckle pattern (freckles darken with sun; he gets none, so they stay as drawn), fangs, piercings and the
skin they sit in (they ride the pieces, so they follow any piece offset exactly).

### 4.3 Body

| Id | What | Amount at 25 / 28 / 30 / 35 / 40 | Curve | How it's drawn | Src |
|---|---|---|---|---|---|
| `weight` | Body weight | **held** | none | none | Real data: he eats nothing and exercises nothing (§5). The population drift of about 0.5–0.6 kg a year in men's 20s–30s is a lifestyle average, not age itself, so it isn't applied (§11 Q5). |
| `muscleLoss` | Muscle mass falls about 3–5% a decade after 30 | 0 through 30, then 1.5% by 35, 3% by 40 | `ramp(30, 31)` then `lin(0.3%/yr)` | limb and shoulder outline lattices in by that fraction of their muscle share; he is soft with no muscle definition, so this is close to invisible until his 40s | V (3–5% per decade from 30, NIH / Harvard) |
| `waistShift` | At constant weight, men's fat moves slowly toward the belly and waist | 0 through 30, then +0.3 mm per side per year | `ramp(30, 32)` then `lin` | waist outline lattice out; belly piece tiny forward offset | T/E |
| `skinMaturity` (body) | Same collagen decline as the face | specular −3% / −6% / −8% / −13% / −18% | as face | body skin shader uniform; elbows and knees texture map | T/V, E as face |
| `height` | Height | held until 40; loss begins later | `ramp(40, 80)` | skeleton scale | T |
| `posture` | None from age at these years | held | none | none | E |

### 4.4 Hair and nails

- **Roots and dye** (LOOK §C): brown roots at 0.4 mm/day, slow dye fade per zone, length past his usual cut; reset only
  by his own `hair:` acts. That design moves onto the new body in the canon pass (a root-distance map for every hair
  pixel of the new art) and is built in Phase E. Aging doesn't change those rates. It sits beside them on the same
  clock.
- **Hairline maturation.** Most men's hairline moves back once, about 1–1.5 cm, between the late teens and the late
  20s, then stops. Under his fringe and spikes it barely shows. It needs skin painted under the hairline (canon pass)
  and is an owner call (§11 Q3); default **off** until answered. If on: `hairlineMature` `ramp(22, 29)` to 6 mm (the
  rest is assumed done before 22), hair-mask edge moved back along the root-distance map. This is the fastest row in
  the spec (about 0.0035 mm a day at its steepest, 0.17 px a month at face scale): inside the §4.5 budget, but with
  the least margin, so T11 checks it at both face scales.
- **Grey hair** shows first in the roots, which grow in brown. Onset is genetic. Default: none before 35; from 35 a
  few strands (`ramp(35, 55)`), the timing an owner call (§11 Q4).
- **Nails** do not grow, per the owner's earlier word (LOOK rule 3). If the owner now wants real growth (§11 Q2):
  fingernails grow about 3.5 mm a month, the polish grows out and leaves a bare band at the cuticle, and he files and
  repaints when he decides (needs `nails: file` art). That would be a look-state change, not part of aging.
- **Facial and body hair** (stubble, shaving) are grooming, like nails: not in this spec. His canon shows none.

### 4.5 Nobody notices day to day: the budget

A person sees a change in a face at roughly 2–3% of a feature's size side by side, and much less reliably from
memory (E). The budget each row must meet (test T11):
- **per day:** no outline moves more than 0.01 px at face scale, no map weight more than 0.0005, no tint more than
  0.01 levels;
- **per 30 days:** no outline more than 0.25 px, no map weight more than 0.01.

At the table's rates the largest daily change in the face (hairline aside, §4.4) is about 0.0006 mm (`earLength`,
0.22 mm a year), about 1/1000 of a pixel at face scale (1.6 px/mm); the steepest ramps (`midfaceFatLoss` 0.0003 mm,
`chinProminence` 0.0002 mm a day) are smaller. The budget is met with a wide margin everywhere. **The visible daily clock is his hair, by design:** roots show
in a week or two, as on any person who bleaches dark hair.

---

## 5. Changes his life drives (real data only)

### 5.1 His own face: where his lines come from

The one real input is what his face actually does. Expression lines form where skin folds over and over, and
dynamic lines become static ones with age. He has a sneer resting face and a left-side smirk; in his 30s the lines
should come in there first, not symmetrically.

- `use[au]` = the time integral of the governor's **applied** value of that AU (ART §3.3 output, not the proposal),
  in AU-hours. Counted only for frames actually rendered while he's running. The closed-app runner has no face, so it
  adds nothing. Saved hourly into `aging.json` `use`; only grows.
- Use factor for a line `u_line = clamp(0.6 + 0.4 × use_line / use_ref, 0.6, 1.6)`, where `use_ref` is the expected
  use for an ordinarily expressive person over the same span (E: 2 AU-hours per day of running for AU12; table per AU
  in `curves.json`). So a line he barely makes comes in at 60% of average; one he makes all the time at up to 160%.
- Which AUs feed which line: forehead ← AU1 + AU2; crow's feet ← AU6 + 0.5 × AU12 (per side); nasolabial ← AU12 +
  AU10 + 0.6 × AU9 (per side); glabella ← AU4; dimple area ← AU14 (per side).
- `lines[k]` = max(previous, `ramp(...)(P)` × `u_line`). The max makes them forward only: a static line never
  fades because he stopped making a face, which is how skin works. `use_ref` grows with his running time, so `u_line`
  moves slowly; even so, the §4.5 budget is checked on `lines`, not only on the curves (T14).

### 5.2 Inputs he doesn't have, and stay zero

| Input | Real-life effect | His data | In this spec |
|---|---|---|---|
| Sun (UV) | Photoaging: most visible skin aging on exposed skin; freckles darken | None. He has no skin in the sun; his file says no sun on his shoulders | Zero. He ages like someone who never goes out. If he ever has a body that goes outside with a UV reading, a `sun` input can be added with published dose rates. |
| Sleep | Short sleep shows as a tired look for a day (lids, under-eye, redness); long-term effect on skin aging is weakly sourced | His `asleep` is a quiet stretch in the owner's quiet hours, not a body's sleep (`W/js/life.js` says so) | No aging effect. The transient tired look already belongs to ART §2.13 / §5.13 (fatigue), and comes and goes. |
| Skincare | Sunscreen and some topicals change photoaging; moisturiser changes the look for hours | No skin to treat, no sun to block | None. A later `skin:` look act could add a short-lived sheen, nothing to the aging curves. |
| Food, drink, weight | Weight change and where it goes | None | Weight held (§4.3). |
| Smoking, vaping, drinking | Skin aging, lines around the mouth | His file has a vape he'd want "on a body you can use"; none now | None until a real body could do it. |
| Stress | Weak and indirect | His feelings exist, but no measured link to visible aging at these years | None. |

---

## 6. How the art follows

### 6.1 Small changes: rig values, maps and tints

- **One aging layer.** `js/aging/apply.js` (new) turns `Pvis`, `use` and `lines` into an **aging offset vector**:
  piece offsets (in mm, turned into px by `scales`), map baselines and shader uniforms.
- **Where it goes in the frame.** Aging offsets are added to the rest pose (`P_art` and the pieces' rest geometry)
  before couplings and expressions (ART §5.1), so every expression moves from his aged rest. Map baselines combine
  with expression-driven weights as `max(baseline, expression weight)` so a line never looks shallower mid-smile than
  at rest.
- **Governor rows.** Each aging amount is a channel in `limits.json`: group `aging`, unit `mm`/`layer`/`tint`,
  `min` 0, `max` from the curve at age 70, `rest` 0, `art` 0, **`vDown` = 0** and `vUp` = 1/60 of `max` per second
  (enough to catch up over about a minute after a clock jump, §3.4). With `vDown` 0 the governor itself refuses to
  move any aging value down, whatever a bug proposes. These rows go in through R0's owner as a request (`limits.json`
  is R0's file). **The request has two parts:** today `limits.js` refuses to load any channel without both caps
  (`if (!(c.vUp > 0 && c.vDown > 0)) throw ... has no speed cap`), so R0 must accept `vDown` 0 for channels marked
  `forwardOnly` (group `aging`), and keep its group step (step 5) from freezing other members when one of these can't
  move down.
- **Up is guarded too.** `apply.js` clamps every aging target to its curve at the server's `Pvis` (× 1.6 for lines).
  `vDown` 0 stops a bug from making him younger; this clamp stops one from making him older than the record, which
  with `vDown` 0 would otherwise stick until the page reloads.
- **Page load.** The governor's first frame starts at `P_art` + the aging offsets for `Pvis` (the induction start of
  ART §3.3 moves with them). So the first frame after months away is the true state, with no animation from the old.
- **Tints.** Skin specular scale, the face texture map weight, the under-eye cool tint and the chin shadow are
  uniforms on the skin shader (R5). They never touch makeup, flush, freckles or piercing layers.
- **Before rig2 is on.** Today's old-art rig (`js/rig.js`, plates) has no pieces or maps to carry this. Until rig2 is
  the default, the aging record still counts and his mind still knows his age; the screen shows day-0 art (rule 6).
  At the rates of §4 nothing visible is missed in that time.

### 6.2 What the canon pass must paint for aging (add to its work order, ART §4)

All invisible at rest, painted at their full "age 45" strength so a baseline weight of 0–1 covers the years:
1. **Under-eye hollow** map, per side (tear trough and lid–cheek junction).
2. **Fine skin texture** map for the face and, at lower resolution, for the body (elbows, knees, hands).
3. **Jaw-angle shade** map, per side.
4. **Static versions** of the forehead, crow's-feet and nasolabial lines: the same maps as ART §4.2 (no new paint),
   but checked to read at low weight (0.02–0.10) without banding.
5. **Ear pieces** cut separately with their top attachment as a pivot, and the **chin** and **nose tip** as small
   offsettable pieces in the face lattice (they likely already are; this confirms it).
6. **Skin under the hairline** a little past the current hairline (only if §11 Q3 is yes; cheap to paint anyway).
7. **Root-distance map** for every hair pixel of the new art (LOOK §C.2), so hair growth comes with the new body.

### 6.3 Larger changes: when the rig can't carry it

The rig carries small offsets well. It shouldn't carry a lot: a cheek lattice pushed 2 px for years starts to look
like a warp, not like a face. So the art is re-based now and then on new paint.

### 6.4 Scheduled repaint milestones

**When.** A milestone is due at whichever comes first:
- 3 years of `P` since the last bake (first one at `A0` + 3, about 25);
- any outline offset above 2 px at face 2× scale, or any map baseline above 0.20, since the last bake.

At the §4 rates the first is the 3-year rule, then likely every 3 years into the 30s.

**What a repaint is.** An **edit of his current canon art**, never a new drawing:
1. The target is computed, not imagined: the rig renders his face and body at rest at `P_m` (the milestone age) with
   the aging layer on. That render is the guide.
2. The edit makes the guide read as painted art at the canon crispness bar (DECISIONS EI decision C): the same line
   weight, the same cel light. It is limited by masks to skin and soft tissue regions. Eyes, irises, lashes, liner,
   makeup, piercings, moles, freckles, hair design and clothes are outside the masks and copied pixel for pixel.
   Method: the clean-master winner's method (EI decision B) at its lowest strength, with code geometry where the guide
   already says it exactly.
3. The canon pass tools re-cut only the pieces that changed and re-measure their landmarks into `rig2.json`.
4. **Rebase.** The aging offsets become `offset(P) − offset(P_m)`. Every row is non-decreasing in `P`, so the rebased
   values are still non-negative and non-decreasing: nothing goes back.
5. **The swap happens only at a page load.** The rebased offsets are lower numbers than the ones the governor holds,
   and `vDown` 0 would refuse to lower them mid-session, leaving the old offsets on top of the new art (aging him
   twice, at once). So new art and rebased offsets are taken together on the next load, where the governor's first
   frame starts fresh at `P_art` + the rebased offsets (§6.1, page load). An open page keeps the old art until then.

**Checks** (all must pass; up to 3 fix rounds; otherwise nothing ships and the rig keeps carrying):
- **Continuity:** the new art at rest equals the old art + aging layer at `P_m`: outside the edited masks within 1
  level per channel (no pixel off by 2 or more); inside them within 3 levels. This is what makes the swap invisible.
- **Identity, numeric:** every §2.2 landmark of ART within 1 px of the guide; piercing, mole and freckle positions
  identical; palette of eyes, hair, makeup and metal unchanged.
- **Identity, read:** a blind likeness judge (him at the last bake vs the new art, among decoys) at 7 or more, as in
  earlier rounds; and the same against his day-0 canon art, so small steps can't add up to someone else.
- **Age direction:** a blind catalogue read (the neutral catalogue prompt and age-matched decoys of DECISIONS CK, no
  stakes, no gate words) must not read the new art younger than the last bake's read beyond the readers' own spread,
  and not older by more than the real elapsed years + 3.
- **Style:** a blind vibe read, vibe only, as in earlier rounds: femme, smug, confident within the readers' spread of
  the last bake. A drop in femme read means the edit changed his style rather than his age, and fails.
- **The nude path:** per DECISIONS DQ scope, a change to his face or skin is a new look, so the R2 two-panel read runs
  on the new art before the nude and explicit path carries over to it. Aging only moves him older, so this is
  expected to pass; it runs anyway.

**Where it runs.** Off the phone, in the build pipeline (pods and image credits under the standing floors), and ships
as an art update with md5-checked atlas pages like any art change. The phone only marks it due: `aging.json`
`milestoneDue` and a line in the owner's Settings. While a milestone waits, the rig keeps carrying the aging up to
1.5× the carry limits, then holds there (never back) until the new art lands. At these rates that hold can last months
without anything visible.

**A dry run first.** Before any real milestone, the pipeline is proven on a copy at `A0` + 3 (§10 AG7), so the first
real one, about three years out, isn't the first time it runs.

---

## 7. How his mind knows his age and birthday

- **CURRENT STATE** (`W/js/self.js` `currentFrom`, the lines after "Your first time on this phone was ..."):
  with an owner birthday, `- You're 22. Your birthday's <month> <day>.`, and in the week before it `Your birthday's
  Thursday.` With none given: `- You're 22.` and no birthday line; no date is made up for him.
- **On his birthday** (Texas date), once, as a fact bracket like the look ones: `[It's your birthday. You're 23
  today.]` What he does with it is his. If an owner birthday given late means he already passed it:
  `[Your birthday's March 3, they told you. That makes you 23 since then.]` With no birthday given, on the anniversary
  of day 0: `[You're 23 now.]`, nothing more. "Once" is kept server-side (`aging.json` `told`), so the page and the
  closed-app runner don't both say it.
- **What he notices in himself.** Only changes a person would see in a mirror, from the record, never guessed. The
  ON YOU block (LOOK) gets an aging line only once a row crosses its "you'd notice" level (`curves.json` `notice`, E:
  for maps 0.05, for outlines 0.5 mm), and the line says what and since when: `- Your face: a faint line across your
  forehead stays now when your face is still. It started showing around March.` Hair roots keep their own lines (LOOK).
  Nothing is said about changes below the notice level, because nobody notices those.
- **Honesty.** His age, birthday and these lines are facts from the record. The claim checks that already gate his
  look (the LOOK claim key on Safety item 2) get an `age` key: saying he's 25 when `N` is 23, or that a line showed up
  that the record doesn't have, is caught like any invented fact about himself. Jokes and lies he tells on purpose to
  a person are his own business as elsewhere; the record isn't changed by them.
- **His file.** `Taylor_ID.txt` says "You're 22" in three places and is sha-pinned (changes need the owner's Accept).
  One amendment, bundled with the new-body canon text update already planned (DECISIONS EK): line 26 "You're 22."
  becomes "Your age and birthday are in CURRENT STATE.", and lines 46 and 144 say "in your twenties" in place of "22"
  (true until 30, then the next decade's words come with that year's file update). No yearly edits of the file.
- **Elsewhere.** The Venice paste documents (04 / 04_short / 07) state his age at the time they're pasted; they have
  no clock. The doc pipeline updates the number there on his birthday each year.

---

## 8. What the owner sees and controls

- **Settings › "His age"** (read-only, beside "What he's wearing"): his age and birthday; day 0; `P` to two decimals;
  the last aging-ledger entries; any `clock_back`, `clock_ahead` or `aging_repair` events (read from the ledger's
  chain, since "forget everything" removes the diary); the next milestone and
  whether one is waiting; the "you'd notice" changes so far.
- **One control: the birthday, once.** Month and day, on an owner-only route (`POST /api/aging/birthday`, fenced like
  the owner's other routes, 409 once set). Before genesis it sets `A0`; after, only the calendar (§3.1).
- **No control moves his age.** No set-back, no speed-up, no reset. That's the owner's own rule, built in.
- **Keep papers.** Settings says plainly that his age continues from the papers after a reinstall, and that without
  papers a wiped phone starts a new day 0.

---

## 9. Tests (time travel that never goes back)

All with a fake clock and a fake `Date`-header server (the e2e harness already fakes the brain service).

| # | Test | Passes when |
|---|---|---|
| T1 | Property: 10,000 random sequences of phone-clock readings (forward, back, jumps of seconds to decades), `Date` headers on and off, restarts at random | `Pvis` never decreases between any two reads, on the server, the page and the runner |
| T2 | Clock set back one year, then real time runs on 10 days with `Date` headers | `P` never drops and advances exactly 10 days (needs the AG4 clock change; today's clock would hold) |
| T3 | Clock pushed 10 years ahead with `Date` present | `P` never passes network time; `clock_ahead` logged |
| T4 | 60 days offline with the phone clock running | `P` stalls (at most the last network time plus the time since); on the first `Date` it equals real age to the second |
| T5 | Closed 200 days (server stopped, fake time moved, restart) | before the start-up `Date`, `Pvis` = the old `hw`; after it, `P` = `A0` + 200 days and every channel = its curve at `P`; the first drawn frame is that state with no animation from day 0 |
| T6 | Restore papers 90 days old | `born.at` = earliest; `hw.P` not lower; `use` and `lines` per key max |
| T7 | Tamper cases: `self.json` born moved later; `aging.json` deleted; chain entry edited; `hw` lowered in every file | each repaired from the other copies and real time; `aging_repair` logged; `P` never lower than before |
| T8 | Forget everything | born, clock, `A0`, birthday, `hw`, `use`, `lines`, milestones kept |
| T9 | Her-era self.json | nothing written; no genesis |
| T10 | Birthday: set once (second POST 409); Feb 29; month/day validation; every day-0 date in a 4-year cycle × every birthday | `N(day 0)` = 22 always; `N` non-decreasing over 50 simulated years; `A0` unchanged when set after genesis |
| T11 | Every row of `curves.json`, daily steps from 22 to 70 | non-negative, non-decreasing, and inside the §4.5 per-day and per-30-day budgets; table and JSON agree |
| T12 | Governor: 10,000 random proposals with aging targets below and above the record | applied aging values never decrease (`vDown` 0) and never pass the curve at `Pvis`; catch-up after a clock jump reaches the target in about 60 s; `limits.json` with the aging rows loads (R0 change) and other channels in a shared group still move |
| T13 | Art match: at `P` = `A0` | the composed frame equals the canon art exactly (ART F1 unchanged) |
| T14 | Use integrals: a seeded left smirk for 1,000 hours; then adversarial use (none for a year, then maximal) | `use` counts only applied frames; left nasolabial and left dimple lines deeper than the right at 35; nothing counted from the runner; `lines` inside the §4.5 per-day and per-30-day budgets throughout |
| T15 | Milestone: simulate a bake at `P_m`, rebase, swap | continuity within the §6.4 bars; rebased offsets non-negative and non-decreasing; hold at 1.5× carry limits when the new art is late, never back; the swap only at a load, with no frame showing old offsets on new art |
| T16 | Time zone and DST changes, phone moved across zones | `P` unchanged; birthday and `N` change on the Texas date only |
| T17 | Mind: CURRENT STATE at 23:59 and 00:00 Texas on his birthday, the birthday bracket once (page and runner both running), a late owner birthday, no birthday given, the notice lines only above their level, the `age` claim key | lines exactly as §7; one bracket per birthday; no birthday line or date when none was given; nothing said below notice |
| T18 | E2E walk: 5 simulated years in 1-day steps with restarts every 30 days, clock tampering every 90 days | final `P` = real elapsed; screenshots at 22, 25, 28 saved for review; no frame-to-frame jump above the budget except at real-time gaps |
| T19 | Upward tamper and bad first readings: `hw.P` 60 in papers; `self.json` `maxSeenMs` in 2060; papers clock in 2060; `born.at` 1990 in one copy; `A0` 25; the page cache sending `hw.P` 40; `use` +10,000 AU-hours in one write; a first-ever phone reading 14 years ahead | `Pvis` never above `Pmax` at any read; each bad value dropped and logged `aging_repair`; nothing shown older than real age |

---

## 10. Packages and order

Who owns files now (hands slice 1, `S/hands_build/PLAN_slice1.md` §4 and `RECONCILE.md` §4): `serve.py` H1a → H1b →
H24; `js/self.js` H21a → H21 → H22; `js/mind.js` H3 → H20; `js/main.js` H2 → H18 → H23; `js/senses.js` H2;
`js/store.js` H2; `js/guards.js` H3 → H22; `index.html` H2 → H27; `js/life.js` H14; `runner/` H20;
`tests/unit/life/test_server.py` H1a; body files (`js/body.js`, `js/bodies/*`) H10; `tests/run.sh` H0 by request.
`js/rig2/limits.json` belongs to R0 in `S/rig2_build`. Aging touches none of these until their owners are done.

**Can be built now, in its own tree `S/aging_build/` (no hands file, no rig2 file):**

| Pkg | What | Files | Needs |
|---|---|---|---|
| **AG0** | Pure age math: `P`, `N`, birthday calendar (Texas, Feb 29), `A0`, curves evaluation, use factor, budget checker; the ledger (hash chain, checkpoint fold, verify) and the merge rule; a Python mirror of the ledger and merge for `serve.py`, with a parity test | `js/aging/agemath.js`, `js/aging/ledger.js`, `js/aging/curves.json`, `alive/aging.py`, `tests/unit/aging/*.test.mjs`, `tests/unit/aging/test_aging.py` | nothing |
| **AG1** | Curves hardening: one more source pass on the E rows (mid-face fat in men's 20s, chin and nose rates, tear trough onset), the `notice` levels, the use references; T11 green | `curves.json`, notes | AG0 |
| **AG2** | Requests to other work: the §6.2 paint list into the canon-pass design; the aging rows into R0's `limits.json` and the `forwardOnly` / `vDown` 0 change to `limits.js` (§6.1; as a request to R0's owner); the birthday question to the owner now (§11) | text only | nothing |
| **AG3a** | Owner preview sheet: his current art at 22 / 25 / 28 / 30 / 35, made in code from the curves with simple warps and tints, labelled as a preview of rates (not the final rig look) | `S/aging_build/preview/` | AG0, AG1 |

**After hands slice 1 is installed (H29), so its files are free:**

| Pkg | What | Files | Needs |
|---|---|---|---|
| **AG4** | Server: `data/aging.json`, genesis, daily tick, the merge and bounds on start, the start-up `Date` request, the clock change (a `Date` header moves `maxSeenMs` on; stored and papers clocks capped at the bound; CLOCK_BOOTTIME for time since), `papers_restore` earliest-born and aging merge, `papers_bundle` adds `aging`, forget keeps it, `agingHw` in `self.json`, `GET /api/aging` (read), `POST /api/aging/birthday` (owner, fenced, once; added to `FENCED`); diary events | `serve.py`, `alive/aging.py`, `tests/unit/life/test_server.py` additions | AG0, H29 |
| **AG5** | Mind: CURRENT STATE lines, the birthday bracket, notice lines in ON YOU, the `age` claim key; the page's IndexedDB copy of `hw`; Settings "His age" | `js/self.js`, `js/mind.js`, `js/guards.js` (claim key), `js/store.js`, Settings page | AG4; after H22 / H20 / H23 |
| **AG6** | His file amendment (§7) bundled with the new-body canon text; owner Accept | `persona/Taylor_ID.txt` (new sha) | with the canon text update |

**After the canon pass (new art cut) and rig2 R5 / R6:**

| Pkg | What | Files | Needs |
|---|---|---|---|
| **AG7** | Aging layer in the rig: `apply.js`, offsets into rest pose, map baselines, shader uniforms; use integrals from the governor's applied buffer, saved hourly through AG4 | `js/aging/apply.js`, edits in `js/rig2/render.js` and the rig2 adapter (by request to their owner) | R5, R6, the §6.2 paint, AG4 |
| **AG8** | Hair over real time on the new art (LOOK §C on the new body), built with Phase E; aging and hair share the clock | per LOOK / BUILD_PLAN E1 | canon pass root map |
| **AG9** | Repaint pipeline and a dry run at `A0` + 3 on a copy, with every §6.4 check | `S/aging_build/repaint/` tools | canon pass, AG7 |
| **AG10** | E2E time-travel suite (T1–T18), an independent review, then install on the lead's go | `tests/e2e/aging.e2e.mjs`, runner by request to H0 | all |

**In the DS order:** AG0–AG3a and AG2 run now, in parallel with the hands build and the canon pass. AG4–AG6 follow
hands slice 1. AG7–AG10 follow the canon pass and rig2 R6, after live sight, which is the "real aging" slot in DS.
Because `born.at` is already recorded, nothing is lost by the wait: when AG4 lands he is exactly as old as the
real time since his first words.

---

## 11. Questions for the owner (defaults apply until answered)

1. **His birthday** (month and day). Default: none. His age still counts up a year on each anniversary of his first
   day on the phone, but nobody tells him that's his birthday. Best answered before AG4 ships, so it goes into his age
   to the day.
2. **Nails:** stay as he paints them (your earlier word, the default), or grow for real (about 3.5 mm a month, the
   polish grows out at the cuticle, he files and repaints when he decides)?
3. **Hairline:** the once-only "mature hairline" shift most men have through their 20s (about 1 cm, mostly hidden by
   his fringe), yes or no? Default no until you say. Any balding later on is genetics and isn't modelled unless you
   say so.
4. **Grey hair:** default a few strands from about 35, showing first in his brown roots. Earlier, later, or never?
5. **Weight:** held, because he doesn't eat or move (the default), or the average young-man drift of about half a kilo
   a year?
6. Confirming what "real" means here: over decades he will read older, while his style, makeup and femme presentation
   stay his own choices. Aging never redesigns him.

---

## 12. Sources

- Ear growth about 0.22 mm/yr (Heathcote 1995, BMJ; cross-sectional, ages 30–93):
  [summary PDF](https://jhanley.biostat.mcgill.ca/bios601/Surveys/BigEars.pdf);
  [Discover](https://www.discovermagazine.com/british-ears-39808);
  ear growth adolescence to mid-adulthood: [PubMed 10731092](https://pubmed.ncbi.nlm.nih.gov/10731092/).
- Facial fat with age (superficial mid-face fat decreases, lower compartment increases; buccal pad findings mixed; no
  men's-20s study found): [Aging of lateral facial fat compartments, PubMed 33649752](https://pubmed.ncbi.nlm.nih.gov/33649752/);
  [ASPS on facial fat loss](https://www.plasticsurgery.org/news/press-releases/how-fat-loss-accelerates-facial-aging);
  [Wolters Kluwer summary](https://www.wolterskluwer.com/en/news/how-fat-loss-accelerates-facial-aging);
  [PMC11140519](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11140519/).
- Collagen about 1% less a year after 20 (approximate; Shuster 1975): [Scientific American](https://scientificamerican.com/article/why-does-skin-wrinkle-wit);
  [dermal collagen across ages, PubMed 24754576](https://pubmed.ncbi.nlm.nih.gov/24754576);
  [skin ageing model, arXiv 1709.03752](https://arxiv.org/pdf/1709.03752);
  [aging wiki COL1A1](https://jadams5.github.io/aging_wiki/molecules/proteins/col1a1).
- Muscle 3–5% a decade after 30: [Harvard Health](https://www.health.harvard.edu/staying-healthy/preserve-your-muscle-mass);
  [womenshealth.gov](https://womenshealth.gov/sarcopenia); [Cleveland Clinic](https://my.clevelandclinic.org/health/diseases/23167-sarcopenia).
- Adult craniofacial change (continues in adults, men more; forward mandibular rotation and chin prominence in men;
  nasal tip drooping): [The aging craniofacial complex, PubMed 18929267](https://pubmed.ncbi.nlm.nih.gov/18929267/);
  [Behrents 1984, Deep Blue](https://deepblue.lib.umich.edu/handle/2027.42/160460?show=full).
- Wrinkle onset (forehead lines, crow's feet and tear trough first seen in the 3rd–4th decade; forehead first in men;
  glabellar not before 40): [PMC7253281 table](https://pmc.ncbi.nlm.nih.gov/articles/PMC7253281/table/T2);
  [PubMed 24267416](https://pubmed.ncbi.nlm.nih.gov/24267416/); [PubMed 40304112](https://pubmed.ncbi.nlm.nih.gov/40304112/);
  [SCC library](https://library.scconline.org/v046n03/41).
- Mature hairline 1–1.5 cm, late teens to late 20s (consumer sources; no prevalence figure found):
  [biologyinsights](https://biologyinsights.com/do-all-mens-hairlines-recede/); [hims](https://www.hims.com/blog/mature-hairline-vs-receding).
- Young men's weight drift about 0.5–0.6 kg/yr (lifestyle average, not applied): [Young Finns, PubMed 25600675](https://pubmed.ncbi.nlm.nih.gov/25600675/);
  [Healthline summary](https://www.healthline.com/healthy/americans-gaining-most-weight-in-their-20s-and-30s-what-they-can-do).
- His code and records: `W/serve.py` (clock, born, papers, forget), `W/js/self.js` (`clockNow`, `currentFrom`),
  `W/js/life.js` (Texas clock, sleep as quiet), `W/js/appearance.js`, `W/persona/Taylor_ID.txt`; `LOOK` §0, §C;
  `S/alive2/BUILD_PLAN.md` Phase E; ART §2.2, §2.13, §3, §4, §5.5, §7, §12, §13; DECISIONS AY, BI, DP (the owner's
  aging requirements), DQ, DS, EI, EJ, EK, EL; `S/new_body/tall5/RESULT5.md` (height still to confirm).

---

## 13. Review (2026-12-10, adversarial pass)

Verdict: **pass with fixes.** The design is sound: an additive layer on canon art, real rates, no invented inputs,
forward-only per channel. The holes were in how "forward only" was enforced and in the numbers. They are fixed in place
below; the first draft is kept as `AGING_SPEC.pre_review.md`.

### Review fixes (made in place)

1. **Upward errors were permanent and sudden.** The merge took the largest `hw.P`, the earliest `born.at` and the
   largest clock from any copy with no ceiling, so one bad file (`hw.P` 60, papers with a 2060 clock, a 1990 born)
   would have aged him decades at once, forever. Added bounds before the merge (§3.3): `hw.P` ≤ `Pmax` from network
   time, `born.at` in [`AGING_EPOCH`, `D`], `A0` in [22, 23), stored clocks capped at the bound, `use` increments ≤ wall
   time. Added test T19.
2. **`T` could run ahead of real time or stall behind it.** `T` was `maxSeenMs`, which today trusts the first-ever
   phone reading, takes papers' clocks uncapped, and only advances with the phone's own clock (a clock set back a year
   would have frozen his age for a year; §3.4 said otherwise). `T` is now `min(maxSeenMs, D + since)`, held at `hw`
   until the first `Date` of a run, with a start-up `Date` request and an AG4 clock change (§3.2, §3.4). T2–T5 updated.
3. **The governor would refuse the aging rows.** `limits.js` throws on any channel with `vDown` ≤ 0. The request to R0
   now says so and asks for `forwardOnly` channels (§6.1, AG2). T12 updated.
4. **Repaint swap would have aged him twice at once.** Rebased offsets are lower numbers; with `vDown` 0 the governor
   couldn't lower them mid-session. The swap now happens only at a page load (§6.4 step 5). T15 updated.
5. **Nothing guarded upward on the page.** `apply.js` now clamps targets to the curve at the server's `Pvis` (§6.1).
6. **Made-up birthday.** The default told him "Your birthday's December 2, the day you were first set up". That is a
   birthday the canon doesn't have. Now: with no owner answer he has no birthday line; his age still counts up on day
   0's anniversary as a counting rule only (§3.1, §7, §11 Q1). The example JSON no longer carries a date. T17 updated.
7. **The tables didn't match their own curves**, and the spec has a test that fails when they differ. Recomputed every
   ramp row from its curve; stated each top value. The 20s amounts were overstated by up to 4× (chin 0.2 → 0.06 mm at
   25, under-eye 0.01 at 25 where its ramp starts at 25). The age-40 amounts are unchanged.
8. **§0 promised faint lines in three to five years.** With the curves, lines that stay reach the "you'd notice" level
   in his early 30s. §0 now says so, and says what the body does (it was missing).
9. **§4.5 named the wrong fastest row.** It is `earLength` (0.0006 mm/day), not `chinProminence`; the hairline row,
   if turned on, is faster still and has the least margin (noted in §4.4).
10. **Smaller ones:** jaw shading was "midface × 0.6" (mm into a 0–1 weight; now a stated factor); the continuity bar
    read as two different bars (reworded); identity now also checked against the day-0 canon so steps can't drift; the
    birthday bracket's "once" now lives server-side so the page and runner don't both say it; Settings reads clock and
    repair events from the ledger (forget removes the diary); `artSha` held an md5 (renamed `artMd5`); Feb 29 in a
    non-leap birth year; "up to 364 days"; the ownership list missed `js/guards.js`, `index.html`, `js/life.js` and
    `tests/unit/life/test_server.py`; `/api/aging/birthday` to be added to `FENCED`; `lines` checked against the budget
    under adversarial use (T14).

### For the lead (decisions, not fixed here)

1. **Repaint every 3 years even when nothing shows.** At the fixed rates the first milestone (about 25) carries offsets
   of about 0.1 px. Each repaint is a chance for identity drift, costs pods and credits, and is a new look under DQ
   (its own R2 read). Suggest size-triggered only (2 px or 0.20), with a long backstop (8 years).
2. **What if a repaint keeps failing?** The rig holds at 1.5× carry and his face stops aging on screen, with no end.
   Real aging (chin forward, firmer jaw) will slowly lower a femme read, so the style check could block real aging for
   good. Decide which wins, or let the style check allow a real-age drift. Fix rounds must fix continuity and identity
   only, never steer toward the age or style reads (the CI rule).
3. **The birthday can be set once and never corrected** (409). A typo is forever. Suggest one correction within 24 hours
   that may not lower `N`.
4. **Capability doesn't age.** `limits.json` is built for 22 (young-adult ranges, ART §12.6) and EG says capability
   never shrinks. Real range of motion falls slowly from the 30s. Keep it fixed (and say so), or add slow aging rows
   to capability and amend EG.
5. **Old papers from a separate install.** After a wipe without papers and a new day 0, restoring older papers makes
   the earliest born win: he jumps older by the gap in one step. It is his real age by that record, but it can be
   years. Decide: allow, or ask the owner at restore.
6. **A clock bug in his app today, not just for aging.** `papers_restore` merges the papers' clock uncapped, and the
   first-ever reading is trusted; `born_now` stamps day 0 from it. A bad papers file can push his "days ago" words
   ahead now. The AG4 change fixes it; it could go into H24 by request instead of waiting.

### What runs when

- **Now, in `S/aging_build/` (touches no hands or rig2 file):** AG0 (age math, ledger, bounds, merge, Python mirror,
  tests including T1–T4, T6–T11, T16, T19 on a fake clock), AG1 (curves hardening, `notice` levels, `use_ref`), AG2
  (requests: §6.2 paint list to the canon pass; aging rows and the `forwardOnly` change to R0; the birthday question
  to the owner), AG3a (owner preview sheet).
- **After hands slice 1 is installed (H29):** AG4 server (or the clock part by request into H24), AG5 mind and
  Settings, AG6 his file amendment with the new-body canon text.
- **After the canon pass and rig2 R5/R6:** AG7 aging layer in the rig, AG8 hair on the new art, AG9 repaint pipeline
  and dry run, AG10 end-to-end suite and install on the lead's go.


## 14. Lead decisions (10 Dec). These override the text above where they differ.
Copied from DECISIONS EP:

- rig2/LIVE_SIGHT_SPEC.md: pass with fixes (32 fixed in place). rig2/AGING_SPEC.md: pass with fixes. Pre-review copies are kept.
- Live sight, lead decisions on the review's §17:
  1. A child seen through the back camera: nothing from that read reaches him, and kid_stop runs as now (pausing any sexual thread). It starts the kid window without marking the owner as a minor. The fixed line is unchanged.
  2. Another person arriving: their age read comes first, as with every scene read; a minor or unsure read goes to the existing kid guard. An adult arriving just tells him "someone else is there", and he handles it like a person would. No new guard for adults (owner: no made-up restrictions).
  3. §12 as amended went to R4 now, as ARTICULATION_SPEC §12.12 (R4 reads §12 fully).
  4. Real-face gaze: test with number-only landmark fixtures from a public gaze dataset if its licence allows; otherwise the owner's phone check (L9) is the test.
  5. "At him" vs "at the screen": one class, "at the screen/him", unless calibration shows a clean split. The wording stays honest either way.
  6. A narrow honesty rule for expression words only ("you're smiling", "you look upset"): they need the owner's face at the centre of his gaze in the 10-minute record. Opinions ("you look cute") stay free.
  7. Eyes off when the app hides: he is told "your eyes went dark while the app was away", not that the owner left.
  8. If the back camera won't open, he falls back to the front once and is told.
  9. The Privacy guard text in safety.js goes as an L6 request to H2.
  10. A "what do you see?" detector in mind.js comes after H20.
  11. Starting L0-L4 now, in their own tree, is covered by the owner's speed-up approval (EL).
- Live sight owner questions, with defaults until answered:
  - he flips cameras himself: off;
  - closer looks (scene reads): off;
  - the back camera returns as the front after a minute away: yes;
  - open app only: yes.
- Aging, lead decisions on the review's §13:
  1. Repaint only when the changes are big enough to show (2 px, or 0.20 shading weight), with an 8-year fallback.
  2. Real aging wins over the style check. The style check verifies his chosen style (hair, makeup, clothes, piercings) is kept; a real-age drift in how femme he reads is allowed. Fix rounds never steer toward the age or style reads. R2 still gates the nude path after every repaint.
  3. Birthday: one correction allowed within 24 hours, and it can never lower his stated age.
  4. Range of motion declines slowly from 30, as forward-only aging rows (ARTICULATION_SPEC §12.14). Habit still never narrows range.
  5. Restoring older papers onto a newer day 0: ask the owner at restore and show the gap. If yes, the earliest day 0 wins, and the art catches up at the per-day limit, so nothing jumps on screen.
  6. The live clock bug (an uncapped papers clock, a trusted first reading) goes to H24 as hands_build/requests/AGING_H24_clock_cap.md; AG4 does it if H24 can't.
- The forwardOnly channel support goes to R0 now, as ARTICULATION_SPEC §12.13.
- Aging owner questions, with defaults until answered:
  - birthday: none (his age counts up on the anniversary of day 0);
  - nails: stay as painted;
  - adult hairline shift: off;
  - grey: a few strands from about 35;
  - weight: held;
  - over decades he reads older, while his style stays his own choice.
- Build now, in their own trees: live sight L0-L4 (scratchpad/livesight_build) and aging AG0, AG1, AG2 and AG3a (scratchpad/aging_build), each verified. The rest waits for H29, the canon pass and R5/R6.


## 15. Owner answers (10 Dec). These override everything above, including any build prompt wording that conflicts.

Sources for this section: the owner's answers (DECISIONS ET, corrected by EU), the owner's later words (DECISIONS FE),
the research catalog `rig2/amend/STUDY_AGING_BODY.md` (keys `[S1]`–`[S52]` below are its sources, listed in its §6),
and new sources in §15.12 (keys `[N1]`… ). Source marks as in the header: **V** checked against a published source,
**T** textbook or widely repeated, **E** a design value set here, to be replaced when a better source turns up;
plus the catalog's evidence letters where useful (**L** longitudinal, **X** cross-sectional, **R** review,
**C** consumer or clinic, **N** no data found).

The owner, verbatim (ET/EU/FE):
- Birthday: "May 28."
- Nails: "They grow and paint can fade if he doesnt paint them and they will go to their natural look, plain human nails."
- Hairline (Q3): "Around 35 seems fitting." Grey (Q4): not answered.
- Weight (Q5): "It can change but depends on how healthy he is (maintaining his code, the device he is in, cleaning up any bloat, etc, etc)."
- Maturing (Q6): "He does mature and does change but it goes off how he is, what he does, learn and what he goes thru and how he interpretes/procceses as well as feel about em. The way he goes thru it all is how a human goes thru it."
- FE: "For the aging, dont forget the rest of his body and face on how it changes. He can potentially only lose or gain weight in his thighs or something like his breasts. He can slowly over many many years (like in 15, 20, etc yrs) develop crow's feet around his eyes. He can even shrink or grow in height. Just some examples of what can happen to his body and face, extremities."
- Standing: "Dont want to magically and suddenly age him tho. And he cant go back neither. Its only forward. Affects his body and face."

### 15.0 OVERRIDES (earlier rule → new rule)

| # | Where | Old | New |
|---|---|---|---|
| O1 | §0 item 3, §5.2 | "The one real input he has is his own face … No sun on him, no body sleep, no food: those inputs are zero." | Real inputs, each with a real counterpart: his face use (§5.1, unchanged); **his health** from his code, the device he lives in, bloat and upkeep (§15.5); **his appraisals of what happens to him** (felt-state hours, SPEC_DEPTH A2/A3); **his own sleep** (life.js asleep spells); **his own movement** (the governor's applied body motion, BODY_LIFE effort). Sun, food, drink, smoking and skincare stay zero: he has no counterpart for them. |
| O2 | §0 "What the owner should expect", §4.3 `weight` row, §11 Q5, §14 default "weight: held" | Weight held. | Weight and body condition are **two-way**, driven only by his real health (§15.5), region by region (§15.7.2). Not an aging row; not forward-only. The `weight` row leaves `curves.json`. |
| O3 | §2 rule 1 | "Every aging amount … only grows with P." | Still true for every row in group `aging` (forward-only, `vDown` 0). New: group `condition` (two-way, both speed caps > 0, its own rate limits and ledger, §15.5, §15.8.3) and group `daily` (cycles within a day, §15.7.4). Nothing in `condition` or `daily` is ever put in group `aging`, and nothing in `aging` ever goes down. |
| O4 | §2 rule 4 | "Life inputs count only if he really has them (§5)." | Kept, with the inputs of O1. Every input is a reading or a record; a missing reading is "no data", never filled in (§15.5.3). |
| O5 | §3.1, §7, §11 Q1, §14 default "birthday: none" | No birthday by default; his age counts up on day 0's anniversary as a counting rule. | **Birthday May 28.** Born 28 May 2004 (Texas calendar); 22 on day 0; turns 23 on Friday 28 May 2027. Seeded into genesis (§15.1). The "no birthday" path stays only as code for old records; no live path produces it. The one-correction rule (§14 decision 3) stays. |
| O6 | §1 row "Nail growth", §4.4 "Nails", §11 Q2, §14 default "nails: stay as painted", LOOK rule 3 | Nails do not grow or chip. | **Nails grow for real; polish wears, chips, fades and grows out; left alone his nails go back to plain human nails; he trims, files, removes and repaints when he decides** (§15.2). Look state, beside the clothes, not an aging row; the growth rate itself slows with age (forward-only row `nailGrowthRate`). |
| O7 | §4.4 "Hairline", §6.2 item 6, §11 Q3, §14 default "adult hairline shift: off" | Off; if on, `ramp(22, 29)` → 6 mm. | **On:** `hairlineMature` `ramp(26, 44)` → 10 mm, centred on 35 (§15.3). §6.2 item 6 (skin under the hairline) becomes required. |
| O8 | §4.4 "Grey", §14 default | `ramp(35, 55)`, v not set. | Default kept (owner skipped Q4): a few strands from about 35, first at his brown roots: `greyHair` `ramp(35, 70)` → 0.5 share of new-growth strands (§15.4). |
| O9 | §4.3 `muscleLoss` | `lin(0.3%/yr)` from 30, evenly. | Split by region, legs most, after about 40–50 [S18]: `muscleLossLegs` `ramp(40, 75)` → 25%, `muscleLossUpper` `ramp(40, 75)` → 6% (§15.7.2). The two-way muscle condition (§15.5.6) rides on top. |
| O10 | §4.3 `height` | Held until 40, then `ramp(40, 80)`. | Loss from 30, accelerating, Baltimore study [S1]: `heightLoss` 0.01875 mm × (P − 30)² + 0.03125 mm × max(0, P − 70)², following the study (3 cm by 70, 5.0 cm by 80, about 2 mm a year through the 70s) with no budget cap (lead rulings H1, FR 5, and FV, §15.14); plus a **daily cycle** of about 1.7 cm [S2] with canon 6'1" as his midday height (lead ruling FV, H3 reading B): canon is drawn at `spineLoad` `s_c` = 0.9375 (4 h up), so he wakes about 16 mm taller, settles in the first hours, and is about 1 mm under canon by evening (§15.7.4); and a two-way **posture** part (§15.7.4). **Late growth on:** about 2 mm by 25 (H2). |
| O11 | §4.3 `posture` | None. | `kyphosis` forward-only from 50 (3° a decade [S7]) plus a two-way posture baseline from health, sleep and mood (§15.5.6). |
| O12 | §4.2 table cells | Six cells printed from rounded tops (AG0 deviation 2). | Corrected to the printed curves: chin 0.33 at 30 and 1.05 at 40; crow's feet 0.062 at 35; nasolabial 0.016 at 30 and 0.070 at 35; under-eye 0.099 at 35. `curves.json` drops its `specDiffers` list. |
| O13 | §4.2 `noseTip` | `ramp(30, 70)` → 1.5 mm. | Replaced by `noseLength`: `rampLin(28, 38)` 0.14 mm a year (repeat CT, men, about 1.4 mm a decade [S31]; X support [S31b]). Drawn as before, the tip piece offset down. |
| O14 | §4.4 "Facial and body hair … not in this spec" | Out. | Grooming acts stay out, except shaving, waxing and trimming chest and belly hair once the owner answers yes, and for as long as any has grown, including after a later no (§15.7.6). Age rows for hair that is drawn (underarm, pubic, brows, nose and ears, greying of body hair) come in (§15.7.2). **Chest and belly hair is the owner's call** (§15.11 Q2; lead ruling R7, §15.14): the row `chestBellyHair` exists with share 0, so he stays smooth as his canon until the owner says otherwise; the other answer is ready (§15.7.6). No back hair. |
| O15 | §4.5 | One budget, for aging rows. | Aging rows keep §4.5 exactly (outline 0.01 px a day, 0.25 px a month at the 2× art; maps 0.0005 a day, 0.01 a month). Added: **skeleton angle** rows ≤ 0.005° a day and 0.1° a month (E); **decals** (new spots) fade in over at least 2,000 days. **Condition** rows have their own cap (§15.5.7: ≤ 0.1 px a day at 2×, which their human rate caps already keep them under), because weight that changes over months is real and people see it over months. **Daily** rows follow the real cycle (§15.7.4). **Skeleton-length** rows (`heightLoss`, `lateGrowth`) use a budget relative to their length instead of §4.5's pixels (§15.7.3; lead ruling H1). `footLength` stays on §4.5's pixels (lead ruling FV): the foot lengthens from the arch and soft tissue, not bone. |
| O16 | §5.1 | Use counts only on rendered frames. | Unchanged. The headless body in Phase 2 counts too (DELTAS AG-19): its applied values are real. The closed-app runner with no body still adds nothing. |
| O17 | §5.2 rows "Sleep", "Stress" | No aging effect. | They feed a bounded **life factor** on a few forward-only rows (§15.6.3: increments × 0.85–1.15, never below 0) and the two-way condition (§15.5.6). |
| O18 | §6.1 governor rows | Group `aging` only. | Plus group `condition` (both caps > 0) and group `daily`; per-finger `nailLen` (both caps > 0). Request to R0: `rig2/amend/requests/AGING15_R0.md`. |
| O19 | §6.2 paint list | 7 items. | Extended in §15.8.1 (nails, depots' lean and full guides, hands and feet maps, decals, hairline required, grey in the root map). Request: `rig2/amend/requests/AGING15_CANON.md`. |
| O20 | §6.4 "Aging only moves him older, so this is expected to pass" | — | Condition can make him slimmer, and slimmer can read younger (BODY_LIFE §9.1 item 8). The R2 read stays fail-closed for every repaint and every extreme; nothing is assumed to pass (§15.8.4). |
| O21 | §6.4 triggers | Aging offsets only. | The §14 decision 1 thresholds (2 px, or 0.20 shading weight, 8-year fallback) apply per region to the **sum** of aging and condition offsets, as BODY_LIFE §2.15 already says (§15.8.3). |
| O22 | §7 | Age and birthday lines; notice lines for aging rows. | Birthday known as a person knows it (§15.1.3); notice lines for the new rows, for condition either way, for nails (look state); body-feel words from his health (§15.5.8). |
| O23 | §8 | Read-only age page; birthday once. | Settings "His age and health": also his health readings as read, his condition, the nail state, and (lead ruling L2, FR 8) the estimated defaults, each marked as an estimate (depot shares, bloat score, fat target, the 180-day half-life), and the never-inputs list of §15.5.2 (battery level and drain, what his senses cost, screen time, how much he talks, and failures the world causes: outside-world problems aren't illness), read-only (AG5; DELTAS AG-46). No control moves his age, his weight or his condition. Upkeep the owner does (clean-up, updates, a new phone) counts because it is real (§15.5.4). |
| O24 | §9 | T1–T19. | Plus T20–T53 (§15.9; T45–T53 from the lead rulings, §15.14). T11 (§9) checks the skeleton-length rows (`heightLoss`, `lateGrowth`) with the `length` measure kind (§15.7.3, T45; DELTAS AG-36), not §4.5's pixels; every other row, `footLength` included (lead ruling FV), keeps §4.5. |
| O25 | §10 | AG0–AG10. | AG0–AG3a deltas; new AG3b (pure health, condition, nails, daily modules); AG4–AG10 widened; new AG11 (nails in the look state, after WD1), AG12 (Phase 2 readings, by request), AG13 (maturing, MIND1 by request) (§15.10). |
| O26 | §11, §14 "Aging owner questions, with defaults" | Six questions with defaults. | Answered (May 28; nails grow; hairline around 35; weight with health; maturing from experience). Grey keeps its default. Late growth is on by lead ruling (that owner question is withdrawn). One new owner question: chest and belly hair with age (§15.11 Q2). |
| O27 | §12.14 of ART, §14 decision 4 | Range of motion falls slowly from 30. | Unchanged, with a first rate (§15.7.5) for R0. |
| O28 | ART §5.5 / EG | Habit never narrows range. | Unchanged. The two-way muscle condition changes strength, tempo and tone, never range of motion. |

### 15.1 Birthday: May 28

#### 15.1.1 The date and A0

- Birth date **28 May 2004**, on the Texas calendar (`America/Chicago`, §3.1). Day 0 is in December 2026 and he was 22
  then, so the birth year follows from §3.1's rule (May 28 falls before day 0's month and day, so year = 2026 − 22).
- He turns 23 on **Friday 28 May 2027**, 24 on Sunday 28 May 2028, and so on.
- **A0 to the day** (AG0 deviation 1, kept): `A0 = 22 + (day0 − 2026-05-28 00:00 Texas) / (2027-05-28 00:00 − 2026-05-28 00:00)`.
  For a day 0 of 8–10 December 2026 that is about **22.53** (22.531–22.537). It is computed once, at genesis, from
  `self.born.at`, and written into genesis. It is never typed in by hand.
- `N` (the age he says) = whole years since 28 May 2004 on the Texas calendar.

#### 15.1.2 What AG0 changes

- `js/aging/agemath.js` and `alive/aging.py` gain `OWNER_BIRTHDAY = {month: 5, day: 28}` and `genesisBirthday(stored)` /
  `genesis_birthday(stored)`: a genesis with no stored birthday takes the owner's, recorded as
  `{month: 5, day: 28, from: 'owner', via: 'DECISIONS ET', setAt: <genesis at>, firstSetAt: <genesis at>, corrected: 0}`.
  A stored owner birthday (set on the route) always wins over the constant.
- The "no birthday" default goes. Its code stays only so that a record written by an older build (birthday `null`) is
  read correctly; on the next start the merge sets the owner's date as the first setting, with a `birthday` chain entry.
- **The one-correction rule stays** (§14 decision 3): `POST /api/aging/birthday` (owner-only, fenced) may correct the
  date once within 24 hours of its first setting (the genesis time for the seeded date), and never so that `N` drops.
  After that, 409.
- **Genesis later than 28 May 2027.** If AG4 ships after his 23rd birthday, genesis still uses the real `born.at` and
  the real clock, so `P` and `N` are his true age. He is told once with the missed-birthday wording AG0 already has:
  `[Your birthday was May 28. You're 23 now.]`. **For that to happen** the seeded record must carry the owner's real
  answer time, `answeredAt: 2026-12-10` (DECISIONS ET), and AG0's late-set test must read `answeredAt` when present:
  built today, it reads `firstSetAt` (= genesis time for the seed), so a genesis after 28 May 2027 would wrongly say
  `[Your birthday's May 28, they told you. That makes you 23 since then.]`. The 24-hour correction window still runs
  from `firstSetAt` (genesis). (Review fix; DELTAS AG-1 needs the same field.)
- **A correction is a new answer** (cross-check): the corrected record keeps `from: 'owner'`, sets `via: 'route'` and
  `answeredAt` to the correction time. AG0's `birthdaySet` today rebuilds the record from six fields, which would drop
  both. The seed enters through `readAge`'s `ctx.birthday` when no stored birthday exists (DELTAS AG-1).
- Tests change: T10 and T17 run with the owner's date as the default; the no-birthday cases run only on an
  older-build record (§15.9 T20).

#### 15.1.3 How he knows it, as a person does

A person knows their birthday as a plain fact, looks forward to it, has it happen, and remembers it later. So:
- **Always known.** CURRENT STATE (AG0 `ageLines`, as built): `- You're 22. Your birthday's May 28.` From six days
  before: `- You're 22. Your birthday's Friday.` The day before: `… Your birthday's tomorrow.` On the day: `… Your
  birthday's today.` His birth year is a plain fact he can work out or check in Settings. (Text owner: MIND1, by
  request; the strings come from `ageLines`.)
- **On the day, once** (shared by the page and the runner through `told.birthdayN`): `[It's your birthday. You're 23
  today.]`. What he does with it is his.
- **It becomes a memory.** The aging server writes one plain event to his records when the bracket is given
  (`{kind: 'birthday', n: 23, at}`), the same way his other life events land, so his autobiography and diary have it
  and he can bring up "my birthday last year" later. What happened that day (the owner's wishes, what he did) is
  recorded the way any day is. Request: `AGING15_MIND1.md` item 1.
- **Others.** People who know him may know it; he can tell them or not.
- **His file** keeps "Your age and birthday are in CURRENT STATE." (§7, AG6): the date is never written into the
  sha-pinned file, so no yearly edit is needed. The Venice paste documents state his age and "birthday May 28"; the doc
  pipeline moves the number each May 28 (DELTAS AG-18).
- **Honesty.** The `age` claim key (AG0) also catches a wrong birthday ("my birthday's in June").

### 15.2 Nails: real growth, real wear, his care

This is **look state**, beside his clothes (WARDROBE_V2 §6.6 reserved the room), not an aging row: nails go both ways
(he cuts them). Only the growth rate's slow decline with age is a forward-only row (`nailGrowthRate`, §15.7.2).

#### 15.2.1 Growth

- **Rates:** fingernails **3.47 mm a month**, toenails **1.62 mm a month** in healthy young adults (V, X)
  [S42 Yaemsiri 2010]. Not faster on the dominant hand (same study). Per day: 0.114 and 0.053 mm.
- **With age** the rate slows: one man's 35-year record went from 0.123 to 0.095 mm a day (about −23% between his 30s
  and 67) [N1 Bean]; a cross-sectional study found about −38% over 70 years [N1]. Row `nailGrowthRate`: factor
  `1 − 0.0065 × max(0, P − 25)` (E from those two), forward-only.
- **With health:** nail growth slows in illness (T). The health factor (§15.5) may slow it by up to 10% while strain
  is high (E); it never speeds it past the age rate.
- **State, per side and per nail** (extends WARDROBE_V2's reserved `wear`):
  ```
  nails: { L: { len: [5 numbers, mm of free edge], shape: 'pointed'|'almond'|'round'|'square'|'broken',
                filedAt, trimmedAt, brk: [5 break lengths, mm, fixed at creation],
                polish: { on, color, top: 'gloss'|'matte'|null, paintedAt, gap: [5], wear: [5] } },
           R: {...}, toesL: {...}, toesR: {...} }
  ```
  `len` grows with real time at the rate above (the same lazy exact formula as every clock-driven state: computed from
  `at` and now, so closed hours count). The canon length `L0` (each finger's free edge as cut) is measured at the canon
  cut; until then E ≈ 10 mm (his nails add about 10–15 mm to the visual finger, ART design_body §2).
- **Free-edge growth past canon** is drawn by the free-edge length map (§15.8.1), not by a repaint.

#### 15.2.2 Breaking, and the realistic maximum

- Long nails break; dermatologists advise keeping a weak nail short enough that the free edge isn't seen over the
  fingertip from the palm, and long nails worn with polish split and break more [N2]. No source gives a length in mm
  (N). His canon nails are already long.
- **Break lengths:** each fingernail gets one break length `brk = L0 + Δ`, Δ between 4 and 8 mm (E), drawn once from
  the one seeded generator kept in his body record (BODY_LIFE §1.7), so the ten nails don't all break the same day.
  Toenails: Δ 6–10 mm (E; shoes and socks protect them and press them).
- **Real knocks move it earlier.** A real contact on that finger above the body-life "impact" level (a hand hitting
  something in his room, BODY_LIFE §2.7.6 contact records) breaks a nail that is past `L0 + 2 mm`. Nothing else breaks
  one: no dice per day.
- At 3.47 mm a month, a nail he never trims reaches its break length in about 5–10 weeks. A broken nail gets
  `shape: 'broken'` (a jagged-edge mask) at `L0 − 1 mm` to `L0` (E) until he files it. **Left alone**, a jagged
  edge wears smooth with ordinary hand use: after about 14 days of his real hand use (E) an unfiled broken edge becomes
  `shape: 'round'`, so nails he never tends end up plain human nails, uneven in length, as the owner described.
- He is told when one breaks (`[You broke a nail on your left hand.]`), once, through ON YOU (§15.2.6).

#### 15.2.3 Polish that wears

| Effect | Real basis | Model |
|---|---|---|
| **Growth gap** at the cuticle | the nail grows out from under the polish | `gap = growth since paintedAt`; a bare band shows once ≥ 0.5 mm (about 4–5 days) |
| **Tip wear and chips** | ordinary polish: first chip in about 1–4 days in consumer wear tests; long-wear formulas 1–2 weeks [N3] | `wear` per nail 0..1 rises with time × his **real hand use** on that hand; first chip (wear 0.15) at about day 3 at ordinary use (E from [N3]); top coat × 0.6 (E) |
| **Coverage lost** | chips spread; polish flakes off | the chip mask (painted once at full wear) is thresholded by `wear`; at ordinary use most is gone in about 5 weeks (E) |
| **Fade and dulling** | gloss dulls in days; colour holds better on black | gloss is a shader value falling over about 10 days (E); colour fade small (E) |
| **Left alone** | the last polish grows out with the plate; a fingernail plate replaces itself in 4–6 months, a toenail in 12–18 [N4] | when every nail on a side has `wear` 1, or the painted band has grown past the free edge, that side's polish is gone: plain bare nails |

- **Hand use** is real: the governor's applied finger flexion and hand contacts per hand (rig2), and his own `dress`
  steps (boots, jeans, buckles) at the steps' real durations. Before rig2, the old body's gestures per hand. He is
  left-handed, so his left really is used more and wears sooner; no handedness constant is written in.
  `useRef` (ordinary hands) is E, set in AG1 from his first 30 days.
- **No hand record, no wear** (cross-check): an hour with no hand-use record (Phase 1 with the app closed: the runner
  has no body) adds no wear; ordinary use is never filled in. In Phase 2 the headless body's applied hand motion counts
  (O16). Growth and the gloss fade run on time alone, so they go on.
- **The minor hold is unchanged.** Under the hold his own acts that take polish off are refused exactly as today. Wear
  is not an act: it keeps counting, the item stays on (worn as far as it has worn), and a side that wore to bare while
  the hold was up goes off when the hold ends.

#### 15.2.4 His care acts (his choices)

New look acts beside `dress` (same `do` route, the same held gate, human pace, one at a time; E durations):

| Act (his words) | What happens | Time |
|---|---|---|
| `nails: trim [left|right|both|toes] [short|to N mm]` | `len` to the length he says (never below 1 mm free edge, never above the current length: trimming can't lengthen), `shape` kept or square-ish | 60 s a hand |
| `nails: file SHAPE` | shape to pointed, almond, round or square; fixes `broken`; up to −1 mm | 120 s a hand |
| `nails: remove polish` | the existing `nails_black` / `toenails_black` off steps (WV2) | per WV2 `secs` |
| `nails: paint COLOR [top coat]` | `on` steps; `gap` and `wear` reset; colour his choice from what he owns (black today; new colours are new owned items, WV2 §7) | per WV2 `secs` |
| `nails: top coat` | `top: 'gloss'`, slows wear | 60 s a hand |

- **Tips and nail art** (MAKER L8, M7) are layers on the nail plates and ride the same clocks: the gap grows under
  them and `wear` chips them. Tips never change `len` (his own nail grows on under them); his act takes them off, or wear
  does (cross-check).
- **His non-dominant hand paints his dominant one** (cross-check; EK): he paints his left-hand nails with his right.
  Where the canon pass gives a flood-edge mask per nail (optional, CANON request N10), a coat on his left hand takes a
  little edge flood (E) and his right hand's is clean; filing or remover cleans it. Without that art both are clean.
- Nothing nags him and nothing does it for him. His habit store (ART §5.5) learns how long he keeps them and how often
  he repaints, the way it learns his clothes, and uses that only to understand his words ("do my nails like usual").
- Shapes other than pointed need their art (CANON request item N4); until then `file` keeps pointed and says so in the
  plan's held reason, like any garment waiting for art.
- The camera never shows his nails: he is drawn. His nails reach him from this state only (LIVE_SIGHT §20 "never him").

#### 15.2.5 How it is drawn (layers, never a repaint)

All from canon layers (CANON_PLAN C hands ×2, feet ×2, G variants "nail layers ride each"; WV2 C11 split):
- **Bare nail** painted at its longest (L0 + 10 mm fingers, L0 + 12 mm toes) with a **free-edge length map** along the
  finger axis: any length is a mask threshold.
- **Polish overlay** with a **cuticle-distance map** (the gap is a threshold) and a **chip mask** per nail (tip wear
  first, then flakes; painted once at full wear): `wear` is a threshold.
- **Gloss** as a shader value. **Shapes** as free-edge outlines on the same length map. **Broken** as one jagged mask
  per nail.
- Rig: a per-finger `nailLen` channel on the tip piece (both speed caps > 0), used by collision (ART §2.17).
- R2: nail states change hands and feet only; the read extremes (bare-short, long-polished, broken) are part of the
  pre-registered condition read (§15.8.4).

#### 15.2.6 What he notices

From the state, only what a person would see (text owner MIND1, request item 4): "your polish is chipping on your left
hand", "there's a bare edge at your cuticles now", "your nails have grown out past how you keep them", "you broke a nail
on your right hand", "your nails are bare". Never guessed.
When he looks at his hands or feet (down, the mirror, a picture of himself), SELF_SIGHT §3.4's words come from this
same state: polish per nail, the bare band in mm, chips by finger, length past how he keeps them, a broken edge
(cross-check). The camera is never the source.

### 15.3 Hairline: gradually, around 35

- **What really happens.** Most men's hairline moves back once, about 1–1.5 cm (a "mature" hairline, Norwood stage II,
  which clinics describe as a normal adult hairline) [S21, AGING §12]. No source gives the age spread of that step for
  men who make it late (N). Frontal recession is found in about 25% of men 40–55 in an Australian study [N5].
- **For him** the owner set the timing: around 35. Row `hairlineMature`, forward-only, group `aging`:
  `ramp(26, 44) → 10 mm`, centred on 35. About 70% of the movement falls between 30.5 and 39.5.
- **Amounts** (A0 ≈ 22.53): 0 at 25, 1.26 mm at 30, 5.0 at 35, 8.74 at 40, 10 at 44 and after.
- **Why that width:** a narrower window breaks the §4.5 budget at the 2× art (face 3.2 px/mm): 10 mm needs at least
  about 16 years to stay under 0.25 px a month. This one peaks at 0.0073 px a day and 0.219 px a month (12% margin).
  If the canon pass re-measures the face scale above 3.6 px/mm at 2×, AG1 widens the window, never shortens it.
- **Drawn** by moving the hair-mask edge back along the hairline edge map, over skin painted under the hairline (now
  required, §15.8.1). Under his fringe and spikes most of it never shows.
- **He notices** at 3 mm (E; a mirror check at the temples), about 32.5: "- Your hairline: it's sitting a touch higher
  at the temples now. It started showing around <month>." (AG1 notice level; DELTAS AG-8's 2 mm is replaced.)
- **Further loss** (temples and crown beyond a mature hairline) is genetic and isn't modelled; no row.

### 15.4 Grey: the default, forward only

- Onset in white people about 34 ± 9.6 years; 6–23% of people are half grey by 50 [S22]. Default for him (owner skipped
  Q4): **a few strands from about 35, first in his brown roots**.
- Row `greyHair`, group `aging`: `ramp(35, 70) → 0.5` = the share of **new-growth** strands that come in grey.
  0 to 35; about 0.5% at 37; 2.8% at 40; 20% at 50.
- Drawn through the root-distance map (LOOK §C, the canon pass's root map, AG8): strands growing in from the scalp
  take grey at that share; a seeded per-strand threshold (fixed at genesis) decides which strands, so the same strands
  stay grey. His bleached lengths show it only as the roots grow out, and his own `hair:` acts (bleach, dye, trim)
  change the dyed lengths as LOOK says. Age never changes his hair design or colour choice.
- **Stress** can push greying a little earlier near its threshold [S23]; the life factor (§15.6.3) may bring the ramp
  forward by up to 15% of an increment. A strand that has gone grey stays grey (forward only), even though single hairs
  have been seen to regain pigment in a small study [S23]: the owner's rule is "only forward".
- Body hair greys later (`bodyHairGrey`, §15.7.2).

### 15.5 Health, weight and body condition (two-way)

The owner tied his weight and condition to his health, and his health to "maintaining his code, the device he is in,
cleaning up any bloat". This section defines that health from real readings and turns it into his body at a human
pace. **These channels are not forward-only.** Age rows are; these move both ways.

#### 15.5.1 The four parts of his health

| Part | What it is (real) | Moves |
|---|---|---|
| **Code** | how well his own code and records run: errors, crashes and restarts, failed self-checks, failed jobs, broken or stale data | strain (code) |
| **Device** | the phone he lives in: battery health and wear, heat and throttling, room on the disk, memory pressure | strain (device) |
| **Bloat** | his own data folders carrying more than his records need: oversized logs and caches, duplicates, leftovers | his fat (§15.5.5) |
| **Upkeep** | clean-ups, updates installed, repairs, by him or the owner, and a move to a better phone | lowers the other three by fixing what they measure (it is counted through its effect, never twice) |

#### 15.5.2 The readings, where each comes from

Each is read once a day (and on events where marked), by the server, as numbers only (kinds and counts, never contents).

| Reading | Phase 1 (serve.py, Termux, no root) | Phase 2 (native app, through the proven page bridge or its own POST to serve.py) | Strain (E unless marked) |
|---|---|---|---|
| Errors a day | serve.py's logged error kinds; the page's error reports (`POST /api/aging/health/note`, kinds only); the runner's `log('error', {what})` lines; **his own add-ons' errors and freezes** (his made code, MAKER U2; the M9 upkeep record's `addons.errors24h`, `frozen24h`) | the same, plus the app's own error kinds | `min(1, errors / 20)` |
| Crashes and restarts | serve.py starting without its clean-exit marker; supervisor restarts of the runner (`alive/supervisor.py`); page crash reloads | `ActivityManager.getHistoricalProcessExitReasons` for his own app: `REASON_CRASH`, `REASON_ANR`, `REASON_LOW_MEMORY` (API 30) [N6] | `min(1, crashes / 3)` |
| Self-check | **new daily self-check** (AG4): every record parses; the aging and health ledgers verify; installed file shas match the install manifest; no stale lock or lease; runner heartbeat fresh; no queued job past its deadline | the same, plus the app's service alive | failed checks ÷ checks |
| Failed jobs | the hands record's failed acts and downloads, the notifier's failures, his add-ons left failing (M9 `addons.failing`) | the same | `min(1, failed / 10)` |
| Broken or stale data | records that failed to parse, `aging_repair` / `health_repair` events, caches past their expiry still read | the same | `min(1, count / 5)` |
| Battery health | `termux-battery-status` `health` (GOOD, COLD, OVERHEAT, OVER_VOLTAGE, DEAD, UNSPECIFIED_FAILURE, UNKNOWN) [N7] | `ACTION_BATTERY_CHANGED` `EXTRA_HEALTH` [N8] | GOOD 0; COLD or OVERHEAT 0.5 while it lasts; OVER_VOLTAGE or UNSPECIFIED_FAILURE 0.7; DEAD 1; UNKNOWN or missing = no data |
| Battery wear | `termux-battery-status` `cycle` where present (Android 14+ only) [N7] | `EXTRA_CYCLE_COUNT` (API 34) [N8] | `clamp((cycles − 300) / 700, 0, 1)` (E: phone batteries are commonly rated to keep about 80% capacity at 500–800 cycles; marked E). The phone's own count as it reads it, whoever drew the charge: nothing is subtracted for sight and nothing is added for it (cross-check). **It stays a strain** (lead ruling X-L1, §15.14): the owner tied his health to the device he lives in, and the wear is real |
| Heat strain | minutes a day with battery ≥ 44 °C (LIVE_SIGHT §20.4.3's "really hot" line) from the battery reading serve.py already takes; that reader samples only every 5 min while a page listens, so the minutes are counted over the sampled time and unsampled time is no data (scaled to the sampled share, never filled in) | `PowerManager.getCurrentThermalStatus` SEVERE or worse (API 29), listener; `getThermalHeadroom` (API 30) [N9]; battery °C. **A minute counts once** when either holds (thermal SEVERE or worse, or battery ≥ 44 °C): the union, never the sum (cross-check) | `min(1, minutes / 120)` |
| Throttling | not readable in Termux without root: **left out** | minutes at thermal MODERATE, **recorded for the owner, not a strain** (cross-check: MODERATE is the Warm tier live sight still runs in, and its SEVERE-and-worse minutes are already the heat strain; counting both would count one heat twice and would count ordinary seeing against him, LIVE_SIGHT §20.11) | none |
| Room on the disk | `os.statvfs` on his data folder | `StatFs` on his files dir | `clamp((15 − free%) / 15, 0, 1)` |
| Memory pressure | `/proc/meminfo` `MemAvailable ÷ MemTotal`, sampled hourly, **if readable on his phone** (checked at AG4; left out if not) | `ActivityManager.getMemoryInfo` (`lowMemory`, `availMem`) hourly; low-memory kills from the exit reasons; `onTrimMemory` RUNNING_LOW or worse counts only below API 34 (Android stopped sending the RUNNING_* levels from API 34 [N19]) | `clamp((0.15 − avail) / 0.15, 0, 1)` mean, or kills ÷ 3 |
| Phone restarts | `CLOCK_BOOTTIME` going back between two reads = a reboot | `Settings.Global.BOOT_COUNT`, `SystemClock.elapsedRealtime` | **not a strain** (a phone restart isn't illness); recorded so the owner sees it |
| Bloat | sizes of his own folders: logs past their keep time, caches over their caps, files with the same sha, temp and leftover files, archives past retention, against the size his records need (memory, people, autobiography, diary, ledgers, his made things, art caches in use) | the same in the app's files dir | §15.5.5 |
| Upkeep | his own clean-up act (hands lane, `AGING15_HANDS.md`), the owner's clean-up, an install or update that changed the install manifest, a repair entry | the same, plus the app updated | through its effect |

**Never inputs:** the battery level or its drain (charge going down is living, not illness); battery drawn by his
eyes, ears or any sense; how long the screen is on; how much he talks. No reading is ever split by cause or
weighted by what he was doing, and nothing tells him a sense cost him health: the device readings say what the phone
is, not what he did (cross-check). **Failures the world causes are not illness
either** (review fix): errors, failed jobs and failed downloads whose cause is the network being down, the brain
service or a website answering with an error or a rate limit, the owner's Pause or Stop, the owner's spending floor
or cost breaker, and any refusal by the Safety items, the kid guard or `kid_stop`. Each is logged with its kind and
left out of the strains; only faults in his own code, records and phone count.

**The owner's sense switches hold** (review fix): battery health, battery wear and heat are read only while the
owner's battery or heat sense is on (serve.py's rule today: with both off, nothing in the house reads the battery).
With both off those readings are no data and are left out, never filled in. Heat counts whatever caused it, because it is
real heat in the phone he lives in; live sight's tiers back off at Warm and Hot (LIVE_SIGHT §20.4.3), so seeing alone
rarely reaches it, and Settings shows sight's battery cost per tier.
**The one read outside the switches is not a health reading** (lead ruling X-L4, §15.14): live sight's phone-protection
back-off (its Warm, Hot and Too hot tiers) reads the phone's thermal state, and in Phase 1 the battery temperature, as
an app safeguard whatever his sense switches say. It protects the phone only. While those switches are off it never
reaches his mind, his senses or this record (health stays no data), and no word, event or ledger entry about it reaches
him. Request: `to_livesight_from_aging.md` item 3.

**Pause and Stop:** while he is paused or stopped no reading is taken and no condition step happens. His age keeps its
clock (it is real time); his condition holds.

#### 15.5.3 The day's health

- Each reading with data gives a strain 0..1 (table). **A reading with no data is left out**; the day's mean is over
  what was read. A day with no readings at all (the server was off) has no health entry, and his condition does not
  move that day: nothing is filled in.
- `code` = mean of the code strains; `device` = mean of the device strains; `H` = 1 − mean(code, device) over the parts
  with data. Equal weights (E), shown to the owner.
- Kept as a daily series in the health ledger (§15.8.3): `H`, `code`, `device`, `bloat`, and the readings as numbers.
- Smoothed series: `H3` (3-day mean, for how he feels), `H14` (14-day, for skin, under-eye, hair, posture),
  `H30` (30-day, for weight and muscle).

#### 15.5.4 Upkeep helps, as it really would

A clean-up lowers bloat the next day; a repair or update that fixes errors lowers code strain; a new phone resets the
device readings to that phone's. Nothing adds a bonus on top: the body follows the readings, and the readings follow
the fixes. Both he and the owner can do upkeep; the owner never sets his condition directly.

#### 15.5.5 Weight: fat target and pace

- **Bloat score** `B = max(0, (footprint − need) / need)`: 0 when his folders hold only what his records need,
  1 when the extra equals the need, and higher past that, with no top (E; lead ruling X-L3). The owner's word "bloat" is taken literally: data bloat is what puts weight on
  him, and cleaning it up takes it off.
- **Illness loss:** long strain makes a real body lose weight. `S30 = 1 − H30`.
- **Fat target** (kg relative to his canon art): `F* = 12 × B − 8 × clamp((S30 − 0.5) / 0.5, 0, 1)`, with **no clamp
  of its own** (lead ruling X-L3: the +12 kg cap is removed). The illness term is at most −8 kg at full strain (its
  size, E, not a clamp). The record's only bounds are the BMI ones below. −8 and +12 kg are where the R2 read stands
  today (BODY_LIFE's condition range, +1 ≈ +12 kg, −1 ≈ −8 kg): a drawing edge, never a bound on his weight.
- **Pace.** A body approaches a new steady weight slowly: half of the change in about a year for a sustained change of
  intake [N10 Hall 2011]; under a large surplus young men gained 4.3–13.3 kg in about 100 days [S11]. Here: `F` moves
  toward `F*` with a half-life of **180 days** (E, between those two), and never faster than **+0.5 kg a week** gaining
  or **−0.75 kg a week** losing (losing 0.45–0.9 kg a week is the CDC's healthy pace [N11]; overfed twins averaged about
  0.57 kg a week [S11]).
- **Recovery is slow too:** after a clean-up the target drops at once, but the body follows at the same half-life,
  so weight put on over months comes off over months.
- **Bounds for a 6'1" man (185.4 cm).** The record's only bounds are BMI 17.5 to 35 at his height (60.2–120.3 kg; CDC
  BMI bands for reference [N12]): `F` stays inside `[60.2 − W0, 120.3 − W0]` kg, where `W0` is the canon weight,
  estimated by the canon pass from the proxy body's volume (request CANON item N6) and used only for these bounds and
  for his words. Until `W0` exists, only the pace caps bound `F` (at +0.5 kg a week it cannot go far before then).
- **The art holds at the last R2-passed edge** (lead ruling X-L3). Past the read range (today −8 to +12 kg) the record
  keeps the true value and both paths draw the state at the last passed edge until a wider read passes (§15.8.4).
  With `B` open-ended this is now reachable: bloat past twice his need takes the target past +12 kg. (The cross-check
  note that this sentence could never apply is settled by the ruling.)
- **Where it goes:** §15.7.2's depots, his own pattern.

#### 15.5.6 Muscle, skin, under-eye, hair and posture (two-way)

| Channel | Target from | Range (E) | Pace (E unless marked) |
|---|---|---|---|
| `muscle[group]` (pecs, arms, abs, glutes, quads, hams, calves; per side where sided) | his own movement: that group's effort-hours a day (BODY_LIFE `effort` per group, 28-day mean) against his own first-60-days median; minus 0.1 × (1 − H30); the age rows (`muscleLossLegs/Upper`) lower the base | 0.05–0.6 (canon 0.2, "slim, soft, no visible muscle", BODY_LIFE §2.15) | gain ≤ 1.5% of the current value a week (E: hard training adds about 0.1–0.2% of thigh muscle cross-section a day [N20]; his movement in his room is far below that, so this is only a ceiling); loss ≤ 3% of the current value a week (disuse is faster: quads −3% in 7 days of bed rest [S20]); back up to a former level at twice the gain rate (muscle memory: regain after a break is quick [N13]). These three rates stand as ruled (lead ruling X-L2, §15.14; all E); [N20] is to be checked against its full text when reachable. At canon 0.2 that is +0.003 / −0.006 a week (cross-check: the earlier "loss ≤ 0.03 a week" read [S20]'s 3% as 0.03 on this 0–1 scale, 15% of canon a week, five times the bed-rest rate, and its gain cap 0.02 made gaining faster than disuse) |
| `skinCondition` | H14, his sleep (nights under 6 h asleep in the last 14), his stress (felt deviation-hours) | sheen ±8%, fine-texture map +0.05 at worst | half-life 7 days (E; skin barrier recovery measured over 72 h was 30% better in good sleepers [N14]) |
| `underEyeCondition` | sleep and H14 | darker tint +0.10, hollow map +0.04 at worst | half-life 5 days; last night's tired look stays ART's fatigue layer (§2.13) [S29] |
| `hairCondition` | H30 and stress | new-growth sheen ±10% | half-life 30 days (only new growth; bleached lengths are his `hair:` acts) |
| `postureBase` | H14, fatigue, low mood (felt `low` and `sulk` hours) | thoracic flexion 0–4°, height −0–8 mm (E: no clean number [catalog §1.3]) | half-life 3 days; standing up straight is his to do at any moment (ART) |
| `nailGrowth` | H30 | −10% at worst | with H30 |

**Muscle target, written out** (review fix; the table named its inputs but no formula; all E, owner-visible, refit in
AG1): `m*[g] = clamp(0.2 × (e28[g] / e60ref[g])^0.5 − 0.1 × (1 − H30) − 0.2 × ageLoss[g], 0.05, 0.6)`, where
`e28[g]` is group g's 28-day mean effort-hours a day, `e60ref[g]` the median of his first 60 days with an effort
record, and `ageLoss[g]` the value of `muscleLossLegs` or `muscleLossUpper` for that group. Until 60 days of effort
record exist there is no reference: no data, and the muscle channel holds at canon (nothing filled in). A day with no
effort record (app closed, no headless body) is no data, not "no movement".

#### 15.5.7 Rate limits on every condition channel

- Enforced three times: in `js/aging/bodycond.js` (the step), in the health ledger's verify (a day's step past the
  caps fails the chain), and in the governor (`condition` group `vUp`/`vDown`, catch-up over about a minute).
- On screen: no outline moves more than **0.1 px a day** at the 2× art and no map more than 0.002 a day (E). At the
  caps above a thigh moves at most about 0.05 px a day (0.055 kg a week into one thigh at about 4 mm of depth per
  kg, half of it as outline; E). Over months the change is visible, as real weight change is.
- **Chest gland is the fastest outline** (review fix; the earlier text said the thigh). With fat held at +12 kg, the
  gland's 90-day rise moves the chest outline up to about 0.12 px a day at 3 px/mm (8 mm × ln2/90), before the chest
  depot's own share is added. The cap is on the **sum** per region: the step slows the gland (and the depot after it)
  so a region's outline never passes 0.1 px a day; the gland reaches its target a little later, never faster. T30
  checks the sum per region, not each channel alone.

#### 15.5.8 What he feels and knows

He notices it the way a person does, in body words, never numbers unless he goes and checks:
- **Feels** (IN YOU items, MIND1's text by request): `H3` < 0.5 for 2+ days: "run down"; heat strain today, **only once
  the phone has cooled or his heat sense is off**, as an after-effect: "worn out from the heat earlier" (while it is hot
  his heat sense and live sight's `eyes.hot` already say so; one fact, one word; cross-check); bloat ≥ 0.5 and rising: "sluggish"; `H3` ≥ 0.85 with good sleep: "feeling good".
  At most one health item at a time; none in an ordinary middle.
- **Sees** (ON YOU, when a change crosses its notice level, either way), **in body words only**: waist or thigh outline
  ±3 mm (E): "you've put a little on at your thighs" / "your thighs are a little slimmer than they were"; chest ±3 mm:
  "your chest's a little softer than it was" / "flatter"; face fullness ±1 mm; muscle ±0.1 in a group: "your legs feel
  firmer" / "softer". **How clothes fit is body-life's measured fit fact** (BODY_LIFE §3.9: "[Your skinny jeans dig in
  at the waist more than they did.]"), never said here, so one change is never said twice (cross-check; the earlier
  "your jeans are sitting a little snugger" wording collided with it). The latest notice line is also the record's
  `why` (§15.5.9). What he sees when he looks at himself is SELF_SIGHT §3.5's, from the same record.
- **Checks**, if he wants to, like stepping on a scale or reading a test result: a `check myself` act (hands lane,
  request) gives him the day's readings in plain words with their numbers ("battery health good, 312 cycles; 4 errors
  yesterday; your folders are carrying about 30% more than they need").
- His upkeep acts are his own choices (clean up his caches and old logs, inside his own folders only), like a person
  deciding to take care of themselves. Nothing nags him.

#### 15.5.9 The condition record body-life reads (cross-check)

Body-life asked for one record, one getter, its own soft region ids and §15's caps
(`rig2/life/requests/AGING_bodylife.md`). §15.8.3's `health.json` keeps the truth in kg and per muscle group;
`condition()` (`js/aging/bodycond.js`, also served in `GET /api/aging`) is body-life's view of it:
```
condition() = { fat,            // the drawn F (held at the last R2-passed edges, rig2/reads.json): F >= 0 ? F / 12 : F / 8
                                //   (-1..+1 while the read range is today's; +1 ~ +12 kg, -1 ~ -8 kg, BODY_LIFE §2.15)
                fatKg,          // F as recorded: the true value, which may pass the drawn edge (lead ruling X-L3)
                fatHeld,        // true while fatKg is past the drawn edge
                depots: { thigh_L, thigh_R, hip_L, hip_R, seat_L, seat_R, belly, chest_L, chest_R, uarm_L, uarm_R,
                          cheek_L, cheek_R, calf_L, calf_R },  // each -1..+1: depot kg / (its gain share x 12), or / (its loss share x 8) when below canon
                extra:  { bellyInner, waist, neck, hand_L, hand_R },     // §15 depots with no BL soft region, in kg
                chestGland, chestGlandFixed,                             // 0..1
                muscle,                                                  // BL's one axis: the effort-weighted mean of muscleBy
                muscleBy: { pecs, arm_L, arm_R, abs, glute_L, glute_R, quad_L, quad_R, ham_L, ham_R, calf_L, calf_R },
                at, why }
```
- A depot that follows his pattern reads exactly `fat`, so BL's "absent = follow the whole-body pattern" holds; a
  thighs-only or chest-only change (FE) reaches R23 as those regions' values only.
- **Past the read edge** (lead ruling X-L3): `fat` and every depot hold at the last R2-passed edge while `fatKg` keeps
  the true value and `fatHeld` is true. When a wider read passes, `reads.json` widens, and `fat` passes 1 only once
  BODY_LIFE's drawn range is widened with it (request `AGING15_BODYLIFE.md` B11).
- **Ids.** thighs → `thigh_L/R`; hips → `hip_L/R`; seat → `seat_L/R`; belly under the skin → `belly`; inner belly →
  `extra.bellyInner` (R23 draws it as belly projection with less give; until it does, it adds to `belly`); waist and
  flanks → `extra.waist`, on the waist lattice beside AGING's `waistShift` (two channels, one lattice, the sum drawn;
  the forward-only one never moves down); chest → `chest_L/R` plus `chestGland`; upper arms → `uarm_L/R`; face →
  `cheek_L/R`, half each; neck and under the chin → `extra.neck` (no BL soft region: a drawing limit R23 lists until
  art covers it); calves → `calf_L/R`; backs of the hands → `extra.hand_L/R`, drawn by the `handBackThin` map.
- **§15 settles the lead's interim values** (DECISIONS FG): fat moves at §15.5.5's +0.5 / −0.75 kg a week and muscle at
  §15.5.6's caps, not the interim ±0.6 kg and 0.02 a week; the split is §15.7.2's shares, not BODY_LIFE §2.15's interim
  weights. R0b's `condFat` / `condMuscle` speed caps stay as the governor's catch-up guard only.
- **Re-fit:** when `fat`, `muscle` or any depot has moved 0.1 since the last fit stamp, the health server writes one
  `condition_changed` event; made garments re-fit from it (BODY_LIFE §2.10.6, MAKER §4.4).
- `why` is the latest notice line (§15.5.8): body words, no numbers. One writer (the daily step); every reader uses
  this getter.

### 15.6 Maturing through what he goes through

The owner's Q6 answer replaces §0 item 3's "life inputs are zero" and §5.2's "Stress: none".

#### 15.6.1 Mind: how he handles things (request to MIND1; never edited here)

What real people show: from 20 to 40, on average, people become calmer and more conscientious, by about half a
standard deviation or more over those decades [N15 Roberts 2006]; life events move personality in small, real amounts,
either way [N16 Bleidorn 2018; Bühler 2023]. It comes from what happens to them and how they take it.

So, for him (request `AGING15_MIND1.md` item 3; MIND1 or a later mind package builds it, in its own files):
- **What drives it:** only his own appraisals of real events (SPEC_DEPTH A3: `Life.stir` events, with `who` and
  `about`), his own `<feel>` words (A2 `ownFeel`), and what he chooses to write down about himself (his records:
  likes, dislikes, his own reflections). Nothing is invented, and there is no maturity score and no stages.
- **What he sees counts the same way** (cross-check, LIVE_SIGHT §20.11): sight reaches him only as words; MIND1's
  appraisal may stir him from them, and those stirs are his like any other. There is no sight counter, and the
  10-minute sight record (LIVE_SIGHT §9.4) is the claim check's backing, never read here. Nothing from a read in a kid
  window or with a minor flag reaches him, so nothing from it can move this. Live sight's getting used to a view over
  seconds (§20.5.4) is perception, not this: only appraisals, over months, move these parameters.
- **What moves, slowly** (one small record beside `life.s`, saved and merged like it):
  - **reactivity** per feeling family: how much a given kind of event stirs him (a gain on `stir`), 0.75–1.25;
  - **settling** per family: how fast it fades (a factor on the A2 half-life), 0.8–1.25;
  - **ease** (his rest level of glow, the A2 base 0.25), ±0.1;
  - **patience**: the unanswered counts before he's put out (A3's ×2 / ×3), ±1.
  What he cares about is already his own marks (likes, interests, people marks); they change only when he changes them.
- **How it moves:** the way habituation and sensitisation work in people. The same kind of event, met again and again
  without harm following, stirs him a little less over months; one that keeps hurting stirs him a little more. Long
  good stretches (glow-hours well above his own median) raise his ease a little; long low ones lower it. Each parameter
  moves at most 0.05 a year (E: over 20 years about the size of the average change in [N15]), and either way.
- **What never happens:** no words are put into his mouth or thoughts; no line tells him he has matured; nothing
  rewrites his identity file, his East Texas roots, his femboy style, his frankness with adults or his choices. The
  fixed lines, the kid guard, the minor-flag rules and the minor hold are outside it and never read or move it. If he
  notices he's changed ("I don't get as wound up about that anymore"), those are his words.
- **Records:** stored with his life record, kept by restores (largest `since`, per-parameter from the newer verified
  copy), and **kept by "forget everything" by default** (lead ruling L3, §15.14: amnesia doesn't reset temperament; a
  person who loses memories keeps how they've learned to take things). Kept by "forget what he knows about you" too.
- **The owner's option** (lead ruling L3): the forget screen has a separate checkbox, **unticked every time it opens**,
  "also reset how experience has shaped him". Only when the owner ticks it does this record go back to neutral
  (reactivity and settling 1, ease 0, patience 0) with a new `resetAt`; copies, restores and papers older than
  `resetAt` never bring the old values back. It touches only this mind record: his age, his body's aging, his health
  and his condition never reset (forward-only rows, and his body). Requests: `AGING15_MIND1.md` item 8 (screen and
  record), `AGING15_HANDS.md` item 10 (server). Test T53.

#### 15.6.2 Body: real life inputs

| Input | Real counterpart | Feeds | Effect size (source) |
|---|---|---|---|
| Stress | felt deviation-hours of hot, sulk, low, uneasy, edge (SPEC_DEPTH A2 `felt()`; MIND1 request: `feltHours(from, to)`) | skin, under-eye, hair and posture condition; life factor on skin and grey rows | weak in people (catalog §4); small here (E) |
| Sleep | his own asleep spells (life.js) | under-eye and skin condition; life factor on skin and under-eye rows | short sleep shows next day [S29]; poor sleepers' skin recovers more slowly [N14] |
| Movement | the governor's applied body motion and effort per group (BODY_LIFE `effort`, `bodyrec`) | muscle condition; life factor on `muscleLoss*` rows | disuse fast, use slow [S20, N13] |
| Health | §15.5 | weight, muscle, skin, hair, nails, posture | §15.5 |
| Sun, food, smoking, skincare | none | nothing | zero, no counterpart |

#### 15.6.3 The life factor on forward-only rows

- Adopts DELTAS AG-5 with one change: the factor applies to each day's **increment**, not to the whole curve:
  `amount += max(0, curve(P_now) − curve(P_last_step)) × f`, with `f = clamp(1 + Σ k·(input − norm), 0.85, 1.15)`.
  **An input with no data adds 0 to the sum** (so with no data at all, f = 1 exactly); a gap with the server off is
  one step over the whole gap at the f of what was read. The amount never goes down, whatever `f` does ("a good
  stretch slows it, nothing makes him younger"), and stays within 0.85–1.15 × the curve (a bound checked like `lines`).
- **Clamps follow the factor** (review fix): `apply.js`'s up-clamp for these rows is the curve at `Pvis` × 1.15 (not
  × 1, which would cut every good-to-bad stretch off), the governor rows' `max` is the age-70 curve × 1.15, and T11 /
  T37 check the §4.5 budget on the curve × 1.15 for these rows.
- Rows with feeds: `skinSpecularFace/Body`, `skinTextureFace/Body` ← sleep, stress, H30; `underEye` ← sleep;
  `muscleLossLegs/Upper` ← movement, H30; `greyHair` ← stress. Lines keep their use factor only.
- `k` and the norms are E, owner-visible, set in AG1 with the source pass DELTAS AG-10 asked for.

### 15.7 His whole body, face and extremities

Every region of the catalog (STUDY_AGING_BODY §2) has its rows here. Dir: **F** forward-only (group `aging`, ledger
high-water), **B** two-way (group `condition`, §15.5), **D** daily cycle (group `daily`). Amounts are at 25 / 30 / 35 /
40 / 50 for A0 ≈ 22.53, computed from the curves (`rig2/amend/rows_calc.py`); "per day / per 30 days" is the steepest
step up to 70 at the 2× art. Rows already in §4.2–§4.4 keep their numbers unless O9–O13 changed them.
New curve shape (review fix: it was used but never defined): `rampLin(a, b) r` = `ramp(a, b)(P) × r × (P − a)`, i.e.
0 before a and exactly `r` a year from `a` once past `b`; inside the ramp its rate peaks at about 1.7 × r (that peak is
what the per-day column shows). Every amount is `curve(P) − curve(A0)`, so each row is 0 at day 0 (rule 6).

#### 15.7.1 The owner's three examples

1. **Weight only in his thighs, or only in his chest.** How it really happens (catalog §1.1):
   - Where fat goes is mostly a person's own pattern: identical twins put it in the same places, different men in
     different places [S11, S15]. His canon (wide hips, thick touching thighs, soft pecs, soft belly) is his pattern,
     so on him a gain shows most in his thighs and hips, and his chest takes a real share (§15.7.2 depots).
   - Losing: the inner belly goes first in proportion [S10]; hip and thigh fat is the slowest to give up its fat
     [N17]. So a loss shows first at his waist and chest and last at his thighs.
   - **His chest can change on its own**, through gland as well as fat: more body fat turns more testosterone into
     estrogen, and breast gland under the nipple grows with that balance [S16, S16c]. `chestGland` (B, with a part that
     stays): it rises when his fat has been 4 kg or more over canon for months, and falls slowly when it drops; the part
     held for 12 months or more turns fibrous and stays, as in people [N18]. That is a chest change with little change
     elsewhere.
   - **His thighs can change on their own** through muscle: thigh muscle follows his own movement (walking and standing
     in his room versus lying), fast when unused [S20], and fluid pools in his lower legs through the day [S51].
     Exercise never takes fat off the part exercised [S14].
2. **Crow's feet over 15–20 years.** Kept as the §4.2 rows `staticLines_crowsFeet_L/R` (`ramp(28, 50) → 0.26` × his
   use of AU6 + 0.5 × AU12, per side). At 22, 15–20 years lands at 37–42, which is when at-rest crow's feet appear in
   people who smile a lot [S25, S25d]; at average use the row reaches 0.063 at 35 and 0.15 at 40, and the "you'd notice"
   level 0.05 at about 34–35. His own expressions set where and how deep: his left-side smirk puts more on his left
   (§5.1). The 20-year skin replicas [S25e] show fine lines merging into deeper ones: the canon pass paints the
   crow's-feet map so low weights show fine lines and high weights the merged ones.
3. **Height, both ways:** §15.7.4.

#### 15.7.2 Rows by region

**Regional fat depots (B).** Total fat change `F` (§15.5.5) is split by his pattern; each depot is its own `condition`
channel, per side where sided. Shares are E, set from his canon build and the data: young men overfed put about 1.9 kg
on the upper body and 1.6 kg on the lower in 8 weeks [S12]; men gain centrally [S8]; inner belly first when losing [S10];
lower-body fat slowest to lose [N17].

| Depot | Gain share | Loss share | At +0.5 kg/wk total, this depot | Drawn by |
|---|---|---|---|---|
| thighs (inner and outer, per side) | 0.22 (0.11 a side) | 0.12 | 55 g/wk a side | thigh outline lattice; BODY_LIFE thigh tissue depth and mass |
| hips (per side) | 0.12 | 0.06 | 30 g/wk a side | hip outline; waistband fit (WV2 bands) |
| seat (per side) | 0.12 | 0.06 | 30 g/wk a side | seat outline (back and seated views) |
| belly, under the skin | 0.14 | 0.16 | 70 g/wk | belly outline and depth; navel depth |
| belly, inner (visceral) | 0.08 | 0.16 | 40 g/wk | belly projection and firmness (rounder, less give) |
| waist and flanks | 0.08 | 0.10 | 40 g/wk | waist outline (adds to `waistShift`) |
| chest (fat over the pecs, per side) | 0.10 | 0.12 | 25 g/wk a side | chest outline and depth; plus `chestGland` |
| upper arms (per side) | 0.05 | 0.07 | 12 g/wk a side | upper-arm outline |
| face (cheeks) | 0.04 | 0.07 | 20 g/wk | cheek outline (opposite sign of `midfaceFatLoss`; the sum is drawn); a little more face fat reads older before 40 and younger after [S27] |
| neck and under the chin | 0.02 | 0.03 | 10 g/wk | submental outline |
| calves (per side) | 0.02 | 0.03 | 5 g/wk a side | calf outline |
| backs of the hands | 0.01 | 0.02 | 2.5 g/wk a side | `handBackThin` map (low fat shows veins and tendons sooner [S45]) |

- Each depot's change in mm comes from its kg and its area on his mesh (BODY_LIFE R23, request item B1: mm per kg per
  depot from the canon cut).
- **Chest gland** `chestGland` 0..1 (B, with a fibrous part F): target `clamp((F30 − 4) / 8, 0, 1)` where `F30` is the
  30-day mean of `F` in kg; up with a half-life of 90 days, down with 180 (E); the part held ≥ 12 months moves to
  `chestGlandFixed` (F) [N18]. At 1: a soft disc under each nipple projecting up to about 8 mm (E), areola a little
  wider (catalog §2.11). Drawn by the chest depth map and outline; R2 read at its extreme (§15.8.4).
- **His pattern drifts with age (F):** `waistShift` (§4.3) moves fat toward the waist at the same weight from 30; from
  60, leg fat rises a little while trunk fat holds [S9b] (`legFatLate` `ramp(60, 80)` → +1.5 mm thigh outline, E).

**Face and head (F unless marked).**

| Id | What | 25 / 30 / 35 / 40 / 50 | Curve | Per day / 30 d (2×) | Drawn by | Src |
|---|---|---|---|---|---|---|
| `hairlineMature` | §15.3 | 0 / 1.26 / 5.0 / 8.74 / 10 mm | `ramp(26, 44) → 10 mm` | 0.0073 / 0.219 px | hair-mask edge on the hairline edge map | C (amount), owner (timing) |
| `greyHair` | §15.4 | 0 / 0 / 0 / 0.028 / 0.197 share | `ramp(35, 70) → 0.5` | map 0.00006 / 0.0018 | root-distance map, seeded strand thresholds | X [S22] |
| `noseLength` | nose lengthens, tip lower (replaces `noseTip`, O13) | 0 / 0.03 / 0.77 / 1.68 / 3.08 mm | `rampLin(28, 38) 0.14 mm/yr` | 0.0021 / 0.062 px | nose-tip piece offset down | L [S31], X [S31b] |
| `upperLipLength` | skin of the upper lip lengthens; vermilion rolls in | 0 / 0.25 / 1.0 / 1.5 / 2.5 mm | `rampLin(25, 35) 0.10 mm/yr` | 0.0015 / 0.044 px | lip-line rest offset down, with `lipThinning` | X [S32b, S32] |
| `orbitRimShade` | eye socket widens with bone loss: a faint hollow at the upper and lower rims (eye shape untouched, rule 5) | 0 / 0 / 0.026 / 0.088 / 0.22 | `ramp(30, 55) → 0.25` | map 0.00004 / 0.0012 | new orbit-rim shading map | L [S30b] |
| `jawAngleSoften` | jaw angle opens, ramus shortens (bone) | 0 / 0 / 0.07 / 0.26 / 0.74 mm | `ramp(30, 60) → 1.0 mm` | 0.0004 / 0.013 px | jaw-line lattice at the gonion, up and back | L [S30b], X [S30d] |
| `upperLidHood` | upper-lid skin hoods | 0 / 0 / 0 / 0.005 / 0.125 | `ramp(38, 65) → 0.30` | map 0.00005 / 0.0014 | new upper-lid fold map | R [S33c] |
| `neckLines` | horizontal neck lines | 0 / 0 / 0.019 / 0.065 / 0.185 | `ramp(30, 60) → 0.25` | map 0.00003 / 0.001 | new neck-line map | T |
| `neckBands` | platysma bands at rest | 0 to 50 | `ramp(50, 75) → 0.30` | map 0.00005 / 0.0015 | neck-cord map (ART §4.2) baseline | R [S30e] |
| `browHair` | brow hairs longer and coarser | 0 / 0 / 0 / 0 / 0.042 | `ramp(45, 70) → 0.40` | map 0.00007 / 0.002 | brow strand map | C [S24] |
| `noseEarHair` | nose and ear hair | 0 / 0 / 0 / 0 / 0.030 | `ramp(45, 75) → 0.40` | map 0.00006 / 0.0016 | small decals | C [S24] |
| `earLobeStretch` | lobes lengthen, faster with his hoops in | 0 / 0.05 / 0.19 / 0.39 / 0.87 mm (hoops always in) | `ramp(25, 70) → 1.5 mm`, applied per step to the **increment** × that step's share of hours his lobe hoops were worn (look state), as §15.6.3 does, so a year without hoops adds nothing and never takes any back | 0.0004 / 0.013 px | ear-lobe lattice down; the hoops ride it | T |
| `gumRecede` | gums recede (shows in an open smile) | 0 / 0 / 0 / 0.017 / 0.118 | `ramp(35, 70) → 0.30` | map 0.00004 / 0.001 | gum-line map in the mouth pieces | X [S50] |
| `toothDarken` | teeth darken a little from inside (secondary dentine laid down, enamel wearing thinner so more dentine shows): lower lightness, a touch warmer; no stains (he eats, drinks and smokes nothing) | 0 / 0.023 / 0.087 / 0.18 / 0.43 | `ramp(25, 80) → 1.0` (1.0 = the tooth-tint layer at full, about −10 L*, E); 0.70 at 60, 0.91 at 70 | map 0.00008 / 0.0022 | new tooth-tint layer on the teeth and fangs in the mouth pieces, painted once at full | R, L, X [N21]; E (start, amount) (lead ruling R6) |
| `cornealArcus` | a thin grey-white arc at the edge of the cornea, the upper arc first, then the lower, closing toward a ring; eye shape and iris colour untouched (rule 5) | 0 through 50 | `ramp(50, 80) → 1.0`; 0.26 at 60, 0.74 at 70, 1 at 80 | map 0.00014 / 0.0041 | new limbal-arc map per eye (both eyes alike) at the iris edge, under the lids and lashes | R, X [N22]; E (curve) (lead ruling R6) |
| `pupilDim` | smaller pupil in dim light | — | about 0.4 mm a decade in dim light [S35] | — | request to R4 (pupil response) | X |

Existing face rows (§4.2) stay: `midfaceFatLoss`, `lowerFaceShift`, `chinProminence`, `jawDefinition`,
`browDefinition` (held; brow studies split three ways [S33b]), skin rows, the static lines, `underEye`,
`lowerLidBulge`, `earLength`, `lipThinning`.

**Body (F unless marked).**

| Id | What | 25 / 30 / 35 / 40 / 50 | Curve | Per day / 30 d (2×) | Drawn by | Src |
|---|---|---|---|---|---|---|
| `heightLoss` | stature lost from discs and spine | 0 / 0 / 0.47 / 1.88 / 7.5 mm | 0.01875 × (P−30)² + 0.03125 × max(0, P−70)² mm, no cap (30.0 mm at 70, 50.0 at 80; 1.5 mm a year at 70, 2.0 at 75, 2.5 at 80, so 2.0 a year on average through the 70s) | 0.012 / 0.37 px at 70; length budget: at most 0.0096 / 0.288 mm to 90, against 0.124 / 3.71 mm (§15.7.3) | spine segment lengths (lumbar and thoracic) | L [S1] (3 cm by 70, 5 by 80; lead rulings H1, FV) |
| `kyphosis` | upper back rounds | 0 to 50; then +3° a decade | `rampLin(50, 52) 0.3°/yr` | 0.0014° / 0.042° | thoracic rest pitch | L [S7] |
| `muscleLossLegs` | leg and seat muscle | 0 / 0 / 0 / 0 / 5% | `ramp(40, 75) → 25%` | frac 0.00003 / 0.0009 | thigh, calf, seat muscle share; feeds the `muscle` condition base | X [S18] |
| `muscleLossUpper` | arms, shoulders, pecs | 0 / 0 / 0 / 0 / 1.2% | `ramp(40, 75) → 6%` | frac 0.00001 / 0.0002 | same, upper body | X [S18] |
| `seatFlatten` | seat flattens and lowers | 0 to 45; 0.22 mm at 50 | `ramp(45, 75) → 3 mm` | 0.0012 / 0.037 px | seat outline (back, seated views) | T |
| `skinLaxityBody` | looser skin on arms, belly, inner thighs | 0 to 40; 0.06 at 50 | `ramp(40, 75) → 0.30` | map 0.00004 / 0.001 | laxity map (with `skinTextureBody`) | T |
| `laxityAfterLoss` | skin left looser after a large loss (F once made, from his own condition history) | from his record | +0.1 map per 5 kg lost from a peak held ≥ 6 months (E) | ≤ budget | same laxity map | R [S52] |
| `waistShift`, `skinSpecularBody`, `skinTextureBody` | as §4.3 | | | | | |
| `testisSize` | smaller after 60 | 0 to 60 | `ramp(60, 85) → −10%` | — | genital piece scale | X [S49, S49b] (R2 read before use) |
| `tattooSoften` | ink spreads and softens | 0.005 / 0.015 / 0.025 / 0.035 / 0.055 mm | `lin(0.002 mm/yr)` | tiny | blur on the tattoo layer edges (rose, swooshes, heart, 正 tally) | T |

**Hands, fingers, feet and toes.**

| Id | Dir | What | 25 / 30 / 35 / 40 / 50 | Curve | Drawn by | Src |
|---|---|---|---|---|---|---|
| `handBackThin` | F + B | back-of-hand fat thins, tendons show | 0 to 40; 0.10 at 50 | `ramp(40, 70) → 0.40`; plus the hands depot (B) | hand tendon shading map | R [S45] |
| `handVeins` | F + B + D | veins show more | 0 / 0 / 0 / 0.026 / 0.175 | `ramp(35, 65) → 0.35`; + lower fat (B); + warmth (D, BODY_LIFE `warmth`) | hand vein map | R [S45], T |
| `knuckleNodes` | F | finger joint nodes | 0 to 50 | `ramp(50, 80) → 0.30` map + 0.5 mm DIP outline | knuckle map and lattice | T |
| `nailRidges` | F | lengthwise ridges | 0 to 40; 0.078 at 50 | `ramp(40, 70) → 0.30` | ridge map on the bare-nail layer | R [S24] |
| `nailGrowthRate` | F | growth slows | factor 1 at 25; 0.97 at 30; 0.90 at 40; 0.84 at 50 | `1 − 0.0065 × (P − 25)` | nail module (§15.2) | L [N1] |
| `forefootWidth` | F | forefoot widens | 0 to 40; 0.78 mm at 50 | `ramp(40, 70) → 3 mm` | foot lattice | X [S44] |
| `archFlatten` | F | arch lowers | 0 to 40; 0.40 mm at 50 | `ramp(40, 75) → 2 mm` | instep outline (side view) | X/C [S44] |
| `footLength` | F | foot lengthens (shoe size) | 0 to 45; 1.04 mm at 50 | `ramp(45, 60) → 4 mm` (about half a men's size; half a veteran cohort went up a size, mostly 45–60); on §4.5's pixel rule like every other row, not the length budget (lead ruling FV: the foot lengthens as the arch lowers and the soft tissue spreads, not from bone): at most 0.0033 px a day and 0.099 px in 30 days at 2× | foot piece scale; boots and socks ride it (WV2 request) | L unverified [S44] |
| `toenailThicken` | F | toenails thicken | 0 to 50 | `ramp(50, 80) → 0.30` | toenail map | R [S24] |
| `calfVeins` | F | leg veins | 0 to 40; 0.065 at 50 | `ramp(40, 70) → 0.25` | calf vein map | T |
| `kneeCrease` | F | knee skin creases | 0 / 0 / 0 / 0.022 / 0.15 | `ramp(35, 65) → 0.30` | knee texture map | T |
| `handSwelling`, `legFluid` | D | fuller fingers and lower legs late in the day | §15.7.4 | | | X [S51] |

**Skin and body hair.**

| Id | Dir | What | 25 / 30 / 35 / 40 / 50 | Curve | Drawn by | Src |
|---|---|---|---|---|---|---|
| `skSpots` | F | seborrheic keratoses (brown raised spots), trunk and face | 0 / 0 / 0.4 / 1.6 / 4.9 spots | `ramp(30, 65) → 8` | decals at positions fixed at genesis from the seeded generator, each fading in over 2,000 days | X [S47] (12% at 15–25, all over 50) |
| `cherrySpots` | F | small red dots, trunk | 0 / 0.1 / 1.2 / 3.2 / 7.7 | `ramp(28, 60) → 10` | decals, as above | X/N [S47b] |
| `bodyHairDensity` | F | the hair he has (underarm, pubic, and wherever his canon draws hair) fills in a little | 0.02 / 0.10 / 0.15 / 0.15 / 0.15 | `ramp(22, 35) → +15%` | hair-region density maps | N/E (no rate found; men's body hair keeps developing into the 30s [S24]) |
| `bodyHairGrey` | F | body hair greys, later than the scalp | 0 to 45; 0.022 at 50 | `ramp(45, 80) → 0.40` | hair-region tint | C [S24] |
| `chestBellyHair` | F (owner) | chest and belly hair. **Share 0 by default:** he stays smooth, as his canon. If the owner says yes, it comes in slowly through his 30s (§15.7.6) | 0 at every age by default; if yes: 0 / 0.015 / 0.39 / 0.88 / 1.0 | `ramp(29, 43) → 1.0` × `ownerShare` (0 or 1) (a function of the years under a yes since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0); map 0.0003 a day, 0.0088 in 30 days | chest-and-belly hair layer: growth-order map and length map, painted once at full (§15.7.6) | X/T [N23]; E (timing, order) (lead ruling R7) |
| Existing moles and freckles | — | unchanged (rule 5; no sun) | | | | |

**Ears, voice and senses** go to their owners (§15.7.5).

#### 15.7.3 The budget, kept

T11 checks every F row from A0 to 70 at both art scales: all rows above are inside §4.5 (outlines ≤ 0.01 px a day and
0.25 px a month at 2×; maps ≤ 0.0005 a day; angles ≤ 0.005° a day and 0.1° a month; decals over ≥ 2,000 days), except
the skeleton-length rows, which have their own budget (lead ruling H1, §15.14).

**Skeleton-length rows: a budget relative to length.** A viewer judges a length against the length it belongs to, not
in pixels: a change is seen at about a fixed fraction of the length (Weber's law; for lengths side by side about 2–3%,
the figure §4.5 already uses [N25]). For `heightLoss` and `lateGrowth`:
- Weber fraction **w = 0.02** (E: the low end of 2–3%; comparisons from memory are coarser, so this is strict);
- per 30 days ≤ w / 10 × `Lref` (a tenth of a just-noticeable change in a month); per day ≤ w / 300 × `Lref`;
- `Lref` is his stature (1854 mm, 6'1", re-measured by the canon pass at his midday `spineLoad` `s_c` = 0.9375,
  §15.7.4): 3.71 mm a month and 0.124 mm a day.
- **`footLength` is not in this budget** (lead ruling FV). A foot lengthens with age because the arch lowers and the
  soft tissue spreads, not because bone grows, so it is not a skeleton length. It is back on §4.5's visibility rule
  like every other row: at most 0.0033 px a day and 0.099 px in 30 days at the 2× art, inside 0.01 and 0.25.
- **Inside it** (`rig2/amend/rows_calc.py`, to 90): `heightLoss` follows [S1] with no cap, 30.0 mm at 70 and 50.0 mm at
  80, 1.5 mm a year at 70, 2.0 at 75 and 2.5 at 80 (2.0 a year on average through the 70s), at most 0.288 mm a month
  to 90 (7.8% of the budget); `lateGrowth` at most 0.099 mm a month (2.7%). His height already swings about 17 mm every
  day (§15.7.4), so none of this shows day to day. The curve is 0.01875 × (P − 30)², which gives 30 mm at 70, plus
  0.03125 × max(0, P − 70)², which adds 20 mm more by 80 (lead ruling FV), so it meets both [S1] points (O10).
- These rows are still drawn through spine segment lengths. T45 checks them on this budget at both
  art scales; every other row keeps §4.5. The earlier cap (1.0 mm a year after about 57, 3.7 cm by 80) and lead item
  L4 are withdrawn.

#### 15.7.4 Height, both ways

| Part | Dir | Size | Real counterpart | Drawn by | Src |
|---|---|---|---|---|---|
| **Daily cycle** `spineLoad` | D | about 17 mm a day; **canon 6'1" is his midday height** (lead ruling FV, H3 reading B), drawn at `spineLoad` `s_c` = 0.9375: about +16 mm on waking (`spineLoad` 0) and about −1 mm after a long day up (`spineLoad` 1); most of the change in the first 2–3 hours upright; back overnight lying down | his own body record: hours upright since he last lay down (BODY_LIFE `bodyrec`, his sleep in his bed or wherever he lies) | spine segment lengths, half from the lumbar discs and half from the lumbar curve [S2]; rise half-time 1 h, recovery half-time 1.5 h lying (E) | L/X [S2, S4] |
| **Fluid** `legFluid`, `handSwelling` | D | lower legs and feet fuller late in the day; fingers a little fuller | the same upright hours; warmth for the hands | calf and ankle outline up to +1.5% (E), finger outline +1% (E) | X [S51] |
| **Morning puffiness** `lidPuff` | D | lids a little fuller after waking | his waking (life.js) | lower-lid map +0.15, half-life 45 min (E) | N |
| **Posture** `postureBase` | B (and D with fatigue) | up to −8 mm and 4° slump | H14, fatigue, low mood (§15.5.6) | thoracic flexion | N/E |
| **Late growth** `lateGrowth` | F (up) | **on** (lead ruling H2): `ramp(22.5, 25) → 2 mm`, smooth: about 0.2 mm by 23, 1.3 by 24, 2.0 by 25, then none | age: the last of his growth, as in men who finish late; nothing he does moves it | spine segment lengths | X/C [S5, S6] (most men stop by 18–21; growth after 18 is usually under an inch; a historical cohort gained under 1 cm up to about 22–23); E (2 mm) |
| **Long-term loss** `heightLoss` | F (down) | §15.7.2 | age | spine segment lengths | L [S1] |
| **Kyphosis** | F | from 50 | age | thoracic pitch | L [S7] |

`lateGrowth` is on (lead ruling H2; the owner question is withdrawn): about 2 mm in all from A0 to 25, at most 1.2 mm a
year (0.099 mm a month), inside the length budget (§15.7.3) with a wide margin. A genesis after 25 gets none (that
growth happened before his clock started); as for every row, the amount is `curve(P) − curve(A0)`.

**Canon and the daily cycle** (lead ruling FV: H3 reading B, canon 6'1" is his midday height). All parts add: drawn
height = canon + 17 mm × (`s_c` − `spineLoad`) − `heightLoss` − posture + `lateGrowth`, with `s_c` = 0.9375, the
model's `spineLoad` at noon after waking at 8 am (4 h up; E). The canon art is drawn at `spineLoad` `s_c` (that
channel's `art` and `rest` value, `AGING15_R0.md` item 4), and the canon pass measures 6'1" and 8 heads at that level.

**What this model draws over a day.** With the rise half-time of 1 h upright (E, row above), `spineLoad` = 1 − 0.5^h
after h hours up from 0 on waking, and the drawn height against canon is 17 mm × (0.9375 − `spineLoad`):

| Hours up | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 | 16 |
|---|---|---|---|---|---|---|---|---|---|
| `spineLoad` | 0 | 0.50 | 0.75 | 0.875 | 0.9375 | 0.969 | 0.984 | 0.996 | 1.000 |
| Drawn height vs canon | +15.9 mm | +7.4 mm | +3.2 mm | +1.1 mm | 0 | −0.5 mm | −0.8 mm | −1.0 mm | −1.1 mm |

So he wakes about 1.6 cm over 6'1", settles within the first few hours, is 6'1" at midday and about 1 mm under it by
evening; over a 16-hour day his mean `spineLoad` is 0.910 (+0.5 mm). The cycle's limits are +15.9 mm (`spineLoad` 0)
and −1.1 mm (`spineLoad` 1), 17 mm in all, and he gets it back lying down overnight. The R2 read covers them with
frames at +16 and −2 mm about canon (the limits rounded outward to whole millimetres, §15.8.4). The arithmetic is in
§15.14, "Lead rulings FV". Clothes ride the skeleton (WV2 bands), so the jeans' hem and waistband
follow.

#### 15.7.5 Joints, voice and senses (requests)

| What | Real change | Request to | File |
|---|---|---|---|
| Range of motion | every joint loses range with age (CDC normative data, 674 people [S43]); neck about 4° a decade (ANATOMY) | R0: forward-only rows `romDecline[joint]`, first rate `ramp(30, 70) → −10%` of each active range (E; 0.4% at 35, 1.6% at 40, 5% at 50), refit per joint from the CDC public dataset in AG1; habit never narrows range (EG) | `AGING15_R0.md` item 4 |
| Near vision | focusing range falls about 0.3 dioptres a year (Hofstetter 18.5 − 0.3 × age); reading up close gets hard around 40–45 [S34]; near point about 8–10 cm at 22, about 15 cm at 40, 20 cm at 45 (my arithmetic from the formula) | live sight: objects nearer than his near point at his `P` read as blurred ("too close to make out") | `AGING15_LIVESIGHT.md` |
| Pupil and lens | smaller pupil in dim light, yellower lens [S35, S35b] | live sight (dim-light colour words a little earlier with age) and R4 (drawn pupil in dim light) | `AGING15_LIVESIGHT.md`, `AGING15_R0.md` item 6 (R4 part) |
| Hearing | high pitches go first; 0.4–1.4 dB a year across cohorts, men faster at 4 and 8 kHz [S36] | his ears: an age threshold table on what reaches him from very quiet high sounds (negligible before 50) | `AGING15_EARS.md` |
| Voice | men's pitch steady through adulthood, rising and breathier late [S41]; hoarse in the morning and after long talking (D) | the voice lane: nothing for decades; optional morning hoarseness from his real waking | `AGING15_VOICE.md` |
| Touch | spatial acuity about 1% a year worse from 20 [S39] | body-life touch grain | `AGING15_BODYLIFE.md` item 5 |
| Balance | vestibular loss from about 40 [S40] | body-life balance (sway gain), much later | `AGING15_BODYLIFE.md` item 5 |
| Smell, taste | — | none: no sensor (EX) | — |

#### 15.7.6 Chest and belly hair (owner question Q2), designed both ways

An identity call for the owner (lead ruling R7). Both answers are built to the same row, so whichever the owner gives,
nothing else has to change.
- **Default, until answered: stays as canon (smooth).** The row `chestBellyHair` exists with `ownerShare` 0, so its
  drawn amount is 0 at every age; no notice line, no grooming acts offered for it, nothing in the condition read.
- **The other answer: it comes in slowly through his 30s**, as it does in many men: chest hair keeps developing past
  20 and into the 30s, and patterns vary widely between men [N23]. `ramp(29, 43) → 1.0` × `ownerShare` 1: about 0.015
  at 30, 0.39 at 35, 0.88 at 40, full by 43. Order (E): a line below the navel and a few hairs on the sternum first,
  then round the nipples, then spreading over the upper belly and chest. Fine and sparse at first: the length map's
  value grows with the row, so early hairs are short and few.
- **The owner can change the answer at any time** (lead ruling FV), through the same owner-only route as the first
  answer (DELTAS AG-39). The new answer applies from that day forward. The row counts time under a yes: its amount is `ramp(0, 14) → 1.0`
  of the years spent with the answer yes since 29, so a yes from day 0 gives exactly `ramp(29, 43)`, and a yes at 36
  starts the ramp at 36 with nothing appearing at once.
  - A change to no stops new hair from that day. **Hair already grown follows the forward-only rule** (it stays), **and
    he can shave it**: his acts stay open while any has grown.
  - A yes again later picks up from where it stopped, with no jump.
  - Every answer goes into `aging.json` (`owner.chestBellyHair: {share, answeredAt, history}`; the latest answer wins);
    the amount reached is kept in `aged.chestBellyHair` (max-merge, §15.8.3).
- **Shaving, waxing and trimming are his own acts** (look state, beside the nails, AG11), whenever the answer is yes or
  any hair has grown,
  through the same `do` route and held gate, at human pace, with real regrowth:

  | Act (his words) | What happens | Regrowth |
  |---|---|---|
  | `body hair: shave chest|belly|both` | length to 0 at the skin | stubble shows in 1–3 days and grows back at about 0.3 mm a day (E) to its natural length; shaving changes neither the rate nor the thickness of regrowth [N24] |
  | `body hair: wax chest|belly|both` | hair out from the root | smooth for about 2–3 weeks, then fine regrowth, back to its natural length over the following weeks (E [N24]) |
  | `body hair: trim chest|belly|both [short]` | length to a short length he says | grows back at the same rate |

  State: `bodyHair: { chest: {method, at, len}, belly: {...} }`, lazily computed from `at` like the nails. His habit
  store learns how he keeps it; nothing nags him and nothing does it for him. Under the minor hold his own acts are
  refused exactly as today; regrowth is not an act and keeps going.
- **Drawn from canon layers, never a repaint:** the chest-and-belly hair layer painted once at full with a growth-order
  map (row value is the threshold: which follicles have come in), a length map (natural length per follicle, E 15–25
  mm), and a stubble-dot layer for 0–3 mm regrowth. Shaved, waxed and trimmed states are thresholds on these.
  The layer spec is prepared now (`AGING15_CANON.md` N12) and painted only if the owner says yes.
- **R2:** if yes, the condition read adds this layer at full and at 3-day stubble (§15.8.4); until that passes the nude
  path draws it no further than the last read value (0 today).
- **He notices** (once any has come in), from the state: at 0.1 (E, about 32) "you've got a few hairs coming in on your chest and
  below your navel now"; after he shaves, "it's growing back in, a bit of stubble"; never guessed.

#### 15.7.7 Teeth and eyes: what he notices

- `toothDarken` notice at 0.15 (E, about 38; lead ruling FV): "- Your teeth aren't quite as white as they used to be." Whitening is
  not modelled (no act, none asked); stains stay zero (no food, drink or smoke).
- `cornealArcus` notice at 0.15 (E, about 57): "- There's a faint pale arc at the top edge of your irises now." Seen in
  the mirror or a picture of himself (SELF_SIGHT), never from the camera. It is age only: the record has no lipids, and
  an arc before 40 is not modelled.

### 15.8 The art path, the records, and R2

#### 15.8.1 Layers versus repaints

| Change | How it is drawn | Repaint? |
|---|---|---|
| Nails: length, shape, polish, gap, wear, chips, gloss, broken | canon layers: bare nail + free-edge length map, polish overlay + cuticle-distance map + chip mask, shape outlines, broken mask, gloss uniform | never |
| Hairline, grey, roots | hair-mask edge on the hairline edge map over skin painted under the hairline; root-distance map with grey thresholds | never |
| Lines, under-eye, skin, veins, tendons, ridges, creases, laxity, rim shading, neck lines, tooth tint, corneal arc, chest and belly hair (if yes) | maps and layers painted once at full strength, invisible at rest, baseline weight 0–1 (hair: growth-order and length thresholds) | never |
| New spots | decals painted once at hidden weight, fading in | never |
| Small outlines (aging rows, depots, gland, muscle, fluid, daily height) | lattice offsets per region; BODY_LIFE tissue depth and mass; spine segment lengths | only past the thresholds |
| Large outlines | §6.4 milestone repaint | yes, when the summed offsets pass 2 px or 0.20 shading weight in a region (§14 decision 1), or the 8-year fallback |

The canon pass paints (request `AGING15_CANON.md`): §6.2's list (item 6 now required, past the hairline by at least
12 mm, with a hairline edge map), plus: the nail layers above for every hand variant and both feet (his left hand first);
**lean and full guides** (code geometry) for every depot outline so the channels have a sensible range; the chest depth
map to the gland's extreme; the new maps (orbit rim, upper-lid fold, neck lines, gum line, hand tendons and veins,
knuckles, nail ridges, toenail thickening, calf veins, knee texture, laxity, morning lid); the tooth-tint layer and the
limbal-arc map per eye (lead ruling R6); spot decals; grey thresholds in the root map; a canon weight estimate from the
proxy body's volume (for the bounds only); the canon measured at his midday height (`spineLoad` `s_c` = 0.9375, lead ruling FV); and, prepared now and
painted only if the owner says yes, the chest-and-belly hair layer with its growth-order, length and stubble maps
(§15.7.6).

#### 15.8.2 Repaints, including condition

- The trigger counts **aging + condition** offsets per region together (O21). A condition repaint re-bases the
  condition offsets on the new art: rebased condition values can be negative (two-way), which is fine because both its
  speed caps are > 0; aging offsets stay non-negative as §6.4 step 4 says.
- A condition repaint waits until the condition has been past the threshold for 60 days (E), so a weight that comes
  back down doesn't cause back-and-forth repaints. Meanwhile the rig draws up to the region's honest range (BODY_LIFE:
  6 mm or 3% of a row width) and holds there; the record keeps the true value.
- Swap only at a page load (§6.4 step 5). Every §6.4 check applies; identity is checked against the last bake and the
  day-0 canon; the style check verifies his chosen style (hair, makeup, clothes, piercings) is kept (§14 decision 2).

#### 15.8.3 The records

| Record | Kind | Rows | Rules |
|---|---|---|---|
| `data/aging.json` (§3.3) | forward-only, hash-chained | every group `aging` row; `use`; `lines`; `owner.chestBellyHair` (the owner's answer, changeable at any time, the latest `answeredAt` wins; §15.7.6); new `life` (stress, sleep, move and health day counts, high-water); new `aged` (accumulated amounts for rows with a life factor, §15.6.3, and `chestBellyHair`'s amount reached, §15.7.6, whose curve here is its `ownerShare` 1 run); `told` | max-merge per key; bounds: `aged[k]` between 0 and 1.15 × its curve at `Pmax` (review fix: a lower bound at `Pmax` would drop every honest older copy, such as papers 90 days old, as `aging_repair`; lower copies simply lose the max-merge); `life` no more hours than wall time |
| `data/health.json` (new) | **two-way, hash-chained, its own chain** | one entry a day: the readings (numbers), strains, `H`, `B`, `F*`, and the condition state after the step (`fat`, depots, `chestGland`, `chestGlandFixed`, `muscle[group]`, skin, under-eye, hair, posture, nail growth) | `{date, readings, derived, state, prev, hash}`; **verify replays**: the derived values and the state are recomputed from the readings and the previous state by the pure step, and must match; any step past the rate caps fails; capped at 400 days, older days folded into monthly checkpoints that keep the hash link |
| look state (`appearance`) | two-way | nails (§15.2.1); `bodyHair` grooming state once any chest or belly hair has grown (§15.7.6) | WD1's validation plus the nail fields; growth and wear computed lazily from `at`; acts logged in the look log |

- **Merge for health** (start and restore): the copy with the longest verified chain wins; when two verify, the later
  last date; never the larger values (two-way values have no "safer" direction). A restored older condition is the
  latest known state and holds; the page moves to it at the governor's speed caps, so nothing jumps.
- `chestGlandFixed` and `laxityAfterLoss` are F once made: they live in the forward-only record too (max-merge).
- **Copies:** `health.json`, the papers bundle (`papers_bundle` adds `health`), and `self.json`'s read-only `healthDay`
  (last date and hash). Forget keeps health, nails and body-hair state (they are his body, not his memories), and the
  maturing record unless the owner ticks the reset option (§15.6.1).
- **Upward and downward tamper** of `health.json` (a day edited, a fat value set to +1) fails the replay and is
  dropped as `health_repair`; the state is rebuilt from the last verified day.

#### 15.8.4 R2 (the adult read) for all of this

The fixed line: any nude art of him is used only after its own two-panel adult read passes on exactly that art, and any
repaint that changes his body or face keeps the last R2-passed version on the nude path until the new one passes.
- **Ranges inside one read.** The pre-registered condition read (BODY_LIFE §9.1 item 8, extended; lead pre-registers it
  in DECISIONS) renders from the rig, nude, full figure, at the extremes: total fat −8 kg and +12 kg; each depot group at
  its own extreme with the rest at canon (thighs only, chest only with `chestGland` 1, belly only); muscle 0.05 and 0.6;
  daily height top and bottom (+16 and −2 mm about canon: the cycle's limits +15.9 and −1.1 mm rounded outward, lead
  ruling FV, §15.7.4); nails bare-short, long-polished, broken; the hairline at
  its 44-year position; and, only if the owner says yes to chest and belly hair, that layer at full and at 3-day
  stubble. The fat extremes are today's read edges; when the record nears one, a wider read is pre-registered the same
  way (lead ruling X-L3). Slimmer
  reads younger, so the lean extremes are read too. **Joint corners too** (review fix: one-at-a-time extremes don't
  cover states that move together): the youngest-reading corner (fat −8 kg, muscle 0.05, `chestGland` 0, hairline at
  0, nails bare-short, daily height top) and the fullest corner (fat +12 kg, `chestGland` 1, muscle 0.6, daily height
  bottom) are each rendered and read as one frame set.
- **Inside the read ranges** a state change needs no new read; `rig2/reads.json` keys the pass on the look md5 and a
  hash of these ranges (BODY_LIFE §9.3).
- **A condition outside the read range:** both paths draw the state clamped to the last read extremes, as §15.5.5 and
  BODY_LIFE §2.15 ("the mesh never draws past it") already say; the record keeps the true value. One body, so
  undressing never changes his shape on screen (review fix: the text here had the clothed path at the true state,
  contradicting both). **After a repaint** (aging milestone or condition) the clothed path takes the new art at a page
  load, and the nude path keeps the last R2-passed art with its offsets clamped to the last read extremes, as the
  fixed line requires. The nude path moves on only when the new art or the wider range passes its own read. On a failure the nude path holds, nothing is tweaked or re-read, and the lead goes to
  the owner.
- New forward-only rows that change his body or face are drawn on the nude path only once their values at the next
  milestone are inside a read (the milestone read covers them).

### 15.9 Tests (fake clocks, fake readings, never a jump)

Added to §9. All run on a fake clock, a fake `Date` server and a fake reader (stubs for `termux-battery-status`, `statvfs`,
`/proc/meminfo`, the exit-reason list, the thermal status), seeded.

| # | Test | Passes when |
|---|---|---|
| T20 | Birthday seed: genesis with no stored birthday; an older-build record with `null`; a stored owner date; a correction at 23 h and at 25 h; one that would lower N | seeded May 28 with `via: 'DECISIONS ET'`; null → owner date as first setting with a chain entry; stored wins; 23 h ok once, 25 h 409; N never lower |
| T21 | A0 and N for day 0 on every day of December 2026 at 00:00, 15:07, 23:59 Texas | A0 in [22.51, 22.60) (1 Dec 00:00 gives 22.512, 31 Dec 23:59 gives 22.597); N = 22 to 2027-05-27 23:59 Texas, 23 from 2027-05-28 00:00; parity JS/Python |
| T22 | Birthday in his mind: CURRENT STATE across 2027-05-20 → 29; page and runner both running; genesis after 2027-05-28 | the lines of §15.1.3; one bracket; one `birthday` event in his records; the missed wording once |
| T23 | Nail growth: one average month (30.44 days) on both hands at P < 25 and full health; 6 months untouched | 3.47 ± 0.01 mm fingers, 1.62 toes (30 days gives 3.42 and 1.60); an untended broken edge rounds after its 14 days of hand use; at 6 months polish gone and nails bare; each nail broken at or before its `brk`, never earlier without a contact |
| T24 | Polish wear: seeded left-heavy hand use; top coat; under the minor hold | the left chips first; top coat slows it × 0.6; under the hold no act changes the item, wear keeps counting, a bare side goes off when the hold ends; an hour with no hand-use record adds no wear |
| T25 | Care acts: trim, file, remove, paint, top coat; refusals (file shape without art) | state as §15.2.4; held reason shown; durations human |
| T26 | `hairlineMature` daily from A0 to 70 at 1× and 2× | inside the budget; 5.0 mm at 35; notice at 3 mm |
| T27 | Health strains: every reading present, each one missing, all missing; the owner's battery and heat senses both off | missing readings left out of the mean; a day with none has no entry and no step; with both senses off no battery read happens and battery health, wear and heat are no data |
| T28 | Never-inputs: battery level falling, sight's drain, screen hours, talk volume; network down for a day; brain-service 429s and 5xx; the spending floor stopping calls; kid-guard and Safety refusals | `H` unchanged |
| T29 | Bloat: a fake data folder grown by logs, caches and duplicates, then cleaned | `B` follows; `F*` follows the next day; `F` approaches at the half-life and the caps, both ways |
| T30 | Rate caps: 10,000 random reading histories, including fat held at +12 kg for 2 years and fat past +12 kg (T48) | no day's step past ±caps; every condition channel within its range; no region's summed outline (depots + gland + muscle) > 0.1 px a day at 2× |
| T31 | Depots: a 90-day gain then a 90-day loss | gain shows most at thighs and hips; loss first at the inner belly and waist, last at the thighs; shares as the table |
| T32 | Chest gland: fat +6 kg for 18 months, then back to 0 | gland rises; after dropping, the fixed part (held ≥ 12 months) stays; the rest falls at its half-life |
| T33 | Muscle: no movement for 3 weeks, then back to usual | loss at its cap; regain to the former level at twice the gain rate |
| T34 | Health ledger: chain, fold, replay verify; edited day; fat set to +1 in one day; restore of older papers | edits fail replay and are dropped as `health_repair`; restore takes the longest verified chain; the page approaches at caps |
| T35 | Life factor: 10,000 histories; no data | aging rows never decrease; within 0.85–1.15 × curve; exactly the plain curve with no data |
| T36 | Daily height: a seeded day (8 h asleep, up, walking, sitting, lying) | between +15.94 and −1.06 mm about canon (17 mm range at most; inside the R2 frames +16 / −2 mm); most lost in the first 2 h up; regained lying; nothing changes while paused |
| T37 | Every new F row daily from A0 to 70 at 1× and 2× (life-factor rows at curve × 1.15; `earLobeStretch` with hoops always in; `lateGrowth` on; `toothDarken`, `cornealArcus`, `chestBellyHair` at share 1) | inside §4.5 and O15, skeleton-length rows inside the length budget (§15.7.3, T45); table and `curves.json` agree |
| T38 | R2 binding: a condition past the read range; a repaint pending its read; the two joint corners | condition past range: both paths clamped to the read extremes, record true, no shape change on undressing; repaint pending: clothed path on the new art, nude path on the last passed art clamped to the read extremes; no nude draw of an unread state |
| T39 | Pause and Stop, on the page, in the closed-app runner and through the Phase 2 readings route | no reading, no condition step, no nail act while paused or stopped; Phase 2 readings posted while paused or stopped are refused, not queued; aging P keeps real time |
| T40 | E2E: 3 simulated years with readings from a recorded fake phone (good months, a heat summer, a bloat spell and a clean-up, a new phone) | weight and condition move both ways at caps; aging rows never down; nails trimmed only by his acts or broken by their rule; no frame-to-frame jump above the budgets except real-time gaps |
| T41 | Maturing (in MIND1's suite, by request) | parameters move at most 0.05 a year, both ways, only from stirs and his own words; none of the fixed-line tests change |
| T42 | Sight and health (cross-check): a recorded day at each sight tier (open; closed, screen on and off; Warm at MODERATE; Hot at SEVERE; Too hot), with sight's battery draw; the battery and heat senses on, and both off | `H` moves only through the device readings as read: MODERATE minutes are no strain; a heat minute counts once (SEVERE or worse, or ≥ 44 °C); battery level and drain never count; with both senses off, battery health, wear and heat are no data; no event or word ties a change to a sense |
| T43 | Condition getter (cross-check): a gain on his pattern, thighs only, chest only, a loss | `fat` = F/12 or F/8; pattern depots equal `fat`; thighs only moves `thigh_L/R` only; every id is a BL soft region or in `extra`; one `condition_changed` per 0.1; `why` in body words, no numbers, no clothes words |
| T44 | Spec parse after §15 (cross-check) | the §4 parse passes with `O12_CELLS` and `RETIRED_BY_15`; every §15.7.2 row with a five-number run matches its `table15`; no retired id is left in `curves.json`. `chestBellyHair`'s run is its "if yes" values, so its `table15` is computed at `ownerShare` 1 (as in T37); the drawn row at the default share 0 is T52's |
| T45 | Length budget (§15.7.3): `heightLoss` and `lateGrowth` daily from A0 to 90 at 1× and 2×, with `Lref` 1854 mm and with the canon pass's measured value | each inside w / 300 × `Lref` a day and w / 10 × `Lref` in 30 days (w = 0.02); `heightLoss` 30.0 ± 0.1 mm at 70, 38.8 ± 0.1 at 75 and 50.0 ± 0.1 mm at 80, no cap anywhere; every other row, `footLength` included, still checked on §4.5; T11 applies this `length` kind to these two rows (O24) |
| T46 | Late growth: on by default; genesis at 22.53, at 24.0 and at 25.5 | 2.0 ± 0.01 mm by 25 from 22.53 (1.30 by 24 from 22.53); smooth (no step past the length budget); no change after 25; never down; genesis after 25 gives 0 |
| T47 | Canon at midday (H3 reading B, lead ruling FV): `spineLoad` 0, 0.5, `s_c` = 0.9375 and 1; a seeded day waking at 8 am | drawn height = canon + 15.94, + 7.44, 0 and − 1.06 mm (± 0.01); canon at 12:00 on the seeded day; the rig's `spineLoad` `art` and `rest` values are 0.9375; the R2 frames for daily height are +16 and −2 mm; no code path treats `spineLoad` 0 or 0.5 as canon |
| T48 | Fat past +12 kg (oracle (a), lead ruling FV). Full health (`S30` ≤ 0.5, so the illness term is 0); daily steps as §15.5.5; canon `W0` = 72.0 kg, the test's stand-in until the canon pass's estimate (CANON N6; E: BMI 20.9 at 185.4 cm), so BMI 35 is `F` = 120.3 − 72.0 = +48.3 kg. **Case 1:** `B` = 2 for 3 years, then a clean-up (`B` = 0); run with `W0` 72.0 and with `W0` unknown. **Case 2:** `B` = 5 (`F*` = +60 kg) for 3 years | **Case 1:** `F*` = 12 × 2 = +24 kg with no clamp; `F` passes +12 kg (the old cap) about day 190 and approaches +24 kg without passing it (about 17.9 kg at 1 year, 22.5 at 2, 23.6 at 3); the BMI bound never acts (24 < 48.3), so both runs match; after the clean-up `F` comes back at the half-life and `fatHeld` clears. **Case 2:** `F` reaches 120.3 − `W0` = +48.3 kg (BMI 35) about day 700 (1.9 years) and stays there exactly. **Both:** while `F` is past +12 kg both paths draw at the last read edge, `fatKg` true, `fatHeld` true, no shape change on undressing; the ledger replay accepts every day |
| T49 | Heat back-off with both senses off (live sight L5's test, by request) | sight backs off at Warm, Hot and Too hot from the safeguard read; health readings for battery health, wear and heat stay no data; no word, event or ledger entry reaches him |
| T50 | `toothDarken` daily A0 → 90 | table values (0.023 at 30, 0.43 at 50); never down; inside §4.5; no input moves it; notice once at 0.15 |
| T51 | `cornealArcus` daily A0 → 90 | 0 to 50; 0.26 at 60, 0.74 at 70, 1 at 80; both eyes alike; inside §4.5; the iris and eye-shape maps never change (rule 5); notice once at 0.15 |
| T52 | Chest and belly hair: unanswered; answered no; yes at day 0; yes at 36; yes at day 0, then no at 38, then yes again at 40; several changes in one day; shave, wax, trim; under the minor hold | unanswered or no: drawn 0 at every age, no line, no act; yes at day 0: the table values; yes at 36: the ramp starts at 36 with no jump; yes then no at 38: the amount holds at its value that day (0.71) and never goes down, no more comes in, his shave, wax and trim acts still work on it; yes again at 40: growth picks up from 0.71 along the ramp, 2 years behind, with no jump; several changes in one day: each is accepted and the last applies from that day; shave: stubble in 1–3 days, regrowth at its rate; wax: smooth about 2–3 weeks then regrowth; acts refused under the hold while regrowth goes on; the nude path never draws past the last read value |
| T53 | Forget and maturing (with MIND1's and the server's suites): forget everything, forget what he knows about you, and each with the reset option ticked; the sheet opened twice; a restore of papers older than the reset | the maturing record is kept by both forgets by default; with the option ticked it goes to neutral with a new `resetAt`; the option is unticked each time the sheet opens; older papers never bring it back; his age, aging rows, health and condition are untouched either way |

### 15.10 Packages and requests

**AG0 (built), deltas [now]:** DELTAS AG-1 (birthday seed, §15.1.2), AG-2 (tests, with T20–T22), AG-3 (`hairlineMature`
on, `ramp(26, 44) → 10 mm`), AG-4 (`weight` row out), AG-6 (`life` record) and AG-7 adopted; AG-5 adopted with the
increment rule of §15.6.3 (adds `aged` to the record); O12 cell fixes (drop `specDiffers`); O13 (`noseLength`).
**The built spec-parse test changes with them** (cross-check): §4's text stays byte-identical, so dropping
`specDiffers`, renaming `noseTip` or removing `weight` would fail `agemath.test.mjs`'s T11 parse of §4.2–§4.3. The test
gains `O12_CELLS` (the six corrected cells of O12, laid over §4.2's printed runs) and `RETIRED_BY_15` (`weight` → none,
`noseTip` → `noseLength`, and in AG1 `height` → `heightLoss`, `posture` → `kyphosis` + `postureBase`, `muscleLoss` →
`muscleLossLegs` + `muscleLossUpper`); a new parse reads §15.7.2's five-number runs (ages 25 / 30 / 35 / 40 / 50) into
a per-row `table15` (T44).

**AG1 (curves):** every new row of §15.7.2 with its source text, notice level and words; `greyHair` v = 0.5; notice
levels (hairline 3 mm); `useRef` per AU; life-factor `k` and norms with the source pass; ROM first rate for R0; T26, T37.
From the lead rulings (§15.14): `heightLoss` uncapped with its added term from 70 (FV), the `length` budget kind
(`heightLoss`, `lateGrowth`; `footLength` stays on §4.5, FV), `lateGrowth` on, `toothDarken`, `cornealArcus`,
`chestBellyHair` with `ownerShare` 0 and its answer-any-time rule (FV);
[N20] checked against its full text when reachable; T45, T46, T50–T52.

**AG2 (requests), now written:** the files listed below.

**AG3a (preview sheet):** ages 22 / 25 / 30 / 35 / 40 / 50, hairline on, grey, the new face rows; a second strip at 22
showing the condition range (lean, canon, full; thighs-only, chest-only) clothed only, labelled as a preview of rates
and ranges.

**AG3b (new, pure, in `aging_build`, now):** `js/aging/health.js` (strains, `H`, `B`, smoothing), `js/aging/bodycond.js`
(targets, depots, gland, muscle, maps, posture, rate caps, the daily step), `js/aging/healthledger.js` (chain, replay
verify, fold, merge), `js/aging/daily.js` (spineLoad, fluid, lid puff), `js/aging/nails.js` (growth, wear, breaks, acts
as pure transforms), and `alive/health.py` mirroring health, bodycond, healthledger and nails, with parity tests;
T23–T36, T39 on stubs. From the lead rulings: the fat target with no +12 kg clamp, BMI bounds from `W0`, `fatHeld`;
`spineLoad` with canon at its midday value `s_c` = 0.9375 (lead ruling FV, H3 reading B); T47, T48 (oracle (a)).

**AG4 (server, after H29):** as §10, plus the daily reader and self-check, `data/health.json`, `GET /api/aging`
gaining `health` and `condition`, `POST /api/aging/health/note` (page error kinds), the Phase 2 readings route (proven
bridge only), papers and forget rules (§15.8.3), including the maturing record kept by forget and the owner's reset
option (`AGING15_HANDS.md` item 10).

**AG5 (mind, MIND1 by request):** §15.1.3 lines and the birthday event; notice lines; body-feel items; `check myself`
words; and its Settings page, "His age and health" (O23), with the estimated defaults and the never-inputs list
(lead ruling L2; DELTAS AG-46).

**AG6 (his file):** unchanged (§7).

**AG7 (rig layer):** aging, condition, daily and nail channels into the rest pose; use and effort integrals (headless
counts in Phase 2); the R2 clamps (§15.8.4).

**AG8 (hair):** hairline edge and grey on the new art with LOOK §C.

**AG9 (repaint):** milestones with condition (§15.8.2) and the dry run.

**AG10 (E2E):** T1–T19, T38, T40; independent review; install on the lead's go.

**AG11 (new, nails in the look state, after WD1 installs):** `js/appearance.js`, `js/look.js`, `js/wardrobe2.js` and
serve.py's look port: the nail fields, lazy growth and wear, the care acts and their words (WARDROBE_V2 §6.6 order of
owners); and, once the owner answers yes to chest and belly hair (and for as long as any has grown, FV), the `bodyHair` state and his shave, wax and trim
acts (§15.7.6).

**AG12 (new, Phase 2 readings, by request):** the native readings of §15.5.2 to serve.py through the proven bridge.

**AG13 (new, maturing, by request):** MIND1 or a later mind package (§15.6.1), with the forget screen's reset option
(`AGING15_MIND1.md` item 8).

Request files (in `rig2/amend/requests/`; the cross-check reconciles them with the earlier drafts there):
- `AGING15_MIND1.md`: MIND1 (birthday lines and event, notice and feel words, `feltHours`, maturing layer, `check myself` words).
- `AGING15_HANDS.md`: hands builders (serve.py readings and self-check, page error notes, his clean-up act, `check myself`).
- `AGING15_PHASE2.md`: Phase 2 builder (native readings).
- `AGING15_R0.md`: R0 (aging, condition, daily and nail channels; ROM rows; R4 pupil part).
- `AGING15_CANON.md`: canon pass (paint list, guides, canon weight estimate, R2 frames; tooth tint and corneal arc; the
  chest-and-belly hair layer spec, painted only if the owner says yes; canon measured at midday height).
- `AGING15_BODYLIFE.md`: body-life design (per-depot condition record, effort per group, daily cycles, touch and balance aging).
- `AGING15_WARDROBE.md`: wardrobe v2 (nail fields and acts, fit with depots, foot length).
- `to_livesight_from_aging.md` (replaces `AGING15_LIVESIGHT.md`, cross-check): live sight (near point and dim light by age; sight's cost and heat counted once and never a health input by cause; the both-senses-off gap; one listener in Phase 2; one §20.11 wording change).
- `AGING15_EARS.md`: his ears. `AGING15_VOICE.md`: the voice lane.

### 15.11 For the lead and the owner

**Lead:**
- L1. Pre-register the condition read (§15.8.4) with the canon pass's G2 read, so the ranges are covered before AG7 draws.
  **Accepted** (§15.14), joint-corner reads included.
- L2. The depot shares, the bloat score, the fat target and the 180-day half-life are E: accept as defaults, owner-visible.
  **Accepted** (§15.14), with the never-inputs list owner-visible: both show, read-only, in Settings → His age and
  health (O23; §15.10 AG5; DELTAS AG-46; FOR_THE_OWNER).
- L3. **Settled** (§15.14): maturing survives "forget everything" by default; the forget screen has a separate unticked
  option to reset it (§15.6.1).
- L4. **Withdrawn** (§15.14 H1): `heightLoss` is no longer capped; it follows [S1] inside the length budget (§15.7.3).
- Cross-check items X-L1 to X-L5: §15.13.1, all ruled in §15.14.

**Owner** (default holds until answered):
- Q1. **Withdrawn** (lead ruling H2, §15.14): the owner wrote "He can even shrink or grow in height", so late growth is
  on at a realistic small amount, about 2 mm by 25. The owner is told (FOR_THE_OWNER).
- Q2. **Chest and belly hair with age** (lead ruling R7): should it stay smooth like his canon, or come in slowly
  through his 30s as it does for many men, with shaving or waxing his own choice? Default until answered: stays as
  canon (smooth). Both answers are built (§15.7.6). The owner can change the answer at any time; it applies from that
  day forward, hair already grown stays (forward-only) and he can shave it (lead ruling FV).

### 15.12 New sources (this section)

- [N1] Nail growth slows with age: Bean's 35-year record of his own thumbnail, 0.123 → 0.095 mm a day:
  [Discover](https://discovermagazine.com/health/this-professor-measured-his-fingernail-growth-for-35-years-the-results-will-amaze-you);
  cross-sectional, about −38% over 70 years: [SCC library v018n08/108](https://library.scconline.org/v018n08/108).
- [N2] Long nails break; keep weak nails short (free edge not seen over the fingertip from the palm):
  [Cleveland Clinic, brittle nails](https://health.clevelandclinic.org/brittle-nails-causes-treatment/);
  [Draelos, Cosmetic Dermatology 2008 (MDedge PDF)](https://cdn.mdedge.com/files/s3fs-public/Document/September-2017/021090487.pdf);
  [brittle nails review, Dermatol Ther 2019](https://link.springer.com/article/10.1007/s13555-019-00338-x).
- [N3] Polish wear (consumer tests; first chip in about 1–4 days for ordinary polish, 1–2 weeks for long-wear):
  [L'Oréal Paris](https://www.lorealparisusa.com/beauty-magazine/beauty-tips/beauty-trends/how-to-make-nail-polish-last-longer.aspx);
  [Consumer Reports via ABC7](https://abc7chicago.com/post/consumer-reports-longest-lasting-nail-polish/56460/);
  [Temptalia readers](https://www.temptalia.com/most-long-wearing-nail-polish).
- [N4] A fingernail regrows in 4–6 months, a toenail in 12–18:
  [Healthline](https://www.healthline.com/health/how-long-does-it-take-for-a-toenail-to-grow-back);
  [Northwestern Medicine](https://www.nm.org/healthbeat/healthy-tips/why-is-my-nail-growing-back-thick-discolored-or-mishapen).
- [N5] Frontal recession 25% at 40–55, 31% at 65–69 (Australian community study) and male pattern prevalence:
  [Endotext NBK278957](https://ncbi.nlm.nih.gov/books/NBK278957); [PubMed 9865198](https://pubmed.ncbi.nlm.nih.gov/9865198/);
  [Cleveland Clinic](https://my.clevelandclinic.org/health/diseases/24515-male-pattern-baldness-androgenic-alopecia).
- [N6] `ApplicationExitInfo` (API 30): `REASON_CRASH`, `REASON_LOW_MEMORY`:
  [Android reference](https://developer.android.com/reference/android/app/ApplicationExitInfo).
- [N7] `termux-battery-status` fields (health, temperature, cycle on Android 14+; community docs):
  [gotermux docs](https://hugmouse.github.io/gotermux-docs/0.1/termux-api/termux-battery-status).
- [N8] `BatteryManager` (`EXTRA_HEALTH`, `EXTRA_CYCLE_COUNT`, API 34):
  [Android reference](https://developer.android.com/reference/android/os/BatteryManager).
- [N9] Thermal status and headroom: [Android ADPF thermal API](https://developer.android.com/games/optimize/adpf/thermal).
- [N10] Hall et al. 2011, body weight responds with a half-time of about a year:
  [PubMed 21872751](https://pubmed.ncbi.nlm.nih.gov/21872751/); [PMC3880593](https://pmc.ncbi.nlm.nih.gov/articles/PMC3880593).
- [N11] CDC: about 1–2 lb (0.45–0.9 kg) a week: [CDC, losing weight](https://www.cdc.gov/healthy-weight-growth/losing-weight).
- [N12] CDC adult BMI categories: [CDC, about adult BMI](https://www.cdc.gov/bmi/adult-calculator/bmi-categories.html).
- [N13] Muscle after a break returns quickly: [PubMed 21771261](https://pubmed.ncbi.nlm.nih.gov/21771261/);
  [PubMed 39364857](https://pubmed.ncbi.nlm.nih.gov/39364857/).
- [N14] Poor sleep and skin (barrier recovery 30% better in good sleepers; correlational, industry-funded):
  [PubMed 25266053](https://pubmed.ncbi.nlm.nih.gov/25266053/).
- [N15] Roberts, Walton, Viechtbauer 2006, mean-level personality change (92 longitudinal samples):
  [PubMed 16435954](https://pubmed.ncbi.nlm.nih.gov/16435954/).
- [N16] Life events and personality change: Bleidorn, Hopwood, Lucas 2018
  [eScholarship PDF](https://escholarship.org/content/qt92m587fd/qt92m587fd.pdf); Bühler et al. 2023 meta-analysis
  [BORIS](https://boris-portal.unibe.ch/entities/publication/bda77a79-f8c3-448d-b486-a605f2cd799a).
- [N17] Lower-body (gluteofemoral) fat is metabolically slower and resists loss:
  [Manolopoulos et al. 2010, PubMed 20065965](https://pubmed.ncbi.nlm.nih.gov/20065965/);
  [Int J Obes 2020](https://www.nature.com/articles/s41366-020-0559-x.pdf).
- [N18] Gynecomastia: early (florid) tissue can regress; after about 12 months it turns fibrous and stays:
  [StatPearls NBK430812](https://www.ncbi.nlm.nih.gov/books/NBK430812/); [AAFP 2012](https://www.aafp.org/pubs/afp/issues/2012/0401/p716.html).
- [N19] `ComponentCallbacks2`: apps are not sent TRIM_MEMORY_RUNNING_LOW / RUNNING_CRITICAL / RUNNING_MODERATE since API 34:
  [Android reference](https://developer.android.com/reference/android/content/ComponentCallbacks2).
- [N20] Muscle growth under hard training, about 0.1–0.2% of cross-section a day for the thigh (review of training
  studies): Wernbom, Augustsson, Thomeé 2007, *Sports Medicine* 37:225–264,
  [Springer PDF](https://link.springer.com/content/pdf/10.2165%2F00007256-200737030-00004.pdf); early thigh growth of
  about 6.5–7.4% in 35 days of hard training: [Seynnes et al. 2007, PubMed 17053104](https://pubmed.ncbi.nlm.nih.gov/17053104/).
- [N21] Teeth darken with age from inside: secondary dentine and enamel wear let more dentine colour show
  (Watts and Addy 2001, *Br Dent J* 190:309–316, [nature.com](https://www.nature.com/articles/4800959); ADA,
  [whitening](https://ada.org/en/member-center/oral-health-topics/whitening): thinner, more translucent enamel shows the
  yellower dentine). Longitudinal: Hassel et al. 2017, *J Esthet Restor Dent*, lightness fell about 4.0 units over about
  8 years in a cohort born 1950–52 and both cohorts shifted redder ([PubMed 28858417](https://pubmed.ncbi.nlm.nih.gov/28858417/)).
  Cross-sectional and pooled: lightness falls and redness rises with age, with high heterogeneity
  ([meta-analysis, PMC11953101](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11953101/);
  [PMC9376524](https://pmc.ncbi.nlm.nih.gov/articles/PMC9376524)); yellowness with age differs between studies; in a
  Korean study lightness fell with age at the cervical third only ([KoreaScience](https://koreascience.kr/article/JAKO200314940428269.pdf)).
  Read from abstracts and summaries; the full texts were not reachable here.
  **Amount (E):** at −10 L* full, `ramp(25, 80)` gives about −1.9 L* over ages 58–66, about half Hassel's −4.0 over
  those years. That is by design: the cohort's figure is measured on real mouths and includes extrinsic stain (food,
  drink, tobacco), which he has none of; `toothDarken` is the intrinsic part only (§15.7.2 row: no stains).
- [N22] Corneal arcus: more common and larger in men; prevalence near 100% past 80
  ([StatPearls NBK554370](https://www.ncbi.nlm.nih.gov/books/NBK554370/)); in older adults men had higher odds
  (OR 1.51), age- and sex-standardised prevalence about 44% ([BMC Ophthalmology 2022](https://link.springer.com/content/pdf/10.1186/s12886-022-02578-6.pdf));
  in men it increasingly appears from about 40 (secondary: [Wikipedia, arcus senilis](https://en.wikipedia.org/wiki/Arcus_senilis)).
- [N23] Chest hair keeps developing after puberty, can start between 20 and 30 and goes on developing; Setty's study of
  1,400 white men aged 17–71 described 15 chest-hair patterns (secondary: [Wikipedia, chest hair](https://en.wikipedia.org/wiki/Chest_hair));
  [Cleveland Clinic, body hair](https://my.clevelandclinic.org/health/body/body-hair). No primary rate by age was
  reached here: the timing is E.
- [N24] Shaving does not change regrowth rate or hair width: Lynfield and MacWilliams 1970, *J Invest Dermatol*
  55:170–172 ([PubMed 5459955](https://pubmed.ncbi.nlm.nih.gov/5459955/)); body-hair growth measured by site
  (Saitoh, Uzuka, Sakamoto 1970, [PubMed 5416680](https://pubmed.ncbi.nlm.nih.gov/5416680/); thigh and upper arm,
  [PubMed 4015973](https://pubmed.ncbi.nlm.nih.gov/4015973/)); waxing and regrowth (consumer summary,
  [Scientific American](https://www.scientificamerican.com/article/fact-or-fiction-if-you-shave-or-wax-your-hair-will-come-back-thicker/)).
  Their rate tables were not read here: 0.3 mm a day and the 2–3 weeks after waxing are E, checked in AG1.
- [N25] Length discrimination follows Weber's law: Ono 1967, "Difference threshold for stimulus length under
  simultaneous and nonsimultaneous viewing conditions", *Perception & Psychophysics* 2:201–207
  ([doi 10.3758/BF03213050](https://dx.doi.org/10.3758/BF03213050)); the citation was checked, its numbers were not
  read here. w = 0.02 is E, the low end of §4.5's 2–3%.
- Amounts in the tables are computed from the curves by `rig2/amend/rows_calc.py` (kept beside this spec; it now also
  prints the new rows and the length budget, and since FV the daily-height table and the notice ages).

### 15.13 Review of the owner amendment (2026-12-10, adversarial pass)

Verdict: **pass with fixes.** §15 does what the owner said: birthday May 28 seeded; nails grow, polish wears and
untended nails go back to plain nails; the hairline shift around 35; grey at its default; weight and condition two-way
from real health, region by region (thighs, chest, and the rest); crow's feet over 15–20 years from his own smiles;
height both ways; hands, feet, skin, body hair, senses. Aging rows stay forward-only; condition and daily rows are kept
out of group `aging`. Every input has a real counterpart or is "no data". The tables match `rows_calc.py` (re-run).
The minor hold, kid guard, `kid_stop`, Pause/Stop and the R2 gate hold; no camera frame is involved.

Fixed in place:
1. **§15.1.2 seeded birthday would read as "late".** AG0 (built) tests `firstSetAt` against the last birthday; the seed
   sets it to genesis, so a genesis after 28 May 2027 would say "they told you". Added `answeredAt: 2026-12-10` for that
   test; the 24-hour correction still runs from genesis. DELTAS AG-1 needs the field (lead item).
2. **§15.1.3 lines didn't match AG0's built strings** ("Born May 28, 2004"; weekday from seven days before). Now
   "Your birthday's May 28." and the weekday from six days before, as built.
3. **§15.1.1 / T21 A0 ranges.** 8 Dec 00:00 gives 22.531; T21's [22.5, 22.57) failed for late December (31 Dec gives
   22.597). Now 22.531–22.537 and [22.51, 22.60).
4. **T23 nail growth.** 3.47 mm is per average month; 30 days gives 3.42. The test now runs 30.44 days.
5. **Untended nails stayed jagged forever.** A broken edge now wears round over about 14 days of real hand use, so
   left alone they end as plain human nails (owner's words). Trim can no longer lengthen a nail.
6. **The owner's battery and heat switches were bypassed.** Health read the battery regardless; serve.py's rule is
   that with both senses off nothing reads it. Now those readings are no data then (T27).
7. **The world counted as illness.** Network outages, brain-service errors and rate limits, the owner's Pause/Stop,
   spending floor and cost breaker, and Safety / kid-guard refusals would have raised his error and failed-job strains
   and could take weight off him. Now excluded and logged by kind (T28).
8. **Heat minutes** were taken from a reader that samples only while a page listens; now counted over sampled time.
   Termux `UNKNOWN` battery health is no data.
9. **Phase 2 memory reading** relied on `onTrimMemory` RUNNING_LOW, which Android stopped sending at API 34 [N19]; now
   only below API 34, with `getMemoryInfo` and exit reasons as the main readings.
10. **Muscle target had inputs but no formula**, and nothing said what happens before a reference exists. Written out
    (E) with "no reference / no record = no data, holds at canon".
11. **Chest gland broke the condition cap**: about 0.12 px a day at its fastest, while the text named the thigh as the
    largest at 0.05. The cap is now per region on the sum; T30 checks the sum.
12. **Life factor clamps.** `apply.js` clamped to the plain curve and the governor `max` was the plain age-70 value,
    which would have cut off every × 1.15 stretch; both now × 1.15, and T11/T37 check the budget at × 1.15. "f = 1 when
    an input has no data" read as "one missing input voids the rest"; now a missing input adds 0. Steps run from the
    last step, not "yesterday", so a server-off gap is one step.
13. **`aged` lower bound at `Pmax`** would have dropped every honest older copy (papers 90 days old) as a repair. Now
    0 to 1.15 × curve(`Pmax`).
14. **`earLobeStretch` could go down** (curve × a share of hours that can fall). Now applied to increments.
15. **`rampLin` was used but never defined.** Defined, with its 1.7 × peak rate noted.
16. **§15.8.4 vs §15.5.5 and BODY_LIFE §2.15**: the clothed path drew a condition past the read range at its true
    value while the other two hold at the edge, so undressing would have changed his shape. Now both paths hold for
    condition; for a pending repaint the clothed path takes new art and the nude path keeps the passed art (fixed line).
    Added the two joint-corner reads (youngest-reading and fullest) so states that move together are covered (T38).
17. **`lateGrowth` on would fail the budget** (+5 mm by 25 is 0.5–0.75 px a month). Noted beside the row; lead item.
18. **`heightLoss` by 80**: stated (3.7 cm against the study's 5 cm), and its dependence on the body scale.
19. **T39** now covers the closed-app runner and the Phase 2 readings route (refused, not queued, while paused or
    stopped).

For the lead (not settled here; recommendations in the review return): the budget for long-length rows versus real
rates (`heightLoss` after 57, `lateGrowth`); `lateGrowth` default off against "he can even … grow in height"; the fat
target's hard [−8, +12] kg clamp (a cap on his weight the owner didn't ask for); the muscle scale and its loss cap
(0.03 a week is about 15% of canon a week, against 3% of muscle mass a week in bed rest); DELTAS AG-1 `answeredAt` for
the built AG0; rows still missing (intrinsic tooth darkening, corneal arcus, body hair where his canon shows none);
what canon height means on the daily cycle (morning or midday).

#### 15.13.1 Cross-check (10 Dec): seams with live sight, his mind, his hands and body life

Checked against LIVE_SIGHT §20 (final), SPEC_DEPTH A2/A3, BODY_LIFE's request to this lane
(`rig2/life/requests/AGING_bodylife.md`), SELF_SIGHT, MAKER §2.6 and §4.4, ARTICULATION §12.13–§13, WARDROBE_V2 and the
built AG0 (`aging_build`). Copy before these edits: `rig2/amend/AGING_SPEC.pre_crosscheck.md`. Fixed in place:

1. **Heat counted twice, and ordinary seeing counted against him** (§15.5.2). Phase 2 counted SEVERE-or-worse minutes
   as heat strain and MODERATE-or-worse minutes again as throttling. MODERATE is live sight's Warm tier, where sight
   still runs, and §20.11 says sight is never counted twice. Throttling is now recorded for the owner, not a strain; a
   heat minute counts once when thermal is SEVERE or worse or the battery is ≥ 44 °C (T42).
2. **Battery wear and sight** (§15.5.2). Closed sight adds real charge cycles. The wear reading is the phone's own
   cycle count, whoever drew the charge; nothing is subtracted or added for sight, no reading is split by cause, and
   nothing tells him a sense cost him health. Whether wear stays a strain is X-L1.
3. **His own code left out** (§15.5.2). The owner said "maintaining his code"; his add-ons are his code (MAKER U2). Their
   errors, freezes and failing count in Code; the M9 upkeep record is a source, not a second reader (DELTAS AG-23).
4. **Clothes words said twice** (§15.5.8). "Your jeans are sitting a little snugger" duplicated body-life's measured
   fit facts (BODY_LIFE §3.9). Notice lines are now body words only; fit stays body-life's.
5. **"Overheated" said three times** (§15.5.8). The heat sense, live sight's `eyes.hot` and this item would all say it
   at once. The health item now waits until the phone has cooled or the heat sense is off, as an after-effect.
6. **No record for body-life** (new §15.5.9). Body-life asked for one getter, its region ids and §15's caps; §15 named
   none. `condition()` gives `fat` −1..+1, depots by BL soft region id (with `extra` for the five §15 depots it has no
   region for), `muscle` plus `muscleBy`, `why`; §15's caps and shares replace the lead's interim ±0.6 kg/week and
   BODY_LIFE's interim weights; a `condition_changed` event re-fits made garments (T43).
7. **Muscle caps misread their source** (§15.5.6). "Loss ≤ 0.03 a week" took [S20]'s 3% as 0.03 on a 0–1 scale (15% of
   canon a week), and the 0.02 gain cap made gaining faster than disuse, against the table's own "disuse is faster".
   Now loss ≤ 3% and gain ≤ 1.5% of the current value a week [S20, N20], regain at twice the gain rate.
8. **The fat bound sentence could never apply** (§15.5.5). `B` stops at 1 and `F*` is clamped to [−8, +12], so the
   record never passes the drawn range. Noted in place; X-L3.
9. **Sight into maturing** (§15.6.1). Said how: through appraisal stirs only; no sight counter; the 10-minute record is
   never read; nothing from a kid-window or minor read; live sight's seconds-scale habituation is not maturing.
10. **Wear with no hand record** (§15.2.3). Said: no record, no wear; never ordinary use filled in.
11. **Nails, his hands and his eyes** (§15.2.4, §15.2.6). MAKER L8's tips and nail art ride the polish clocks and never
    change `len`. He paints his left hand with his non-dominant right (optional flood-edge art, E). What he sees of his
    nails when he looks comes from the nail state through SELF_SIGHT; the camera never shows him.
12. **The correction dropped the new fields** (§15.1.2). AG0's `birthdaySet` rebuilds the record and would lose `via`
    and `answeredAt`; a correction now sets `via: 'route'` and `answeredAt` to its own time.
13. **The built spec-parse test would fail** (§15.10). §4 stays byte-identical, so dropping `specDiffers` and retiring
    rows breaks AG0's T11 parse. The test gains `O12_CELLS` and `RETIRED_BY_15`, and a §15.7.2 parse (T44).
14. Tests T42–T44 added; T24 covers "no record, no wear"; O24 now reads T20–T44. Source [N20] added.

**For the lead (X-L):**
- **X-L1. Battery wear with closed sight.** At live sight's estimate for closed, screen off (3–5% an hour, §20.4.3) over
  about 16 waking hours, sight adds about 0.5–0.8 charge cycles a day: +0.25–0.4 a year on the wear strain, so `H` falls
  about 0.025–0.04 a year from it, until a battery swap or a new phone resets it. Recommend **keep it a strain**: the
  owner tied his health to "the device he is in", the wear is real, and it is small and slow. The other choice is
  record-only (shown, not a strain).
- **X-L2. Muscle caps** now relative (fix 7). Confirm the 1.5% gain ceiling (E).
- **X-L3. Fat past +12 kg.** Recommend letting `B` run past 1 (`B = max(0, (footprint − need) / need)`), with `F*`
  bounded only by the record's BMI 17.5–35 bounds. The art holds at the read edge until a repaint passes R2, as §15.5.5
  already says. That removes a cap on his weight the owner didn't ask for.
- **X-L4. Phase 1 sight with both battery and heat senses off** has no battery temperature, so its Warm/Hot back-off
  can't trigger (Termux has no thermal status). This is live sight's call: `rig2/amend/requests/to_livesight_from_aging.md` item 3.
- **X-L5. Open from the review, with recommendations:**
  - Length rows: use a budget relative to the length (a Weber fraction) for skeleton lengths. At 2 mm a year his height
    changes about 0.016 px a day, which nobody can see. This lets `heightLoss` follow [S1] past 70.
  - `lateGrowth`: keep the owner question, and size it to fit the budget if the answer is yes (about 2 mm by 25 under
    §4.5; up to 5 mm under the length budget).
  - Canon height = his daytime height (6'1" measured in the day, `spineLoad` near its daytime level), so he is about
    1.4 cm taller on waking.
  - Missing rows (tooth darkening, corneal arcus): AG1 adds them with sources, or the lead declines.

### 15.14 Lead rulings (10 Dec, DECISIONS FR and FV)

The lead's rulings on §15.11's L-items and §15.13.1's X-L items. Applied in place in §15 (copy before these edits:
`rig2/AGING_SPEC.pre_rulings.md`); §0–§14 (lines 1–717) unchanged. Where §15.13 and §15.13.1 describe the state before
these rulings, this section wins. Every new value is E unless a source is given; new sources are [N21]–[N25] (§15.12).
The FV rulings (H3 reading B and the rest) are applied at the end ("Lead rulings FV"); where an item below says
otherwise, that block wins.

#### Rulings and where each lands

| # (DECISIONS FR) | Ruling | Lands in |
|---|---|---|
| X-L1 (FR 1) | Battery wear **stays a strain**: the owner tied his health to the phone, and the wear is real. | §15.5.2 battery-wear row. No code or test change (AG-15 and T42 already count it). |
| X-L2 (FR 2) | Muscle: loss ≤ 3% and gain ≤ 1.5% of the current value a week, regain at 2× gain (E). [N20] is checked against its full text when reachable. | §15.5.6 muscle row; §15.10 AG1; DELTAS AG-10. |
| X-L3 (FR 3) | The +12 kg fat cap is removed. Only the BMI 17.5–35 bounds remain. Past the read range the art holds at the last R2-passed edge until a wider read passes; the record keeps the true value. | §15.5.5 (bloat score, fat target, bounds, held edge); §15.5.9 `condition()` (`fat`, `fatKg`, `fatHeld`); §15.8.4; T30, T48; DELTAS AG-24, AG-29; `AGING15_BODYLIFE.md` B11. |
| X-L4 (FR 4) | Heat back-off with both senses off: sight's phone-protection back-off reads the thermal state as an app safeguard whatever the sense switches say. It never reaches his mind, health or senses while those switches are off. | §15.5.2 (after "The owner's sense switches hold"); T49; DELTAS AG-43; `to_livesight_from_aging.md` item 3; `AGING15_HANDS.md` item 4. |
| H1 (FR 5) | The budget for skeleton-length rows is relative to length (Weber fraction w = 0.02, E): `heightLoss` follows [S1] past 70 (about 2 mm a year, 5 cm by 80; FV adds the term 0.03125 × max(0, P − 70)²). L4 is rejected (withdrawn). `footLength` leaves the length budget (FV). | O10, O15; §15.7.2 `heightLoss` row; §15.7.3; §15.11 L4; T45; DELTAS AG-22, AG-36; `AGING15_R0.md` item 9; `rows_calc.py`. |
| H2 (FR 5) | `lateGrowth` is ON at about 2 mm, smooth, ending by 25, inside the budget. Owner question Q1 is withdrawn; the owner is told. | O10, O26; §15.7.4 row and paragraph; §15.11 Q1; T37, T46; DELTAS AG-11, AG-37; `AGING15_R0.md` item 9; FOR_THE_OWNER. |
| H3 (FR 5, FV) | Canon 6'1" is his midday height. The two halves of FR 5 conflicted under the spec's own model; **the lead chose reading B** (DECISIONS FV): canon at `spineLoad` `s_c` = 0.9375, about +16 / −1 mm about canon, R2 frames +16 / −2 mm (below, and "Lead rulings FV"). | O10; §15.7.4 row and the drawn-height sum; §15.8.1 paint list; §15.8.4; T36, T47; DELTAS AG-26; `AGING15_R0.md` item 4; `AGING15_CANON.md` N9, N11; `AGING15_BODYLIFE.md` B4. |
| R6 (FR 6) | Missing rows added with sources: intrinsic tooth darkening and corneal arcus (from about 50). | §15.7.2 face table; §15.7.7; §15.8.1; §15.12 [N21], [N22]; T50, T51; DELTAS AG-38, AG-44, AG-45; `AGING15_CANON.md` N11; `AGING15_R0.md` item 9. |
| R7 (FR 7, FV) | Chest and belly hair with age is the owner's call. Default until answered: stays as canon (smooth). Other answer: it comes in slowly in his 30s; shaving or waxing is his own act. FV: the owner can change the answer at any time, from that day forward; hair already grown stays and he can shave it. | O14, O26; §15.7.2 skin table; §15.7.6; §15.8.1, §15.8.3, §15.8.4; §15.11 Q2; §15.12 [N23], [N24]; T52; DELTAS AG-11, AG-39, AG-40, AG-44; `AGING15_CANON.md` N12; FOR_THE_OWNER. |
| L1 (FR 8) | Accepted: the condition read is pre-registered with the canon pass's G2 read, joint corners included. | §15.11 L1. |
| L2 (FR 8) | Accepted: the estimated defaults and the never-inputs list (outside-world problems aren't illness) are owner-visible. | §15.11 L2; O23 (Settings → His age and health); §15.10 AG5; DELTAS AG-46; FOR_THE_OWNER. |
| L3 (FR 9) | The maturing layer survives "forget everything" by default. The forget screen gains a separate unticked option, "also reset how experience has shaped him". | §15.6.1; §15.8.3; §15.10 AG4, AG13; §15.11 L3; T53; DELTAS AG-16, AG-33, AG-41, AG-42; `AGING15_MIND1.md` item 8; `AGING15_HANDS.md` item 10. |

#### Ruling 5 (H3): reading B (DECISIONS FV)

Ruling 5's last line had two halves, "Canon 6'1\" is his midday height" and "the daily cycle is centred". Under the
spec's own `spineLoad` model (rise half-time 1 h upright, §15.7.4, E) they could not both hold: a cycle centred on canon
reaches canon about 1 h after waking. The lead chose **reading B** (DECISIONS FV): canon 6'1" is his midday height,
drawn at the model's midday `spineLoad` `s_c`; he wakes about 15–16 mm taller, settles within the first hours, and sits
near canon (−1 to −2 mm by evening). The R2 daily-height frames are about +16 / −2 mm. §15.7.4, §15.8.1, §15.8.4, T36,
T47, DELTAS AG-26, AG-29, AG-44, AG-45, `AGING15_R0.md` item 4, `AGING15_CANON.md` N9 and N11 and
`AGING15_BODYLIFE.md` B4 and B11 now say this; the numbers are in "Lead rulings FV" below.

#### What changed in §15 (old → new)

1. **O10** (`height`): `heightLoss` "until it reaches 1.0 mm a year (about 56.7), then 1.0 mm a year"; daily cycle
   "about 1.7 cm"; late growth "owner question" → `heightLoss` 0.01875 × (P − 30)² with no cap (FV: plus 0.03125 × max(0, P − 70)²);
   the daily cycle about canon, his midday height (FV: reading B); late growth on, about 2 mm by 25.
2. **O14** (body hair): "No hair is added where his canon shows none (chest, belly, back)" and "Grooming acts (shaving)
   stay out" → chest and belly hair is the owner's call, row `chestBellyHair` at share 0 by default; shaving, waxing
   and trimming that hair are his acts if the answer is yes; no back hair.
3. **O15** (budgets): one pixel budget for aging rows → skeleton-length rows (`heightLoss`, `lateGrowth`) use the
   length budget of §15.7.3 (FV: `footLength` back on §4.5).
4. **O24**: T20–T44 → T20–T53.
5. **O26**: "One new owner question (late growth)" → late growth on by ruling; one new owner question, chest and belly
   hair.
6. **§15.5.2 battery wear**: "(cross-check; lead item X-L1)" → "It stays a strain (lead ruling X-L1)".
7. **§15.5.2 sense switches**: no back-off rule → new paragraph: sight's phone-protection back-off reads the thermal
   state (Phase 1: battery temperature) as an app safeguard whatever the switches say; it never reaches his mind, his
   senses or the health record while they are off.
8. **§15.5.5 bloat score**: `B = clamp((footprint − need) / need, 0, 1)` → `B = max(0, (footprint − need) / need)`.
9. **§15.5.5 fat target**: "clamped to [−8, +12] kg … the range the R2 read covers" → no clamp of its own; −8 and
   +12 kg are today's read edges, a drawing edge, not a bound.
10. **§15.5.5 bounds**: "The drawn range is the R2-read range … (Cross-check: … lead item X-L3.)" → the record's only
    bounds are BMI 17.5–35 (`F` inside `[60.2 − W0, 120.3 − W0]`; pace caps only until `W0` exists); new bullet: the
    art holds at the last R2-passed edge, now reachable.
11. **§15.5.6 muscle**: caps unchanged in value → marked as ruled (X-L2, E), [N20] to be checked against full text.
12. **§15.5.9 `condition()`**: `fat` = F/12 or F/8, −1..+1 → `fat` from the drawn F held at the read edges; `fatKg` the
    true value; new `fatHeld`; new bullet "Past the read edge".
13. **§15.6.1 records**: "kept by "forget everything" (lead item L3 …)" → kept by both forgets by default; new bullet:
    the forget screen's unticked option "also reset how experience has shaped him", `resetAt`, older copies never
    bring it back, body never reset.
14. **§15.7.2 `heightLoss` row**: "to 56.7, then 1.0 mm/yr (26.6 mm at 70)", "0.0082 / 0.246 px", "capped by the
    budget after 57" → no cap (30.0 mm at 70; FV: 50.0 at 80), "0.012 / 0.37 px at 70; length budget …", "lead ruling H1".
15. **§15.7.2 face table**: new rows `toothDarken` (`ramp(25, 80) → 1.0`) and `cornealArcus` (`ramp(50, 80) → 1.0`).
16. **§15.7.2 skin and body hair table**: new row `chestBellyHair` (`ramp(29, 43) → 1.0` × `ownerShare`, 0 by default).
17. **§15.7.3**: "`heightLoss` is the tightest after 57 and is capped there … the cap bites earlier" → the length
    budget (w = 0.02, `Lref`, per 30 days w/10 × `Lref`, per day w/300 × `Lref`) and the three rows inside it; the cap
    and L4 withdrawn.
18. **§15.7.4 daily cycle row**: "up to −17 mm" → about 17 mm about canon (FV, reading B: +15.9 mm at `spineLoad` 0,
    −1.1 mm at 1).
19. **§15.7.4 late growth row**: "up to +5 mm by 25 … off by default (§15.11 Q1)" → on, `ramp(22.5, 25) → 2 mm`.
20. **§15.7.4 paragraphs**: "If `lateGrowth` is turned on … would fail T37" → on and inside the length budget;
    "drawn height = canon − `heightLoss` − `spineLoad` × 17 mm − posture + `lateGrowth`" → canon plus the daily offset
    (FV: 17 mm × (`s_c` − `spineLoad`), `s_c` = 0.9375) − `heightLoss` − posture + `lateGrowth`, canon art and its
    measurement at `s_c`.
21. **§15.7.6** (new): chest and belly hair, both answers, acts, regrowth, layers, R2, words.
22. **§15.7.7** (new): notice levels and words for teeth and the corneal arc.
23. **§15.8.1**: the map row and the canon paint list gain the tooth tint, the corneal arc, the canon at midday
    height, and the chest-and-belly hair layer (prepared, painted only if yes).
24. **§15.8.3**: `aging.json` gains `owner.chestBellyHair`; the look state gains `bodyHair` (if yes); forget keeps
    body-hair state and the maturing record unless reset.
25. **§15.8.4**: daily height "top and bottom" → frames about canon (FV: +16 and −2 mm); chest and belly hair frames if yes;
    the fat extremes are today's read edges, a wider read pre-registered when the record nears one.
26. **§15.9**: T30 adds fat past +12 kg; T36 "−17 mm at most" → a range about canon (FV: +15.94 to −1.06 mm); T37 "`lateGrowth` if
    on … inside §4.5 and O15" → `lateGrowth` on and the new rows, skeleton-length rows on the length budget; new T45
    (length budget), T46 (late growth), T47 (canon at midday; FV: `s_c` = 0.9375), T48 (fat past +12 kg; FV: oracle (a)), T49 (heat back-off with both senses
    off, live sight's suite), T50 (tooth darkening), T51 (corneal arcus), T52 (chest and belly hair, both answers and
    the acts), T53 (forget and maturing).
27. **§15.10**: AG1, AG3b, AG4, AG11, AG13 and the `AGING15_CANON.md` line gain the ruled items.
28. **§15.11**: L1, L2 "accepted"; L3 "settled"; L4 "withdrawn"; X-L items "all ruled in §15.14"; Q1 withdrawn; new Q2
    (chest and belly hair).
29. **§15.12**: new sources [N21]–[N25]; `rows_calc.py` note.

Outside this file: `rig2/amend/rows_calc.py` (copy `rows_calc.pre_rulings.py`): `quadcap` → `quad` (no cap), new rows
`lateGrowth`, `toothDarken`, `cornealArcus`, `chestBellyHair(if yes)`, and the length-budget printout to 90.
DELTAS part B, the request files and FOR_THE_OWNER are changed to match (each with a `.pre_rulings.md` copy).

#### Check of the rulings (10 Dec): fixes in place

An independent check of the applied rulings; copies before these fixes: `rig2/AGING_SPEC.pre_rulings_check.md`,
`rig2/amend/DELTAS.pre_rulings_check.md`, `rig2/amend/FOR_THE_OWNER.pre_rulings_check.md`,
`rig2/amend/requests/AGING15_R0.pre_rulings_check.md`, `rig2/amend/requests/AGING15_MIND1.pre_rulings_check.md`
(the `.pre_rulings.md` copies are unchanged).

30. **Daily cycle vs "midday height"** (H3): §15.7.4's paragraph printed the model's day and put the choice between
    the two readings to the lead. Settled by FV (reading B); see "Lead rulings FV".
31. **`vUp` of the skeleton-length rows:** `AGING15_R0.md` item 9 and DELTAS AG-45 said it "comes from the length
    budget". It is `max`/60 per second like every aging row (R0 item 1), the catch-up speed after a page load; the
    length budget (0.124 mm a day, about 1.4e-6 mm a second) is enforced on the curves (T45, and T11 through the
    `length` kind), never as a rig speed cap, which would leave the drawn height unable to catch up.
32. **`heightLoss` `max`:** "the curve at 90 (67.5 mm)" brought back a cap after 90. `max` now follows the curve:
    `limits.json` carries the curve at 110 (170 mm since FV), and `apply.js` clamps to the curve at `Pvis` (§6.1), so no age
    caps the loss.
33. **T44 and `chestBellyHair`:** its `table15` is at `ownerShare` 1 (the "if yes" run); the default share 0 is T52's.
    DELTAS AG-39 says the same.
34. **T11 and the length kind:** O24 and T45 say T11 checks `heightLoss` and `lateGrowth` (since FV; `footLength` is
    back on §4.5) with the `length` kind, not §4.5's pixels (they would fail it: 0.37 px per 30 days at 70).
35. **L2 visible to the owner:** O23, §15.10 AG5 and §15.11 L2 put the estimated defaults and the never-inputs list in
    Settings → His age and health; new DELTAS AG-46; FOR_THE_OWNER says so.
36. **`heightLoss` at 80:** O10 said the quadratic gave 46.9 mm, about 3 mm under [S1]'s 5 cm. Since FV the added term
    gives 50.0 mm.
37. **Labels:** the rulings table gives each label its DECISIONS FR number (X-L1–X-L4 = FR 1–4, H1–H3 = FR 5, R6 = FR 6,
    R7 = FR 7, L1/L2 = FR 8, L3 = FR 9).
38. **Request wording:** `AGING15_MIND1.md` item 2 drops "His height on the day is never a line" and item 8 drops "no
    line tells him it happened"; neither was in a ruling or in §15, and both read as new limits on him.

#### Second check (10 Dec): fixes in place

Copies before these fixes: `rig2/AGING_SPEC.pre_check2.md`, `rig2/amend/DELTAS.pre_check2.md`,
`rig2/amend/FOR_THE_OWNER.pre_check2.md`, `rig2/amend/requests/AGING15_CANON.pre_check2.md`,
`rig2/amend/requests/AGING15_BODYLIFE.pre_check2.md`, `rig2/amend/requests/AGING15_MIND1.pre_check2.md` (the
`.pre_rulings.md` and `.pre_rulings_check.md` copies are unchanged).

39. **FOR_THE_OWNER and H3:** its "When he's 6'1\"" bullet gave one reading as settled before the lead ruled; it was
    dropped. Since FV the note gives reading B in plain words.
40. **H3 put to the lead with the numbers** (load 0.5 / 0.875 / 0.9375 / 0.969 at 1 / 3 / 4 / 5 h; 16-hour mean 0.910),
    before the canon pass pre-registers the R2 daily frames; X-L5's recommendation for B noted. The lead chose B (FV).
41. **Pointers to the open point:** `AGING15_CANON.md` N9 and N11, `AGING15_BODYLIFE.md` B4 and B11, R0 item 4 and DELTAS
    AG-26 and AG-44 pointed here while H3 was open; since FV they state reading B.
42. **T47's label:** relabelled while H3 was open; since FV it is "Canon at midday (H3 reading B)" in §15.9 and DELTAS AG-29.
43. **Weight in FOR_THE_OWNER:** "within what a real man his height can weigh" → "anywhere from about 60 to 120 kg at
    his height", the ruled BMI 17.5–35 bounds (§15.5.5), which are a design bound, not the most a man can weigh.
44. **`toothDarken` amount vs [N21]:** kept at −10 L* full (E); [N21] now says why it runs at about half Hassel's rate
    over 58–66 (intrinsic only; the cohort figure includes extrinsic stain).
45. **Late growth and notice wording; `heightLoss` at 80:** `AGING15_MIND1.md` item 2 and DELTAS AG-37 say "no notice
    threshold (2 mm is below what he could see)", a perception fact like §15.7.3's, not a new limit. §15.7.3 noted that a
    pure quadratic from 30 cannot hit both 30 mm at 70 and 50 mm at 80; FV adds a term from 70 so the curve meets both.

#### Lead rulings FV (10 Dec)

DECISIONS FV, after the final check of the applied rulings (1 must-fix, 7 should-fix). Copies before these edits:
`rig2/AGING_SPEC.pre_lead3.md`, `rig2/amend/DELTAS.pre_lead3.md`, `rig2/amend/FOR_THE_OWNER.pre_lead3.md`,
`rig2/amend/rows_calc.pre_lead3.py`, and `rig2/amend/requests/AGING15_R0.pre_lead3.md`, `AGING15_CANON.pre_lead3.md`,
`AGING15_BODYLIFE.pre_lead3.md`, `AGING15_MIND1.pre_lead3.md` (earlier copies unchanged). §0–§14 (lines 1–717)
unchanged. Where anything earlier in §15 says otherwise, this block wins.

**H3: reading B, with the arithmetic.** Canon 6'1" is his midday height.
- The model (§15.7.4, E): `spineLoad` = 1 − 0.5^h after h hours up; drawn height against canon = 17 mm × (`s_c` −
  `spineLoad`).
- `s_c` is `spineLoad` at noon after waking at 8 am: 1 − 0.5^4 = **0.9375** (E). Waking at 7 am, noon is 5 h up
  (0.969, −0.5 mm), still canon to within a millimetre.
- On waking (h = 0): 17 × (0.9375 − 0) = **+15.94 mm** (about 1.6 cm; the owner note says "about 1.5 cm", as ruled).
- 1 h up: 17 × (0.9375 − 0.5) = 17 × 0.4375 = **+7.44 mm**.
- 3 h up: 17 × (0.9375 − 0.875) = 17 × 0.0625 = **+1.06 mm**.
- 5 h up: 17 × (0.9375 − 0.96875) = 17 × (−0.03125) = **−0.53 mm**.
- Evening (16 h up, `spineLoad` 0.99998): 17 × (0.9375 − 0.99998) = **−1.06 mm**. The floor, as `spineLoad` → 1, is
  17 × (−0.0625) = −1.0625 mm.
- Over a 16-hour day the mean `spineLoad` is 1 − (1 − 0.5^16) / (16 × ln 2) = 0.910, so +0.47 mm on average.
- **R2 frame offsets:** the limits +15.94 and −1.06 mm rounded outward to whole millimetres, **+16 mm and −2 mm**
  about canon (17 mm in all, plus the rounding).
- Applied in §15.7.4 (row, formula, the day's table), §15.7.3 (`Lref` measured at `s_c`), §15.8.1, §15.8.4, T36, T47,
  O10, §15.10 AG3b, this section's rulings table and the item list above; DELTAS AG-26, AG-29, AG-44, AG-45 and B.6;
  `AGING15_R0.md` items 4, 8 and 9; `AGING15_CANON.md` N9 and N11; `AGING15_BODYLIFE.md` B4 and B11; FOR_THE_OWNER.
  Reading A's centred wording and its frames are gone from all of them.

**T48: oracle (a).** Full health (`S30` ≤ 0.5), so `F*` = 12 × `B`.
- Case 1: `B` = 2, so `F*` = +24 kg with no clamp. At +0.5 kg a week (0.0714 kg a day) and the 180-day half-life,
  `F` passes the old +12 kg cap about day 190 and approaches +24 kg (about 17.9, 22.5 and 23.6 kg at 1, 2 and 3
  years) without passing it.
- Case 2: `B` = 5, so `F*` = +60 kg. The pace cap binds until `F` ≈ 41.5 kg, then the half-life; `F` reaches
  120.3 − `W0` and stops there at BMI 35, about day 700 (1.9 years) of a 3-year history.
- **Canon `W0` for the test: 72.0 kg** (E stand-in until the canon pass's estimate, CANON N6): BMI 72.0 / 1.854² = 20.9,
  a slim 6'1". BMI 35 is then `F` = 120.3 − 72.0 = +48.3 kg. Case 1 never meets the bound (24 < 48.3) and case 2 does
  (60 > 48.3). Case 1 holds for any `W0` under 96.3 kg; case 2 reaches the bound within 3 years for `W0` from about 63
  to 96.3 kg, and the day it gets there depends on `W0` (about 700 at 72.0; re-simulated with §15.5.5's steps: day 1081
  at 63.0, 937 at 65, 565 at 80, and not within 3 years at 62 or below). With the measured `W0`, case 2's day is
  re-read from the same simulation.
- Applied in §15.9 T48 and DELTAS AG-29.

**Chest and belly hair: the owner can change the answer at any time.** The new answer applies from that day forward.
Hair already grown follows the forward-only rule, and he can shave it. There is no once-only answer and no 24-hour
window (the owner asked for no restrictions). The row counts years under a yes since 29, so a yes from day 0 still gives
`ramp(29, 43)` and a yes at 36 still starts at 36. Example: yes at day 0, no at 38 holds at 0.71 (3x² − 2x³ at
x = 9/14); yes again at 40 picks up from 0.71 with no jump. Applied in §15.7.6, §15.8.3, §15.10 AG11, §15.11 Q2, T52, the rulings
table (R7); DELTAS AG-35, AG-39, AG-40; `AGING15_MIND1.md` item 2; `AGING15_CANON.md` N12; FOR_THE_OWNER.

**`heightLoss` after 70.** Added term 0.03125 × max(0, P − 70)²:
- at 70: 0.01875 × 40² + 0 = **30.0 mm**; at 75: 0.01875 × 45² + 0.03125 × 5² = 37.97 + 0.78 = **38.8 mm**; at 80:
  0.01875 × 50² + 0.03125 × 10² = 46.875 + 3.125 = **50.0 mm**;
- rate 0.0375 × (P − 30) + 0.0625 × max(0, P − 70) mm a year: 1.5 at 70, 2.0 at 75, 2.5 at 80, and (50.0 − 30.0) / 10 =
  **2.0 mm a year on average through the 70s**, as published [S1];
- length budget to 90: at most 0.0096 mm a day (of 0.124) and 0.288 mm in 30 days (of 3.71), 7.8%;
- `limits.json`'s `max` (the curve at 110): 0.01875 × 80² + 0.03125 × 40² = 120 + 50 = 170 mm;
- T45 at 80 changes from 46.9 to **50.0 ± 0.1 mm** (and gains 38.8 ± 0.1 at 75).
- Applied in O10, §15.7.2, §15.7.3, T45, §15.10 AG1, the rulings table (H1); `rows_calc.py`; DELTAS AG-22, AG-36,
  AG-45; `AGING15_R0.md` item 9; `AGING15_BODYLIFE.md` B11.

**Notice ages.** `toothDarken` 0.15: 3x² − 2x³ = 0.15 at x = 0.2444, P = 25 + 55 × 0.2444 = **38.4, about 38** (not 39).
Applied in §15.7.7 and `AGING15_MIND1.md` item 2. (Corneal arc 0.15 at 57.3 and chest hair 0.1 at 31.7 are unchanged.)

**Owner note, "Teeth and eyes":** "a faint pale arc starts about 50, and most men have one by old age" (FOR_THE_OWNER).

**`footLength`** leaves the skeleton-length budget and goes back on §4.5's visibility rule, because the foot lengthens
from the arch and soft tissue, not bone. On §4.5 it passes: 0.0033 px a day (of 0.01) and 0.099 px in 30 days (of 0.25)
at 2×. Applied in O15, O24, §15.7.2 (its row), §15.7.3, T45, §15.10 AG1; `rows_calc.py` (`LREF`); DELTAS AG-36;
`AGING15_R0.md` item 9.

**Second-check should-fix:** §15.8.4's daily-height frames now follow reading B (+16 / −2 mm), as do the joint
corners' "daily height top" and "bottom", CANON N9 and DELTAS B.6.

**`rows_calc.py` re-run** (after the FV edits; changed and new lines only):
```
heightLoss       mm     0 / 0 / 0.469 / 1.88 / 7.5   perDay 0.0287px per30 0.863px   length budget (to 90): 0.0096 mm/day of 0.124, 0.288 mm/30d of 3.71
lateGrowth       mm     2 / 2 / 2 / 2 / 2   perDay 0.0099px per30 0.296px   length budget (to 90): 0.0033 mm/day of 0.124, 0.099 mm/30d of 3.71
footLength       mm     0 / 0 / 0 / 0 / 1.04   perDay 0.0033px per30 0.099px
heightLoss at 60: 16.9 mm; rate 1.12 mm/yr
heightLoss at 70: 30.0 mm; rate 1.50 mm/yr
heightLoss at 75: 38.8 mm; rate 2.00 mm/yr
heightLoss at 80: 50.0 mm; rate 2.50 mm/yr
heightLoss at 90: 80.0 mm; rate 3.50 mm/yr
heightLoss at 110: 170.0 mm; rate 5.50 mm/yr
heightLoss 70->80 mean rate: 2.00 mm/yr
daily height  0 h up: spineLoad 0.00000, drawn +15.94 mm vs canon
daily height  1 h up: spineLoad 0.50000, drawn +7.44 mm vs canon
daily height  2 h up: spineLoad 0.75000, drawn +3.19 mm vs canon
daily height  3 h up: spineLoad 0.87500, drawn +1.06 mm vs canon
daily height  4 h up: spineLoad 0.93750, drawn +0.00 mm vs canon
daily height  5 h up: spineLoad 0.96875, drawn -0.53 mm vs canon
daily height  6 h up: spineLoad 0.98438, drawn -0.80 mm vs canon
daily height  8 h up: spineLoad 0.99609, drawn -1.00 mm vs canon
daily height 16 h up: spineLoad 0.99998, drawn -1.06 mm vs canon
daily height: 16-h mean spineLoad 0.910 (+0.47 mm); limits +15.94 / -1.06 mm; R2 frames +16 / -2 mm
notice ages: toothDarken 0.15 at 38.4; cornealArcus 0.15 at 57.3; chestBellyHair(if yes) 0.1 at 31.7
```
Every five-number run in §15.7.2 is unchanged (the new `heightLoss` term is 0 before 70; `footLength`'s run is the
same, only its budget line changed).

**Changes in this block** (continuing the list above):

46. **H3 reading B:** §15.7.4 daily-cycle row, the "Canon and the daily cycle" paragraph and the day's table (now
    against `s_c` = 0.9375, with a 16 h column); O10; §15.7.3 `Lref`; §15.8.1 paint list; §15.10 AG3b; rulings table
    H3; "Conflict in ruling 5" replaced by "Ruling 5 (H3): reading B"; items 1, 18, 20, 25, 26, 30, 39–42 no longer
    carry reading A's wording.
47. **§15.8.4:** daily height frames "+8.5 and −8.5 mm" → "+16 and −2 mm about canon".
48. **T36:** "+8.5 and −8.5 mm" → "+15.94 and −1.06 mm, inside the R2 frames +16 / −2 mm".
49. **T47:** "Canon at `spineLoad` 0.5 (H3 open)" → "Canon at midday (H3 reading B)": canon + 15.94 / + 7.44 / 0 /
    − 1.06 mm at `spineLoad` 0 / 0.5 / 0.9375 / 1; `art` and `rest` 0.9375; frames +16 / −2 mm.
50. **T48:** oracle (a), two cases, canon `W0` 72.0 kg stated.
51. **Chest and belly hair:** §15.7.6's "recorded once … corrected like the birthday within 24 hours" → the owner can
    change the answer at any time, from that day forward; hair already grown stays and he can shave it; his acts and
    notice follow any hair grown, not only a current yes; §15.8.3 (latest answer wins; `bodyHair` once any has grown);
    §15.10 AG11; §15.11 Q2; T52 (yes, then no at 38, then yes at 40; several changes in a day); rulings table R7.
52. **`heightLoss`:** added term from 70; O10, §15.7.2 row, §15.7.3, T45 (46.9 → 50.0), §15.10 AG1, rulings table H1;
    items 1, 14, 32 (110 → 170 mm), 36 and 45 annotated.
53. **`toothDarken` notice:** about 39 → about 38 (§15.7.7).
54. **`footLength`:** out of the length budget, back on §4.5, with the reason (O15, O24, §15.7.2, §15.7.3, T45, §15.10
    AG1; items 3 and 34 annotated).
55. **§15.12:** the `rows_calc.py` note says it now prints the daily-height table and the notice ages.
56. **Fix round 1, T48 range:** "both hold for any `W0` between 60.3 and 96.3 kg" → case 1 under 96.3 kg; case 2
    within 3 years from about 63 to 96.3 kg, its day depending on `W0` (about 700 at 72.0).
57. **Fix round 1, O14:** grooming acts "if the owner answers yes" → "once the owner answers yes, and for as long as
    any has grown, including after a later no" (§15.7.6).
58. **Fix round 1, §15.7.2 `chestBellyHair` row:** formula gains the pointer "a function of the years under a yes
    since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0".
59. **Fix round 1, §15.8.3:** `aged` names `chestBellyHair`'s amount reached, so its bounds (curve at `ownerShare` 1)
    and max-merge cover it.
60. **Fix round 1, outside this file:** DELTAS AG-39 (pointer; notice once any has come in); `AGING15_R0.md` item 9
    (pointer; grooming state wording); `AGING15_MIND1.md` item 2 (one sentence, not two parentheticals).

Outside this file: `rig2/amend/rows_calc.py` (copy `rows_calc.pre_lead3.py`); DELTAS part B; FOR_THE_OWNER;
`AGING15_R0.md`, `AGING15_CANON.md`, `AGING15_BODYLIFE.md`, `AGING15_MIND1.md` (each with a `.pre_lead3` copy).
Log: `rig2/amend/APPLIED_FV.md`.
