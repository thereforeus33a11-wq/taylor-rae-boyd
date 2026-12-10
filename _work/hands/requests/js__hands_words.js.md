# Request for js/hands_words.js (owner H0, changes by request): his phone-setting refusals

From: H9 (`hands/phoneset.py`). File: `js/hands_words.js`.

`/api/phoneset/set` refuses with a fact, never text: `{refused: true, fact: {key: 'phone_refused', fills: {what,
why, ...}}}`. `what` is the same `{what}` `phone_set` takes ("their wallpaper", "their wallpaper and lock screen",
"their brightness", "their music volume"). `why` is one of `hands/phoneset.py WHY_KEYS`. The table has no line for it
yet, so `handsLine('phone_refused', ...)` answers null today.

Please add, in the "the phone's settings" block:

```js
  phone_refused: "[The house didn't change {what}: {why}.]",
```

and, beside `CANT_START_WHY`, the `{why}` words (the fills `min`, `pct` and `n` come with the fact):

```js
// phone_refused's {why}, by the key the server answers ({fact: {key: 'phone_refused', fills: {what, why: 'quiet'}}})
export const PHONE_WHY = Object.freeze({
  hands: 'your hands are off',
  paused: "you're paused",
  not_yours: "it's not yours to change",
  quiet: 'quiet hours',
  range: "that's outside what it takes",
  floor: 'brightness stops at {min}',
  volume_cap: 'their music stops at {pct}%',
  wallpapers_day: '{n} wallpapers a day is the limit',
  changes_hour: '{n} changes an hour is the limit',
  originals: "they haven't given the house what to put back yet",
  not_shelf: "that isn't on your shelf",
  failed: "the phone didn't take it",
});
```

and in `handsLine`, next to the `cant_start` branch:

```js
  if (key === 'phone_refused') {
    if (!has(PHONE_WHY, f.why)) return null;
    t = t.replace('{why}', PHONE_WHY[f.why]);
  }
```

Test: `brackets.test.mjs` already scans every line; a case in it (or a new `tests/unit/hands/phone_words.test.mjs`)
that renders `phone_refused` for each key of `WHY_KEYS` (read from `hands/phoneset.py` by a regex on the tuple) and
gets a line with no `{` left. H17 (his phone page) and H23 (Settings) render the facts with `handsLine`.
