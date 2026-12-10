import sys, os
D = sys.argv[1]
def apply(name, reps, slices=()):
    p = os.path.join(D, name)
    s = open(p, encoding='utf-8').read()
    for a, b, new in slices:
        i = s.index(a); j = s.index(b, i) + len(b)
        assert s.count(a) == 1
        s = s[:i] + new + s[j:]
    for o, n in reps:
        c = s.count(o)
        if c != 1:
            print(name, "COUNT", c, o[:120]); sys.exit(1)
        s = s.replace(o, n)
    open(p, 'w', encoding='utf-8').write(s)
    print("ok", name)

# ---------------- R0
apply('AGING15_R0.md', [
 ("""item 9's `vUp` and `heightLoss` `max` corrected; item 4 notes the open H3 point.""",
  """item 9's `vUp` and `heightLoss` `max` corrected; item 4 notes the open H3 point. Lead rulings FV (copy before them: `AGING15_R0.pre_lead3.md`): item 4 takes reading B (`art` and `rest` 0.9375); item 8 follows; item 9 gains the `heightLoss` term from 70 (`max` 170 mm) and moves `footLength` back to §4.5's pixels."""),
 ("""From the rulings: the
   canon pose has `spineLoad` 0.5 (AGING T47);""",
  """From the rulings: the
   canon pose has `spineLoad` 0.9375 (AGING T47, reading B);"""),
 ("""   - **skeleton-length rows** (`heightLoss`, `lateGrowth`, `footLength`) are budgeted relative to their length, not in
     pixels: per 30 days ≤ w / 10 × `Lref`, per day ≤ w / 300 × `Lref`, w = 0.02 (E), `Lref` stature 1854 mm or foot
     length (E 270 mm until the canon pass measures it). `heightLoss` has no cap (`0.01875 × (P − 30)²` mm: 30 mm at 70,
     46.9 at 80), so its `max` follows the curve: `limits.json` carries the curve at 110 (120 mm) and `apply.js` clamps""",
  """   - **skeleton-length rows** (`heightLoss`, `lateGrowth`) are budgeted relative to their length, not in pixels: per
     30 days ≤ w / 10 × `Lref`, per day ≤ w / 300 × `Lref`, w = 0.02 (E), `Lref` stature 1854 mm. `footLength` is not
     one of them (lead ruling FV): the foot lengthens from the arch and soft tissue, not bone, so it is an ordinary
     aging row on §4.5's pixels. `heightLoss` has no cap (`0.01875 × (P − 30)² + 0.03125 × max(0, P − 70)²` mm: 30 mm
     at 70, 50.0 at 80), so its `max` follows the curve: `limits.json` carries the curve at 110 (170 mm) and `apply.js` clamps"""),
 ("""   - the drawn stature on the spine segments is canon + 17 mm × (0.5 − `spineLoad`) − `heightLoss` − posture +
     `lateGrowth`;""",
  """   - the drawn stature on the spine segments is canon + 17 mm × (0.9375 − `spineLoad`) − `heightLoss` − posture +
     `lateGrowth`;"""),
], slices=[("**`spineLoad`** (lead ruling\n   H3):", "move to that value.)",
"""**`spineLoad`** (lead ruling
   H3, reading B by DECISIONS FV): `min` 0 (waking), `max` 1 (a long day up), **`art` 0.9375 and `rest` 0.9375**: canon
   6'1" is his midday height, drawn at `spineLoad` 0.9375 (4 h up, noon after waking at 8 am; E). The drawn offset is
   17 mm × (0.9375 − `spineLoad`): +15.94 mm on waking, +7.44 at 1 h, +1.06 at 3 h, −0.53 at 5 h, −1.06 by evening
   (AGING §15.7.4, §15.14). Nothing may treat `spineLoad` 0 or 0.5 as the canon pose.""")])

