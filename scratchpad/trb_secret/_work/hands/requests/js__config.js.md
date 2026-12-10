# Request for js/config.js (owner H2) and the lead: flip BUILD_ID to 'hands1-a' in one step

From: H1b (serve.py, wave 1b). Files: `js/config.js` (H2), `serve.py` (H1b → H24), `tests/unit/alive/test_settings.py`
(no hands owner; lead).

## What

When the second of H1b and H2 merges into `W` (or at the latest when H24 holds `serve.py`), change all three together:

- `js/config.js`: `export const BUILD_ID = 'alive3-a';` → `'hands1-a'`.
- `serve.py`: the line `BUILD_ID = 'alive3-a'` (module top, after `fence_prefixed`) → `'hands1-a'`. The comment above it
  already says it moves with `js/config.js`.
- `tests/unit/alive/test_settings.py`, the build-id check (`re.match(r'^alive3-', serve.BUILD_ID)`, about line 112):
  `^hands1-` (or accept both).

## Why

RECONCILE keeps the plan's flip (`'alive3-a'` → `'hands1-a'` in `serve.py` and `js/config.js`, H1b and H2). The two
must change in the same step: every fenced POST compares `X-Taylor-Build` to `serve.BUILD_ID`, and the page, the e2e
harness and `test_server.py` read the value from `js/config.js`. Flipping only one side answers every fenced write with
409/423 `stale`. H1b therefore left `serve.py` at `'alive3-a'`.

## Check

`tests/unit/hands/test_mount.py TestLists.test_build_id_matches_the_page` fails the moment the two differ, and
accepts either value while they agree. After the flip, `sh tests/run.sh` green.
