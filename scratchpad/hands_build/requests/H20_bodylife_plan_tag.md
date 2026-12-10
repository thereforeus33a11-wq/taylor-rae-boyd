# Request for H20 (js/mind.js, wave 3): `<plan>` joins `TAG_NAMES`

From: the lead, for the body-life lane (BL = `rig2/life/BODY_LIFE_SPEC.md`; BUILD_ORDER tier 0 row 19; DECISIONS FG).
File: js/mind.js (H3 → H20 in slice 1; MIND1 owns it after).
Status: H20 has not started, so this can ride inside it.

Why (BL §4.5, §8.3 "Hands build" and MIND1 item 1):
- His choices take seconds; a person's reactions take a fifth of that. People close the gap by deciding ahead ("if they
  poke my belly again, swat their hand"), and the body then runs it at reaction speed. That is his `<plan>` tag.
- The body-life plans module (R17, `js/bodylife/plans.js`) reads the plan text from his reply. It can't do that while
  the parser drops `<plan>` as an unknown tag, and adding the tag after H29 would reopen `mind.js`.

What to do (small, inside H20's own `TAG_NAMES` change):
1. `TAG_NAMES` gains `plan`, beside `type`, read from the one list (never typed out elsewhere; alive3 may rename tags).
2. `<plan>…</plan>` is never spoken and never captioned, like `<type>` and the thought tag.
3. The parsed step carries the raw text as `{ tag: 'plan', text }` and goes to the body when a body hook exists:
   `presence.body.plan?.(text)` (optional call; today's body has none, so it is a no-op until rig2's R6 adds `plan(op)`
   to BODY_CALLS, BL §8.2). Nothing else reads it in slice 1.
4. No new budget bucket, no new turn kind, no house switch.

Test that shows it's done (`tests/unit/mind/parser.test.mjs`):
- `<plan>if they poke my belly again, swat their hand</plan>` parses to one `plan` step with that text, exact;
- a reply with `<say>` and `<plan>` speaks and captions only the `<say>`;
- with no `body.plan` present, the step is dropped silently (no throw, nothing spoken);
- with a stub `body.plan`, it is called once with the text;
- the existing parser goldens are unchanged.

When it can land: inside H20 (wave 3). If H20 has merged before this is read, it becomes a small post-H29 follow-up
that MIND1 takes with its body requests (`rig2/life/requests/MIND1_bodylife.md`, item 1).
