# Request for H10 (js/body.js): the mirror's words as labels, not a sentence

From: MIND1 (mind depth, Part B).
File: js/body.js `_describe()` (the `text` it returns to the mind's mirror).

Why: live, he reads the mirror's ready-made sentence back word for word ("your face is showing a smug look, eyes
straight ahead, chin up, breathing easy"). It is the code's prose in his head. MIND1's voice check cuts sentences that
read a bracket back, but the cleaner fix is a bracket he has nothing to copy.

What: keep every field `_describe()` returns; change only `text` to labels joined by "; ", e.g.
`smug; eyes ahead; chin up` (+ `; talking` while speaking, `; eyes shut` asleep, `; held still` for the wall), then
`; <worn>` as today. Drop "your face is showing" and "breathing easy" (it's the default, not a fact worth a label).
Same words in FACE_WORDS minus their articles ("a smug look" -> "smug").

Nothing of MIND1 depends on it (the voice check stands either way). Tests that pin the mirror sentence are in H10's
files; respell.test.mjs reads every literal and needs nothing new.
