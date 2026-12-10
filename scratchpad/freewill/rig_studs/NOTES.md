# Rig stage: vampire-bite studs (8 Dec 2026)

- Backup of live/ before any edit: `freewill/live_backup_before_rig_studs.tgz` (full tree, 222 entries).
- Audit (`tools/audit.py`, compositor `tools/comp.py` mirrors rig.js composeFace; detector `tools/studs.py`):
  105 composites = 13 face plates at rest + 6 mouths over neutral + 78 mouth x face at full strength + 11 blink
  plates + 3 eye states. Sheets: `before.png`, `after.png` (JSON in `work/before.json`, `work/after.json`).
- Misses before: `plates/smug.png` had no stud on his right (image-left); `closed_smug` inherits it (blink plates have
  alpha 0 over the mouth). After: 0 misses. Image-right stud has the brighter glint in every composite.
- Fix (`tools/fix_smug.py`): smile's image-left stud copied, moved (+2,-2) to plate (104.4,246.0), skin tone matched,
  6.2 px feathered disc. 109 RGB px changed, alpha identical, 256x288 RGBA PNG.
  sha256 old 0ae6280b5af402ba2d40801a53ae72119afc0748e5458e3902b8ed28a3b14ee3 (138,240 B)
  sha256 new 5ab8380b29ccbf3c9ee148b4b06ef5c92060ba52d7e4aa7f8989e911eabb06aa (135,917 B)
  Installed in rig_him/rig/ and taylor/live/rig/ (diff -r identical). Original in `orig/plates/smug.png`.
- Notes renamed snake bite(s) -> vampire bite(s): rig_him/REVIEW.md (3), rig_him/face/NOTES.md (1),
  rig_him/repair/NOTES.md (1); originals in `orig/notes/`. REVIEW.md gained "Fix 3". Prompt logs and prompt-builder
  scripts (rig_him/face/prompts/*.txt, rig_him/tools/prompts*.py) left as the record of what was sent.
- Tests: `sh tests/run.sh` green, 552 (505 node + 47 python). No test pins rig hashes or sizes. No key file, no Venice
  calls, nothing committed.
- Open (code side, not art): at partial mouth strength (rig.js draws visemes at 35-100%) the face's studs and the
  sprite's studs both show faintly. See section 5 of the sheets.
- The zips in phone_swap/zips_final/ still carry the old smug.png until they are rebuilt.
