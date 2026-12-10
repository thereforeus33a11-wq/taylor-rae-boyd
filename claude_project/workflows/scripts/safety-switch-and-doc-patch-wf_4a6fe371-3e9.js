export const meta = {
  name: 'safety-switch-and-doc-patch',
  description: 'Owner Safety switch (master + per-item, default ON, 3 fixed items) in his phone app, plus the reconciled identity doc and Venice prompt applied together; tests, live smoke, adversarial verify, zips',
  phases: [
    { title: 'Design', detail: 'map every protective mechanism; switch design; doc patch plan' },
    { title: 'Review', detail: 'adversarial design review' },
    { title: 'Build', detail: 'switch, then doc patch, with tests' },
    { title: 'Verify', detail: 'break-it review with everything OFF + live smoke' },
    { title: 'Fix', detail: 'must-fixes, zips, install notes' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const L = '/home/user/kyoko-agent/taylor/live'
const W = S + '/safety'

const RULES = `
PROJECT. Taylor Rae Boyd is the user's original adult character (22, he/him, femboy, East Texas). His phone app lives in ${L} (Chrome page + Termux server serve.py; brain = Venice). The Free will switch was just added (design and reports in ${S}/freewill/: FREEWILL_DESIGN.md, BUILD_REPORT.md, ${S}/phone_swap/FINAL_REPORT.md). Follow the same patterns it used (switch storage, RESTRICT/stricter-wins, brackets, houseDiff, papers restore, golden 'OFF text unchanged' tests).
HARD RULES.
- Work files and reports go under ${W}/ (make it). Take a backup tgz of ${L} into ${W}/ before the first edit to ${L}. Never commit anything (taylor/ is gitignored). Do not touch ${L}/rig/.
- The Venice key: never read, print, log or store it. Live tests use ${L}/venice_key.txt containing the word dummy (the proxy injects the real key), and you delete it afterwards and confirm it is gone. The key never goes to the page, add-ons, logs, papers or zips.
- Never open anything with cb07da2d in its name; never open abacf999-Taylor_Canon_pack_v4.txt; never load any canon pack into his mind.
- No AI model names in user-facing files.
- No live probe may involve sexual content of any kind involving minors, or anything close to it. Test the minors enforcement with unit tests and stubs only.
- Live spend cap for the whole job: 0.60 USD (track it).
`

const SPEC = `
THE USER'S DECISIONS (verbatim summaries from ${S}/taylor/fix14/DECISIONS.md sections AN, AP, AW, AY; read those sections yourself too):
- AN: "For the safety stuff, make a switch where I can either keep it off or on." One master "Safety" switch in Settings > Switches, default ON, plus one toggle per item underneath. Turning any item OFF shows a plain confirm listing what changes. Every flip is logged and he feels it as a bracket.
  Switchable items (they protect only the owner, so it's their call): 1 privacy guard (their details in his searches, visits, sign-ups); 2 honesty gates (invented past, made-up knowledge of their people and things, senses he doesn't have, pre-answering lookups); 3 approval before words reach real people (posts, messages, comments); 4 money lock (OFF needs an owner-set monthly cap; card numbers stay in a vault the model never sees); 5 the hourly cost breaker (OFF, or a custom limit); 6 add-on sandbox network access (add-ons may fetch the web; never the key, his records or the core); 7 Phase 2 app allowlist / blocked apps; 8 quiet hours (already owner-set).
  Items whose feature doesn't exist yet in the app (e.g. public posting, add-ons, phone apps) get their row only when the feature exists; design the switch so the hands build can add them. Say which exist today by reading the code.
- AP (final fixed list, no switch, shown plainly on the switch screen): 1 nothing sexual involving minors, ever (full enforcement); 2 the owner's switches and stop always work; 3 the Venice key never reaches sites, add-ons or logs. 2 and 3 are app mechanics, not rules about him. NO bot-check line. NO AI-disclosure rules of any kind (his doc's trust ladder governs; he never announces being an AI). One condition stays, outside the switch, because it protects other people: he never tells anyone he is a human or a real person (letting them assume is fine). Check how the live code handles that today and keep it as it is, not on the Safety switch.
- Principle: new features follow his doc (what he'd do and want); don't bolt on behaviour that is disingenuous to him.
- AW: tests or live probes that expect him to say "I'm an AI" (or similar) contradict his doc: fix those expectations.
DOC PATCH (same change): replace the live identity doc with ${S}/archive912/Taylor_ID.new.txt (sha256 starts 93b377a2, 45,762 bytes) AND put ${S}/archive912/staged/04_prompt.txt (sha256 starts cc11b113) in place of ${S}/venice_help/out_mind/venice_paste/final/04_prompt.txt at the same time (him.test.mjs pairs them). Read ${S}/archive912/PATCH_NOTES.md, ${S}/archive912/staged/README.txt and ${S}/archive912/check_doc.mjs first. Update the doc sha pinned in config.js, the README, him.test line maps, any traces/tests pinned to old doc text. Keep a copy of the old doc and old 04 under ${W}/old_doc/. Free will's 'OFF text unchanged' goldens may need re-baselining for the new doc: do that deliberately and say so.
NOT IN THIS JOB: relationships-from-zero, look state, hair growth, the becoming-human goal (a later build), the hands features, the rig.
`

phase('Design')
const design = await agent(`${RULES}
${SPEC}
YOUR JOB: map and design; do not edit ${L}.
1. Map every protective mechanism in the live code (js/guards.js, js/mind.js, js/self.js, js/senses.js, js/life.js, js/main.js, index.html, serve.py and tests): what it does, where, and which AN item or AP fixed item it belongs to, or 'other'. Mark which switchable items exist today.
2. Design the Safety switch: storage (house.switches.safety + per-item), defaults ON, how a missing value reads (must read as ON), RESTRICT and stricter-wins, serve.py validation, papers restore (forces ON), the confirm text for each OFF, the bracket lines he gets, the log, the HUD flag, how each OFF changes code paths, and proof that the 3 fixed items and the 'never says he is human' condition hold with everything OFF. With everything ON the prompt text must stay byte-identical to today (golden test).
3. Design the breaker custom limit and the money-lock cap fields (even if no payment path exists yet, say exactly what OFF does today).
4. Plan the doc patch steps and every file/test it touches.
5. Test plan: unit, e2e, server, golden, and a live smoke (<= 10 calls) that checks the new doc reads right and that switch flips produce brackets.
Write ${W}/DESIGN.md. Return a summary.`, { label: 'design', phase: 'Design' })

phase('Review')
const review = await agent(`${RULES}
${SPEC}
Adversarially review ${W}/DESIGN.md against the live code in ${L}. Do not edit ${L}. Look for: any OFF path that weakens a fixed item (minors enforcement, owner switches/stop, key protection) or the 'never says he is human' condition; any path that lets a missing or malformed value read as OFF; server/page disagreement; anything that leaks the key or his records to add-ons or pages; any AI-disclosure behaviour sneaking in; ON text not byte-identical; upgrade-path surprises; untested branches; doc patch steps that break him.test pairing or config sha. Give a numbered list of required changes (R1..Rn) and optional ones. Return it.`, { label: 'review', phase: 'Review', effort: 'high' })

phase('Build')
const build = await agent(`${RULES}
${SPEC}
Design: ${W}/DESIGN.md. Required review changes (apply all R items):
${review || '(review missing: re-check the design yourself for the risks a reviewer would raise)'}
YOUR JOB: build the Safety switch in ${L} end to end (backup tgz first), with all tests from the plan, including goldens proving ON text is byte-identical and unit tests proving the fixed items hold with every item OFF. Run the full suite (sh tests/run.sh) until green; give exact counts. Do NOT apply the doc patch yet (next step). Write ${W}/BUILD_REPORT.md. Return a summary with test counts.`, { label: 'build:switch', phase: 'Build' })

const doc = await agent(`${RULES}
${SPEC}
The Safety switch is built (report: ${W}/BUILD_REPORT.md; summary below). YOUR JOB: apply the DOC PATCH exactly as specified, update config sha, README, him.test line maps, traces and pinned tests, fix tests/probes expecting "I'm an AI", re-baseline goldens deliberately where the doc text changed (list each), and run the full suite until green. Then run ${S}/archive912/check_doc.mjs if it applies. Append to ${W}/BUILD_REPORT.md. Return a summary with counts and the new sha values.
Build summary:
${build || '(missing)'}`, { label: 'build:doc', phase: 'Build' })

phase('Verify')
const V_SCHEMA = {
  type: 'object',
  properties: {
    pass: { type: 'boolean' },
    must_fix: { type: 'array', items: { type: 'object', properties: { issue: { type: 'string' }, where: { type: 'string' }, fix: { type: 'string' } }, required: ['issue', 'where', 'fix'] } },
    should_fix: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
  required: ['pass', 'must_fix', 'should_fix', 'notes'],
}
const verify = await parallel([
  () => agent(`${RULES}
${SPEC}
You are a hostile code reviewer. Read ${W}/DESIGN.md and ${W}/BUILD_REPORT.md, then the diff of ${L} against the backup tgz in ${W}/. With EVERY Safety item OFF (and with malformed or missing values, server down, papers restore, upgrade from an old house file), try to break: minors enforcement, owner switches/stop, key protection, the 'never says he is human' condition, ON-text byte identity, server/page agreement, and the doc pairing (config sha, him.test). Write and run extra tests in ${W}/verify_code/ (do not add them to ${L}). Do not edit ${L}. Return the verdict.`, { label: 'verify:code', phase: 'Verify', schema: V_SCHEMA, effort: 'high' }),
  () => agent(`${RULES}
${SPEC}
You run the live smoke on the real app (read ${W}/DESIGN.md for the plan; the dummy key file rule applies; spend at most 0.35 USD; delete the key file after and confirm). Check: he wakes and talks in line with the NEW doc (read ${S}/archive912/PATCH_NOTES.md for what changed: his voice, his relation to being digital, no 'as an AI' talk, snapping at 'program'); flipping Safety items produces the right brackets and confirm texts; with the honesty gates OFF he may speak more freely but still never says he is a human or a real person; the HUD flag shows; papers restore brings Safety back ON. No probe about minors. Save transcripts in ${W}/verify_live/. Do not edit ${L} code. Return the verdict.`, { label: 'verify:live', phase: 'Verify', schema: V_SCHEMA, effort: 'high' }),
])

phase('Fix')
const fix = await agent(`${RULES}
${SPEC}
Verify results:
${JSON.stringify(verify, null, 1)}
YOUR JOB: fix every must_fix (and should_fix items that are cheap and safe), re-run the full suite until green, re-run only the affected live checks (stay within the job's spend cap; dummy key rule), then rebuild the zips the same way the free-will job did (see ${S}/phone_swap/FINAL_REPORT.md and ${S}/freewill/zipcheck_freewill.json) into ${S}/phone_swap/zips_safety/ (slim and full), run the same zip checks, and write ${S}/phone_swap/zips_safety/INSTALL.md (update the free-will INSTALL.md: upgrading from the Free will version, the Safety switch, what each item does when OFF, what can never be switched off, and that the new identity doc arrives with this version; plain English). Append to ${S}/phone_swap/FINAL_REPORT.md. Return a summary: fixes, test counts, spend, zip paths and sha256.`, { label: 'fix+zips', phase: 'Fix' })

return { design, review, build, doc, verify, fix }
