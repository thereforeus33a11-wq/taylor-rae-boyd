# rig2.json, format version 1

The rig file of ARTICULATION_SPEC §4.9 (and CANON_PLAN §3.2 M1, §8.1). The renderer (R5) reads it; the canon cut writes it with `canon_tools/rig2_write.py`. `rig2.schema.json` is the structure; §3 below lists the cross-reference rules the two validators (`validate_rig2.py`, `validate_rig2.mjs`) apply, with the same error codes in both.

Names: bones are ARTICULATION_SPEC §2.14's (§2 below). Channels (z-switches, variants, map drives, `pArt`) are R0's ids from `js/rig2/limits.json` (`channels[].id` and `derived[].id`): camelCase joint and motion with `_L`/`_R` (`elbowFlex_R`, `shoulderAbd_L`, `fingerMCP_index_L`, `forearmSup_R`, `hipFlex_L`), `AU<n>_L/_R` on the face, and named physiology (`flush`, `tears`). The validators read the names from limits.json when it is present (never a copy) and otherwise check only that a name is well formed.

Coordinates: pixels, x right, y down. "Frame" = a view's 1× picture (the front's is the nude base's frame). "Page" = a 2048² atlas page. Angles in degrees. Depth in mm, + toward the viewer. "His right" (`_R`) is image left in the front view; "his left" (`_L`) is image right (spec §13).

## 1. Top level

| Key | What |
|---|---|
| `format`, `version` | `"rig2"`, `1` |
| `stage` | `"test"` (a schema-true test cut: face block and landmarks may be partial) or `"final"` (the canon cut: §3 rule F applies) |
| `tile`, `pageSize` | 32 and 2048, fixed |
| `skeleton` | `{name: "rig2-body-53", sides: {...}}`: the bone naming of §2 |
| `scales` | `bodyPxPerMm` (1.5 on the front), `facePxPerMm`, `D` |
| `views` | per view (`front`, `side_r`, `side_l`, `back`, `tq_l`, `tq_r`, `seated`, `lying`, `walk`): `frame [w,h]`, `base` (a name in `bases`: the picture its rest composite must reproduce), `bg [r,g,b]`, optional `rowMap` (anchor rows) and `pArt` (rest channel values, keyed by R0 channel id) |
| `bases` | name → `{file, md5}`: every base picture pieces were cut from (nude base 1×, face 2×, ...) |
| `bones` | §2 |
| `pages` | §5 |
| `garments` | §6 |
| `pieces` | §4 |
| `variants` | painted view swaps (spec §4.6): `channel`, `at` (an angle, or a `[lo, hi]` band), `hysteresis`, `fadeMs` (60–100), `pieces`, optional `replaces`, `pose` |
| `maps` | fade-in maps: `piece`, `drive` (an expression, §7; result clamped to 0..1 = opacity) |
| `face` | `landmarks` (spec §2.2), `lidSplines` (per eye: `upper`, `lower` rest points), `lipColumns`, `tmj {R, L}`, `depthMap` (a piece id), `labiomentalFold`, `outerIrisVerticals {R, L}`, `eyes` (live-sight hand-off, CANON_PLAN §8.2: `centre`, `iris`, `irisDiameterPx`, `kNew` per eye), `stencils` (R5, optional: `eye_L`, `eye_R`, `mouth` → `{upper, lower}` spline names, the region between them; §4 spline names). Each landmark is one of three forms: a point `[x, y]`; 2 or more points in order `[[x, y], ...]` (a short set, or a path); or `{L, R}` with exactly the keys L and/or R (at least one), each a point or points. Spec §2.2 rows such as "L brow" (3 points) and "Nasolabial fold path" use the list and sided forms. Which row takes which form is W0b's readiness check (`landmarks_required.json`), not the schema's. Every number in every form must be finite. |
| `viewSwitches` | (R5, optional) `[{id, view, from (default front), channel, at, hysteresis, fadeMs 60–100, dir, when}]`: swap to another painted view (a three-quarter head, ...) past a channel angle with hysteresis, faded over fadeMs |

