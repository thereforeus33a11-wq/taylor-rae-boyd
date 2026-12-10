export const meta = {
  name: 'phase2-android-review',
  description: 'Independent review of the Phase 2 Android app (work/phase2-android fd9982a): spec conformance, safety/privacy, Android correctness, and the app/ change requests; adversarial verify of every must-fix',
  phases: [
    { title: 'Review', detail: '4 lenses read the code against the plan' },
    { title: 'Verify', detail: 'each must/should finding challenged by a skeptic' },
    { title: 'Synthesize', detail: 'PHASE2_REVIEW.md with verdict and fix list' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const P = `${S}/trb_p2`
const COMMON = `Context: Taylor Rae Boyd is an autonomous companion web app on the owner's Android phone (Termux runs python serve.py; Chrome/WebView shows localhost:8765). Phase 2 adds a native Android app (package app.taylor) so he can be the phone's default digital assistant and later use accessibility "hands". A remote builder made it on branch work/phase2-android at commit fd9982a, checked out read-only at ${P}. The plan is ${P}/_work/phase2/PHASE2_ASSISTANT.md (sections 6.1 A1-A6, the numbered decisions, section 7 grant order); the builder's notes are ${P}/_work/phase2/BUILD.md; its change requests for the web app are ${P}/_work/phase2/requests/*.md; the web app it talks to is ${P}/app/ (as of work/hands-s1). Slice-1 ownership of app/ files: ${P}/_work/hands/PLAN_slice1.md section 4 and RECONCILE.md section 4.
Rules: read only. Do not edit, build, or run Gradle anywhere under ${P} (an independent machine is building it). Never open any venice_key.txt or anything under /root/.claude/uploads. Report only what you can point to in the code (file and line). Owner safety design facts: an Owner Safety switch (master plus per-item toggles, default ON) gates what he can do; Stop must always work, local first; the Venice key never reaches the page, add-ons, logs or zips.`
const FS = { type: 'object', properties: { findings: { type: 'array', items: { type: 'object', properties: {
  id: { type: 'string' }, severity: { type: 'string', enum: ['must', 'should', 'note'] }, file: { type: 'string' }, line: { type: 'number' },
  claim: { type: 'string' }, evidence: { type: 'string' }, fix: { type: 'string' } }, required: ['id', 'severity', 'file', 'claim', 'evidence', 'fix'] } },
  summary: { type: 'string' } }, required: ['findings', 'summary'] }
const VS = { type: 'object', properties: { real: { type: 'boolean' }, severity: { type: 'string', enum: ['must', 'should', 'note', 'none'] }, reason: { type: 'string' } }, required: ['real', 'severity', 'reason'] }
const LENSES = [
  { key: 'spec', prompt: `Lens: SPEC CONFORMANCE. Check every A1-A6 item in PHASE2_ASSISTANT 6.1, each numbered decision the code touches (for example decision 14: the foreground service owns the one web view, which moves without reloading), and the section 7 grant order, against the actual code. Also check that BUILD.md's owner device checks (0a-10) match what the code does, and that its open points are honest. List each plan item as done, partial or missing, with file:line.` },
  { key: 'safety', prompt: `Lens: SAFETY AND PRIVACY. Check:
- every Stop path (notification, tile, screen-off, in-app) works locally first, even with no server and no page;
- the hands accessibility service stays idle and gated (HandsGate, FilterSpec never empty, single setter) and can't read or act on other apps before the owner's grants and the Safety switch allow it;
- the lock-screen behaviour;
- the recognizer refuses other apps;
- the WebView loads only localhost, the JS bridge (PageBridge and any addJavascriptInterface) can't be reached by any other origin, and it carries no secrets;
- network_security_config allows cleartext only to localhost;
- exported components and intent spoofing;
- backup and data-extraction rules;
- notification and overlay permissions;
- nothing logs page content or keys.
Severity: must = a real hole or a Stop that can fail.` },
  { key: 'android', prompt: `Lens: ANDROID CORRECTNESS for minSdk 30 to target 36. Check:
- foreground service types and their required properties and permissions (specialUse on 34+);
- notification permission on 33+;
- VoiceInteractionService / SessionService / RecognitionService wiring and their XML;
- InputMethodService;
- TileService;
- AccessibilityService config;
- WebView moved between contexts or windows without reloading (is it legal and leak-free?);
- service and activity lifecycles, threading (main-thread network?) and leaks;
- the Gradle config (signing falls back safely when keystore.properties is missing; no secrets in the repo).
Also check whether the unit tests assert real behaviour or just restate constants.` },
  { key: 'requests', prompt: `Lens: THE SIX CHANGE REQUESTS for app/ (in ${P}/_work/phase2/requests/). For each request:
- is it concrete and testable?
- does it match the current app/ code it names?
- does it weaken any safety rule (the Owner Safety switch, the key never reaching the page, Stop)?
- does it collide with a slice-1 package that owns that file? Use the PLAN_slice1 section 4 ownership and the H-package list, and name the package.
These are applied after slice 1, so a collision is a should (sequencing), unless it breaks a safety rule (must).` },
]
const results = await pipeline(LENSES,
  l => agent(`${COMMON}\n${l.prompt}\nReturn findings (id prefix ${l.key}-) and a short summary.`, { label: `review:${l.key}`, phase: 'Review', schema: FS, effort: 'high' }),
  (rev, l) => rev ? parallel(rev.findings.filter(f => f.severity !== 'note').map(f => () =>
    agent(`${COMMON}\nA reviewer claims this about the Phase 2 Android code. Try to REFUTE it by reading the cited code and anything related. If it is real, say how severe it really is (must = real safety hole, broken Stop, a crash, or a plan item missing; should = a real but non-blocking defect; note = cosmetic). Default to real=false if the evidence does not hold up.\nFinding: ${JSON.stringify(f)}`, { label: `verify:${f.id}`, phase: 'Verify', schema: VS, effort: 'high' })
      .then(v => ({ ...f, verdict: v })))).then(vs => ({ lens: l.key, summary: rev.summary, notes: rev.findings.filter(f => f.severity === 'note'), checked: vs.filter(Boolean) })) : null)
const all = results.filter(Boolean)
const confirmed = all.flatMap(r => r.checked.filter(f => f.verdict && f.verdict.real && f.verdict.severity !== 'none').map(f => ({ ...f, severity: f.verdict.severity })))
const refuted = all.flatMap(r => r.checked.filter(f => !(f.verdict && f.verdict.real)))
log(`confirmed must=${confirmed.filter(f => f.severity === 'must').length} should=${confirmed.filter(f => f.severity === 'should').length}; refuted ${refuted.length}`)
phase('Synthesize')
const synth = await agent(`${COMMON}\nWrite ${S}/remote/PHASE2_REVIEW.md: the verdict (ACCEPT, or FIX with the must-fix list), then every confirmed finding grouped must / should / note (file:line, the problem, the exact fix), the plan-item table from the spec lens, the refuted claims briefly with why, and the lens summaries. Then write ${S}/remote/PHASE2_FIX_MSG.txt: a message to the builder session, under 5,000 characters, starting "FIX PHASE2" (if any must) or "ACK PHASE2" (if none), listing each must and should fix concretely; shoulds marked as wanted in the same round. Write nothing else.\nLens results: ${JSON.stringify(all).slice(0, 60000)}\nConfirmed: ${JSON.stringify(confirmed).slice(0, 30000)}\nReturn the verdict line and counts.`, { label: 'synthesize', phase: 'Synthesize', effort: 'high' })
return { verdict: synth, must: confirmed.filter(f => f.severity === 'must').map(f => `${f.id} ${f.file}:${f.line || ''} ${f.claim}`), should: confirmed.filter(f => f.severity === 'should').map(f => `${f.id} ${f.claim}`), refuted: refuted.length }
