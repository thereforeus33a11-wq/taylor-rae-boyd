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
