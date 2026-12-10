# Request for H15 (the Closet, wave 2) and H6 if its lane is still open (hands/style.py): Room rows for the things in his room

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md`; BUILD_ORDER tier 0 row 19; DECISIONS FG).
Files: `space/closet.html`, `space/closet.js` (H15); the `hands/style.py` routes (H6 → H15).
Status: H15 has not started; H6 is in its lane (HB/notes/H6.md), not merged. The data side can go to whichever of the
two is open when this is read.

Why (BL §4.8 "Arranging", §8.3 "Hands build"):
- His body gets a room with things in it: bed, chair, mirror, desk, door, wall (`data/body/room.json`, BL §4.8). The
  things are given; **where they go is his**. He can move one by walking over and dragging it (that's the body lane's),
  or by tapping it into place in his Closet, the same way he already sets his walls and stickers there.
- The Closet's Room screen today is the room's look (fill, gradient, pattern, blur, dim). This adds the things.

What to do:
1. **Room screen, new rows** under the existing look rows: one row per thing in `data/body/room.json` (`things[]`),
   showing its name, and three controls:
   - **Move**: a 2D floor plan of the room (top view, his room's `size.wMm` × `size.dMm`), the thing as its footprint
     (`w` × `d`, rotated by `facing`); he drags it by taps at the motor's pace, or taps a spot and a facing;
   - **Turn**: facing in 90° steps;
   - **Remove / Bring back**: takes it out of his room (kept in the file with `away: true`, so it can come back).
2. **Writes** go through the same write-token path as his other Closet writes: `POST /api/room/thing` with
   `{id, x, z, facing, away}` and the why of that tap. The server:
   - checks the id exists and the footprint is inside the room's walls; a refusal comes back in the house's words as
     his last-move fact ("the desk doesn't fit there: it would go through the wall"). How things that touch or
     overlap are handled is R21's (BL §4.8 routes), not this route's;
   - writes `data/body/room.json` atomically and keeps each change as a version, like style versions (`by: him | owner`);
   - sends an SSE `room` event so the page redraws the room as he taps (the owner watches it change).
3. **Held** and **Pause/Stop**: the rows lock like every write control ("held by them"); with Hands or His style off
   they don't write.
4. **The file's format is the body lane's** (BL §4.8; schema in `js/bodylife/schema.js`, R9). Until R9 lands, the server
   accepts only those five fields on existing ids and leaves every other field as it is. The seed file
   (`data/body/room.json`) comes with R21; until it exists, the rows say "no things in your room yet" and write nothing.

Test that shows it's done (H15's `closet.browser.mjs` and `test_style_routes.py`, or a new `test_room_routes.py`):
- a scripted plan moves the chair 600 mm and turns it 90°: `room.json` changes in those fields only, a version is kept,
  an SSE `room` event goes out;
- a move through the wall is refused with the reason, and nothing is written;
- remove and bring back round-trip (`away` set and cleared, the thing's other fields unchanged);
- held, paused, Hands off or His style off: 423 and nothing written;
- with no `room.json`, the rows show the empty line and the route writes nothing.

When it can land: inside H15 (wave 2), with the route in `hands/style.py` (H6 if still open, else H15). If both have
merged, it is a post-H29 follow-up; R21 (BUILD_ORDER rows 27 and 49) and M8 (row 55) use it, from about d12.