## 2. Bones

Each bone: `id`, `parent` (null only for `pelvis`), `kind` (`body`, `secondary`, `deformer`), `pivot [x,y]` (front frame; `pivots` per other view), `rest` (DOF name → rest angle of the art from anatomical zero), `restLean` (0 unless the side view shows one), `length` (px as drawn), and for secondary links `secondary {lengthMm, hz, zeta}`.

The 53 `body` bones are exactly spec §2.14's, with these names (`canon_tools/skeleton.py` and `skeleton.mjs` hold the one list):

- trunk: `pelvis` (root), `lumbar`←pelvis, `chest`←lumbar, `neckLow`←chest, `head`←neckLow
- per arm, suffix `_R` / `_L`: `clav`←chest, `upperArm`←clav, `forearm`←upperArm, `hand`←forearm, `palmArch`←hand, `index1..3` and `middle1..3` (1←hand, 2←1, 3←2), `ring1..3` and `little1..3` (1←palmArch), `thumb1..3` (1←hand)
- per leg: `thigh`←pelvis, `shin`←thigh, `foot`←shin, `toes`←foot

`deformer` bones may carry (R5, optional) `drive` (a §7 expression of channels: the deformer's amount), `axis [x, y]` (the direction it moves or stretches along) and `scale [along, across]` at amount 1. Only deformer bones may.

`secondary` bones (hair strands, ear hoops, buckle, navel ring, hems, straps) and `deformer` bones (the 4 breath deformers `breathBelly`, `breathRibs`, `breathChest`, `breathClav`) are named `<parentBodyBone>.<name>` or `<name>_R/_L`, and their parent chain must reach a body bone.

## 3. Rules (both validators, same codes)

Every finding is `{code, path, msg}`. A file passes with zero findings.

| Code | Rule |
|---|---|
| `E_SHAPE` | a required key is missing or has the wrong type (the schema's structure, including the path patterns and the array caps of §8); a number that is not finite; a file that is not strict JSON (NaN, Infinity, ...: one finding at path `''`) |
| `E_DUP_ID` | an id repeats anywhere across bones, pages, garments, pieces, variants, maps and viewSwitches (ids are unique across all of them) |
| `E_SKELETON` | the body bones are not exactly the 53 of §2, or one has the wrong parent; (with limits.json) a bone its `levels` name is not a spec bone |
| `E_BONE_PARENT` | a parent is unknown, a chain loops, or a secondary/deformer chain does not reach a body bone |
| `E_VIEW` | a piece's, page's or bone pivot's view is not in `views`; a view's base is not in `bases`; a `pArt` key or a view switch channel is not well formed; a view with no pieces; a view switch to an unknown view or to its own view |
| `E_BONE_REF` | a piece's `bone`, a skin bone or an overlap joint is not a bone |
| `E_PAGE_REF` | a piece's page or a garment's page is not in `pages` |
| `E_RECT` | `rect` leaves its page; `frameRect` leaves its view frame; or rect size ≠ frameRect size × `texScale` |
| `E_RECT_OVERLAP` | two rects on one page, each grown by the 2 px gutter, intersect |
| `E_MESH` | odd or mismatched `v`/`uv` lengths; `tri` not a multiple of 3; an index out of range; a repeated triangle (same three vertices); a triangle without (x1−x0)(y2−y0) − (x2−x0)(y1−y0) > 0 (zero area or the wrong winding); `strip`/`lattice` without `cols × rows` = vertex count; a vertex outside `frameRect` (0.5 px tolerance) |
| `E_UV` | a uv outside the piece's `rect` (0.5 px tolerance) |
| `E_SKIN` | `j`/`w` not 2 per vertex; an index out of `skin.bones`; weights not summing to 1 (±0.001); a weight on an unused slot; the piece's own `bone` not in `skin.bones` |
| `E_SKIN_JOINT` | a vertex's two bones are not parent and child (a second bone only at a joint overlap) |
| `E_Z_DUP` | two pieces of one view share a base `z` |
| `E_Z_SWITCH` | a switch `z` equals the piece's own z or another piece's base z in that view; two pieces in one view switch to the same z; `channel` not well formed (a switch's form itself is E_SHAPE, §4) |
| `E_GARMENT` | an `outfit` piece without a known garment; a non-outfit piece with one; a `state` the garment lacks; a page's garment, `offNeeds` or `wornWith` naming an unknown garment; a garment in its own `offNeeds` or `wornWith`, or on a cycle through either |
| `E_PAGE_LOAD` | an outfit piece on a page not loaded by its garment; a `worn` page that is not an `outfit` page of that garment; a non-outfit piece on an outfit page; a garment's page list not matching the pages loaded for it; a piece on a page loaded for another view (a page's view is its load's `view`, else `front`); a page whose `view` differs from its load's |
| `E_FACE_PAGE` | a texScale 2 piece off a face page, a texScale 1 piece on one, or a second face page |
| `E_HIDDEN` | a `hidden`, `map` or `variant` piece with `restVisible` not false |
| `E_OVERLAP` | an overlap's `pastPx` under its `minPx` (default 6 px at 1×) |
| `E_VARIANT` | a variant names an unknown piece; a piece names an unknown variant; a band with lo ≥ hi; a bad channel name; a variant whose `replaces` holds one of its own pieces |
| `E_MAP` | a map, or `face.depthMap`, names an unknown piece; a map's piece is not of kind `map`; `rides` naming the piece itself, on a piece that is not a map, or naming a piece that is not a lattice; a `rides` link that starts a piece's place on a pin/rides cycle (see E_PIN) |
| `E_FORMULA` | a map drive, deformer drive or `when` does not parse under §7 (including its length and nesting caps), or reads a channel name that is not well formed; a `when` that reads no channel at all ("needs a channel": a constant never changes) |
| `E_PIVOT` | a bone pivot more than one frame outside its view's frame (x outside [−W, 2W] or y outside [−H, 2H]) |
| `E_FACE` | a `clip` stencil the face block lacks; a `spline` (or a stencil's spline) naming no face spline points; a spline-bound piece without a strip mesh |
| `E_PIN` | a pin with both or neither of `vertex` and `u`; pinned to an unknown piece or to itself; a vertex the target lacks; a `u` pin on a piece that is not a strip; a cycle through pin and `rides` links together (A pinned to B pinned to A; forehead pinned to foreheadLines, which rides forehead; or longer): each piece on the cycle is reported at the link it starts, E_PIN at its `pin`, E_MAP at its `rides`. The cycle graph leaves out pin and rides links that are already invalid (their own E_PIN or E_MAP), so such a rig fails anyway, and its cycle shows once the link is fixed |
| `E_DEFORMER` | `drive`, `axis` or `scale` on a bone that is not a deformer; a zero axis |
| `E_BASE` | a piece's `base.name` is not in `bases` |
| `E_BASE_STALE` | a piece's `base.md5` differs from `bases[name].md5` (the piece was cut from an older base) |
| `E_CHANNEL` | (with limits.json) a channel named by a z-switch (`channel` or `when`), variant, map or deformer drive, view switch or `pArt` is not one of its channels or derived quantities |
| `E_FINAL` | stage `final` and the face block, a view's `pArt`, an eye entry or a body bone's `rest` is missing |
| `E_FILE` | (with files) a page file is missing, outside the rig folder after resolving links (also a base file that exists there), or its md5 or decoded md5 differs; a page that is not a PNG, or not 2048² 8-bit RGBA non-interlaced (read from the IHDR before anything is inflated), or that does not decode |
| `E_TILE` | (with files) a tile md5 differs from the page's pixels, or a tile marked null is not empty |
| `E_PIECE_MD5` | (with files) a piece's md5 differs from its rect's RGBA bytes on its page |

## 4. Pieces

| Key | What |
|---|---|
| `id`, `view`, `kind` | kind: `skin`, `face`, `hidden` (painted, invisible at rest), `outfit`, `metal`, `hair`, `map`, `variant` |
| `bone` | the bone it rides |
| `garment`, `state` | outfit pieces only |
| `variant` | the variant it belongs to, if any |
| `z`, `zSwitch` | draw slot, back to front. A switch is one of two exclusive forms (anything else is E_SHAPE "when and channel/at/hysteresis are exclusive"): a channel switch `{z, channel, at, hysteresis, dir?}` draws at `z` while `channel` > `at` + `hysteresis` (or < `at` − `hysteresis` with `dir: "below"`), back to the base z once past the other side, keeping the last state in between; a condition switch `{z, when, dir?}` (R5) draws at `z` while the §7 condition `when` is not 0 (the fang over the lower lip: `AU22_L > 0.4 or AU18_L > 0.4 or (AU17_L > 0.6 and AU24_L > 0)`), and must read at least one channel. Never a fade (spec §4.3) |
| `depth`, `rest`, `restVisible` | depth mm; rest angles where the piece differs from its bone; false = transparent in the rest composite |
| `page`, `rect`, `frameRect`, `texScale` | where its pixels are (page px), where they sit at rest (frame px), 2 for the face, 1 for the body |
| `mesh` | `type` (`strip`, `lattice`, `skinned`), `cols`/`rows` for strip and lattice, flat `v` (frame px), flat `uv` (page px), flat `tri` (each with (x1−x0)(y2−y0) − (x2−x0)(y1−y0) > 0 in frame px) |
| `skin` | `bones` (names), flat `j` and `w`, 2 per vertex (`-1`/0 for an unused slot) |
| `overlaps` | `[{joint, pastPx, minPx}]`: how far the piece is painted past each joint pivot (spec §4.1.3) |
| `clip` | (R5, optional) `{stencil: eye_L / eye_R / mouth, invert}`: drawn only inside that face stencil |
| `pin` | (R5, optional) `{piece, vertex}` or `{piece, u}`: rides one vertex of another piece, or the point at `u` (0..1) along a strip (the brow stud at 0.8 of his left brow strip; the nose hoop on a nostril vertex) |
| `spline` | (R5, optional) binds a strip piece to the face block: `lidUpper_R` → `lidSplines.R.upper`, `lidLower_L` → `lidSplines.L.lower`, `lip<Name>` → `lipColumns.<name>` (`lipUpperInner` → `upperInner`) |
| `rides` | (R5, optional) a map piece riding its region's lattice: the id of a lattice piece |
| `base` | `{name, md5}` of the base it was cut from |
| `md5` | of the RGBA bytes in `rect` on its page (row-major) |

## 5. Pages and tiles

- Every page is 2048 × 2048 PNG RGBA, cut into a 64 × 64 grid of 32 px tiles. `tiles.md5[i]` is the md5 of tile i's RGBA bytes (row-major tile order, row-major bytes), `null` for an all-zero tile. `md5` is the PNG file's; `rgbaMd5` the decoded bytes'.
- `kind`: `body`, `face` (one page; face pieces at 2×), `outfit` (one or more per garment), `view` (later views).
- `load`: `"always"` (body and face pages of the front), `{worn: <garment>}` (front outfit pages: loaded only while that garment is worn), `{view: <view>}` (loaded only while that view is drawn), `{worn: <garment>, view: <view>}` (a garment's pages for a later view: loaded only while it is worn and that view is drawn). `"always"` and `{worn}` pages are front pages.
- Memory (R5; `atlas2.budget`): a view in steady state holds at most 96 MB of pages on the RGBA fallback and 24 MB with ETC2. During a view swap, the incoming view's pages load while the outgoing view's are still resident, and the outgoing pages are freed as soon as the incoming view's first frame is drawn; the two together stay within 128 MB RGBA / 32 MB ETC2. The always (front body and face) pages stay resident in every view.
- Packing: each piece's rect sits inside its own cell; cells start on the 32 px grid and keep a ≥ 2 px transparent gutter, so bilinear sampling never bleeds between pieces.
- `etc2` (optional): the ETC2 file of the page and its md5, where built.

## 6. Garments

`id`, `outfit` (`canon` or `temp`), `layer` (OUTFIT_SPEC §4: 1 socks, 2 boots, 3 jeans, 4 belt, 5 bandeau, 6 straps, 7 accessories), `pages`, `states` (first = default), `offNeeds` (must be off first: jeans need belt and boots), `wornWith` (straps need the bandeau). Garment pieces ride the same bones as the skin under them (spec §4.7); nothing is baked into skin.

## 7. Expressions (map drives, deformer drives, z-switch and view-switch conditions)

```
expr   := or
or     := and ('or' and)*
and    := not ('and' not)*
not    := 'not' not | cmp
cmp    := sum (('<' | '<=' | '>' | '>=' | '==' | '!=') sum)?
sum    := term (('+' | '-') term)*
term   := unary (('*' | '/') unary)*
unary  := '-' unary | atom
atom   := number | channel | func '(' expr (',' expr)* ')' | '(' expr ')'
channel:= [A-Za-z_][A-Za-z0-9_]* ('.' [A-Za-z_][A-Za-z0-9_]*)*   (not and, or, not, true, false)
func   := min (2+ args) | max (2+) | clamp (3) | abs (1) | smoothstep (3) | step (2)
```

- `true` and `false` are the constants 1 and 0. They, `and`, `or` and `not` are reserved: never channel names, anywhere a channel is named (a z-switch `channel`, a variant, a view switch, a `pArt` key). So `when: 'true'` reads no channel and is E_FORMULA "needs a channel".
- Comparisons and `and`/`or`/`not` give 0 or 1. `x / 0` gives 0. A missing channel reads 0.
- A map's opacity is the drive clamped to 0..1; a condition is on when it is not 0.
- Caps, the same in both languages: at most 512 characters and 32 levels of nesting (parentheses, function calls, unary minus, `not`), so no expression can exhaust a stack.

Examples: `clamp(elbowFlex_R / 145, 0, 1)`; `jawGap > 5 and not (AU22_L > 0.4 or AU18_L > 0.4)`.

## 8. Paths and sizes

- Third-party tools: a JSON Schema validator alone accepts out-of-range numbers such as `1e999` (read as Infinity) and some JSON readers accept NaN. Read rig2.json with a strict reader (`validate_rig2.loads` / `validate_path`, `parseRig` / `validatePath` in JS) or check every number is finite.

- A page `file` matches `^pages/[A-Za-z0-9_.-]+\.png$`; a base `file` matches `^bases/[A-Za-z0-9_.-]+\.png$`, both under the rig folder. The validators also resolve links and refuse anything that lands outside the folder (E_FILE).
- Array caps (E_SHAPE, checked before any item is read): `mesh.tri` ≤ 600 000 entries (200 000 triangles), `mesh.v` and `mesh.uv` ≤ 400 000 (200 000 vertices), `skin.j` and `skin.w` ≤ 400 000.

## 9. R5 items not in v1

Kept out of v1 on purpose; R5 adds them as new optional fields when it builds them:

- strap slide limits (the straps' 3% stretch, then slide along the shoulder slope, spec §4.7);
- hair-to-shoulder-cap collision (spec §4.8, §2.17);
- tear and saliva paths (spec §4.2 physiology: animated sprites on paths).
