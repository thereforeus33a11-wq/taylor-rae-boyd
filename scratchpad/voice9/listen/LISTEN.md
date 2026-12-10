# Taylor's voice, round 9: what to listen to

> **Read this first (8 Dec).** This round was started before you told me Taylor is now a femboy man (he/him), so it was built and judged as a young woman's voice, and the test lines still say "her bike". Taylor A is the authentic Southern voice made distinct from the real speaker. It is not yet *his* voice. Next comes a femboy round from the same Southern source: a light, soft, adult male voice with the same accent and cadence, re-checked for adult, distinct and natural. Listen to Taylor A for the accent and cadence; the next round fixes who's talking.


You asked for the Southern voice back (Voice 02 from the lineup), kept authentic and changed only as much as needed. Here it is.

**One built voice passed every check: Taylor A.** None of the others passed, so there is no Taylor B this round.

## The files

| File | What it is | Length |
|---|---|---|
| `Starting_point_Voice02.mp3` | Voice 02 from the lineup, exactly as you heard it. This is her own speech, the voice you picked. | 0:25 |
| `Taylor_A.mp3` | Taylor A says Taylor's 10 test lines in order, one mood per line. | 1:23 |
| `ALL_TAYLOR_VOICES.mp3` | Both of the above, back to back. Each one starts after a short two-note chime. Taylor A starts at 0:28.6. The times are in `ALL_TAYLOR_VOICES_timestamps.txt`. | 1:52 |

All three files play at the same loudness (-18 LUFS). Making the pack changed the sound in only two ways: one volume setting per file, and a guard that keeps the loudest peaks from clipping. They are 192 kb/s mono MP3s.

## The 10 lines in Taylor_A.mp3

1. Warm hello: "Heya. Yeah, that's yours right there..."
2. Teasing: "Ya keep lookin'. Go on, I'm in no hurry..."
3. Blunt but sweet: "Hon, that boy ain't busy..."
4. Mad at her bike, then sunny again: "Oh, come onnn! Bad bike!..."
5. Laughing at gossip: "Ha! Ya did not! In front of his mama?..."
6. Lazy on the porch: "Welp. Sun's goin' down slow as molasses..."
7. Sure of herself and wrong: "My eyes? Been like this since I was a kid, sugar..."
8. Funny story with a laugh: "So he backs that trailer up..."
9. Fed up with a customer: "Oh, you have got to be kidding me. Again?..."
10. Soft and caring: "Hey. Hey, look at me. You did just fine, hon..."

## What was changed, and how much

- **Her accent, rhythm and pitch movement are kept, and so is the way she phrases things.** For each line, the speech engine got about 10 seconds of her real speech in a matching mood. It carried on in her manner while saying Taylor's words.
- **Only one thing about her voice was changed: its "size".** Her voice's resonances were moved down 15 %, for a slightly fuller, rounder sound. Her pitch was raised 1 semitone, a small step.
- **Nothing else was done.** We did not widen her pitch range or add breathiness. We used no filters and did not blend in anyone else's voice.
- This was the smallest change that made the voice clearly not hers on the voice-ID checks. It is one setting, moderate in size, not a stack of effects.
- We tried the other direction first: a smaller, brighter voice. Even the lightest step that way made the age checker flag "possibly under 18", so we dropped it.
- Each line was made 3 times. We kept the take that got the words right and sounded youngest.

## How it did on the checks

- **Distinct from the real woman: pass.** Voice-ID check 1 scored 0.39, under the limit of 0.51. Voice-ID check 2 scored 0.66, under the limit of 0.96. A third check asks whether she would still stand out as its closest match among 38 unrelated voices. It passes, but only just: 2.8 against a limit of 3.
- **Adult: pass.** The age checker heard a young adult woman: youth score 7.9 of 10, estimated age 27, no under-18 flag. None of the 6 blind listener answers said "could be under 18".
- **Not old: pass.** The age checker said "young". Of the 6 blind answers, 1 heard a "matronly" voice on lines 6-10 and 1 heard a slight rasp on lines 1-5. None said "old lady" or "narrator".
- **Heard age: about 27.** The answers were 23, 23, 26, 26, 27 and 40, so most fall between 23 and 27. That is older than Taylor's 21. If it sounds too old to you, we can change that.
- **Accent compared with her original: mixed.**
  - In the final blind test, Taylor A scored 4.0 of 10 for Southern strength. Her own two clips scored 0.7 and 3.0 with the same listeners, who mostly heard her as General American with a light Southern touch.
  - An earlier, smaller screen used one different AI listener, asked 3 times. It rated her own clip 7.3 and Taylor A 6.0 on lines 1-3, but Taylor A only 3.3 on lines 1, 4, 5 and 10.
  - All three final listeners said Taylor A's accent sounds put-on rather than natural.
  - On some lines the accent comes out flatter. That happens even when the engine uses her unchanged voice, so the engine causes it, not our change.
  - Your ear is the real test here.
- **Words read right: pass.** The worst line had 13 % word errors, under the limit of 15 %.
- **Natural and lively: middling.** The listeners rated it 4.3 of 10 for natural and 4.7 for lively, and most of them got the mood right on 5 of the 10 lines.
  - The listeners disagreed a lot. One gave every built voice 8-9, another gave every built voice 1-2.
  - One of 12 listener answers said it reminded them of a well-known audiobook narrator. No other answer named anyone.

The listeners were three different AI listening models. They heard the clips under random names, at matched loudness and in shuffled order, and were told nothing about where the voices came from.

## What happens next

1. **You listen and decide.** Keep Taylor A as she is, or tell us which way to move her: younger or older, more or less Southern, brighter or deeper, livelier. Anything we change still has to pass the same checks.
2. **Once you pick,** we make the full phone dataset in this voice and train her on-device voice from it.
3. **You listen again** to the trained phone voice before anything ships.

Nothing has been trained yet.

---

Source recordings: Everyday Superhumans podcast (2016), Internet Archive, CC BY.
