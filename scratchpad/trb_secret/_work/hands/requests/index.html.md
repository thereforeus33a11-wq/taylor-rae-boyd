# Request for index.html (owners H2 → H27): the caption carries his class

From: H6 (style core). File: `index.html`. For H2 if it still holds the file, else H27.

## What

- The caption element: `<div id="caption" aria-live="polite"></div>` → `<div id="caption" class="his-caption"
  aria-live="polite"></div>`.
- The stylesheet links H2's row already names, after `css/perms.css`: `<link rel="stylesheet" href="css/his.css">`
  (and `css/his-card.css`).

## Why

His words on the HUD are the one owner-page element his style dresses: `css/his.css` reads his tokens only through his
selectors (`.his-glass`, `.his-caption`, `#his-card`, `#his-corner`, `#room`), and only under `body[data-his]`. Without
the class his caption keeps the owner's look whatever he picks (safe, but his Closet then changes nothing the owner
sees but the card and corner). The id stays; `main.js` keeps finding `#caption`. With his style plain (no
`data-his`) nothing changes on the page.

## Check

`tests/unit/hands/style.browser.mjs` already runs app.css + his.css on a page whose caption has the class: his ink,
glass, font and size on the caption, the owner's pill unchanged, plain again at once. After the edit, `views.e2e.mjs`
and the rest of the suite as they are.

# From H7 (sandbox core): his corner on the page

File: `index.html` (H2 if it still holds the file, else H27).

- An empty `<div id="his-corner" class="his-glass"></div>` inside `#hud` (where H2's row puts his corner). `js/addons.js`
  puts up to three widget canvases in it; with no `#his-corner` no widget is mounted (a theme still is).
- Nothing else: the add-on frames are hidden iframes appended to `body`, sandboxed, from `/addon/host.html`.

