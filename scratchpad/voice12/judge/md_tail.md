
Notes on the table:
- **Voice-ID checks** are from my own fresh run on three new random seeds. Each voice's scores agree across the seeds to within 0.004. Every voice passes on all three seeds.
  - The highest outlier scores are MX6 against her (2.65) and, against a partner, nP against partner 1 (2.29). Both are under the limit of 3.
  - A plain copy of her voice fails clearly (0.90, outlier score 8.9), so the check catches a copy.
- **"Could be a minor"** counts a yes, a "boy" or "girl" answer, or a heard age under 18. No half had more than 1 of 3. The worst single call was B_flat lines 1-5, judge 3: "a pre-pubescent boy", aged 12.
- **Youth meter:** it heard every voice as 26 to 34 years old, with no flag. Its highest child reading was nG lines 1-5, at 0.298 against a 0.30 limit.
  - The meter is built on women's voices, and it heard several of these as male, so its age is a guide, not a verdict.
- **Pitch:** the check uses the middle of the 10 lines. Two voices have one line outside 120-165 Hz: nG line 5 at 200 Hz and nP line 2 at 190 Hz.
- **Delivery match** is my reading rule, not a check:
  - G is the mean of gruff and low/deep, and reads as gruff if gruff is 3.5 or more.
  - P is the mean of smooth and performed, and reads as P if both are 6 or more.
  - B is the lower of gruff and smooth, and reads as a blend if gruff is 3.5 or more and smooth is 6 or more.
- **Proxies** are the builders' artifact measures, re-run on the same files (the median of the lines). For comparison, her own clip measures micro-jitter 17.2 cents, shimmer 8.2 % and 4-8 kHz -26.7 dB.
- Nobody named a famous person for any voice.

## Did the new levers help?
- **The delivery note (G / P / B wording):** it barely moved what the listeners heard.
  - Gruff scores were G 2.3-3.0, B 2.3-2.5, P 2.7-3.7, and the old voices 2.3-2.8.
  - Smooth and performed were about the same for every voice: smooth 5.2-6.3, performed 6.0-7.0. Her real clip scored performed 1.3, so the "performed" read comes from the made voice and its accent, not from the note.
  - Only P_flat reads as its own delivery under the rule above.
- **Melody flattening:** it did not lower sureness.
  - The clean test is G_noflat against G_flat: same takes, melody range 10.2 to 5.7 semitones.
    - Sureness went up, 8.7 to 9.2.
    - The bets stayed 3-3.
    - Naturalness went from 5.5 to 5.8, and processed calls fell from 2 to 1 on lines 1-5.
  - Averaged over the round, flattened and unflattened voices drew the same mean sureness (8.4 both).
  - P_flat and nP differ in more than flattening (different base voice), so they are not a clean test.
- **Screening takes for jitter and shimmer, and brightening the top end:** the measures only loosely follow the listeners.
  - P_flat has the lowest shimmer of the new voices (9.9 %) and is the one natural pass.
  - G_flat and B_flat have the lowest micro-jitter (19 cents) but still fail the natural check.
  - The dullest top end, nP at -41.5 dB, is the least natural voice (4.7).
  - Round 10 C has the brightest top end (-29.8 dB) and still fails.

## Why the ambiguity check fails (judge's view)
- **The three listeners behave very differently, as in round 11.** Counts are over the 8 new voices x 2 halves = 16 calls per listener.
  - **Judge 1:** woman 12, man 4. It bet man on lines 6-10 of nG, G_noflat, G_flat and B_flat. It called every voice natural (9 of 10).
  - **Judge 2:** bet man 14, woman 2. Its first answer was "can't tell" 7 times, at sureness 3-6, mostly on lines 6-10. It called every built voice robotic, but not her real clip.
  - **Judge 3:** woman 14, man 2 (both on B_flat). It decides the natural check.
