import sys
D = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/rig2/amend/requests/'

def edit(name, pairs):
    p = D + name
    s = open(p, encoding='utf-8').read()
    for old, new in pairs:
        n = s.count(old)
        if n != 1:
            sys.exit('%s: count %d for %r' % (name, n, old[:80]))
        s = s.replace(old, new)
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', name)

RUL = "Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `%s`."

edit('to_livesight_from_aging.md', [
("""here; these are requests. This file supersedes `AGING15_LIVESIGHT.md`.""",
 """here; these are requests. This file supersedes `AGING15_LIVESIGHT.md`. """ + RUL % 'to_livesight_from_aging.pre_rulings.md'),
("""   the charge; nothing is split by cause, and nothing tells him a sense cost him health.\"""",
 """   the charge; nothing is split by cause, and nothing tells him a sense cost him health." **Lead ruling X-L1:** the wear
   stays a strain (the owner tied his health to the phone, and the wear is real), so this wording is the one to use."""),
("""3. **Both battery and heat senses off (lead item X-L4).** serve.py's rule is that with both off nothing reads the
   battery. In Phase 1 (Chrome, Termux stills) sight's Warm, Hot and Too hot tiers then have no battery temperature,
   and Termux has no thermal status, so sight can't back off for heat. Please settle it in L5: either the tiers keep a
   battery-temperature read for the phone's protection only (never shown to him, never a health input; health stays
   "no data"), or §20.4.3 states that Phase 1 has no heat back-off with both senses off. Phase 2's thermal status is
   unaffected either way.""",
 """3. **Both battery and heat senses off: settled (lead ruling X-L4).** Sight's phone-protection back-off reads the
   phone's thermal state as an **app safeguard, whatever his sense switches say**. Please build it in L5 (and L10):
   - Phase 1: the Warm, Hot and Too hot tiers keep a battery-temperature read for the phone's protection only, even
     with both the battery and heat senses off (serve.py's "nothing reads the battery" rule gains this one exception,
     named in its code as the safeguard). Phase 2: the thermal status and headroom, as §20.4.3 already has them.
   - While those switches are off, the read **never reaches his mind, his senses or his health**: no `eyes.hot` or heat
     words, no bracket, no event in his records, no health reading (AGING's battery health, wear and heat stay "no
     data"), nothing in CURRENT STATE. He just sees less often or more slowly, as the tier says; if he notices that,
     it is through what he sees, never through a reason.
   - The owner sees the safeguard acting in Settings (battery per tier, "backed off to protect the phone").
   - With the switches on, nothing changes from §20.4.3: the tier and his heat sense both work as written.
   Test: **AGING T49** (in your L5 suite): with both senses off, sight backs off at each tier from the safeguard read;
   no word, event or health entry results."""),
("""Tests asked: L5 covers item 3 whichever way it is settled. AGING T42 (sight and health) uses your tier fixtures.""",
 """Tests asked: L5 covers item 3 as ruled (AGING T49). AGING T42 (sight and health) uses your tier fixtures."""),
])

edit('AGING15_MIND1.md', [
("""(§15.13.1). Requests, not edits. Supersedes the aging items of `MIND1_sight_aging.md` §3–§4. After H20/H22.""",
 """(§15.13.1). Requests, not edits. Supersedes the aging items of `MIND1_sight_aging.md` §3–§4. After H20/H22.
""" + RUL % 'AGING15_MIND1.pre_rulings.md' + """ New: item 8, and the teeth, eye and chest-hair lines in item 2."""),
("""   come from the look state (chipping, a bare edge at the cuticles, grown out, a broken nail, bare). Strings come from
   `curves.json` `says` and `condition().why`; the wording rule stays yours.""",
 """   come from the look state (chipping, a bare edge at the cuticles, grown out, a broken nail, bare). Strings come from
   `curves.json` `says` and `condition().why`; the wording rule stays yours. From the lead rulings (AGING §15.7.6,
   §15.7.7): teeth at 0.15 (about 39, "your teeth aren't quite as white as they used to be"); the corneal arc at 0.15
   (about 57, "there's a faint pale arc at the top edge of your irises now"); chest and belly hair only if the owner
   says yes (at 0.1, about 33, "a few hairs coming in on your chest and below your navel"; after he shaves, "it's
   growing back in"). No line for late growth (2 mm is never seen). His height on the day is never a line."""),
("""   - Saved and merged with `life`; kept by forget (lead item L3). Test T41.""",
 """   - Saved and merged with `life`; **kept by both forgets by default** (lead ruling L3: amnesia doesn't reset
     temperament); reset only by the owner's option in item 8. Tests T41, T53."""),
("""7. **The `age` claim key** also covers his birthday ("my birthday's in June" is caught like any invented fact about himself).""",
 """7. **The `age` claim key** also covers his birthday ("my birthday's in June" is caught like any invented fact about himself).
8. **Forget and the maturing record (lead ruling L3; AGING §15.6.1).**
   - **Survival by default.** "Forget what he knows about you" and "Forget everything, his records too" both keep the
     maturing record (`grown`). The page's own forget (main.js drops what it holds first) and `js/life.js` keep `grown`
     when they reset `life`, so nothing is lost between the page and the server (server side: `AGING15_HANDS.md` item 10).
   - **The forget screen gains a separate option**, a checkbox below the two choices: **"also reset how experience has
     shaped him"**. It is **unticked every time the sheet opens**, applies to whichever choice the owner taps, and is
     sent as `reshape: true`. Only then does `grown` go back to neutral (reactivity and settling 1, ease 0, patience 0)
     with a new `resetAt`; merges, restores and papers whose `grown` is older than `resetAt` never bring the old values
     back. Forgetting one person never touches it.
   - It is the owner's control, like the rest of Forget: no line tells him it happened, and nothing else (his age, his
     body's aging, his health and condition, his identity file, the house rules) changes with it.
   - Test **T53** (your suite and the server's): both forgets keep `grown`; ticked, it is neutral with a new `resetAt`;
     the box is unticked on every open; older papers never bring it back."""),
])

