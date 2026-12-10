# Request for H7 (add-on host, wave 1) and H16 (workshop, wave 2): `api.garment()` and `api.print()` proposals, and two patterns

From: the lead, for the maker lane (MK = `rig2/life/MAKER_SPEC.md`; BUILD_ORDER tier 0 row 19; DECISIONS FG).
Files: `addon/host.js`, `js/addons.js`, `hands/addons.py` (H7 → H16 / H19); `space/patterns/` (H16).
Status: neither has merged (merges.log); H7 is queued in w1b, H16 is wave 2. This can ride inside them.

Why (MK §2.3 T4, §3.2 "Add-ons", §6.3 "Hands slice 1", §7 H7/H16 row):
- His add-ons are his own code. The maker lets an add-on help him design clothes ("crop anything", a stud row), but
  only as a **proposal**: it never writes his closet and never touches his body. He keeps or drops what it proposes at
  his sewing table (M4).
- Adding the two calls later would reopen `addon/host.js` and `js/addons.js` after H29.

What to do:
1. **`api.garment(def)`** in the add-on API (host side H7, page side H7/H19):
   - takes a plain object (the maker's garment definition, `gdef`, MK §3.3; about 3 KB typical, MK §3.13);
   - the host checks only that it is JSON-safe and within the host's existing message limit, then hands it to the page as a proposal event
     `{type: 'proposal', kind: 'garment', from: <add-on id>, def}`;
   - the page keeps his proposals until he keeps or drops them and, once the maker's sewing table exists (M4, after
     H29), shows them under **Start → from an add-on's proposal** (MK §3.2). Until M4 exists the proposal is kept and
     nothing else happens;
   - returns `{ok: true, id}`, or `{ok: false, why}` in plain words.
2. **`api.print(recipe)`**: the same path for a print recipe (the pattern maker's format, which already saves a recipe
   to his shelf), proposed as `kind: 'print'`. It goes to his shelf as a proposal he can keep or drop; it never calls
   any picture service (pictures are the printed route, M6, after slice 2's E1).
3. **Neither call** writes any file, makes a network call, or reaches the server except through the existing shelf
   save he does himself. They obey everything the host already does: Pause and Stop, Hands and Add-ons off, held,
   KidGuard on the names and words inside them (joined text, HS1 §3.11), the add-on's own limits.
4. **Two patterns in the book** (H16, `space/patterns/`, each under 2 KB with plain comments, like the others):
   - **crop anything**: takes a top's definition and a length, proposes the cropped copy through `api.garment`;
   - **stud row**: takes a line (neckline, hem, waistband) and a spacing, proposes the stud detail through
     `api.garment`.
   With the maker off they still run in Try and show their proposal as text; nothing else happens.

Test that shows it's done:
- H7's host tests: `api.garment` with a valid object → one proposal event with that def; past the message limit or non-JSON-safe →
  `{ok: false, why}`, no event; paused or Add-ons off → no event; a KidGuard stub marker in a name → the stop outcome;
  no file written and no network call (spy);
- `api.print` the same, `kind: 'print'`;
- H16's `workshop.browser.mjs`: copy "crop anything", Try → its proposal shows as text; "stud row" likewise.

When it can land: inside H7 (wave 1) and H16 (wave 2). If either merges first, the missing half becomes a post-H29
follow-up with M4 (BUILD_ORDER row 31, about d11).
