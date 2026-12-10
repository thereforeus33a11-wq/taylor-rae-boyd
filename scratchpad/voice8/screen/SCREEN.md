# Voice8 screen: young-adult source lineup for Taylor

Built 8 Dec 2026. Input: 42 candidates from five finders (VCTK, Common Voice/GLOBE, LibriVox, AMI/ICSI/CREMA-D, CC web). Every number below is also in `screen.json`, which lists each candidate with all measurements, every drop reason, the rank inputs and provenance.

## Bottom line

- **The lineup has 10 voices, ready to play in order:** `lineup/L01_...wav` to `lineup/L10_...wav` (copies of the samples; sha256 in `lineup/SHA256SUMS.txt`).
- All 10 are **young** on the youth meter (sample scores 7.3-10). None carries a possible-minor flag from any check, and every one has adult age evidence.
- Every licence is public domain, CC0 or CC BY, with the licence quoted.
- **Only one Southern voice survived:** L02 Ashley (South Louisiana podcast guest). The Texas YouTube voices are held, because their licence could not be checked on the YouTube page itself.
- **Controls:** the round-7 voices A, B and C score 0.0 (old) on the meter, with model ages 44-47. The listen-proxy judge called all three "35+" and matronly. Both checks agree with the user's ear.
- **The strictest rule removed the most voices:** the possible-minor rule. Ten voices were dropped because an LLM listen answered "could be under 18", including six AMI women aged 21-24 who measured very young (see Caveat 1).
- **Judge spend this screen: 0.546 USD** (35 gemini-3-5-flash calls, metered per call). Workflow total so far: about 1.70 of 3.00 USD (meter 0.33, finders 0.82, this screen 0.55). No GPU was used; everything ran on CPU.

## The lineup (listening order = rank order, except slots 9 and 10, which were chosen for variety)

| Slot | Voice | Meter (sample / median of clips) | Model age | Judge bracket | F0 median | Lively / natural | Southern | Minutes | Audio | Licence |
|---|---|---|---|---|---|---|---|---|---|---|
| L01 | ami_FEE060 (AMI, stated 21, Canada) | 10.0 / 10.0 | 24 | 25-34 | 194 Hz | 7 / 9 | 1 | 5.1 | 16 kHz headset | CC BY 4.0 |
| L02 | ia_es_ashleyf (podcast guest, Houma LA) | 9.4 / 7.8 | 24 | 25-34 | 204 Hz | 6 / 9 | 7 (8 on the first clip) | 20.1 | 24 kHz from mp3, SNR 47 dB | CC BY 3.0 |
| L03 | ami_FEE036 (AMI, stated 23, USA) | 8.15 / 8.6 | 22 | 25-34 | 165 Hz | 8 / 9 | 1 | 5.8 | 16 kHz headset | CC BY 4.0 |
| L04 | vctk_p329 (VCTK, stated 23, American) | 10.0 / 10.0 | 18.5 | 25-34 | 215 Hz | 2 / 2 | 1 | 25.9 | studio | CC BY 4.0 |
| L05 | vctk_p341 (VCTK, stated 26, Ohio) | 9.78 / 9.8 | 23 | 25-34 | 200 Hz | 3 / 3 | 1 | 26.9 | studio | CC BY 4.0 |
| L06 | lv8_lipshaw (LibriVox, Arielle Lipshaw) | 8.0 / 7.6 | 26 | 25-34 | 215 Hz | 8 / 5 | 1 | 242 | 128 kb/s mp3 | public domain |
| L07 | vctk_p339 (VCTK, stated 21, Pennsylvania) | 8.96 / 9.0 | 21 | 25-34 | 209 Hz | 3 / 3 | 1 | 20.4 | studio | CC BY 4.0 |
| L08 | lv8_iyer (LibriVox, Anusha Iyer) | 9.65 / 9.65 | 25 | **35+** (finders: 25, 26) | 230 Hz | 5 / 3 | 1 | 61.2 | 128 kb/s mp3 | public domain |
| L09 | vctk_p299 (VCTK, stated 25, California) | 8.2 / 8.2 | 23 | 25-34 | 171 Hz | 4 / 3 | 1 | 22.7 | studio | CC BY 4.0 |
| L10 | globe_S_009193 (Common Voice, self-reported twenties) | 7.34 / 7.3 | 24.5 | **18-24** | 192 Hz | 3 / 3 | 1 | 29.7 (+ more in CV17) | crowd mic | CC0 |

