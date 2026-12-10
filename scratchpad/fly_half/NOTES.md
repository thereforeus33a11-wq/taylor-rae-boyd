# fly_half: status (fix round 2)

Not built, on purpose. The half-open fly was NOT drawn on the current art, and no images were made here.
This is a deliberate hold, not a broken build: there are no views, rig, sheet, Drive JPEGs or MEASURE.md
in this folder because nothing should be measured or published from it yet.

Reason: a blind review found Taylor's full-body art can read as under 18. On that body, styling that parts
the jeans at the crotch draws the eye to the groin, whatever margin is kept above the hairline. The reviewer
and the builder agree on this.

Current canon (unchanged, reviewed): ../fly_closed/final/clothed_{front,hisleft,hisright,back}.png,
with its rig, sheet and Drive JPEGs in ../fly_closed/.

Order before any open or half-open fly comes back:
1. A separate task, in its own output folder: deterministic edits in the same cel style so the full body
   clearly reads as a 22-year-old man (adult face and head-to-body ratio, stronger jaw and neck, adult hand
   and shoulder scale).
2. Run the blind full-body adult review again on that version.
3. Only if it passes, revisit fly styling on that new base, using the fly_closed tools, masks and proof steps.

Round 2 housekeeping:
- The empty _r1_backup/ folder was removed.
- _r2_backup/NOTES.md holds the round-1 copy of this file (the only file replaced). Nothing downstream
  needed rebuilding.
- The old open-fly canon was not opened, measured or cropped.
