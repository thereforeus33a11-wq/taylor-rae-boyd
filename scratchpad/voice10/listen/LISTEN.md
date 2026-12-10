# Taylor's voice, round 10 (him): what to listen to

> **No new voice passed every check this round, so none of these is Taylor yet.** The three closest tries are here so you can hear where things stand. Each file name says "did not pass", and each one is explained below. Nothing has been trained.

This round had one goal. Keep the Southern woman's accent, rhythm and expressiveness (Voice 02, the voice you picked). Then make the speaker a soft, light, clearly adult man in his early to mid twenties.

She is a real person, so every voice here was changed enough to be clearly different from her, and each one was checked for that (the "distinct" check below). That goes for C too, even though C is built from her voice alone.

In short:
- **When we kept her rhythm and way of talking, the listeners mostly still heard a woman.** That held even when the voice was made much deeper, down to the speaking pitch of many men.
- **When we borrowed a real young man's voice quality, they heard a man.** But the most male version (B) sounded young enough to pass for a teenager to 2 of 3 listeners, and a bit robotic.
- **Every built voice's accent was called put-on.** That includes round 9's Taylor A.

## The files

| File | What it is | Length |
|---|---|---|
| `Starting_point_Voice02.mp3` | Her own speech: Voice 02 from the lineup, exactly as you heard it. | 0:25 |
| `Round9_Taylor_A_female.mp3` | Round 9's Taylor A: the young woman's voice built from her, saying the old test lines from before Taylor became a man. | 1:23 |
| `Taylor_him_A_did_not_pass.mp3` | **A, the closest overall.** Sounds adult and fairly natural, but the listeners split between man and woman. | 1:25 |
| `Taylor_him_B_did_not_pass.mp3` | **B, the most male.** Most listeners heard a man, but 2 of 3 said he could pass for a teenager, and 2 of 3 heard a robotic voice. B cannot be used as it is. | 1:22 |
| `Taylor_him_C_did_not_pass.mp3` | **C keeps her rhythm and inflection the most.** It is the most Southern of the three, but it was mostly heard as a woman. | 1:24 |
| `ALL_HIS_VOICES.mp3` | All five back to back, each after a short two-note chime. The times are in `ALL_HIS_VOICES_timestamps.txt`. | 6:09 |

Where each one starts in `ALL_HIS_VOICES.mp3`:
- 0:01.8: starting point
- 0:28.6: round 9 Taylor A
- 1:53.2: A
- 3:20.1: B
- 4:43.6: C

All files play at the same loudness (-18 LUFS). Packing changed the sound in only two ways: one volume setting per file, and a guard that keeps the loudest peaks from clipping. They are 192 kb/s mono MP3s.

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

All three start from her real speech. For each line, a speech engine got about 10 seconds of her talking in a matching mood. It then said his words in her manner: her rhythm, the way her pitch moves, and her phrasing.

**A and B: her performance, re-voiced with a young man's voice quality.**
- The young man is an anonymous 22-year-old American man from a licensed speech research collection. A and B also had to pass the same "clearly different" check against him.
- Her reference recordings were re-voiced with his voice quality. Her words, timing and melody were kept.
- The voice's identity was set between theirs: half her and half him for A, 40 % her and 60 % him for B.
- The voice's resonances were then nudged up 5 %, a touch lighter. That was the smallest change that kept it clearly apart from both of them.
- B's pitch was also raised 2 semitones. A's was not, so A is the deeper of the two.
- A was made by the same engine as round 9's Taylor A. B was made by a second engine with an "expressiveness" setting chosen for each mood.

**C: her own voice, made lower. No one else's voice is in it.**
- Her reference clips were lowered 2 semitones, with resonances moved down 7 %.
- The engine said his lines from those clips.
- The result was then lowered another 5 semitones, with resonances moved down another 7.5 %.
- In total that is 7 semitones lower, with resonances about 14 % lower. Nothing else was changed.

