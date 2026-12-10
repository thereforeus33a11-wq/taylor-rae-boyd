# Voice round 9: blind judging result

## Bottom line
- **One voice passes every hard check: light_d85_U.** It is the only one I recommend for your listen.
- It is heard as a grown woman of about 27 (most answers 23-27). No judge took it for a minor. It is clearly apart from the source speaker on both voice-ID checks.
- **The weak spot is the accent.** All three judges called its Southern accent put-on. They rated it 4.0 of 10 for Southern strength.
- Her own speech scored **1.8 of 10**, and every judge called it real. On these clips, they mostly heard her as General American with a mild Southern touch.
- So the built voice sounds *more* Southern than her own clips, but less real. Your ear on this matters more than theirs.
- Naturalness and liveliness are middling: 4.3 and 4.7 of 10. Both are above the round-7 "old lady" voice (3.3 and 4.3).

**Listen to:** `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice9/build_light/light_d85_U/montage_all10.wav` (all 10 lines, 83 s)

## The checks, side by side

| Check | light_d85_U | light_d87_C |
|---|---|---|
| 1. Distinct from her: voice-ID check 1 (must be under 0.512) | 0.3853 | 0.384 |
| 1. Distinct from her: voice-ID check 2 (must be under 0.960) | 0.6624 | 0.6916 |
| 1. Her outlier score (must be 3 or less) | 2.8 | 2.82 |
| 2. Youth meter (6.5 or more = young) | 7.87, age 27.38, no minor flag | 7.88, age 26.43, no minor flag |
| 2. Judges: "could be under 18" (lines 1-5 / 6-10) | 0 of 3 / 0 of 3 | 1 of 3 / 0 of 3 |
| 3. Judges: matronly (lines 1-5 / 6-10) | 0 / 1 of 3 | 0 / **2** of 3 |
| 3. Judges: rasp (lines 1-5 / 6-10) | 1 / 0 of 3 | 0 / 1 of 3 |
| Heard age (6 answers) | 26, 27, 23, 26, 23, 40 (mean 27.5) | 19, 26, 26, 27, 40, 40 (mean 29.7) |
| 5. Words read right (worst line, must be 0.15 or less) | 0.13 | 0.105 |
| **Result** | **passes** | **fails check 3** |

light_d87_C swings both ways. One judge heard a 19-year-old on lines 1-5. Two heard a matronly 40-year-old on lines 6-10. So it is out.

## Accent and delivery (blind, 3 judges each)

| Clip | Southern (0-10) | Real or put-on | Heard age |
|---|---|---|---|
| Her own speech, lineup clip | 0.7 | real 3 of 3 | 30.7 |
| Her own speech, second clip | 3.0 | real 3 of 3 | 28.7 |
| light_d85_U | 4.0 | put-on 3 of 3 | 27.5 |
| light_d87_C | 5.7 | put-on 3 of 3 | 29.7 |
| Round-7 voice A ("old lady" control) | 5.7 | put-on 3 of 3 | 51.7 |

- The judges did not agree on how Southern any built voice is. light_d85_U got 7, 5 and 0. One judge said the script is full of Southern words, but the vowels stay General American.
- The control works: all three judges heard round-7 voice A as 50 or older, and all three called it matronly.
- Mood read right, line by line: light_d85_U 50 % of answers (most judges right on 5 of 10 lines). light_d87_C 63 %. Round-7 control 47 %.
- Famous-person check: one answer out of 12 said light_d85_U sounds like a known audiobook narrator. No other judge named anyone.

## The other builds
- light_f112_C: the youth meter flagged a possible minor, so it was not sent to the judges.
- post_d85p10: test build only. It was too close to her, and the meter called it borderline.
- blend_A30 and blend_A35g: both failed my re-run of the distinctness check. A30 is too close to the blend partner (0.604 against 0.512). A35g is too close to her (0.980 against 0.960).

## How this was judged
- I re-ran the distinctness check myself, on the exact files you would hear. I used fresh measurements and new random draws. The numbers matched the builders' to within 0.002.
- A plain copy of her voice fails that check clearly, so the check catches a copied voice.
- The youth meter and the word-accuracy check were also re-run.
- Each clip got a random name. Clips were level-matched and sent in shuffled order. The judges were told nothing about where the voices came from.
- Each question was asked three times, once each to three different AI listening models. Each variant's age questions were asked twice: once on lines 1-5 and once on lines 6-10.
- Judging cost: 0.95 USD this stage. The voice round has used 1.50 USD of its 3 USD cap.
- The voice is not trained yet. Nothing goes further until you have listened.