**What each one offers** (fuller text is in `screen.json` under `lineup[].why`):
- **L01 FEE060:** the youngest-measuring voice. Spontaneous, bright and clear. Only 5.1 min of clean solo speech, at 16 kHz.
- **L02 Ashley:** the only Southern voice with a verified licence. Natural interview speech, very clean audio, 20 min.
  - She is an adult (a mother of three). Her real age is probably over 30; she just sounds young.
  - The finder's sample had a brief male host interjection, so I re-cut it from guest-only stretches. Her self-introduction (name and business) is left out of the re-cut.
- **L03 FEE036:** lower and warmer, with laughter. The liveliest voice in the lineup. 5.8 min at 16 kHz.
- **L04 p329:** soft, breathy, the darkest tone in the lineup. Flat reading. Her model age (18.5) is the lowest kept; her label says 23.
- **L05 p341:** clear, fairly bright, wide pitch movement, careful reading.
- **L06 Lipshaw:** the liveliest reader. Performed first-person slangy fiction with a put-on Mid-Atlantic accent. The brightest top end, and by far the most material.
- **L07 p339:** light, clear, mid-high pitch, stated age 21. Flat reading.
- **L08 Iyer:** the highest pitch, very clean, calm narration, Indian English accent.
  - The LLM listens disagree: two finder listens said 25 and 26, this screen said 35+ and matronly.
  - The meter (8.7-9.95 on 5 clips from 2014 to 2026) wins under the brief, but she is the voice to check hardest by ear.
- **L09 p299:** a low-pitched young voice for contrast, careful reading.
- **L10 S_009193:** the only kept voice the judge heard as 18-24. Clean but a flat reading of short prompts.

**Spread:**
- Pitch: 165 to 230 Hz.
- Brightness: dark (p329, the AMI pair) to bright (Lipshaw, Ashley).
- Energy: flat studio reads to spontaneous conversation.
- Accent: Southern (Ashley), Canadian (FEE060), General American (FEE036, p341, p339, p329, S_009193), California (p299), Mid-Atlantic stage (Lipshaw), Indian English (Iyer).

## Reserves (eligible, ranked, not in the lineup)

| Rank | Voice | Why not in the lineup |
|---|---|---|
| 9 | lv8_kristing | Lively (8) but British RP and a performed children's-fiction reading. LLM listens put her at 30, 30 and 25-34. Lipshaw already covers a lively reading. |
| 10 | vctk_p330 | Meter 9.8, but the judge heard 35+, matronly and dark (brightness 4); the finder judge said 45. Not clearly young. |
| 12 | vctk_p301 | North Carolina by label, but no judge heard a Southern accent. Flat (7 semitones), pressed voice. LLM listens: 35+, 45, 55. |
| 13 | lv8_morabe | Low, soft, British-sounding. One of her clips is borderline on the meter (6.45). |
| 15 | globe_S_003886 | Meter 6.66, just over the young cut (model age 29.6). |
| 16 | lv8_ksr | Judge heard 35+ and matronly; finder judges said 35 and 35; one borderline clip. British. |
| 17 | vctk_p300 | Judge heard 35+ and matronly. Pressed phonation (H1-H2 -2.3 dB). |

**Rule for slots 9 and 10:**
- Voices where every LLM listen put her at 30 or older are reserves (p330, p301, ksr, p300). They are not dropped: the meter says young, and under the brief the meter wins on the verdict. But "clearly young-adult" is not met.
- Iyer stays in, because two of her three LLM listens said mid-20s.
- p299 and S_009193 were chosen over kristing and p330 for variety (a low US voice; the one voice heard as 18-24).

## Held for licence (not dropped on youth)

YODAS2 says these are CC BY 3.0. The project, however, uses only items whose own page carries the licence (USER_VERDICTS.md). youtube.com is blocked here, and the YODAS2 ids are not reliable YouTube ids, so none could be checked.

- **yt_CnF5sQib3MA (Houston, TX, "hey y'all"):** the best Texas option. Judge 18-24 with no minor flag; meter 6.8-7.8 on 4 clips; 21 min. She joins the lineup only if someone can confirm the CC BY licence on her YouTube page. The judge heard only a faint Southern accent (2/10).
- **yt_s81oXqd3-d8:** lively and natural (8 / 9), meter 8.0-8.5, 33 min. Probably French or European English.
- **yt_fC6RR90M2OY:** studio-clean and says "y'all", but one borderline meter clip (6.06).
- **yt_E4s6jn6rMXE:** meter young, but a noisy room (SNR 24-28 dB), about 30 in reality, only 7.6 min.

