# Voice round 10: blind judging result

## Bottom line
- **No voice passes every check this round.** I am not recommending any of the six as Taylor yet.
- **The main problem is still "does he sound like a man".** Five of the six were heard as a woman by most judges in at least one half of his lines.
- **blend_cbx40 is the only one most judges heard as a man, in both halves.** That held for 5 of 6 answers, and no judge called him a boy. But 2 of 3 judges said he could pass for a teenager, in both halves (heard ages 19-27). And 2 of 3 heard a robotic, synthetic voice. So he fails the adult check and the not-processed check.
- **blend_vox50f and shift_post7f86 sound adult and natural enough.** Neither was heard as robotic or a minor by most judges. But they split between man and woman: 3 of 6 and 2 of 6 answers said man.
- **shift_p7f86 keeps most of her cadence. It was heard as a woman 6 of 6.**
- **The accent fails for every voice.** All six were called put-on by 3 of 3 judges. That includes round 9's Taylor A, re-judged here. Her own clip was called real 3 of 3, but mostly General American (Southern 1.7 of 10).
- **Check on the judges:** the real 22-year-old man in the blend was heard as a man 3 of 3, aged 22-27. So the judges can recognise a young man. The woman answers are not a bias against male voices.
- **Why the answers split:** judge B heard a man in 10 of 12 halves, but called 10 of 12 robotic. Judges A and C heard a woman in most of them. To pass, a voice needs judge A or C to say man in both halves. Only blend_cbx40 got that.

**Closest misses. None passes, so these are for your ear only, if you want to hear them:**
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/build_blend/blend_cbx40/montage.wav`: most male, but heard as young and synthetic.
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/build_blend/blend_vox50f/montage.wav`: adult; man on lines 1-5, more woman on lines 6-10.
- `/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice10/build_shift/shift_post7f86/montage_all10.wav`: adult; a shift voice, so it keeps her cadence; mostly heard as a woman.

## The checks, side by side

| Check | shift_p7f86 | shift_post7f86 | shift_p8f83 | blend_vox50 | blend_cbx40 | blend_vox50f |
|---|---|---|---|---|---|---|
| 1. Voice-ID check 1 vs her (under 0.512) | 0.318 | 0.305 | 0.226 | 0.308 | 0.316 | 0.270 |
| 1. Voice-ID check 2 vs her (under 0.960) | 0.653 | 0.618 | 0.587 | 0.767 | 0.679 | 0.714 |
| 1. Her outlier score, check 1 (3 or less) | 2.72 | 2.52 | 1.57 | 2.58 | 2.50 | 2.18 |
| 1. Partner, check 1 / outlier (blends only) | not blended | not blended | not blended | 0.269 / 2.10 | 0.323 / 2.58 | 0.305 / 2.60 |
| **1. Distinct** | pass | pass | pass | pass | pass | pass |
| 2. Meter: model age, minor flag (full / 1-5 / 6-10) | 29 / 29 / 29, no flag | 30 / 30 / 32, no flag | 32 / 32 / 35, no flag | 30 / 28 / 32, no flag | 33 / 32 / 36, no flag | 33 / 27 / 33, no flag |
| 2. Judges: "could be a teenager" (1-5 / 6-10) | 0 / 0 of 3 | 0 / 0 of 3 | 1 / 1 of 3 | 3 / 1 of 3 | 2 / 2 of 3 | 1 / 0 of 3 |
| **2. Adult** | pass | pass | pass | **FAIL** | **FAIL** | pass |
| 3. Yes answers (1-5 / 6-10, of 3) | robotic 2/2; processed 1/1 | old 0/1; robotic 1/1; processed 0/1 | robotic 1/1; processed 0/1 | robotic 2/1; processed 2/1 | robotic 2/2; processed 1/1 | old 0/1; rasp 0/1; robotic 1/1 |
| **3. Not old, not processed** | **FAIL** | pass | pass | **FAIL** | **FAIL** | pass |
| 4. Gender read, lines 1-5 | woman 3 | woman 2, man 1 | woman 2, man 1 | woman 2, andro-male 1 | man 3 | man 2, woman 1 |
| 4. Gender read, lines 6-10 | woman 3 | woman 2, man 1 | man 2, woman 1 | woman 2, man 1 | man 2, woman 1 | woman 2, man 1 |
| **4. Reads as a man** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | pass | **FAIL** |
| 5. Southern 0-10 (her own clip: 1.7) | 5.3 | 5.3 | 3.3 | 4.0 | 3.3 | 3.7 |
| 5. Real vs put-on (her own clip: real 3 of 3) | real 0 of 3 | real 0 of 3 | real 0 of 3 | real 0 of 3 | real 0 of 3 | real 0 of 3 |
| **5. Accent real** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** | **FAIL** |
| 6. Worst line word error (0.15 or less) | 0.087 | 0.087 | 0.120 | 0.040 | 0.040 | 0.087 |
| **6. Words right** | pass | pass | pass | pass | pass | pass |
| Heard ages (1-5 / 6-10) | 28, 27, 27 / 38, 40, 28 | 26, 23, 32 / 48, 23, 27 | 23, 32, 28 / 28, 19, 28 | 22, 23, 22 / 32, 22, 24 | 27, 22, 19 / 26, 23, 19 | 28, 22, 23 / 55, 23, 27 |
| Speaking pitch, median of lines (Hz) | 134 | 134 | 127 | 122 | 122 | 118 |
| **All six** | no | no | no | no | no | no |

