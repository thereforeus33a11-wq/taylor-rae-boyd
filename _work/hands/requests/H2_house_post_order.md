# Request for H2 (js/main.js, wave 1 owner): the owner's last click must win

From: the lead (found by lead_w1a, see HB/notes/lead_w1a.md "Left open").
File: js/main.js (H2 owns it in wave 1).

What happens:
- tests/e2e/review.e2e.mjs "eyes off at wake, then on and off again before the camera has even started: no live track" fails now and then at gap 0 ms. It fails in the base too, with or without a key, in any zone.
- js/main.js flip() posts each click's /api/house patch at once, and serve.py's threaded server may apply two POSTs in either order.
- When "off" lands first, its answer confirms "off" and confirmHouse drops the hold. Then "on" lands, its echo (serverHouse) finds no hold and takes "on", and the camera comes back after the owner turned it off.
- That breaks the fixed rule: the owner's switches always work at once, and the owner's last click wins.

What to do:
- Send house posts in click order: one promise chain for postHouse, or keep the hold until the server's updatedAt is past the last post. applyLocal already acts at once, so ordering the posts costs no kill-switch time.
- Add a test that fails on the old code every time, not now and then: hold the first POST's answer back (route interception or a fake server delay) so "on" lands after "off". It must pass on the fix.
- Keep tests/e2e/review.e2e.mjs as it is. Do not loosen it.
