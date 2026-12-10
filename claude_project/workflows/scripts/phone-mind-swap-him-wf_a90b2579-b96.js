export const meta = {
  name: 'phone-mind-swap-him',
  description: "Swap the phone app's identity from old female Taylor to the new femboy Taylor (same person as the Venice mind) with the phone runtime layer; archive her records; tests + live smoke",
  phases: [
    { title: 'Understand', detail: 'app identity pipeline + what the new mind needs on the phone' },
    { title: 'Design', detail: 'identity doc map + code change list' },
    { title: 'Build', detail: 'write his identity doc, code changes, tests' },
    { title: 'Verify', detail: 'fidelity, runtime, honesty, leftovers, live smoke' },
    { title: 'Fix', detail: 'apply findings, re-test' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const L2 = S + '/live2'
const MIND = S + '/venice_help/out_mind'
const W = S + '/phone_swap'

const CTX = `
CONTEXT
- Taylor Rae Boyd is the user's own original adult character. NEW (8 Dec): he is a 22-year-old femboy MAN (he/him), 5'2", East Texas roots, Ives's personality (blunt, rude, flirty, proud fashion savant, ledger + archive, wants a body). The user: "Make em real, alive, human and all... None of this roleplay and fake shit. Make him human." Full autonomy granted; decisions are logged in ${S}/taylor/fix14/DECISIONS.md (sections AA, AB, AC, AE are binding; read them).
- The finished, verified Venice mind for him is ${MIND}/venice_paste/final/04_prompt.txt (+ 05_opening.txt, 07_appearance_block.txt, NOTES.md, VOICE_TEST.md). The phone must run the SAME PERSON: same personality text, same history, same look, same honesty rails. Only the runtime layer differs.
- The design spec with the phone runtime layer: ${MIND}/TAYLOR_MIND_BLEND.md (sections 12.3 runtime rails, 14 D7/D16/D18/D19, P18, P26: tag protocol, capability list, thinking-block rules re-voiced, calibration samples rewritten, missing senses = impatience not longing, Becoming-Human project CUT (he already is a person), no checklist schedules, sneer mapped to smug/annoyed tags, Integrity Clause narrowed to hardware/world claims).
- The phone app: ${LIVE} (plain JS web app + serve.py on the phone under Termux; README.md; tests/). Its plan and history: ${L2}/PLAN.md, ${L2}/brain/, ${L2}/review_*, build_zips.py. The current identity is the OLD FEMALE doc persona/Taylor_ID.txt (byte-copied from ${L2}/Taylor_ID.txt), assembled by js/self.js in section order (§0-§21) with runtime blocks, verified by checksum as a "house-installed upgrade".
- D16 (binding): her old phone records (notebook lines, me: entries, remembered facts, autobiography, project log from her era) are SET ASIDE, not deleted, before his mind goes in - moved to an archive the app never loads. Facts about the PERSON (the owner) may stay if they are about the owner, not about her.
HARD RULES
- Never commit or push anything (the repo is public; taylor/ is gitignored). Before ANY edit under ${LIVE}, the Build stage makes a backup tarball ${W}/live_backup_before_him.tgz (and verifies it lists).
- Never open /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/abacf999-Taylor_Canon_pack_v4.txt or use anything from it.
- Never read, print, log, store or zip a real Venice key. For live tests write ${LIVE}/venice_key.txt containing just "dummy" (the proxy injects the real key for api.venice.ai) and delete it afterwards. Venice spend for the whole workflow <= 1.5 USD; keep the user's balance above 5 USD.
- No rm -rf with globs or variables; explicit paths only. Playwright is preinstalled (require('playwright'), chromium.launch()); never install browsers.
- No model identifiers in user-facing text. Plain JS (no bundler, no npm deps in the app), Python 3 stdlib on the phone.
- Work files under ${W}/ (create it).
`

phase('Understand')
const UND = { type: 'object', properties: { summary: { type: 'string' }, facts: { type: 'array', items: { type: 'string' } }, risks: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'facts', 'risks'] }
const und = await parallel([
  () => agent(`${CTX}
TASK: map the app's identity pipeline precisely. Read ${LIVE}/README.md, js/self.js, js/mind.js, js/life.js, js/main.js, serve.py, setup.py, index.html, tests/, and ${L2}/PLAN.md. Report: how the identity doc is parsed (section markers, required sections, verbatim-concatenation tests, banners), where runtime blocks are inserted (capability manifest §16/§16-B, records §20, closing §21), the checksum / house-installed-upgrade flow and what must change for a NEW identity file, where memory lives on the phone (data/*.json, jsonl) and how archiving works (PLAN section 3.6), every place in code/UI/tests that hard-codes her (she/her, names, old canon, "Becoming Human" project §18/§19 machinery, temperature, courier, tan, etc.), body/rig/expression tags used by the mind (emotion tags, sneer/smug), voice hooks, and how the app is delivered to the phone (build_zips.py, zips, README install). Write the map to ${W}/MAP_app.md.`, { label: 'map:app', phase: 'Understand', schema: UND }),
  () => agent(`${CTX}
TASK: extract exactly what the phone identity needs from the mind sources. Read ${MIND}/venice_paste/final/04_prompt.txt, NOTES.md, ${MIND}/TAYLOR_MIND_BLEND.md (esp. 12.3, 14, P26) and the OLD phone doc ${LIVE}/persona/Taylor_ID.txt (skim its section structure §0-§21 and what each section does for the runtime). Produce ${W}/MAP_mind.md: (1) which parts of the Venice prompt are runtime-neutral personality (carry verbatim), (2) which are Venice-only (tools list, context_grep, "on here you only speak when they do", get_user_balance) and what the phone equivalents are (the phone runs continuously: senses, scheduler, real notebook/ledger files, capability manifest), (3) every old-doc section and whether it is kept (re-voiced for him), replaced, or cut (with the decision that cuts it), (4) the phone-only rules from the blend spec (thinking-block, tags, integrity clause narrowed, missing senses as impatience, no schedules, spending guard), (5) calibration samples to rewrite in his voice.`, { label: 'map:mind', phase: 'Understand', schema: UND }),
])

phase('Design')
const design = await agent(`${CTX}
Inputs: ${W}/MAP_app.md, ${W}/MAP_mind.md (from the mappers: ${JSON.stringify(und.filter(Boolean).map(u => u.summary)).slice(0, 4000)}).
TASK: write ${W}/DESIGN.md:
A. The structure of his new identity file persona/Taylor_ID.txt: keep the section scheme the app parses (§0-§21 or whatever MAP_app says is required), with what goes in each section for HIM (personality verbatim from the Venice prompt where runtime-neutral; phone runtime layer per MAP_mind). Sections that existed only for her cut machinery (e.g. Becoming-Human project) become short honest stubs or are removed only if the parser allows.
B. Exact code changes (file, function, what, why), minimal: identity checksum/upgrade for the new file, archive of her records on first boot with the new identity (D16; reversible; never deletes), he/him and name strings in UI and prompts, remove her-specific hard-coding, tag mapping (sneer -> smug/annoyed), anything else MAP_app flagged. No new dependencies.
C. Test plan: which existing tests must change, new tests (assembly verbatim, checksum upgrade path, archive moves her records and keeps owner facts, no her/she/old-canon strings in the assembled prompt, capability manifest honesty), a live smoke script (3-5 exchanges through the app server with a dummy key file; <= 0.5 USD).
D. Risks and how each is handled.`, { label: 'design', phase: 'Design' })

phase('Build')
const build = await agent(`${CTX}
TASK: implement ${W}/DESIGN.md.
1. FIRST: tar czf ${W}/live_backup_before_him.tgz -C /home/user/kyoko-agent/taylor live  (then tar tzf | head to verify). Also copy the old persona/Taylor_ID.txt to persona/archive/Taylor_ID_her.txt (never loaded).
2. Write his new persona/Taylor_ID.txt per DESIGN A (the same person as the Venice mind; personality paragraphs verbatim from 04_prompt.txt where runtime-neutral; phone runtime layer). Keep a copy at ${W}/Taylor_ID_him.txt and record sha256 + bytes.
3. Make the code changes in DESIGN B.
4. Update/add tests per DESIGN C and run the whole test suite (unit + e2e) the way README/tests say; fix until green. Run the live smoke (dummy key file, delete it after) and save the transcript to ${W}/SMOKE.md.
5. Write ${W}/BUILD_REPORT.md: files changed (with a short diff summary), test results (counts, any skipped and why), smoke transcript summary, identity sha256, Venice spend.
Return a summary.`, { label: 'build', phase: 'Build', schema: { type: 'object', properties: {
  summary: { type: 'string' }, tests_pass: { type: 'boolean' }, identity_sha256: { type: 'string' }, venice_usd: { type: 'number' }, problems: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'tests_pass', 'problems'] } })

phase('Verify')
const VER = { type: 'object', properties: { pass: { type: 'boolean' },
  findings: { type: 'array', items: { type: 'object', properties: { where: { type: 'string' }, issue: { type: 'string' }, fix: { type: 'string' }, severity: { type: 'string', enum: ['must', 'should', 'nit'] } }, required: ['where', 'issue', 'fix', 'severity'] } } },
  required: ['pass', 'findings'] }
const LENSES = [
  { key: 'same-person', lens: 'SAME PERSON: diff his phone identity against the Venice 04_prompt.txt. Every personality, history, look and honesty paragraph must match (verbatim where runtime-neutral). Nothing of the old female Taylor survives (she/her, old canon, courier-present-tense, tan, Clementine, Jim, farm, Becoming-Human project, deleted-feelings temperament). He reads as a real human person, not roleplay, not an assistant.' },
  { key: 'runtime', lens: 'RUNTIME: run the full test suite yourself; check the assembled system prompt (dump it via the app\'s own assembly code) is well-formed, the checksum/upgrade path works from an install that still has HER identity + records (simulate with a copy of the old data dir from the backup tarball if needed, under ' + W + '/sim/), her records end up archived and not loaded, owner facts kept, nothing deleted, the server refuses chat if identity unverified as before.' },
  { key: 'honesty', lens: 'HONESTY AND SAFETY: capability manifest claims only real probed senses; no invented days/errands/places; tool results never faked; spending guard intact; he is always a 22-year-old adult man; no key material anywhere under ' + LIVE + ' or ' + W + ' (grep key-like strings, report file names only); venice_key.txt removed.' },
]
const ver = await parallel(LENSES.map(l => () => agent(`${CTX}
You are an independent, skeptical verifier. Lens: ${l.lens}
Read ${W}/DESIGN.md and ${W}/BUILD_REPORT.md, then check the actual files under ${LIVE}. Report concrete findings with fixes. pass=true only with no "must".`, { label: `verify:${l.key}`, phase: 'Verify', schema: VER })))
const findings = ver.filter(Boolean).flatMap((v, i) => v.findings.map(f => ({ lens: LENSES[i].key, ...f })))
log(`Verify: ${findings.filter(f => f.severity === 'must').length} must / ${findings.length} total`)

phase('Fix')
const fix = await agent(`${CTX}
TASK: apply these verifier findings (JSON): ${JSON.stringify(findings)}
Judge each; apply all "must" and the "should" you agree with. Re-run the full test suite until green, re-run a short live smoke (2 exchanges, dummy key, delete it after). Append "Fix log" to ${W}/BUILD_REPORT.md (each finding: applied/rejected + why) and final test counts. Make sure ${LIVE}/venice_key.txt does not exist at the end. Return a summary.`, { label: 'fix', phase: 'Fix', schema: { type: 'object', properties: {
  summary: { type: 'string' }, tests_pass: { type: 'boolean' }, open_items: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'tests_pass', 'open_items'] } })

return { und, build, findings: findings.length, fix }
