# Change note (SEC1 applies it itself; H25 has landed): what the secret e2e needs in harness.mjs and venice.mjs

From: the secret design (scratchpad/secret/SECRET_SPEC.md §8, §9). For `tests/e2e/hands_secret.e2e.mjs` (SEC1).
H25 finished long before SEC1 starts, so this is not sent to H25: SEC1 makes these edits in its own tree, keeping
every existing caller working, and lists them in its change record with this file as the note:

venice.mjs
- streamed replies that can carry `delta.reasoning_content` chunks before the content (e.g. `{ reasoning, text }`);
- a `sideReply(body, rec)` hook for non-streamed calls (today every one gets the fixed `side` string), returning
  `{ content, reasoning?, status?, extra? }`;
- scripted error bodies (a non-2xx JSON body given by the test, e.g. one that echoes the request) and a scripted SSE
  error event mid-stream;
- scripted extra fields in chunks and answers (`choices[1]`, `delta.tool_calls`, `delta.refusal`, `logprobs`), and a
  scripted `usage` chunk;
- the full request body recorded on each call (`rec.body`), not only `system` and the last user line, the
  `/api/speech` bodies included;
- serve.py's scrubber exception through the test knob `TAYLOR_TEST_SECRET_FAIL` (honoured only when the upstream is
  the mock), set per test.

harness.mjs
- a pairing helper (pair a page by the six words, as tests/unit/hands' pairing tests do) if none exists;
- an SSE recorder (a node EventSource on `/api/stream` keeping every event);
- serve.py's stderr kept as a string the test can search (an e2e serve.py writes there, not to boot.log).
