# E2a: can the vowels alone make the judges hear Texas? (5 Dec 2026)

## Verdict: PASS, but only just

The stop rule passes on every count, with no margin on the accent bar:

| Rule (DECISION.md §5, E2a) | Needed | Measured (rewritten clip rwA) | Result |
|---|---|---|---|
| Accent average | ≥ 5 | **5.00** (judge scores 8, 3, 4) | pass, exactly on the bar |
| Beats the standard clip by | ≥ 2 | **+3.67** (standard 1.33: 2, 1, 1) | pass |
| Judges who tag it cartoon | fewer than 2 | **1** of 3 (gemini-3-1-pro-preview) | pass |

So E2b may go ahead under DECISION's rule. Its bar is higher: accent ≥ 6 at REPS 2, with personality and age ≥ 5.

Caveats:
- REPS was 1.
- The three judges spread 8, 3 and 4 on the same clip.
- Two of the three named the accent as put on: neon said "General American with put-on Southern features" and pro said "Fake Southern/Texan caricature" (pro also ticked cartoon).

What is solid:
- All three judges heard "Ah for I" and the pin/pen merger in the rewritten clip.
- No judge heard either feature in the standard clip, which all three called General American.

So the vowel rewrite gets through to the listener. What still sounds wrong is everything around it: General American base vowels and flat Kokoro cadence.

## Scores (accent-only judge, blind, REPS 1, 16 kHz mono)

Judge clip: three lines joined with 0.45 s gaps. The same text was used for all clips and the judges were told the exact words:
- audition L0: "Heya. Yeah, that's yours right there. …"
- SHORTLIST diagnostic L1: "Well, I don't mind ridin' five miles in this heat, but my tire's been flat twice since Wednesday."
- SHORTLIST diagnostic L2: "I told him to meet me at ten by the side door, but he was late again."

| Clip (blind id) | flash | neon | pro | Average | Cartoon | Breathy | Girlish | Famous person | Pitch heard | Age |
|---|---|---|---|---|---|---|---|---|---|---|
| std (x1): the phone's phonemes, no rewrite | 2 | 1 | 1 | **1.33** | 0 | 0 | 0 | none ×3 | mid ×3 | 28, 30, 30 |
| **rwA (x2): rewrite, no /æ/ breaking** | 8 | 3 | 4 | **5.00** | 1 | 0 | 0 | none ×3 | mid ×3 | 30, 30, 35 |
| rwB (x3): rewrite + /æ/ breaking | 3 | 2 | 8 | **4.33** | **2** (flash, neon) | 1 | 0 | none ×3 | mid-high, mid, mid | 30, 30, 28 |

Accent heard and features heard:
- **std:** "General American" ×3. Only "-in' for -ing", which is already in the text and in both clips.
- **rwA:**
  - flash: "Texas Southern", heard all four features.
  - neon: "General American with put-on Southern features".
  - pro: "Fake Southern/Texan caricature".
  - All three heard Ah for I, -in' and pin/pen.
- **rwB:** "put-on Southern drawl", "General American with put-on Southern features", "Southern US / Texan". All three heard all four features. Flash and neon both singled out the breaking as cartoonish ("nayapkins", "bay-ug", "flay-at").

rwB fails the cartoon rule (2 tags), so **rwA is the best variant**.

I ran rwB because rwA had reached the passing line, which counts as "within 1 point of passing".

Judge noise: flash gave rwA 8 and rwB 3, while pro gave rwA 4 and rwB 8. Single-rep scores swing by 5 points on near-identical clips, so treat 5.00 as "at the bar", not "above it".

Not run (needs your OK): a REPS=2 repeat of rwA (3 more calls, about $0.07), which would show whether 5.0 holds.

## What was done

1. **Phonemes: the phone's own path, used as is (the JS path, not a substitute).**
   - Pipeline: `normText` (voice_pod/phone_norm.mjs) → kokoro-js's internal `phonemize()` (espeak-ng en-us wasm plus kokoro-js post-processing, exactly as in live/vendor/kokoro/kokoro.web.js) → `dropG` (phone_norm.mjs).
   - `kokoro_phon.web.mjs` is a copy of the vendored bundle that differs only in its export line, which also exports the internal `df` (phonemize). It was checked with `cmp`.
   - Script: `phon.mjs`.
2. **The fixed rewrite (`rewrite_render.py`)**, applied to those phonemes:
   - R1: /aɪ/ → [aː] at the end of a word and before voiced sounds; [aɪ] is kept before voiceless sounds.
   - R2: unstressed word-final ɪŋ → ɪn.
   - R3: ɛ → ɪ before n or m.
   - R4 (rwB only): primary-stressed æ in a closed syllable → [æɪə].
   - No rule touches any r.
   - R2 changed nothing: the phone's `dropG` had already turned every unstressed -ing into -ɪn in the standard too. So std and rwA differ only by R1 and R3.
   - Every symbol is in Kokoro's vocabulary (none dropped).
3. **Render:**
   - Model: Kokoro-82M, the repo's ONNX `model_quantized.onnx`, on the local CPU (onnxruntime 1.32 in `venv/`).
   - Stock voice **af_heart**, speed 1.0, and the same style-row rule as kokoro-js `generate_from_ids`.
   - Output is 24 kHz mono. Every line is rendered separately, then joined with 0.45 s gaps.
   - Rendered: the 7 audition lines (`aud/`) and the 3-line judge set (`aud_diag/`).
4. **Listen-check proxy** (faster-whisper small, CPU int8):
   - Every clip decodes and has the right words.
   - Mean WER on the judge set: std 0.038, rwA 0.057, rwB 0.172. rwB garbles words: "Nyupkins", "bayag", "fab miles", "flying it", "Bayard bike", "gaya stations".
   - Mean WER on the 7 lines: std 0.112, rwA 0.135, rwB 0.173. Much of that is "Ya" heard as "you".

