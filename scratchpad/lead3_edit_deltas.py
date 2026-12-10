import sys
P = sys.argv[1]
s = open(P, encoding='utf-8').read()
R = []
def r(o, n): R.append((o, n))

r("""`heightLoss` uncapped, `lateGrowth` on at about 2 mm, canon at midday height with the daily cycle centred (H1–H3; H3's two halves conflict under the 1 h `spineLoad` model, so
reading A, canon at `spineLoad` 0.5, stands until the lead chooses: AGING §15.7.4, §15.14);""",
  """`heightLoss` uncapped, `lateGrowth` on at about 2 mm, canon 6'1" at his midday height (H1–H3; H3 settled as reading B
by DECISIONS FV: canon at `spineLoad` 0.9375, AGING §15.7.4, §15.14);""")
r("""**Second check (10 Dec; AGING §15.14 items 39–45).** Copy before it: `rig2/amend/DELTAS.pre_check2.md`. AG-29's T47
is relabelled "canon at `spineLoad` 0.5, H3 open"; AG-44 points to the open H3 point; AG-37 says "no notice threshold" on perception grounds.""",
  """**Second check (10 Dec; AGING §15.14 items 39–45).** Copy before it: `rig2/amend/DELTAS.pre_check2.md`. AG-29's T47
and AG-44 pointed to the open H3 point (settled by FV, below); AG-37 says "no notice threshold" on perception grounds.

**Lead rulings FV (10 Dec; AGING §15.14 "Lead rulings FV").** Copy before it: `rig2/amend/DELTAS.pre_lead3.md`. Edited
in place, marked "FV:": AG-22, AG-26, AG-29, AG-35, AG-36, AG-39, AG-40, AG-44, AG-45 and B.6. In one line each: H3
reading B (canon at `spineLoad` `s_c` = 0.9375; +15.94 mm on waking, −1.06 mm by evening; R2 frames +16 / −2 mm);
T48 on oracle (a) with two cases and canon `W0` 72.0 kg; the owner can change the chest and belly hair answer at any
time, from that day forward, hair already grown stays and he can shave it; `heightLoss` gains 0.03125 × max(0, P − 70)²
(50.0 mm at 80); `toothDarken` noticed about 38; `footLength` back on §4.5's pixels.""")
# AG-22
r("""`raw()` gains the curve type `quad` (`heightLoss`: 0.01875 × max(0, P − 30)² mm).""",
  """`raw()` gains the curve type `quad` (`heightLoss`: 0.01875 × max(0, P − 30)² mm; **FV:** + 0.03125 × max(0, P − 70)² mm, 30.0 mm at 70 and 50.0 at 80).""")
# AG-26
r("""**Rulings (H3):** the drawn offset is centred: `heightMm = 17 × (0.5 − spineLoad)` (+8.5 mm on waking, −8.5 mm after a long day up); canon is `spineLoad` 0.5, never 0. **Check:** under the 1 h rise half-time `spineLoad` passes 0.5 about 1 h after waking and is about 0.94–0.97 at noon (canon − 7.4 to − 8.0 mm), so "midday height" and "centred" conflict; build to 0.5 (reading A) until the lead rules (AGING §15.7.4, §15.14); if the lead picks reading B the offset becomes 17 × (`s_c` − `spineLoad`) with `s_c` ≈ 0.90–0.95. |""",
  """**Rulings (H3), FV: reading B.** Canon 6'1" is his midday height: `heightMm = 17 × (S_C − spineLoad)` with `S_C` = 0.9375 (`spineLoad` after 4 h up, noon after waking at 8 am; E): +15.94 mm on waking, +7.44 at 1 h, +1.06 at 3 h, −0.53 at 5 h, −1.06 by evening (−1.0625 at `spineLoad` 1). Canon is `spineLoad` 0.9375, never 0 or 0.5 (AGING §15.7.4, §15.14). |""")
# AG-29
r("""**Rulings:** T36 reads ±8.5 mm about canon; new **T47** (canon at `spineLoad` 0.5, H3 open) and **T48** (fat past +12 kg, BMI bounds, held edge, `fatHeld`); the ledger replay accepts states past +12 kg. |""",
  """**Rulings, FV:** T36 reads +15.94 to −1.06 mm about canon (inside the R2 frames +16 / −2 mm); new **T47** (canon at midday, H3 reading B: canon + 15.94 / + 7.44 / 0 / − 1.06 mm at `spineLoad` 0 / 0.5 / 0.9375 / 1; `art` and `rest` 0.9375) and **T48** on oracle (a) (AGING §15.9): full health; canon `W0` = 72.0 kg (stand-in until CANON N6, BMI 20.9; BMI 35 at `F` = +48.3 kg); case 1, `B` = 2 for 3 years then a clean-up, with `W0` 72.0 and unknown: `F*` = +24 kg with no clamp, `F` passes +12 kg about day 190 and approaches +24 kg (about 17.9 / 22.5 / 23.6 kg at 1 / 2 / 3 years), the BMI bound never acts, `fatHeld` clears after the clean-up; case 2, `B` = 5 for 3 years: `F` reaches 120.3 − `W0` = +48.3 kg about day 700 and stops at BMI 35; both: drawn at the last read edge, `fatKg` true, `fatHeld` true; the ledger replay accepts states past +12 kg. |""")
# AG-35
r("""**T52**'s row part (chest and belly hair unanswered, no, yes at day 0, yes at 36). | [build-to] |""",
  """**T52**'s row part (chest and belly hair unanswered, no, yes at day 0, yes at 36; **FV:** yes then no at 38, holding at 0.71 and never down, then yes again at 40 with no jump; several changes in one day, the last applies). | [build-to] |""")
