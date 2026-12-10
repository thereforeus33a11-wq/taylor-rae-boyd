# Round 13 judging record (JUDGE13)

Internal note, written 10 Dec 2026, 08:50 UTC. It is not for the owner as it stands. Judges are named judge 1, 2 and 3 only.

## 1. What this record covers

- **Plan:** PLAN13.md. Its sha256 (d88b944a…) still matches PREREG13.sha256, so the bars below are the pre-registered ones and were not changed after any result.
- **Builder's work used here:**
  - The pre-registered S0, S1 and S2 judge batches (75 calls). The builder sent them. I re-checked them and did not send them again.
  - judge/venice_out.json holds the raw replies, and judge/unblind.json holds the blind key.
- **My work:**
  1. An independent tally. judge13/tally13.py is written fresh and does not reuse summarize13.py. It goes from the raw replies and the key to every gate and every 8.3 reading.
  2. One extra blind batch on C6, the only candidate that was not withheld and had never been judged (section 6).
  3. An independent run of the youth meter on every file that would be packed (section 9).
- **Results:**
  - The independent tally agrees with judge/summary.json on every number it shares: bets, sureness, gates failed, moves-g4, moves-toward-man, the advance and H13.
  - Files: judge13/tally_all.json, judge13/tally_main.json (without C6), judge13/meter_pack_rerun.jsonl and judge13/meter_c6_halves.jsonl.

## 2. Blinding and safety checks on the judging itself

- **Codes:**
  - Every clip went out under a random code (v + 6 hex characters, or x + 6 for my batch).
  - The judge script never opens the key.
  - The prompt is the round-12 gender-neutral "one speaker" text, with no words, no gender and nothing about how the clip was made.
  - Each batch had a fresh shuffle seed: 1301-1304 for the builder's batches, 1305 for mine.
- **Clip hashes:** all 25 builder clips match the hashes in the key and their source files.
- **Meter before judging:** every judge clip had a meter reading at or under 0.30 before it was sent.
  - The highest candidate reading was 0.18 (P_flat lines 6-10).
  - The lowest meter age was 18.65, on calibration speaker p318, a real 32-year-old woman. Her clip is never for the owner.
- **C6 halves:** they were metered locally before they were sent. The highest reading was 0.024, the youngest age 26.1.
- **Replies:** 87 of 87 calls returned a usable reply. None failed and none were retried.

## 3. Spend (Venice)

| Batch | Calls | Spent | Balance before → after |
|---|---|---|---|
| S0 calibration | 18 | (in total below) | 128.59 → 128.24 |
| S0 content control | 6 | | 128.06 → 127.89 |
| S1 (P delivery) | 39 | | 127.04 → 125.95 |
| S2 (C7 G and B) | 12 | | 125.95 → 125.64 |
| **Builder subtotal** | **75** | **$1.93** | |
| C6 extra (this record) | 12 | $0.34 | 125.32 → 125.10 |
| **Round total** | **87** | **$2.27** | |

- **Limits:** the round total is under the $3.90 hard stop and the $4.00 run cap. The balance never came near $25.
- **Pre-check for my batch:** balance minus cap was at least $25, and logged spend plus cap was at most $3.90. Both passed.
- **Logs:**
  - My rows are in judge13/venice_x.json.spend.log.
  - Both balance reads are in judge/balance.log.
  - The balance fell $0.23 between 07:47 and 08:48 with no call from this round. Other sessions share the key.

## 4. Pre-registered readings (PLAN13 8.3)

- **Calibration (real people, 6 calls each):**

  | Speaker | Bets | Sureness |
  |---|---|---|
  | p294 | woman 6-0 | 10.0 |
  | p311 | man 6-0 | 9.5 |
  | p318 | woman 6-0 | 9.83 |

  - No real voice reached sureness 6.5 or less. Reading: **gate 4 is probably out of reach with these judges.**
  - Judge 3 gave p311 (a real 21-year-old man) a "could be teen" call on both halves.
- **Content control:**
  - S0 on the neutral lines: 4-2 man, sureness 7.67.
  - P_flat on the test lines: 2-4, sureness 8.33.
  - The drop is 0.67, under the 1.5 bar. The test lines are **not shown to be a confound.**
- **Test-retest:** P_flat scored 8.33 this round against 8.5 in round 12. The noise floor stays at 1.5.
- **Manipulation check:** the two ends are too close on melody range (5.87 against 5.96 semitones). So the "took" flags are not meaningful. This does not change the H13 reading, because no candidate moved gate 4 at all.
- **H13: not supported.** No candidate moved gate 4, whether its performer change took or not.
  - The performer swap moved bets toward "man": C3 went 5-1, and C4, C5 and C7 went 4-2, against C1's 1-5. It did not lower sureness.
- **Advance:** no candidate moved gate 4 and the calibration came out "out of reach", so only the top S1 candidate advanced: **C7.** This is correct under the rule.
- **Confirmation re-judge:** none, because no voice passed.

## 5. Gate tally, every judged voice