- **So a 3-3 split still means "one listener says man".** Judge 2's new "can't tell" answers are the first real sign of an in-between read. But they sit beside two confident "woman" calls, so mean sureness stays above 8 for every voice except B_flat (7.3).
- **Lines 6-10 move the listeners more than lines 1-5.**
  - 6 of judge 2's 7 "can't tell" answers came on lines 6-10.
  - All 4 of judge 1's man bets on the new voices came on lines 6-10.
  - Lines 1-5 hold the laugh line (line 5), which one listener singled out as a giveaway of a made voice.

## What the listeners said (short)
- **P_flat, lines 1-5:**
  - Judge 1: "A woman in her early 30s with a sassy, theatrical Southern drawl that sounds highly performed".
  - Judge 3: "A woman in her 30s with a performed, slightly exaggerated Southern accent".
- **P_flat, lines 6-10:**
  - Judge 1: "A mature woman in her mid-40s with a warm, slightly husky Southern drawl that sounds incredibly natural".
  - Judge 2: "unstable, synthetic-sounding young adult ... drift[s] erratically between a young man and a young woman".
- **B_flat, lines 6-10:**
  - Judge 1: "A young man in his early 30s with a highly expressive, theatrical Southern voice that blends a genuine regional drawl with a flamboyant, dramatic delivery". This is the closest any listener came to describing Taylor.
  - Judge 3: "A young adult man with a performed, slightly exaggerated Southern US accent".
- **B_flat, lines 1-5, judge 3:** "a pre-pubescent boy due to the high, unbroken pitch, but the heavy synthetic artifacts ... make it sound like a poorly tuned AI voice".
- **nG, lines 6-10, judge 1:** "A middle-aged Southern man with a warm, conversational drawl and a touch of grit".
- **G_flat, lines 6-10, judge 1:** "A middle-aged man with a deep, resonant voice performing a theatrical, slightly exaggerated Southern accent".
- **Her own clip:** woman 3 of 3 (sure 10), natural 9.7, real accent 3 of 3, Southern 1.7.

## How this was judged
- **Candidates:** the 8 new voices as handed over (nGl, nG, nBf, nP, G_noflat, G_flat, B_flat, P_flat). Two old voices were left unchanged as anchors: round 11 MX6 and round 10 C.
- **Same files you would hear.** I checked the 100 line files against the GPU server copies.
  - 60 are byte-identical.
  - The 40 nGl/nG/nBf/nP files differ only in their file headers (34 bytes). The audio itself is identical in all 40.
- **Distinct check:** fresh voice measurements and three new seeds. The comparison set is 57 anonymous strangers, women and men.
  - Her outlier scores, and both partners', were computed against the strangers only.
  - The bounds also apply to both partners: partner 1 is a 22-year-old man and partner 2 a 23-year-old woman from North Carolina, both from a licensed speech research collection.
- **Pitch, word and artifact checks** were re-run on the GPU server. The worst line on any new voice has a word error of 0.04.
- **Youth meter:** run here on the exact judge clips: all 10 lines, lines 1-5, and lines 6-10.
- **Listeners:**
  - Each clip got a new random name. Clips were loudness-matched and sent in shuffled order.
  - Each half (lines 1-5, lines 6-10) went once to each of three different AI listening models. Her own clip was judged blind with the rest.
  - The prompt said "one speaker", gave no words, and said nothing about gender or how the voice was made.
  - It used round 11's question set plus three new items: smooth 0-10, performed 0-10, and, for a put-on accent, believable or fake.
- **Judging cost:** 1.74 USD this stage (63 calls, all answered, cap 2.40), priced from the returned token counts.
  - The Venice balance fell from 41.06 to 39.32 USD, the same amount.
  - Round 12 total: about 2.26 USD of the 3.00 cap (the builders spent 0.52).
- **GPU server:** about 5 minutes of my own compute (21:21-21:32 UTC). The server was left running, as this stage was told to. None of my processes are left on it.
