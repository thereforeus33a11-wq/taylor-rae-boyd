# Round 13 build record (voice13)

Plan: PLAN13.md as reviewed; the pre-registration hash is in PREREG13.sha256. The run used the plan's file names. Everything below is under the voice13 scratchpad folder. No audio is in any git repo.

## Pod (start, stop, cost)

| Pod | Start requested | Stop sent | Confirmed stopped | Hours | Approx. $ |
|---|---|---|---|---|---|
| 8qzmd1xtpmuebs (taylor-voice-4) | 2026-12-10 05:53:01 UTC | 07:32:23 UTC | EXITED at 07:32:28 and again at 07:44:03 | 1.656 | 4.45 |

- Start attempts on all three allowed pods failed for lack of free GPUs from 05:38:47 until 05:53:01. Failed attempts are not billed.
- No other pod was started or created.
- 2xflndcnslwqgy, volume pzgwdzite9, xtwd3p8rp74p0b, canon-views and canon-paint were never touched.
- GPU total for the run: 1.66 h. Caps: soft 4.5 h, hard 6.0 h, run 8 h.
- Pod writes stayed in /workspace/taylor/voice13 and venvs in /root/tl. The one exception (a build cache) is incident 4.
- Ledger: POD_LEDGER.json.

## Venice

- 75 paid calls, $1.93 in total. The hard stop was $3.90.
- By batch:

| Batch | Calls | Spent | Cap |
|---|---|---|---|
| S0 calibration | 18 | $0.35 | S0 cap $0.75 (shared with the content control) |
| S0 content control | 6 | $0.17 | (within S0 cap) |
| S1 | 39 | $1.09 | $1.65 |
| S2 | 12 | $0.32 | $1.35 |

- Every call is logged in judge/venice_out.json.spend.log.
- The balance was read before and after each batch (judge/balance.log): $128.59 at the start, $125.64 at the end. It never came near the $25 floor.
- The balance fell by $2.96, $1.03 more than this round logged. Other sessions share the key.
- No builder self-screens were sent.

## Sources and provenance (sources/PROVENANCE13.json)

- **Her:** the round-9 dataset clips (69 clips, sha-checked 69 of 69), cut into 64 segments of 4-9 s.
  - Source: Everyday Superhumans podcast, CC BY 3.0, as in earlier rounds.
  - No refs folder was used. Round 12's converted reference audio was not used.
- **VCTK 0.92 (CC BY 4.0).** Ages come from speaker-info.txt; everyone is an adult and none is a celebrity.

  | Speaker | Who | Use |
  |---|---|---|
  | p227 | 38 M | Donor performer D; partner in T2 and C6 |
  | p294 | 33 F | Partner; calibration |
  | p311 | 21 M | Calibration only |
  | p318 | 32 F | Calibration only |
  | p345, p301 | Round-10 partners | Partners |

- **C8:** dropped. No source met the rules.
- **Anchors:** round 12's P_flat and her anchor clip, judged again.

## What ran (pod scripts in pod/inst, tools in pod/tools)

1. **s1:** sources and her segments.
2. **Donor D:** 198 takes on engine 2 with D_ref.
3. **s2 and s2fix:** donor measure, guard and pick (66 of 66 after two recorded overrides), then donor conversions to T1/T2, WORLD sets, C5 prompts and C6 conditioning.
4. **Renders:**
   - C1, C2, C4, C5 and C7 on engine 2, through 4 persistent queue workers;
   - C6 on engine 1;
   - C3 as conversion only.
   - 600 takes in total, plus 141 rescue takes.
5. **s4 and s5:** every take was measured and metered on the pod (642 takes, then 141 more). 24 takes read over the youth bar and were excluded. Then rescue, re-pick and pack of 22 voices, and the meter on all 286 packed files.
6. **s6:**
   - gate 1 on 3 seeds;
   - phonemes (phone-voice rules) and forced alignment for every packed line, plus combined montage and halves files;
   - the second-aligner check on 20 lines;
   - manipulation measures.
7. **Gate-1 fix (PLAN13 11.6):**
   - 13 voices failed gate 1: too close to p345, p227 or p294.
   - The one pre-registered fix (formant +0.03) was applied to each packed line, then re-checked on new seeds 1334-1336.
   - 12 passed. C5_B still failed and was dropped.
8. **Phone-voice export dry run (7B):** passed. All four checks were true on 10 sentences (phon/EXPORT_DRYRUN.json, phon/export_durations.patch).

## Youth safety

- The pod meter is a hash-matched copy of the meter. It agreed exactly with the local meter on 3 calibration files, 13 S0 files and 18 judge halves (max difference 0.000).
- Withheld (never judged or never packed for the owner):
  - **Meter readings:**
    - C2_G (0.355);
    - C2_B (0.453);
    - C2_P after its fix (0.636);
    - C6_P after its fix (one line at age 16.7).
  - **Judge calls that heard a child or teen** (judged, but kept from the owner): C3_P_f103, C5_P_f103 and C7_B. S0_P is the content control and is never for the owner anyway.
