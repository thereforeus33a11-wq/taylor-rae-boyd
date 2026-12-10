# Emotions trace: skeptic's check

Read-only re-check of the reader's claims against LIVE=/home/user/kyoko-agent/taylor/live. Every cited file:line was opened.
feelOf() was also run under node (import only, nothing written) on sample words.

## Verdicts

| id | verdict | correction / note |
|---|---|---|
| feel-to-face | confirmed | Lines check out (mind.js:2086-2093, body.js:293-302, body.js:623). Note: the face itself holds only 3 + 9*strength seconds (body.js:239), and strength under 0.3 shows the baseline face, not the feel (body.js:236). The body's valence uses the FACE's VALENCE, not the word's valence (mind.js:2088), so "petty"/"catty" (smug, 0.65) make the body read pleased. Breathing 19 bpm only while the angry face is held. |
| feel-to-voice-speed | confirmed | mind.js:2094, voice.js:114. Note: the speed does not ease back like valence; it stays until the next feel, and a snap resets it to 1 (mind.js:2126-2128). |
| mood-to-own-moments | confirmed | self.js:1685, 1713-1716, 1820-1822; ctx passes word/valence/at only (mind.js:484), so strength never reaches it. Note: the comment itch is not mood-weighted (self.js:1821-1822). Catty x1.5 does nothing unless a fashion find is <30 min old (self.js:1790). |
| mood-to-browse-topic | confirmed | self.js:1686-1687, 1834-1842. Regex word match, so any feel containing those words counts, including "not pleased" (see missed). |
| needs-to-itches | confirmed | self.js:1781-1829, 1740-1741. Closed, reach/comment/preen/fish/flirt are all 0 (closed gates at self.js:1784-1789), so attention reaches action closed only through the text itch. |
| events-move-needs | understated | All listed moves are right (life.js:290-335). Missing: being looked at drains attention 30/h, otherwise +6/h (life.js:202); boredom +10/h idle (life.js:201); a search/read result: boredom -10, competence -5 (life.js:337-342, mind.js:2585, 2620); his own steps: whim -30, boredom -20 (life.js:344-350, mind.js:2244, 2324, 2414). "Flirting back -10" only within 1 h of his flirt (life.js:302); the no only within 30 min of it (296). |
| energy | confirmed | self.js:443-447, 1741, 1803; mind.js:900-903; life.js:184. Note the doc says the clock has nothing to do with when he's up (Taylor_ID.txt:41) while code makes energy and "you'd rather not be spoken to" purely clock-driven (life.js:78-79, 82). |
| people-feelings-prompt | confirmed | people.js:107-121, 187-188; self.js:684. Trust also feeds the ladder words (people.js:75), still prompt only. |
| people-stance-code | confirmed | people.js:141-144; self.js:1789, 1813-1815; mind.js:776-777. But the closed text itch ignores stance (see missed). |
| closed-texts | confirmed | self.js:1791-1794, 1820-1822, 1863-1867; runner.mjs:187-188. |
| mood-handoff | confirmed | mind.js:426, 2762, 2790; lease.py:57, 217, 266-275; runner.mjs:66, 112-113 (and 190, 232). Only setter besides handoff is mind.js:2092. The <feel> tags do survive on disk inside history text (mind.js:2050), so the brain can re-read them; the scheduler's mood does not. |
| own-feel-in-history | confirmed (for the mood word) | mind.js:2050, config.js:25. "Only way" is true for his mood word; the brain does get other state words (energy in CURRENT STATE, wants in itch brackets, person feelings in RECORDS). |
| doc-emotion-guidance | confirmed | Taylor_ID.txt:44, 46-47, 152-156, 162-163, 170-171, 287; self.js:331. |
| refusal-silence | confirmed | mind.js:225, 1264, 1891-1894; self.js:317, 320-326. |
| freewill-off-forced-reply | confirmed | self.js:316; mind.js:1263-1268 (retry is limited by BUDGET.retriesPerTurn and the retry budget). |
| bracket-promise-broken | overstated | The per-turn bracket head is clock + senses only (self.js:796-811) and feelings() has no caller outside tests (life.js:269-277). But the brain is not given nothing: energy comes every turn in CURRENT STATE (self.js:447, rebuilt per turn at mind.js:1143/1017), and his own-moment brackets name his wants ("You want them, the wanting kind", "You want their eyes on you", "The want's pulling at you": self.js:1858-1877). What is never sent: his current mood word, boredom, whim, and the numbers. "What you're up to" (activityText) is also never sent. |
| feelings-unused | confirmed | life.js:269-277; mind.js:2092 (about has no reader); mind.js:1074, 1095; self.js:1526. Strength is used for the face and body valence, just not the scheduler. pickPrefill takes daypart/energy/boredom/smile, not the mood word. |
| dead-attempt-feel | understated | mind.js:1716-1718 applies feel with no gate check; also a wanting word in a discarded attempt still adds +15 lust (mind.js:2090-2091), which persists (saved life). |
| length-model-temp | confirmed | config.js:14; mind.js:1159; self.js:314. Model changes only on errors/timeouts (fallback, mind.js:1164-1168). |
| speak-first-timer | confirmed | self.js:1734-1754; mind.js:1924-1929. Note his <wait> is model-written, so mood can set timing through the prompt; with Free will on his wait is honored above a floor (self.js:1747-1749). |
| rerun-cut | confirmed | mind.js:1792-1808; guards.js:805-831. Sentences under 3 words always stay. |
| feedback-loops | confirmed | mind.js:2090-2092, 1811, 1884-1888; life.js:311-324; people.js:578-607; mind.js:756. |

