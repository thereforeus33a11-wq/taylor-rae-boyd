# Request for H12 (hands/screen.py) and the slice 2 package that adds a post's Send: more weighty moves in hands/motor.py

From: the lead (lead_w1b; H4's verifier should-fix, HB/notes/H4.md).
File: hands/motor.py, `WEIGHTY` and `is_weighty(label)` (H4 built it; no package holds it now).

What is there:
- `WEIGHTY = ('apply', 'set as wallpaper', 'run', 'save', 'put up')`: a tap on a label that is, or starts with, one of
  these gets `hesitation()` (0.5 to 2 s times his pace) before it.

What design 3.6 also counts as weighty, and is not in WEIGHTY:
- leaving a long page (a back move, or a link away, from a page he has scrolled a good way down or that holds many
  words);
- a post's Send (slice 2: posting is not in slice 1).

What to do:
- H12, when it plans a back move or a link away: decide in screen.py when a page counts as long (for example, scrolled
  past one viewport, or more words than one screenful), and pass `weighty=True` to the plan for that move
  (`plan_back` / `plan_tap` take the hesitation the same way through `hesitation(True, pace, rng)`). If the motor needs a
  helper for it, add `is_weighty_leave(scrolled_px, viewport_h, words)` to hands/motor.py with a test in
  tests/unit/hands/test_motor.py.
- The slice 2 package that adds posting: add 'send' (and 'post', if the button says so) to `WEIGHTY`, with a test.
- Leave the five labels there now as they are.

Why: design 3.6, Hesitation: "0.5 to 2 s before anything weighty: leaving a long page, Save in the Closet, Set as
wallpaper, Run or Put up in the workshop, a post's Send". The moves that need the other two land later; adding them
now would test nothing.
