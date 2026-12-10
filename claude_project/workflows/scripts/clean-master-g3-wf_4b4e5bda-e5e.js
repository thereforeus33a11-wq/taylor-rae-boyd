export const meta = {
  name: 'clean-master-g3',
  description: 'Fix the face smudging: G3 = G2 everywhere plus a stronger, still-locked redraw inside the face/head window (pod B, existing setup), 8x invention check, fresh blind judge under the same bar, then the full 2x master, an independent check and a before/after sheet',
  phases: [{ title: 'Trial G3' }, { title: 'Judge' }, { title: 'Master' }, { title: 'Check' }, { title: 'Sheet' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const CL = `${S}/clean`
const C = `${S}/canon`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key (the Runpod key file is read only by podio.py). Pods: only the two canon pods in ${C}/pods/PODS.json, through ${C}/pods/podq.py (submit/hold/release, track name "clean-G3") and /home/user/kyoko-agent/taylor/voice_pod/podio.py for file transfer; on the pods work only under /root/art; never touch any other pod or volume. The queue daemon was restarted at 08:02 on current code (it can now start a stopped pod). Pod B already has the clean_G setup under /root/art/clean_G (venv and weights): reuse it, do not reinstall. No Venice call. Nothing nude goes anywhere (this art is clothed). Write only under ${CL}/trial_G3, ${CL}/judge_G3, ${CL}/master_G3 and ${CL}/sheet_G3 (plus ledger lines in ${C}/ledger.md). Delete only by explicit absolute paths. No AI model names in anything written for the owner.`
const CTX = `Taylor Rae Boyd is the owner's original adult character (22, he/him, 6'1", East Texas femboy). His picked look is ${S}/new_body/detail/mouth/final_E2_MB.png (1936x2903). The owner says, rightly, that his piercings, skin and face look smudged and degraded ("artifacting") and that this was never fixed.
History: ${CL}/JUDGE.md (round 1: no CPU method passed), ${CL}/JUDGE_G.md (round 2, GPU trial G: no winner). In round 2, G2 and GE passed the bar on crops c2 to c5 (ears and choker, hand and cuff, belt and navel, boot) and on (d) everywhere, but failed on c1, the FACE: only one rater saw a 2-point crisp gain, and one scored artefacts 5 ("still smudged"). E was crisp but redrew the face (a new lip line, a heavier lower lid, a lid-crease arc, a reshaped nose stud, extra hair strands, doubled lip and fang lines), so it failed faithful. Trial G's notes, code and settings: ${CL}/trial_G/NOTES.md and ${CL}/trial_G/code/. The rater notes are in ${CL}/judge_G/score/.
Goal (unchanged): the same art at 2x (3872x5806) plus 1x. Crisp, clean line work; clean hard-surface metal with proper small highlights; clean skin with no blocking or mush; the face crisp (eyes, lashes, lid lines, brows, freckles, fangs, lips). NOTHING about his design changes: same face, expression, colours, shapes, piercing count and positions, and no invented detail.`
const BAR = `Pre-registered pass bar (the same as JUDGE.md and JUDGE_G.md; do not change it after seeing results): a method passes only if, on all five crops,
(a) at least 2 of 3 raters score it crisper than the original by 2+ points;
(b) every rater scores it faithful 8+;
(c) no rater scores artefacts below 7;
(d) numerically, against the original after scaling: silhouette IoU 0.99+, edge-position shift under 1 px at 1x, mean ΔE2000 per region 3 or less (both colour readings, as JUDGE_G), and no invented structure.`

phase('Trial G3')
const trial = await agent(`${CTX}

Build trial G3, the smallest fix JUDGE_G.md names. G3 is G2 everywhere EXCEPT inside a face/head window (the face, lashes, lids, brows, freckles, nose, lips, fangs, and the head's hair line around the face), where the redraw is stronger. Feather the window edge over 32 px at 2x.
Inside the window:
- redraw strength (denoise) 0.50 for G3a and 0.55 for G3b;
- tile control 0.6;
- line-art control 1.0, from the original's own line art (as G);
- style adapter on the original crop, as G2.
The lock inside the window:
- move the band split to σ 1.0 at 2x (from 1.6);
- keep G's edge gate, the 7x7 range clamp, the metal step (C's geometry, plus G's interior and highlight fix) and the crisp outer outline;
- also fix two G flags inside the window: the nose stud must keep the original's dark purple-grey (not neutral grey), and the band under the ear hoop must keep the original's thin width.
Outside the window: byte-identical to G2's outputs. Prove it with a pixel diff outside the window plus the feather band.
Before any judging, look at the face at 8x in G3a and G3b, checking for E-style inventions: a drawn lip line or changed lip shape, a heavier lower lid, a new lid crease, new or extra lashes, a reshaped nose stud, extra hair strands, doubled lip or fang lines, moved or added freckles.
- If either option shows any invention, also build G3E: G3a's redraw through GE's agreement gate on the face window, at strength 0.50.
- Report exactly what you saw, per option.
Run (d) on every option with the judge's own (d) script (${CL}/judge_G/score or wherever JUDGE_G.md says it ran), changing only the method list and the output paths.
Pods: queue jobs on pod B with track clean-G3, reusing /root/art/clean_G. Only the face/head window needs pod time; the crops are c1 and the part of c2 inside the window. Use A only if B can't start. Record GPU time and cost in ${C}/ledger.md under clean-G3. Release any hold.
Write ${CL}/trial_G3/<option>/<crop>_2x.png and _1x.png for all five crops (copying G2's files for crops untouched by the window, and saying so), the code, the workflow JSON and NOTES.md.
${KEEP_OUT}
Return: the options built, the window box, the (d) numbers, what you saw at 8x per option, pod time and cost, and problems.`, { label: 'trial:G3', phase: 'Trial G3', effort: 'high' })

phase('Judge')
const pack = await agent(`${CTX}

Build a FRESH blind judging pack in ${CL}/judge_G3/, in the same format as ${CL}/judge_G/:
- Use ${CL}/trial_G/code/make_judge_G.py as the model, changing only the method list, the paths and the key name.
- 5 crop folders. In each, shuffle these options under new random numbers drawn from system randomness: the original (Lanczos 2x), G2 (${CL}/trial_G/G2), G3a, G3b, and G3E if it exists (${CL}/trial_G3).
- The key goes in ${CL}/judge_G3_key.json, never inside the pack. Each folder gets a numbered strip.
- Checks: same size per crop, plain RGB PNG with only IHDR/IDAT/IEND chunks, sha256 matching the key, distinct files per folder. Note honestly where two options are pixel-identical in a crop (outside the window, G3 equals G2); raters may see identical pairs, which is fine.
Trial G3 report: ${String(trial).slice(0, 3000)}
${KEEP_OUT} Return the folder list and the option count per crop. Do not print which number is which method.`, { label: 'judge:pack', phase: 'Judge', effort: 'medium' })
const RATER = `You are judging art cleanup. In each folder under ${CL}/judge_G3/ there are numbered options of the same crop of a drawn character; one of them is the uncleaned original. Do not open anything outside ${CL}/judge_G3/. For each folder and option, score 1-10:
- crisp: clean lines and edges, clean metal, no smudge;
- faithful: looks like exactly the same drawing, with nothing added, removed or changed in design;
- artefacts: 10 means none (no halos, ringing, plastic skin, doubled lines, noise or warped shapes).
Look at the face closely, at full size and zoomed in. Name the single option you would ship for each folder, and say in a few words why. Return JSON: [{"folder":..., "scores":[{"option":n,"crisp":x,"faithful":y,"artefacts":z}], "ship":n, "why":"..."}].`
const raters = await parallel([1, 2, 3].map(i => () => agent(RATER + ` (Rater ${i}.)`, { label: `judge:rater${i}`, phase: 'Judge', agentType: 'Explore', effort: 'high' })))
const tally = await agent(`${CTX}

${BAR}
Decode the key ${CL}/judge_G3_key.json and tally the three raters: ${JSON.stringify(raters).slice(0, 14000)}
Run (d) yourself on every method's outputs with the judge's (d) script. Pick the winner: the passing method with the best crisp score, ties going to the most faithful. If none passes, say exactly which method fails what, and the smallest change that would fix it. If the face still can't be both crisp and faithful with this approach, say so plainly and name the most promising different approach. Write ${CL}/JUDGE_G3.md in the same shape as JUDGE_G.md.
${KEEP_OUT} Return JSON text: {"winner": <option or null>, "reasons": "..."}.`, { label: 'judge:tally', phase: 'Judge', effort: 'high' })
const won = /"winner"\s*:\s*"(G3a|G3b|G3E|G2)"/.exec(String(tally))
log(`judge: ${won ? 'winner ' + won[1] : 'no winner'}`)
if (!won) return { trial, pack, raters, tally, stopped: 'no method passed the bar' }
const W = won[1]

phase('Master')
let master = await agent(`${CTX}

Method ${W} passed the blind bar (read ${CL}/JUDGE_G3.md, ${CL}/trial_G3/NOTES.md and ${CL}/trial_G/NOTES.md). Apply it to the WHOLE figure:
- final_E2_MB.png → ${CL}/master_G3/final_E2_MB_2x.png (3872x5806) and final_E2_MB_1x.png (1936x2903).
- Then the other three finals, final_E1_MA, final_E1_MB and final_E2_MA, which are in the same folder as E2_MB. They differ from E2_MB only inside the eye box (881,313-1059,361) and the mouth box (905,417-999,463) at 1x. Build them from the E2_MB master: run the method on those boxes from each final and blend them in at the same seams. Their pixels outside the boxes must equal E2_MB's master exactly.
- Same settings as the winning option. The face/head window rule applies wherever the face and head are; the rest of the figure uses G2's settings.
- Every metal piece in the figure is drawn by the code geometry. Measure any metal outside the five crops first.
- Write the code so it reruns on another source; the head-size sweep (${S}/new_body/head_sweep/build.py) may need it after the owner picks a size.
- Pods as before (track clean-G3, pod B, reuse /root/art/clean_G), with time and cost in the ledger.
- Run (d) on the whole figure and on each region, and look at it at 1x, 2x, 4x and 8x.
${KEEP_OUT} Return the files, the numbers and anything wrong.`, { label: 'master', phase: 'Master', effort: 'high' })
let check = null
for (let round = 1; round <= 2; round++) {
  phase('Check')
  check = await agent(`${CTX}

Independently check the clean master in ${CL}/master_G3/ against the originals, region by region: face, eyes and lashes, lids, brows, mouth and fangs, freckles, hair, ears and earrings, every piercing, choker spikes, tee, arms, cuffs and spikes, hands and nails, navel ring, belt and buckle, jeans, boots, outline. For each region, at 1x, 2x, 4x and 8x, ask:
- is it crisper and cleaner than the original (no smudge, blocking or mush)?
- is the design exactly the same (shape, colour, count, position; nothing invented or lost)?
- are there artefacts (halos, ringing, plastic skin, doubled lines, seams between tiles or at the face window, warped shapes)?
Also confirm the E1/E2 and MA/MB masters differ from E2_MB only inside their boxes.
Measure (d) yourself on the whole figure. ${BAR}
Do not edit. Return {verdict: pass|fail, must_fix: [{item, box}], notes}.`, { label: `check:${round}`, phase: 'Check', effort: 'high', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, box: { type: 'string' } }, required: ['item'] } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix'] } })
  if (check && check.verdict === 'pass') break
  if (round === 2) break
  master = await agent(`${CTX}

Fix these must-fix items in the clean master (${CL}/master_G3/), with the same method and rules, rerunning only what is needed:
${JSON.stringify(check && check.must_fix, null, 1)}
${KEEP_OUT} Return what you changed.`, { label: `fix:${round}`, phase: 'Master', effort: 'high' })
}

phase('Sheet')
const sheet = await agent(`${CTX}

Make the owner's before/after sheet from ${CL}/master_G3/final_E2_MB_2x.png against the original, upscaled to the same size:
1. ${CL}/sheet_G3/before_after_full.jpg: the full figure side by side, about 2400 px wide.
2. ${CL}/sheet_G3/before_after_details.jpg: matched crops at 3x of the face, the eyes, the brow stud and nose ring, the ear and earrings, the choker spikes, a hand with its cuff, the navel ring with the belt buckle, and a stretch of skin on the upper arm. Before on the left, after on the right, with small light labels "before" and "after".
Both files are JPEG quality 93.
${KEEP_OUT} Return the paths.`, { label: 'sheet', phase: 'Sheet', effort: 'medium' })
return { trial, tally, winner: W, master, check, sheet }