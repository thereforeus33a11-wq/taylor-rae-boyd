# Request to the health lane (AGING_SPEC §15, the run now amending it): his condition record, its words for his mind, and regional fat that lines up with the body

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md` §2.15, §8.3 "Aging", §8.4 "Health lane")
and the maker lane (MK = `rig2/life/MAKER_SPEC.md` §4.4, §7 AGING row). BUILD_ORDER row 54 (R23) and rows 32, 41;
DECISIONS FG (lead ruling: BL's condition distribution and the 0.6 kg/week cap stand until AGING §15 settles them),
ET 5 and FE (the owner: his weight and condition follow his real health, both ways; any region can change on its own).
Owner: the aging and health lane (`rig2/AGING_SPEC.md` §15). BL owns what a condition does to his body physically
(`js/rig2/phys/condition.js`, R23); §15 owns what his condition **is**.

## 1. The condition record (what R23 reads)

One slowly changing record, written by the health lane, read by R23 and by the maker (re-fits):

```
condition = { fat: -1..+1,        // whole-body, relative to canon (0 = the canon art); +1 ≈ +12 kg of fat, -1 ≈ -8 kg
              muscle: 0..1,       // canon 0.2: slim, soft, no visible muscle
              depots: { <region id>: -1..+1, ... },   // regional fat, see §3; absent = follow the whole-body pattern
              at: <ms>, why: "short words for his mind" }
```

- **Two axes and both directions** (BL §2.15, §10 item 5): fat and muscle move separately, up and down.
- **Rate caps until §15 settles them** (lead ruling): fat no faster than the equivalent of **±0.6 kg a week**; muscle no
  faster than 0.02 a week. R0 holds them as the channels `condFat`, `condMuscle` with speed caps (already requested;
  R0b in the core build). If §15 sets other figures, R0's caps follow §15.
- **The distribution until §15 settles it** (lead ruling): BL §2.15's male pattern weighted to his curvy build (E):
  belly 0.9, hips 0.7, seat 0.7, inner thighs 0.6, chest 0.5, upper arms 0.5, face 0.35, calves 0.2.
- Where it lives and how it is written (file, lease, epoch) is §15's; R23 reads whatever §15 names, through one getter.

## 2. Its words for his mind

His mind hears about changes from the health lane, not from physics (BL §2.15). Asked of §15:
- the `why` field, in plain body words, written when the record moves past a felt threshold ("you've put a little
  weight on around your belly", "your arms are firmer");
- delivered as his other health facts are (into IN YOU or a turn fact, through MIND1's existing path), never as
  numbers unless he asks (`body: numbers`, MIND1 request item 5);
- physics adds only measured fit facts when they cross a felt threshold ("[Your skinny jeans dig in at the waist more
  than they did.]", BL §3.9), so the two never say the same thing twice.

## 3. Regional fat depots line up with §15's regions

The owner (FE): he can gain or lose in only his thighs, or only his chest. So the record carries regional depots, and
their ids must be ones the body can draw:
- **Use BL's soft region ids** (BL §2.2): `belly`, `chest_L`, `chest_R`, `hip_L`, `hip_R`, `thigh_L`, `thigh_R`,
  `uarm_L`, `uarm_R`, `calf_L`, `calf_R`, `cheek_L`, `cheek_R`, `seat_L`, `seat_R` (back and seated views), or give a
  mapping from §15's regions to these in the record's schema. A region §15 adds that the body has no soft region for
  (neck, chin, back) is named, and R23 lists it as a drawing limit until canon art covers it.
- A depot moves the tissue depth of its region only (h₀ × (1 + k_r·depot), BL §2.15); the whole-body `fat` stays the sum
  that the rate cap applies to.
- The repaint threshold is shared: R23's outline shift and AGING's `waistShift` add, and the aging lane's threshold
  (2 px or 0.20 shading weight) applies to the **sum** (BL §2.15, §8.3). Any repaint re-opens the nude path's frame
  reads (BL §9.2).

## 4. The maker's side (MK §4.4, §7)

- Read the upkeep record (MK §4.4: counts only, never estimated) for his health, as ET 5 says.
- Tell the maker when his condition changes past 0.1, so made garments re-fit (BL §2.10.6, §2.15). Upkeep → health
  wiring waits for §15 (DECISIONS FG).

## Tests that show it's done

- Schema: a record with `fat`, `muscle`, `depots`, `at`, `why` validates; a depot id that is neither a BL soft region nor
  in the mapping is refused with its name.
- Caps: a requested jump of +2 kg in a day is spread at ≤ 0.6 kg a week (or §15's figure); muscle ≤ 0.02 a week; both
  move down as well as up.
- Distribution: with no depots, R23's per-region depth equals BL §2.15's weights × `fat`; with `thigh_L` and `thigh_R`
  depots only, only the thighs change.
- Words: a change past the felt threshold yields one `why` line; a small change yields none; no numbers unless asked.
- Repaint: R23's shift plus `waistShift` crossing the shared threshold raises one repaint flag, not two.

## When it can land

When AGING §15 is written (the amendment run relaunched with FE). Until then R23 waits (BUILD_ORDER row 54) and BL's
defaults stand. M9's upkeep record (row 32) can ship first; it feeds §15 once §15 reads it.
