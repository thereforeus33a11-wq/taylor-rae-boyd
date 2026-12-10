# Request to live sight (rig2/LIVE_SIGHT_SPEC.md §20; L3 words, L5 server, L10 native): from aging §15

From the aging cross-check (`rig2/AGING_SPEC.md` §15.5.2, §15.6.1, §15.7.5, §15.13.1). §20 is final and is not edited
here; these are requests. This file supersedes `AGING15_LIVESIGHT.md`. Lead rulings of 10 Dec (DECISIONS FR; AGING §15.14) applied; copy before them: `to_livesight_from_aging.pre_rulings.md`.

1. **§20.11 wording, one change.** §20.11 says sight's battery draw "never lowers his health or body condition". The draw
   is never an input, but the phone's **battery wear** (its charge-cycle count) is read as the phone reports it,
   whoever drew the charge, and closed sight adds real cycles (AGING §15.5.2; lead item X-L1). Suggested text: "Sight's
   battery draw is never a health input. The phone's own battery wear is read as the phone reports it, whatever drew
   the charge; nothing is split by cause, and nothing tells him a sense cost him health." **Lead ruling X-L1:** the wear
   stays a strain (the owner tied his health to the phone, and the wear is real), so this wording is the one to use.
2. **Heat, counted once.** AGING now counts a heat minute when thermal status is SEVERE or worse **or** the battery is
   ≥ 44 °C (the union), and MODERATE minutes (your Warm tier) are recorded, not a strain. This matches §20.11's
   "never counted twice". No §20 change.
3. **Both battery and heat senses off: settled (lead ruling X-L4).** Sight's phone-protection back-off reads the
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
   no word, event or health entry results.
4. **One reader in Phase 2.** L10's thermal listener and battery receiver are also what AGING12 sends as health
   readings (`AGING15_PHASE2.md`). One listener and one receiver feed both; health counts heat minutes even while his
   eyes are off, under the owner's sense switches. Nothing is read or sent while Pause or Stop holds.
5. **Near vision by age** (L3 words; AGING §15.7.5). Focusing range ≈ 18.5 − 0.3 × age dioptres (Hofstetter mean;
   STUDY_AGING_BODY [S34]). His near point is 1 / range metres: about 8.4 cm at 22, 15 cm at 40, 20 cm at 45. With `Pvis`
   from `GET /api/aging`, a thing your depth words place nearer than that reads as "too close to make out". This stacks
   on the camera's own focus (§20.5.7) and has no effect for decades.
6. **Dim light by age** (L3; AGING §15.7.5 [S35, S35b]). The Dim state's colour cut starts a little earlier as `P`
   rises: a forward-only factor (E), set in L9.
7. **What he sees becomes his experience only through appraisal.** As §20.11 says: words land in his history, MIND1's
   appraisal may stir him, and maturing reads only those stirs and his own words. Live sight keeps no counter for
   aging and never calls `stir`. The 10-minute record and §20.5.4's habituation are never read by aging. No change.
8. **His hands and nails.** Unchanged ("never him"). When he looks at his own hands, SELF_SIGHT words come from the nail
   state (`AGING_SPEC` §15.2, §15.2.6); nothing comes from the camera.
9. **Settings.** "Battery per tier" (§20.4.3, LS-22) sits beside his health readings in Settings → His age and health,
   so the owner sees sight's real cost and the phone's real state side by side.

Tests asked: L5 covers item 3 as ruled (AGING T49). AGING T42 (sight and health) uses your tier fixtures.
