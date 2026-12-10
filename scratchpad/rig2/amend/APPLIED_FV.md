# Applied: lead rulings FV (aging), 10 Dec

Copies before the edits: `rig2/AGING_SPEC.pre_lead3.md`, `rig2/amend/DELTAS.pre_lead3.md`, `rig2/amend/FOR_THE_OWNER.pre_lead3.md`, `rig2/amend/rows_calc.pre_lead3.py`, `rig2/amend/requests/AGING15_{R0,CANON,BODYLIFE,MIND1}.pre_lead3.md`. AGING_SPEC lines 1–717 are byte-identical to `AGING_SPEC.pre_amend.md`.

One line per ruling item: file, section, what changed.

- H3 reading B: `rig2/AGING_SPEC.md` §15.7.4 (row, formula, day table, paragraph), O10, §15.7.3 `Lref`, §15.8.1, §15.10 AG3b, §15.14 (rulings table H3; "Conflict in ruling 5" replaced by "Ruling 5 (H3): reading B"; items 1, 18, 20, 25, 26, 30, 39–42 cleared of reading A) — canon at `spineLoad` `s_c` = 0.9375, offset 17 mm × (`s_c` − `spineLoad`).
- H3 arithmetic: `rig2/AGING_SPEC.md` §15.14 "Lead rulings FV" — wake +15.94 mm, 1 h +7.44, 3 h +1.06, 5 h −0.53, evening −1.06 (floor −1.0625), 16-h mean +0.47, R2 frames +16 / −2 mm.
- H3 tests: `rig2/AGING_SPEC.md` §15.9 T36 (+15.94 to −1.06 mm, inside +16 / −2) and T47 (canon at midday: +15.94 / +7.44 / 0 / −1.06 mm; `art` and `rest` 0.9375).
- H3 in DELTAS: `rig2/amend/DELTAS.md` part B intro, AG-26 (offset 17 × (0.9375 − spineLoad)), AG-29 (T36, T47), AG-44 (canon measured at 0.9375; frames +16 / −2), AG-45 (`art` and `rest` 0.9375), B.6 (corners at +16 / −2 mm), request table rows.
- H3 in requests: `AGING15_R0.md` item 4 (`art`/`rest` 0.9375, offsets), item 8 (canon pose 0.9375), item 9 (stature formula); `AGING15_CANON.md` N9 (frames +16 / −2 mm), N11 (measure at 0.9375, pivots cover +16 to −2; the open-point note removed); `AGING15_BODYLIFE.md` B4 (reading B, offsets, frames; open-point note removed), B11 (canon at midday).
- H3 owner note: `rig2/amend/FOR_THE_OWNER.md` "The rest of his body" — "he's 6'1" through the day, about 1.5 cm taller when he first wakes".
- §15.8.4 frames (second-check should-fix): `rig2/AGING_SPEC.md` §15.8.4 — daily height frames "+16 and −2 mm about canon" (limits +15.9 / −1.1 rounded outward).
- T48 oracle (a): `rig2/AGING_SPEC.md` §15.9 T48 — case 1 `B` = 2, `F*` = +24 kg, no clamp (about 17.9 / 22.5 / 23.6 kg at 1 / 2 / 3 years, passes +12 kg about day 190); case 2 `B` = 5, stops at 120.3 − `W0` = +48.3 kg about day 700; canon `W0` = 72.0 kg stated; recorded in §15.14 "Lead rulings FV".
- T48 in DELTAS: `rig2/amend/DELTAS.md` AG-29 — same two cases and `W0` 72.0 kg.
- Chest and belly hair, answer any time: `rig2/AGING_SPEC.md` §15.7.6 (once-only and 24-hour correction removed; answer changes apply from that day forward; years-under-yes rule; grown hair stays and he can shave it; acts and notice follow any hair grown), §15.8.3, §15.10 AG11, §15.11 Q2, T52 (yes, no at 38 holding 0.71, yes at 40 with no jump; several changes in a day), §15.14 rulings table R7.
- Chest and belly hair in DELTAS: `rig2/amend/DELTAS.md` AG-35 (T52 row part), AG-39 (owner record with `history`, latest wins, no 24-hour window), AG-40 (acts while any has grown).
- Chest and belly hair in requests and owner note: `AGING15_MIND1.md` item 2 (lines once any has come in); `AGING15_CANON.md` N12 (answer can change; layer stays in use); `FOR_THE_OWNER.md` question (change any time, from that day on; grown hair stays, he can shave it).
- heightLoss term from 70: `rig2/AGING_SPEC.md` O10, §15.7.2 row (50.0 at 80; 2.0 mm a year through the 70s; budget 0.0096 / 0.288 mm), §15.7.3, T45 (46.9 → 50.0, plus 38.8 at 75), §15.10 AG1, §15.14 rulings table H1, items 14, 32 (170 mm), 36, 45.
- heightLoss in other files: `rig2/amend/rows_calc.py` `quad` (+ 0.03125·max(0, P−70)²), re-run and pasted in §15.14 "Lead rulings FV"; `DELTAS.md` AG-22, AG-36, AG-45 (`max` 170 mm); `AGING15_R0.md` item 9 (curve, 50.0 at 80, `max` 170 mm); `AGING15_BODYLIFE.md` B11 (5.0 cm by 80).
- toothDarken notice about 38: `rig2/AGING_SPEC.md` §15.7.7 (39 → 38); `AGING15_MIND1.md` item 2 (39 → 38); `rows_calc.py` prints the notice ages (38.4).
- Owner note arc wording: `rig2/amend/FOR_THE_OWNER.md` "Teeth and eyes age too" — "a faint pale arc starts about 50, and most men have one by old age".
- footLength to §4.5: `rig2/AGING_SPEC.md` O15, O24, §15.7.2 `footLength` row (reason: arch and soft tissue, not bone; 0.0033 px a day, 0.099 px in 30 days), §15.7.3, T45, §15.10 AG1, items 3, 34; `rows_calc.py` `LREF`; `DELTAS.md` AG-36; `AGING15_R0.md` item 9.
- Lead rulings FV block: `rig2/AGING_SPEC.md` end of §15.14 — "Lead rulings FV (10 Dec)" with the arithmetic, the rows_calc output and changes 46–55; §15.14 title and intro name FV; §15.12 rows_calc note updated.

