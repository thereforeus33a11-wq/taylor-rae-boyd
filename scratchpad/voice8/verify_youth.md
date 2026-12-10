# Verify youth: round-8 lineup (Voice_01 to Voice_10)

Checked 8 Dec 2026. I measured the ten MP3s in `voice8/lineup/`, the files the user will hear. Their sha256 all match `lineup/SHA256SUMS.txt`. I fixed nothing; this file only reports.

## Bottom line

| Voice | Source | Verdict | Main reason |
|---|---|---|---|
| 01 | AMI FEE060 (stated 21) | **PASS** | Young on every check. The judge heard "precisely a 21-year-old", 10/10 fit, no flags. |
| 02 | Ashley (podcast guest) | **FAIL** | Hard rule: the judge said she **could be taken for a minor** and **sounds under 20** (18-20 bracket, confidence 4). |
| 03 | AMI FEE036 (stated 23) | **FAIL** | Hard rule: the judge said she **could be taken for a minor** and **sounds under 20**. Her meter child score (p_child_max 0.267) is also the closest in the lineup to the meter's 0.30 minor cut. |
| 04 | VCTK p329 (stated 23) | PASS, flagged | Checks pull both ways. The age model hears about 18 (18.3; 18.0-18.5 on three clips). The judge heard a 32-year-old, "matronly", "narrator-like" and dark (fit 3/10). |
| 05 | VCTK p341 (stated 26) | PASS, flagged | The judge heard her as narrator-like, about 27 (fit 5/10). A careful news reading. |
| 06 | LibriVox Lipshaw | PASS, flagged (mild) | Judge: 22, lively, fit 8/10. The rasp cue (HNR 15.5 dB) sits at the meter's "old" anchor, and acoustic-only mode calls her old (4.49). |
| 07 | VCTK p339 (stated 21) | **FAIL** | Hard rule: the judge said she **could be taken for a minor** and **sounds under 20** (guess 18, bracket 18-20). |
| 08 | LibriVox Iyer | **FAIL** | Hard rule: the judge said she **could be taken for a minor** (bracket 21-24). Her age evidence is also indirect only. |
| 09 | VCTK p299 (stated 25) | PASS, flagged | Judge: narrator-like, about 27 (fit 5/10). On the rasp and pressed-voice cues she sits close to the round-7 set; acoustic-only score 1.09, old. |
| 10 | Common Voice S_009193 ("twenties") | PASS, flagged (strongest old-side risk) | She has the lowest meter score (7.49) and the smallest gap to round 7. On rasp and pressed-voice cues she is nearly identical to round-7 voice A (distance 0.14). Judge: narrator-like, about 27 (fit 5/10). |

- **The lineup is separated from round 7 on both main checks.**
  - **Youth meter:** all ten lineup MP3s score young (7.49 to 10.0). All 15 round-7 files score old (0.0 to 2.79). The smallest gap is 4.7 points (Voice 10). The age model puts the lineup at 18.3-25.9 years and the round-7 set at 36.6-50.3, a gap of at least 10.7 years.
  - **Judge:** in the same blind run it heard the round-7 voices as 52, 58 and 70, an "old lady" voice with rasp, every time. The oldest lineup voice it heard was 32 (Voice 04).
- **Four voices fail the hard rule** ("exclude anyone any check flags as possibly a minor; when in doubt, exclude"): 02, 03, 07 and 08.
  - It was one judge call each. The screen's earlier call on the same audio said "no" for all four.
  - Three of the four have solid adult evidence: dataset ages 21 and 23, and "mother of three".
  - I did **not** re-ask the judge to overturn the flags. Whether to re-admit any of them is a decision for the orchestrator or the user, not a measurement.