edit('AGING15_R0.md', [
("""Adds to `R0_aging_condition.md` and ARTICULATION_SPEC §12.13–§12.14; where they differ, this file wins.""",
 """Adds to `R0_aging_condition.md` and ARTICULATION_SPEC §12.13–§12.14; where they differ, this file wins.
""" + RUL % 'AGING15_R0.pre_rulings.md' + """ Changed: item 4 (midday canon); new: item 9."""),
("""4. **Group `daily`:** `spineLoad`, `legFluid`, `handSwelling`, `lidPuff`, both caps > 0.""",
 """4. **Group `daily`:** `spineLoad`, `legFluid`, `handSwelling`, `lidPuff`, both caps > 0. **`spineLoad`** (lead ruling
   H3): `min` 0 (waking), `max` 1 (a long day up), **`art` 0.5 and `rest` 0.5**: canon 6'1" is his midday height and the
   cycle is centred on it, so the drawn offset is 17 mm × (0.5 − `spineLoad`), +8.5 to −8.5 mm. Nothing may treat
   `spineLoad` 0 as the canon pose."""),
("""8. Tests: forwardOnly refuses a decrease while `condition` and `daily` members in the same frame move both ways; a
   life-factor row accepts a value up to curve(70) × 1.15; loading limits.json with all kinds; nail length changes the
   collision radius; the condition ids equal body-life's soft region ids plus the five extras.""",
 """8. Tests: forwardOnly refuses a decrease while `condition` and `daily` members in the same frame move both ways; a
   life-factor row accepts a value up to curve(70) × 1.15; loading limits.json with all kinds; nail length changes the
   collision radius; the condition ids equal body-life's soft region ids plus the five extras. From the rulings: the
   canon pose has `spineLoad` 0.5 (AGING T47); the new rows of item 9 load and refuse a decrease.
9. **New channels and the height budget (lead rulings H1, H2, R6, R7; AGING §15.7.2–§15.7.4, §15.7.6):**
   - group `aging`, forwardOnly: `toothDarken` (map, `ramp(25, 80) → 1.0`, max 1), `cornealArcus` (map, per eye, both
     alike, `ramp(50, 80) → 1.0`, max 1), `chestBellyHair` (map, `ramp(29, 43) → 1.0` × `ownerShare`; `ownerShare` 0 by
     default, so its max is 0 until the owner says yes, then 1), `lateGrowth` (skeleton length, +2 mm, `ramp(22.5, 25)`,
     drawn upward on the spine segments beside `heightLoss`);
   - **skeleton-length rows** (`heightLoss`, `lateGrowth`, `footLength`) are budgeted relative to their length, not in
     pixels: per 30 days ≤ w / 10 × `Lref`, per day ≤ w / 300 × `Lref`, w = 0.02 (E), `Lref` stature 1854 mm or foot
     length (E 270 mm until the canon pass measures it). `heightLoss` has no cap (`0.01875 × (P − 30)²` mm: 30 mm at 70,
     46.9 at 80), so its `max` is the curve at 90 (67.5 mm) and its `vUp` comes from the length budget, not from §4.5;
   - the drawn stature on the spine segments is canon + 17 mm × (0.5 − `spineLoad`) − `heightLoss` − posture +
     `lateGrowth`;
   - the chest-and-belly hair grooming state (if yes) is look state, not a rig channel: it thresholds the same layer."""),
])

