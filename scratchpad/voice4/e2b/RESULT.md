# E2b result: FAIL. The rewritten vowels do not carry over onto b22's timbre.

Stop rule (DECISION.md section 5, E2b): pass needs accent >= 6, personality >= 5 and age >= 5 from judge3 stage B with REPS=2.

| Measure | Pass bar | Result |
|---|---|---|
| accent | >= 6 | **2.00** |
| personality | >= 5 | **2.50** |
| age | >= 5 | 5.00 |

judge3 printed NO WINNER. Following DECISION:
- do not build the dataset;
- do not spend more on hybrid-prompt variants;
- E1 is next and is already running on the pod under another worker;
- E3 needs the user's OK.

## What was judged

One audition went to judge3 stage B with REPS=2, so 6 calls. Its blind id was `c1`.
- **Audition:** H_l1, the 7 audition lines in standard spelling.
- **Prompt:** a Qwen3-TTS-12Hz-1.7B-Base hybrid. `ref_code` and `ref_text` came from E2a's rewritten Kokoro line `rwA_l1.wav`. `ref_spk_embedding` came from b22's L0 draw. `icl_mode=True`.
- **Why this one:** it is the only variant that stayed b22's voice (see the identity check below).

Scores:
- **Averages over 6 answers:** overall 2.17, expressiveness 2.17, accent 2.00, personality 2.50, intelligence 2.83, naturalness 3.67, age 5.00, consistency 7.17.
- **Total:** 0.80. Penalties: flat −0.74 (BLANDNESS 40), tags −1.0 (general-american, narrator-or-assistant), pitch 0.
- **Meter pitch:** reference line 197 Hz, inside the band. The judges heard mid (4) and mid-high (2).
- **Accent heard:** "General American" from all 6 answers. Three of them added "faint, artificial Southern tint", "forced phonetic spelling" and "slight Southern affectations".
- **Tags:** bland-flat 6/6, general-american 6/6, narrator-or-assistant 6/6, artifacts 2/6.
- **Per-judge accent:** flash 2 and 2, neon 3 and 3, pro 1 and 1.
- **A typical worst problem (flash):** "pronouncing 'I', 'my', 'fries', and 'eyes' with crisp General American diphthongs instead of the flat, rich Southern monophthong".

