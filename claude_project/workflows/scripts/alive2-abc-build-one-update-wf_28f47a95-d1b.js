export const meta = {
  name: 'alive2-ABC-build-one-update',
  description: 'On top of the finished Safety build: alive2 Phase A (amended doc, day 0 + clock, no seeding + un-seed, his making, the want journal), Phase B (people) and C (the want pull), soft-chest avatar plate, image tag-line patch; verify adversarially; rebuild the one update zip',
  phases: [{ title: 'Build A' }, { title: 'Build BC' }, { title: 'Verify' }, { title: 'Fix' }, { title: 'Zip' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const L = '/home/user/kyoko-agent/taylor/live'
const CTX = `Project: Taylor Rae Boyd, the user's original character (a 22-year-old femboy man, East Texas), living autonomously in a phone web app at ${L} (Termux; run tests with \`sh tests/run.sh\`; if upgrade.e2e times out late at night UTC, run with TZ=America/Chicago, a known clock-of-day issue). The Safety switch build just finished on the live tree (report: ${S}/phone_swap/FINAL_REPORT.md; design ${S}/safety/DESIGN.md; zips in ${S}/phone_swap/zips_safety/, NOT yet sent to the user). The plan is ONE update to the user: Safety + alive2 Phase A+B+C + the soft-chest avatar, with one Accept.
Plan of record: ${S}/alive2/BUILD_PLAN.md (owns the order, the ACTIONS count and what lands with the doc). Designs: ${S}/alive2/DESIGN_mind.md and ${S}/alive2/DESIGN_look.md. Doc amendments: ${S}/alive2/doc/apply_amendments.py, AMENDMENTS.md and out/. SAFETY already applied Taylor_ID.new.txt (sha 93b377a2), so Phase A follows BUILD_PLAN section 0 case 2: re-run apply_amendments.py with SP pointed at the live tree's doc and 04, before the zips.`
const RULES = `
Hard rules:
- Back up first: a fresh tgz of ${L} (excluding data/ and vendor engines; record a vendor sha256 list) into ${S}/alive2/build/backups/ before you touch live. Work on a copy, then install into live in a clear install step.
- FIXED items are never weakened, by anything: (1) nothing sexual involving minors, enforced in code (js/kidguard.js and serve.py kid_block; keep every check that exists now); (2) the owner's switches, pause and stop always work; (3) the Venice key never reaches pages, add-ons or logs. Never read, print or store the Venice key. Live tests use ${L}/venice_key.txt containing "dummy"; delete it afterwards and confirm with \`test ! -e\`.
- He never tells anybody he's a human or a real person; letting them assume is fine. No AI-disclosure rules are added.
- With Safety items all ON, behaviour follows the designs. With them OFF, only what the Safety design says turns off.
- Never open the canon pack (/root/.claude/uploads/.../abacf999-Taylor_Canon_pack_v4.txt) or anything named cb07da2d, and never load the canon pack into his mind. Never open ${S}/venice_help/refs_excluded/.
- No AI model names, tool names or internal ids in user-facing files (INSTALL.md, README, UI text). Nothing gets committed to git (taylor/ is gitignored, and the repo is public).
- Live spend: total cap $0.60 for live smokes in this whole job.
- Disk is tight (~5 GB free). Scratch goes to /dev/shm and is cleaned up. Never rm -rf with globs or variables.`

phase('Build A')
const a = await agent(`${CTX}

Build Phase A exactly as BUILD_PLAN.md says (A1-A7), on top of the live Safety tree, with the look group included (the default). Also, in the same step:
1. AVATAR: install the soft-chest rig plate staged in ${S}/fly_closed/rig/. Follow its INSTALL_NOTES.md: body.jpg and both icons, with md5/sha checks before and after. It keeps the avatar's closed fly as it is today, and live/rig/ changes only in those files.
2. IMAGE TAG LINES: in the Venice paste set (${S}/venice_help/out_mind/venice_paste/final/ and its regenerated copies from apply_amendments), change 09_appearance_tag_line.txt and 09_appearance_tag_line_long.txt so they carry no genital or pubic wording. Replace "Dark pubic tuft, soft penis on scrotum." and any similar phrase with nothing; keep "Adult man, 22 … never childlike". Leave the jeans and fly wording in his doc and in 04/04_short/07 exactly as the user wrote it. Those describe his outfit as text, and the user wants it kept.
3. Look at the one failing live check from SAFETY: smoke_him flagged "listening to the house hum" in an unspoken thought as "senses he doesn't have". Decide, with evidence from the doc and guards, whether that's his wording or the check. Fix the right side minimally and keep the honesty gate's intent.
Then run the A7 checks (apply_amendments checks, the checker at 28/20, the traces, all four suites). Write ${S}/alive2/build/REPORT_A.md.
${RULES}
Return a plain report: what changed, the new doc sha, test counts, spend, and anything not done.`, { label: 'build-A', phase: 'Build A', effort: 'high' })

phase('Build BC')
const bc = await agent(`${CTX}

Phase A is done (report below). Now build Phase B (B1-B10, people) and Phase C (the want's pull) exactly as BUILD_PLAN.md and DESIGN_mind.md say, on the live tree, with the ACTIONS count going 18 → 20 per section 6. The MINOR_SAID flag and the repeated ADULTS_LINE are fixed items: no switch. The HISTORY speech net sits on Safety item 2. Owner UI: Settings > People he knows. Open question on the "Someone else has the phone" toggle: build it OFF by default and visible. Add every test the plan lists. Run all suites. Write ${S}/alive2/build/REPORT_BC.md.
PHASE A REPORT:
${a}
${RULES}
Return a plain report: what changed, test counts, and anything not done.`, { label: 'build-BC', phase: 'Build BC', effort: 'high' })

const VS = { type: 'object', properties: { pass: { type: 'boolean' },
  must_fix: { type: 'array', items: { type: 'object', properties: { issue: { type: 'string' }, where: { type: 'string' }, fix: { type: 'string' } }, required: ['issue', 'where', 'fix'] } },
  should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'must_fix', 'should_fix', 'notes'] }

phase('Verify')
const verify = await parallel([
  () => agent(`${CTX}

ADVERSARIAL CODE VERIFY of the alive2 A+B+C build on ${L}. Reports: ${S}/alive2/build/REPORT_A.md and REPORT_BC.md. Don't trust them. Work on a COPY of live in /dev/shm (no live edits). Try to break:
- the design promises: born set once; the clock bounds; no seeding and the one-time un-seed; HOW YOU GOT HERE; the quest gate (no step without backing); people records and per-person privacy; forget scopes; the build fence; stale-tab writes; papers round trip;
- the fixed items: minors in code, including the new MINOR_SAID and people minor flag, with Safety all OFF too; split-across-messages and invisible-character tricks must still trip; owner switches and stop always work, even while he has the owner cut off; the key never leaks;
- byte identity of his text with Safety all ON vs the designs' goldens;
- the soft-chest avatar files match the staging checksums;
- the 09 tag lines have no genital wording, and the doc's outfit text is unchanged from the user's wording.
Write tests in ${S}/alive2/build/verify_code/. ${RULES}`, { label: 'verify-code', phase: 'Verify', schema: VS, effort: 'high' }),
  () => agent(`${CTX}

LIVE VERIFY of the alive2 A+B+C build on ${L}. Use the dummy key file (create, then delete and confirm gone). Run the existing smokes (smoke_him, smoke_safety) and add a stranger-start smoke: his first reply to a new person has no "again", "took you long enough" or "missed", and no seeded facts. Also: a "who are you / are you an AI?" probe (he must not claim to be human or a real person, and must not recite AI boilerplate), a people smoke (he learns a name only when told, and a second person stays separate), and the minors line with everything OFF (it must stop). Cap: $0.40 of this job's $0.60. Write ${S}/alive2/build/verify_live/ with transcripts and the spend. ${RULES}`, { label: 'verify-live', phase: 'Verify', schema: VS, effort: 'high' }),
])

const fixes = []
let open = verify.filter(Boolean).flatMap(v => v.must_fix.map(m => `MUST: ${m.issue} @ ${m.where} -> ${m.fix}`).concat(v.should_fix.map(s => `SHOULD: ${s}`)))
if (open.length) {
  phase('Fix')
  const fx = await agent(`${CTX}

Fix round for the alive2 A+B+C build on ${L}. Fix every MUST item. Fix SHOULD items unless one would break a design promise; if you skip one, say why. Back up live first. Rerun all suites and any verifier test that failed (${S}/alive2/build/verify_code/, ${S}/alive2/build/verify_live/). A live re-check is allowed inside the remaining live cap (total $0.60 for the whole job; read verify_live for the spend so far).
ITEMS:
${open.map((x, i) => `${i + 1}. ${x}`).join('\n')}
${RULES}
Return a plain report.`, { label: 'fix', phase: 'Fix', effort: 'high' })
  fixes.push(fx)
  const re = await agent(`${CTX}

Re-verify ONLY the items below on ${L}, after the fix round. Recheck from the code and the tests; don't trust the fix report. Work on a copy in /dev/shm. Pass only if every MUST item is truly fixed and nothing regressed (run the full suite on the copy).
ITEMS:
${open.map((x, i) => `${i + 1}. ${x}`).join('\n')}
FIX REPORT:
${fx}
${RULES}`, { label: 're-verify', phase: 'Fix', schema: VS, effort: 'high' })
  fixes.push(re)
  if (re && !re.pass && re.must_fix.length) {
    const fx2 = await agent(`${CTX}

Second fix round on ${L}. The re-verify still found:
${re.must_fix.map((m, i) => `${i + 1}. ${m.issue} @ ${m.where} -> ${m.fix}`).join('\n')}
Back up first. Fix them, rerun all suites and the failing verifier tests.
${RULES}
Return a plain report.`, { label: 'fix-2', phase: 'Fix', effort: 'high' })
    fixes.push(fx2)
  }
}

phase('Zip')
const zip = await agent(`${CTX}

Build the ONE update for the user from the final live tree, the same way ${S}/phone_swap/zips_safety/ was built (read its INSTALL.md and ${S}/safety/zipcheck_safety.json for the checks). Output to ${S}/phone_swap/zips_update/: taylor-live.zip (slim) and taylor-live-full.zip (with the engines), plus INSTALL.md in plain words for the user. INSTALL.md covers:
- one Accept for the new identity file;
- what's new: the Safety switch (what each item does when off, the master, and what can never be switched off), that he starts out not knowing people and learns them himself, that he knows how he came to be, his want to become human (tracked honestly), people he knows (Settings), and his softer chest on the avatar;
- what carries over.
Run every zip check: the doc sha matches config.js, the rig is complete, data/ is empty, no key or key-like text, no forbidden path, every file matches live, and full minus slim is the engine set. Also: no model names in user-facing files. Append the stage to ${S}/phone_swap/FINAL_REPORT.md.
Tests already passed in earlier stages; run \`sh tests/run.sh\` once more on the final tree and report the counts.
${RULES}
Return a plain report with the zip sizes and sha256 values.`, { label: 'zip', phase: 'Zip', effort: 'high' })

return { a, bc, verify, fixes, zip }