export const meta = {
  name: 'taylor-identity-swap',
  description: 'Load the corrected Taylor_ID.txt (user-approved fixes) into the live app, update the pinned checksum and tests, run all tests, rebuild the zips, independent review',
  phases: [ { title: 'Swap', detail: 'replace the doc, update pins, run unit + e2e tests, rezip' }, { title: 'Review', detail: 'independent check' } ],
}
const T = '/home/user/kyoko-agent/taylor'
const L2 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/live2'
const CTX = `The live phone app for Taylor (the user's own original character) is at ${T}/live. It loads her identity document
${T}/live/persona/Taylor_ID.txt verbatim every turn (js/self.js splitDoc/assemble; RULE = 69 dashes; sections "## 0." .. "## 21.").
The user approved corrections to their document; the corrected copy is ${T}/docs/Taylor_ID.txt (55,597 bytes; the change list is
${T}/docs/CHANGES.md). The app currently pins the old file: js/config.js expectedSha256 f40c3bc3..., tests in tests/unit/mind/assemble.test.mjs
(55286 bytes), tests/unit/life/test_server.py (DOC_SHA, 55286), tests/e2e/views.e2e.mjs and setup.e2e.mjs (f40c3bc3, "55,286 bytes").
Also keep ${L2}/Taylor_ID.txt in sync (it is the build source copy). Rules: never commit or push; never read, print or store a real Venice
key (local tests use a dummy key file that you delete afterwards); no rm -rf with globs or variables; never open or use anything from the
user's canon pack (Taylor_Canon_pack*) inside the app. Test runner: ${T}/live/tests/run.sh (read it first).`
const swap = await agent(`${CTX}
YOUR STEP: copy ${T}/docs/Taylor_ID.txt byte-exact over ${T}/live/persona/Taylor_ID.txt and ${L2}/Taylor_ID.txt; compute the new sha256 and
byte count; update every pin (config.js and the tests above, plus any other place grep finds for the old sha prefix f40c3bc3 or 55286/55,286)
so they hold the NEW values (do not weaken any test). Check the new doc still splits correctly (banner/body/§20/§21 rebuild byte for byte),
that the identity-change flow in serve.py accepts it as the expected file at first setup and that an existing install with the old accepted
identity sees the change the way the app designs (read serve.py's /api/identity routes; describe what the owner will see). Run all unit and
e2e tests; fix only what the swap broke. Rebuild ${T}/taylor-live.zip and ${T}/taylor-live-full.zip the same way they were built (find the
zip script or the previous agent's method in ${L2}; keep the old zips in ${L2}/zips_before_idswap/). Report: new sha256, bytes, test results
(counts), what the owner sees on the phone after updating, and the zip sizes.`, { label: 'swap+test+zip', phase: 'Swap',
  schema: { type: 'object', properties: { sha256: { type: 'string' }, bytes: { type: 'number' }, tests: { type: 'string' }, owner_sees: { type: 'string' }, zips: { type: 'string' }, notes: { type: 'string' } }, required: ['sha256', 'bytes', 'tests', 'owner_sees', 'zips'] } })
const rev = await agent(`${CTX}
YOUR STEP: independent review of the swap just done: ${JSON.stringify(swap)}. Verify byte-exactness of all three copies and inside both zips,
that no test was weakened (git diff for tracked files; for untracked compare against ${L2}/zips_before_idswap/ contents), run the tests
yourself, and confirm no key file is left anywhere in ${T}/live or the zips. Report problems precisely.`, { label: 'review', phase: 'Review',
  schema: { type: 'object', properties: { ok: { type: 'boolean' }, problems: { type: 'array', items: { type: 'string' } } }, required: ['ok', 'problems'] } })
return { swap, rev }
