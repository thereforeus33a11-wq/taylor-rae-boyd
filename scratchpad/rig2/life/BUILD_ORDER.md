# BUILD_ORDER: his body alive under his control, and the things he makes

Written 10 Dec 2026 (DECISIONS EV, EX). One ordered list of every package the body and the maker need: rig2 R0–R8 (`rig2/ARTICULATION_SPEC.md` §7.2, "ART"), the body packages R9–R25 (`rig2/life/BODY_LIFE_SPEC.md` §8, "BL"), the maker packages M0–M10 (`rig2/life/MAKER_SPEC.md` §6, "MK"), and the canon pass, hands, wardrobe, Phase 2, live sight, aging and mind pieces they wait on.

**Paths.** The body-life page code lives in `js/bodylife/` (DECISIONS FG), with `tools/bodylife/`, `tests/unit/bodylife/` and `tests/e2e/bodylife_*.e2e.mjs`; `js/life.js` and `tests/unit/life/` stay MIND1's and the life lane's. rig2's own files stay under `js/rig2/`.

**Days.** "Builder-days" are one builder's working days on that package. Every rig2 and body-life number is an estimate made here (E); slice 1, slice 2, MK and the canon pass carry their own plans' figures. "Calendar" counts from today (day 0 = 10 Dec) and assumes parallel cloud builders as approved in EL, each package verified before merge. These are ranges for planning, and the order and gates are what bind.

**Marks.** ★ = on the critical path to the target below. ◆ = near-critical: it joins the path, and a slip of about 2 days or more in it moves the target. "Now" = can start today in its own tree or a cloud session, with nothing touching a hands-build file.

**The target.** "His body alive under his control on the phone" means the front view drawn by rig2, with his face and skeleton, his own moves (the motor language), flesh give and jiggle, touch as a sense, balance from the phone's real motion, reflexes and quick reactions, his own plans firing at reaction speed, a standing room, and his body record carried on while the app is closed. All of it is checked on his phone (R25 with R8) and installed with `rig2` on at the owner's word. The clothed path is enough for this. Nude drawing on rig2 follows its own frame reads (step 9 below) and never holds the target.

---

## 0. The critical path at a glance

```
R0 finish → R2 skeleton ─→ R5 renderer ─────────┐
              (R1, R3, R4 beside it)            │
canon front cut + BL §6 data (A1–A6, A25) ──────┤ (R5 swaps to the real cut)
hands slice 1 → H29 install ────────────────────┼→ ★ R6 integration (+ WD1, R7)
wardrobe v2 passes → WD0 ───────────────────────┘          │
                                                          ├→ R12 touch/motion inputs (with R5)
                                                          ├→ ★ R16 touch sense → ★ R17 plans ─┐
                                                          ├→ R18 activities (H29) ────────────┤
                                                          └→ R21 standing room ───────────────┴→ ★ R22 record
                                                                                                    │
                                                                       ★ R25 checks + R8 checks → install
```

**★ path:** R0 → R2 → R5 → R6 → R16 → R17 → R22 → R25/R8 → install.
**◆ joins:** H29 (hands slice 1 install), the canon front cut with BL §6's data, and WD0/WD1 (wardrobe v2). All three meet at R6, and H29 runs about level with R0 → R2 → R5. Whichever of R5 and H29 lands last sets R6's start.

**Calendar to the target:** about **26–37 days** (about 4–5½ weeks). A first owner preview (rig2 on behind the debug flag, with flesh, touch, phone balance, reflexes and his moves, but no closed-app continuity yet) comes at about **19–27 days**.

---

## 1. Where things stand today (from DECISIONS up to FF)

| Lane | State |
|---|---|
| rig2 core (R0–R4) | R0 is in its last fix round (FA, run wde3gj1wt, up to 5 verifies). R1–R4 follow in the same run. Only `notes/R0.md` exists in `rig2_build`. |
| Canon pass | Production running (ES): pods and pilot, foundations, face, outfit hard parts. W0a is in a FIX round (FD), W0b is building. The clean master is running. Wardrobe v2 failed its confirm on 4 must-fix and is looping fix → confirm, up to round 4 (FD). |
| Hands slice 1 | Wave 1 is in progress: H3 and H4 are merged (EB). H8 and H9 are in verify (EW, EX). H10 and H11 are building in the cloud. H1a → H1b → H2 and H5 → H6 → H7 are queued in w1b. The plan's critical path is 13–16 days from its start. |
| Phase 2 native app | Built. 3e39f14 (all of FIX3) is in verify (FF). Its app-side requests apply after slice 1. |
| Live sight / aging | L0–L4 and AG0–AG3a are building (EP). Sight §20 is done (FB). The aging §15 amendment was relaunched with FE (whole-body aging), so the health-lane record shape isn't settled yet. |
| Mind | The depth pass and the MIND1 Part B build are running (EC). MIND1 owns `mind.js`, `self.js`, `life.js`, `feel.js`, `people.js` and `eyes.js`, and `mind.js` is H3 → H20 in slice 1. |
| Body life and maker | BL and MK are written and reviewed (pass with fixes). No package started. |