# ---------------- CANON
apply('AGING15_CANON.md', [
 ("""Second check (AGING §15.14 item 41; copy before it: `AGING15_CANON.pre_check2.md`): N9 and N11 point to the open H3 point.""",
  """Second check (AGING §15.14 item 41; copy before it: `AGING15_CANON.pre_check2.md`): N9 and N11 point to the open H3 point. Lead rulings FV (copy before them: `AGING15_CANON.pre_lead3.md`): H3 is reading B, so N9's daily-height frames are +16 / −2 mm and N11 measures canon at `spineLoad` 0.9375; N12 notes that the owner's answer can change."""),
 ("""    - muscle 0.05 and 0.6; daily height top and bottom, +8.5 and −8.5 mm about canon (canon = his midday height,
      `spineLoad` 0.5; N11; H3 open, see N11);""",
  """    - muscle 0.05 and 0.6; daily height top and bottom, +16 and −2 mm about canon (canon = his midday height,
      `spineLoad` 0.9375, N11; the cycle's limits +15.94 / −1.06 mm rounded outward; lead ruling FV);"""),
 ("""    - **Canon height at midday:** measure 6'1" and the 8-head proportion at `spineLoad` 0.5 (the middle of his daily
      range). Mark the spine segment pivots so the cycle draws +8.5 mm (waking) and −8.5 mm (a long day up) about it,
      and so `lateGrowth` (+2 mm by 25) and `heightLoss` ride the same segments.""",
  """    - **Canon height at midday** (lead ruling FV, H3 reading B): measure 6'1" and the 8-head proportion at `spineLoad`
      0.9375 (his midday level, 4 h up). Mark the spine segment pivots so the cycle draws +16 mm (waking; +15.94) and
      −2 mm (a long day up; −1.06) about it, and so `lateGrowth` (+2 mm by 25) and `heightLoss` ride the same segments."""),
 ("""    - **R2:** the frames of N9 (full and 3-day stubble) before any nude draw of it.""",
  """    - **R2:** the frames of N9 (full and 3-day stubble) before any nude draw of it.
    - The owner can change the answer at any time, from that day forward (lead ruling FV). Hair already grown stays
      (forward-only) and he can shave it, so once painted the layer stays in use."""),
], slices=[("      (H3 is open for the lead, AGING §15.7.4 and §15.14: `spineLoad` 0.5 is about 1 h after waking", "frames to about +16 / −2 mm.)\n", "")])

# ---------------- BODYLIFE
apply('AGING15_BODYLIFE.md', [
 ("""Second check (AGING §15.14 item 41; copy before it: `AGING15_BODYLIFE.pre_check2.md`): B4 and B11 point to the open H3 point.""",
  """Second check (AGING §15.14 item 41; copy before it: `AGING15_BODYLIFE.pre_check2.md`): B4 and B11 point to the open H3 point. Lead rulings FV (copy before them: `AGING15_BODYLIFE.pre_lead3.md`): B4 and B11 take reading B (canon at `spineLoad` 0.9375)."""),
 ("""    - Height: `lateGrowth` (+2 mm by 25) and `heightLoss` (no cap; about 5 cm by 80) ride the spine segments with the
      daily cycle (B4, H3 open); body-life's balance and reach use the drawn stature.""",
  """    - Height: `lateGrowth` (+2 mm by 25) and `heightLoss` (no cap; 5.0 cm by 80) ride the spine segments with the
      daily cycle (B4, canon at midday); body-life's balance and reach use the drawn stature."""),
], slices=[("    **Centred on canon** (lead ruling H3):", "frames to about +16 / −2 mm.)",
"""    **Canon 6'1" is his midday height** (lead ruling H3, reading B by DECISIONS FV): canon is drawn at `spineLoad`
    0.9375 (4 h up); the stature offset is 17 mm × (0.9375 − `spineLoad`): +15.94 mm on waking, +7.44 at 1 h, +1.06 at
    3 h, −0.53 at 5 h and −1.06 by evening. Anything in BODY_LIFE that takes the canon pose as `spineLoad` 0 (fit,
    seated height, eye height for SELF_SIGHT's mirror) uses 0.9375 instead. The R2 daily-height frames are +16 / −2 mm
    about canon (AGING §15.7.4, §15.8.4, §15.14).""")])

# ---------------- MIND1
apply('AGING15_MIND1.md', [
 ("""item 2's late-growth sentence says "no notice threshold", on the same perception grounds.""",
  """item 2's late-growth sentence says "no notice threshold", on the same perception grounds. Lead rulings FV (copy before them: `AGING15_MIND1.pre_lead3.md`): item 2's teeth notice is about 38, and the chest-hair lines follow any hair grown (the owner's answer can change at any time)."""),
 ("""teeth at 0.15 (about 39, "your teeth""", """teeth at 0.15 (about 38, "your teeth"""),
 ("""chest and belly hair only if the owner
   says yes (at 0.1, about 32,""",
  """chest and belly hair only once some has
   come in under the owner's yes (the owner can change the answer at any time; hair already grown stays) (at 0.1, about 32,"""),
])
