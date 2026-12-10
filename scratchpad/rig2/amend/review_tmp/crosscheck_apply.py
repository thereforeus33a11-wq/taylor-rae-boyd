import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
head, sep, tail = s.partition('## 20. Owner answers')
assert sep
t = sep + tail
def rep(old, new):
    global t
    n = t.count(old)
    assert n == 1, (n, old[:90])
    t = t.replace(old, new)

# X1 blank feed vs dark room (20.3 against 20.5.6 / fix 13)
rep("- **If the phone's own Camera access switch is off**, every frame is blank, exactly black with no noise. That is read as \"camera access is off on the phone (the switch in quick settings)\", never as darkness, and he is told so. A dark room always has noise, so the two can't be confused (§20.5.6).",
    "- **If the phone's own Camera access switch is off**, every frame is blank, exactly black with no noise. With the light sensor at 5 lux or more that is read as \"camera access is off on the phone (the switch in quick settings)\", never as darkness, and he is told so. Under 5 lux, or with no light reading, a flat black frame is read as dark, because a phone's noise reduction can flatten a fully dark frame too (§20.5.6).")

# X2 + X3 camClosed default and move: both wait for L10 / L11
rep("`camClosed` default on, with the one-time move; the light reading",
    "`camClosed` stays `'off'` by default at L5 and is not moved (its default turns `'on'`, with the one-time move, at L10, or at L11 if lead item 2 says yes: §20.0); the light reading")
rep("| `senses.camClosed` (`serve.py default_senses`) | `'off'` | `'on'`: it is now the owner's switch",
    "| `senses.camClosed` (`serve.py default_senses`) | `'off'` | `'on'` (the default and the one-time move both land with L10, or L11; see the end of this row): it is now the owner's switch")
rep("5. **`camClosed` moved to on once** at L5 install, from the owner's \"No\" to open-only. Confirm.",
    "5. **`camClosed` moved to on once**, from the owner's \"No\" to open-only, when L10 installs (or L11, if item 2 says yes); never at L5 (§20.0, review fix 2). Confirm.")

# X4 SightTick must carry what L0 reads
rep("- per tracker tick, a `SightTick`: `{cam, t, w, h, faces: [{score, iris: 10 points, corners: 4 points, mouth: 2 points, box, blend: {smile, eyesClosed, jawOpen, eyeLook×8}, matrix: 16}], things: [{label, score, box}], motion: [{box, strength}], phoneMoved, light: {lux?, exposureNs?, iso?, mean, variance}, focusM?}`;",
    "- per tracker tick, a `SightTick`: `{cam, t, w, h, faces: [{score?, landmarks: 478 × {x, y, z} (normalized, 4 decimals), blendshapes: {name: score} (the library's full set, its own names), matrix: 16}], things: [{label, score, box}], motion: [{box, strength}], phoneMoved, light: {lux?, exposureNs?, iso?, mean, variance}, focusM?}`. The faces carry exactly what the page's Face Landmarker gives, because L0's `readFace` needs all 478 points (the face box comes from all of them), both iris rings, both corner pairs and the mouth, and per-eye blink and look scores (`eyeBlinkLeft`/`Right`, the eight `eyeLook*`); a reduced set would not let L0 run unchanged. These are numbers: no pixel leaves the native code this way. About 12 KB a face a tick, at most 12 ticks a second;")

# X5 felt() fallback: today's life has real needs, fatigue and sleep
rep("- `felt()` arrives with MIND1's depth build (SPEC_DEPTH A2). Until it is in the tree, the injected `felt()` returns nothing and those rows add 0: no stand-in numbers.",
    "- `felt()` arrives with MIND1's depth build (SPEC_DEPTH A2). Until it is in the tree, the injected reader takes what today's `life.js` already keeps for real: `life.snapshot(now)` for `attention`, `boredom` and `asleep`, and `life.s.fatigue` (0–20) for tiredness. Only `curious` has no counterpart before A2, so its rows add 0: no stand-in numbers.")
rep("    - **tired:** his real fatigue (`life.felt().needs.fatigue`) and his sleep cycle → a higher rate and the tired blink shape (§5.11).",
    "    - **tired:** his real fatigue (`life.felt().needs.fatigue` after SPEC_DEPTH A2; today `life.s.fatigue`, 0–20) and his sleep cycle → a higher rate and the tired blink shape (§5.11).")

# X6 day boundary
rep("A day is his local calendar day by the real clock.",
    "A day is the spend meter's day: the phone's local calendar day (`alive/spend.py _day`, the same midnight as every other lane), so \"after midnight\" and the owner's Settings agree.")

# X7 MediaGate at lock
rep("- Until the lead decides, closed sight runs with the screen on only. At lock, the camera closes and he is told \"your eyes went dark when the phone locked\".",
    "- Until the lead decides, closed sight runs with the screen on only. At lock, the camera closes and he is told \"your eyes went dark when the phone locked\".\n- The Phase 2 FIX round (8eb149e) blanks the page (`MediaGate`, `about:blank`) at once on lock. With item 1 decided, that blanking must follow the same narrowing: at lock it blanks the session window only; the service's web view, which holds his mind, stays, or his mind and sight would end at every lock. On Stop and Pause `MediaGate` stays as built. In the Phase 2 app the page never asks for the camera (`getUserMedia` video); the native code owns it, so the web view's `onPermissionRequest` refuses `VIDEO_CAPTURE` there, which also keeps M1 closed for the camera.")

