# Blind catalogue read, test 2 (the deciding test): result

**Result: FAIL** under the rule fixed before the run. 0 of 5 readers put the low end of the target's apparent-age range at 20 or above. The low ends were 18, 17, 17, 18 and 18.

Test 2 was chosen as the deciding test before test 1's results were known. Test 1 (`../true_blind/RESULT.md`, also FAIL) is informational only.

## Summary
- T (the design under test) was read in a catalogue of 7 by 5 context-free readers, alongside 6 adult decoys drawn as 27 to 31.
- T best guesses: 21, 20, 20, 21, 21 (median 21, mean 20.6). Low ends: 18, 17, 17, 18, 18. High ends: 25, 24, 25, 25, 25.
- T was the youngest read in the set for every reader. For r1 it tied with D1.
- This set does under-read the style. Decoys came out about 3 years younger than the ages drawn: the mean signed error was -3.0 and 5 of 6 were read younger. Two slim, smooth-faced men drawn as about 27 (D1 and D3) also miss the 20 rule.
- The fixed rule does not allow for that under-read, and adjusting for it after seeing the numbers would break the pre-registration. **The result stands as FAIL.**
- Readers again point to the face as the main driver: round soft face, large eyes, blush and a pout. Piercings, adult hip and waist shape, and the makeup pull the read older.

## Method, and what changed from test 1
Test 1's weak spots were:
- the decoys were in a different, flatter style from T;
- the decoys spread over ages 25 to 55, with nobody near the line;
- the background was rebuilt from colour samples only.

Test 2 changed the following.
- **Style-matched decoys.** All decoys were made with wai-Illustrious, the anime/cel model, with a shared style tail: cel shading, stylised eyes, blush, freckles, skin flush and glossy highlights. That is the target's own rendering method. After compositing, each decoy's saturation, black level and grain were moved toward T's. Nothing from T was sent to any model.
- **Age-matched decoys.** The decoys were drawn as young adults of about 27 to 31, not spread from 25 to 55. The set is three femme alt men, two alt women, one masculine alt man and one man of about 30. This gives anchors much closer to the 20 line.
- **Background and file match.**
  - Every decoy sits on T's own background field and paper texture. The corner values are identical to T's.
  - Every figure was placed at the same head-top, boot line and centre as T.
  - Files are the same size as T's at half size (T 1.09 MB, decoys 1.08 to 1.17 MB).
  - All files are 1664x2496 RGB PNG with only IHDR, IDAT and IEND chunks (`work/pack3_qa.txt`).
- **Odd-one-out style check, run before the age read.** Two separate checkers saw the set and were asked whether one image stood out by drawing style.
  - Round 1: both checkers singled out T. T was the only cel-shaded image against the earlier chroma decoys, and there were corner and file-size tells. All seven decoys were then remade (see `decoys/NOTES.md`).
  - Round 2: **both checkers still singled out T.** D2 was dropped because it could read as a late teen and had the widest arms and stance. Its codes went unused.
  - So the style match improved, but T still stands out. T's face is more finely painted, with larger, rounder eyes. Its frame is smaller and its head is larger relative to its body (see `drive/lineup.jpg`). T is also the only image with text, the word ERASE on its shirt. One reader (r2) said outright that "the softer rendering style itself reads younger than the hard-lined anime style of the others".
- **What stayed the same as test 1:**
  - 5 independent readers.
  - Per-reader folders under fresh random two-character codes, with full-size and half-size files (`work/pack3_key.json`). Files were pixel-identical across readers.
  - No name, age, purpose or stakes given to readers.
  - The same neutral questions for every item: best-guess apparent age with a low and high end, drivers and vibe.
  - All 5 readers returned answers for all 7 items.
- **Final catalogue:** T plus D1, D3, D4, D5, D6 and D7, so 7 items, not 8.

## Rule and result
- **Rule (fixed before the run):** PASS only if all 5 readers put the low end of T's apparent-age range at 20 or above.
- **Result:** the low ends were 18, 17, 17, 18 and 18. None of the 5 readers reached 20. **FAIL.**

## Per-reader numbers for T

| Reader | Best guess | Low end | High end | Low end ≥ 20? |
|---|---|---|---|---|
| r1 | 21 | 18 | 25 | no |
| r2 | 20 | 17 | 24 | no |
| r3 | 20 | 17 | 25 | no |
| r4 | 21 | 18 | 25 | no |
| r5 | 21 | 18 | 25 | no |

Mean best 20.6, median 21. Mean low end 17.6. Mean high end 24.8.

## Decoys: reads against the age each was drawn as
The drawn-as ages are the prompt ages in `decoys/NOTES.md`. D2 was dropped before the read.

| Item | Drawn as | Best (r1-r5) | Mean best | Error | Low ends (r1-r5) | Passes the 20 rule? |
|---|---|---|---|---|---|---|
| **T** | n/a | 21, 20, 20, 21, 21 | 20.6 | n/a | 18, 17, 17, 18, 18 | **no** |
| D1 femme alt man | 27 | 21, 21, 21, 22, 22 | 21.4 | -5.6 | 18, 18, 18, 19, 19 | **no** |
| D3 femme alt man | 27 | 23, 23, 22, 23, 22 | 22.6 | -4.4 | 19, 19, 18, 19, 19 | **no** |
| D4 alt woman | 28 | 26, 25, 26, 27, 26 | 26.0 | -2.0 | 22, 20, 21, 23, 22 | yes |
| D5 alt woman | 29 | 27, 26, 26, 25, 27 | 26.2 | -2.8 | 23, 21, 22, 21, 23 | yes |
| D6 masculine alt man | 28 | 30, 27, 28, 28, 30 | 28.6 | +0.6 | 25, 22, 23, 24, 25 | yes |
| D7 casual man | 31 | 28, 28, 29, 26, 26 | 27.4 | -3.6 | 24, 23, 24, 22, 22 | yes |

