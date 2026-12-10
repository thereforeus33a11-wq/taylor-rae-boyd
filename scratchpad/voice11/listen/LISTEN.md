# Taylor's voice, round 11: what to listen to

**You asked for:** an androgynous voice, or a lower, gruff voice that could be a Southern woman but you can't tell.

> **No voice passed every check this round, so none of these is Taylor yet.** The three closest tries are here so you can hear where things stand. Each file name says "did not pass", and each one is explained below. Nothing has been trained.

The source speaker is a real person. Every voice here was changed and then checked to be clearly different from her (the "distinct" check below). That includes C, which is built from her voice alone.

In short:
- **The listeners were sure, but they did not agree with each other.** One listener heard a man in every voice. The other two heard a woman almost every time. On average they were 8.5 to 9.5 sure, out of 10. So the voices do not yet sound "in between". To most ears they sound like a woman, and to one ear like a man.
- **The pitch is now low enough** (131 to 136 Hz for these three, a range low women and men share). But the listeners rated them only somewhat low and not very gruff.
- **A is the most natural voice of the round.** B was called synthetic by 2 of 3 listeners in both halves, and C by 2 of 3 on lines 1-5.

## The files

| File | What it is | Length |
|---|---|---|
| `Starting_point_Voice02.mp3` | Her own speech: Voice 02 from the lineup, exactly as you heard it. | 0:25 |
| `Taylor_v11_A_did_not_pass.mp3` | **A, the closest overall.** The most natural voice of the round, and the only one that passed every check except "can't tell". Bets split 3 man, 3 woman, but every listener was sure. Not gruff. | 1:19 |
| `Taylor_v11_B_did_not_pass.mp3` | **B, the lowest and gruffest of the three.** Nobody heard a teenager. But 2 of 3 listeners called it robotic and processed, and most heard a woman. | 1:29 |
| `Taylor_v11_C_did_not_pass.mp3` | **C, round 10's C, unchanged and judged again.** The most real-sounding Southern accent of the round, but mostly heard as a woman, and 2 of 3 called the first half synthetic. | 1:24 |
| `ALL_V11.mp3` | The starting point, then A, B and C back to back, each after a short two-note chime. The times are in `ALL_V11_timestamps.txt`. | 4:44 |

Where each one starts in `ALL_V11.mp3`:
- 0:01.8: starting point
- 0:28.6: A
- 1:48.9: B
- 3:19.3: C

All files play at the same loudness (-18 LUFS). Packing changed the sound in only two ways: one volume setting per file, and a guard that keeps the loudest peaks from clipping. The single files are 192 kb/s mono MP3s. `ALL_V11.mp3` is 128 kb/s to keep it small. C is round 10's file with a new name: the sound is exactly the same.

## His 10 lines (A, B and C say these in order)

1. Warm hello: "Well, look who finally showed up. I was about to send out a search party..."
2. Teasing and flirty: "Go on, keep looking, I don't mind one bit. Looking's free, darling..."
3. Blunt but sweet: "No. That jacket was cut for somebody a whole head taller, and you know it..."
4. Annoyed, then over it: "Oh, come on, not again! This dumb zipper quit on me halfway up..."
5. Laughing at gossip: "Ha! Stop it, he did not! Oh, y'all, that's the best thing I've heard all week..."
6. Lazy, late at night: "Lord, it's late. I ain't moving off this couch till the sun comes up..."
7. Smug and wrong about fashion: "Everybody knows denim was invented in Paris, darling. It's French for good jeans..."
8. Funny story from back home: "So back home, this old boy backs his truck up to the feed store..."
9. Fed up: "No, I'm done. I've told you twice already..."
10. Soft and caring: "Hey, hey, look at me. You did just fine today, you hear?..."

## What was changed, in plain terms

All three start from her real speech. For each line, a speech engine got about 10 seconds of her talking in a matching mood. It then said his words in that clip's manner: its rhythm, the way its pitch moves, and its phrasing. For the warm, blunt and late-night moods (lines 1, 3, 6 and 7), A and B used her huskiest clips.

**A and B: her performance, re-voiced as a mix of three voices.**
- A voice-conversion engine re-voiced her clips. It kept her words, timing and melody, and changed only the voice itself.
- The new voice is a blend: half her, a quarter a young man, and a quarter a young woman.
  - The young man is an anonymous 22-year-old American man. He was partner 1 in round 10, used here at a smaller share.
  - The young woman is an anonymous 23-year-old American woman from North Carolina. She had the lowest voice of the six adult American women we tried from the collection.
  - Both come from a licensed speech research collection. A and B also had to pass the same "clearly different" check against each of them.
