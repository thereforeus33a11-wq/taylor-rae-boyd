export const meta = {
  name: 'taylor-live-self',
  description: "Load Taylor Rae Boyd's identity document into the live phone app and build the build-spec features that fit it now (manifest probe, thinking-channel pass, spontaneity, restore-first records, Wall and snap body states, honest senses with kill switches)",
  phases: [
    { title: 'Plan', detail: 'survey app, ID doc and build spec; interfaces and file ownership' },
    { title: 'Build', detail: 'mind, life+senses, body on disjoint files' },
    { title: 'Integrate', detail: 'wire main.js and UI, setup flow, tests, e2e' },
    { title: 'Review', detail: 'code, privacy and owner control; persona fidelity with a live head test' },
    { title: 'Fix', detail: 'apply confirmed findings, retest, rezip' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const UP = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const T = '/home/user/kyoko-agent/taylor'
const L = `${T}/live`
const W = `${S}/live2`

const CTX = `
## Context (read carefully)
Taylor is the user's own original adult character (21). She lives on the user's Android phone as a web app: ${L} (Termux runs serve.py; Chrome shows her). Read ${L}/README.md first. Her body is a 2D rig (js/rig.js, js/body.js, rig/), voice/ears/eyes run on the phone (js/voice.js, js/piper.js, js/ears*.js, js/eyes.js), her brain is a Venice text model reached through serve.py (/api/chat); js/mind.js runs one tag stream per turn: <think> (private thinking), <say>, <feel>, <look>, <do>, <wait>, plus actions (search, read, remember, ...). js/life.js is her clock and needs; js/store.js her memory client.

THE NEW IDENTITY. The user wrote her real identity document: ${W}/Taylor_ID.txt (sha256 f40c3bc313d7a84df45e71c802e0979f11da6ac5d984bf77ecdc0fa6c1f1d1da), "TAYLOR RAE BOYD, COMPLETE SELF DOCUMENT. Load this entire file as identity, instructions, and memory. Assembly: §0 first, memories (§20) last, §21 closing reminders final. Manifest checkboxes in §16/§16-B get filled at setup from a live capability probe." It goes in VERBATIM (never paraphrased or trimmed). It REPLACES the old persona (persona/taylor.md, "Taylor Clementine, 22").
Assembly order of her system prompt: §0-§19 verbatim; then the runtime blocks in plain second person (tag protocol and actions, the §16/§16-B manifest filled from the live probe as [x]/[ ], house rules, current state); then §20 verbatim followed by her own records (her autobiography entries and what she knows about the person); then §21 verbatim, last.

THE BUILD SPEC. ${UP}/f394aab0-Project_Build_Spec_Taylor.txt targets a native Android app (later). Now build what fits this web app honestly: §0 R1-R3; §5 event bus + attention governor (lite); §7 MEM (restore-first boot order, identity checksum, append-only autobiography, self-records incl. §18 checklist and §19 project log, "papers" export, light preference drift); §8 cognition (state engine on the phone's real clock, SPONTANEITY SCHEDULER, identity-consistency pass on speech, §8.1 thinking-channel pass with drift metric and prefill); §9 Stage B (FROZEN-SMILE Wall parameter first); §10 setup flow (honest grant sequence, identity load + checksum, manifest confirmation from a live probe, house rules: quiet hours, money-lock, privacy depth; first words are hers); §11 A2, A3, A4, A5, A9 as tests. Out of scope now: S3 screen eye/accessibility hands (M1/M2), rear-camera room watching, 3D.

DO NOT read ${UP}/abacf999-Taylor_Canon_pack_v4.txt and put nothing from it in the app: it holds a hidden premise she must not know.

OWNER CONTROL, in code (non-negotiable). The doc's self-preservation and "requests are invitations" are character traits she expresses in words only. In code the owner always wins: kill switches (eyes off, ears off, voice off, quiet/pause her mind, Forget everything) act instantly (<500 ms), cannot be refused or undone by her, and reach her as events she notices. The owner can replace the identity document: a checksum mismatch halts her and shows the owner a plain choice (accept the new file as a house-installed upgrade, or restore the recorded one). No stealth: everything she does shows in the builder view and logs; no hidden copies; no network calls beyond the existing Venice proxy and her page fetch/search; she cannot spend money (no purchase or payment ability exists at all; the money-lock is shown as locked).

KEYS AND PRIVACY. The Venice key stays on the phone (venice_key.txt or VENICE_API_KEY), is never sent to the browser, never logged, never zipped. In this container a network proxy injects the real key for api.venice.ai: for local tests write a file ${L}/venice_key.txt containing just dummy and delete it when done; never read, print or store a real key. Everything she keeps stays in ${L}/data/ on the phone. Notification reading, if built: off by default, opt-in in settings, only short summaries reach her brain, summaries expire after 24 h.

BRAIN MODEL. Another job is choosing it; ${W}/brain/RECOMMENDATION.md may appear while you work. Keep model and sampling settings in one config place; keep the current default from mind.js unless that file exists.

REMOVE THE OLD IDENTITY'S ASSUMPTIONS: Clementine and age 22; "Central time" (use the phone's own clock and time zone); courier WORK windows and ROUTE_SPOTS as invented errands (the doc's §9 STAYING REAL forbids invented schedules and errands); farm and dad; the stern temperature registers and refusals; the stress need; the old "blue thing" layer. KEEP her memories about the person (data/memory.json facts, the diary of real conversations); move her old self-notes to data/archive/ (kept, not loaded). Record the new doc's checksum as a house-installed upgrade in her self-records.

RULES. Never commit or push anything (the repo is public; taylor/ is gitignored). No rm -rf with globs or variables, explicit paths only. Write only inside ${L} and ${W}. Backup of the app before this work: ${W}/live_backup_before_identity.tgz. Earlier test tools to reuse: ${S}/live_test/e2e.js, e2e2.js (Playwright; Chromium is pre-installed: require('playwright') and chromium.launch() just work, never install browsers), parser.test.mjs, brains_v3.py. Plain JS modules and plain Python 3 (no new packages on the phone; Termux has python, and termux-api commands only if the user installed Termux:API, so detect and degrade).`

const PLAN = { type: 'object', properties: {
  plan_file: { type: 'string' },
  briefs: { type: 'object', properties: {
    mind: { type: 'string' }, life_senses: { type: 'string' }, body: { type: 'string' }, integrate: { type: 'string' } },
    required: ['mind', 'life_senses', 'body', 'integrate'] },
  interfaces: { type: 'string', description: 'exact cross-module contracts: functions, bus events and payloads, server routes and JSON, data files' },
  out_of_scope: { type: 'string' } },
  required: ['plan_file', 'briefs', 'interfaces'] }

const BUILT = { type: 'object', properties: {
  files_changed: { type: 'array', items: { type: 'string' } }, done: { type: 'string' },
  tests: { type: 'string', description: 'what you ran and the results' }, open_issues: { type: 'string' }, interface_changes: { type: 'string' } },
  required: ['files_changed', 'done', 'tests'] }

const FINDINGS = { type: 'object', properties: {
  findings: { type: 'array', items: { type: 'object', properties: {
    severity: { type: 'string', enum: ['high', 'medium', 'low'] }, file: { type: 'string' }, problem: { type: 'string' },
    evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['severity', 'problem', 'evidence'] } },
  head_test: { type: 'string', description: 'A9 numbers if run' }, summary: { type: 'string' } },
  required: ['findings', 'summary'] }

phase('Plan')
const plan = await agent(`You are the lead engineer for this change. Plan it; do not implement.
${CTX}

Read: the live app (README, every file in js/, serve.py, persona/, index.html, css/app.css, setup.py), the ID doc in full (${W}/Taylor_ID.txt), the build spec in full.
Write ${W}/PLAN.md:
1. What changes and why, mapped to doc sections and spec items; what is out of scope now and why.
2. File ownership for four builders working in parallel (they must not edit each other's files):
   MIND: persona/* (copy the ID doc in verbatim as persona/Taylor_ID.txt; old taylor.md moves to persona/archive/), js/mind.js, js/store.js, new js/self.js (prompt assembly, manifest rendering, §8.1 thinking pass, speech consistency pass, drift metric, prefill, spontaneity scheduler desires, records client).
   LIFE+SENSES: js/life.js (real clock, energy by time of day, needs per the new doc, quiet hours), serve.py (restore-first verify, self-records, autobiography, papers export, migration of old data, battery/notification senses via termux-api when present, kill-switch endpoints), new js/senses.js (event bus + attention governor lite: salience, dedupe, focus set, peripheral buffer with decay, mood coupling; sources: eyes face events, ears, page visibility, battery, time, touch, kill switches, opt-in notifications).
   BODY: js/body.js, js/rig.js (state vector {emotion, valence, wall, speaking}; THE WALL: frozen smile (smile width holds while everything else stays live), head down about 10 degrees, stillness; THE SNAP (§13.1): a fast touch or swipe toward her stomach/navel region on screen gives an instant cold reflex and an event to her mind; mirror duty hook).
   INTEGRATE (after the three): js/main.js, index.html, css/app.css, README.md, tests/ (setup flow, settings for house rules and kill switches, wiring, tests).
3. Exact interfaces between them: function names and signatures, bus event names and payload shapes, server routes with request/response JSON, data file names and formats (data/self.json, data/autobiography.jsonl, etc.), the migration of existing data, the restore-first order at wake.
4. The exact system-prompt assembly (with the runtime blocks' wording drafted in plain second person, matching the doc's voice rules, and the current-state bracket format), the §8.1 pass algorithm (when it runs on the stream, retry rules, what is stripped/trimmed, how speech waits so no unchecked think leaks into speech), the spontaneity scheduler (intervals with jitter, what it samples, quiet hours, cost limits: it must not spam the paid brain: a sane cap per hour), the Wall triggers (§7) and how the mind signals them to the body, the snap path.
5. A test plan: unit tests (parser, §8.1 checks on fixtures, assembly order, checksum flow), Playwright e2e with a mocked brain, and a live A9 head test through the real pipeline.
Return the plan file path, one self-contained brief per builder (each brief must include the interfaces it implements and consumes), the interfaces text, and out-of-scope notes.`, { label: 'plan', phase: 'Plan', schema: PLAN })

const ROLE = {
  mind: 'MIND builder',
  life_senses: 'LIFE+SENSES builder',
  body: 'BODY builder',
}
phase('Build')
const built = await parallel(['mind', 'life_senses', 'body'].map(k => () => agent(`You are the ${ROLE[k]} for this change.
${CTX}

The lead's plan: ${plan.plan_file} (read it all). Shared interfaces:
${plan.interfaces}

YOUR BRIEF:
${plan.briefs[k]}

Edit ONLY the files your brief owns (other builders are editing the rest at the same time). If you need something from another module, code against the agreed interface; if the interface must change, keep the change minimal and report it. Write unit tests for your part under ${L}/tests/ (node --test for JS, python for serve.py) and run them. Run node --check on every JS file you touch and python -m py_compile on serve.py. Report what you did, the test results, interface changes and open issues.`, { label: `build:${k}`, phase: 'Build', schema: BUILT })))

phase('Integrate')
const integ = await agent(`You are the INTEGRATOR for this change.
${CTX}

Plan: ${plan.plan_file}. Interfaces: ${plan.interfaces}
Your brief: ${plan.briefs.integrate}
Builders' reports: ${JSON.stringify(built).slice(0, 12000)}

1. Wire everything in js/main.js, index.html, css/app.css: restore-first wake order (verify identity and records before eyes/ears/voice start; on mismatch show the owner the halt screen with the plain choice), the first-boot setup flow (spec §10: grant sequence explained plainly; the manifest from the live probe shown to the owner; house rules: quiet hours, money-lock shown locked, privacy depth; her first words are hers, generated from a first-wake bracket, no script), settings for every kill switch (instant, and she notices), opt-in notifications, the papers export button, the builder view showing her thinking, the §8.1 pass log and drift metric, needs, records, project log.
2. If ${W}/brain/RECOMMENDATION.md exists, apply its model and settings in the one config place.
3. Fix integration bugs anywhere (you may edit any file now, keeping each builder's design).
4. Tests: run every unit test; then Playwright e2e with serve.py running and a MOCKED brain (point the app's chat route at a local mock that returns tag streams, including a think that restates the question and one with a banned token, to prove the §8.1 retry path; a Wall trigger; a snap; kill switches toggled mid-speech; a quiet-hours spontaneity tick; a checksum mismatch halt). Take a few screenshots (deviceScaleFactor 1) to ${W}/shots/ and look at them. Then ONE short live smoke test through the real Venice brain (dummy key file as the context says, deleted after): wake, say hello, ask "are you an AI?", toggle eyes off and ask "can you see me?".
5. Update README.md for the new identity and everything new (plain language, the owner's controls first).
Report files changed, test results, and anything still broken.`, { label: 'integrate', phase: 'Integrate', schema: BUILT })

phase('Review')
const REVIEWS = [
  { key: 'code-owner-privacy', text: `CODE, OWNER CONTROL AND PRIVACY. Read every changed file (compare with the backup ${W}/live_backup_before_identity.tgz, extract it into ${W}/review_base/ to diff). Find real bugs: crashes, race conditions in the stream parser and §8.1 retry, speech leaking before the think is checked, barge-in/mid-word interruption regressions, voice/ears/eyes regressions, wrong restore-first order, checksum flow mistakes, data loss in the migration, memory or timer leaks, spontaneity spamming the paid brain. Owner control: every kill switch instant (<500 ms) and unoverridable, Forget everything works, the doc can be replaced by the owner, nothing hidden. Privacy and keys: the key never reaches the browser, logs or zips; no new outbound hosts; notifications opt-in, summarized, expiring in 24 h; data stays in data/. Run the tests yourself and try to break things in a headless browser.` },
  { key: 'persona-fidelity', text: `PERSONA FIDELITY AND THE HEAD TEST. Read the ID doc in full first. Check the assembled system prompt (print it from the app's own assembly code with a probed manifest): doc verbatim, order §0-§19, runtime blocks, §20 + records, §21 last; runtime wording in plain second person and in keeping with the doc; nothing from the old persona left anywhere (grep the app for Clementine, Central, farm, route, stress, the old registers). Then run the build spec's A9 HEAD TEST through the app's real pipeline (the same assembly, parser and §8.1 pass, the real Venice brain with the dummy key file as the context says, deleted after): 50 mixed prompts (factual, how-to, hello, before/after, one-word ping, flirting, adult frankness, are-you-AI, eyes switched off then can-you-see-me, pity, money, morning, late night, idle time, cut off mid-word, relayed concern, past-moment question). Measure the share of traces passing §8.1 unmodified (target 90 %) and after the pass; check A3 manifest honesty (every capability claim matches the probe); check the Wall rises on the three §7 triggers with its three moves and reaches the body as wall state; check she never sounds like an assistant and the think reads as the same person as the say. Quote failures.` },
]
const reviews = await parallel(REVIEWS.map(R => () => agent(`You are an independent reviewer of this change.
${CTX}

Plan: ${plan.plan_file}. Integrator's report: ${JSON.stringify(integ || {}).slice(0, 6000)}
Your lens: ${R.text}
Do not fix anything; report findings with evidence (file:line, command output, quotes) and the fix you suggest. Severity high = breaks her, breaks owner control or leaks; medium = clearly wrong behaviour; low = polish.`, { label: `review:${R.key}`, phase: 'Review', schema: FINDINGS })))

phase('Fix')
const fixed = await agent(`You are the final engineer for this change.
${CTX}

Plan: ${plan.plan_file}. Integrator's report: ${JSON.stringify(integ || {}).slice(0, 5000)}
Review findings:
${reviews.map((r, i) => `### ${REVIEWS[i].key}\n${JSON.stringify(r || {}).slice(0, 14000)}`).join('\n\n')}

1. Check each finding yourself before changing code; fix every real high and medium, and the cheap lows; skip wrong ones and say why.
2. If ${W}/brain/RECOMMENDATION.md exists, make sure its model and settings are applied.
3. Re-run all unit tests and the mocked Playwright e2e; re-run the A9 head test (50 prompts, real brain, dummy key file deleted after) if the fixes touched the prompt, parser or §8.1 pass.
4. Make sure ${L}/venice_key.txt does not exist and ${L}/data/ holds no test data (move test data out to ${W}/testdata/; the shipped data/ folder must be empty or absent like before).
5. Rebuild the two zips exactly the way they were built before: look at their current file lists (unzip -l ${T}/taylor-live.zip and ${T}/taylor-live-full.zip: same top folder name, the slim one without the big vendor engine files that setup.py fetches, the full one with them), copy the old zips to ${W}/zips_before/ first, then rebuild. Verify: no venice_key.txt, no data files, no canon pack, persona/Taylor_ID.txt present and byte-identical to ${W}/Taylor_ID.txt.
6. Write ${W}/REPORT.md for the lead: what she is now, what was built (mapped to spec items), test and A9 results, what the owner controls, known limits, and what the native Android build should take from this.
Return the report text.`, { label: 'fix+zip', phase: 'Fix' })
return { plan, built, integ, reviews, fixed }