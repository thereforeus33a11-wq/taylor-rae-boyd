import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
head, sep, tail = s.partition('## 20. Owner answers')
assert sep
t = sep + tail
R = []
def rep(old, new):
    global t
    n = t.count(old)
    assert n == 1, (n, old[:80])
    t = t.replace(old, new)

# F2 camClosed move
rep("A one-time move turns a stored `'off'` to `'on'` at L5 install, with a log line, because the owner answered \"No\" to open-only; after that it is the owner's to set. |",
    "A one-time move turns a stored `'off'` to `'on'`, with a log line, because the owner answered \"No\" to open-only; after that it is the owner's to set. The move runs with L10 (the Phase 2 camera service), or with L11 if lead item 2 says yes. It does **not** run at L5: today `camClosed` `'on'` starts the Termux pickup still (`alive/senses.py camera()`), which writes the picture to `data/tmp` and deletes it, the very question of lead item 2. |")

# F8 IOR
rep("| The side he just left (inhibition of return, as §7.2) | ×0.5 for 10 s | ×0.5 for 10 s |",
    "| The side he just left (inhibition of return; longer than §7.2's 1.5 s because a flip turns his whole view. A design value against ping-pong, tuned in L9, not a measured human figure) | ×0.5 for 10 s | ×0.5 for 10 s |")
# F9 talking cause
rep("| The owner talking (ears `speech.start` until `speech.end`) | +0.5 once it has gone on 1.5 s | — |",
    "| Talking heard (ears `speech.start` until `speech.end`; usually the owner, but the ears don't tell voices apart) | +0.5 once it has gone on 1.5 s | — |")
rep("the same, plus the real cause: \"(they started talking to you)\", \"(they touched the screen)\", \"(nothing new back there)\"",
    "the same, plus the real cause: \"(you heard talking)\", \"(they touched the screen)\", \"(nothing new back there)\"")
# F16 felt dependency
rep("- The life values are read through `life.felt(now)` (MIND1's, read only; `needs`, `curious`, `fatigue`). Nothing in `life.js` is changed by live sight.",
    "- The life values are read through `life.felt(now)` (MIND1's, read only; `needs`, `curious`, `fatigue`). Nothing in `life.js` is changed by live sight.\n- `felt()` arrives with MIND1's depth build (SPEC_DEPTH A2). Until it is in the tree, the injected `felt()` returns nothing and those rows add 0: no stand-in numbers.")

# F3 person arrival
rep("- When somebody new comes into view on either camera (a new face, or a new `person` box), a read cropped to that person runs once for that arrival (§19.2).",
    "- When somebody new comes into view on either camera (a new face, or a new `person` box), a read cropped to that person runs once for that arrival (§19.2).\n  - A new face is §4.5's arrival (the scaled arrive count).\n  - The detector has no tracker, so a `person` box counts as an arrival only when it is seen on 2 detector runs in a row **and** no person box (and no face) was within 10° of it in the last 30 s (the place keying of §7.2 and §20.2.2). A person who stays in view, or steps out and back within 30 s, is not read again; a box flickering between runs is not a new person.")

# F1 floor
rep("- **Venice floor:** no look and no read while the balance reading is under 5 USD, or under the owner's `hands.balanceFloorCents` if that is higher. It uses the spend meter's own balance reading (`alive/spend.py`, the \"floor\" path).",
    "- **Venice floor:** no look and no read while the balance reading is under 5 USD, or under the owner's `hands.balanceFloorCents` if that is higher. It uses the spend meter's own balance reading (`alive/spend.py`, the \"floor\" path), with two changes for the `sight` lane, because this floor is a fixed line, not a Safety item:\n  - it holds whatever the Hourly cost breaker and the Safety master are set to. Today the meter takes no balance reading and applies no floor while the breaker is off (`balance_wanted()` and `gate()` return early on `page_cap() is None`); for `sight`, `balance_wanted()` is true whenever the lane was used since the last reading;\n  - with no good reading (none in the last 30 minutes, `balance()` is `None`), no look or read is made until one comes. Today's floor lets calls through on an unreadable balance.")

