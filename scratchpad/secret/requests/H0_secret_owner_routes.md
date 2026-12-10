# Change note (SEC1 applies it itself; H0 has landed): the owner's secret route in owner_routes.test.mjs

From: the secret design (scratchpad/secret/SECRET_SPEC.md §2.1, §9). SEC1 adds `GET`/`POST /api/secret` (paired,
owner-only: give, replace, take back). His code must never name it. H0 finished long before SEC1 starts, so this is
not sent to H0: SEC1 makes the edit in its own tree and lists it in its change record with this file as the note:

- add `'/api/secret'` to `OWNER_ROUTES` (the length assertion becomes 13). The pattern's `(?![\w-])` tail already
  covers anything under the path; SEC1 adds no other `/api/secret…` route.
- No new js file is added (js/senses.js listens to the wordless `secret` SSE event, which is not a route).