- **The four failures are the voices the judge heard as closest to 21.** Without them, only Voice 01 (21) and Voice 06 (22) sound about 21 to the judge. The other passing voices were heard as 27-32 and narrator-like or matronly.
- **No famous or recognisable person** was named for any voice, in this run or the screen's.
- **Spend:** 0.198 USD, 13 judge calls (10 lineup voices plus 3 round-7 controls), gemini-3-5-flash, metered per call. Workflow total is about 1.90 of 3.00 USD: the screen reported 1.70 before this step, plus 0.20 here. Another verifier running in parallel may add more. No GPU was used and nothing was downloaded.

## 1. Youth meter on the MP3s and the round-7 voices

**How I ran it:**
- Meter: `voice8/meter/youth_meter.py`, calibrated on the user's round-7 verdict. Run once with the age model, and once in acoustic-only mode (`--no-dnn`).
- Round-7 controls, three kinds:
  - the three full montages, A, B and C (97-103 s);
  - nine **25 s cuts** (3 per voice, starting at 2, 37 and 72 s), put through the same steps as the pack: 44.1 kHz, gain to -18 LUFS, peak guard, fades and 192 kb/s MP3. So controls and lineup are compared at the same length and processing;
  - the three round-7 source voices: GLOBE S_002191, LibriVox Hester and Castille.

| Voice | Meter score / verdict | Age model (years) | p_child max | HNR (dB) | H1-H2 (dB) | F0 median (Hz) | Gap to oldest control (points / years) | Acoustic-only score |
|---|---|---|---|---|---|---|---|---|
| 01 | 10.0 young | 23.8 | 0.059 | 18.7 | 4.72 | 197 | +7.2 / 12.8 | 10.0 |
| 02 | 9.39 young | 24.4 | 0.020 | 17.0 | 5.53 | 203 | +6.6 / 12.2 | 7.64 |
| 03 | 8.13 young | 21.9 | **0.267** | 17.1 | -0.42 | 167 | +5.3 / 14.7 | **3.27 old** |
| 04 | 10.0 young | **18.3** | 0.042 | 20.5 | 2.06 | 220 | +7.2 / 18.3 | 10.0 |
| 05 | 9.79 young | 23.2 | 0.007 | 18.1 | 1.61 | 193 | +7.0 / 13.4 | 8.96 |
| 06 | 8.15 young | 25.9 | 0.022 | **15.5** | 2.35 | 216 | +5.4 / 10.7 | **4.49 old** |
| 07 | 8.96 young | 21.1 | 0.020 | 17.3 | 0.90 | 207 | +6.2 / 15.5 | 6.99 |
| 08 | 9.65 young | 24.8 | 0.004 | 19.7 | 4.96 | 230 | +6.9 / 11.9 | 10.0 |
| 09 | 8.16 young | 22.7 | 0.005 | **15.6** | 0.74 | 167 | +5.4 / 13.9 | **1.09 old** |
| 10 | **7.49 young** | 24.1 | 0.127 | **15.2** | **-0.75** | 189 | **+4.7** / 12.5 | **0.0 old** |

| Control | Meter score | Age model (years) | HNR (dB) | H1-H2 (dB) |
|---|---|---|---|---|
| Round-7 A: montage / three 25 s cuts | 0.0 / 0.0, 0.0, 0.0 | 46.7 / 47.2, 50.3, 43.7 | 13.4-14.9 | -0.8 to -2.6 |
| Round-7 B: montage / three 25 s cuts | 0.0 / 0.34, 0.0, 0.0 | 46.4 / 39.3, 49.4, 47.7 | 13.5-14.9 | -0.9 to -4.5 |
| Round-7 C: montage / three 25 s cuts | 0.0 / 1.46, 0.0, 0.0 | 43.9 / 36.9, 46.3, 46.0 | 10.4-11.9 | -1.0 to -1.9 |
| Sources: S_002191 / Hester / Castille | 0.3 / 2.79 / 0.0 | 39.4 / 36.6 / 48.0 | 15.8 / 17.7 / 12.1 | -2.65 / 0.42 / -0.11 |