Notes on the table:
- Voice-ID numbers are from my own fresh re-run. They match the builders' to within 0.002 on every voice.
- blend_vox50f's closest person on check 1 is one anonymous stranger, at outlier score 3.7. That is neither her nor the partner, so it does not fail check 1. A real man's own clips also have a nearest stranger near 2.6.
- The youth meter found no minor flag and heard every voice as 27-36. It was built on women, so its young/old verdict is reported but not used as a pass/fail.
- "could be a teenager" counts a yes, a "boy" answer or an under-18 age bracket.

## Delivery (asked for the three with the most "man" answers)

| Variant | Naturalness 0-10 (3 judges) | Liveliness 0-10 | Mood right | Southern per line |
|---|---|---|---|---|
| blend_cbx40 | 4.33 (3, 7, 3) | 5.33 (5, 8, 3) | 73 % (9 of 10 lines by most judges) | 4.03 |
| blend_vox50f | 5.0 (2, 8, 5) | 4.67 (3, 8, 3) | 70 % (9 of 10 lines by most judges) | 3.37 |
| shift_p8f83 | 4.33 (1, 8, 4) | 4.33 (1, 9, 3) | 33 % (0 of 10 lines by most judges) | 3.63 |

- The judges disagree widely here. One judge gives 7-8 to every voice, and one gives 1-3.
- The moods came through on blend_cbx40 and blend_vox50f: most judges got 9 of 10 lines right. On shift_p8f83, two judges heard a flat reading on every line.

## Anchors (judged blind with the rest)

| Anchor | Heard as | Ages | Southern 0-10 | Real or put-on |
|---|---|---|---|---|
| Her own speech (lineup clip) | woman 3 | 31, 28, 32 | 1.67 | real 3 of 3 |
| Round 9 Taylor A | woman 3 | 28, 52, 55 (2 of 3 said "older") | 5.67 | real 0 of 3 |
| Blend partner (real man, 22) | man 3 | 27, 22, 26 | not asked | not asked |

- Round 9 Taylor A was heard as about 27 in round 9. This time two judges put it in the 50s. The judges are noisy on age, which is one reason every number above has its three answers shown.

## What the judges said (short)
- On blend_cbx40: "a youthful and casual male voice that sounds around 19 years old and could easily pass for a teenager"; "a young adult man in his mid-20s ... overly even cadence ... noticeably synthetic".
- On shift_p7f86: "a warm, expressive female voice with a natural southern drawl".
- On the accent, every built voice: Southern words on top of General American vowels, delivered like a performance.
- Famous-person check: 1 of the 78 answers named a well-known voice actress, for shift_p7f86. No other answer named anyone.

## What this suggests for the next build (judge's view, not a decision)
- The strongest man read came from the blend path (blend_cbx40), where the partner's voice changes the timbre. The shift path keeps her cadence, and these judges mostly hear a woman even at about 127-134 Hz. That matches what the shift builder found.
- On the blend path, the remaining problems are a young, teenage edge and a synthetic sound. They are not about gender. A slightly older-sounding partner, or calmer delivery settings, may move blend_cbx40 past the teen and robotic checks.
- The accent will not pass "real" with these lines and this source. Her own speech is heard as General American. The Southern words in his lines make the judges call it put-on. You said you can adjust it either way, so this needs your ear more than theirs.

## How this was judged
- I re-ran the distinctness check on the pod, on the exact files you would hear. All 60 line files were byte-identical on the pod and here. I used fresh voice measurements and three new random seeds.
- The comparison set has 57 anonymous strangers, 30 of whom sound male. Her and the partner's outlier scores were computed against the strangers only. A plain copy of her voice fails clearly (0.899, outlier 9.0), so the check catches a copy.
- The word check was re-run on the pod. Every line of every voice is at 0.12 or less.
- Each clip got a random name. Clips were level-matched and sent in shuffled order. Every question called the speaker "one speaker", never "he" or "she". The judges were told nothing about how the voices were made, or the moods intended.
- Each question was asked 3 times, once to each of three different AI listening models. The gender and age questions were asked separately on lines 1-5 and lines 6-10.
- **Budget limits.** I asked the accent questions once per voice, on all 10 lines, not per half. The delivery questions went only to the three most male-sounding voices, to stay under the 2 USD cap.
- **Judging cost:** 1.71 USD this stage, measured from the account balance. The token-priced figure is 1.68 USD. The voice round has now used about 2.35 USD of its 3 USD cap. Your Venice balance is 49.23 USD.
- The GPU server was left running, as this stage was told to. It needs to be stopped at the end of the round.
