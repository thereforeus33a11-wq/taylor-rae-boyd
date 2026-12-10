# Source shortlist for Taylor's voice (5 Dec 2026)

## Decision
- 2 primary sources, both vetted **clean**: `lv_hester` and `globe:S_002191`.
- 3 blend partners: `globe:S_007685` (clean), `lv_castille` (clean), `lv_hendren` (doubtful, conditional).
- 1 reserve: `ltr_7910` (raw LibriVox chapters only, after its own short vet).
- No clean candidate is both young and strongly Southern. So the plan is to split the job.
  The accent comes from S_002191 (and later the multi-speaker accent fine-tune). Liveliness and a bright, young timbre come from Hester.
  The blend partners pull the mix toward Taylor (early 20s, mid pitch, warm, a little rasp).
- No source is to be used alone as the final timbre. The final voice must pass the two speaker-verification models against every source (bars as in ACCENT.md section 3.5) and the famous-person question.

## The picks

| id | role | vet | licence | why |
|---|---|---|---|---|
| lv_hester | primary (liveliness, timbre) | clean | public domain (LibriVox) | Liveliest clean voice. Bright, clear, pitch centre 211 Hz, about 14 semitones of movement. About 146 h of solo audio with emotional dialogue in her own register. Accent mild. |
| globe:S_002191 | primary (accent anchor) | clean | CC0-1.0 (GLOBE / Common Voice) | Most Southern clean voice: Southern 7.8, rural East Texas 6.8. Warm, slightly raspy. Flat read sentences, sounds mature (179 Hz). |
| globe:S_007685 | blend partner | clean | CC0-1.0 | Youngest-sounding clean voice (28-32 in all 6 answers). Warm, clear, mid pitch (192 Hz), best recording quality. General American. Lifts S_002191's age; calms Hester's brightness. Only about 4 min. |
| lv_castille | blend partner (low weight) | clean | public domain (LibriVox) | Warm, smooth, a touch of rasp, 187 Hz in narration. Adds warmth and lowers Hester toward 185-210 Hz. Her own South Louisiana accent shows only in the dialect reading, so it is also accent data. Too mature to lead (judged 28-55). |
| lv_hendren | blend partner, **conditional** | doubtful | public domain (LibriVox) | Closest timbre to Taylor of all candidates: youthful (22-35), warm, slightly raspy, mid pitch (223 Hz). Her narration is the most Southern LibriVox voice found (Southern 8.3, rural East Texas 6.7). See the condition below. |

Why the doubtful Hendren is allowed as a blend partner: her licence, the uploader and the files are all confirmed. The one open point is an IMDb page under her exact name (imdb.com/name/nm8568174) that nobody could open from here. Web searches found no credits, and no judge linked her to anyone famous. Condition: someone opens that page before any voice containing her ships. If she is a known performer, drop her and re-run the timbre checks. Until then use her only in experiments, and at most 3 % in the multi-speaker fine-tune.

## Not chosen
- lv_arwine (doubtful): she sells voice-over work, so her voice is part of her income. General American accent.
- ia_es_ashleyf, ia_es_maegan, ia_es_denise (doubtful): named private podcast guests with no documented release. The CC licence does not cover their voice rights, and Louisiana law protects a living resident's voice. Ashley's episode is also about her family's medical story.
- ia_naiomi (doubtful): music of unknown licence under much of the speech, sexual content, an unconfirmed co-holder company.
- ltr_1901 (doubtful): the same person as lv_hester, but re-made by a neural restorer. The raw LibriVox audio is used instead.
- cremad_1007 (reject): ODbL is share-alike, which rule 1 does not allow.
- All other screened readers (lv_savannah, lv_stehlik, lv_holtz, lv_jarmard, fs_*, ia_es_caroline_joel) were not in this round's vetted list.

## Head-to-head (blind screen_judge.py, REPS 2, 3 models, 6 answers each, on the actual reference clips)

| clip | Southern | rural E. Texas | lively | natural | expressive | quality | ages heard | notes |
|---|---|---|---|---|---|---|---|---|
| S_002191, V3 (unenhanced) | **7.83** | **6.83** | 4.67 | 4.50 | 4.17 | 6.67 | 34-65 | all 6 female; "Southern US", some "AAVE" |
| S_002191, V2 (enhanced) | 6.67 | 5.50 | 4.67 | 4.50 | 4.33 | 7.33 | 38-62 | 2 of 6 heard a man |
| Hester, Comic History | 4.17 | 2.83 | 5.67 | 4.17 | 5.00 | 7.17 | 35-45 | 3 of 6 heard some Southern |
| Hester, My Doggie and I | 1.17 | 1.00 | **6.33** | **4.83** | **6.33** | 7.67 | 25-40 | General American |
| S_007685, V3 | 2.33 | 1.17 | 4.17 | 4.00 | 3.50 | 8.00 | **28-32** | General American |
| Castille, narration | 1.33 | 1.00 | 4.83 | 3.83 | 4.67 | 8.00 | 28-45 | General American; 1 breathy |