- After that step the clips sat low, around 110 Hz. They were then raised in pitch:
  - A: up 4.5 semitones (the most we allowed), with the voice's resonances nudged 2 % lighter.
  - B: up about 3 semitones, to about 130 Hz, with the resonances unchanged.
- The speech engine then said his lines from those clips.

**C: round 10's C, unchanged. Her voice alone, made lower. No one else's voice is in it.**
- Her clips were lowered 2 semitones, with resonances moved down 7 %.
- The engine said his lines from those clips.
- The result was then lowered another 5 semitones, with resonances moved down another 7.5 %.
- In total that is 7 semitones lower, with resonances about 14 % lower.

**Takes:** each line was made 3 times. For each line we kept the take that got the words right and sat in the low target range, then the most natural-sounding one.

**Speaking pitch** (middle of the lines):
- Her own voice: about 200 Hz
- A: 136 Hz
- B: 131 Hz
- C: 134 Hz

## How each did on the checks

The listeners were three different AI listening models. They heard the clips under random names, at matched loudness and in shuffled order. They were never told anything about gender or how the voices were made. Each voice was played to all three in two halves: lines 1-5 and lines 6-10. That makes 6 answers per voice.

For "man or woman", each listener first answered "man, woman, or can't tell?". Then they had to bet "man or woman", and say how sure they were from 0 to 10. To pass, the bets had to be no more one-sided than 4-2 either way, and the average sureness had to be 6.5 or less.

**A (closest overall): did not pass**
- **Distinct from the real woman: pass.**
  - Voice-ID check 1: 0.29, against a limit of 0.51.
  - Voice-ID check 2: 0.69, against a limit of 0.96.
  - Her outlier score: 2.7, against a limit of 3.
  - Also clearly apart from the young man (0.25, outlier score 2.1) and the young woman (0.07, outlier score -0.3).
- **Adult: pass.**
  - The age checker heard about 27 to 31, with no under-18 flag.
  - "Could be a teenager": 1 of 3 listeners in each half.
  - Heard ages: 29, 32 and 25 on lines 1-5; 45, 22 and 45 on lines 6-10.
- **Natural: pass.**
  - Robotic: 1 of 3 in each half. Processed: 1 of 3 on lines 1-5, 0 of 3 on lines 6-10.
  - Nobody heard an old voice or a heavy rasp.
  - Naturalness 6.5 of 10, the best of the round. Liveliness 6.3 of 10.
- **Man or woman: did not pass.**
  - Bets: 3 man, 3 woman. That split is allowed.
  - But nobody said "can't tell", and sureness averaged 9.5 out of 10, against a limit of 6.5.
  - Lines 1-5: woman, man, woman. Lines 6-10: man, man, woman.
  - One listener switched from woman to man between the halves.
- **Low and gruff: pitch passes, target missed.**
  - Pitch is 136 Hz, inside the 120-165 Hz range.
  - Low/deep: 4.0 of 10 (target 5). Gruff/husky: 1.8 of 10 (target 3.5).
- **Southern:** 5.7 of 10, against 1.7 for her own clip. Called real by 2 of 6, put-on by 4 of 6.
- **Words: pass.** Worst line: 9 % errors, against a limit of 15 %.

**B (lowest and gruffest of the three): did not pass**
- **Distinct from the real woman: pass.**
  - Voice-ID check 1: 0.28. Voice-ID check 2: 0.65. Her outlier score: 2.6.
  - The young man is the closest person to B, but still under the limit: 0.29, outlier score 2.8.
  - The young woman is far away: 0.08, outlier score -0.3.
- **Adult: pass.**
  - The age checker heard about 29 to 32, with no under-18 flag.
  - "Could be a teenager": 0 of 3 in both halves.
  - Heard ages: 26, 24 and 28 on lines 1-5; 40, 27 and 45 on lines 6-10.
- **Natural: did not pass.**
  - Robotic: 2 of 3 in both halves. Processed: 2 of 3 in both halves.
  - Nobody heard an old voice or a heavy rasp.
  - Naturalness 5.2 of 10. Liveliness 5.8 of 10.
- **Man or woman: did not pass.**
  - Bets: 2 man, 4 woman. That split is allowed.
  - But nobody said "can't tell", and sureness averaged 8.7.
  - The same listener said "man" in both halves. The other two said "woman" in both.
- **Low and gruff: pitch passes, target missed (closest of the three).**
  - Pitch is 131 Hz.
  - Low/deep: 4.3 of 10. Gruff/husky: 3.3 of 10, just under the 3.5 target.