# AG-36
r("""New measure kind **`length`** for skeleton-length rows (`heightLoss`, `lateGrowth`, `footLength`), each with `Lref` (stature 1854 mm; foot 270 mm, E, until the canon pass measures them):""",
  """New measure kind **`length`** for skeleton-length rows (`heightLoss`, `lateGrowth`), with `Lref` (stature 1854 mm, E, until the canon pass measures it at `spineLoad` 0.9375):""")
r("""**Check:** T11's built check (frozen §9) applies the `length` kind to these three rows (AGING O24, T45); on §4.5's pixels `heightLoss` (0.37 px per 30 days at 70) and `lateGrowth` would fail it. `heightLoss` uses `quad` with no cap (30.0 mm at 70, 46.9 at 80). |""",
  """**Check:** T11's built check (frozen §9) applies the `length` kind to these two rows (AGING O24, T45); on §4.5's pixels `heightLoss` (0.37 px per 30 days at 70) and `lateGrowth` would fail it. `heightLoss` uses `quad` with no cap. **FV:** `quad` gains + 0.03125 × max(0, P − 70)² (30.0 mm at 70, 38.8 at 75, 50.0 at 80; at most 0.288 mm in 30 days to 90, of 3.71); T45 at 80 reads 50.0 ± 0.1 mm. `footLength` leaves the `length` kind and is checked on §4.5's pixels like every other row (it lengthens from the arch and soft tissue, not bone; 0.0033 px a day, 0.099 px in 30 days at 2×). |""")
# AG-39
r("""Owner record `owner.chestBellyHair: {share, answeredAt, startP}` in `aging.json`, max-merged like the birthday and corrected once within 24 hours; when the answer comes after 29 the ramp starts at `startP` (same width), so nothing appears at once.""",
  """Owner record `owner.chestBellyHair: {share, answeredAt, history}` in `aging.json`. **FV:** the owner can change the answer at any time; the new answer applies from that day forward and the latest `answeredAt` wins on merge. The row counts years under a yes since 29 (`ramp(0, 14)` of that time, so a yes from day 0 is `ramp(29, 43)` and a yes at 36 starts at 36, nothing appearing at once); under a no it holds where it is, never down; the amount reached is kept in `aged.chestBellyHair` (max-merge). Hair already grown stays, and he can shave it.""")
# AG-40
r("""| AG-40 | AG11 look state, only if the owner answers yes to chest and belly hair |""",
  """| AG-40 | AG11 look state, once the owner answers yes to chest and belly hair (**FV:** and for as long as any has grown, whatever the current answer) |""")
r("""Build to AGING §15.7.6 when the answer is yes; nothing if no. |""",
  """Build to AGING §15.7.6 when the answer is yes; nothing while no hair has grown. |""")
# AG-44
r("""canon measured at `spineLoad` 0.5 (midday height; H3 open, so the R2 daily frames wait for the lead, AGING §15.14);""",
  """canon measured at his midday height, `spineLoad` 0.9375 (**FV:** H3 reading B; the R2 daily-height frames are +16 and −2 mm about canon, AGING §15.8.4, §15.14);""")
# AG-45
r("""`lateGrowth` in group `aging`; `spineLoad` `art` 0.5.""",
  """`lateGrowth` in group `aging`; `spineLoad` `art` and `rest` 0.9375 (**FV:** H3 reading B).""")
r("""`heightLoss` `max` follows the curve (the curve at 110, 120 mm, with `apply.js` clamping at curve(`Pvis`)), not the curve at 90.""",
  """`heightLoss` `max` follows the curve (the curve at 110, 170 mm since FV's added term, with `apply.js` clamping at curve(`Pvis`)), not the curve at 90.""")
# B.6
r("""gland 0, hairline 0, nails bare-short, daily height top, +8.5 mm about canon) and fullest. Inside those ranges no""",
  """gland 0, hairline 0, nails bare-short, daily height top, +16 mm about canon) and fullest (daily height bottom, −2 mm;
  FV: H3 reading B, the cycle's limits +15.94 / −1.06 mm rounded outward). Inside those ranges no""")
# request table
r("""rulings: `spineLoad` art 0.5, item 9 (new rows, length budget); check: item 9 `vUp` = max/60 per second, `heightLoss` `max` follows the curve, item 4 notes the open H3 point |""",
  """rulings: `spineLoad` art 0.5, item 9 (new rows, length budget); check: item 9 `vUp` = max/60 per second, `heightLoss` `max` follows the curve; FV: item 4 `art` and `rest` 0.9375 (reading B), items 8 and 9 (`heightLoss` term from 70, `footLength` on §4.5) |""")
r("""rulings: N9 heights, N11 (teeth, arc, midday canon), N12 (chest and belly hair layer, if yes) |""",
  """rulings: N9 heights, N11 (teeth, arc, midday canon), N12 (chest and belly hair layer, if yes); FV: N9 and N11 frames and pivots at +16 / −2 mm, canon at `spineLoad` 0.9375; N12 answer changeable |""")
r("""rulings: B4 centred daily height, B11 (fat past +12 kg, midday canon) |""",
  """rulings: B4 daily height, B11 (fat past +12 kg, midday canon); FV: B4 and B11 state reading B (canon at `spineLoad` 0.9375) |""")
r("""check: two unruled sentences dropped (items 2 and 8) |""",
  """check: two unruled sentences dropped (items 2 and 8); FV: item 2 teeth about 38, chest-hair lines once any has grown |""")

for o, n in R:
    c = s.count(o)
    if c != 1:
        print("COUNT", c, o[:140]); sys.exit(1)
    s = s.replace(o, n)
open(P, 'w', encoding='utf-8').write(s)
print("ok", len(R))
