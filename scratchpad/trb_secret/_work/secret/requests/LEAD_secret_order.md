# Request for the lead: SEC1's slot in the post-H29 owner order

From: the secret design (scratchpad/secret/SECRET_SPEC.md §9). Please record these slots in the one post-H29 owner
order per file (beside rig2/LIVE_SIGHT_SPEC.md's L5-L7 rows and rig2/life/BUILD_ORDER.md L10's mind.js queue):

| File | Order (SEC1's slot in bold) |
|---|---|
| `serve.py` | H1a → H1b → H24 → H29 → **SEC1** → LIVE_SIGHT L5 → body-life maker switches follow-up (H1a/H1b) → Phase 2 page requests (trb_p2/_work/phase2/requests/app__serve.py.md) |
| `js/mind.js` | H20 → MIND1 depth → **SEC1** → MIND1 body requests → LIVE_SIGHT L7 |
| `js/main.js` | H2 → H18 → H23 → H29 → **SEC1** → LIVE_SIGHT L6 → Phase 2 page requests |
| `js/senses.js`, `index.html` | … → H29 → **SEC1** → LIVE_SIGHT L6 (→ Phase 2 page requests for index.html) |
| `alive/__init__.py`, `alive/supervisor.py`, `alive/lease.py`, `alive/phonehands.py`, `hands/record.py`, `js/store.js`, `runner/runner.mjs`, `README.md` | … → H29 → **SEC1** (anyone after rebases on SEC1) |
| `tests/unit/hands/owner_routes.test.mjs`, `tests/e2e/lib/harness.mjs`, `tests/e2e/lib/venice.mjs` | H0 / H25 (landed) → … → **SEC1**, SEC1's own recorded changes |

- SEC1 starts once H29 is installed and MIND1 depth has merged on mind.js. LIVE_SIGHT L5, L6, L7, the maker-switch
  follow-up, MIND1's body requests and the Phase 2 page requests rebase on SEC1.
- Tree (superseded by PKG_SECRET.md §0): SEC0 and SEC1 are cloud builder packages. SEC0 on `work/secret-SEC0` from
  `work/secret-s0` (= `work/hands-s1` now, plus `_work/secret/`); SEC1 on `work/secret-SEC1` (name open, decision 3) from `work/secret-s1`
  (`app/` = `LIVE` as H29 installed it plus MIND1 depth, SEC0's files in `_work/secret/build/`). The local mirror of
  SEC0's files is `scratchpad/secret/build/`.
- Install: an H29-style three-way merge (base = the copy's starting point, ours = SEC1's result, theirs = `LIVE` at
  install), `sh tests/run.sh` against `LIVE` with scratch data, then zips with `HB/zips/build_zips.py` checked by
  `HB/zips/zipcheck_hands.py` with the canary check (REPO_secret_canary.md).
- Also: `H24_secret_seam.md` was copied into `hands_build/requests/` on 10 Dec (decision 1 below); `H0_secret_owner_routes.md` and
  `H25_secret_harness.md` are not sent anywhere: H0 and H25 have long landed, so SEC1 makes those edits itself as
  recorded changes, with those files as the notes; send
  `P2_secret.md` as its own round after FIX7 is verified (decision 4); send `MIND1_secret_mark.md` into MIND1's next
  fix round (decision 5).

## Added with PKG_SECRET.md (10 Dec)

- **AG4 (aging, server, after H29)** also writes `serve.py` (routes, papers and forget rules, AGING_SPEC §15.8.3), and
  SEC1 writes the same papers and forget code. Put AG4 in the `serve.py` order too.
- **Who goes first after H29 on `serve.py`, `js/main.js`, `js/senses.js`, `index.html`.** SEC1 waits on MIND1 depth
  as well as H29; LIVE_SIGHT L5/L6 and AG4 wait on H29 only. Decided (decision 2 below): on those four files, whichever of SEC1,
  L5/L6 and AG4 is ready first goes first, one at a time, and the next rebases on it (each is a three-way install
  against `LIVE`). The table above is the order when all are ready together. On `js/mind.js` the order is fixed:
  H20 → MIND1 depth → SEC1 → MIND1 body requests (AG5 among them) → L7.
- **SEC1 and papers/forget.** Whoever of SEC1 and AG4 lands second keeps the other's rules: Forget `all` takes every
  secret and empties `drop/`; papers export never lists `data/secret/`; restore leaves it; era set-aside moves it as
  one unit outside `moved`.

## Decided by the lead (FW, 10 Dec)

All six of the package's lead decisions are decided as recommended (taylor/fix14/DECISIONS.md, FW; PKG_SECRET.md §0):

1. `H24_secret_seam.md` is copied into `hands_build/requests/` now. Done 10 Dec, a plain copy, before H24 (wave 3)
   starts.
2. After H29, on `serve.py`, `js/main.js`, `js/senses.js` and `index.html`, whichever lane is ready first goes first,
   one at a time, and the next rebases on it. On `js/mind.js` the order is fixed: H20 → MIND1 depth → SEC1 → MIND1
   body requests (AG5) → L7.
3. SEC0 and SEC1 run as cloud builders on new branches in taylor-rae-boyd: `work/secret-s0`, `work/secret-SEC0` and
   `work/secret-s1`, approved now. Push `_work/secret/` without the `SECRET_SPEC.pre_fix*.md` files (and without the
   `*.pre_lead3.md` backups of this round), and run the canary check before every push. The secret itself is never in
   any file. **Open before SEC1 is sent:** SEC1's own branch, `work/secret-SEC1`, is not among the three approved.
   Approve it, or say which approved branch SEC1 pushes to (PKG_SECRET.md §0 and §2).
4. `P2_secret.md` goes to Phase 2 as its own round after FIX7 is verified.
5. `MIND1_secret_mark.md` goes in MIND1's next fix round.
6. A two-minute device check with the owner is added to the post-install checks: no password-save prompt and no
   autofill on the whisper and Settings fields.