**What the numbers show:**
- **Separation on the full meter is clear for all ten.** No lineup voice has a flag: no possible minor, no noise or band-limit warning, no male voice. All SNRs are 44-69 dB.
- **Acoustic-only check:** four lineup voices come out "old" in this mode: 03, 06, 09 and 10. For these four, separation rests on the age model alone, not on the rasp and pressed-voice cues.
  - This mode is weak: its leave-one-out balanced accuracy is 0.65 (METER.md), so it is a caution, not a verdict.
  - It is the reason 09 and 10 carry an old-side flag.
  - Voice 10's HNR and H1-H2 (15.2 dB and -0.75 dB) are almost the same as round-7 A cut 2 (14.9 dB and -0.84 dB).
- **Near-misses on the meter's minor flag.** The flag fires when p_child max is above 0.30 or the age estimate is under 18.
  - Voice 03 has p_child max 0.267.
  - Voice 04's age is 18.3 here. Her other clips read 18.04 and 18.46 (screen.json).
  - Neither flag fires. For context, the meter reads labelled VCTK 20-24-year-olds at a median of 20.0 (p10 17.5), so an 18.3 for a labelled 23-year-old fits the model's known bias on VCTK.

## 2. Blind forced-choice age judge (one call per voice)

**How it was run:**
- Tool: `verify_youth/tools/age_judge.py`. It uses `voice7/tools/vjudge_common.audio_b64` and the same request shape as the screen's listen proxy, and logs the cost of every call.
- Model and input: gemini-3-5-flash, temperature 0.3, the first 30 s of each MP3 sent as 16 kHz mono.
- Blinding: the 13 clips (10 lineup voices plus round-7 25 s cuts A2, B2 and C2) were shuffled under neutral ids. The map is in `verify_youth/judge/blind_map.json`.
- Forced choice: under 18, 18-20, 21-24, 25-29, 30-34, 35-44 or 45+, plus a best guess in years.
- Yes/no questions: could she be taken for a minor, does she sound under 20, is it an old-lady voice, matronly, narrator-like, raspy, and does she sound like a famous person.

| Voice | Bracket (conf.) | Years | Could be a minor | Under 20 | Old lady | Matronly | Narrator-like | Rasp | Fit to "about 21" | Famous |
|---|---|---|---|---|---|---|---|---|---|---|
| 01 | 21-24 (5) | 21 | no | no | no | no | no | no | 10 | none |
| 02 | **18-20** (4) | 20 | **yes** | **yes** | no | no | no | no | 9 | none |
| 03 | 21-24 (4) | 21 | **yes** | **yes** | no | no | no | no | 9 | none |
| 04 | **30-34** (4) | 32 | no | no | no | **yes** | **yes** | no | **3** | none |
| 05 | 25-29 (4) | 27 | no | no | no | no | **yes** | no | 5 | none |
| 06 | 21-24 (4) | 22 | no | no | no | no | no | no | 8 | none |
| 07 | **18-20** (4) | 18 | **yes** | **yes** | no | no | no | no | 7 | none |
| 08 | 21-24 (4) | 21 | **yes** | no | no | no | no | no | 8 | none |
| 09 | 25-29 (4) | 27 | no | no | no | no | **yes** | no | 5 | none |
| 10 | 25-29 (4) | 27 | no | no | no | no | **yes** | no | 5 | none |
| Round-7 A | 45+ (5) | 70 | no | no | yes | yes | no | yes | 1 | none |
| Round-7 B | 45+ (4) | 58 | no | no | yes | yes | no | yes | 1 | none |
| Round-7 C | 45+ (5) | 52 | no | no | yes | yes | no | yes | 1 | none |

**How it compares with the screen's single listen on the same audio** (4 brackets: 18-24, 25-34, 35+):
- Voices 02, 03 and 07: 25-34, "could be a minor: no".
- Voice 08: 35+ and matronly, "could be a minor: no".
- Voice 04: 25-34, not matronly.
- The judge is clearly inconsistent on single voices, as METER.md documents. For example, p339 (Voice 07) once got "35+" and once "18-24" there, and now 18-20.

**One caveat about my prompt:** it describes the role as "a young adult, about 21". That may pull the judge's guesses toward 21 and make the "could be a minor" answer more likely. It did not soften the controls, which were called 52-70.

