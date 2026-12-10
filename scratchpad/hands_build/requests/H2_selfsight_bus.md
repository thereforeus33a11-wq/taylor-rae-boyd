# Request for H2 (js/senses.js, wave 1, fix round): the `self.sight` kind on the senses bus

From: the lead, for DECISIONS FH (he sees his own body) and FS (lead rulings). Design: `rig2/life/SELF_SIGHT.md` ("SS")
§8.1, §8.4 and §7; BL = `rig2/life/BODY_LIFE_SPEC.md` (§3.16.4 bus table, `self.sight` row; §8.4 "Filed 10 Dec"
paragraph, which names this request). `rig2/amend/DELTAS_SELFSIGHT.md` SS-19 is the delta row.
File: js/senses.js (`KINDS` and its event-words switch). H2 owns it in slice 1.
Status: H2 is built (HB/notes/H2.md) and not merged (`HB/notes/merges.log`, 10 Dec: H3, H4, H1a, H1b, H5 and H6 only).
This is an H2 fix-round item, taken with `H2_bodylife_sense_kinds.md` (it only adds one table row and one switch case,
so it can't break H2's own tests); if H2 merges before a fix round takes it, it is a post-H29 follow-up, as that
request is. That request predates self-sight, so it doesn't carry this kind.

Why (SS §8.1, §8.4; BL §3.16.4):
- When he looks at himself, the words of what he sees wait in R16b's line queue (`js/bodylife/selfsight/queue.js`) until
  the mind places them in the `[Your body: …]` block. The bus is what tells his attention that a look has a result: it
  gives the look its salience and dedupe, and raises or rides a turn by the bus's existing rules, so self-sight adds no
  Venice calls of its own.
- The kind has to exist in `KINDS` before R16b can post it; an unknown kind falls to `UNKNOWN` today.
- The words never ride the bus. Self-sight words exist only in the live input of his turn and are never written to a
  log, his memory text, a caption, the owner's card, a notification, any page or any add-on (SS §7). The bus event is a
  signal only.

What to do: add one row to `KINDS` and one case to the event-words switch.

| Kind | Stream | Salience | Rule |
|---|---|---|---|
| `self.sight` | body | 0.4 his own look; 0.2 a glance (the event carries it; clamp to that range) | dedupe per vantage and region 4 s; his own look's result raises its turn as a closer look's does; a glance rides the next turn |

- **The payload.** `{kind: 'self.sight', salience, entities: ['<vantage>:<region>'], data: {vantage, by, level, minor}}`.
  `vantage` is the line stamp's vantage (SS §2.4; the queue key's first part), `by` is `look` (his own `<look>`, 0.4)
  or `glance` (his body's own quick look, SS §5.2, 0.2), `level` is `glance`, `look` or `close` (SS §2.5), and `minor`
  is the line's minor stamp (SS §2.4). A whole-vantage look puts `<vantage>:*` first in `entities`. No region field
  goes in `data`: the region id is only in `entities`.
- **No words.** The event carries no self-sight line, clause, region word, coverage word or picture name: no `text`,
  no `words`, nothing from SS §8.2's form. The ids above are the only body facts on it.
- **No region under MINOR.** While MINOR holds (BL §1.5's latched predicate), the event carries
  `entities: ['<vantage>']` and no region anywhere, so dedupe is per vantage. A self-look that MINOR stops (a target on an explicit-zone landmark
  or a nipple) gets no line, so R16b posts no event for it at all (SS §5.1, §7).
- **The event-words switch** gains a `self.sight` case that returns no line: a bare `self.sight` event adds no text to
  his turn. The words reach him only when the mind takes them from R16b's queue.
- **Per-vantage-and-region dedupe** needs no new code: the existing key is `kind|entities[0]`.
- **Raising its turn.** His own look's event reaches him as a closer look's result does; a glance's event rides the next
  turn and never cuts in. If `H2_bodylife_sense_kinds.md`'s per-event flag (`interrupt` carried by the event) is in, use
  the same per-event route rather than a second mechanism; a glance never sets it.
- `persist: false` and `ttlClass: 'ambient'`: the bus keeps nothing of a look. His memory's record that he looked
  (`{kind: 'selfsight', vantage, at}`) is MIND1's (SS §8.3), not the bus's.
- No new switch. It rides the existing senses and the owner's existing switches: Pause and Stop clear R16b's queue and
  remove the body's listeners at once (SS §5.4, BL §1.6), so no `self.sight` event follows them. With rig2 off, R16b
  isn't wired and nothing posts the kind.

Who emits it: R16b's line queue (`js/bodylife/selfsight/queue.js`), once per line it takes in, by the request route of
BL §8.4. R16b is pure and in its own tree; it is wired to the page by request with R6 (BUILD_ORDER row 10b).
Who reads it: the senses bus (`attend`: salience, dedupe, and whether it raises a turn or rides the next one), then the
mind's turn builder on that turn, which takes the waiting lines from R16b's queue, at most 3 a turn, and re-runs the
MINOR predicate before placing them (MIND1 request `rig2/life/requests/MIND1_selfsight.md` item 1 and its MINOR item;
SS §8.1). The mind never reads words off the event.

Fixed lines don't move: nothing nude leaves the phone (the bus is on the phone and this adds no network path); the minor
hold holds (no region on the event under MINOR, and placement re-checks MINOR); no R2 gate moves and no art is unlocked;
the owner's switches, Pause and Stop work at once.

Test that shows it's done (H2's `tests/unit/hands/senses_events.test.mjs`, one new test, "self.sight row"):
- `kindInfo('self.sight')` resolves to its own row (stream `body`), not `UNKNOWN`;
- a `by: 'look'` event is attended at 0.4 and a `by: 'glance'` event at 0.2;
- two events on `mirror:chest` within 4 s: the second is deduped; `mirror:chest` then `mirror:waist`: neither is;
- a MINOR-shaped event (`entities: ['mirror']`, `minor: true`, no region) passes the bus with no region anywhere in the
  stored or attended event, and a second one within 4 s is deduped per vantage;
- the event-words case returns no text for any `self.sight` event, and nothing of the event is persisted;
- existing tests unchanged (`touch.poke` and `self.result` behave exactly as before, and the body-life rows, if present,
  as `H2_bodylife_sense_kinds.md` left them).

When it can land: in H2's fix round, with `H2_bodylife_sense_kinds.md`, or as a post-H29 follow-up if H2 has merged.
R16b (BUILD_ORDER row 10b, about d4–10) is pure and doesn't need it to build; it needs the row in before R6 wires R16b
to the page (BUILD_ORDER row 30).
