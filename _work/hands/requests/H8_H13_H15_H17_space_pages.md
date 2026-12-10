# Request for H13 (js/screen.js, the card's `state` and port) and H15 / H16 / H17 (pages under `space/`)

From: H8 (space core), fix round 1. Files: whatever those packages write; nothing of H8's changes.

## For H13

- **Font tokens (settled, H8 fix round 2).** `state.style.fonts.{caption, card, corner}` carry the family stacks as
  `js/style.js tokens(current, tables).props['--his-font-*']` gives them (`"his-lora", serif`; the phone's own
  `system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`); `space.js applyStyle` sets them as they come. A single
  bare family name is still taken and set quoted. Anything else (a `url(...)`, `;`, braces, a stray quote, more than six
  names, a name past 40 characters) is dropped and the page keeps `space.css`'s default. Not font ids: the frame can't
  read `space/fonts.json`, so `lora` alone would name no face. The faces come from H6's `space/fonts.css`, which each
  page links before `space.css`.
- **Chip names.** The frame can't read `space/chips.json` (`connect-src 'none'`). Send resolved colours in `state`
  (`style.colors` as `#rrggbb`, from `js/style.js tokens(current, tables).props`), or `state.chips` (`{name:
  '#rrggbb'}`) built from `tables.chips`; `space.js applyStyle` reads either. A chip name with neither stays plain.
- **The port.** Post `{type:'init'}` with one `MessageChannel` port to `frame.contentWindow` after the frame's `load`.
  The frame takes only the first `init` whose source is its parent; anything else on the window is dropped and counted.
  Messages are `{type, ...body}` both ways: in `state {state}`, `look {mode}`, `act {plan, step}`, `stop`; out `look`
  (the §3.5 answer), `result`, `nav {page}`, `error {msg}`.
- **`allText`** now starts with the page's `<title>` and holds every text under `<body>` except the house keyboard and
  slider knobs, `[data-unseen]` parts included. KidGuard on the server can check it as it comes.
- **Locked** in `touchables` and in a `result` is only ever `held`, `notyours` or `page` (`aria-disabled` locks
  nothing).

## For H15 (Closet), H16 (workshop), H17 (phone page)

- **No `pointer-events: none` covers.** `elementFromPoint` passes through them, so text under such a cover would count
  as seen. Cover with an element that takes pointer events, or hide the text.
- **Fonts.** The `@font-face` rules for frame pages are H6's (`space/fonts.css`, see `space__start.html.md`). Link it
  before `space.css`; `space.css` itself has none.
- **Locking** goes through `Space.control(el).lock(why)` or `data-locked` (`held`, `notyours`, `page`), not
  `aria-disabled`.
- Text the page puts under `[data-unseen]` is out of his words but still in `allText`, so it is still checked.

## From H9 (`hands/phoneset.py`, fix round 1), for H17 (his phone page)

- The page reads `GET /api/phoneset` (paired only; not in the plan's §3.2 table): `{rows: {wallpaper, brightness,
  volume, lockScreen}, last: {what: {value, at}}, originals: {...}, limits, putBackOnEnd}`. A row false in `rows`
  shows locked, "not yours to change"; `last[what]` is "what he set last" (none: "as they left it").
- His set is `POST /api/phoneset/set {what, value, why, token}`; results are facts (`phone_set`, `phone_refused` with
  `fills.why` from `WHY_KEYS`, now including `owner_back`: the owner put that row back while his change was going
  through).
- Brightness under 25 is refused (`floor`), not clamped: start the slider at 25. Volume is 0-100 (percent).
