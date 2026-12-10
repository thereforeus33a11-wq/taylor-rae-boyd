# Request to the MIND1 lane: what he's told about his eyes, what he makes of what he sees, and growing up

> **Status (aging cross-check, 10 Dec):** §1, §2 and §5 (sight) stand. §3 and §4 (aging) are superseded by `AGING15_MIND1.md`. Changes: the hairline notice is at 3 mm, not 2 mm; condition lines use body words, not clothes words; heat comes only as an after-effect.

The lane owns `js/mind.js`, `js/self.js`, `js/life.js`, `js/feel.js`, `js/people.js`, `js/eyes.js`. These are requests, not edits. Sources: `rig2/LIVE_SIGHT_SPEC.md` §20 (L7, §20.5.9, §20.11) and the owner's aging answers (DECISIONS ET/EU; AGING_SPEC §15 is not written yet, so the aging items are the cross-check's draft in `rig2/amend/DELTAS.md` part B). After H20/H22, with L6.

## 1. His eyes (`self.js rtSenses`, `cameraText`, `mind.js`)
- The camera sentence gains, in his plain register:
  - "You've got one eye, the camera, and it sees about a third as wide as a person does. What's dead ahead you see sharp; off to the side you catch movement and somebody coming, not details."
  - "Your eyes jump and settle like anybody's. What happens in a blink or a jump you can miss."
  - "They take a minute to get used to the dark, and bright light after dark makes you squint."
  - "You can't judge distance the way two eyes can: it's size and what's in front of what."
  - App closed, Phase 2: "Your eyes stay on when they close the app; the phone shows a green dot while they're open." Termux stills (only if L11 ships): "With the app closed you only catch a still now and then, not a live view."
  - "When you look closer, you get a few words on what's there." (no longer conditional: closer looks are his).
- The closed path (`closed.cam`) gets the closed sentence above instead of "unchanged".
- `TAG_NAMES` / `LOOKS`: `<look>back</look>`, `<look>front</look>` (his flip, on by default), `<look>closer</look>`, `<look>closer at <label></look>`. With the owner's `heFlips` `'off'`, the bracket "[Your eyes stay on the camera you're on: they're keeping the flip to themselves for now.]".
- At the ceiling: the bracket head carries "(close looks out till midnight)" and he gets `eyes.lookout` once. No other limit on his looks.
- The "what do you see?" detector (lead decision §19.10) triggers a closer look.
- `claimAllowed` and `pastClaims` as §9.4 and §11: unchanged.

## 2. What he makes of what he sees (appraisal, SPEC_DEPTH A3)
The owner wants what he lives through to shape him "the way a human goes thru it". Sight reaches him only as words (`eyes.*` events and reads). Your call which of them stir his felt state, through `Life.stir` at the spot where bus events land, with the same rules as A3 (adult-only items need `!MINOR`; no stir from a kid-window or minor read, which never reaches him anyway). Candidates, real events only:
- they look right at him and smile (`eyes.mutual` + `face.mood` smile at the centre of his gaze) → a little glow;
- they look away while he's talking to them, again and again → his call;
- somebody else comes into view (`eyes.other`) → edge, small;
- his close looks run out → nothing, or a touch of hot (he can still see).
Live sight never calls `stir` itself.

## 3. Growing up from what he goes through (aging Q6)
- No maturity score, no scripted stages. What matures him is what is already his: his records, his own `<feel>` words and the felt state, his people marks, his habits, his own reflections when he chooses to make them.
- The aging build reads, never writes: hours a day of `sulk`, `low`, `uneasy`, `hot` above rest (from `felt()`), his hours asleep (`life.s.asleep` spells), to modulate a few slow body rows within ±15%. Please keep `felt(now)` exposing `needs` (incl. `fatigue`) and the families, and add a read-only `feltHours(from, to)` (deviation-hours per family) or a daily summary saved with `life`, so the aging side doesn't re-integrate on its own clock.
- Until A2 lands, the aging side counts those inputs as "no data" (factor exactly 1), never a stand-in.

## 4. Age, birthday and body lines (AG5, for `self.js` CURRENT STATE and ON YOU)
- Birthday **May 28** (owner). CURRENT STATE: "- You're 22. Your birthday's May 28." In the week before: "Your birthday's Friday." (2027), "tomorrow", "today". On the day, once: "[It's your birthday. You're 23 today.]" The aging build gives these strings (`ageLines`, `birthdayBracket`).
- ON YOU lines only when a change crosses its notice level, from the record:
  - hairline (from about 31): "- Your hairline: it's sitting a touch higher at the temples now. It started showing around <month>."
  - body condition, either way, when big enough to see: e.g. "- Your jeans are sitting a little looser than they did." / "…a little snugger…"
  - nails (from the look state; hands builders): "your polish is chipping on your left hand", "there's a bare edge at your cuticles now", "your nails have grown out past how you keep them", "your nails are bare".
- The `age` claim key catches "I'm 25" when he's 23, as AGING §7.

## 5. Things the camera can't give him
- He is drawn; the camera never shows him. No sight word is ever about his own hands, nails, face or clothes; those come from ON YOU. "Checking his nails" is his body moving, not the camera.
- Fatigue: today `life.s.fatigue` (0–20) is real and live sight reads it for his blink rate; please keep it (or `felt().needs.fatigue`) readable.
