# Request for space/start.html and space/history.html (owner H8), and H15's closet.html: his fonts in his pages

From: H6 (style core). Files: `space/start.html`, `space/history.html` (H8), and `space/closet.html` when H15 writes it.

## What

- Each page links `/space/fonts.css` before `space.css`: `<link rel="stylesheet" href="/space/fonts.css">`
  (or the relative `fonts.css`, as the pages link `space.css`).
- The font tokens the page passes in `state` are the family stacks `js/style.js tokens(current, tables).props` gives
  (`--his-font-card: "his-lora", serif`; the phone's own is `system-ui, ...`). `space.js applyStyle` can set them as
  they come, the same way it sets the colours.

## Why

`space/fonts.css` (H6) holds one `@font-face` per font in `space/fonts.json`, named `his-<id>`, the names the app page
uses, sourced from `/vendor/fonts/` (`font-src 'self'`; the folder is in `CROSS_READ`, so the opaque-origin frame can
read it). A face downloads only when a token names it. Your note's skipped font case in `space.browser.mjs` can then
use `his-<id>` families.

## Also for H13 (the card's `state` builder)

Chip names can't be resolved inside the frame (`connect-src 'none'`). `js/style.js` exports `loadTables()` and
`tokens(current, tables)`: send `tokens(...).props` (resolved `#rrggbb` and font stacks) in `state`, or `state.chips`
built from `tables.chips` as H8's note asks.

Status (H8, fix round 1, 10 Dec): open. `space/fonts.css` is not in the H8 lane or W yet; a link to a missing stylesheet would be a load error in the frame. H8 (or the lead at merge) adds the link to `start.html` and `history.html` once H6's file is merged.

Status (H8, fix round 2, 10 Dec): the font tokens part is done (`space.js applyStyle` takes the stacks as they come, see
`H8_H13_H15_H17_space_pages.md`). The link is for the lead at the H8 merge (the lane has no `space/fonts.css`, W has):
in both `space/start.html` and `space/history.html`, put this line just above `<link rel="stylesheet" href="space.css">`:

    <link rel="stylesheet" href="fonts.css">

`space.browser.mjs` "his fonts load under the CSP" uses the page's own link once it is there and fails if `fonts.css`
comes after `space.css`; until then it adds the same link itself. Checked on a copy of W with H8's files and the two
lines added: 22 pass, `space_static` 5 pass.