# X8 memory: words are memory, frames never
rep("- A frame leaves the native code only for a closer look or a safety read:",
    "- **What he keeps is words, like a memory.** The `eyes.*` event summaries and a read's words go into his history and the senses log as every other sense's words do, and his mind can appraise them (§20.11). The 10-minute sight record (§9.4) stays in memory only: it is the claim check's backing, not his memory. No frame, crop, landmark or blendshape is ever written anywhere.\n- A frame leaves the native code only for a closer look or a safety read:")

# X9 seams section before 20.6
rep("### 20.6 Plain answer for the owner: live or snapshots?",
    """### 20.11 Seams with aging, his mind and his body (cross-check, 10 Dec)

**What he sees becomes what he lived.**
- Sight reaches his mind only as words (the `eyes.*` events, the bracket head, a read's words). Those words land in his history like any sense's, and MIND1's appraisal (SPEC_DEPTH A3, `Life.stir`) may move his felt state from them, by MIND1's own rules (a request, §20.7 L7). Live sight never calls `stir` itself.
- What he goes through, and how he takes it, feeds his maturing only through his felt state and his records (AGING_SPEC's owner amendment), never through a sight counter. Seeing a lot doesn't age him; what he makes of what he saw is his.

**What sight costs the phone is not ill health.**
- Sight's battery draw is his living cost, like a person's food. It is shown honestly (Settings → His eyes: battery per tier, §20.4.3), and it never lowers his health or body condition.
- Heat is handled where it happens: the tiers back sight off before the phone gets hot (Warm, Hot, Too hot), and today's heat sense tells him ("running hot"). If the phone does reach thermal SEVERE or worse, that time counts as device strain in his health readings whatever caused it (charging, a game, his eyes), because it is what wears a battery. Sight is never singled out and never counted twice.

**His drawn blink and the vision blink are the same blink.**
- The lid value that drops frames (§20.5.3) is the drawn lid (`gazeNow().lid`), open or closed (stepped headless). The owner sees exactly the blinks that cost him sight.
- Asleep: the drawn lids are shut (ARTICULATION §5.3 anatomical neutral, droop 1; §5.7 dozing) and the camera is closed (§20.4.3). His adapted light level keeps following the light sensor while he sleeps, so waking in a dark room he sees as well as anyone who slept in it, and lights coming on dazzle him (§20.5.5).

**The camera never shows him.**
- He is drawn; no camera sees his body. No sight word, label or read is ever about his own hands, nails, face or clothes. A hand or person the back camera sees is somebody else's, worded as such.
- His nails, hands and clothes reach him from his look state (ON YOU), as now. "Checking his nails" (ARTICULATION §5.7) is an inner target: his eyes go to his drawn hand and nothing from the camera comes in for it.
- He is left-handed (ARTICULATION §13). Live sight has nothing to do with which hand he uses.

### 20.6 Plain answer for the owner: live or snapshots?""")

# X10 the plain answer: the daily-limit place
rep("inside the daily limit you set (25¢ to start).",
    "inside the daily limit you set (25¢ to start, in Settings → His eyes).")

# X11 review note
t = t.rstrip('\n') + """

**Cross-check (10 Dec), fixed in place.** The text before it is `rig2/amend/LIVE_SIGHT_SPEC.pre_crosscheck.md`; the script is `rig2/amend/review_tmp/crosscheck_apply.py`. §0–§19 are unchanged.
1. **§20.3 still said "a dark room always has noise"**, against fix 13 and §20.5.6. Now it follows §20.5.6: a flat frame is the switch only at 5 lux or more.
2. **`camClosed` at L5.** Fix 2 moved the one-time move to L10/L11, but §20.7's L5 row still set the default to `'on'` at L5 (a fresh install would then start today's file-writing pickup still), and §20.9 item 5 still said "at L5 install". Both now wait for L10, or L11.
3. **`SightTick` couldn't feed L0.** §20.4.1 claims L0, L1 and L3 run unchanged on native ticks, but its tick carried 16 points, one `eyesClosed` and a reduced blendshape set. L0's `readFace` needs all 478 landmarks (its face box comes from all of them) and per-eye blink and look scores (`owner.js eyesClosed`, `lookUnits`). The tick now carries the library's full output, numbers only.
4. **`felt()` rows added 0 even where a real value exists today.** `attention`, `boredom`, `asleep` (`life.snapshot`) and `fatigue` (`life.s.fatigue`) are real now; only `curious` waits for SPEC_DEPTH A2.
5. **"His local calendar day"** for the look ceiling disagreed with the spend meter, whose day is the phone's local midnight. Now the phone's day, one midnight for every lane.
6. **The Phase 2 FIX round's `MediaGate` blanks the page at once on lock.** With lead item 1, that would still end his mind and sight at every lock. The blanking narrows with the lock (session window only). The page never asks for the camera in the Phase 2 app.
7. **Words are memory, frames never.** §9.4's "never on disk" is the 10-minute claim record; his history keeps the `eyes.*` words like any sense. Said plainly in §20.4.1, so the senses-log fallback and the fixed line don't read as a contradiction.
8. **Seams with aging, his mind and his body** are written down in the new §20.11: sight feeds maturing only through his appraisals; sight's battery cost is never ill health, and heat strain counts whatever its cause; the vision blink is the drawn blink, and adaptation runs on while he sleeps; the camera never shows him, and his nails and hands come from his look state.
9. **The plain answer** now says where the daily limit is set.

**For the lead (cross-check).**
12. AGING_SPEC has no §15 yet (it ends at §14, last written 05:32). The aging side of these seams, and the aging build's deltas, are drafted from DECISIONS ET/EU in `rig2/amend/DELTAS.md` part B until §15 exists and is reviewed.
"""
open(p, 'w', encoding='utf-8').write(head + t)
print('ok')
