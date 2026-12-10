# Request for H2 (js/config.js, the Safety golden): the doc patch step for his identity file (MIND1 B-doc, D1-D11)

From: MIND1 (mind depth, Part B).
Files: js/config.js (`IDENTITY.expectedSha256`), tests/unit/mind/fixtures/safety_golden.json (four values), README.md
line 111 (the sha shown to the owner; not tested). Test code: unchanged, byte for byte.

Why: MIND1 edits persona/Taylor_ID.txt (lane-owned) exactly as SPEC_DEPTH.md B1 D1-D11 quotes it (D12 left out). The
doc's sha moves; nothing that is built from code moves.

Exact values (recaptured at TZ=UTC with the goldens' own inputs; mind_depth/tools/recapture_check.mjs, output in
mind_depth/b/recapture.json):

| Where | Old | New |
|---|---|---|
| js/config.js `IDENTITY.expectedSha256` | cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f | 30cbca0199388b547aeb78d077f3764471817010c45b0f3cca878ee01702fd8a |
| safety_golden.json `docSha` | cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f | 30cbca0199388b547aeb78d077f3764471817010c45b0f3cca878ee01702fd8a |
| safety_golden.json `assemble.sha` | (current) | b077ee2138986661b56d1c385d785e9d6ee39734ff42d3aaddd7af342bf98ad3 |
| safety_golden.json `assemble.shaWillOn` | (current) | 2bfadb1ef3d766682b2eb87d3005871a3a3df7e752bce036e5acd40a1e816026 |
| safety_golden.json `assemble.shaQ0WillOn` | (current) | d38c37305a326b9e9861884abad01df4d42c96483ffe5870097011f8c8e12166 |
| README.md line 111 | `cf7c7675…d87f` | `30cbca01…fd8a` (full value above) |

Proof nothing else moved (recapture_check, both docs, the lane's code):
- With the old doc, every recomputed value equals the fixtures (Safety houseRules in all variants and all three "all on"
  forms, all 80 runtime shas, the three assemble shas; the Free-will golden's six runtime shas; the RIGHT NOW golden's
  twelve runtime shas and docSha): 0 differences.
- With the new doc, the only differences are `safety.docSha`, `safety.assemble.{sha,shaWillOn,shaQ0WillOn}` and
  `rightnow.docSha` (the last one is H0's request, MIND1_H0_rightnow_docsha.md). Every `runtime` and `houseRules`
  value and every Free-will sha is byte-identical. `lines` and `budget` aren't built from the doc.
- The fixed-line strings sit byte for byte, the same number of times, in the before and after assemblies:
  ADULTS_LINE 9/9, ADULTS_TURN_LINE 0/0, KID_LINE 0/0, MINOR_LINE 0/0 (the last three are turn lines, not system text).
- The 25 `## ` headers and every rule line are byte-identical (doc_voice.test.mjs (g), fixtures/doc_headers.json).
- KidGuard's false-alarm scan over the new doc (kidguard.test.mjs, unedited): zero hits. assemble "rebuilds byte for
  byte": green.
- G2(b): a scratch copy of the lane (mind_depth/g2_app) with exactly these values plus H0's requests applied (rightnow
  docSha, the mind e2e glob, the A3/spont fixtures) ran the full suite: every unit section green and test_server.py ran
  (111 tests OK, no "identity doc not found" skip); every e2e green, with one kill-switch race (review.e2e.mjs #49)
  red once under heavy load and green on re-run and in both earlier runs. See mind_depth/BUILD_B.md, G2(b).

Suggested `note` line to append in safety_golden.json (optional, your words win): "MIND1 depth pass (10 Dec): his doc
re-pinned (D1-D11, voice examples); docSha and the three assemble shas re-captured (TZ=UTC, same inputs); the runtime
shas, house rules, lines and Budget did not move."

On the phone: the new sha means the owner taps Accept once (see MIND1_H29_install_note.md).
