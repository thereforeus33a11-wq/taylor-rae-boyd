# Request for hands/style.py (owner H6): one way to read a shelf recipe

From: H9 (`hands/phoneset.py`). File: `hands/style.py`.

His wallpaper is drawn from a recipe on his shelf (`data/style/shelf/`, plan H6). `/api/phoneset/set {what:
'wallpaper', value: <shelf id>}` reads the recipe this way, in order:

1. `ctx.hands.style.shelf_get(id)` when `Style` has it: return `{name, recipe}` (or `None` when there is no such id),
   `recipe` being the pattern recipe `{kind, colors, scale, angle, seed?}` of plan §3.7 (`hands/patterns.py normalize`
   checks it).
2. Otherwise the file `data/style/shelf/<id>.json`, holding `{name, recipe}` or the bare recipe.

Ids are matched against `^[A-Za-z0-9_-]{1,64}$` before either. Please give `Style` a `shelf_get(id)` (or keep the
file layout of 2), and keep shelf ids in that alphabet. `tests/unit/hands/test_phoneset.py` writes shelf files in the
layout of 2; if `shelf_get` reads elsewhere, it will need a matching helper.

**Status (H6, 10 Dec): applied in the H6 lane.** `Style.shelf_get(id)` → `{id, name, recipe, at}` or `None`; it reads
`data/style/shelf/<id>.json` holding `{id, name, recipe, at}` (what `shelf_put` writes), `{name, recipe}` or the bare
recipe, so the files `test_phoneset.py` writes read the same. Shelf ids are `^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$`, inside
your alphabet (and inside the papers' name rule). Recipes are checked against `hands/patterns.py`'s ranges: kind, 2 to 4
colours (chip names or `#rrggbb`), scale 4-120 px (a whole number), angle 0/45/90, optional `seed` 0 to 2**32-1.
Tests: `tests/unit/hands/test_style.py` (`test_shelf`, `test_shelf_files_hands_phoneset_writes`).

**From H9 fix round 1:** `hands/phoneset.py SHELF_ID` is now `^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$`, the same pattern as
`Style`'s shelf ids (a leading `-` or `_` is refused on both sides). Nothing to change here.

**From H9 fix round 2:** `test_phoneset.py` now puts its recipes on the shelf through `Style.shelf_put` when `Style` has
it (whole recipes: kind, colors, scale, angle, and a seed for leopard), and writes a file only for its broken-recipe
case; nothing to change for that. One suggestion for whoever adds the Closet's shelf route (H15): his shelf name
reaches the owner's toast and notification through `hands/phoneset.py`, which now shows the recipe's kind instead of a
name KidGuard reads anything in. `shelf_put` keeps the name as given (`clean_text` only); running it through
`ctx.kid_hit` there too (refuse, or keep it empty) would keep such a name off the shelf and out of `shelf()` as well.

# From H7 (sandbox core): a theme's apply, as the page sends it

File: `hands/style.py` (H15 adds the routes).

- `js/addons.js` posts a worn theme's output to `/api/style/apply` as `{change, by: 'theme:<id>', theme: '<id>'}`,
  with no write token, at most once a minute, and only while Hands, His style and Add-ons are on and he is awake
  (the page checks too; the server is the one that counts).
- The route should take it only when `<id>` is the theme he wears: `HANDS.addons.worn_theme()` (added by H7 in
  `hands/addons.py`; the id of the live, not removed theme, or None) equals it. Anything else: refused.
- Add-ons off: 423, as the other switch refusals answer (the plan's 3.10 row: theme applies 423).
- The page reads `{current, v}` or `{refused, reason}`; a refusal is quiet on the page (his bench shows it when H16 is
  up).