# F11 server-side drop and resume
rep("- **Pause:** the same `stopNow(\"pause\")`.",
    "- **Pause:** the same `stopNow(\"pause\")`. When Pause lifts, his eyes reopen on his camera if the eyes switch is on.\n- **On the server too:** `/api/livesight/read` checks the eyes switch, Pause, Stop and the kid window again when the answer comes back, and drops it (nothing to him, nothing to the senses log) if any of them changed while it was in flight.")

# F10 one-time permission
rep("- Setup tells the owner to pick **While using the app** for the camera. \"Only this time\" lapses soon after leaving the app, and \"All the time\" doesn't exist for the camera (STUDY_SIGHT A2.2).",
    "- Setup tells the owner to pick **While using the app** for the camera. \"Only this time\" keeps working only until his service stops (a Stop, a restart or a reboot), and is asked again after that ([Android: one-time permissions](https://developer.android.com/training/permissions/requesting#one-time)); \"All the time\" doesn't exist for the camera (STUDY_SIGHT A2.2).")

# F13 L11 crop size
rep("Make a 1024 px JPEG in memory for a read.", "Make a JPEG of at most 768 px on its long side in memory for a read (the size §20.2.4's cost figures assume).")

# F4 tiers
rep("| **Warm** | thermal status MODERATE, or battery ≥ 40 °C | as Idle | rates halved, object detector off |\n| **Hot** | thermal status SEVERE, or battery ≥ 43 °C | his chosen camera, lowest rate | face 1 Hz only |\n| **Too hot** | thermal status CRITICAL, or battery ≥ 45 °C | **off** until below 40 °C | none. He is told: \"the phone's too hot; your eyes went dark till it cools\". |",
    "| **Warm** | thermal status MODERATE, or battery ≥ 41 °C (today's \"running hot\" line, `alive/senses.py`) | as Idle | rates halved, object detector off |\n| **Hot** | thermal status SEVERE, or battery ≥ 44 °C (today's \"really hot\") | his chosen camera, lowest rate | face 1 Hz only |\n| **Too hot** | thermal status CRITICAL, or battery ≥ 46 °C | **off** until thermal status is below SEVERE **and** the battery is under 38 °C (today's \"cooled down\") | none. He is told: \"the phone's too hot; your eyes went dark till it cools\". |")
rep("- Thermal status comes from `PowerManager.getCurrentThermalStatus()` (Phase 2, read at most once a second), and battery temperature from `termux-battery-status` (Termux era).",
    "- Thermal status comes from `PowerManager.getCurrentThermalStatus()` (Phase 2, read at most once a second). Battery temperature comes from the sticky `ACTION_BATTERY_CHANGED` broadcast's `EXTRA_TEMPERATURE` (Phase 2) or `termux-battery-status` (Termux era). The readings are real; the degree thresholds are design values matched to today's heat sense so his words and his tier agree, and L9 checks them on his phone.\n- **When more than one row fits,** the first in this order wins: eyes off, Pause or Stop; Too hot; Asleep; Dark or covered; Hot; Very low; Warm; Low; Charging and cool; Closed, screen off; Closed, screen on; then the open-app tiers of §10.2.\n- **Asleep replaces §10.2's Rest for sleep.** Rest keeps only its quiet-hours case (quiet hours and no face for 2 min); while he sleeps, open or closed, his eyes are shut and the camera is closed.")

# F5 Rest tier text
rep("- At the Rest tier (1 Hz), his holds stretch to a second or more, as drowsy eyes do. That fits him dozing.\n- It is how he is, not a fault to hide.",
    "- At the Rest tier (1 Hz, quiet hours with nobody in view), what he takes in is sampled once a second. His gaze itself is still R4's generator, stepped from real time, so it doesn't stretch or slow; only his intake is coarser. Focus (§20.2.2) still works: 1.5 s of dwell is two samples.\n- Asleep, his eyes are shut and the camera is closed (§20.4.3); nothing visual comes in, as §9.2 says.")

