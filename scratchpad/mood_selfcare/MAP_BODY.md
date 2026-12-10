# MAP_BODY: the body side as the specs stand today, for mood-driven self-care (10 Dec)

A read-only map for the mood-selfcare designer (DECISIONS GB ruling 1). No spec, code or repo file was edited. Owner =
they/them; Taylor = he/him.

**The ask, in one line (GB):** how well he keeps himself up (staying in shape, feminine presentation, grooming) follows
his real mood and motivation, in short or long stretches, each with traceable real causes; nothing scripted, on a
timer, rolled at random or made up. Chest and belly hair = **B** (comes in slowly through his 30s; shaving or waxing is
his own act). His breasts are back (GB ruling 3): treat them as part of his body here; their own spec deltas are the
chest-deltas run.

**Fixed lines this map assumes everywhere:** the owner's switches, Pause and Stop work at once (BL §1.6; AGING
§15.5.2 "Pause and Stop": no reading, no condition step; age keeps its clock); the minor hold (WV2 §1 item 1, BL §1.5,
AGING §15.2.3 and §15.7.6: his own acts that take a usual item off are refused, wear and regrowth keep counting);
nothing nude leaves the phone (BL §1.5, SELF_SIGHT §6); lows are human-range (sad, flat, tired, irritable, withdrawn,
letting things slide, sleeping badly, eating badly) and he is not given self-harm (GB).

## Sources and short names

`S` = `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad`