## Fix round 1 (after the independent check, 10 Dec)

No new `.pre_lead3` copies of the spec, DELTAS or request files (they already had one); `APPLIED_FV.pre_lead3.md` copies this log before this section. AGING_SPEC lines 1–717 are still byte-identical to `AGING_SPEC.pre_amend.md`. FOR_THE_OWNER, `AGING15_CANON.md`, `AGING15_BODYLIFE.md` and `rows_calc.py` are unchanged in this round.

- T48 `W0` range: `rig2/AGING_SPEC.md` §15.14 "Lead rulings FV", T48 paragraph — "both hold for any `W0` between 60.3 and 96.3 kg" → case 1 holds for any `W0` under 96.3 kg; case 2 reaches the bound within 3 years for `W0` from about 63 to 96.3 kg, its day depending on `W0` (about 700 at 72.0; day 1081 at 63.0, 937 at 65, 565 at 80, not within 3 years at 62 or below). Re-checked with §15.5.5's daily step (+0.5 kg a week cap, 180-day half-life, `F*` = 60): same days. §15.9 T48 and DELTAS AG-29 already used `W0` 72.0 and day 700, so they stand.
- O14 grooming acts: `rig2/AGING_SPEC.md` O14 — "if the owner answers yes" → "once the owner answers yes, and for as long as any has grown, including after a later no (§15.7.6)". Same in `AGING15_R0.md` item 9, last bullet (grooming state "(if yes)" → "once the owner answers yes, and for as long as any has grown; AGING §15.7.6"), and DELTAS AG-39 ("Notice (if yes) at 0.1" → "Notice at 0.1, once any has come in (§15.7.6)").
- `chestBellyHair` formula pointer: `rig2/AGING_SPEC.md` §15.7.2 row, DELTAS AG-39 lead text, `AGING15_R0.md` item 9 — after `ramp(29, 43) → 1.0` × `ownerShare`, added "(a function of the years under a yes since 29, §15.7.6; equals `ramp(29, 43)` for a yes from day 0)".
- `aged` covers chest hair: `rig2/AGING_SPEC.md` §15.8.3 `aging.json` row — `aged` now reads "accumulated amounts for rows with a life factor, §15.6.3, and `chestBellyHair`'s amount reached, §15.7.6, whose curve here is its `ownerShare` 1 run", so the 0 to 1.15 × curve-at-`Pmax` bounds and the max-merge clearly apply to it.
- MIND1 wording: `AGING15_MIND1.md` item 2 — the two parentheticals in a row merged: "… come in under the owner's yes, at 0.1 (about 32, …; after he shaves, "it's growing back in"). The owner can change the answer at any time, and hair already grown stays."
- Change list: `rig2/AGING_SPEC.md` §15.14 "Lead rulings FV" gains items 56–60 for these edits.
