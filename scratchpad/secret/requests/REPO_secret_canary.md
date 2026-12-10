# Request for the lead's tools (zips, repo, Drive): a canary check for his secrets

From: the secret design (scratchpad/secret/SECRET_SPEC.md §3, §8). The secret file is `data/secret/secrets.json`.
The test canary is never written whole in any file: the tests build it at runtime from pieces in
`tests/unit/hands/lib/secret_canary.py` (and `.mjs`). Every check below imports that helper (or runs it to print the
string into memory) and searches for the assembled string, so a file holding only the pieces never trips it.

1. Install-time zipcheck: `HB/zips/zipcheck_hands.py` (the copy of `S/update_zips/zipcheck_update.py` that
   PLAN_slice1 §9 step 6 makes). Fail if any entry under `taylor-live/data/` exists other than the empty directory
   entry `taylor-live/data/` (build_zips.py:38 always writes it), or if any entry's bytes contain the assembled canary.
2. `scratchpad/taylor_repo_work/tools/build_manifest.py:36-38`: add an explicit `data/secret/` ignore line beside
   `data/`, and refuse a push or Drive upload whose file list holds a path under `data/secret/` or a file holding the
   assembled canary.
3. Live backups: keep the tar's `live/data` exclusion (PLAN_slice1.md:1429).
4. `scratchpad/secret/SECRET_SPEC.pre_fix1.md` (the spec before review round 1) once held an old canary whole; it was
   redacted in round 2 and SEC0 picks a new one, but keep every `SECRET_SPEC.pre_fix*.md` out of any upload or branch.
Only the canary ever exists off the phone; never put a real secret in a test, fixture or doc.
