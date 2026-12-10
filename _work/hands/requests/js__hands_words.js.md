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
  owner_back: 'they put it back while it was going through',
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

---

# From H6 (`hands/style.py`): four more Closet refusals

File: `js/hands_words.js` (owner H0, changes by request). For the lead, or with H15 (the Closet shows them).

`Style.apply` refuses with `{key, fills, field}`; the key is a `HANDS_WORDS` line. Two exist (`style_refused_captions`,
`style_refused_rate` with `{n}` = 4). The other four have no line yet, so `handsLine` answers null for them. Please add,
beside the two, and add all four to `NOT_BRACKETS` (they are lines on his Closet page and in the last-move line, like
the two):

```js
  style_refused_day: "The house won't take it: {n} changes a day is its limit.",
  style_refused_theme: "The house won't take it: a theme can change your room once a minute.",
  style_refused_held: "The house won't take it: they're holding your style.",
  style_refused_bad: "The house won't take it: the closet has nothing like that.",
```

When each comes: `day` past 120 of his (and his themes') changes in 24 hours, `{n}` = 120; `theme` when the same
theme changed his style less than a minute ago; `held` while the owner holds his style (H15's route may answer
`last_held` on the page instead); `bad` for a value outside the house's tables or ranges (a Closet page or a theme
sending something the Closet doesn't have). Test: `brackets.test.mjs` scans them as it scans the two; `fills` known:
`n` for `day`. `tests/unit/hands/test_style.py Discipline.test_refusals_are_keys` lists the six keys `hands/style.py`
answers.

## From H9 fix round 1: one more key, `owner_back`

`WHY_KEYS` gained `owner_back` (added to the `PHONE_WHY` block above): the owner (or session end with Put back on end)
put that row back while his command for it was still running. Theirs stands: the original goes back on at once and he
gets this refusal. Same `{what}` fill as the others, no other fills.