No judge named a famous person for any clip. Earlier screens (same tool): Hester's Angel of Terror clip had Southern 6.3 and lively 7.7; Castille's dialect reading had Southern 5.7; Hendren's narration had Southern 8.3.

What this changed:
- S_002191's main reference is now the unenhanced GLOBE_V3 copy. It is more Southern and always heard as a woman.
- Hester's main reference is the My Doggie and I cut (younger, livelier). The Comic History cut is kept as `ref_alt_southern.wav` for when accent matters more than age.

## Files
All clips are in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/shortlist/refs/<id>/`, with ids `lv_hester`, `globe_S_002191`, `globe_S_007685`, `lv_castille`, `lv_hendren`.
- `ref.wav`: the 15-20 s reference. Alternatives: `ref_alt_southern.wav` (Hester), `ref_alt_accent.wav` (Castille's own accent), `ref_v2_enhanced.wav` (GLOBE V2 copies).
- `emo_N_<label>.wav`: 3-5 emotional snippets. Hester: teasing, wry and fed up, exasperated, delight, firm. Castille: cheerful, eager, fed up, teasing. Hendren: amused, warm, pleased, surprise. The GLOBE speakers have no emotional speech; their 3 snippets are their best-intoned sentences (firm, question, casual).
- `<name>.txt`: the transcript of each clip. `manifest.json`: per clip the label, duration, rate, loudness, sha256, the exact cut times in the source file (or the GLOBE shard and row of each joined sentence), the transcript and where it came from, plus each source file's URL, licence URL, sha256 and duration.
- Format: mono WAV, 16-bit, at the source's own rate (44.1 kHz for LibriVox and GLOBE_V2, 24 kHz for GLOBE_V3). Loudness -20 to -21.4 LUFS by one linear gain. Where the peak would pass -1.5 dBTP, a fast peak limiter was used (marked in the manifest). No other processing.
- Transcripts: GLOBE clips use the dataset text. LibriVox clips use a second ASR pass (faster-whisper small, beam 5) checked against a first pass, with 3 lines corrected by hand. They are not proof-read against the books. One open word: Castille `emo_2_eager` may be "starved" rather than "starving".

Truest copies of the voices, for the speaker-verification checks later:
- S_002191: 137 unenhanced GLOBE_V3 clips (all labelled thirties, female, United States English) in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/shortlist/work/v3_2191/trim/` (raw FLACs in `.../v3_2191/audio/`, text in `.../v3_2191/sentences.json`).
- S_007685: 62 unenhanced GLOBE_V3 clips in `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/shortlist/work/v3_7685/trim/`.
- LibriVox speakers: the original mp3 files listed in each manifest and in SOURCES.json.

## How to use them (advice for the GPU step)
1. Teacher references: use Hester `ref.wav` for lively, expressive takes and S_002191 `ref.wav` for the accent. Use the emo snippets as style references where the teacher takes one.
2. Starting blends to try: S_002191 + S_007685 (warmer, younger accent anchor); Hester + Castille at low weight (warmer, less bright, closer to 185-210 Hz); both pairs mixed together. Add Hendren only for experiments until her IMDb page is checked.
3. Speaker checks: compare the final voice with every source above, including Hendren and the reserve if they were used, on both speaker-verification models. Keep the evidence in a TIMBRE_CHECK.json.
4. Accent: Hester and S_007685 will not carry a strong drawl. Expect the accent to come from S_002191, the phoneme rewrite and the multi-speaker accent fine-tune.

## Records updated
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/SOURCES.json`: every entry now has a `shortlist` block (role, reason, vet verdict and record, refs folder, head-to-head scores). Vet corrections were applied, with the old values kept under `corrections_2026_12_05`:
  - Hendren's archive.org item has no licenseurl.
  - Castille's and Arwine's licence URL is Public Domain Mark 1.0.
  - Hester's Angel of Terror section 02 is Chapter 3.
  - S_007685's age is thirties (Common Voice self-report).
  - The GLOBE durations are measured values.
  New file provenance was added: Hester's extra LibriVox files, Hendren's section 6, Castille's 128 kbps dialect original, and the GLOBE_V3 copies. The previous version is saved in `shortlist/work/SOURCES.before_shortlist.json`.
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/CREDITS.md`: a new "Chosen sources" section at the top. All chosen sources are public domain or CC0, so no attribution is legally required. Courtesy lines are given. The previous version is in `shortlist/work/CREDITS.before_shortlist.md`.

## Spend and checks
- Judges: 36 calls (about 0.47 USD). Venice balance afterwards: 54.76.
- Pod: not used. All work ran on CPU here.
- Every downloaded LibriVox file matches archive.org's md5, and each one is an "original" file uploaded by info@librivox.org.
- The tools are in `shortlist/tools/`. `finalize.py` rebuilds every clip from `work/picks_final.json`.