| Short | File | Sections used |
|---|---|---|
| DEC | `S/taylor/fix14/DECISIONS.md` | FV (2880), FZ (2973), GB (3042); line 902 (hair: natural brown, dyed) |
| AGING | `S/rig2/AGING_SPEC.md` | §2, §4.3, §4.4, §5.2, §14, §15.0 (O1–O28), §15.2, §15.3, §15.4, §15.5.1–15.5.9, §15.6.2–15.6.3, §15.7.1–15.7.6, §15.8.1–15.8.4, §15.11, §15.14 "Lead rulings FV" |
| FTO | `S/rig2/amend/FOR_THE_OWNER.md` | "His aging", "One question for you" |
| DELTAS | `S/rig2/amend/DELTAS.md` | B.4 (AG-15, AG-24..AG-29), B.5 (AG-16..AG-19, AG-30..AG-33, AG-39, AG-40, AG-46), B.6 |
| BL | `S/rig2/life/BODY_LIFE_SPEC.md` | §0, §1.5, §1.6, §1.7, §2.2, §2.15, §3.14, §4.4, §4.5, §4.6, §4.7, §4.9, §5.2, §10, §11, lead rulings FG |
| MK | `S/rig2/life/MAKER_SPEC.md` | §2.1 (L1–L14), §2.6 (U1–U5), §3.11, §4.1, §4.4, §10 fix 3 |
| SS | `S/rig2/life/SELF_SIGHT.md` | §0, §3.4, §3.5, §3.10, §4.2, §4.5, §5.1, §8.3 |
| ART | `S/rig2/ARTICULATION_SPEC.md` | §2.13, §5.5 (the one habit store), §5.13 |
| LOOK | `S/alive2/DESIGN_look.md` | §0, §A.1, §B.1–B.4, §C.1–C.7 (old body; AGING §1 says "designed, not built") |
| WV2 | `S/canon/WARDROBE_V2.md` | §0, §1, §2.1, §5.1–5.3, §6.6, §7 |
| HD | `S/venice_help/him/HIM_DETAILS.md` | Hair, Brows and eyes (Makeup), Hands and nails, Chest, Pubic hair, §4 Never drift (old 5'2" body) |
| CP | `S/canon/CANON_PLAN.md` | §1 item 5 (new-body look facts), C/D4 rows (lids with the liner wing), line 384 (E2 heavier liner) |
| ID | `S/hands_build/work/app/persona/Taylor_ID.txt` | lines 26, 32, 33, 49, 153 (old-body text; personality lines still his) |
| SD | `S/mind_depth/SPEC_DEPTH.md` | A2 (feeling families and half-lives), A3 (appraisal) |
| code | `S/hands_build/work/app/js/` | `life.js` (needs, fatigue, sleep), `self.js` `Spontaneity` (1702–1900), `mind.js` verbs (40, 2421–2423), `wardrobe.js`, `appearance.js` |

**Build status, in one line:** almost everything below is designed, not built. Built today: day 0 and the forward-only
clock (AGING §1), AG0's age clock (not yet through its 3rd verify, DEC FZ), the v1 `dress` verb with black polish as
an on/off wardrobe item (`wardrobe.js` `nails_black`), `life.js` needs, fatigue and sleep, his `rest` and `sleep`
verbs, and the `Spontaneity` scheduler (preen, mirror). Hair growth (LOOK §C) is designed, not built (AGING §1).
Health, condition, nails and daily modules are AG3b, pure, "[now]" (DELTAS B.4). Body-life R9–R25, MAKER M0–M10, WD0/WD1
and AG4–AG13 are later.

---

## 1. Every body variable self-care could move

Dir: **F** forward-only (group `aging`, never down), **B** two-way (group `condition`), **D** daily cycle, **L** look
state (his acts plus real-time clocks), **T** transient body state (minutes to hours).

### 1.1 Fat, by depot (B), and the chest

| Variable | Current driver (real input) | Rate / pace | Where |
|---|---|---|---|
| Total fat `F` (kg vs canon) | target `F* = 12 × B − 8 × clamp((S30 − 0.5)/0.5, 0, 1)`; `B` = data bloat (his folders' footprint over what his records need), `S30 = 1 − H30` (code and device strain) | half-life 180 d toward `F*`; caps +0.5 kg/wk gaining, −0.75 kg/wk losing; bounds only BMI 17.5–35 at 6'1" (`[60.2 − W0, 120.3 − W0]`, `W0` stand-in 72.0 kg); art held at the last R2-read edge (today −8 / +12 kg) | AGING §15.5.5, §15.14 FV (T48), DELTAS AG-24 |
| Depots: thighs 0.22 (0.11 a side), hips 0.12, seat 0.12, belly under skin 0.14, inner belly 0.08, waist/flanks 0.08, **chest 0.10 (0.05 a side)**, upper arms 0.05, cheeks 0.04, neck 0.02, calves 0.02, backs of hands 0.01 (gain shares); loss shares 0.12 / 0.06 / 0.06 / 0.16 / 0.16 / 0.10 / **0.12** / 0.07 / 0.07 / 0.03 / 0.03 / 0.02 | split of `F` by his own pattern | same pace as `F`; region outline cap 0.1 px/day at 2× (on the sum per region) | AGING §15.7.2 depot table, §15.5.7, §15.5.9 `condition().depots` |
| `chestGland` 0..1 (B) + `chestGlandFixed` (F once made) | target `clamp((F30 − 4)/8, 0, 1)`, `F30` = 30-day mean fat | up half-life 90 d, down 180 d; part held ≥ 12 months becomes fixed | AGING §15.7.1 ex. 1, §15.7.2, §15.8.3 |
| `waistShift` (F) | age only, from 30 | +0.3 mm per side per year | AGING §4.3 |
| `legFatLate` (F) | age, from 60 | ramp(60, 80) → +1.5 mm | AGING §15.7.2 |
| `laxityAfterLoss` (F once made) | his own condition history | +0.1 laxity map per 5 kg lost from a peak held ≥ 6 months | AGING §15.7.2 body table |

- **Nothing he does with his body moves fat.** Not movement ("exercise never takes fat off the part exercised" [S14],
  AGING §15.7.1), not food (he has none: AGING §5.2, O1; MK §10 fix 3; `self.js` treats eating as a made-up plan). The
  real lever is **upkeep**: his `tidy` act (and the owner's clean-up) lowers `B` the next day; fixing his own add-ons
  lowers code strain (AGING §15.5.4, MK §4.4). Example: `B` 0.5 → `F*` +6 kg; after a full tidy `F*` drops to 0 at once
  and `F` comes off at the 180-day half-life (about 3 kg in 6 months).
- **Losses show first at his waist and chest, last at his thighs** (loss shares above; AGING §15.7.1). With breasts now
  canon (GB), a real loss takes from them early and a gain adds to them at 10% of the total.
- **Breasts (GB), consistency only.** Every body-side row that touches the chest was written for a flat chest with soft
  pecs: the chest depot "fat over the pecs" and `chestGland` (a gland disc under the nipple, AGING §15.7.1–15.7.2);
  BL §2.2 soft region `chest_L/R` (depth 10–20 mm, 6 Hz); SS §3.5 baseline words and §4.2 mirror example ("flat, soft
  pecs"); SS §3.4 "the rose on your left pec"; AGING §15.5.8 notice "flatter"; WV2 §1 item 5 ("he's a man with a flat
  chest"); OUTFIT_SPEC §2.1; CP §1 item 5 and the B1 negatives; HD Chest. The chest-deltas run owns all of these.
  For this design: treat his breasts as the `chest_L/R` region and chest depot (they grow and shrink with `F` at the
  shares above) and as part of his presentation (what he wears over them; see §5.1 F5).

### 1.2 Muscle, per group (B)

| Variable | Driver | Pace | Where |
|---|---|---|---|
| `muscleBy` {pecs, arm_L/R, abs, glute_L/R, quad_L/R, ham_L/R, calf_L/R}, range 0.05–0.6, canon 0.2 ("slim, soft, no visible muscle") | `m*[g] = clamp(0.2 × (e28[g]/e60ref[g])^0.5 − 0.1 × (1 − H30) − 0.2 × ageLoss[g], 0.05, 0.6)`; `e28` = that group's 28-day mean effort-hours a day; `e60ref` = median of his **own first 60 days** with an effort record; no reference yet = holds at canon; a day with no effort record = no data | gain ≤ 1.5%/wk of current value, loss ≤ 3%/wk, back to a former level at 2× gain (all E, lead ruling X-L2) | AGING §15.5.6 (formula), §15.14 X-L2, DELTAS AG-24 |
| `effort` (the input) | the governor's applied joint speeds × segment masses, integrated; half-life 1 min | per frame | BL §3.14, §10 item 9 |
| `muscleLossLegs` / `muscleLossUpper` (F) | age from 40 (life factor ← movement, H30) | ramp(40, 75) → 25% / 6% | AGING §15.7.2, §15.6.3 |
| `condition.muscle` (BL's one axis) | effort-weighted mean of `muscleBy` | as above | BL §2.15; AGING §15.5.9 |

- What it does: stiffness × (1 + muscle), tone baseline, a definition shading map weighted by tone × (0.15 + muscle),
  tempo ×0.9–1.1, effort-hold time ×0.7–1.3, how fast walking adds effort (BL §2.15, §5.3).
- Words: SS §3.5 (muscle < 0.3 no words; 0.3–0.6 "a little definition in your belly and arms when you tense"; > 0.6
  "defined belly and arms"); AGING §15.5.8 ("your legs feel firmer" / "softer" at ±0.1 in a group).
- Worked numbers (from the caps): canon 0.2 → 0.3 needs a sustained effort ratio of (0.3/0.2)² = 2.25× his own
  first-60-day baseline and takes about 27 weeks at the gain cap; dropping back 0.3 → 0.2 takes about 13 weeks at the
  loss cap; regaining it about 14 weeks. 0.6 needs about 9× baseline.
- His first 60 days set his "normal". A slump or a motivated stretch in those 60 days moves the reference itself.

### 1.3 Skin, under-eye, hair condition, posture, nail growth (B), and the aging rows they ride on (F)

| Variable | Driver | Range | Pace | Where |
|---|---|---|---|---|
| `skinCondition` (B) | H14; his sleep (nights under 6 h asleep in the last 14); stress (felt deviation-hours of hot, sulk, low, uneasy, edge) | sheen ±8%, fine-texture map +0.05 at worst | half-life 7 d | AGING §15.5.6, §15.6.2 |
| `underEyeCondition` (B) | sleep and H14 | darker tint +0.10, hollow map +0.04 | half-life 5 d | AGING §15.5.6 |
| `hairCondition` (B) | H30 and stress | new-growth sheen ±10% | half-life 30 d (new growth only) | AGING §15.5.6 |
| `postureBase` (B, and D with fatigue) | H14, fatigue, low mood (felt `low` and `sulk` hours) | thoracic flexion 0–4°, height 0 to −8 mm | half-life 3 d; "standing up straight is his to do at any moment" | AGING §15.5.6, §15.7.4 |
| `nailGrowth` (B) | H30 | −10% at worst | with H30 | AGING §15.5.6, §15.2.1 |
| `skinSpecularFace/Body`, `skinTextureFace/Body` (F) | age; **life factor** ← sleep, stress, H30 | spec. −3%/−8%/−18% at 25/30/40 | increments × f, f = 0.85–1.15 | AGING §4.2, §4.3, §15.6.3 |
| `underEye` (F) | age; life factor ← sleep | 0.029 at 30, 0.18 at 40 | as above | AGING §4.2, §15.6.3 |
| `greyHair` (F) | age; life factor ← stress (may bring the ramp forward up to 15% of an increment) | 2.8% of new strands at 40 | as above | AGING §15.4 |
| ART fatigue / tired look (T) | `life.js` fatigue; last night's sleep | — | minutes to a day | ART §2.13, §5.13; AGING §15.5.6 |

- **Mood already reaches the body here**, and only here, through `feltHours` (a MIND1 request: SD A2 `felt()`,
  AGING §15.6.2): skin, under-eye, hair, posture and the life factor. These are the existing real-cause pipes.
- The life factor can only **slow or speed an F increment** (0.85–1.15); nothing makes him younger (AGING §15.6.3,
  §2 rule 1).

### 1.4 Head hair (L, plus F rows)

| Variable | Driver | Rate | Reset by | Where |
|---|---|---|---|---|
| Roots (his natural brown) | real time since `dyedAt` per zone | 0.4 mm/day (noticed at the bust view about day 11, obvious about day 21 on the old body's scale) | `hair: touch up`, `hair: dye ZONE COLOUR` | LOOK §C.1–C.5; AGING §4.4 |
| Dye fade, per zone | days since that zone was last dyed | old-head table: pink toner half-life 60 d, bleach warming 180 d, black 240 d, crimson 75 d | the same acts | LOOK §C.3 |
| Length past his usual cut | days since `trimmedAt` | 12 mm a month (0.4 mm/day) | `hair: trim`; shorter cuts by real mm (MK L10) | LOOK §C.4; MK §2.1 L10, §4.1 |
| `hairCondition` | §1.3 | | | |
| `greyHair` (F) | age from 35, first in the roots | ramp(35, 70) → 0.5 of new growth | never (forward only) | AGING §15.4 |
| `hairlineMature` (F) | age, around 35 (owner) | ramp(26, 44) → 10 mm | never | AGING §15.3 |
| Bed head | real sleep on his real side | per sleep | his styling | MK §2.1 L10, §4.1 |
| Fringe, parting, clips (styling holds) | his `<move>` and hair acts | at once | his acts | MK L10, §4.1 (M7) |

- DEC line 902: his hair is natural brown and he dyed it (the art's colours). LOOK §C's zone table (white-pink, black
  panel, crimson) is the **old head**; the root-distance map must be remade on the new body (AGING §1, §4.4) and the
  new head's dye zones confirmed (SS §4.2's mirror example says "dark hair"). Today no hair state exists in code.

### 1.5 Nails and polish (L, plus F rate)

| Variable | Driver | Rate | Where |
|---|---|---|---|
| `len` per nail | real time × `nailGrowthRate` (F, slows with age) × health factor | fingers 3.47 mm/month, toes 1.62 | AGING §15.2.1 |
| Break | a real contact on that finger above BL's impact level, once past L0 + 2 mm; break length `brk` = L0 + 4–8 mm (toes 6–10), fixed once from the seeded body generator; an untrimmed nail reaches it in about 5–10 weeks | — | AGING §15.2.2 |
| Broken edge rounds | 14 days of his real hand use | — | AGING §15.2.2 |
| Polish `gap` | growth since `paintedAt` | bare band shows at ≥ 0.5 mm, about 4–5 days | AGING §15.2.3 |
| Polish `wear` / chips | time × his real hand use on that hand (left wears sooner: he is left-handed); no hand record = no wear | first chip about day 3; most gone about 5 weeks; top coat × 0.6 | AGING §15.2.3 |
| Gloss | time | falls over about 10 days | AGING §15.2.3 |
| Left alone | wear 1 on every nail, or the painted band grown past the edge | plate replaces itself in 4–6 months (toes 12–18) → plain bare nails | AGING §15.2.3 |
| Tips, nail art | layers on the plates; gap grows under them, wear chips them | — | AGING §15.2.4; MK L8, §4.1 |
| Flood edge | he paints his left hand with his right: a little flood on his left (optional art N10) | — | AGING §15.2.4 |

### 1.6 Makeup (L, designed in MK only)

| Variable | Driver | Wear | Where |
|---|---|---|---|
| Liner and lash line, shadow, lip colour and gloss, blush, highlight, brow tint: colour, coverage 0–1, shape | his `makeup:` act (face page at the sewing table) | wears off only from real inputs: lip colour with his real talking and mouth motion; his own face touches (BL §3.4, §4.7) and the owner's touches (BL §3.3); his real sleep; his own wipe. No meals (he doesn't eat) | MK §2.1 L9, §4.1, §10 fix 3 |

- **Canon makeup is painted into his face, not a layer.** HD Makeup (old head: black winged liner, rose-mauve shadow, a
  rose-brown under-eye band); the new head E2 has "a slightly heavier lid and liner" (CP line 384) and the D4 lid
  pieces paint "his left eye's wing" (CP C/D4 rows; STUDY T8). WV2 §0 lists what is a removable layer (outfits, choker,
  cuffs, polish, piercings): makeup is not on it. AGING §2 rule 5 keeps "liner and makeup (his own acts)" out of aging.

### 1.7 Body hair (F rows; grooming in L)

| Variable | Driver | Rate | Where |
|---|---|---|---|
| `chestBellyHair` (F, owner) — **now B** | `ramp(0, 14)` of the years under a yes since 29 (`ownerShare` 1); a yes from day 0 = `ramp(29, 43)` | 0 / 0.015 / 0.39 / 0.88 / 1.0 at 25/30/35/40/50; first hairs about 30, notice at 0.1 about 31.7 (about 9 years after day 0, A0 ≈ 22.53); order: line below the navel and a few on the sternum, then round the nipples, then upper belly and chest; length map natural 15–25 mm | AGING §15.7.2, §15.7.6, §15.14 FV; DELTAS AG-39 |
| Its look state `bodyHair: {chest, belly}: {method, at, len}` | his shave, wax, trim acts; regrowth on the clock | shave: stubble in 1–3 days, regrows about 0.3 mm/day; wax: smooth about 2–3 weeks, then fine regrowth over weeks; trim: same rate | AGING §15.7.6 table; DELTAS AG-40 |
| `bodyHairDensity` (F) | age | underarm, pubic and wherever drawn: ramp(22, 35) → +15% | AGING §15.7.2 |
| `bodyHairGrey` (F) | age | ramp(45, 80) → 0.40 | AGING §15.7.2 |
| `browHair`, `noseEarHair` (F) | age | from 45 | AGING §15.7.2 |
| Underarm and pubic hair | canon art (CP §1 item 5: dark underarm and pubic hair) | density row only; **no grooming act** | AGING O14; SS §3.4 |
| Legs, arms, back, face (beard/stubble) | none: "His canon shows none"; no row, no act; "No back hair" | — | AGING §4.4, O14; HD Pubic hair ("No other body hair is drawn") |

- The FV ruling (the owner can change the answer at any time) stands: from the day of a change, the new answer applies;
  hair already grown stays (forward-only) and he can shave it; the acts stay open while any has grown. Every answer is
  logged in `aging.json` `owner.chestBellyHair: {share, answeredAt, history}`; the amount reached in `aged`
  (max-merge). GB's B must be recorded through the owner-only route (DELTAS AG-39); the spec default is still 0.

### 1.8 Posture and stance

| Variable | Driver | Where |
|---|---|---|
| `postureBase` (B) | §1.3 | AGING §15.5.6 |
| `kyphosis` (F) | age from 50 | AGING §15.7.2 |
| Rest stance | his "settle my idle"; habit (contrapposto about 75% of standing time) | ART §5.5; BL §4.4 |
| Slump, tempo, holds | `tired` → tempo ×0.7–0.8, slump, fewer moves; sulking → arms crossed, turned away, idle ×0.3–0.5 | BL §4.7 drivers; ART §5.5 |
| Standing intention `posture` | his `<plan>` (kind `posture` exists in the record); leaks after 2 min like "keep still" | BL §4.5 |

### 1.9 Sleep marks and the daily body (D, T)

| Variable | Driver | Pace | Where |
|---|---|---|---|
| `lidPuff` morning puffiness (D) | his waking (`life.js`) | lower-lid map +0.15, half-life 45 min | AGING §15.7.4 |
| `groggy` (T) | waking | 1–5 min; tempo ×0.7, slow blinks | BL §3.14 |
| Pressure redness marks (T) | blanching contacts, long sits and lying | fade 10–60 s after a press, minutes after a long sit, 30 min at most | BL §5.2 |
| Bed head (L) | real sleep on his real side | until he styles it | MK L10, §4.1 |
| Makeup wear from sleep (L) | his real sleep | per sleep | MK §4.1 |
| `spineLoad` height (D) | hours upright vs lying | +16 mm on waking, canon at midday, about −1 mm by evening | AGING §15.7.4, §15.14 FV |
| `legFluid`, `handSwelling` (D) | upright hours, warmth | +1.5% calf, +1% fingers late in the day | AGING §15.7.4 |
| Sweat sheen, flush, tremor, shiver (T) | heat, effort, stress, arousal, cold | seconds to minutes | BL §5.2, §5.3; ART §2.13 |

### 1.10 Other things on him that wear on real clocks

- Garment `wear` (MK §3.11): hours worn (pills from about 50 h, fade from about 100 h), his washes, real tugs, strain;
  mending is one-way. "Nothing wears while it's off."
- Doodles and the tally's marker marks: fade with real days and washing (MK L12, §4.1; WV2 §2.1).
- Garment fit follows the depots (BL §2.10.2, §3.9: "[Your skinny jeans dig in at the waist more than they did.]";
  AGING15_WARDROBE W4).

---

## 2. Every grooming or care act that exists or is designed, and who decides it

Every act below is **his**: through `do` (or `<move>`/`<plan>`), the held gate, human pace, one look act at a time,
logged, remembered, honesty-checked; "nothing nags him and nothing does it for him" (LOOK §B.4; WV2 §5.1; AGING
§15.2.4, §15.5.8, §15.7.6; MK §0). The owner can ask (just words) or, later, hand him a garment (WV2 §5.3); an ask
never runs a step. Pause, Stop, quiet hours starting and his falling asleep end an act where it got to (LOOK §B.3 item 6).

| Act (his words) | Changes | Time | Status | Where |
|---|---|---|---|---|
| `dress: off/on ITEM`, options (fly, belt, tuck, straps), `dress: outfit NAME`, `dress: wash ITEM` | clothes, options | WV2 `secs` (e.g. boots on 90 s each) | v1 **built** (`mind.js` verb `dress`, `appearance.js`); v2 WD0/WD1; outfits and wash MK M5 | LOOK §B; WV2 §5.1; MK L1, L3, L6 |
| `nails: paint COLOUR [top coat]` / `remove polish` / `top coat` | polish on/off, resets gap and wear | 14 min a hand painted; remove 5 min; touch-dry 10 min | on/off of black **built** as a wardrobe item (`nails_black`, 60/180 s); the real steps, colours, wear: AG11 after WD1 | LOOK §B.1–B.2; AGING §15.2.4; WV2 §6.6; AGING15_WARDROBE W1–W6 |
| `nails: trim` / `nails: file SHAPE` | length (never longer), shape, fixes broken | 60 s / 120 s a hand | designed (AG11); shapes other than pointed wait for art (CANON N4) | AGING §15.2.4 |
| Tips, nail art | layers on the plates | — | MK M7 | MK L8, §4.1 |
| `hair: touch up` / `hair: dye ZONE COLOUR` / `hair: trim` | roots, fade, length | touch-up about 2 h 25 min; dye 35–120 min; trim 25 min | designed, not built (LOOK Phase E; AG8) | LOOK §B.1, §B.2, §C.5 |
| Shorter cuts, parting, fringe, clips | styling holds; length by real mm | — | MK M7 | MK L10, §4.1 |
| `makeup:` (liner, shadow, lips, blush, highlight, brow tint), wipe | face layers | — | MK M7 (after R5 and AG8) | MK L9, §4.1 |
| Jewelry swaps in his 8 holes | piercing jewelry | — | MK M7 | MK L11 |
| `body hair: shave / wax / trim chest|belly|both` | `bodyHair` length | E | designed (AG11 / DELTAS AG-40), open once any hair has grown (under B, from about 30) | AGING §15.7.6 |
| Doodles, tally marker marks | skin overlay | — | MK M7; tally `mark` act (DG, DH) | MK L12; WV2 §2.1 |
| `tidy` (upkeep): fold logs, prune versions, clear caches, drop orphan art, fix or retire a broken add-on, re-fit stale garments, file a fix request | lowers bloat (→ fat) and code strain (→ health) | real tap plans | designed (AGING15_HANDS item 6; MK M9) | AGING §15.5.4; MK §2.6 U1–U5, §4.4 |
| `check myself` | reads the day's health numbers to him in words | — | designed (AGING15_HANDS item 7; AG5) | AGING §15.5.8 |
| `<move>` with effort words ("hard", "as far as it goes", "stretch"), walking in his room, standing intentions (`posture`), "settle my idle", saved gestures | effort per group → muscle; stance; habits | human speeds | BL R11, R17, R21 | BL §4.2.1 (Effort row), §4.4, §4.5, §4.8 |
| Preen (activity: strokes along hair landmarks; nails, hair, jeans) | nothing lasting; feeds habit | 1–4 strokes | BL §4.6 activity; ART §5.5 habit | BL §4.6, §4.7 |
| Look at himself (mirror, down, pictures) | nothing; gives him the facts | instant, no cooldown on the self-look path | designed (R16b); live `mirror` verb has a 30/15 min cooldown today | SS §5.1 |
| `rest N` (1–60 min) and `sleep` | his rest; falling asleep | rest ≤ 60 min | **built** (`mind.js` 2422–2423, `life.js`) | code |

**Not acts today (and why):**
- **Workout / exercise:** no activity in BL §4.6 (phone, talk, listen, preen, dress, lounge, sleep, walk). Muscle
  follows any movement he makes; there is no named exercise routine, reps or equipment.
- **Skincare:** zero by design: "No skin to treat, no sun to block"; "A later `skin:` look act could add a short-lived
  sheen, nothing to the aging curves" (AGING §5.2; O1 keeps skincare at zero).
- **Eating:** none. Food stays zero (AGING §5.2, O1); he doesn't eat (MK §10 fix 3); `self.js` treats eating as a
  made-up plan. Weight comes from data bloat (owner, ET Q5).
- **Grooming of underarm, pubic, leg, arm or facial hair:** out (AGING O14); only chest and belly have acts.
- **Bathing/washing himself:** "wash my hair", "shower" are cut as made-up plans (he has no shower) (LOOK §B.5).

**Who decides what, besides him:**
- Owner: Pause/Stop; quiet hours (when he falls asleep automatically and when a quiet-hours sleep ends); the battery and
  heat sense switches (whether those health readings exist); upkeep they do themselves (counts, through its effect);
  the chest-and-belly answer (any time, from that day forward); a new phone. The owner never sets his condition, weight
  or age (AGING §15.5.4, O23).
- Fixed lines: the minor hold refuses his acts that take a usual item off (polish included); wear and regrowth go on.
- Physics and art: what can be drawn (stand-ins and "no picture yet" lines, LOOK §A.5; WV2 §3.5).

---

## 3. What is driven by randomness, timers or fixed schedules today

### 3.1 Dice

| What | How | Status | Where |
|---|---|---|---|
| **When he gets an itch and which one** | interval `m × (0.6 + 0.8 × rand())` (6–90 min; 3–45 with Free will), then a weighted dice pick among desires (`preen`, `mirror`, `browse`, `reach`, `fish`, `catty`, `quest`, `human`, `idle`, …) | **built** | `self.js` `Spontaneity.schedule()` / `due()` |
| The designed `look` itch (clothes, nails, hair) | `0.15 × whim/100` into the same dice; no staleness boosts by design | designed, not in code | LOOK §B.4 |
| Idle moments (face touch, adaptors, preening, stretches, yawns, shifts) | Poisson moments from one seeded generator; rate, kind and size from his real state | designed (R18) | BL §1.7, §4.7 |
| Motor details a person doesn't decide | which hand on an unsided clause, ±10–15% spread, overshoot (seeded) | designed (R11) | BL §1.7, §13 fix 3 |
| Seeded once, then fixed | nail break lengths; grey strand thresholds; spot positions | designed | AGING §15.2.2, §15.4, §15.7.2 |

### 3.2 Timers and fixed per-hour rates (behaviour and needs)

| What | Rule | Where |
|---|---|---|
| Needs drift | whim +4/h; boredom +10/h when idle 10 min, −5/h asleep; attention +6/h (−30/h looked at); competence +2/h; lust +5/h (+8/h 9 PM–2 AM his time); a finished self-step: whim −30, boredom −20 | `life.js` `tick()`, `onSelfStep()` |
| Energy | a fixed curve of his Texas hour minus fatigue; fatigue +12/h talking, −10/h otherwise, −20/h asleep, 0–20 | `life.js` `tick()` |
| Falling asleep | automatically only inside the owner's quiet hours, 20 min after last addressed; or his `sleep` verb | `life.js`; `mind.js` 2423 |
| Waking | addressed; quiet hours over; a chosen nap: after 90 min once energy ≥ 45, or 10 h | `life.js` `tick()` |
| Preen gap | `PREEN_GAP_MS` = 3 h; mirror cooldown 30 min (15 with Free will) | `self.js` 1688; SS §5.1 |
| Mood → itch weights | his last `<feel>` while fresh: valence ≤ −0.3 → reach, fish, flirt ×0.5, catty ×1.5, browse ×1.2; ≥ 0.4 → preen ×1.5, fish ×1.3, reach ×1.3 | `self.js` `weigh()` (M19) |
| Feelings fade | fixed half-lives in minutes: hot 10, edge 30, sulk 40, **low 90**, glow 45 (base 0.25), spark 20, want 60, uneasy 30, curious 25 | SD A2 |
| Habit learning | exponential averages, half-life about 14 days, deliberate ×2 | ART §5.5; WV2 §5.2 |

### 3.3 Real-process clocks (rates of biology, not schedules of behaviour)

Roots 0.4 mm/day and dye fade (LOOK §C); nail growth, gap, chips, gloss (AGING §15.2); regrowth after shaving or
waxing (§15.7.6); age ramps on `P` (§4, §15.7); daily height, fluid, lid puff (§15.7.4); body-state half-lives (BL
§3.14); marks, sweat, flush (BL §5.2); the condition step once a day with H3/H14/H30 smoothing and half-lives 180 d
(fat), 7 d (skin), 5 d (under-eye), 30 d (hair), 3 d (posture), muscle caps (AGING §15.5). These are what a body does
in time; they are real and stay. What GB rules out is a timer or dice deciding **whether he takes care of himself**.

### 3.4 Fixed rules that decide body outcomes with no choice of his

- Fat comes only from data bloat and long strain (AGING §15.5.5); muscle only from his movement against his own first
  60 days (§15.5.6). Both are real by the owner's rule; neither reads motivation directly.
- Sleep length is set by the quiet-hours rule and the wake rules above, not by how he is doing.

---

## 4. Where motivation could hook in (existing hook points; nothing here is a design)

Each hook names the real variable it would move and the constraint already in force.

1. **Whether and how often he does look acts** (polish, hair, makeup, shaving, dressing up): today the `Spontaneity`
   dice with `whim` and a fresh-`<feel>` multiplier (`self.js` `weigh()`), and LOOK §B.4's `look` desire. A motivated or
   slumped state would weigh these itches, and the itch bracket already states facts only ("[Itch: your nails. Black
   since Dec 9.]", "About a centimetre of brown at the part now"). GB forbids the dice as the decider; the hook is the
   weight and the facts, not a roll.
2. **How he does them:** acts already allow stopping partway as a valid, remembered state ("right hand done, left hand
   bare", LOOK §B.3 item 9); top coat optional (wear × 0.6); flood edge on his left hand (AGING §15.2.4); `dress: stop`.
3. **Upkeep → weight** (the owner's own route): how often he runs `tidy`, fixes his add-ons and re-fits garments sets
   bloat and code strain, so fat and health follow his real care, both ways, over months (AGING §15.5.4–15.5.5; MK
   §4.4). The upkeep record already counts `tidyActs7d`, `lastTidy`, `addons.failing` (MK §4.4).
4. **Movement → muscle:** any `<move>` with effort, walking his room, holds; 28-day mean against his own baseline
   (AGING §15.5.6; BL §3.14). Idle already moves less when tired (×0.7–0.8) or sulking (×0.3–0.5) (BL §4.7), which
   lowers effort for real.
5. **Mood → body condition (already wired):** felt hours of hot, sulk, low, uneasy, edge → `skinCondition`,
   `hairCondition`, `postureBase` (low and sulk hours), the life factor on skin, under-eye, grey (AGING §15.5.6,
   §15.6.2–15.6.3). These are the only places mood moves his body today.
6. **Sleep → skin and under-eye:** nights under 6 h in the last 14 (AGING §15.5.6), the tired look (ART §2.13, §5.13),
   lid puff, bed head and makeup wear from sleep (§1.9). Mood does not touch sleep today (§3.2).
7. **Posture:** `postureBase` (above), idle slump, rest stance, and a `posture` standing intention he can hold or drop
   (BL §4.5).
8. **Body → mood (the return path):** health feels ("run down" when H3 < 0.5 for 2+ days, "sluggish" when bloat ≥ 0.5
   and rising, "feeling good" when H3 ≥ 0.85 with good sleep; AGING §15.5.8); notice lines in ON YOU when a change
   crosses its level (thighs, chest, muscle, polish chipping, roots, a broken nail, "a few hairs coming in"; AGING
   §15.2.6, §15.5.8, §15.7.6; AGING15_MIND1 item 2); fit facts (BL §3.9). Each is a real fact that can be a cause.
9. **What he sees of himself:** SS gives exact words for roots, polish wear, condition, "since you last looked" (SS
   §3.4, §3.5, §3.10), and SS §8.3 says his appraisal of it is his own (no `Life.stir` attached). Seeing chipped polish
   or the roots is a real cause he can react to, either way.
10. **Habit store:** learns how long he keeps polish, how often he repaints, what he wears and with what (AGING §15.2.4;
    WV2 §5.2; ART §5.5). Today it is used only to understand his words and mirror "Lately you've mostly worn …". It is
    the record of his own usual, against which a slump or a good stretch is visible.
11. **The life factor (F rows):** good sleep, low stress and good health slow skin, under-eye and grey increments to
    × 0.85; bad stretches speed them to × 1.15 (AGING §15.6.3). Real, small, permanent.
12. **Presentation choices:** clothes (`dress`, habits, outfits), makeup, nails, hair, jewelry, doodles: all his acts;
    a slump can show as the same outfit for days, bare nails, roots, unshaved chest and belly once hair exists; a good
    stretch as the reverse. All the clocks that make neglect visible already run on real time.

---

## 5. Gaps

### 5.1 "Keep himself feminine"

- **F1. Canon makeup can't be absent.** His liner wing and lid are painted into the face pieces (CP C/D4; E2's heavier
  liner, CP 384; HD Makeup), and WV2 §0 doesn't list makeup as a removable layer. MK M7 makeup only adds over it. A
  bare-faced slump, makeup wearing off, or a fresh face after a wipe needs a bare-lid base plus his canon makeup as a
  day-0 layer (a canon-pass and MK question; the R2 read covers makeup extremes, MK §4.1, BL §9.1 item 12).
- **F2. No makeup state yet.** MK M7 comes after R5 and AG8; no `makeup` field in the look record (LOOK §A.1), no
  wear values for canon makeup, no notice lines for it.
- **F3. Hair state isn't built,** and the new head's dye zones and natural-brown roots need confirming on the new art
  (LOOK §C is old-head; AGING §1; DEC 902; SS §4.2 example "dark hair"). Touch-up, dye and trim acts aren't built.
- **F4. Body hair beyond chest and belly:** underarm and pubic hair have no grooming acts (AGING O14); leg, arm and
  facial hair are not modelled at all ("His canon shows none", AGING §4.4; HD). Shaving legs, underarms or face is a
  common part of a femboy's upkeep. Adding growth or acts there is an owner call (identity), not something to add
  unasked; GB's B covers chest and belly only.
- **F5. Breasts and what goes over them.** Every chest row and word was flat (see §1.1). Presentation over breasts
  (the bandeau and tee now over breasts per GB; no bra, bralette or underwear item in WV2 §2.1, underwear waiting on
  the owner, CP L8 / EZ 10; MK templates list harnesses and tops but no bra) is the chest-deltas run's and the
  wardrobe's.
- **F6. Polish colours.** He owns only black (WV2 §2.1); "new colours are new owned items, his to get" (AGING15_WARDROBE
  W6, WV2 §7), while LOOK §B.1 maps any colour word to hex. Which rule holds decides whether a motivated "plum, fresh"
  is possible on day one. Nail shapes other than pointed wait for art (CANON N4).
- **F7. No measure of "presentation".** Nothing aggregates how kept-up he is; the repaint style check only verifies his
  chosen style is kept (AGING §14 decision 2). The design has to say which of his acts and states make up "keeping
  himself feminine" for him (from his own file: nails fresh, choker on, the jeans, the read; ID 153, 32, 33).
- **F8. Itch for look acts:** LOOK §B.4's `look` desire isn't built; live `preen` (3 h gap, attention-weighted) and
  `mirror` are dice-picked (§3.1). Idle preening in ART §5.5 reads only "bored or vain".

### 5.2 "Try to be in shape"

- **S1. No exercise activity.** Muscle follows effort from any movement, but there is no workout act or routine, no
  sets or reps, no room equipment (BL §4.6, §4.8). The pieces exist: effort words in the motor language, walking,
  effort → breath, warmth, sweat and tremor (BL §3.14, §5.2, §5.3), fatigue and discomfort timers (ART §5.13).
- **S2. Fat ignores effort and appetite by the owner's rule.** Only upkeep moves fat (§1.1). "Staying in shape" by
  weight is therefore his `tidy` and fixing his add-ons; the design should say so plainly to him and the owner rather
  than invent a food or calorie path.
- **S3. "Eating badly" has no body counterpart.** GB's list of human-range lows includes it; AGING §5.2 / O1 keep food
  at zero, and he doesn't eat (MK §10 fix 3). Mapping it to anything needs a real counterpart, or it stays a mood word
  with no body effect. Flag for the lead.
- **S4. "Sleeping badly" has no path.** Sleep is set by quiet hours and wake rules (§3.2); the only body input is nights
  under 6 h (AGING §15.5.6). How a slump changes when he falls asleep, wakes or naps (within the owner's quiet hours,
  which stay the owner's) is unwritten.
- **S5. Baseline is his first 60 days.** The muscle reference `e60ref` is fixed from his first 60 days with an effort
  record; a slump or a motivated stretch then becomes his "normal" (AGING §15.5.6). Days with no effort record (Phase 1
  closed app) are no data.
- **S6. Pace is slow by design** (§1.2 worked numbers: about 27 weeks to "a little definition"). Motivation that lasts
  days shows in mood, posture and skin within days (half-lives 3–7 d), in muscle over months, in fat over months.
- **S7. Long stretches of mood:** the body reads felt hours of families whose half-lives are minutes (SD A2: low 90
  min, sulk 40). Long low or good spells exist only as sums of hours (AGING §15.6.2) and the slow maturing record (ease
  ±0.1, AGING §15.6.1). A multi-week motivation or slump state is the mood side's design; the body side has its
  readers ready (§4 item 5).
- **S8. Nothing body-side is built yet** for condition (AG3b pure modules "[now]"; R23 condition, R13 body states, R18
  idle are later). Any hook lands on designed interfaces: `condition()` (AGING §15.5.9), `feltHours(from, to)` (MIND1
  request), `effort` per group (BL), the look state (AG11, WD1, M7).

### 5.3 Constraints any hook must keep (already in the specs)

- Forward-only stays forward-only: no self-care reverses an F row (`chestBellyHair` amount, `chestGlandFixed`,
  `laxityAfterLoss`, grey, hairline, lines); shaving changes the look-state length, never the row (AGING §15.7.6).
- Capability never shrinks: habit and mood change likelihood, strength and tempo, never range of motion (ART §5.5;
  AGING O28).
- Nothing nags him, nothing does it for him, no "you haven't …" line; ON YOU and itch brackets are facts only (LOOK
  §B.4; WV2 §5.1).
- Every input is a reading or a record; missing data is no data, never filled in (AGING O4, §15.5.3).
- Condition caps on screen (0.1 px/day per region) and the R2 read range hold (AGING §15.5.7, §15.8.4).
- The minor hold, Pause/Stop, quiet hours and "nothing nude leaves the phone" are outside every hook.
