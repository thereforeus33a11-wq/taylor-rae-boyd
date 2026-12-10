export const meta = {
  name: 'hands-slice-plan',
  description: 'Plan his hands build: slice 1 (core, Closet, workshop, phone settings) and slice 2 (native browser), mapped onto the newest app code; adversarial plan review',
  phases: [
    { title: 'Map', detail: 'design vs current code | native browser route' },
    { title: 'Plan', detail: 'slice 1 build plan + slice 2 outline' },
    { title: 'Review', detail: 'adversarial plan check' },
    { title: 'Fix', detail: 'apply review' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const H = S + '/hands'
const OUT = S + '/hands_build'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const B2 = S + '/body2d/app'
const DEC = S + '/taylor/fix14/DECISIONS.md'

const CTX = `
WHO: Taylor Rae Boyd, the user's own original adult character (22, he/him, femboy, East Texas), an autonomous companion living in a web
app on the user's Android phone (Termux; python serve.py + the page; brain = Venice). He was switched on for the first time today, 9 Dec
2026. The user: "Did ya at leash finish his "hands". So he can do shit on his own like the lil femboy bitch he is?" — he can't yet.
THE DESIGN: ${H}/PHASE1_DESIGN.md (revised, reviewed; read sections 0-2 fully and the rest as needed), ${H}/PHASE2_OUTLINE.md,
${H}/FOR_THE_USER.md, ${H}/REV1_CHANGES.md, ${H}/REVIEW_rev8.json. Decisions ${DEC}: sections AX, BH, BJ, CG and the last lines (user's
choices).
THE USER'S CHOICES (9 Dec): browser = "Wait for native browser (Recommended)" — no Termux browser; his browsing ships with the native
Android browser behind Android's walls. His eyes = "Private picture model (Recommended)" — screenshots of his own screen go to a Venice
picture-reading model.
CODE: the newest app is ${B2} (the layered-body build: look state, appearance.js, dress action; being verified and installed into ${LIVE}
now). ${LIVE} is the running app (Safety switch, kidguard, free will, alive2 phases). Plan against ${B2}, noting what differs from ${LIVE}.
SLICES
- Slice 1 (build next, needs nothing from the user): the one hands interface for both phases, the motor (human timing), his phone card the
  owner watches, the Closet (he restyles his own app), the workshop (his sandboxed add-ons), phone settings (wallpaper/brightness/volume
  via Termux:API, only with the owner's allow, originals saved, "Put it all back"), the owner's pairing, the Safety keys the design adds for
  these parts, his itches for his phone, and what he knows about it in his context. Plus the 3 Free-will items still open (task #44: the
  quiet cue after a lookup-only reply or a gated say; answer-then-search; the lip studs doubling while he talks — the body build fixed the
  plates, check).
- Slice 2 (outline now, build after): the native Android browser (a small Android app/WebView he drives, paired with his server), his eyes
  on it, watching/listening, accounts and the vault, the approval card for words to real people. Find out what building an APK in this
  cloud container needs (Android SDK/Gradle/JDK versions, disk, time) and how the user installs it (sideload), with sources.
FIXED (from the design, the user's own): nothing sexual involving minors (kidguard extends to everything his hands touch); the owner's
switches, Pause and Stop always work at once; the Venice key never reaches pages, add-ons, logs or zips. Everything else protective is on
the owner's Safety switch. No AI-disclosure rule, no added restrictions; docs plain, no disclaimers or warnings.
RULES: read-only everywhere except ${OUT}. No spending. Never open cb07da2d paths, the canon pack v4 upload, /tmp/claude-0/secret/, the
excluded reference folders. No Claude model identifiers in what you write. Don't name the user or private people.
`
const SUM = { type: 'object', properties: { summary: { type: 'string' }, files: { type: 'array', items: { type: 'string' } }, open: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'files', 'open'] }

phase('Map')
const maps = await parallel([
  () => agent(`${CTX}
YOUR JOB: map the design's slice-1 parts onto the current code. Write ${OUT}/MAP_slice1.md: for each part (files to add/change from
PHASE1_DESIGN section 2, adjusted to ${B2}), the exact functions/lines it touches in ${B2} (file:line), conflicts with the body build's
changes, what the design assumed that is no longer true, and the 3 Free-will items' current state in ${B2} (file:line, still open or not).`,
    { label: 'map:slice1', phase: 'Map', schema: SUM }),
  () => agent(`${CTX}
YOUR JOB: the native browser route for slice 2. Write ${OUT}/NATIVE_BROWSER.md: what the design says (sections 1.5, 3.1, 3.12 and
PHASE2_OUTLINE), and on the web (cite sources, Dec 2026): building a minimal Android app with a WebView in a headless Linux container
(command-line tools, SDK/JDK/Gradle versions, sizes, build time), signing for sideload, Android's WebView isolation vs Termux, how it pairs
with serve.py on localhost, screenshots of its own WebView for his eyes, input injection inside its own WebView (no accessibility service
needed for its own view), and what the user does to install it. Check whether this container can build it (disk space, network to
dl.google.com / maven) by reading only — don't download big things.`,
    { label: 'map:native-browser', phase: 'Map', schema: SUM }),
])
const mOk = maps.map((m, i) => m || { failed: true, i })

phase('Plan')
const plan = await agent(`${CTX}
YOUR JOB: write ${OUT}/PLAN_slice1.md (the build plan a build workflow will follow) and ${OUT}/PLAN_slice2.md (outline). Read
${OUT}/MAP_slice1.md and ${OUT}/NATIVE_BROWSER.md fully. ${JSON.stringify(mOk).slice(0, 5000)}
PLAN_slice1.md: ordered work packages small enough for one agent each (files, functions, data, tests per package, acceptance checks),
which can run in parallel and which can't (shared files), the Safety keys added, what he can do when it's done (plain list), how it's
tested end to end (Chromium e2e with a mocked brain; one short live smoke with a dummy-key pattern costing under $0.10), and the install
and zip steps. Include the 3 Free-will fixes as a package. PLAN_slice2.md: the native browser build steps, what the user does, rough time.
Also write ${OUT}/FOR_THE_USER.md: short and plain — what he'll be able to do after slice 1 and after slice 2, and what the user does.`,
  { label: 'plan', phase: 'Plan', schema: SUM })

phase('Review')
const VS = { type: 'object', properties: { pass: { type: 'boolean' }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'must_fix', 'should_fix', 'notes'] }
const rev = await agent(`${CTX}
YOU ARE AN ADVERSARIAL PLAN REVIEWER of ${OUT}/PLAN_slice1.md, PLAN_slice2.md and FOR_THE_USER.md (don't edit them). Planner:
${JSON.stringify(plan).slice(0, 3000)}
Check every file:line claim against ${B2}; that the packages cover every slice-1 part of the design (and nothing the user declined: no
Termux browser); that parallel packages don't touch the same files; that the fixed three hold everywhere his hands reach (kidguard on the
Closet's text/stickers, the workshop's add-ons, his phone card); that the owner's Pause/Stop reach every new action; that the key can't
reach add-ons; that nothing invents restrictions beyond the design and the user's choices; that tests are real; that the slice-2 build
facts are sourced. must_fix = wrong, missing or unbuildable.`, { label: 'review', phase: 'Review', schema: VS })

phase('Fix')
const fix = await agent(`${CTX}
YOUR JOB: apply every must_fix and should_fix to ${OUT}/PLAN_slice1.md, PLAN_slice2.md and FOR_THE_USER.md; write ${OUT}/PLAN_CHANGES.md.
Review: ${JSON.stringify(rev).slice(0, 9000)}
Return: the final package list for slice 1 (one line each, with parallel groups), what he can do after slice 1, and slice 2 in brief.`,
  { label: 'fix', phase: 'Fix' })

return { maps: mOk, plan, review: rev, fix }
