# Request for H0 (tests/run.sh): run tests/e2e/mind_*.e2e.mjs by glob

From: MIND1 (mind depth, Part A).
File: tests/run.sh (H0 owns it).

What:
- MIND1 adds tests/e2e/mind_feltstate.e2e.mjs: how he feels goes through the runner and back (the runner's brain call
  carries IN YOU, it's in memory.json at once, a SIGKILL'd runner loses none of it, the page takes his saved life in
  place and its own brain call carries the same feeling). It needs the stub Termux:API set on PATH, like handoff.e2e.mjs.
- Today tests/run.sh lists every e2e file by name, so the new file never runs in the full suite.

What to add, right after the hands e2e block (same guard, in a subshell so `set --` can't replace the script's `--live`):

```sh
echo "== e2e, mind: how he feels through the runner and back (every tests/e2e/mind_*.e2e.mjs, by glob) =="
(
  set -- tests/e2e/mind_*.e2e.mjs
  if [ -e "$1" ]; then PATH="$STUBPATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 "$@"; fi
)
```

Evidence: on the MIND1 lane, run by hand with the same env as the part A e2e block:
`PATH="$PWD/tests/stubs/bin:$PATH" TAYLOR_STUB_DIR="$LIVE2/testdata/stubs" node --test --test-concurrency=1 tests/e2e/mind_feltstate.e2e.mjs`
-> 1 pass, 0 fail (about 12 s). No network, no key.