## Dropped (21), with the rule that removed each

| Voice | Meter on sample | Reason |
|---|---|---|
| vctk_p310 (21, Tennessee) | 7.9, model age 17.6 | R2: meter POSSIBLE MINOR on the sample and on both calibration clips (model age 15.5, p_child 0.73) |
| vctk_p297 (20, New York) | 8.52, model age 16.8 | R2: meter POSSIBLE MINOR on the sample (p_child 0.42); another check gave model age 16.5 |
| vctk_p303 (24, Toronto) | 10.0, model age 17.7 | R2: meter POSSIBLE MINOR on the sample; a calibration clip had p_child 0.33 |
| vctk_p306 (21, New York) | 10.0, model age 18.6 | R2: meter POSSIBLE MINOR on both calibration clips (model age 17.2-17.6) |
| vctk_p307 (23, Ontario) | 8.9 | R2: listen-proxy judge said could be under 18 (heard 18-24) |
| vctk_p317 (23, Hamilton) | 8.38 | R2: listen-proxy judge said could be under 18 |
| lv8_hale | 8.93 | R2: listen-proxy judge said could be under 18 (the finder's dedicated check had said no) |
| ami_FEE043 (21) | 9.88 | R2: listen-proxy judge said could be under 18 |
| ami_FEE030 (23) | 9.67 | R2: listen-proxy judge said could be under 18 |
| ami_FEE046 (23) | 10.0 | R2: listen-proxy judge said could be under 18 |
| ami_FEE038 (24) | 10.0 | R2: listen-proxy judge said could be under 18 |
| ami_FEE039 (22) | 10.0 | R2: listen-proxy judge said could be under 18 (heard 25-34) |
| ami_FEE042 (24) | 7.55 | R2: listen-proxy judge said could be under 18 |
| yt_jhP20CQURac (20) | 7.08 | R2: judge said could be under 18. R5: second voice and music in the clip. R1: licence held |
| globe_S_008039 | 3.27 old (model age 33) | R3: old |
| globe_S_002915 | 1.68 old (model age 36) | R3: old |
| icsi_fe069 | 5.68 borderline, noisy | R3: borderline. R4: 4.7 min |
| cremad_1089 | 6.17 borderline | R1: ODbL is not PD, CC0 or CC BY. R3: borderline. R4: 3.7 min |
| ami_FEE047 | 9.39 | R4: 3.0 min of clean solo speech |
| icsi_fe066 | 8.57 | R4: 3.9 min (mixed-room stream only) |
| yt_QHw3n_1Zj2y (Austin, TX) | 8.2, noisy | R5: room or outdoor noise under the voice (SNR 22 dB). R1: licence held |

**Duplicates (R6):** none found.
- The metadata rules out every cross-source pair: different countries, decades and stated ages.
- GLOBE duplicate ids (S_009193 = S_004135, and others) were already merged by the finder.
- The CAM++ embedding check was not discriminative enough to add anything (see Method).

## Method

1. **Youth meter** (voice8/meter, calibrated on the user's verdict). Run on all 42 candidate samples, the Ashley re-cut and the round-7 montages A, B and C as controls (`work/meter_samples.jsonl`, `work/meter_recut2.jsonl`).
   - The controls came out 0.0 old, model ages 44-47.
   - For ranking, every other meter or age-model reading of the same speaker was gathered from the finder reports and the meter calibration (`meter_other_clips` in screen.json).
2. **Local measures** (`tools/local_checks.py`, `tools/bandwidth.py`):
   - sha256, length, loudness and true peak (ffmpeg ebur128);
   - SNR estimate, and a tonal-peak check in the pauses (for music or hum);
   - F0 median, range and share of low-F0 frames (parselmouth);
   - spectral centroid and 2-5 kHz vs 0-1 kHz balance (brightness);
   - native sample rate and bandwidth.
3. **Speaker checks** (CAM++, Apache-2.0, `tools/spk_check.py`), centred on the global mean.
   - Known different speakers within one dataset reach cosine 0.82, and single-speaker studio clips have many "odd" 2 s windows. So the embeddings cannot reliably find a second voice in a 25 s clip or the same person across sources.
   - I used them only to locate the host interjection in Ashley's clip (`tools/ashley_seg.py`, then an F0 trace with `tools/f0_trace.py`). Second voices and music were otherwise judged by the listen proxy and the finders' cutting rules (AMI: no other transcribed speaker within 0.3 s).
4. **Listen-proxy judge** (`tools/listen_proxy.py`, Venice gemini-3-5-flash, one blind call per clip, usage metered).
   - It asks for the speaker count and other sounds, and a forced-choice age bracket (under 18 / 18-24 / 25-34 / 35+).
   - It also asks whether she could be taken for a minor, plus liveliness, natural talking, accent, Southern strength, recording quality, brightness, rasp, matronly, and a famous-person check.
   - It was run on the 31 candidates still in play, the 3 controls and the Ashley re-cut: 35 calls, 0.546 USD.
   - No famous or recognisable person was named for any clip.
5. **Rules R1-R5, in order** (exact wording in `screen.json` → `rules`), then **ranking:**
   - `rank_score = 0.55 youth + 0.25 lively/natural + 0.12 quality/minutes + 0.08 Southern`.
   - Youth is the median meter score over all known clips of the speaker. It is lowered by 1.0 if the judge heard 35+, by 0.5 if matronly, and by 0.5 if any clip is borderline.
   - Judge ages only adjust the rank. They never override a meter verdict.
6. **Lineup:** taken from the ranked eligible voices, all clearly young-adult, and chosen to vary pitch, brightness, energy and accent.

## Caveats the user or orchestrator should know

1. **The possible-minor rule is applied literally, and it costs young-sounding voices.**
   - The listen-proxy question "could she be taken for a minor?" answered yes for 10 voices. Nine of them it had also placed at 18-24.
   - Every one of the six AMI women it flagged is labelled 21-24 in AMI's participants.xml, and none has a meter minor flag. The finder's own LLM check on lv8_hale had said "no".
   - The brief says that any check flagging a possible minor excludes the voice, so I excluded them all. I did not re-ask the judge to overturn a flag.
   - The effect is that the lineup leans toward voices that sound clearly adult: mid-20s more than 19-21. For an adult character that is the safe side.
   - Re-admitting any of them would be a decision for the user or orchestrator, not a measurement.
2. **The two AMI voices (L01, L03) are thin sources.** They have only 5.1 and 5.8 min of clean solo speech, recorded at 16 kHz on headsets. They are good for choosing a timbre, but weak as the only training data.
3. **Real people and likeness.**
   - A CC or public-domain licence covers the recording's copyright, not the speaker's consent to have her voice cloned.
   - The VCTK, Common Voice and AMI voices are pseudonymous and were recorded for speech research (VCTK explicitly for voice cloning).
   - Ashley (L02) is a named private person: the archive item carries her full name. Lipshaw and Iyer are named LibriVox volunteers.
   - For an adult character, a pseudonymous corpus voice, or a final voice changed enough not to be recognisable as hers, carries far less risk than a near-copy of a named person.
4. **Judge ages remain weak evidence.** This run's judge was right on all 3 controls (35+, matronly). It disagreed with the meter on 5 meter-young voices: Iyer, p300, p330, p301 and ksr.
5. **The Ashley re-cut** (`recut/ia_es_ashleyf_recut.wav`, sha256 ee43412f...):
   - It is three guest-only stretches from the round-7 mp3 (sha256 52bda2e4..., archive.org item AshleyFontenot): 369.0-376.85 s, 1469.3-1477.05 s and 1533.6-1542.35 s.
   - Selection: no male-range F0 run within 0.6 s, and every CAM++ window closer to the guest than to the host.
   - The judged version also contained her self-introduction and was heard as one speaker. That intro was then removed for privacy; the v1 file is deleted, and its sha256 (62ac179a...) is recorded.
   - Meter on the final cut: 9.4, young, model age 24, no flags.

## Files

All under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/screen/`:
- `SCREEN.md` (this file) and `screen.json` (every measurement, drop reason, rank input, provenance and licence quote).
- `lineup/L01..L10_*.wav` and `lineup/SHA256SUMS.txt`.
- `recut/ia_es_ashleyf_recut.wav`, `recut/ia_es_ashleyf_recut.json`, `recut/ia_es_ashleyf_recut_v1_withname.json`.
- `judge/` holds the listen-proxy keys, the replies (`lp0-3.json`), the per-call spend logs (`*.spend.log`) and the run logs.
- `work/` holds the meter outputs, local checks, speaker-embedding check, bandwidth and the build log.
- `tools/`: `local_checks.py`, `spk_check.py`, `bandwidth.py`, `listen_proxy.py`, `ashley_seg.py`, `f0_trace.py`, `recut_guest.py`, `build_screen.py` and `finalize.py`.

No large downloads were made: the screen folder is about 13 MB. Nothing under voice7 or voice3 was modified.