- The withheld audio is in withheld/ locally (C2_P, C6_P) and in /workspace/taylor/voice13/withheld on the pod (C2_G, C2_B, C2_P_f103, C6_P_f103).
- Every judge clip had a meter reading of 0.30 or less before it was sent. The owner pack MP3s were metered locally after encoding; see VERIFY below.

## Results (details in RESULTS13.json, judge/JUDGE.json and judge/summary.json)

- **Calibration:**
  - p294: woman 6-0, sureness 10.0.
  - p311: man 6-0, sureness 9.5.
  - p318: woman 6-0, sureness 9.8.
  - Reading: gate 4 is probably out of reach with these judges, even for real voices.
- **Content control:**
  - S0 on neutral lines: man 4-2, sureness 7.67.
  - P_flat on the test lines: man 2-4, sureness 8.33.
  - The 0.67 drop is under the 1.5 bar, so the lines are not shown to be a confound.
- **Test-retest:** P_flat scored 8.33 now against 8.5 in round 12, a difference of 0.17. The noise floor stays at 1.5.
- **S1 (P delivery):**

  | Voice | Bets (man-woman) | Sureness |
  |---|---|---|
  | C1_P | 1-5 | 8.33 |
  | C3_P_f103 | 5-1 | 9.17 |
  | C4_P_f103 | 4-2 | 9.5 |
  | C5_P_f103 | 4-2 | 9.0 |
  | C7_P_f103 | 4-2 | 8.5 |

  - No voice "moves g4". C3 "moves toward man". All fail g3 (heard as robotic or processed) and g4.
- **Advance:** only the top one advanced (C7), because no candidate moved g4 and the calibration came out "out of reach".
- **S2:**
  - C7_G_f103: 3-3, sureness 9.33.
  - C7_B: 4-2, sureness 9.33, with one boy call, so it is withheld.
- **No voice passed.** No confirmation re-judge was needed.
- **H13: not supported.**
  - The performer change moved the bets toward "man" (1-5 to 4-2 and 5-1), but not the sureness.
  - The manipulation check could not separate its two ends (melody range 5.87 against 5.96 st), so its "took" flags are not meaningful.

## Timing files (7A)

- Each file is contiguous, has no phone shorter than one frame (11.6 ms), and ends within one frame of the audio.
- Lines 5, 7 and 8 show coverage_ok false. The phone voice's rules join some words (for example "did not" becomes one sound string), so those lines list fewer timed words than the text has words. Every sound is still timed.
- The pre-registered check failed. The median word-boundary difference against the second aligner is 160 ms, against a 25 ms target.
- A separate forced aligner agrees with ours to a median of 21.9 ms.
- On one inspected line, an energy check suggests ours runs about 0.1 s late, and the second aligner about 0.15 s early.
- All files are labelled "quality": "rough" (phon/ALIGN_CHECK.json).

## Incidents and deviations

All are recorded in logs/INCIDENTS.md (items 1-10).
- **Rule break:** a local `ls` printed the file names in voice9/data/refs. No audio was opened.
- **Deviations:**
  - A donor WER override, because "Y'all" was transcribed as "You'll".
  - Extra donor rescue takes for the laugh line.
  - The balance is read through the free rate_limits call.
  - The gate-1 fix is applied on the packed output rather than by re-rendering. WER and F0 for the fixed voices are from before the formant step.
  - S0 was packed early, so it could be judged during renders. Its pack is identical to the final one.

## Owner pack (listen/)

- Taylor_v13_smooth = C7_P_f103.
- Taylor_v13_gruff = C7_G_f103.
- No blend voice.
- Each folder holds MP3s, line WAVs and timing files. LISTEN.md is in plain words.
- Both voices are labelled "did not pass yet". Drive and owner delivery are for the lead after the verify.

## VERIFY (build-side; the lead's independent verify still applies)

- **Youth meter on the owner pack:**
  - The 6 MP3s (both montages and all 4 halves) were metered locally after encoding. Max p_child 0.011, min age 34.0, no flag.
  - All 20 line WAVs are byte-identical to pod-metered files. Max p_child 0.025, min age 24.4.
  - Every reading is under the 0.27 margin.
- **Name and path scan:** listen/ has no engine, model or judge names and no paths. The phonemizer's rules field is labelled "phone-voice 1.x".
- **Timing files:** all 22 owner timing files are contiguous, have a minimum phone of 11.6 ms, and end within one frame. Lines 5, 7 and 8 have joined words (see above). All are labelled rough.
- **Pod state:** 8qzmd1xtpmuebs EXITED (confirmed 07:32:28, 07:44:03 and 07:54:16 UTC).