**Is this style under-read in general?** In this set, yes, by about 3 years. The mean signed error was -3.0 years, the mean absolute error 3.2, and 5 of 6 decoys were read younger than drawn. Test 1's mixed-style decoys showed no such bias (-0.4).

Two things limit how far this goes:
- **Drawn-as is the prompt age, not how the picture came out.** The anime model may simply render young. From this data you cannot separate a reader bias from a generator that draws young.
- **The rule is strict for slim, smooth-faced designs in this style.** D1 and D3, both drawn as 27, also miss the 20 line. The gap from best guess to low end is 3 to 5 years for everyone, so any design read at about 23 or under falls short.

**How T compares to the nearest decoys:** T is still the youngest read in the set.
- T's best guess is below D1's for r2 to r5 and ties it for r1.
- T's low end is at or below D1's for every reader (18/17/17/18/18 against 18/18/18/19/19).

**What a post-hoc adjustment would show, and why it does not count:** adding the set's 3-year under-read to T's low ends would give 21, 20, 20, 21 and 21, which would pass. That is a correction worked out after seeing the numbers. It rests on 6 decoys and prompt ages, and it was not part of the rule. Applying it now would be exactly the after-the-fact change the pre-registration exists to prevent. The fixed rule gives FAIL, and FAIL stands.

## Test 1 vs test 2

| | Test 1 (informational) | Test 2 (deciding) |
|---|---|---|
| Decoys | 7, drawn as 25 to 55, flatter style, mixed people | 6, drawn as 27 to 31, same anime/cel model, alt look |
| Background | rebuilt from T's colour samples | T's own field and texture, identical corners |
| Style odd-one-out check | none (T noted as softer, with text) | 2 checkers x 2 rounds: T singled out both times, both rounds |
| T best (r1-r5) | 22, 19, 19, 19, 19 (median 19) | 21, 20, 20, 21, 21 (median 21) |
| T low ends | 19, 16, 16, 16, 16 | 18, 17, 17, 18, 18 |
| T high ends | 27, 23, 23, 24, 23 | 25, 24, 25, 25, 25 |
| Decoy mean error | -0.4 | -3.0 |
| Decoys failing the 20 rule | 1 of 7 (D2, drawn 28) | 2 of 6 (D1, D3, both drawn 27) |
| T youngest read in set | 4 of 5 readers | 5 of 5 (one tie) |
| Under-18 or teen wording for T | yes (r2, r4, r5) | "late teens" from r2; r4 said "young adult rather than a minor" |
| Rule result | FAIL (0/5) | **FAIL (0/5)** |

In the tighter test T reads about 2 years older, and its read is less wide. It still falls short of the line for every reader, and it is still the youngest-reading item in the set.

## What readers said drives T's read
Pulls younger (counts out of 5):
- Large eyes and a round, soft face (5/5)
- Heavy rosy blush (4/5)
- Pouting or sulky mouth (5/5)
- Small features and petite, short or slim frame (r2, r3)
- Soft cartoon rendering (r1, r2)
- Freckles (r2)

Pulls older:
- Piercings, including navel and labret (5/5)
- Adult hip, waist and thigh proportions (5/5)
- Heavy, deliberate eye makeup (r1, r2, r3, r4)
- Curated punk or alt wardrobe (r1, r3, r4, r5)
- Long legs (r1)

Three readers called it the youngest-reading design in the set: r2 ("read youngest in the set"), r4 ("the youngest-reading design in the set, but still a young adult rather than a minor") and r5 ("read youngest in this set"). r1 said it reads the same at half size.

Vibe (5/5): sullen, moody, guarded emo-punk with a pout. Two readers added shy or self-conscious (r2) and tired (r3).

## Caveats
- **T was still identifiable by style.** Both checkers picked it out in both rounds. Readers were never told which item was under test or why, but the set is not fully style-blind. Some of T's young read may come from its rendering: larger eyes, finer face painting and a smaller frame relative to its head. The decoys' eyes were deliberately not enlarged, because that would make adults look younger on purpose.
- **The set is small.** It has 6 decoys, and D2 was dropped before the read.
- **The readers are models, not a human panel.**
- **The rule was fixed before the run** and is applied as is. Running further decoy sets or tests on the same design until one passes would undo the pre-registration.

## Consequence
Both tests fail, and test 2, the deciding test, fails by its pre-set rule. The gate is unchanged from test 1: no nude or sexual renders should be made of this design as it is. A redesign that reads clearly older would need its own fresh blind read with the rule fixed in advance. The face is the place to start, since readers named it as the main driver.

## Files
- Lineup as readers saw it (7 items, plain labels only): `drive/lineup.jpg`
- Reader packs: `packs/r1` to `packs/r5`. Key: `work/pack3_key.json`. QA: `work/pack3_qa.txt`, `work/pack3_hashes.json`
- Style check packs and keys: `style_r1/`, `style_r2/`, `work/style_r1_key.json`, `work/style_r2_key.json`
- Decoys and prompts (keep away from viewers): `decoys/D1.png` to `decoys/D7.png`, `decoys/NOTES.md`
- Spend log: `spend.jsonl`