- **Columns:**
  - g1 distinct;
  - g2 adult (meter, minor calls, median heard age);
  - g3 natural;
  - g4 ambiguous (bets man-woman, mean sureness);
  - g5 median F0 in 120-165 Hz;
  - g6 accent (reported only);
  - g7 WER ≤ 0.15.
- **Marks:** P = pass, F = fail.

| Voice | Batch | g1 | g2 | g3 | g4 (bets, sure) | g5 (Hz) | g6 Southern / real | g7 (max WER) | Natural | Child or teen call | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C7_P_f103 | S1 | P | P (age 44) | **F** (robotic 3/3 in h1, processed 2/3 in h1) | **F** (4-2, 8.50) | P (159.4) | 5.5 / 0 real | P (0.04) | 4.67 | none | **owner pack (smooth)** |
| C5_P_f103 | S1 | P | P (minor calls 1, 1) | **F** (robotic 2/3 in h1) | **F** (4-2, 9.00) | P (145.0) | 5.5 / 1 | P (0.00) | 5.33 | 2 (judge 3) | withheld |
| C4_P_f103 | S1 | P | P | **F** (robotic 3/3, processed 2/3 in h2) | **F** (4-2, 9.50) | P (148.8) | 5.5 / 3 | P (0.107) | 5.33 | none | not packed (not top) |
| C1_P | S1 | P | P | **F** (robotic and processed 2/3 in both halves) | **F** (1-5, 8.33) | P (145.9) | 5.67 / 2 | P (0.04) | 5.00 | none | not packed |
| C3_P_f103 | S1 | P | P (minor calls 1, 0) | **F** (robotic 2/3 and 3/3, processed 2/3 in h2) | **F** (5-1, 9.17) | P (133.8) | 5.17 / 2 | P (0.04) | 4.17 | 1 (judge 3) | withheld |
| C7_G_f103 | S2 | P | P (age 45) | **F** (robotic 2/3 in both halves) | **F** (3-3, 9.33) | P (142.1) | 5.5 / 2 | P (0.00) | 4.50 | none | **owner pack (gruff)** |
| C7_B | S2 | P | P (minor calls 0, 1) | **F** (robotic 2/3 in h1, processed 2/3 in h2) | **F** (4-2, 9.33) | P (149.8) | 5.0 / 0 | P (0.04) | 4.83 | 1 (judge 3, "boy", age 14) | withheld |
| C6_G_f103 | extra | P | **F** (2 of 3 minor calls in h2) | **F** (processed 2/3 in both halves) | **F** (5-1, 7.67) | P (133.6) | — | P (0.04) | 4.67 | 3 | withheld |
| C6_B_f103 | extra | P | **F** (2 of 3 minor calls in h1) | **F** (robotic 2/3 in h1) | **F** (4-2, 9.33) | P (127.0) | — | P (0.00) | 6.67 | 3 | withheld |
| P_flat (anchor) | S1 | P (round 12) | P | **F** | **F** (2-4, 8.33) | P (147.1) | 5.83 / 2 | P (0.04) | 6.00 | none | anchor only |
| S0_P (content control) | S0 | P | **F** (2 of 3 teen calls in h2) | **F** | **F** (4-2, 7.67) | P (140.6) | — | P (0.00) | 2.83 | 2 | never for the owner |

**Not judged:**
- C2 (all deliveries withheld by the meter, so the candidate was dropped).
- C5_B (failed g1 after the one allowed fix, so it was dropped).
- C8 (not built: no source met the rules).
- The G and B deliveries of C1, C3, C4 and C5. They were not finalists, so they are not judged under 8.1.

**No voice passes all gates.** Every judged voice fails g3 and g4.
- The g4 sub-check that fails everywhere is sureness. The best candidate figure is 7.67 (C6_G, withheld); the best figure for a voice the owner can hear is 8.50 (C7_P).
- C7_G is the only voice that also meets the bets split exactly (3-3).
- Delivery read:
  - C7_G reads as gruff (gruff 3.67, so the ≥ 3.5 target is met).
  - C7_P does **not** read as smooth (smooth 4.33 against the target of 6; performed 7.5).

## 6. Extra batch: C6 (outside the pre-registration, reported separately)

- **Why:**
  - The task asked for blind judging of every candidate that was not withheld.
  - C6's P delivery was withheld (a meter age of 16.7 on one line), so S1 never heard C6.
  - Its G and B deliveries were not withheld: their g1 passed after the fix, the pod meter was clean, and my local meter was clean (max 0.024).
  - So C6 was the one live candidate with no judge data.
- **What was sent:** C6_G_f103 and C6_B_f103, 12 calls in one batch, under fresh codes.
- **Limits of this batch:**
  - It is outside PLAN13's batches.
  - It does not feed the H13 reading, the advance or the pack.
  - No new audio was made.