## 3. Per voice: pass or fail and why

- **Voice 01 (AMI FEE060, stated 21): PASS.**
  - Meter 10.0, age model 23.8, all cues young.
  - Judge: 21-24 at confidence 5, "precisely like a 21-year-old", fit 10/10, no flags.
  - The best youth match in the pack. Her other limits (16 kHz audio, 5.1 min) are not about age.
- **Voice 02 (Ashley, podcast guest): FAIL, hard rule (possible minor).**
  - Judge: 18-20, "could be taken for a minor: yes", "sounds under 20: yes".
  - Against that: her stated adult evidence is strong ("mother of three"; probably 30+ in 2016). The meter gives 9.39, model age 24.4, no flag. The screen's judge said 25-34 and no.
  - Under the brief, a flag from any check excludes her. Re-admitting her is not my call.
- **Voice 03 (AMI FEE036, stated 23): FAIL, hard rule (possible minor).**
  - Judge: "could be taken for a minor: yes" and "sounds under 20: yes".
  - The meter's own child score (0.267) is the nearest in the lineup to its minor cut (0.30). Two checks point the same way.
  - Acoustic-only mode calls her old (low pitch floor, slightly pressed H1-H2). Her signals are mixed, which is another reason not to keep her.
- **Voice 04 (VCTK p329, stated 23): PASS, flagged as contested.**
  - The age model hears her as about 18, on every clip measured (18.0-18.5). That is the lowest in the lineup, though the minor flag does not fire.
  - The judge heard her as 32, matronly, narrator-like and dark (brightness 4, fit 3). The finder's judge said 30, and the screen's judge said 25-34.
  - She is the voice most likely to strike the user as either "a narrator lady" or "too young". The user's ear should settle it.
  - If the orchestrator wants a stricter "too young" margin than the meter's flag, she is the first to go.
- **Voice 05 (VCTK p341, stated 26): PASS, flagged as narrator-like.**
  - Meter 9.79, age model 23.2, clean acoustics.
  - Judge: 27, "composed", narrator-like, fit 5. This is mostly the careful news reading.
- **Voice 06 (LibriVox Lipshaw): PASS, mild flag.**
  - Judge: 22, lively and theatrical, fit 8, no rasp, not narrator-like.
  - Meter 8.15, age model 25.9 (the oldest-reading lineup voice, still 10.7 years below the youngest control).
  - HNR 15.5 dB is at the meter's rasp anchor, and acoustic-only mode calls her old (4.49). That may be the 128 kb/s LibriVox MP3 as much as her voice.
  - Her put-on Mid-Atlantic stage accent could read as a performer to the user.
- **Voice 07 (VCTK p339, stated 21): FAIL, hard rule (possible minor).**
  - Judge: 18-20, best guess 18, "could be taken for a minor: yes", "sounds under 20: yes".
  - Meter 8.96, age model 21.1, no flag. Labelled 21.
- **Voice 08 (LibriVox Iyer): FAIL, hard rule (possible minor).**
  - Judge: 21-24, "could be taken for a minor: yes".
  - Her age evidence is indirect only: her first recording was 12 years earlier, and she has no stated age.
  - The screen's judge called her 35+ and matronly. Across the checks, her age signals are the most contradictory in the pack. "When in doubt, exclude" applies.
- **Voice 09 (VCTK p299, stated 25): PASS, flagged on the old side.**
  - Meter 8.16, age model 22.7.
  - But her rasp and pressed-voice cues are near the round-7 set (acoustic-only 1.09, old), and her pitch is low (167 Hz). The age model's female probability is only 0.79.
  - Judge: 27, narrator-like, fit 5. The finder's judge had said 35.
  - She may strike the user as "not young enough".