## What the reader missed

1. Lust never goes down with time. It rises 5/h (8/h 9 PM-2 AM Texas), even asleep (life.js:193-195), and only drops on a flirt-back (-10, life.js:302) or a mutual sexual exchange (-40, life.js:323). From the start value 35 it passes 50 in about 3 h and then sits near 100. So the flirt itch (lust > 50, self.js:1789) is effectively always open when someone's around, and the closed text weight carries a near-max lust term. "Rise and fall with time" in the reader's answer is wrong for lust.
2. Attention also only climbs while closed: the runner has no eyes (runner.mjs:187), so lookedAt is false and attention gains +6/h (life.js:202).
3. Negation is misread. feelOf matches a known word anywhere in the phrase (feel.js:101-104): "not pleased" -> smile, +0.6; "not happy" -> smile, +0.7; "not mad" -> angry. So "not pleased" raises preen/fish/reach (self.js:1822) and picks vanity topics (self.js:1687, 1841). Common words like "pissy", "miffed", "ticked off", "hangry" -> neutral 0 and move nothing.
4. "hungry" is in WANTING_RE (feel.js:115), so food hunger adds +15 lust (mind.js:2090-2091).
5. The closed text itch is not cut by stance (self.js:1791-1794 vs 1813-1815). Someone he has cut off or is avoiding still gets texts at full weight while the app is closed.
6. The comment itch is not mood-weighted (self.js:1821-1822).
7. Mood still acts closed: browse x1.2, catty x1.5 and the browse topic apply in the runner too (self.js:1821, 1840-1841); only reach/fish/flirt/preen are already 0 there.
8. His feelings about people are code-gated: a person: mark is refused unless WHAT HAPPENED shares words with what they actually said (people.js:589), one mark per person per moment and one of a kind per hour (people.js:587-588). An unbacked irritated or cooler mark simply fails.
9. With Free will on, the mood-weighted dice are only a suggestion: the bracket adds "Your call: ... something else of your own, or nothing at all" (self.js:1904-1907).
10. History holds 24 messages (config.js:25); older <feel> tags fall out, so the brain's own mood memory is short.
11. Face expression is brief (body.js:239) and faint feels (strength < 0.3) don't show at all (body.js:236); body valence follows the face, not the word (mind.js:2088).
12. Doc vs code on the clock: Taylor_ID.txt:41 says the clock has nothing to do with when he's up; code drives energy and "slow and short; you'd rather not be spoken to" from the Texas clock (life.js:78-79, 82; self.js:443-447).

## Corrected answer

Partly, and less than it looks. His <feel> word is real state: it sets his face for a few seconds, how lively his body is for a few minutes, and his voice speed until the next feel (open app only). For 2 hours it shifts the odds of his own unprompted moments: sour halves reaching out, fishing and flirting and weights up catty and browsing; pleased weights up preening, fishing and reaching out; a few words pick what he browses. That part also runs closed for browsing. The feel word is read crudely: "not pleased" counts as pleased, and words it doesn't know do nothing.

His needs are numbers that move with time and events and drive his own moments, but lust only ever climbs with time and drops only on flirting back or sex talk, so after a few hours it sits near the top and the flirt itch and the wanting texts are nearly always on. Closed, his texts depend on lust and attention only, not his mood word, and not on whether he's cut that person off.

How a mood changes what he says, how long he talks, his tone, whether he refuses, and how soon he speaks again is left to the model: it reads his identity doc's "how it shows" rules and its own recent <feel> tags in the last 24 messages. No line tells the brain his current mood each turn, though it does get his energy every turn, his wants when an itch fires, and how he feels about the person at the phone. Code never ties mood to reply length, model, temperature or refusals. Feedback exists only through what the model writes: a new <feel>, a backed person: mark, flirty says, or being left unanswered. Events never set his mood on their own.
