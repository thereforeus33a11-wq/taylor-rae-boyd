# Request for H0 (hands lead): the RIGHT NOW golden's docSha after MIND1's doc patch

From: MIND1 (mind depth, Part B).
File: tests/unit/hands/fixtures/rightnow_golden.json, key `docSha` only. Test code unchanged.

- Old: cf7c7675ebd5d0a9b0dc91b9379d4e39e5958a0b79822dbd4d2d66c11da3d87f
- New: 30cbca0199388b547aeb78d077f3764471817010c45b0f3cca878ee01702fd8a

Proof (mind_depth/tools/recapture_check.mjs at TZ=UTC with the golden's own inputs and lib/rightnow.mjs's texts()):
all twelve RIGHT NOW runtime shas are byte-identical with the old and the new doc and equal the fixture; only `docSha`
differs. The doc edit is MIND1 B-doc (SPEC_DEPTH.md B1, D1-D11); H2 gets the matching config/Safety values
(MIND1_H2_doc_patch.md). G2(b), on a scratch copy with both requests applied, ran rightnow_golden.test.mjs green and the
rest of the suite as mind_depth/BUILD_B.md G2(b) reports.
