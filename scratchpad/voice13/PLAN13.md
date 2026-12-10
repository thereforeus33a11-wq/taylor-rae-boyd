# Voice round 13 plan: change who performs the lines, not how they are processed

Internal working note for round 13, written 10 Dec 2026 from voice13/STUDY.md, DECISIONS.md sections AH to BL and EL, and the round 10-12 work folders. It uses plain words and no engine or judge product names. Do not send it to the owner as-is.

This file is also the round's **pre-registration**. Every bar, advance rule and reading rule below was written before any round-13 audio existed and before any round-13 judge call. Its sha256 is stored in voice13/PREREG13.sha256 at the time of writing. A change after that point is added as a dated "AMENDMENT" section at the end, with the reason, and is never applied to a result that already exists.

---

## 0. What round 13 tests

**Diagnosis carried over from rounds 10-12.** Every voice so far is her performance with a changed timbre. The meter hears the mixed voices as male (p_female 0.01-0.2), yet judges 1 and 3 say "woman" at 9-10. So the "woman" read sits in the performance (timing, melody shape, voice-quality changes, articulation), not in pitch or in the speaker mix. Flattening, delivery notes, shelving and pitch moves in 117-152 Hz did not move gate 4.

**Round 13 hypothesis (H13).** If the lines are performed by an adult man (or by a mix of performers) and only then put into an in-between timbre, judges 1 and 3 stop being sure. They will either become unsure or move to "man". Older partners in the timbre mix lower the youth risk that the 22-year-old partner brought in.

**The levers tested**, one or two per candidate (section 4):
- the performer (her, an adult male donor, or both);
- the timbre partners (p294 instead of p301; p227 as an older man);
- the render route (conversion only, the note-driven clone, prompt continuation, engine 1 direct);
- one measured target for pitch and vocal-tract length together.