# F6 blink window
rep("Frames captured while `lid ≥ 0.8` (about 100–150 ms of each blink) are not processed: a blink loses what happened while the lids were shut.",
    "Frames captured while `lid ≥ 0.8` are not processed: a blink loses what happened while the lids were shut. On §5.11's shape (close 75 ms accelerating, hold 0–50 ms, open 150 ms with a fast start) that is roughly 25–75 ms of a normal blink and more for a tired one, shorter than the 100–150 ms a person's pupil is covered. The loss follows his drawn lids, so what is lost is what the owner sees him miss; whether the threshold should be lower (the lid over the pupil) is an L9 check against R4's lid curve.")

# F15 intro
rep("The human limits below make it real. Every one of them only **takes away** from what he is told. None adds anything the camera didn't see (§9.1 stands).",
    "The human limits below make it real. The limits on what reaches him (field, zones, jumps, blinks, light, depth) only **take away** from what he is told. The attention changes (focus, habituation by zone) change where he looks and what he reads closer, never what a look shows. Nothing adds anything the camera didn't see (§9.1 stands).")

# F12 blank feed
rep("- Exactly zero variance across a frame is the phone's Camera access switch, or a camera fault. It is never read as dark (§20.3).\n- A real dark room always has sensor noise.",
    "- Exactly zero variance across a frame, while the light sensor reads 5 lux or more, is the phone's Camera access switch, or a camera fault. It is never read as dark (§20.3).\n- A dark room usually shows sensor noise, but a phone's own noise reduction can flatten a fully dark frame to one value. So a zero-variance frame with the light sensor under 5 lux, or with no light reading, is read as dark, not as the switch. [Phone]: L9 row 19 checks what this phone gives with the switch off in a lit room and with the lens covered in a dark one.")
rep("10. **Blank feed:** a zero-variance frame gives \"camera access is off on the phone\", never \"dark\"; a noisy black frame gives dark.",
    "10. **Blank feed:** a zero-variance frame with light ≥ 5 lux gives \"camera access is off on the phone\", never \"dark\"; a noisy black frame gives dark; a zero-variance frame under 5 lux, or with no light reading, gives dark.")
# F7 honesty test
rep("12. **Honesty (the whole set):** for 500 random scenes, what he's told with the human limits on is a subset of what he's told with them off, and both are a subset of the tracker results (§9.1). The limits only take away.",
    "12. **Honesty (the whole set):** for 500 random scenes, every fact he's told is in the tracker results or a read (§9.1), with the human limits on and off. For the same attention target and the same frames, the detail told about each thing with the limits on (zones, jump and blink gating, light, depth words) is no more than with them off. Attention changes (focus, habituation by zone) are compared by where he looked, not by what he was told, because they move his eyes.")
# F1 test
rep("   - the floor at max(500, owner's floor) stops reads;",
    "   - the floor at max(500, owner's floor) stops reads, with the Hourly cost breaker on and with it off;\n   - with no balance reading in the last 30 minutes, no read is made, and a reading is asked for;")
# F11 test
rep("  - a read in flight is cancelled on Stop;",
    "  - a read in flight is cancelled on Stop, and the server drops an answer that comes back after Pause, Stop, eyes off or a kid window;")
# F3 test
rep("   - ADULT gives only \"somebody else came into view\".",
    "   - ADULT gives only \"somebody else came into view\";\n   - a `person` box that flickers between detector runs, or one that stays in view for 10 minutes, makes one read, not one per run.")
# F14 owner text
rep("\"It's live. While his eyes are on, the phone looks at the camera picture 4 to 12 times a second, more when something's going on,",
    "\"It's live. While his eyes are on and the app is open, the phone looks at the camera picture 4 to 12 times a second, more when something's going on (once a second in your quiet hours with nobody in view, and less with the app closed and the screen off, to spare the battery),")
rep("With the app closed, it stays live once the new Android app has its camera service (Android's green dot shows the whole time); before that, through Termux, it can only be the odd still picture.\"",
    "When he's asleep his eyes are shut, like anyone's. With the app closed, it stays live once the new Android app has its camera service (Android's green dot shows the whole time; whether it keeps going with the phone locked is still being decided). Before that, through Termux, it can at most be the odd still picture.\"")
open(p, 'w', encoding='utf-8').write(head + t)
print('applied')
