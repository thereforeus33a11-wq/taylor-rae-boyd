# Request to the canon pass (CANON_PLAN.md): data his sight of himself reads

From: the lead, for DECISIONS FH. Design: `rig2/life/SELF_SIGHT.md` (SS), §3.3, §3.4, §3.7, §4.2, §4.4.
All items are data written from pieces the cut already makes. No image call, no new art, no read of any excluded file,
and nothing here changes an R2 gate: the A11 measures are taken only from A11 art that has passed its own read.

## Changes

1. **A11 genital states, measures as data** (in `rig2.json`'s `genital` block, per state and per view, when each state's
   art passes): length and girth in mm (via `scales`), rest angle against the pelvis in degrees, and a short list of the
   features the art shows (for example the head's shape, a foreskin's position, veins when full), each as a word id. Self-
   sight words only what this list names (SS §3.7).

1b. **A13 clothed bulge parts, word ids as data:** each bulge option part (one per jeans and state, WV2 §3.2) carries a
    word id for what it draws ("bulge", "tented", with its side when it leans), and the shirt nipple-impression part
    (where drawn) carries one too, so self-sight's clothed rows name exactly the drawn part (SS §3.3).

2. **Art notes as words** (in the anchor table, A1): one skin-tone phrase for his skin as painted; the extent and shape
   of his pubic and underarm hair as painted; both checked at owner look-over O1. Self-sight uses these phrases and
   nothing else for those rows (SS §3.4).

3. **A25 room set:** the mirror's bottom edge height `yMm` (E 200 mm; measured as cut) and its frame mask, for the
   plane-mirror geometry (SS §4.2).

4. **Description cards** for every approved piece of him he can open, A11 states included (canon front, side and back,
   B1, each A11 genital-state piece, outfit sheets, expression and other sheets of him):
   `{v, md5, phash, title, view, crop, stack (item ids and options), pose: "rest", channels (as painted; rest unless the
   piece is a state), genital: {state, scrot}, face: {family, s}, look, zoneMask (md5 of the piece's registered zone
   mask)}` (SS §4.4, the same schema), written by code from the cut's own records when the piece is approved, stored with
   the art registry (`canon/registry/`). `genital` and `face` come from the cut's records for that piece, so an A11
   partial piece's card says partial. Cards are text; they hold no pixels and are written without opening any image;
   `phash` is SS §4.4's perceptual hash, computed by the registry tool with the same formula as the phone's matcher
   when the piece is registered (hashing reads the image's own pixels locally; nothing is sent). **The lead's batch:** cards for the existing canon pieces and the older files of him, written
   from their build notes with the same writer and validator.

5. **Tattoo anchors** (A2) and **window regions** (WV2 request item 3) carry their `touchmap.json` region ids, so words
   and touch name the same place.

## Tests that show it's done

- `validate_rig2.mjs` refuses a passed A11 state with no measures or feature list, and refuses a feature word id not in
  `words_self.json`.
- Every approved piece of him in the registry has a card, A11 states included; a card's stack matches the piece's
  recorded layer list; each A11 piece's card gives its own genital-state words through `selfView` (SS §10.3 test 6).
- Every A13 bulge part has a word id in `words_self.json`.
- `room.json`'s mirror has `yMm`; SS §10.3 test 5 passes on it.
