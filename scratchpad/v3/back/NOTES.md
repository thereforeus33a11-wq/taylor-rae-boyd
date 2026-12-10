# Back view v3a (review fixes, v3b pass): head level, neck kept, detailed piercings

Input: `fly_closed/final/clothed_back.png` (read only). Output: `back_v3a.png` (md5 8b10389b...), 1664x2496.
Previous version: `back_v3a_prefix.png` (+ `back_v3a_prefix_info.json`, `NOTES_prefix.md`, `head_2x_prefix.png`, `full_thumb_prefix.png`).
Tool: `v3/tools/back.py` (+ `v3/tools/replate.py`). Re-running `python3 v3/tools/back.py` reproduces the file byte for byte (checked).
The old scaled/shifted run is kept as `v3/tools/back_v3a_scaled.py` for reference only.
Sheets: `head_2x.png`, `neck_4x.png`, `full_thumb.png` (base on the left, new on the right).

## What changed from the previous version
The previous version also enlarged the head (x1.106), moved it down 47 px and pulled the neck, choker and upper back
down 27-50 px. That erased the neck: the choker became a flat bar on the shoulder line. All of that is gone.

Now:
- **Roll only.** The head keeps the base size and position. It is rolled 12.75 deg about the nape/choker-top centre (818, 466).
- **Nape taper.** In the nape columns the roll eases to zero between rows 392 and 434, so the nape hair tips stay on the
  base neck. The neck, its sides, its drawn hair shadow, the choker with its curved ends, the tee strap and the
  shoulder line are the base pixels, on their base rows (choker band x 762-878: no change except where the moved
  outer hair tips sit beside it).
- **Background re-plate.** The base has a soft glow (about 5 levels lighter within ~15 px of every outline). When the
  head moves, the old glow stays behind as a ghost of the old silhouette. A band around the old and new head outline is
  rebuilt: clean local background + the base's own glow profile laid around the new outlines + the image's own mottle,
  feathered into the kept pixels (and matched to the kept background by the nape). The ghost upper right of the head
  (x 890-1060, y 60-330) is gone in a levels stretch.
- Helix ball (#5) re-made as the black stud at its rolled spot (668.6, 339.5), 8.7 px (base size).
- Long strand: as before (eases to plumb below his left lobe hoop), but it now keeps its base length below the moved ear.

## Checks
- Lobe hoops: base 43.8 px apart in height (about 11.6 deg). Now his left is 4.3 px lower than his right over 218 px.
  The front has his left 3.2 px lower, so the two views match within about 1 px.
- Edges (99th-percentile gradient, new vs base): his-left ear 505 vs 489, his-right ear 513 vs 512, nape 448 vs 467;
  at 4x the same order. No ghosting, doubled strands or halos seen at 4-8x.
- Pixels changed outside the head/background band: only the strand path and tail (x 633-739, y 466-588). The body,
  tee, arms and everything below y 590 are byte-identical to the base.

## Still open
- The back shoulders sit about 10-18 px higher than on the front and the back neck is wider (109 vs 95 px). These are
  base drawing differences; changing them means warping the body, which is what broke the neck last time. Not done.
- The back head sits about 33-42 px higher than the front's head rows. That is the base drawing; it was left as is.