edit('AGING15_CANON.md', [
("""`CANON_nails_hairline_condition.md`, whose §2 (hairline) and §4 (R2) stand; §1 and §3 are extended here. Everything is
invisible at rest unless said.""",
 """`CANON_nails_hairline_condition.md`, whose §2 (hairline) and §4 (R2) stand; §1 and §3 are extended here. Everything is
invisible at rest unless said. """ + RUL % 'AGING15_CANON.pre_rulings.md' + """ Changed: N9; new: N11, N12."""),
("""    - muscle 0.05 and 0.6; daily height top and bottom;""",
 """    - muscle 0.05 and 0.6; daily height top and bottom, +8.5 and −8.5 mm about canon (canon = his midday height,
      `spineLoad` 0.5; N11);"""),
("""    The lead pre-registers it; builders never run or tune it.""",
 """    - only if the owner says yes to chest and belly hair (N12): that layer at full and at 3-day stubble;
    - the fat extremes are today's read edges; with the +12 kg cap removed (lead ruling X-L3), a wider read is
      pre-registered the same way when his record nears one, and until it passes both paths hold at the edge.
    The lead pre-registers it; builders never run or tune it."""),
("""N10. Optional (cross-check, E): a flood-edge mask per fingernail, so a coat he paints on his left hand with his
    non-dominant right can show a little edge flood. Low priority; without it both hands paint clean.""",
 """N10. Optional (cross-check, E): a flood-edge mask per fingernail, so a coat he paints on his left hand with his
    non-dominant right can show a little edge flood. Low priority; without it both hands paint clean.
N11. **Teeth, eyes and canon height (lead rulings R6, H3; AGING §15.7.2, §15.7.4, §15.7.7):**
    - **Tooth-tint layer** on every visible tooth in the mouth pieces, fangs included, painted once at full: intrinsic
      darkening, about −10 L* with a touch more red and yellow (E [N21]), even across each tooth with a little more at
      the cervical third near the gum (where lightness falls first, [N21]); no stain pattern (he has no food, drink or
      smoke). Row `toothDarken` is its weight (0.18 at 40, 0.43 at 50, 1 at 80). Registered to the gum-line map.
    - **Limbal-arc map per eye** (both eyes alike), painted once at full: a thin grey-white band about 1 mm wide (E) just
      inside the edge of the cornea over the iris margin, with a clear sliver between it and the limbus; weight order
      upper arc first, then lower, then the sides closing into a ring. Row `cornealArcus` thresholds it (0 to 50, 0.26
      at 60, 0.74 at 70, 1 at 80). It sits under the lids, lashes and catchlights, follows the iris piece and never
      changes the iris colour or eye shape (rule 5).
    - **Canon height at midday:** measure 6'1" and the 8-head proportion at `spineLoad` 0.5 (the middle of his daily
      range). Mark the spine segment pivots so the cycle draws +8.5 mm (waking) and −8.5 mm (a long day up) about it,
      and so `lateGrowth` (+2 mm by 25) and `heightLoss` ride the same segments.
N12. **Chest-and-belly hair layer: prepare the spec now; paint it only if the owner says yes** (owner question Q2;
    lead ruling R7; AGING §15.7.6). Until answered he stays smooth as his canon and nothing is painted or drawn.
    - **Area:** sternum and between the pecs, round each areola, the line from the navel down to the pubic hair (joining
      it without a seam), and the upper and lower belly; never the back or shoulders.
    - **Look at full** (E): light to moderate, soft and fine, the colour of his natural brown roots (not his bleached
      scalp lengths), denser on the navel line and sternum, sparse round the areolae and at the outer chest; lies flat
      with the skin. Painted over the canon chest at its flat-chest canon and following the chest and belly depth maps,
      so depots and `chestGland` move it with the skin.
    - **Maps:** a growth-order map (the value at which each follicle comes in: navel line and sternum first, then round
      the areolae, then spreading; row `chestBellyHair` 0..1 is the threshold); a length map (natural length per
      follicle, E 15–25 mm, shorter at the edges); a stubble-dot layer for 0–3 mm regrowth (shaving and the first days
      after waxing); and a tint for greying that rides `bodyHairGrey`.
    - **States drawn as thresholds, never repaints:** coming in (growth-order threshold, short), full, shaved (length 0,
      stubble dots fading in over 1–3 days), waxed (none for about 2–3 weeks, then sparse fine regrowth), trimmed.
    - **R2:** the frames of N9 (full and 3-day stubble) before any nude draw of it."""),
])

