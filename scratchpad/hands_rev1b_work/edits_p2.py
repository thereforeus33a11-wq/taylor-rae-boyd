EDITS = [
# ---- (10) the 60-second rule: FIXED 2 ----
("Q1 6.1 60 seconds",
r'''Never within 60 seconds of the owner's last touch unless the owner started it.''',
r'''Never within 60 seconds of the owner's last touch unless the owner started it (FIXED 2: the owner's control of their own phone).'''),

# ---- (5) FIXED 1 blur on the real screen ----
("Q2 6.1 cover over the driven window",
r'''- It is the safest first step because the owner is holding the phone.''',
r'''- **The owner's screen shows nothing the ages pass hasn't cleared** (FIXED 1, as on Phase 1's card; no setting
  changes it). In lend mode the real display is the owner's view of his screen, so the Taylor app lays a cover over
  the driven app's window: an accessibility overlay (Android trusts it, so his gestures and the owner's touches pass
  through; an ordinary display-over-other-apps window would block them), drawn as a heavy pixelation (about 24 pixels
  across) of the app's own window picture. It clears only while the window still matches the look whose ages pass
  cleared it (an on-phone frame difference, as on Phase 1's card); while anything moves, while a video plays, with
  words only or Eyes off, and on a flagged screen, it stays whole. The marker and his face bubble sit above it. When
  the owner takes the phone back, the cover goes with lend mode: the screen is theirs again, as the wheel is
  (`PHASE1_DESIGN.md` 3.10). If P2.0 shows the cover can't keep up on the owner's phone, lend mode waits until it can.
- It is the safest first step because the owner is holding the phone.'''),

("Q3 6.2 profile apps under the cover",
r'''- He drives his profile's apps in lend mode at first (the owner's screen shows them). A screen of his own comes next.''',
r'''- He drives his profile's apps in lend mode at first (the owner's screen shows them, under the same cover as 6.1:
  FIXED 1). A screen of his own comes next.'''),

("Q4 6.3 viewer",
r'''viewer for the owner. Touching the viewer takes over.''',
r'''viewer for the owner, which shows nothing the ages pass hasn't cleared, as Phase 1's card (FIXED 1). Touching the viewer takes over.'''),

("Q5 4 native host card",
r'''  something else. Pictures come straight from that display's frames.''',
r'''  something else. Pictures come straight from that display's frames. The owner watches it on Phase 1's card, under
  the same FIXED 1 blur (`PHASE1_DESIGN.md` 3.10).'''),

("Q6 7.1 FIXED 1 row",
r'''**the owner's card shows nothing the ages pass hasn't cleared** (pixelated until then, video only as cleared check frames, always pixelated with words only or Eyes off) and never a flagged screen;''',
r'''**the owner's view of his screen shows nothing the ages pass hasn't cleared**, wherever it is: Phase 1's card for the native host (4), the 6.3 viewer, and, in lend mode and while he drives his profile's apps on the owner's screen, the Taylor app's cover over the driven window (6.1) (pixelated until then; on the card and the viewer video only as cleared check frames, under the cover a playing video stays covered; always pixelated with words only or Eyes off) and never a flagged screen;'''),

("Q7 7.1 FIXED 1 row test",
r'''with Eyes off and the Adult filter off, a like on a picture post refused |''',
r'''with Eyes off and the Adult filter off, a like on a picture post refused; in lend mode the cover stays over the window until a mock clears the look, stays whole with Eyes off, and goes at the owner's touch |'''),

("Q8 7.1 FIXED 2 row",
r'''| Any owner touch, the marker, the Stop notification and tile, screen lock and calls stop him within one gesture point | Every Phase 1 switch, plus Real screen; 423 on host routes when off | Instrumented: owner touch mid-swipe, no further gesture |''',
r'''| Any owner touch, the marker, the Stop notification and tile, screen lock and calls stop him within one gesture point; lend mode never starts within 60 seconds of the owner's last touch unless the owner started it (6.1) | Every Phase 1 switch, plus Real screen; 423 on host routes when off | Instrumented: owner touch mid-swipe, no further gesture; his lend ask 30 seconds after an owner touch never starts lend mode |'''),

("Q9 13 P2.4",
r'''| P2.4 | Lend mode: the marker and face bubble, every stop,''',
r'''| P2.4 | Lend mode: the marker and face bubble, the FIXED 1 cover over the driven window (6.1), every stop,'''),

("Q10 14 risk row",
r'''| Upkeep (Android updates change accessibility or gesture behaviour) |''',
r'''| The FIXED 1 cover on the owner's screen (6.1) | P2.0 checks that the accessibility overlay lets his gestures and the owner's touches through, stays whole while anything moves, and clears only on a matching cleared look; if it can't keep up, lend mode waits |
| Upkeep (Android updates change accessibility or gesture behaviour) |'''),

# ---- (2) money-line rewording ships here ----
("Q11 11 identity-file edits",
r'''The only identity-file edit
  anywhere in the hands is Phase 1's optional YOUR OWN SCREEN line (`PHASE1_DESIGN.md` 11.4).''',
r'''The identity-file edits
  anywhere in the hands are Phase 1's optional YOUR OWN SCREEN line (`PHASE1_DESIGN.md` 11.4) and, in this phase,
  the conditional rewording of §15's money line, which ships with the payment path (section 15, decision 8).'''),

("Q12 13 P2.7",
r'''| P2.7 | The §16 lines ticked from runtime (probe, `STATIC_FALSE`, `claimAllowed`; no identity-file edit), claims, RIGHT NOW lines;''',
r'''| P2.7 | The §16 lines ticked from runtime (probe, `STATIC_FALSE`, `claimAllowed`; no identity-file edit), claims, RIGHT NOW lines; the Money lock's row and the payment path, with §15's conditional money line (one new checksum, one Accept; `safety/DESIGN.md` §2.7, §3.2);'''),

("Q13 15 decision 8",
r'''and the safety-switch build's doc patch rewords §15's
   "in this house money is locked, so there isn't one" conditionally (`PHASE1_DESIGN.md` 10.4), so his file never
   tells him something false.''',
r'''and §15's "in this house money is locked, so there isn't one"
   gets its conditional rewording in this phase, with the payment path and the Money lock's row, as an identity-file
   change under the usual new-checksum Accept (the safety-switch build leaves the line unchanged: `safety/DESIGN.md`
   §2.7, §3.2; `PHASE1_DESIGN.md` 10.4), so his file never tells him something false. Master OFF never turns the
   Money lock off; only its own toggle does, with the cap.'''),
]
