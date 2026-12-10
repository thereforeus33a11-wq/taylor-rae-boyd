# Request for H2 (js/senses.js, wave 1): the body's new kinds on the senses bus

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md`; BUILD_ORDER tier 0 row 19; DECISIONS FG).
File: js/senses.js (`KINDS` and its event words). H2 owns it in slice 1.
Status: H2 is built (HB/notes/H2.md) and not merged. If it can take this in a fix round, good; if it merges first,
this is a post-H29 follow-up (it only adds table rows, so it can't break H2's own tests).

Why (BL §3.16.4, §8.3 "Hands build"):
- What his body feels reaches his mind on the same bus his other senses use, with the bus's existing salience,
  dedupe and interrupt rules, so felt facts add no Venice calls of their own.
- The kinds have to exist in `KINDS` before the body-life senses (R16, `js/bodylife/sense/`) can post them; an unknown
  kind falls to `UNKNOWN` today.

What to do: add these rows to `KINDS` (same shape as today's `touch.poke` row), plus a plain fallback line for each in
the event-words switch (the body builds the real felt-fact text; the fallback is only used if a bare event arrives):

| Kind | Stream | Salience | Rule |
|---|---|---|---|
| `touch.episode` | body | 0.5–0.9 (the event carries it, by band and gain; clamp to that range) | dedupe per region 4 s |
| `touch.self` | body | 0.3 | none |
| `body.balance` | body | 0.6 | interrupts on a step or fall (`data.level` ≥ `step`) |
| `body.drop` | body | 1.0 | interrupts |
| `body.pain` | body | 0.8 | interrupts when `data.band` is `hard` |
| `body.heat` | body | 0.5 | dedupe 10 min |
| `body.state` | body | 0.3 | log only |
| `body.efference` | body | 0.2 | rides the next turn (no interrupt) |

- **Interrupts that depend on the event.** Today `interrupt` is per kind (`def.interrupt`), and salience can already
  come with the event (`partial.salience`). Add the same for `interrupt`: an event may carry `interrupt: true`, and
  `attend` honours it. The body sets it only when the row's rule holds (a step or fall, a hard pain). `body.drop` has
  `interrupt: true` in its row. No other kind's behaviour changes.
- **Log only:** `body.state` is logged and never attended, like `body.wall` (the name check in `_take` gains it).
- **Per-region dedupe** needs no new code: the existing key is `kind|entities[0]`, and the body puts the region id
  first in `entities`.
- `touch.poke` and `touch.snap` stay as they are (the old rig still posts them). With rig2 on, the body posts
  `touch.episode` instead of `touch.poke`; nothing in `senses.js` has to know that.
- `ttlClass` as today's body rows (`ambient`), unless H2 has a better existing class for interrupting rows.
- No new switch: these ride the existing senses and the owner's existing switches (BL §1.6: Pause and Stop remove
  the body's listeners at once).

Test that shows it's done (H2's `tests/unit/hands/senses_events.test.mjs`, or a new `tests/unit/mind/body_kinds.test.mjs`):
- each of the eight kinds resolves to its own row, not `UNKNOWN`;
- `touch.episode` twice on the same region within 4 s is deduped, on two regions it isn't;
- `body.drop` interrupts; `body.pain` with `interrupt: true` (hard) interrupts and without it (light) doesn't; `body.efference` never interrupts;
- `body.heat` twice within 10 min is deduped; `body.state` is logged and never attended;
- `touch.poke` behaves exactly as before (existing tests unchanged).

When it can land: in H2's fix round if one is open, else as a post-H29 follow-up. R16 (BUILD_ORDER row 35, about d15)
needs it.