**Speaking pitch** (middle of the lines):
- Her own voice: about 200 Hz
- A: 118 Hz
- B: 122 Hz
- C: 134 Hz
- The real young man: about 102 Hz

**Takes:** each line was made at least 3 times. We kept the take with the words right that sat in a man's speaking range.

## How each did on the checks

The listeners were three different AI listening models. They heard the clips under random names, at matched loudness and in shuffled order, and were never told whether the speaker was a man or a woman. Each question went to all three. The gender and age questions were asked separately on lines 1-5 and on lines 6-10.

**A (closest overall): did not pass**
- **Distinct from the real woman: pass.**
  - Voice-ID check 1: 0.27 against a limit of 0.51.
  - Voice-ID check 2: 0.71 against a limit of 0.96.
  - Her outlier score: 2.2 against a limit of 3.
  - Also clearly apart from the young man: 0.31, outlier score 2.6.
- **Adult: pass.**
  - The age checker heard about 33, with no under-18 flag.
  - "Could be a teenager": 1 of 3 listeners on lines 1-5, 0 of 3 on lines 6-10.
  - Heard ages: 28, 22 and 23 on lines 1-5; 55, 23 and 27 on lines 6-10.
- **Reads as a man: did not pass.**
  - Lines 1-5: man 2, woman 1. Lines 6-10: woman 2, man 1.
  - That is 3 man answers of 6. Nobody said "boy".
- **Accent compared with her original: did not pass.**
  - Southern 3.7 of 10, called put-on by 3 of 3.
  - Her own clip scored 1.7 of 10 Southern (mostly General American) and was called real by 3 of 3.
- **Natural: mostly fine.**
  - Not called robotic by most listeners (1 of 3 in each half).
  - On lines 6-10, 1 of 3 heard an older, slightly raspy voice.
  - Naturalness 5.0 of 10 and liveliness 4.7 of 10. Most listeners got the mood right on 9 of 10 lines.
  - Words read right: worst line 9 % errors, against a limit of 15 %.
  - Line 7 ends a little abruptly: the last "z" of "clothes" is cut short.

**B (most male): did not pass**
- **Distinct from the real woman: pass.**
  - Voice-ID check 1: 0.32. Voice-ID check 2: 0.68. Her outlier score: 2.5.
  - The young man is the closest person to B, but still under the limit: 0.32, outlier score 2.6.
- **Adult: did not pass.**
  - The age checker heard about 33, with no under-18 flag.
  - But 2 of 3 listeners said he could pass for a teenager, in both halves.
  - Heard ages: 27, 22 and 19 on lines 1-5; 26, 23 and 19 on lines 6-10.
  - Any version of B would have to be made to sound older first.
- **Reads as a man: pass.**
  - Lines 1-5: man 3 of 3. Lines 6-10: man 2, woman 1.
  - That is 5 man answers of 6. Nobody said "boy".
- **Accent compared with her original: did not pass.** Southern 3.3 of 10, called put-on by 3 of 3.
- **Natural: did not pass.**
  - 2 of 3 listeners heard a robotic, synthetic voice in both halves.
  - Naturalness 4.3 of 10 and liveliness 5.3 of 10. Most listeners got the mood right on 9 of 10 lines.
  - Words read right: worst line 4 % errors.
- **Pitch jumps:** B's middle pitch is in a man's range, but on line 5 (the laugh) and line 8 (the story) it jumps up into her range in places, about 200-350 Hz. Those two lines lean toward a woman's voice.

**C (her rhythm kept most): did not pass**
- **Distinct from the real woman: pass.**
  - Voice-ID check 1: 0.31. Voice-ID check 2: 0.62. Her outlier score: 2.5.
  - She is still the closest person on check 1, but under the limit. C has no one else's voice in it, so this check is what keeps it clearly apart from her.
- **Sound:** C is a little buzzy, from the pitch lowering done after the engine.
- **Adult: pass.**
  - The age checker heard about 30, with no under-18 flag.
  - "Could be a teenager": 0 of 3 in both halves.
  - Heard ages: 26, 23 and 32 on lines 1-5; 48, 23 and 27 on lines 6-10.