So the /aɪ/ to [aː] vowels that all three judges heard in E2a's Kokoro clip did not survive the trip. For comparison, b22's own stage-B audition (Base ICL from b22's L0, REPS=1 in the bake-off) had accent 2.67, so this is no better.

## Why it fails: the Base ICL prompt cannot carry the accent without also carrying the voice

Each of 4 prompts spoke the 7 lines with 4 seeds (8100–8103), one batch of 7 per seed, so 28 takes per prompt. WavLM-SV compared each take with b22's L0 and with the Kokoro donor clip.

| Prompt | Kokoro reference length | Mean similarity to b22 (selected lines) | Mean similarity to Kokoro | Takes closer to b22 than to Kokoro | WER ok | F0 in 160–230 Hz |
|---|---|---|---|---|---|---|
| **H_full** (the literal DECISION recipe: the whole rwA clip, 3 lines, 22.05 s, 276 code frames) | 22.05 s | 0.913 | **0.979** | **0/28** | 27/28 | 28/28 |
| H_l0 (rwA_l0) | 10.75 s | 0.939 | 0.956 | 7/28 | 24/28 | 28/28 |
| **H_l1** (rwA_l1, the densest line) | 5.97 s | **0.971** | 0.925 | 20/28 | 28/28 | 25/28 |
| C_b22 (control: plain Base ICL from b22's L0) | – | 0.987 | 0.873 | 28/28 | 24/28 | 28/28 |

- **With the full Kokoro clip as ICL context, the output is the Kokoro voice.** All 28 takes sit at 0.96–0.99 similarity to the donor and only 0.85–0.94 to b22. b22's speaker embedding barely steers it. It fails the identity check, so it was not judged: judging it would judge Kokoro's stock voice, not her timbre.
- **With a short reference, b22's timbre comes back, but the accent does not come with it.**
  - Qwen copies the reference's speaker and recording, then says new words with its own General American pronunciations.
  - The monophthong in the reference's "I/mind/ride/five/my" is not generalised to "fries", "eyes" or "I" in new text.
  - Whisper is a rough check on this: it heard H_l1 at WER 0–0.05 on every line, with "pedaling", "looking" and "annoying" spelled out in full.
- **There is no setting in between.** Similarity to b22 and similarity to Kokoro trade off smoothly as the reference gets longer, and the judges heard no accent at the end that keeps her voice. This route cannot give her vowels in her voice.

## Identity check (WavLM-SV `microsoft/wavlm-base-plus-sv`, cosine on 16 kHz audio)

**Same-speaker threshold used: 0.930.** It follows moodvoice.build_refs's rule:
- Take b22's own Base clones: 28 C_b22 takes plus `aud/A_qa_docs_std_k11_l1..l6`, 34 clips in all.
- Their similarity to b22's L0 ranges 0.973 / 0.984 / 0.993 (min / median / max).
- The 5th percentile is 0.974. Subtract 0.02 to get 0.954, then clip to 0.85–0.93, which gives 0.930.
- The model card's usual same-speaker threshold is about 0.86.

**H_l1's 7 selected lines:**
- **Similarity to b22:** 0.962–0.982 (mean 0.971). All 7 pass 0.93, and also pass the unclipped 0.954.
- **Closer to b22 than to the Kokoro donor:** 7 of 7 (Kokoro mean 0.925).
- **So it is still the b22 voice.**
- Lines 0 and 6 (0.964 and 0.962) sit just below the lowest of b22's own clones (0.973).
- Its similarity to Kokoro (0.925) is above the control's (0.873), so a little of Kokoro's timbre has blended in.

**Caveat: WavLM-SV separates Qwen-designed women poorly.**
- 17 of the 29 other auditions' L0 draws (different designed voices) score at least 0.93 against b22. The highest is 0.980.
- 5 of the 29 reach 0.973 or more, which is inside b22's own clone range.
- So passing the absolute bar is weak evidence on its own. The relative test (closer to b22 than to Kokoro) is the more informative one here.
- Reference values:
  - Kokoro af_heart against b22: 0.85–0.88.
  - Median F0: b22 L0 207.9 Hz, Kokoro rwA 192.6 Hz.

## Method (pod `/workspace/taylor/accent/e2b/`)

1. **Uploaded** E2a's `aud_diag/rwA.wav` and `rwA_l0/l1/l2.wav` (24 kHz), with `rwA_ref.json` (exact text and phonemes), to `e2b/ref/`. The md5 sums match the local files.
2. **`e2b_gen.py`** (qwen-env through qpy.sh, 361 s):
   - b22's L0 is `mine/qwen/qa_docs_std_k11.wav`, the same bytes as `aud/A_qa_docs_std_k11_l0.wav`, with the standard L0 text.
   - Hybrid item: `VoiceClonePromptItem(ref_code=<Kokoro clip codes>, ref_spk_embedding=<b22 L0 embedding>, x_vector_only_mode=False, icl_mode=True, ref_text=<Kokoro clip's exact text>)`, as built in dataset.py and moodvoice.py.
   - Settings: default sampling and `max_new_tokens = 13*(0.95*max words+4)`. Takes trimmed at −40 dB.
   - Every take is checked with Whisper large-v3 (WER through wern.py) and WavLM-SV.
3. **`e2b_sel.py`** (acc-env; Praat via blandness.py, the same measure as msel.py):
   - Median F0 is measured per take.
   - A take must pass all of: WER ≤ wer_limit; median F0 160–230 Hz; similarity to b22 ≥ the bar; closer to b22 than to Kokoro.
   - Of the passing takes, keep the lowest WER, with the highest similarity to b22 as the tie-break.
   - If no take passes, fallbacks are flagged. H_l1 needed none.
   - Writes `e2b/aud/<prompt>.wav` and `_l0.._l6.wav` with 0.45 s gaps, plus `lines.json` beside them.
4. **Judging:** judge3 stage B, REPS=2, run locally on the downloaded H_l1 audition. The 7 lines and their moods came from lines.json.
   - The judges were told nothing about the method.
   - judge3 does not ask about famous people, and no judge named anyone.
   - The accent-only judge was not used: only one prompt passed the identity check, so there was nothing to pre-screen.

Chosen H_l1 takes, by line: `s8101_l0`, `s8101_l1`, `s8103_l2`, `s8101_l3`, `s8100_l4`, `s8101_l5`, `s8102_l6`. Their F0 runs from 177 to 225 Hz.

## Cost

- **Venice:** $41.3397 before, $41.1886 after. That is $0.151 for 6 judge calls, with no 402 and no errors.
- **Pod:** my jobs ran about 8 min (00:16–00:24 pod time), about $0.36 at $2.69/h. The pod is shared with the E1 worker, which had the GPU at 89 % when I finished.
- No e2b processes are left running.
- I did not touch `/workspace/taylor/accent/e1`, the higgs or dia2 environments, or any other pod.
- Nothing was committed, and nothing was written to git-tracked files.

## Licences

| Component | Licence and use |
|---|---|
| Qwen3-TTS-12Hz-1.7B-Base | Apache-2.0; its outputs are ours |
| Kokoro-82M and kokoro-js (E2a's reference clip, stock voice af_heart) | Apache-2.0 |
| espeak-ng | GPL-3.0-or-later; phoneme strings only, in E2a |
| faster-whisper and Whisper large-v3 weights | MIT; check only |
| WavLM-SV `microsoft/wavlm-base-plus-sv` | The HF card states no licence. WavLM's code (microsoft/unilm) is MIT. Check only, not shipped |
| praat-parselmouth | GPL-3.0; measurement only |

No real person's voice was used as a reference or input:
- The timbre is b22, a voice we designed from a text description.
- The accent donor is Kokoro's stock synthetic voice, as DECISION planned.

## Files

Local, under `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice4/e2b/`:
- **Audition and controls:** `aud/H_l1.wav` and `aud/H_l1_l0..l6.wav` (the judged audition, 24 kHz), `aud/lines.json`, and `aud/C_b22.wav`, `aud/H_full.wav`, `aud/H_l0.wav` (the other prompts' selected sets, joined).
- **Judging:** `judge/judged.json` (6 answers plus the total), `judge/key.json`, `judge/unblind.json`.
- **Pod outputs:** `pod_out/takes.json` (all 112 takes: WER, heard text, similarities), `pod_out/select.json` (bar, calibration, picks), `pod_out/f0.json`, `pod_out/e2b_gen.log`, `pod_out/e2b_sel.log`.
- **Scripts:** `pod/e2b_gen.py`, `pod/e2b_sel.py`, `tools/balance.py`.

On the pod: `/workspace/taylor/accent/e2b/` holds `ref/`, `takes/` (112 wavs), `aud/` and the json files (73 MB).