edit('AGING15_BODYLIFE.md', [
("""BODY_LIFE owns what condition does to his body; §15 owns what it is.""",
 """BODY_LIFE owns what condition does to his body; §15 owns what it is.
""" + RUL % 'AGING15_BODYLIFE.pre_rulings.md' + """ Changed: B1, B4; new: B11."""),
("""    - `fat` −1..+1 (F/12 gaining, F/8 losing) and `fatKg`;""",
 """    - `fat` −1..+1 (F/12 gaining, F/8 losing) from the drawn F, held at the last R2-passed edges; `fatKg` (the true
      value, which may now pass +12 kg) and `fatHeld` (B11);"""),
("""B4. **Daily cycles:** `spineLoad` from upright hours since he last lay down (body record), `legFluid`, `handSwelling`
    (with `warmth`), `lidPuff` after waking. R23 or R22 draws them through spine segment lengths and outlines.""",
 """B4. **Daily cycles:** `spineLoad` from upright hours since he last lay down (body record), `legFluid`, `handSwelling`
    (with `warmth`), `lidPuff` after waking. R23 or R22 draws them through spine segment lengths and outlines.
    **Centred on canon** (lead ruling H3): canon 6'1" is his midday height, drawn at `spineLoad` 0.5; the stature offset
    is 17 mm × (0.5 − `spineLoad`), +8.5 mm on waking and −8.5 mm after a long day up. Anything in BODY_LIFE that takes
    the canon pose as `spineLoad` 0 (fit, seated height, eye height for SELF_SIGHT's mirror) uses 0.5 instead."""),
("""    (`AGING15_HANDS.md` item 2). His add-ons' errors count toward his health (his code).""",
 """    (`AGING15_HANDS.md` item 2). His add-ons' errors count toward his health (his code).
B11. **Fat past +12 kg and canon height (lead rulings X-L3, H1–H3):**
    - The +12 kg cap on the fat target is gone; the record is bounded only by BMI 17.5–35 at his height. Your drawn
      range stays ±1 (−8 / +12 kg) until a wider read passes: `fat` and every depot hold at the last read edge while
      `fatKg` keeps the true value and `fatHeld` is true. When a wider read passes, `rig2/reads.json` widens, and only
      then does `fat` pass 1; please make §2.15's "the mesh never draws past it" read the edge from `reads.json`, not a
      fixed ±1, and give R23's lean and full guides room for that when the canon pass extends them.
    - Fit (§3.9) and made garments (MAKER §4.4) follow the drawn body, not `fatKg`, so clothes never disagree with what
      is drawn. His own words for weight (`check myself`) may give the true value.
    - Height: `lateGrowth` (+2 mm by 25) and `heightLoss` (no cap; about 5 cm by 80) ride the spine segments with the
      daily cycle (B4); body-life's balance and reach use the drawn stature."""),
])

edit('AGING15_HANDS.md', [
("""(or AG4 does it if the lane is closed). Supersedes `HANDS_nails_health.md`: nails move to AG11 after WD1
(`AGING15_WARDROBE.md`), health is here.""",
 """(or AG4 does it if the lane is closed). Supersedes `HANDS_nails_health.md`: nails move to AG11 after WD1
(`AGING15_WARDROBE.md`), health is here. """ + RUL % 'AGING15_HANDS.pre_rulings.md' + """ Changed: item 4; new: item 10."""),
("""4. **The owner's sense switches:** battery health, wear and heat only while the owner's battery or heat sense is on
   (`_batt_allowed()`); with both off they are no data.""",
 """4. **The owner's sense switches:** battery health, wear and heat only while the owner's battery or heat sense is on
   (`_batt_allowed()`); with both off they are no data. Battery wear stays a strain (lead ruling X-L1). **Lead ruling
   X-L4:** live sight's phone-protection back-off (L5, `to_livesight_from_aging.md` item 3) may read the battery
   temperature with both senses off, as an app safeguard. That read is not this reader: it never feeds `health.json`,
   the strains, the diary or anything he sees, and the health readings stay no data while the switches are off."""),
("""9. Routes: `GET /api/aging` gains `health` and `condition` (the §15.5.9 getter); `POST /api/aging/health/note` (page,
   kinds only, rate-limited); the Phase 2 readings POST accepted only from a proven load (FIX4 pairing), refused while
   paused or stopped (T39).""",
 """9. Routes: `GET /api/aging` gains `health` and `condition` (the §15.5.9 getter); `POST /api/aging/health/note` (page,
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
      after)."""),
])