- **Reads as a man: did not pass.**
  - Lines 1-5: woman 2, man 1. Lines 6-10: woman 2, man 1.
  - That is 2 man answers of 6.
- **Accent compared with her original: did not pass.** Southern 5.3 of 10, the most Southern of the three, but called put-on by 3 of 3.
- **Natural: mostly fine.**
  - Robotic 1 of 3 in each half. On lines 6-10, 1 of 3 heard "older" and 1 of 3 heard "processed".
  - Naturalness was not rated for C, to stay within the judging budget.
  - Words read right: worst line 9 % errors.

**For comparison** (judged blind alongside the new voices):
- **Her own speech:** woman 3 of 3, ages 28-32, Southern 1.7 of 10, real 3 of 3.
- **Round 9 Taylor A:** woman 3 of 3, ages 28, 52 and 55, Southern 5.7 of 10, put-on 3 of 3.
- **The real 22-year-old man (heard alone):** man 3 of 3, ages 22-27.
  - So these listeners can recognise a young man. The "woman" answers are not a bias against male voices.

**How the listeners split.** One listener heard a man in almost every new voice (10 of 12 halves), but also called almost all of them robotic. The other two heard a man in only 3 and 2 of 12. B was the only voice where one of those two also said "man" in both halves.

**Three more voices were built and judged but are not in this pack:**
- Another version of C, with all of the lowering done before the engine: heard as a woman 6 of 6, and robotic.
- A deeper version of C (8 semitones lower): man only 3 of 6, and flat. Most listeners got the mood on 0 of 10 lines.
- A lighter version of A (pitch raised 2 semitones): could be a teenager 3 of 3 on lines 1-5, and robotic.

## What we learned

1. **Her rhythm and melody are what make the listeners hear a woman.** Lowering the voice, even to about 125-135 Hz, did not change their answer while her way of talking stayed. Narrowing her pitch swings and cutting breathiness did not change it either.
2. **A young man's voice quality makes it read as a man.** But it can then tip toward sounding teenage, or synthetic.
3. **The accent is the hardest part to judge.** The listeners hear her own speech as mostly General American. When the voice says his Southern words ("fixing to", "y'all", "ain't"), they call it put-on, for every built voice including round 9's. You said Southern voices naturally sound younger because of how they talk, and that we can adjust it either way. Your ear matters more than theirs here.

## What happens next

1. **You listen and tell us which way to go.** For example:
   - Pick a starting point from A, B or C.
   - Then say how to move it: deeper or lighter, more or less Southern, softer or rougher, older or younger-sounding.
   - Or tell us whether you would trade some of her rhythm for a clearer man's voice. The checks say her rhythm is what reads as a woman.
2. **We rebuild in that direction** and run the same checks again: distinct from her (and from the young man), adult, reads as a man, natural, and words right.
3. **Once a voice passes and you like it,** we make his full phone dataset in that voice and train his on-device voice.
4. **You listen again** to the trained phone voice before anything ships.

**Costs this round:**
- Judging: about 2.35 USD of the 3 USD cap. Your Venice balance is 49.23 USD.
- GPU server: about 6.11 USD for 2.3 hours. It is now stopped.

---

Source recordings: Everyday Superhumans podcast (2016), Internet Archive, licensed CC BY (3.0 on the archive item, 4.0 in the show notes). Modified: re-voiced and pitch-shifted. The episode and speaker are not named here, to protect her privacy.

All built voices are a little dull up top: nothing above about 12 kHz, where real recordings have some air. A also sounds slightly rough.

Voices A and B also contain speech from the CSTR VCTK Corpus (version 0.92), Christophe Veaux, Junichi Yamagishi, Kirsten MacDonald, Centre for Speech Technology Research, University of Edinburgh, https://doi.org/10.7488/ds/2645, licensed CC BY 4.0. Modified.