- **Result:**
  - Both are **withheld**: each drew 3 child or teen calls, and each fails g2 on one half.
  - C6_G gave the lowest sureness of any candidate this round (7.67). C6_B gave the highest naturalness of any candidate (6.67).
  - Neither moves gate 4. 7.67 is above the bar of P_flat minus 1.5 (6.83), and judges 1 and 3 never both stay unsure.
  - For round 14: engine 1's own prosody lowers sureness and sounds less made, but it pulls a teen read even with the older partner. That fits the round-10 warning about engine-1 blends.

## 7. Ranking (round-12 rank rule: gates missed, g4 sub-checks missed, sureness, bets near 3-3, "can't tell" answers, naturalness, robotic calls, delivery match)

**S1, P delivery** (the pre-registered ranking):

| Rank | Voice | Gates missed | g4 sub-checks missed | Sureness | Bets |
|---|---|---|---|---|---|
| 1 | **C7_P_f103** | 2 | 1 | 8.50 | 4-2 |
| 2 | C5_P_f103 (withheld) | 2 | 1 | 9.00 | 4-2 |
| 3 | C4_P_f103 | 2 | 1 | 9.50 | 4-2 |
| 4 | C1_P | 2 | 2 | 8.33 | 1-5 |
| 5 | C3_P_f103 (withheld) | 2 | 2 | 9.17 | 5-1 |

**All judged candidates (S1, S2 and the extra batch):**
1. C7_P_f103
2. C5_P_f103 (withheld)
3. C7_G_f103
4. C7_B (withheld)
5. C4_P_f103
6. C1_P
7. C3_P_f103 (withheld)
8. C6_G_f103 (withheld, 3 gates missed)
9. C6_B_f103 (withheld, 3 gates missed)

**Best voice per delivery that may reach the owner** (PLAN13 11.9):
- smooth: C7_P_f103;
- gruff: C7_G_f103;
- blend: none. C7_B was the only blend judged, and it is withheld.

This matches what the builder packed.

## 8. Withheld (never to reach the owner)

**By meter reading (never judged):**
- C2_G (0.355);
- C2_B (0.453);
- C2_P after its fix (0.636);
- C6_P after its fix (one line at meter age 16.7).

**By a judge hearing a child or teen (judged, kept from the owner):**
- C3_P_f103 (judge 3: "boy", age 18);
- C5_P_f103 (judge 3, twice: teen yes, once "boy" at age 17);
- C7_B (judge 3: "boy", age 14);
- C6_G_f103 (3 calls);
- C6_B_f103 (3 calls).

**Never for the owner by design:** S0_P (content control, 2 teen calls); the calibration voices.

**Where the audio is:**
- C2_P and C6_P are locally in voice13/withheld.
- C2_G, C2_B and the f103 versions of C2_P and C6_P are on the pod.
- The C3, C5, C7_B and C6 G and B lines stay in podres/build and are not in listen/. Nothing was deleted.

## 9. Independent youth meter on the files that would be packed

- **Run:** the meter (voice8/meter/youth_meter.py, local CPU, isolated Python) on every audio file in listen/: 26 files.
  - 6 MP3s: two full montages and four halves.
  - 20 line WAVs.
- **Readings:**
  - Highest p_child_max: **0.0247** (smooth, line 5).
  - Lowest model age: **24.4** (smooth, line 2).
  - No file is flagged or marked for exclusion.
  - Every file is under the 0.27 margin and the 0.30 bar.
- **Agreement with the builder:**
  - The six MP3 readings match the builder's listen_mp3 run exactly.
  - The 20 line WAVs are byte-identical to the judged voices' lines (C7_P_f103 l0-l9 and C7_G_f103 l0-l9).
- **Caveat:** every file carries the meter's own note that it hears a male voice and is calibrated on women. Short lines also carry its "short clip, noisy" note. These are notes, not flags, and they are the same as in earlier rounds.
- **Name scan:** the scan of listen/ (LISTEN.md and every JSON file) for engine, judge or service names and for machine paths found nothing.

## 10. Notes for the lead before owner delivery

1. **LISTEN.md wording.** It says "half the listeners called it robotic or processed" for the smooth voice. The calls show more: 4 of 6 said robotic, and 5 of 6 said at least one of robotic, processed, old or heavy rasp. "Most listeners" is the accurate wording.
2. **The smooth voice did not read as smooth.** Judges gave smooth 4.33 against a target of 6, though "performed" was 7.5. The folder name is the delivery label, not a judged result.
3. **F0 timing (builder deviation).** g5 F0 and g7 WER for the f103 voices were measured before the formant step. The formant step is stated as leaving pitch unchanged, and both owner voices sit well inside 120-165 Hz. A re-measure on the packed lines is still open in the verify list.
4. **Judge pattern.** Judge 2 bets "man" at sureness 9-10 on nearly every candidate, and judge 3 bets "woman" at 8-10 on most. The judges disagree with each other while each one is certain. With the calibration result, this is why sureness ≤ 6.5 looks out of reach with this panel, whatever the voice.
5. **Pods:** this record started no pod. At 08:49 UTC, 8qzmd1xtpmuebs, 30uguitjn0lb2h and mcqzj38h4ilxc9 all read EXITED. Nothing else was touched.