- **Southern:** 5.5 of 10. Called real by none of the 6.
- **Words: pass.** Worst line: 4 % errors.

**C (round 10's C, judged again): did not pass**
- **Distinct from the real woman: pass.**
  - Voice-ID check 1: 0.31. Voice-ID check 2: 0.62. Her outlier score: 2.5.
  - She is still the closest person on check 1, but under the limit. C has no one else's voice in it, so this check is what keeps it clearly apart from her.
- **Adult: pass.**
  - The age checker heard about 30 to 32, with no under-18 flag.
  - "Could be a teenager": 1 of 3 in each half.
  - Heard ages: 32, 23 and 22 on lines 1-5; 42, 19 and 45 on lines 6-10.
- **Natural: did not pass.**
  - Robotic and processed: 2 of 3 on lines 1-5, 1 of 3 on lines 6-10.
  - Nobody heard an old voice or a heavy rasp.
  - Naturalness 6.3 of 10. Liveliness 6.2 of 10.
- **Man or woman: did not pass.**
  - Bets: 2 man, 4 woman. Nobody said "can't tell". Sureness averaged 9.2.
  - Same pattern as B: one listener said "man" in both halves, and the other two said "woman" in both.
- **Low and gruff: pitch passes, target missed.**
  - Pitch is 134 Hz.
  - Low/deep: 3.7 of 10. Gruff/husky: 3.0 of 10.
- **Southern: the best of the round.** 5.7 of 10, called real by 3 of 6.
- **Words: pass.** Worst line: 9 % errors.

**For comparison: her own speech** was judged blind with the rest.
- Woman 3 of 3, sureness 10 of 10, heard ages 29-35.
- Low/deep 3.3, gruff 1.3.
- Southern 1.7 of 10 (mostly General American), called real by 3 of 3.

**The other voices built and judged this round** (not in this pack):
- **Six versions of her voice alone, made lower.** They were gentler than C. The speech engine was given a short note asking for a low, husky, androgynous or gravelly voice. The two listeners who usually hear a woman still heard a woman in almost every half, and most were called synthetic. One of them was called the gruffest of the fully judged voices (3.5) and the most Southern (5.8), but two listeners put it at 52 and 65 years old on lines 6-10.
- **Three more mixes like A and B.** One read as possibly teenage to 2 of 3 listeners. One was flagged by the age checker. One was not judged, to stay within budget.
- **Round 10's A, judged again.** It got the most "man" bets (4 of 6). But it was called robotic by 2 of 3, and at 117 Hz it is now below this round's range.

## What we learned

1. **The listeners do not hear these voices as in between.** They are sure, and they disagree: one hears a man every time, the other two hear a woman almost every time. Only 2 of 54 first answers were "can't tell". Your ear matters more here than theirs.
2. **Lower pitch alone does not make it gruff.** All three sit at 131-136 Hz, but they were rated only somewhat low and not very husky. Making her clips breathier before the engine backfired: the engine then spoke higher and sometimes got words wrong, so we dropped that.
3. **Most voices still sound synthetic** to 2 of 3 listeners, with or without the partner voices mixed in. A is the exception: it is the most natural voice of the round.
4. **The accent now comes through.** Every voice was heard as clearly more Southern than her own clip, about 5.5 against 1.7. Most listeners still called it put-on. C was called real by half of them.

## What happens next

1. **You listen and tell us which way to go.** For example:
   - Pick A, B or C as a starting point, or none.
   - Say how to move it: lower or higher, more or less gruff, more or less Southern.
2. **We rebuild in that direction** and run the same checks again: distinct from her (and from the partner voices), adult, natural, man-or-woman, low and gruff, Southern, and words right.
3. **Once a voice passes and you like it,** we make his full phone dataset in that voice and train his on-device voice from it.
4. **You listen again** to the trained phone voice before anything ships.

**Costs this round:**
- Building and judging (Venice): about 2.39 USD of the 3 USD cap. That is the logged spend for building and judging; packing used none. Your Venice balance after judging was 41.99 USD. That figure also reflects another job's image spending in the same window.
- GPU server: about 3.77 USD for 1.4 hours. It is now stopped, not deleted.

---

Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). Modified: re-voiced and pitch-shifted. The episode and speaker are not named here, to protect her privacy. This attribution is also the source and licence for Starting_point_Voice02.mp3 (its embedded comment points to an older file not in this pack).

Partner voice: VCTK Corpus (CC BY 4.0), modified. Voices A and B contain speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified.

The voices were made at 24 kHz, so they have nothing above 12 kHz and sound a little less airy than a real recording.