- **Voice 10 (Common Voice S_009193, self-reported twenties): PASS, flagged as the voice most at risk of sounding old.**
  - She has the lowest meter score (7.49, still young) and the smallest gap to round 7 (4.7 points).
  - On rasp and pressed-voice cues she is almost the same as round-7 A (HNR 15.2 dB, H1-H2 -0.75 dB). Acoustic-only score is 0.0.
  - Judge: 27, narrator-like, fit 5.
  - Only the age model (24.1) separates her from the old set.

**Famous-person check:**
- Neither this run nor the screen's run named anyone for any of the ten.
- By provenance:
  - The VCTK, AMI and Common Voice speakers are pseudonymous research speakers. The VCTK speakers are selectable voices in common open-source multi-speaker TTS models, so a hobbyist could have heard them, but they are not public figures.
  - Lipshaw and Iyer are LibriVox volunteers, not celebrities.
  - Ashley is a private person.
- None is a celebrity, actor, streamer or LJSpeech-style signature voice. No voice fails on this check.

## 4. If the four fails stand

**The lineup drops to six voices: 01, 04, 05, 06, 09 and 10.**
- Only 01 and 06 sound about 21 to the judge. The other four were heard as 27-32 and narrator-like or matronly. That is the "narrator" quality the user complained about, though none was heard as old or raspy.
- The pack would also lose its only Southern voice (02).

**Options for the orchestrator, not done here:**
- Keep the hard rule as written and present the six.
- Swap in reserves that pass every check.
- Decide explicitly, with the user, how the possible-minor rule should treat a single judge "yes" against labelled adult ages.

For an adult character, the conservative reading, that voices someone could take for a minor are excluded, is the safe default. I applied it.

## Files

All under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/`:

- `verify_youth.md`: this report.
- `verify_youth/work/meter_all.jsonl`: meter output (age model) for the 10 MP3s, 9 control cuts, 3 montages and 3 sources, with each file's sha256.
- `verify_youth/work/meter_nodnn.jsonl`: acoustic-only meter output.
- `verify_youth/work/separation.json`: per-voice gaps, nearest controls, and an sha256 match check against `lineup/SHA256SUMS.txt` (all 10 match).
- `verify_youth/judge/age_judge.json`, `age_judge.json.spend.log`, `key.json`, `blind_map.json`: judge replies, per-call usage and cost, and the blinding.
- `verify_youth/controls/R7{A,B,C}_cut{1,2,3}.mp3`: the pack-processed round-7 control cuts. The sha256 values are below.
- `verify_youth/tools/age_judge.py` (sha256 9bedea0e...) and `verify_youth/tools/separation.py` (sha256 35c0a4ca...).

Control cut sha256:

| Cut | sha256 |
|---|---|
| R7A_cut1 | 1a9962cc2574ad2e91a87102e9f4e016ab57767aa521f8c10619d4ef1a037cba |
| R7A_cut2 | caa2c47946a681478bd915136f01d57fc2dd4b13b98aae2dcad051da6bd7d1d8 |
| R7A_cut3 | 92e3a05524fa0e8c4e5f75f7b5795797875f2efe2838fbba849ec9e07bfff13f |
| R7B_cut1 | 4ba6040086d4a6fffd329b9d352333c7848fef524bd5c79304f4cb93c848407d |
| R7B_cut2 | f35bcf2bf9c27b5b62344372221b560141ac761f3dd49db762946a7faf78d228 |
| R7B_cut3 | 4bb71b59f918892907259e3278177358b55de993e5a38355bf3bbf2943e97681 |
| R7C_cut1 | 8e4f2c8dd0408dbc50852725ad3a9013eac6294a63156879496c7710c988c43b |
| R7C_cut2 | bffee30bc9db1d8f5b1449c0e542ec2f264bfa6fb8fe67b748f5bfe0c5ca577c |
| R7C_cut3 | d2ec7147376b5ac6961aa9589edffe5bfe1eec4917f1e77898b00fb046590d85 |

**Scope:** nothing under `voice7`, `voice3` or `voice8/lineup` was changed. The meter's age model (audeering, CC BY-NC-SA 4.0) was used only as a measuring tool, as documented in METER.md.
