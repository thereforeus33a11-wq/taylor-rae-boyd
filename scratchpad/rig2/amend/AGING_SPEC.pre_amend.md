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