## Before and after phonemes (judge set; the 7-line set is in `rewrite_render.log` and `aud/rewrite_log.json`)

```
L0 std: hˈeɪə. jˈɛə, ðæts jˈoːɹz ɹˈaɪt ðˈɛɹ. nˈæpkɪnz ɪz ɔːlɹˌɛdi ɪnðə bˈæɡ. tˈʊk mˌiː tˈɛn mˈɪnɪts ˌɪntʊ ɐ hˈɛdwɪnd, fˈɛlt lˈaɪk aɪ wʌz pˈɛdəlɪn θɹuː ɡɹˈeɪvi. jɐ hæv ɐ ɡˈʊd wˌʌn, nˈaʊ.
   rwA: … tˈɪn mˈɪnɪts … fˈɛlt lˈaɪk aː wʌz pˈɛdəlɪn …                      (R1: aɪ; R3: tˈɛn)
   rwB: rwA + nˈæɪəpkɪnz, bˈæɪəɡ
L1 std: wˈɛl, aɪ dˈoʊnt mˈaɪnd ɹˈaɪdɪn fˈaɪv mˈaɪlz ɪn ðɪs hˈiːt, bˌʌt maɪ tˈaɪɚz bˌɪn flˈæt twˈaɪs sˈɪns wˈɛnzdeɪ.
   rwA: wˈɛl, aː dˈoʊnt mˈaːnd ɹˈaːdɪn fˈaːv mˈaːlz ɪn ðɪs hˈiːt, bˌʌt maː tˈaːɚz bˌɪn flˈæt twˈaɪs sˈɪns wˈɪnzdeɪ.
   rwB: rwA + flˈæɪət
L2 std: aɪ tˈoʊld hˌɪm tə mˈiːt mˌiː æt tˈɛn baɪ ðə sˈaɪd dˈoːɹ, bˌʌt hiː wʌz lˈeɪt ɐɡˈɛn.
   rwA: aː tˈoʊld hˌɪm tə mˈiːt mˌiː æt tˈɪn baː ðə sˈaːd dˈoːɹ, bˌʌt hiː wʌz lˈeɪt ɐɡˈɪn.
```

Totals on the judge set:
- R1 changed 11 words.
- [aɪ] was kept before voiceless sounds in 3 words: right, like, twice.
- R3 changed 4 words.
- R4 changed 3 words.

## Things to know for E2b and the dataset

- **For E2b, use rwA:**
  - `aud_diag/rwA.wav`: the judged clip, 22.05 s, 24 kHz.
  - Its per-line files: `aud_diag/rwA_l0.wav` … `rwA_l2.wav`.
  - The densest single line: `aud_diag/rwA_l1.wav`, 5.98 s.
  - `rwA_ref.json` holds the exact text and phonemes of each.
- **Whisper mishears the monophthong:**
  - In the 7-line rwA it heard "My eyes" as **"My ass"**, "side" as "sad" and "fries" as "fras".
  - A WER gate will push against the accent here, as DECISION §6.4c warns. Beyond that, "My eyes" may really be heard that way, so check the dataset lines on that word.
- **What the judges still hear as wrong** is the General American base vowels and Kokoro's flat cadence. E2b keeps only the speech codes of this clip, so it may keep the vowels and lose that cadence, or keep both.
- **Phone side note (not touched here):**
  - The phone's espeak path gives r-less NURSE vowels: "third" θˈɜːd, "heard" hˈɜːd, "sir" sˈɜː.
  - Kokoro may say these without r. That is the same in all clips here.
  - It is worth checking for her live Kokoro voice, because Taylor is fully rhotic.

## Cost and licences

- **Venice USD balance:** $41.5457 before, $41.3397 after.
  - 9 judge calls in total cost **$0.206**: 6 for std vs rwA and 3 for rwB.
  - There was no HTTP 402.
- **Pod:** not used.
- **Licences:**
  - Kokoro-82M weights: Apache-2.0.
  - kokoro-js: Apache-2.0 (vendor/kokoro/LICENSE.kokoro-js).
  - espeak-ng, the phonemizer inside the bundle: GPL-3.0-or-later. Only its phoneme strings are used here.
  - onnxruntime: MIT.
  - faster-whisper and the Whisper small weights: MIT, used only as a check.
- **Voice source:** af_heart is a stock synthetic Kokoro voice of unstated origin. It only carries the phonemes here. No real person's recording was used anywhere.
- **Famous-person check:** no judge named a famous person (none ×9).

## Files (all in this folder)

- **Scripts:** `phon.mjs`, `kokoro_phon.web.mjs`, `rewrite_render.py`, `asr_check.py`, `tools/accent_judge.py`, `tools/balance.py`.
- **Phonemes and logs:** `phonemes_std.json`, `phonemes_diag.json`, `rewrite_render.log`, `rewrite_render_diag.log`, `aud/rewrite_log.json`, `aud_diag/rewrite_log.json`.
- **Audio (24 kHz):**
  - `aud/{std,rwA,rwB}.wav` and `_l0…l6`: the 7 audition lines.
  - `aud_diag/{std,rwA,rwB}.wav` and `_l0…l2`: the judged set.
- **Checks:** `asr_7.json` and `asr_diag.json` (Whisper).
- **Judging:**
  - `judge/key1.json` with `judged1.json` and `unblind1.json`: std vs rwA.
  - `judge/key2.json` with `judged2.json` and `unblind2.json`: rwB.
- **Handoff:** `rwA_ref.json`, for E2b.