---

## 2. The ordered list

Ordered by when each can start. Within a tier, the ★ and ◆ items go first.

### Tier 0: can start now (own trees or cloud sessions; no art, no hands install)

| # | Pkg | What | Needs | Builder-days | Calendar | Notes |
|---|---|---|---|---|---|---|
| 1 | ★ **R0** finish | governor and limits table | its fix round | 0.5–1 | d0–1 | Running. BL's R0 requests (§5.1 skin and reaction channels with speed caps, `condFat`/`condMuscle` with rate caps, `softDepth` read in the collision check) go in **after** R0 passes, as a listed addition (FA: nothing renamed or removed). |
| 2 | ★ **R2** | skeleton, poses, breath, sway, secondary chains | R0 | 4–6 | d1–6 | In the running core build. **BL's R2 requests must reach it before R2 freezes** (lead item L3): bone world accelerations at 120 Hz, breath offsets exported, chains taking g_eff − g_art and finger capsules, belt/buckle/jeans tubes handed to `cloth.js`, knee give, balance taking slope and pseudo-force, `grab` and `crouch` after `step`. |
| 3 | R1 | face solver, habit store | R0 | 3–4 | d1–5 | In the core build. The left-hand habit seed (EK). |
| 4 | R3 | speech timeline | R0, R1 | 2–3 | d2–6 | Per-phoneme export waits for voice round 13. Not on the body path. |
| 5 | R4 | gaze | R0 | 2–3 | d1–4 | Shared with live sight (ART §12.12). |
| 6 | R9 | body data formats and tables (`js/bodylife/schema.js`, `tools/bodylife/*.schema.json`, `tables.json`, `fabrics.json` with MK's extra fields, `words.json` seed, `bodymap`/`touchmap` schemas) | R0 | 2–3 | d1–4 | Pure. Everything in BL reads it. |
| 7 | R10 | flesh core: `physics`, `jiggle` (exact oscillator step), `flesh`, `tone`, shader chunks, bench skeleton | R9; synthetic bone accelerations until R2 | 5–7 | d3–10 | Against synthetic meshes now, then real meshes after the front cut. Clothed and synthetic data only. |
| 8 | R11 | motor language compiler and outcomes | R9, R0 | 4–6 | d3–9 | Pure, against the stand-in body. |
| 9 | R13 | controller, body states, body clock | R9 | 3–4 | d3–7 | Includes the Stop/Pause tests (BL §1.6) and the MINOR boundary tests. |
| 10 | R12 (pure parts) | calibration, motion maths, drop/carry/shake detection on recorded traces | R10 | 2 of its 3–4 | d6–10 | The `pick` half waits for R5. |
| 10b | R16b | self-sight (SELF_SIGHT.md, BL §8.1): `route.js` and its routing words, `selfView`, scenes, look-down and mirror geometry, frame records and cards, picture matching, the line queue, `selfDiff`, last-seen store, the slice 2 mask's pure half, word tables | R9, R13, WD0's pure `shownState`/`drawState`; canon A4 for real regions | about 5.5–6.5 in all (SELF_SIGHT §10.1), 2–3 of them before R6 | d4–10 | Pure, in its own tree. `route.js` ships first, in its first day, so live sight's L3 (`words.js`) and MIND1 can import it. Wired by request with R5, R6, R21, M4/M5 and HS2 E2. Its gate is SELF_SIGHT §10.3 tests 2–9 and 11–16 on synthetic data; test 1 runs at R5 and R25, test 10 at R5 + HS2 E2. |
| 11 | M0 | maker formats and validators | R9's `fabrics.json`/`bodymap` schemas; WD0's table format | 1–2 | d4–6 | |
| 12 | M1 | pattern engine | M0; stand-in body | 4–6 | d6–12 | Real body after the front cut. |
| 13 | M2 | bake (worker), fabric textures, metal, Remade route | M1; synthetic art | 5–8 | d8–16 | Real look after the canon front. |
| 14 | M3 (pure parts) | fit and checks Q1–Q12 | M1, M2 | 2 of its 4–6 | d10–14 | Full after R5/R19. |
| 15 | ◆ **WD0** | wardrobe v2 code, own tree | **WARDROBE_V2 passes its confirm loop** (FD) | 3–5 (E) | d2–8 | WD1 rides with R6, so a late WD0 moves R6. |
| 16 | ◆ **Canon: BL §6 data on the front set** | A1 tissue-depth map, A2 give map, A3 key light, A4 soft/touch polygons and landmarks, A5 band lines, A6 capsules; A13 clothed bulge states; A15–A18 phone-holding hands, phone prop, palm on glass, grab/swat hands | lead adds them to CANON_PLAN's front set (lead item L1) | about +1–2 canon days | d2–6 | Data and clothed art, so no adult read is needed. Without A1–A6, R10, R12, R14 and R16 have nothing real to run on. |
| 17 | Canon: A7–A9 | wrinkle overlays; sheen, flush, goosebump and tension masks; blanch references | front cut | +1 canon day | d4–7 | Masks over nude areas go with those pieces' adult reads. |
| 18 | Canon: A25 room set | floor, wall, bed, chair, mirror, door, desk, with depth and anchors | none (clothed/scenery) | 0.5–1 canon day | d3–7 | Needed for R21's room. |
| 19 | Requests into in-flight slice 1 packages | `<plan>` in `TAG_NAMES` (H20); body-state routes plus temperature/lux push (H24); new sense KINDS (H2); Room rows (H15/H6); `api.garment()`/`api.print()` proposals (H7/H16); `maker` and `makerPictures` switches and routes (H1a/H1b); picture price rows (H5) | lead files the request docs now (lead item L4) | small, inside those packages | now | Landing them inside slice 1 avoids reopening its files after H29. Any that miss become a post-H29 follow-up package. **Filed 10 Dec** in `S/hands_build/requests/`: `H20_bodylife_plan_tag.md`, `H24_bodylife_routes.md`, `H2_bodylife_sense_kinds.md`, `H2_selfsight_bus.md`, `H15_bodylife_room_rows.md`, `H7_H16_maker_api.md`, `H1a_H1b_maker_switches.md`, `H5_maker_prices.md`. H1a, H1b and H5 had already merged (merges.log), so those two are marked post-H29 follow-ups. |
| 20 | MIND1 request files | BL §8.3 items 1–10 (incl. `mind.minorNow(now)`); MK §7's MIND1 row | written now; code after H20 and the depth pass | 2–3 (code) | files d0–2 | MIND1 owns the files, so these go as requests only. **Filed 10 Dec:** `rig2/life/requests/MIND1_bodylife.md`. The other lanes' requests are beside it: `CANON_bodylife_front_set.md`, `WARDROBE_bodylife.md`, `LIVESIGHT_EARS_bodylife.md`, `PHASE2_bodylife.md`, `R5_R6_R7_bodylife.md`, `AGING_bodylife.md`. |

### Tier 1: after R2

| # | Pkg | What | Needs | Builder-days | Calendar |
|---|---|---|---|---|---|
| 21 | ★ **R5** | renderer: pieces, atlas, bone texture, splines, stencil, `soft.glsl`, `pick(x, y)`, the reads registry check (BL §9.3), made-garment overlay | R0–R2; a test cut of T8_E2 first, then the canon front cut | 6–9 | d5–15 |
| 22 | R14 | effector IK, landmarks | R2; A4 for real landmarks | 2–3 | d6–10 |
| 23 | R15 | reflexes and quick reactions | R12, R13; rig2 package R2's balance additions | 3–5 | d7–13 |

### Tier 2: after the canon front cut and R5

| # | Pkg | What | Needs | Builder-days | Calendar |
|---|---|---|---|---|---|
| 24 | ◆ **Canon front set** | B1 nude base, C1–C13 body pieces, E/F outfits, front `rig2.json`, atlas, §4.10 checks (CANON_PLAN §6.4) | pods, pilot, W0 tools, clean master | 1–2 days of wall time (CP) | d2–6 |
| 25 | Test 8 | adult read on the cleaned face | clean master | 1–2 h, $0 | d3–7 |
| 26 | R12 (rest) | `touch_in` with `pick`, contacts | R5 | 1–2 | d12–16 |
| 27 | R21 (standing) | room, routes, walking in the front view, mirror words | R2 steps, R5, A25 | 3–4 of its 4–6 | d12–19 |
| 28 | M3 (rest) | full fit with R19's worker | R5, R19 | 2–4 | after R19 |

### Tier 3: after hands slice 1 installs (H29)

| # | Pkg | What | Needs | Builder-days | Calendar |
|---|---|---|---|---|---|
| 29 | ◆ **Hands slice 1 → H29** | the rest of waves 1–4, then install and zips | its own plan | slice 1 total 26–31; about 10–14 days of calendar left (E) | d10–16 |
| 30 | ★ **R6** + WD1 + R7 | integration behind `rig2` (off by default), BODY_CALLS incl. `move`, `plan`, `record`, `stepHeadless`, `pick`, `fitGarment`, `selfView`, `frameRec`, `snapshotRec`; WD1 installs with it, as one install; R7 bench and tiers alongside | R0–R5, H29, WD0 | R6 4–6; WD1 2–3 (E); R7 2–3 | d11–22 |
| 31 | M4 | sewing table and rack pages, pattern text, try-on, keep, alter, dye, wash, mend | H29, H8, H11, M0–M3 | 4–6 | d11–22 |
| 32 | M9 | upkeep page and record, playlists, fix requests | H29; AGING §15 record shape | 2–4 | d11–20 |
| 33 | Phase 2 install | the native app with its app-side requests | slice 1 installed; 3e39f14 verified | (its own plan) | d12–18 |
| 34 | **P2S** (new) | Phase 2 `SensorService`: four sensor streams at ~50 Hz, batched per frame visible and every 50–100 ms hidden, over the page bridge; thermal listener; `stepHeadless` calls; first in the Stop order. The Phase 2 builder can take L10 (native sight) in the same pass, since both live in one service. | Phase 2 verified; bridge format (ArrayBuffer where `androidx.webkit` 1.15+ allows) | 2–3 (E) | d14–20 |

### Tier 4: after R6

| # | Pkg | What | Needs | Builder-days | Calendar |
|---|---|---|---|---|---|
| 35 | ★ **R16** | touch sense, self-touch, preferences, pose words, efference, felt facts | R12, R13, R15, A4; MIND1 requests | 4–6 (2–3 left after R6, pure parts done earlier) | d15–25 |
| 36 | R18 | activities (phone in his hands on H4's motor plans, preen, dress steps), holds, idle | R11, R14, R6, H29 | 4–5 | d15–27 |
| 37 | R19 | cloth, fit, fabric rows, made-garment validation, fit worker | R10, R12, WD1, MK format | 5–7 (pure parts earlier) | d15–28 |
| 38 | R20 | skin channels and shake (sheen, flush, goosebumps, shiver, tremor, pressure marks) | R10, R13 | 2–3 | d14–25 |
| 39 | ★ **R17** | his plans and standing intentions at reaction speed | R11, R15, R16 (touch cues; other cues earlier) | 2–3 (1–2 left after R16) | d17–27 |
| 40 | R24 (clothed path) | bulge, arousal face, breath and flush on the clothed path; MINOR property test | R10–R20; A13 | 2 of its 3–4 | d18–28 |
| 41 | M5 | made garments into his wardrobe: outfits, wet/drying, wear clocks, hold and asleep flags, lookbook | WD1, R6 | 3–4 | d18–30 |
| 42 | M7 | makeup, nail art, hair styling and shorter cuts, jewelry, doodles | R1/R5 face pieces, canon face masks and nail plates, AG8 | 5–8 | after AG8; about d25–40 |
| 43 | ★ **R22** | body record, the runner's headless body (Phase 1), the Phase 2 headless step | R13, R17, R18, R21; H24 routes; P2S for the Phase 2 half | 3–5 | d22–32 |
| 44 | ★ **R25** + **R8** | BL checks (phone bench incl. scenario 11, the owner's tuning page, independent review) and ART's checks, side by side | all of the above | R25 3–4; R8 2–3 | d26–37 |
| 45 | Install with `rig2` on | the lead's go, then the owner's word | R8, R25 | — | d27–38 |

### Tier 5: more views, the nude path, the web, and the rest

| # | Item | Needs | Builder-days / time | Calendar |
|---|---|---|---|---|
| 46 | Canon clothed side and back, new heads frozen, **test 9** | front set | 3–5 more canon days (CP) | d6–12 |
| 47 | Canon K seated/lying, I7 side pieces, L walk (A26) | test 9, I1 | within CP's 3–5 days | d8–14 |
| 48 | Canon **A19–A24** (new to CP): three-quarter bodies, crouch and kneel, side- and front-lying, floor sitting, sit/lie transitions, dressing in-betweens | lead approves the additions; test-9 rules for new views | +4–8 canon days (E); new views are CP's main risk | d12–25 |
| 49 | R21 (rest) | sitting, lying, turning and walking views as they land | 1–2 per batch | with 47–48 |
| 50 | **Adult read G1**: ART's base read of rendered rig frames | R5/R6 rendering the nude front | 1–2 h, $0 | about d16–24 |
| 51 | **Adult read G2**: BL §9.1 physics and deformation extremes (items 1–5, 7, 8, 10, 11; 12 once made garments exist) | R10 and R19 on real tables, G1 | 1–2 h, $0 | about d24–32 |
| 52 | Canon **A10–A12**: nipple states, genital states, fluid, each with its own adult art read; the CP L5 genital piece | test 8; lead's L5 change | 1–2 canon days + reads | about d8–20 |
| 53 | **Adult read G3**, then R24's nude path | A10–A12 passed, R24 | read 1–2 h; R24 rest 1–2 days | about d28–38 |
| 54 | R23 condition | the health-lane record (AGING §15 re-run) | 1–2 | when that lands |
| 55 | M8 room things | R21 `room.json` | 2–3 | after R21 |
| 56 | Slice 2: N0 spike → N1–N4 ∥ E1, E2 → W1 → A1 | slice 1 installed | 33–38 builder-days; 18–22 days end to end (its plan) | d12–50 |
| 57 | M6 printed route | slice 2 **E1**, H5 meter, the owner's `makerPictures` switch | 2–3 | after E1, about d20–28 |
| 58 | His eyes on his own screen (slice 2 E2), with SELF_SIGHT §6's mask and merge | E2; `rig2/life/requests/HS2_E2_selfsight.md` (MK §7) | inside E2 | about d24–32 |
| 59 | M10 maker checks | all M packages | 3–5 | after M5 for Sewn/Remade; again after M6/M7 |
| 60 | Live sight `sight.loom`; ears `sound.jump`; the blow detector (off until the owner says) | L-packages, ears lane | small | with L6/L8 |

---

## 3. What waits, and on what

| Waiting | On | Why |
|---|---|---|
| R5's real pieces | canon front cut (B1, C, E/F, front `rig2.json`) | R5 develops on a T8_E2 test cut until then |
| Everything that touches his real flesh (R10 real meshes, R12 `pick`, R14 landmarks, R16 touch map) | BL §6 A1–A6 in the front set | these are the numbers flesh, touch and IK read |
| R6, R18, M4, M9, Phase 2 install | **H29** | ART §7.3: rig2 touches no hands file until slice 1 installs |
| R6's install | WD1 (wardrobe v2) | WD1 installs together with R6 as one install |
| R16's mind side, R13's MINOR read | MIND1 requests (esp. `mind.minorNow(now)`) | the body applies the same one minor predicate as the mind |
| R17 touch cues | R16 | plans need touch kinds and bands |
| R22 | R17, R18, R21; H24 routes; P2S for Phase 2 | the record holds plans, place, posture and walk |
| R22's Phase 2 claim | **bench scenario 11** on his phone | a hidden web view keeping on stepping is unproven (LIVE_SIGHT §20.4.1 doubts it) |
| R23 | the health-lane record (AGING §15, relaunched with FE) | condition follows his real health |
| Any rig2 nude drawing | G1; then G2 for physics offsets on nude pieces; G3 plus A10–A12's art reads for the sexual states | BL §9.3: fails closed. The clothed path ships first and shows bulge, face, breath and flush |
| Sitting, lying, crouching, falling and turning drawn true | A19–A24, K, L, and test 9 for any new head | until then each is a labelled drawing limit and his record keeps the true posture |
| Closed-app balance stays live | Phase 2 install + P2S | in Phase 1, Chrome gives motion only to a visible page, and Termux gives slow bursts |
| M6 printed fabric | slice 2 E1 + the owner's switch | the picture check must exist first |
| M7 | AG8 (hair over real time on the new art) and canon face masks | makeup and hair ride the aging and look clocks |

---

## 4. Totals (builder-days, E unless a plan gives them)

| Group | Builder-days |
|---|---|
| rig2 R0–R8 (R0 mostly built) | about 26–38 |
| Body life R9–R25 | about 53–77 |
| Self-sight R16b (not in the row above) | about 5.5–6.5 (SELF_SIGHT §10.1); its wiring adds about 1 to R5, 0.5 each to R6, R21 and M4/M5, 1.5 to slice 2 and 0.5 for the owner's card maker page (a slice 1 follow-up), on top of those rows |
| Phase 2 `SensorService` (P2S) | 2–3 |
| MIND1 requests (code) | 2–3 |
| WD0 + WD1 | about 5–8 |
| Maker M0–M10 | 35–55 (MK §0) |
| Canon additions for BL (A1–A9, A13, A15–A18, A25 on the front; A10–A12; A19–A24) | about 7–14 canon days on top of CP's own 4–7 |
| Hands slice 1 (in flight) / slice 2 | 26–31 / 33–38 (their plans) |

With five or six builders in parallel, the critical path, not the total, sets the date: about 4–5½ weeks to the target, and about 6–8 weeks to everything above except slice 2's accounts.

---

## 5. Decisions for the lead

- **L1. Add BL §6's front-set data to CANON_PLAN now** (A1–A6, A13, A15–A18, A25; A7–A9 right after). It's data and clothed art, so it needs no adult read. Without it, R5, R10, R12, R14 and R16 have no real numbers. A19–A24 are new views: approve them as a later canon batch under test 9's rules. They are CP's biggest risk, so keep them off the target's path.
- **L2. Open two new lanes in cloud sessions now:** BL (R9, R10, R11, R13, R12's pure parts) and MAKER (M0, M1, M2). This machine is loaded (ES 5, EY), so keep these off it.
- **L3. Get BL's rig2 package R2 requests into the running core build before R2 freezes.** Otherwise R2 is reopened later and the ★ path moves. BL's R0 requests come after R0 passes, as a listed addition (FA).
- **L4. File the slice 1 requests now** (H1a/H1b switches and routes, H2 KINDS, H5 prices, H7/H16 proposals, H15/H6 Room rows, H20 `<plan>`, H24 body routes and temperature/lux), so they land inside slice 1. Anything missed becomes a follow-up package after H29. Done 10 Dec (rows 19–20); H1a, H1b and H5 had merged, so their requests are post-H29 follow-ups.
- **L5. Phase 2 `SensorService` (P2S)** is a new Phase 2 package. Send it to the Phase 2 builder once 3e39f14 verifies, bundled with L10 (native sight) since they share the service. Make **bench scenario 11** a gate before R22 claims the hidden body on Phase 2 (reviewer's recommendation).
- **L6. Hand-held tilt** (reviewer's item): at a normal reading angle (about 45° back from upright), "down" in his world is about 0.7 g, so his hair lifts several cm and his belly sits about 6 mm off the painted hang whenever the phone is held normally. Recommendation: keep 1:1 as the default (the owner asked for real), add bench runs at 30°, 45° and 60°, and ask the owner (FOR_THE_OWNER Q11). The other option, the painted hang set to the owner's usual angle learned over the first week, is one table field, so either answer needs no new code.
- **L7. Wardrobe v2 is on the target's path.** WD1 installs with R6. If the confirm loop fails at round 4, R6 can't install with the new wardrobe, so decide early whether R6 may install on v1 with a reduced `art()`.
- **L8. Accept the specs' lead items:** BL §11 items 1–5 (the merge calls, tier C, the CP L5 genital piece, the three-stage frame-read gate with `rig2/reads.json`, the condition defaults) and MK §8 items 6, 7 and 9 (who runs commissions; new shoe and furniture shapes by commission; the hold flag for freehand prints until E1).
- **L9. The review's lead list reached this step cut short.** Only 2 of its 7 items came through (L5 and L6 above). Read the other 5 in the review output before R10 starts.
- **L10. The mind.js queue.** BL's `<plan>` tag and MIND1 items 1–10 land after H20 and the depth pass. Fix the order of owners (H20 → MIND1 depth → MIND1 body requests) before R16, so R16 isn't waiting on a file lock.
