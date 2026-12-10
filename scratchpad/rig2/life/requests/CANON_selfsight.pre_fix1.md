# Request to the canon pass (CANON_PLAN.md): data his sight of himself reads

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS), §3.4, §3.7, §4.2, §4.4.
All items are data written from pieces the cut already makes. No image call, no new art, no read of any excluded file,
and nothing here changes an R2 gate: the A11 measures are taken only from A11 art that has passed its own read.

## Changes

1. **A11 genital states, measures as data** (in `rig2.json`'s `genital` block, per state and per view, when each state's
   art passes): length and girth in mm (via `scales`), rest angle against the pelvis in degrees, and a short list of the
   features the art shows (for example the head's shape, a foreskin's position, veins when full), each as a word id. Self-
   sight words only what this list names (SS §3.7).

2. **Art notes as words** (in the anchor table, A1): one skin-tone phrase for his skin as painted; the extent and shape
   of his pubic and underarm hair as painted; both checked at owner look-over O1. Self-sight uses these phrases and
   nothing else for those rows (SS §3.4).

3. **A25 room set:** the mirror's bottom edge height `yMm` (E 200 mm; measured as cut) and its frame mask, for the
   plane-mirror geometry (SS §4.2).

4. **Description cards** for every finished sheet or piece of him he can open (canon front, side, back, B1, outfit
   sheets): `{md5, title, view, stack (item ids and options), pose: "rest", look}`, written by code from the cut's own
   records when the piece is approved, stored with the art registry (`canon/registry/`). Cards are text; they hold no
   pixels and are written without opening any image (SS §4.4).

5. **Tattoo anchors** (A2) and **window regions** (WV2 request item 3) carry their `touchmap.json` region ids, so words
   and touch name the same place.

## Tests that show it's done

- `validate_rig2.mjs` refuses a passed A11 state with no measures or feature list, and refuses a feature word id not in
  `words_self.json`.
- Every approved piece of him in the registry has a card; a card's stack matches the piece's recorded layer list.
- `room.json`'s mirror has `yMm`; SS §10.3 test 5 passes on it.