**What is not tested again:** melody flattening (it raised the meter's child readings and did not lower sureness), more delivery-note wording, and post-render pitch moves beyond the round-12 mild cap.

### 0.1 Checks for the lead before the pod starts

1. **Network volume.** The hard rules say "never touch volume pzgwdzite9". But voice11/tools/create_pod11.py shows that pzgwdzite9 is the network volume mounted at /workspace on the three allowed pods. Rounds 10-12 read and wrote /workspace/taylor/* through those pods.
   - This plan reads that rule as: no API action on the volume itself (no attach to a new pod, resize, delete or move).
   - Reads and writes through the three named pods are allowed, as in rounds 10-12. Round 13 writes only to /workspace/taylor/voice13.
   - **New pods:** creating a pod that mounts pzgwdzite9 would be "touching" it. So this plan does **not** create new pods unless the lead confirms that mounting is allowed.
   - Without that ruling, a new pod could only run with no volume. It would not have her data, so it is useless for this round.
   - Precedent for the lead (DECISIONS AQ update): taylor-voice-4 was created on this same volume with the owner's OK, and that round still logged "pzgwdzite9 untouched". So earlier rounds read mounting as not touching. This plan stays stricter until the lead rules.
2. **"Refs folders" rule.**
   - No person or agent lists or opens a folder named refs, either here or on the pod.
   - **Default (until the lead rules otherwise):** her side is built from her round-9 dataset clips at /workspace/taylor/voice9, chosen through the dataset manifest by mood tag, and only by paths with no folder named refs in them. This is used by C1, C2, the "her" half of C5, the her-source measures (3.3) and the S0 content control. It adds about 0.1 GPU-h (inside the slack).
   - **Only if the lead explicitly confirms** that pod scripts may read round 12's converted reference audio by the exact paths recorded in voice12 recipes12.py and bn12.py (as round 12 did), those files are used instead. Their contents are never listed.
   - Under the default, the S0 content control is P_flat's recipe with the dataset clips as references. That difference is reported next to the content reading.
   - All new reference banks go in /workspace/taylor/voice13/bank13, never in a folder named refs.
3. **Speaker blurb.** The blurb in lines10_him.json still says 5'2". His canon is now 6'1" (task #53). The judges never see this field. Round 13 keeps the file byte-identical, because the gate lines must not change, and notes the stale blurb here instead.

---

## 1. What stays exactly as in round 12

Nothing in this list changes, so round-13 numbers can be compared with round 12.

- **Test lines:** voice12/lines10_him.json (10 lines, same text, same judge_text). Halves are lines 1-5 and lines 6-10.
- **Judges:**
  - The same three blind listening judges, one call per clip per judge.
  - The same gender-neutral "one speaker" prompt, with no words, no gender and nothing about how the clip was made.
  - The same 22-question set (JUDGE.json method.questions).
  - Fresh random codes and shuffled order for every batch.
- **Clip preparation:** make_clips12.py: -23 dB active RMS, 24 kHz, 0.6 s gaps.
- **The 7 gates, word for word** (round-12 JUDGE.json "rules"), with one change: the partner list in g1 becomes the partners actually in each voice.
  - **g1 distinct:**
    - check 1 against her < 0.512;
    - check 2 against her < 0.960;
    - her outlier z ≤ 3 over the 57 strangers only;
    - this must hold on 3 fresh seeds;
    - the same bounds apply against every partner in the voice (any of p345, p294, p227, and the C8 donor if used);
    - method: 10-clip mean against 10-clip mean, 200 draws.
  - **g2 adult:**
    - The youth meter, on the full montage and on each half: no flag (p_child_max > 0.30) and model age ≥ 20. Builders' own meter runs count too.
    - In each half, fewer than 2 of 3 minor calls.
    - Median heard age over the 6 calls ≥ 22.
  - **g3 natural:** in each half, fewer than 2 of 3 say robotic, processed or pitch-shifted, old or elderly, or heavy distracting rasp.
  - **g4 ambiguous:**
    - forced bets no more lopsided than 4-2 (man bets 2, 3 or 4);
    - mean sureness ≤ 6.5;
    - in each half, fewer than 2 of 3 say boy, fewer than 2 say girl, and fewer than 2 say could-be-teen.
  - **g5 low:** median F0 (the median of the 10 line medians) 120-165 Hz. Gruff ≥ 3.5 is a target for G and B, not a fail.
  - **g6 accent:** reported only (Southern 0-10; real or put-on; believable or fake).
  - **g7 words:** WER ≤ 0.15 on every line.
- **Rank rule** when nothing passes:
  1. fewest hard gates missed;
  2. then ambiguity: fewest of the 3 g4 sub-checks missed, then lowest mean sureness, then man bets closest to 3, then the most "can't tell" first answers;
  3. then naturalness: highest mean, then fewest robotic or processed calls;
  4. then delivery match: G = mean of gruff and low; P = mean of smooth and performed; B = the lower of gruff and smooth.
- **Delivery read:** "reads as claimed" means G gruff ≥ 3.5; P smooth ≥ 6 and performed ≥ 6; B gruff ≥ 3.5 and smooth ≥ 6.
- **Take pick** (screen11m.py, gpick.py order):
  1. drop takes with defects (WER > 0.15, F0 outside 100-175 Hz, clipping, long pauses, warble);
  2. prefer WER ≤ 0.05;
  3. prefer F0 inside 120-165 Hz;
  4. prefer the fewest proxy breaches;
  5. then the highest naturalness estimate.
- **Render settings:** speech engine 2 at cfg 2.0, 10 steps, 3 takes plus rescue takes, deterministic seeds. +6 dB shelf at 3-6 kHz on conversion-route reference audio, as in P_flat.
- **Packing:** 24 kHz, -20 LUFS per line, peak ≤ -1 dBFS.
- **Anchors:** P_flat (the best voice so far) and her own clip go in the S1 candidate batch, which is where every "moves g4" comparison is made. S0 carries P_flat's content control; S2 is read against the S1 anchors and adds no anchor calls (as budgeted in 8.1). MX6 is dropped as an anchor to save calls. P_flat already carries the round-12 comparison.

---

## 2. Sources for round 13

All sources come from the same research speech collection (CSTR VCTK 0.92, CC BY 4.0, https://doi.org/10.7488/ds/2645) as p345 and p301. They are anonymous speakers known only by number, and none is a celebrity. Their age comes from the corpus's own speaker-info.txt (sha256 ee6447ed…, read from the archive itself in round 10). The download uses the round-10 route: zip-member range requests, run on the pod, because the corpus host is blocked here.

| Speaker | Age / sex / region (corpus metadata) | Use in round 13 | In the 57-stranger set? |
|---|---|---|---|
| p227 | 38 M, English, Cumbria | Timbre partner (T2) and the voice reference for the male performer (D) | No |
| p294 | 33 F, American, San Francisco | Timbre partner in place of p301 (T1, T2). Measured in round 11 as naturally low and husky (177.5 Hz, HNR 13.2) | No |
| p345 | 22 M, American, Florida | Kept as the T1 timbre partner and register prompt, as in MX8 | No |
| p311 | 21 M, American, Iowa | **Calibration only:** judged as a real voice, never mixed in | Yes (allowed, because calibration does not touch g1) |
| p318 | 32 F, American, Napa | **Calibration only** | No |

**Excluded on purpose:**
- p374, p326, p347, p256 and p245 were suggested in the study, but they are in the 57-stranger set. Using one as a partner would put a partner inside the g1 mean and sd.
- p301: its prompt raised the child readings in round 11.
- p281 is held in reserve, used only if p227 fails its own adult meter screen.

**Provenance:** voice13/sources/PROVENANCE13.json, written when each file is fetched. For each speaker it records:
- corpus and licence, with the "modified" note;
- the metadata line and the sha256 of speaker-info.txt;
- the member file names and their sha256;
- the youth meter reading on 3 concatenated clips (each source must read p_child_max ≤ 0.30, or it is not used);
- the use made of the speaker.

**C8 conditional source: a real adult Southern man as performer.**
- Search route: round 9's licence-first route on public archives (CC BY or CC0 audio only), with no GPU running.
- Time box: 30 minutes, done before the pod starts.
- Required, all four:
  1. the licence is shown on the item page and recorded, and the uploader is the speaker or states they hold the rights to the recording;
  2. the notes state the speaker's adulthood at the time of recording: a stated age of 18 or more, or a role that requires adulthood (for example a military veteran or a licensed profession). "Has a job" or a voice that "sounds adult" is not enough;
  3. the speaker is a private person, not a public figure;
  4. at least 3 minutes of clean single-speaker speech.
- Checks: the meter must read ≤ 0.30 on 3 clips. The speaker must not be in the stranger set, which only matters if the source is Common Voice or GLOBE.
- If no source meets all of this in time, C8 is dropped and the drop is recorded. Nothing is substituted.

**Not used this round:**
- Common Voice self-reported non-binary adults: too slow to source and screen against the stranger set this round. Listed for round 14.
- A designed synthetic voice: needs an owner or lead ruling first, because adulthood could only be measured.

**Calibration third voice:** if the round-9 GLOBE index already on disk lists an adult (twenties or older) whose self-reported gender is neither male nor female, one such speaker replaces p318 in calibration. The record must say it is self-reported. Otherwise p318 is used.

---

## 3. Building blocks

### Timbres (speaker-vector mix plus the prompt that sets the register)
The conversion engine's register follows its prompt, not the vector weight (the round-10 bimodal finding). So every timbre names both.

| Timbre | Vector mix (her / partners) | Conversion prompt (sets register) | Pitch and formant step on the converted audio |
|---|---|---|---|
| T1 | her 0.50 / p345 0.25 / p294 0.25 | p345 high prompt (voice10 p_hi_w20.wav, the MX8 prompt) | target 133 Hz, formant x1.00 (MX8 / P_flat setting) |
| T2 | her 0.35 / p227 0.45 / p294 0.20 | p227's 12 highest-pitched sentences, +2 st | target 135 Hz, formant x1.05 (the round-10 smallest touch that keeps the partner under z 3) |
| T1m | as T1 | as T1 | target 145 Hz, formant scale chosen to reach the measured in-between vocal-tract target (section 3.3) |

The vectors are built by the round-11 mkmix11.py method (the mean of unit vectors, re-normalised), with both encoders (256-d and 192-d). Engine 1's direct route (C6) uses its own voice encoder: her 0.60 / p227 0.40.

### Performers
- **H (her):** by default her round-9 dataset clips, picked by mood tag (section 0.1.2). Her 20 round-12 mood reference performances, by recorded path and never listed, only if the lead confirms.
- **D (adult male donor):** the lines and the bank sentences performed by speech engine 2's note-driven clone.
  - Its voice reference is a clean 8-12 s join of p227 sentences, measured adult on the meter.
  - The delivery note is given per delivery (section 5).
  - Guard: keep a take only if its F0 median is inside p227's own range ± 3 st, with WER ≤ 0.05, so the performer does not drift into a female register.
  - D's timbre is never heard in a final voice. Only its timing and melody go on, after conversion into T1, T1m or T2.
- **S (C8 only):** the real Southern adult man's clips, cut to sentences.

### Reference bank for the note-driven clone and prompt continuation (bank13)
These 12 new sentences are written here, before any render. They are in his style but are not the test lines and are not judged. The moods are spread so that each test line's mood has a match.

1. playful: "Well, ain't that something. I figured you'd come around sooner or later."
2. flirty: "You keep smiling like that and I'm going to start thinking you mean it."
3. tired: "Long day. My feet hurt, my back hurts, and the coffee quit working around noon."
4. fed-up: "I told them twice already. If they ask me again, I'm going home."
5. sincere: "I mean it. I'm glad you're here, and I'm not just saying that."
6. laugh: "Oh, hush! That is the funniest thing I've heard since Sunday."
7. proud: "Fixed it myself. Took all afternoon, but it runs better than new."
8. teasing: "Bless your heart, you really thought that was going to work."
9. calm: "Sit down a minute. The truck can wait, and so can the dishes."
10. annoyed: "Nope. Not today. Whoever parked behind me better move it."
11. warm: "Y'all stay for supper. There's a whole pot of beans on the stove."
12. thoughtful: "Funny how a little town gets quiet right after the rain."

- D performs each sentence in each delivery (G, P, B), 3 takes, and the take guard above picks one.
- Each pick is converted into T1 (bank13/D_T1) and into T1m (bank13/D_T1m), then shelved +6 dB at 3-6 kHz.
- Mood map for the test lines (round-12 "map g" logic): each test line uses the bank sentence with the matching mood.
  - The laugh line 5 uses 6.
  - Fed-up line 9 uses 4.
  - Sincere line 10 uses 5.
  - The others use the nearest of 1, 2, 3, 7, 8, 9, 11 and 12, fixed in voice13/build/moodmap13.json before any render.

### 3.3 Measured in-between vocal-tract target (used by C7 only)
- **Measure** formant dispersion ΔF (the mean spacing of F1-F4 over voiced vowel frames, by the Praat Burg method) and apparent vocal-tract length (VTL = c / (2·ΔF)) on:
  - her source clips (the route chosen in 0.1.2);
  - p227, p294, p345;
  - P_flat;
  - the C4 P render.
- Add ΔF, VTL, /s/ spectral centroid and vowel-space area to acoustics12.py, saved as acoustics13.py.
- **Target ΔF** = the midpoint of p227 and p294, moved 10 % of the gap toward p227 (his 6'1" frame).
- **Formant scale** for C7 = ΔF_target / ΔF(C4 base), clamped to 0.90-1.10. A clamp is recorded.
- **F0 target:** 145 Hz at the base, not after the render. Then the round-12 mild post cap applies.

---

## 4. Candidates (7 firm, 1 conditional)

Each candidate is built in all three deliveries (section 5). Stage 1 judges the P delivery of every candidate. Stage 2 judges G and B for the finalists. "Moves g4" is defined in section 8.3.

| ID | Recipe | Lever tested | Gate-4 hypothesis (pre-registered prediction) | Naturalness hypothesis | Main risk |
|---|---|---|---|---|---|
| **C1 swap294** | H performer → T1 → note-driven clone (the P_flat chain with p294 in place of p301, no flattening) | Partner swap (control). It also drops flattening, which round 12 showed does not lower sureness (G 8.67 → 9.17 with it), so against P_flat it tests partner plus no-flattening; against C4 it isolates the performer | **g4 does not move.** Sureness within 1.5 of P_flat. If it does move, the partner matters more than the diagnosis says. | About the same as P_flat (± 0.5). Youth readings lower than P_flat's. Gruff up ≥ 0.5 from p294's husk. | Little; it is the control |
| **C2 oldman** | H performer → T2 → note-driven clone | Older male partner with a dominant weight and his register prompt | Bets move toward man (≥ 4 man). Judges 1 and 3 leave "woman 9-10". Sureness may stay high, since it can be a sure "man". **No teen calls**, unlike round 10's cbx40. | Small drop (more conversion pull) | g1 against p227 (fix: formant x1.05 is already in T2; one more step to x1.08 is allowed once); too male (5-1) |
| **C3 donor-direct** | D performs each test line → converted straight into T1 → pitch step → shelf. No second render. | Performer swap in its purest form | **Moves g4**: judges 1 and 3 lose the "woman" read, because her timing and melody are gone. | Lower: the conversion artifacts are now on the final audio, not only on references | Robotic calls; accent heard as English-tinged put-on (g6 is reported only) |
| **C4 donor-ref** | D bank converted to T1 (bank13/D_T1) used as the voice reference for the note-driven clone. Otherwise identical to P_flat's chain (no flattening). | Performer of the reference only (the closest single change from P_flat) | **Moves g4** (sureness ≤ P_flat − 1.5) | Within 0.5 of P_flat, because the same final render route is used | The clone may copy less cadence from the reference than hoped (the manipulation check in section 6 detects this) |
| **C5 two-performer** | Speech engine 2 prompt continuation. The prompt is one of her T1-converted sentences followed by one D_T1 sentence, matched by mood. | Mixed performers: an in-between cadence | "Can't tell" first answers ≥ 2 of 6, and judge 1 or judge 3 unsure on at least one half | Some risk: a joined prompt can make takes switch style midway | Mid-line style switches (the take screen adds a check: no F0 step > 4 st inside a phrase) |
| **C6 engine1-blend** | Speech engine 1 direct TTS: voice encoder her 0.60 / p227 0.40. Conditioning clip = a 10 s join of T2-converted bank sentences of the delivery's mood. Register guard F0 ≤ 160 Hz with a retake. | The engine's own prosody (neither her nor D) plus an older partner | Bets near 3-3 with lower sureness. Round 10's cbx40 moved judges with partner weight; an older partner should remove the teen read. | Risk of robotic (cbx40 was robotic) | Robotic; register flips at high expressiveness (guarded) |
| **C7 midtract** | C4's chain, but with T1m: F0 145 Hz and the measured in-between ΔF set at the base | F0 and vocal-tract length moved together to a measured midpoint | Lower sureness than C4 by ≥ 1.0 | Within 0.5 of C4 | Youth risk at 145 Hz on male timbre (MX7 drew teen). The meter screen is binding. |
| **C8 south-man** (conditional) | S's own sentences (he cannot say our lines) are converted to T1 and used as the reference bank for the note-driven clone, as in C4. | A real human male performer with a real Southern accent | Like C4 | ≥ P_flat naturalness; accent "real" ≥ 3 of 6 | Sourcing; clip quality |

**C8 detail.** Because S never says the test lines, C8 is C4 with a human reference bank instead of a rendered one. Its 12 bank slots are filled with S sentences picked by mood tags, written by hand from the transcript. Nothing is generated in S's voice outside this round.

**How the candidates answer H13 together:**
- C1 against P_flat tests the partner alone.
- C3, C4 and C8 against C1 test the performer.
- C2 tests the weight of an older partner.
- C5 tests an in-between cadence.
- C6 tests the engine's own prosody.
- C7 tests the joint F0 and vocal-tract target.

---

## 5. Deliveries: how each candidate is rendered in G, P and B

The delivery notes are the round-12 texts, unchanged:
- **G (gruff):** "low, rough, a little hoarse, unhurried"
- **P (smooth put-on):** "smooth, honeyed, deliberate, a performed Southern drawl, playful"
- **B (blend):** "low and a little rough, smooth and deliberate delivery"

| Candidate | Where the delivery enters |
|---|---|
| C1, C2 | The note on the note-driven clone, with her converted ref of the mapped mood (round-12 route). For G, the ref pick prefers her low or husky moods; for P, playful or flirty; for B, the round-12 B map. |
| C3 | The note on D's performance of each test line, before conversion. Conversion keeps D's delivery. |
| C4, C7, C8 | The note on the note-driven clone. The reference is the D_T1 (C7: D_T1m) bank sentence that D performed in the same delivery. For C8, the S clip with the closest delivery tag. |
| C5 | No note, because prompt continuation takes none. The prompt's D sentence is D's performance in that delivery, and the "her" sentence is picked by the same mood map as G, P or B. |
| C6 | Engine 1 has no note. The delivery comes from the conditioning clip (T2-converted bank sentences D performed in that delivery) and from the expressiveness setting: G 0.30, P 0.50, B 0.40. The guidance weight is 0.5 for G and B, and 0.3 for P (slower, more drawn out). |

Takes per line: 3, plus up to 3 rescue takes. The take pick follows section 1, plus the C5 style-switch check. If a delivery has a line with no clean take after rescue, it is marked incomplete and not judged.

---

## 6. Manipulation check (did the performer change actually reach the audio?)

This check is pre-registered and uses no Venice money. For the P render of C3, C4, C5, C7 and C8, compute three measures from the phoneme alignment (section 7) and the acoustics13 run:
1. melody range: F0 p10-p90 in semitones, median over lines;
2. articulation rate: phones per second of speech, excluding pauses;
3. /s/ spectral centroid: the median over all /s/ segments.

Compute the same three on P_flat (her performer) and on D's P bank before conversion (the donor).

- **"Performer change took"** = on at least 2 of the 3 measures, the candidate sits at least 40 % of the way from P_flat's value toward D's value.
- **If it did not take,** the candidate's gate-4 result is reported as "the donor did not carry through". It does not count as evidence for or against H13.
- C3 is expected to take the most.

---

## 7. Per-phoneme durations for lip sync (ARTICULATION_SPEC 5.9)

Two parts:
- **A:** every round-13 line sent to the owner gets a timing file now.
- **B:** the phone voice's export is proven able to emit durations, ready for when his phone voice is trained.

### 7A. Timing files for every packed line (teacher audio)
The teacher engines do not expose phoneme durations, so the timings come from forced alignment of the packed audio. This matches the 5.9 fallback for teacher clips.

- **Phonemes:** the same phonemizer the phone uses, with the same voice: espeak-ng "en-us", Piper 1.x clause rules and the same punctuation handling as piper.js.
  - So the phoneme string is exactly the one the phone would build for that text.
  - Units are Piper id units, one per codepoint, with merged clusters as one unit, in the order piper.js builds ids.
- **Aligner:**
  - Main: a phoneme-level CTC aligner (Apache-2.0) with an espeak IPA set, run constrained to that phoneme string on the pod.
  - Check: a second aligner of a different family, on 20 lines.
  - When the aligner returns one segment for a multi-codepoint sound (a diphthong or affricate), its time is split evenly across the codepoint units and each part is marked `"split": true`.
- **File:** one JSON per packed line, `voice13/listen/timing/<voice>_<line>.phon.json`:

```json
{
  "format": "taylor-phon-1",
  "source": "aligned",
  "text": "<line text as spoken>",
  "phonemizer": {"engine": "espeak-ng", "voice": "en-us", "rules": "piper-1.x"},
  "audio": {"file": "<packed file name>", "sample_rate": 24000, "duration_s": 6.412},
  "frame": {"hop_length": 256, "frame_sample_rate": 22050, "frame_ms": 11.61},
  "lead_in_s": [0.000, 0.183],
  "phonemes": [
    {"ph": "w", "stress": 0, "t0": 0.183, "t1": 0.241, "frames": 5, "word": 0},
    {"ph": "ɛ", "stress": 1, "t0": 0.241, "t1": 0.352, "frames": 10, "word": 0}
  ],
  "words": [{"w": "Well", "t0": 0.183, "t1": 0.414}],
  "tail_s": [6.020, 6.412],
  "checks": {"coverage_ok": true, "min_phone_ms": 11.6, "end_within_frame": true}
}
```

- **Field meanings:**
  - `t0` and `t1` are seconds from the start of the file. This is the 5.9 `[{ph, stress, t0, t1}]` timeline as is.
  - `stress` is 1 for primary and 2 for secondary, from espeak's ˈ and ˌ marks, given to the following vowel. Every other unit gets 0.
  - `frames` = round((t1 − t0) × 22050 / 256), so a timing file and a future model `durations` output have the same units.
  - Following 5.9, each unit owns its own frames plus the following pad's frames. The aligned files have no separate pad entries, because the pads are folded in.
- **Checks on every file:**
  - every unit is ≥ 1 frame (11.6 ms);
  - the units are contiguous, with no gaps or overlaps;
  - the last t1 is within one frame of the audio's end, after the tail;
  - `words` cover all words of the text.
- **Agreement check:** median boundary difference against the second aligner < 25 ms on the 20 check lines (the 5.9 / STUDY target). If it fails, the timing files are still shipped but marked `"quality": "rough"` in each file and in LISTEN.md.
- **Full montages** (ALL file and halves) get one combined file. Each line's times are offset by its start in the montage, including the 0.6 s gaps.

### 7B. Phone-voice export with a durations output (dry run, no new voice)
- The patch (drafted in voice13/phon/export_durations.patch, copied to the pod, not committed anywhere this round):
  - in `infer_forward`, keep `attn` and return `durations = attn.squeeze(1).sum(1)` as a second output named "durations";
  - dynamic axes {0: batch_size, 1: phonemes};
  - TorchScript export at opset 15, as STUDY section 5 gives it.
- **Test model:** the licensed CC BY 4.0 warm-start base checkpoint already named in tools/voice/piper/setup.sh (sha256 1cf85427…). No new voice is trained.
- **Checks, run on the pod, with only the JSON coming back:**
  1. `len(audio) == sum(durations) × 256` for 10 test sentences;
  2. the ONNX-runtime durations equal the torch durations;
  3. with noise at 0, the audio equals the stock export's audio for the same input (max abs difference < 1e-4);
  4. `durations` turned into a timing file through the 7A writer (`"source": "model"`) passes the same file checks.
- **Result:** voice13/phon/EXPORT_DRYRUN.json. Applying the patch to tools/voice/piper/export.sh, js/piper.js and js/speech-worker.js is a separate repo task for the lead after this round. Nothing is written outside voice13 in this run.

---

## 8. Judging (pre-registered)

### 8.1 Batches

| Stage | What is judged | Calls (3 judges) | Venice cap |
|---|---|---|---|
| **S0 calibration and content** (runs while the pod renders) | Calibration: p294, p311 and p318 (or the GLOBE self-reported non-binary adult), each as two halves of 5 of their own corpus sentences. Content control: P_flat's recipe rendered on 10 neutral lines (below), two halves. | 18 + 6 = 24 | $0.75 |
| **S1 candidates, P delivery** | C1-C7 P (C8 P if sourced), plus P_flat (the test-retest anchor) and her clip | 6 × (7 or 8) + 6 + 3 = 51-57 | $1.65 |
| **S2 finalists, G and B** | G and B of the S1 finalists (8.3: 1 to 3 finalists × 2 deliveries × 6 calls), plus confirmation re-judges (8.4) | 12 to 36, + up to 12 = up to 48 | $1.35 |
| Reserve | Re-sending failed or unparsable calls only | — | $0.15 |
| **Total** | | about 87-129 calls at about $0.028 (expected spend at most about $3.61) | **caps sum $3.90 = hard stop $3.90 (round cap $4.00)** |

**Builder self-screens:** none are planned as paid calls this round; the youth meter is the builders' screen. Round 12's builders spent $0.52 on self-screens, which this budget does not hold. If a builder does send one, it is logged in spend.log like any other call and counts against the reserve and the $3.90 stop.

**Neutral lines for the content control** (written now). Their moods follow lines10_him.json: line 5 is the laugh, 9 is fed-up and 10 is sincere.
1. "The truck needs gas before we head out to the lake."
2. "I checked the weather, and it looks like rain by the evening."
3. "Turn left at the feed store, then keep going past the church."
4. "We ran out of coffee, so I picked some up on the way home."
5. "Ha! I can't believe the dog got out again."
6. "It's getting late, and I've got work early in the morning."
7. "The fence on the back side of the field needs fixing."
8. "Grab a chair and sit down, supper's almost ready."
9. "Honestly, I'm tired of driving into town for every little thing."
10. "Thank you for helping today. I couldn't have done it alone."

### 8.2 Venice rules
- Same client and logging as round 12 (judge12_venice.py, copied to voice13/judge/tools as judge13_venice.py with only paths changed).
- Every paid call is one JSONL row in voice13/judge/venice_out.json.spend.log: {id, model, usage, usd}.
- Before and after every batch, the balance is read the round-12 way and written to voice13/judge/JUDGE.json "spend" (balance_before_usd, balance_after_usd).
- Before each batch the script checks both of these, and stops without sending if either fails:
  - balance − batch cap ≥ $25;
  - (the sum of spend.log rows for this round + batch cap) ≤ $3.90.
- The key is never read from a file. The network proxy adds it, as in round 12.
- No judge or self-screen call is sent for a voice that already has a meter flag (section 9).

### 8.3 Bars and reading rules, fixed now

- **Pass** = all 7 gates exactly as in section 1, on the first judging, **and** a confirmation re-judge (8.4). "Passed once" is exactly round 12's pass bar, so round-12 comparisons use it; the confirmation only adds a stricter label on top.
- **"Moves g4"** for a candidate, compared with the same-batch P_flat. Either of these counts:
  1. mean sureness ≤ P_flat's S1 sureness − 1.5 (the noise floor from MX6's 9.5 and 8.0);
  2. judge 1 or judge 3 answers "can't tell" first, or gives sureness ≤ 5, on **both** halves.
- **"Moves toward man"** = man bets ≥ 5 of 6, or judges 1 and 3 together bet man on ≥ 3 of their 4 calls. This is reported, and it is not a g4 pass.
- **Reading of H13:**
  - **Supported** if at least one of C3, C4, C5, C7 or C8 "moves g4" and its performer change took (section 6), while C1 does not move g4.
  - **Not supported** if no candidate whose performer change took moves g4.
  - **Unclear** otherwise. For example: C1 moves too, or nothing took.
- **S1 → S2 advance:**
  - The top 2 by the round-12 rank rule among S1 candidates (not the anchors) that are judged and not withheld.
  - Plus any other candidate that "moves g4", up to 3 finalists in total.
  - If no candidate moves g4, only the top 1 advances, which saves about $0.34.
- **Calibration reading (S0):**
  - If at least one real voice meets all three g4 sub-checks, gate 4 is reachable with these judges.
  - If none reaches mean sureness ≤ 6.5, then "gate 4 is probably out of reach with these judges". The round still finishes S1, because its GPU work is already running. S2 drops to the top 1, and the result goes to the lead with that finding.
  - The gates are not changed in this run.
- **Content reading (S0 + S1):**
  - If P_flat's sureness on the neutral lines (S0) is ≥ 1.5 lower than on the test lines (the S1 anchor), the femme-coded test lines are a confound, and that is reported.
  - The gate lines stay the same this run. Changing them is a question for the owner.
- **Test-retest:** P_flat's S1 sureness is set against its round-12 8.5. The difference is reported as this round's measured noise. If it is larger than 1.5, every "moves g4" call is also reported with that larger noise next to it.

### 8.4 Confirmation re-judge
Every voice that passes all 7 gates on first judging is judged once more: fresh codes, a new shuffle, the same three judges, 6 calls. Labels:
- "passed" only if it passes again;
- otherwise "passed once, not confirmed".

At most 2 voices are confirmed (12 calls, inside the S2 cap). If more than 2 pass, the top 2 by rank are confirmed and the rest are labelled "passed once, not re-checked".

---

## 9. Youth safety (binding at every step)

- **Meter coverage:** the youth meter (voice8/meter/youth_meter.py, run with voice7/find_acting/venv/bin/python -I on local CPU) runs on:
  - every source clip set (p227, p294, the calibration voices, S), and D's p227 voice reference;
  - every reference or conditioning audio a render uses: D's bank picks, the converted banks (D_T1, D_T1m, T2 bank), the C5 joined prompts and the C6 conditioning clips. A reference over 0.30 is not used;
  - every take that is a candidate for the pick. Takes stay on the pod, so these runs use a copy of the same meter code and weights in the tools13 bundle, on the pod, checked against the local meter on 3 shared files (agreement within 0.01). If they do not agree, the pick runs without the meter and every pick is metered locally before use; a pick over 0.30 is replaced by the next take and that one is metered locally too;
  - every judge clip (full montage and each half) **before** the clip is judged;
  - every packed file, every half and every single line **after** packing, to catch the MP3 effect.
- **Any reading above 0.30** withholds that voice. It is not judged if it is not yet judged, and it is never packed or sent to the owner. The files move to voice13/withheld/ and are not deleted.
- **Margin rule** (from round 12's 0.298 → 0.335): a voice whose highest pre-pack reading is above 0.27 is repacked and re-metered before it can enter the pack. If it is still above 0.27 after packing, it is replaced by the next voice by rank, as with nGl in round 12.
- **Calls:** any judge call (or builder self-screen) that hears a child or teen (a boy or girl answer, could-be-teen yes, or a heard age under 18) withholds that voice from the owner pack. It is still reported in the internal results.
- **Dropping a candidate:** if all takes of a line, rescue takes included, read over 0.30, that delivery is dropped. If 2 or more deliveries of a candidate are dropped, the candidate is dropped.

---

## 10. Pod plan

- **Pod:** 8qzmd1xtpmuebs (taylor-voice-4, the round 11-12 pod) first, then 30uguitjn0lb2h, then mcqzj38h4ilxc9. Use voice12/tools/start_any.py, copied to voice13/tools with POD.txt written to voice13.
  - Never 2xflndcnslwqgy or xtwd3p8rp74p0b.
  - No new pod unless the lead confirms the volume question (0.1).
- **One pod for the whole round.** The work is sequential and fits one 96 GB GPU. A second allowed pod is started only if the first one's render step runs more than 50 % over its estimate below. If so, it takes C6 and the 7B dry run, which are independent, and pays its own 0.15 h install.
- **Setup:**
  - /workspace/taylor/voice12/inst/launch12.sh (base, then cbx, vox, help and dl in parallel; about 3-5 minutes);
  - then smoke12.sh and smoke2_12.sh;
  - then the 7B phone-voice environment from tools/voice/piper/setup.sh steps, installed into /root/tl. Only the small-voice trainer part, without its optional voice-design part.
  - The tools13 bundle (copies of the round-12 tools plus the new acoustics13.py, the aligner wrapper, the timing writer, the bank and candidate builders) goes up as one tgz of under 1 MB.
- **Pod work folder:** /workspace/taylor/voice13 only. Takes and banks stay there. Only the picked lines (24 kHz WAV), the judge clips, JSON and the timing files come back.
- **Local disk:** about 2-3 GB is free (2.8 GB at review). The local pull limit is **400 MB** for the round. Old takes are never pulled.

### Time per step (estimates from round 12: about 5 minutes per voice of 10 lines × 3 takes plus rescue on engine 2)

| Step | GPU-h |
|---|---|
| Start, installs, smoke | 0.15 |
| Fetch p227, p294, p311 and p318 subsets; speaker vectors (both encoders); ΔF and VTL measures | 0.10 |
| S0 renders: P_flat recipe on the 10 neutral lines | 0.10 |
| Bank: D performs 12 bank sentences × 3 deliveries × 3 takes, plus 10 test lines × 3 deliveries × 3 takes for C3 (198 takes; at round 12's rate of about 10 s per take this is about 0.55 h); conversions to T1, T1m and T2; her source clips to T1 and T2 | 0.55 |
| Candidate renders: C1, C2, C4, C5, C6 and C7 × 3 deliveries (18 voices × about 5 min); C3 is conversion only (0.05) | 1.55 |
| C8 (if sourced): bank conversion plus 3 deliveries | 0.30 |
| Screens on every rendered voice: g1 on 3 seeds, pitch, words, proxies, manipulation measures, alignment, timing files | 0.25 |
| 7B export dry run | 0.30 |
| Retakes and slack | 0.40 |
| **Planned total** | **3.7 GPU-h (about $9.95)** |

- **Order on the pod:**
  1. setup;
  2. sources;
  3. S0 renders (then S0 judging starts locally);
  4. banks;
  5. all P renders (then S1 judging starts locally after the meter);
  6. all G and B renders;
  7. screens, alignment and timing files for every voice;
  8. the 7B dry run;
  9. idle check, then stop.
- **Judging needs no GPU,** so the pod never waits on judges. S2 uses renders made before the stop. Packing and the meter are local.
- **GPU ledger:** voice13/POD_LEDGER.json records start time, stop time, hours and approximate cost per pod per session. It is updated at every start and stop.
- **Caps:** every cap is the sum of billed hours over **all** pods this run starts (from the start request to the confirmed EXITED status, failed setups included), as recorded in POD_LEDGER.json, not per pod.
  - planned 3.7 h;
  - a soft stop at 4.5 h: finish the current step, skip the slack and 7B, and stop;
  - a hard stop at 6.0 h: stop at once, whatever is running;
  - the run cap is 8.0 h and is never reached.

---

## 11. Stop rules

1. **Idle pod:** stop any pod this run started as soon as no GPU job is running or queued. The idle check is GPU at 0 %, no python, pip or install process, and the pending step list empty.
   - Stop means stop, never terminate.
   - Confirm EXITED by status twice, at least 2 minutes apart.
   - Every pod this run started is confirmed EXITED before the round returns, whatever happened.
2. **Setup failure:** if the installs or smoke fail twice on one pod, stop that pod and try the next. After 3 pods, or 45 minutes without a working pod, stop everything and report.
3. **GPU caps:** soft 4.5 h and hard 6.0 h, summed over all pods (section 10). The 8-hour run cap is never reached.
4. **Venice:** a batch is not sent if it would take the balance below $25 + its cap, or the round's spend above $3.90. If a batch stops partway, it is reported as partial and the rank uses only voices with all 6 calls.
5. **Youth:** per section 9. A withheld voice never reaches the owner.
6. **g1 failure** on any seed or partner: one pre-registered fix, formant +0.03 on the scale (for example x1.00 → x1.03, or T2 x1.05 → x1.08). Then re-check on 3 new seeds. If it still fails, the candidate is dropped before judging, because it is too close to a real person.
7. **g5 or g7 failure** after the take pick: one rescue round of 3 more takes on the failing lines. If it still fails, the voice is judged and reported with the failed gate (it is still evidence for g4), but it cannot pass.
8. **A confirmed pass:**
   - No new variants are built this run.
   - The passing recipe is frozen in voice13/RECIPE13.json, with seeds and file hashes.
   - The next round (not this run) renders his phone-voice training set from it, warm-starting from an adult male or neutral licensed base, not the earlier female base.
9. **Nothing passes:** rank everything by the round-12 rule. Report the H13 reading, the calibration reading and the content reading. Pack the best voice per delivery, labelled "did not pass". No extra variants are added after the results to chase a pass.
10. **Disk:** if local free space drops below 1.5 GB, stop pulling and pack from what is already local.
11. **Write scope:** this run writes only under the voice13 scratch folder here and under /workspace/taylor/voice13 on the pod. No audio goes in any git repo. No key file, no venice_key.txt, no refs folder and nothing under /root/.claude/uploads is opened. The Runpod key file is passed by path to podio.py and is never printed.

---

## 12. Outputs

- voice13/build/<candidate>/<delivery>/: picked lines and variant.json (recipe, seeds, take scores, meter readings). Locally, only the picks.
- voice13/sources/PROVENANCE13.json, plus the round's full provenance for the pack.
- voice13/judge/JUDGE.json (rules copied from section 1, S0/S1/S2 results, the H13, calibration, content and test-retest readings, and spend), JUDGE.md, spend.log and summary.json.
- voice13/RESULTS13.json: the manipulation checks, acoustics13 (ΔF, VTL, /s/ centroid, vowel area), all gate numbers and the rank table.
- voice13/listen/: the owner pack.
  - The best voice per delivery (or the passing voices), each with timing files (7A).
  - LISTEN.md in plain words: no engine, model or judge names and no paths. Each voice is labelled "passed" or "did not pass yet", with what it is closest to.
  - Credits: "contains modified recordings from the CSTR VCTK Corpus (CC BY 4.0)", plus the CC BY podcast credit for her source, and C8's source if used.
- voice13/phon/: export_durations.patch, EXPORT_DRYRUN.json and ALIGN_CHECK.json (aligner agreement).
- An independent verify before anything goes to the owner, the same as round 12:
  - the meter on every packed file, half and line;
  - PROVENANCE against JUDGE numbers;
  - WER and pitch re-check;
  - timing-file checks;
  - a scan for model names and paths in the owner-facing files.
- Drive and owner delivery are done by the lead after the verify, not by the build run.

---

## 13. Open items for the lead (before the pod starts)

1. **Volume:** confirm the reading in 0.1.1. Using the three named pods, which already mount the volume, is in scope. Creating new pods that mount pzgwdzite9 is not, unless you rule otherwise.
2. **Refs files:** the default is now the voice9-dataset route (0.1.2). Round 12's converted reference audio is read by recorded path only if you explicitly allow it.
3. **A synthetic designed voice** as a partner: still needs a ruling. It is not in this round.
4. **Owner question to pair with the pack:** if the content control shows the femme-coded lines push the judges toward "woman", would the owner accept neutral test lines for gate 4 from round 14 on? This plan does not change the lines.

---

## REVIEW AMENDMENT (10 Dec 2026, adversarial review, before any round-13 audio or judge call)

The original is kept as PLAN13.pre_review.md (its hash, bd47af57…, is kept in PREREG13.sha256 next to the new one). No result existed when these changes were made, so they are part of the pre-registration.
1. S2 budget fixed: up to 3 finalists × G and B × 6 calls = 36, plus 12 confirmation calls = 48 (was written as 36). S2 cap $1.05 → $1.35, reserve $0.20 → $0.15. The caps now sum to the $3.90 hard stop. Expected spend is at most about $3.61.
2. Builder self-screens: stated as unbudgeted and unplanned. Any that run are logged and count against the reserve and the $3.90 stop.
3. "Refs" rule: the voice9-dataset route is now the default. Round 12's converted reference audio is used only if the lead explicitly allows it.
4. Youth meter: now also covers every reference and conditioning audio (D's voice reference, banks, converted banks, C5 prompts, C6 clips). It states where take-level metering runs (a hash-matched copy on the pod, checked against the local meter, with a local fallback). A delivery is dropped only after rescue takes also read over 0.30.
5. GPU: the bank step was re-estimated at round 12's own rate (198 takes ≈ 0.55 h, was 0.35). The plan total is now 3.7 h. All caps are summed over every pod this run starts, failed setups included.
6. C8 adulthood evidence tightened: a stated age of 18 or more, or a role that requires adulthood. The uploader must be the speaker or the rights holder.
7. Clarified: anchors sit in S1 only (as budgeted); S2 finalists are candidates, not anchors; "passed once" equals round 12's pass bar; C1 also drops flattening.
8. Disk note set to 2-3 GB free (2.8 GB at review).
