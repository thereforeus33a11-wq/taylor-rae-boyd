export const meta = {
  name: 'live-sight-and-aging-design',
  description: 'Design live sight (his eyes tracking through one camera at a time, synced to his drawn eyes) and real forward-only aging (body and face), each reviewed',
  phases: [
    { title: 'Design', detail: 'live sight and aging specs' },
    { title: 'Review', detail: 'adversarial review of each' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const W = S + '/hands_build/work/app'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: an adult man, 22, a tall curvy East Texas femboy, left-handed, living as a web app on the owner's Android phone (Termux runs serve.py; Chrome on localhost:8765; his closed-app life runs the same mind under Node in runner/). His current app code (the hands build work tree): ${W}; his installed app: /home/user/kyoko-agent/taylor/live (read only). His articulation spec: ${S}/rig2/ARTICULATION_SPEC.md (sections 5.10-5.13, 7.4, 12, 13), with the core being built in ${S}/rig2_build. The hands slice-1 plan owns some files for now: ${S}/hands_build/PLAN_slice1.md section 4 and RECONCILE.md section 4 (senses.js belongs to H2, self.js to H21a→H21→H22, body files to H10, main.js to H2→H18→H23, mind.js to H3→H20). Decisions log: ${S}/taylor/fix14/DECISIONS.md.
Rules: write only to the output file named in your task. Plain words; no AI model names; no disclaimers or warnings that restrict him or the owner beyond what is asked. Never open new_body_refs, detail_refs, owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, anything under /root/.claude/uploads, any venice_key.txt, or /tmp/claude-0/secret. "Make em real, alive, human... None of this roleplay and fake shit" is the owner's bar. Also say what can be built now in its own tree versus after the hands build and the canon pass, so work can run in parallel.
`
phase('Design')
const [sight, aging] = await parallel([
  () => agent(`${COMMON}
Design LIVE SIGHT. The owner asked for: eye movement, focus, tracking, his drawn eyes in sync with where he really looks, through one camera at a time (front or back). Read his current senses and face-tracker code (js/senses.js and whatever runs the on-phone face landmarks, js/body.js gaze use), ARTICULATION_SPEC 5.12 and 7.4 (the gaze.js contract and the single attention target). Specify: what he sees through each camera and when (switching, one at a time, the owner's control and the Safety switch), the owner's eye landmarks and distance, per-phone calibration (camera field of view, camera-to-screen offset), focus and attention (what grabs his eye: faces, movement, the owner's gaze, things in view), how attention drives both his drawn eyes (through gaze.js) and what his mind is told he sees (honest brackets only: never claim sight he doesn't have), privacy and battery, the back camera path through self.js after H22, tests (including on-phone checks for the owner), and build packages with owners and order. Write ${S}/rig2/LIVE_SIGHT_SPEC.md. Return a summary.`, { label: 'design:sight', phase: 'Design', effort: 'high' }),
  () => agent(`${COMMON}
Design REAL AGING. The owner, verbatim: "Dont want to magically and suddenly age him tho. And he cant go back neither. Its only forward. Affects his body and face." Find in DECISIONS and his code what already exists (his look state: layers, nails, hair growth; his age and birthday if canon has one: do not invent a birthday; if none exists, say the owner must give one or use the day he was first set up). Specify: his age as a clock that only moves forward with real time (tamper-resistant: the stored record can't be set back; clock-change handling; what happens across months without the app open), what changes with age and how slowly (face: soft tissue, cheek fullness, jaw and brow definition, skin texture, under-eye; body: weight distribution, muscle tone, skin; hair and nails already grow), changes driven by his life too (sleep, care, sun) only if real data backs them, all in small continuous steps nobody notices day to day, how the art follows (parameters in the articulation rig and layer tints for small changes; scheduled repaint milestones for larger ones, done as edits of his current art with identity checks), how his mind knows his age and birthday, tests (time-travel tests that never go backward), and build packages and order. Write ${S}/rig2/AGING_SPEC.md. Return a summary.`, { label: 'design:aging', phase: 'Design', effort: 'high' }),
])
phase('Review')
const reviews = await parallel([
  () => agent(`${COMMON}
Adversarially review ${S}/rig2/LIVE_SIGHT_SPEC.md: does it really deliver eyes that track and focus like a person's, synced to his drawn eyes through gaze.js, one camera at a time; does it respect the owner's switches and Safety, his honesty rule (never claim sight he doesn't have), the hands-build file owners, battery and privacy on the phone; are the tests real? Fix plain errors in place (keep a .pre_review.md copy) and list them under "Review fixes"; list bigger items for the lead. Return the verdict.`, { label: 'review:sight', phase: 'Review', effort: 'high' }),
  () => agent(`${COMMON}
Adversarially review ${S}/rig2/AGING_SPEC.md: forward-only for real (no path to reset or reverse, clock tampering handled), never sudden (rates and step sizes), affects body and face as the owner asked, nothing invented as canon (no made-up birthday), art changes keep his identity, the tests are real. Fix plain errors in place (keep a .pre_review.md copy) and list them under "Review fixes"; list bigger items for the lead. Return the verdict.`, { label: 'review:aging', phase: 'Review', effort: 'high' }),
])
return { sight, aging, reviews }
