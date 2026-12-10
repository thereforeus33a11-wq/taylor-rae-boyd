export const meta = {
  name: 'clean-master-gpu',
  description: 'Fix his smudged detail properly: GPU-guided faithful redraw at 2x on the canon pods (trial G), a fresh blind judge against E and the original under the same bar, then the full 2x master, an independent check and a before/after sheet',
  phases: [{ title: 'Trial G' }, { title: 'Judge' }, { title: 'Master' }, { title: 'Check' }, { title: 'Sheet' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const CL = `${S}/clean`
const C = `${S}/canon`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key (the Runpod key file is read only by podio.py). Pods: only the two canon pods in ${C}/pods/PODS.json, through ${C}/pods/podq.py (submit/hold/release, track name "clean-G") and /home/user/kyoko-agent/taylor/voice_pod/podio.py for file transfer; on the pods work only under /root/art; never touch any other pod or volume. No Venice call. Nothing nude goes anywhere (this art is clothed). Write only under ${CL}/trial_G, ${CL}/judge_G, ${CL}/master_G and ${CL}/sheet_G (plus ledger lines in ${C}/ledger.md). Delete only by explicit absolute paths. No AI model names in anything written for the owner.`
const CTX = `Taylor Rae Boyd is the owner's original adult character (22, he/him, 6'1", East Texas femboy). His picked look is ${S}/new_body/detail/mouth/final_E2_MB.png (1936x2903). The owner says, rightly, that his piercings, skin and face look smudged and degraded ("artifacting") and that this was never fixed. The clean-master work so far:
- ${CL}/AUDIT.md: most of the softness and the JPEG-like blocking is inherited from the source.
- ${CL}/JUDGE.md: five CPU or hosted methods, and none passed the pre-registered bar. The crisp one redrew the design; the faithful ones changed almost nothing.
- ${CL}/APPLY.md: method E, not yet rated.
- Trials: ${CL}/trial_A..trial_E. trial_C has good code-drawn metal edges and a regenerated outline.
The GPU pods were set up for the canon pass after that work: read ${C}/TOOLS.md §2 (especially §2.3, keeping his identity and line style on pods), ${C}/ledger.md (what is installed: ComfyUI with control-net, style-adapter and anime LLLite nodes, restorers, the painting model) and the docstring of ${C}/pods/podq.py (how to submit jobs; canon tracks share the pods, so queue jobs rather than hogging a hold).
Goal (unchanged from the clean master brief): the same art at 2x (3872x5806) plus 1x. Crisp, clean line work; hard-surface metal (piercings, spikes, studs, rings, buckle) clean with proper small highlights; clean skin with no blocking or mush; the face crisp (eyes, lashes, brows, freckles, fangs). NOTHING about his design changes: same face, expression, colours, shapes, piercing count and positions, and no invented detail.`
const BAR = `Pre-registered pass bar (the same as JUDGE.md; do not change it after seeing results): a method passes only if, on all five crops,
(a) at least 2 of 3 raters score it crisper than the original by 2+ points;
(b) every rater scores it faithful 8+;
(c) no rater scores artefacts below 7;
(d) numerically, against the original after scaling: silhouette IoU 0.99+, edge-position shift under 1 px at 1x, mean ΔE2000 per region 3 or less, and no invented structure.`

phase('Trial G')
const trial = await agent(`${CTX}

Build trial G on the same five crops the earlier trials used (see ${CL}/crops and how trial_E read them), at 2x. G is a GPU-guided faithful redraw. The structure is locked to the original, and the redraw only restores crispness the source lost:
- Input: a Lanczos 2x of the crop.
- img2img with the pods' anime painting model at low denoise, with control from the original's own line art (lineart or anime-lineart ControlNet / LLLite extracted from the 2x input) plus a tile ControlNet. Use the style adapter with the original crop as its reference, so line style and shading stay his.
- Use tiles with overlap and seamless blending wherever the crop is larger than the model's native size.
- Then lock colour and shape back to the original, as E did:
  - the low band from the original;
  - the redraw's high band only where it agrees with the original's edges;
  - the background and the outline band from trial C's regenerated outline;
  - metal from trial C's code geometry, with proper small highlights and no blotchy interiors (fix that). Piercing shapes stay as drawn; where a shape is ambiguous (the nose stud), keep the original's silhouette.
- Make three options:
  - G1: conservative (denoise about 0.2-0.3, strong control);
  - G2: stronger (denoise about 0.35-0.45, strong control);
  - GE: G2's high band through E's agreement gate.
- Write ${CL}/trial_G/<option>/<crop>_2x.png and _1x.png, the code and ComfyUI workflow JSON under ${CL}/trial_G/code, and NOTES.md with the settings.
- Run the (d) numbers yourself with the judge's own (d) script on each option and record them. Look at every crop at 1x, 2x, 4x and 8x and note anything invented.
- Pods: queue jobs on pod A (or B if A is busy for long). Upload only the five crop inputs and what the run needs. Download the outputs. Record the GPU time and cost in ${C}/ledger.md under track clean-G. Release any hold when done.
${KEEP_OUT}
Return: options built, their (d) numbers, what you saw at 8x, pod time and cost, and problems.`, { label: 'trial:G', phase: 'Trial G', effort: 'high' })

phase('Judge')
const pack = await agent(`${CTX}

Build a FRESH blind judging pack in ${CL}/judge_G/ in the same format as ${CL}/judge/ (read ${CL}/judge and make_judge.py under ${CL}/trial_B or wherever it lives):
- 5 crop folders, each with these options shuffled under new numbers per folder: the original (Lanczos 2x), E (${CL}/trial_E), and G1, G2 and GE (${CL}/trial_G).
- Keep the key at ${CL}/judge_G_key.json and never inside the judge folder.
- A numbered strip per crop.
- Check that every option file is the same size per crop and holds no metadata that names its method.
Trial G report: ${String(trial).slice(0, 3000)}
${KEEP_OUT} Return the folder list and the option count per crop.`, { label: 'judge:pack', phase: 'Judge', effort: 'medium' })
const RATER = `You are judging art cleanup. In each folder under ${CL}/judge_G/ there are numbered options of the same crop of a drawn character (one of them is the uncleaned original). Do not open anything outside ${CL}/judge_G/. For each folder and option, score 1-10: crisp (clean lines and edges, clean metal, no smudge), faithful (looks like exactly the same drawing, nothing added, removed or changed in design), and artefacts (10 = none: no halos, ringing, plastic skin, doubled lines, noise, warped shapes). Name the single option you would ship for each folder, and say in a few words why. Return JSON: [{"folder":..., "scores":[{"option":n,"crisp":x,"faithful":y,"artefacts":z}], "ship":n, "why":"..."}].`
const raters = await parallel([1, 2, 3].map(i => () => agent(RATER + ` (Rater ${i}.)`, { label: `judge:rater${i}`, phase: 'Judge', agentType: 'Explore', effort: 'high' })))
const tally = await agent(`${CTX}

${BAR}
Decode the key ${CL}/judge_G_key.json and tally the three raters: ${JSON.stringify(raters).slice(0, 14000)}
Run (d) yourself on every method's outputs with the judge's (d) script. Pick the winner: the passing method with the best crisp score, ties going to the most faithful. If none passes, say exactly which fails what and the smallest change that would fix it. Write ${CL}/JUDGE_G.md in the same shape as JUDGE.md.
${KEEP_OUT} Return JSON text: {"winner": <option or null>, "reasons": "..."}.`, { label: 'judge:tally', phase: 'Judge', effort: 'high' })
const won = /"winner"\s*:\s*"(G1|G2|GE|E)"/.exec(String(tally))
log(`judge: ${won ? 'winner ' + won[1] : 'no winner'}`)
if (!won) return { trial, pack, raters, tally, stopped: 'no method passed the bar' }
const W = won[1]

phase('Master')
let master = await agent(`${CTX}

Method ${W} passed the blind bar (read ${CL}/JUDGE_G.md and ${CL}/trial_G/NOTES.md). Apply it to the WHOLE figure:
- final_E2_MB.png → ${CL}/master_G/final_E2_MB_2x.png (3872x5806) and final_E2_MB_1x.png (1936x2903).
- Then the other three finals, final_E1_MA, final_E1_MB and final_E2_MA (same folder as E2_MB). They differ from E2_MB only inside the eye box (881,313-1059,361) and the mouth box (905,417-999,463) at 1x, so build them from the E2_MB master by running the method on those boxes from each final and blending them in at the same seams. Their pixels outside the boxes must equal E2_MB's master exactly.
- Same settings as the winning option.
- Every metal piece in the figure is drawn by the code geometry (measure any metal outside the five crops first).
- Write the code so it reruns on another source; the head-size sweep may need it after the owner picks a size (${S}/new_body/head_sweep/build.py).
- Pods as before (track clean-G), with time and cost in the ledger.
- Run (d) on the whole figure and on each region, and look at it at 1x, 2x, 4x and 8x.
${KEEP_OUT} Return the files, the numbers and anything wrong.`, { label: 'master', phase: 'Master', effort: 'high' })
let check = null
for (let round = 1; round <= 2; round++) {
  phase('Check')
  check = await agent(`${CTX}

Independently check the clean master in ${CL}/master_G/ against the originals, region by region (face, eyes, mouth and fangs, freckles, hair, ears and earrings, every piercing, choker spikes, tee, arms, cuffs and spikes, hands and nails, navel ring, belt and buckle, jeans, boots, outline). For each region, at 1x, 2x, 4x and 8x:
- is it crisper and cleaner than the original (no smudge, blocking or mush)?
- is the design exactly the same (shape, colour, count, position, nothing invented or lost)?
- are there artefacts (halos, ringing, plastic skin, doubled lines, seams between tiles, warped shapes)?
Also confirm the E1/E2 and MA/MB masters differ from E2_MB only inside their boxes.
Measure (d) yourself on the whole figure. ${BAR}
Do not edit. Return {verdict: pass|fail, must_fix: [{item, box}], notes}.`, { label: `check:${round}`, phase: 'Check', effort: 'high', schema: { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'object', properties: { item: { type: 'string' }, box: { type: 'string' } }, required: ['item'] } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix'] } })
  if (check && check.verdict === 'pass') break
  if (round === 2) break
  master = await agent(`${CTX}

Fix these must-fix items in the clean master (${CL}/master_G/), with the same method and rules, rerunning only what is needed:
${JSON.stringify(check && check.must_fix, null, 1)}
${KEEP_OUT} Return what you changed.`, { label: `fix:${round}`, phase: 'Master', effort: 'high' })
}

phase('Sheet')
const sheet = await agent(`${CTX}

Make the owner's before/after sheet from ${CL}/master_G/final_E2_MB_2x.png against the original, upscaled to the same size:
1. ${CL}/sheet_G/before_after_full.jpg: the full figure side by side, about 2400 px wide.
2. ${CL}/sheet_G/before_after_details.jpg: matched crops at 3x of the face, the eyes, the brow stud and nose ring, the ear and earrings, the choker spikes, a hand with its cuff, the navel ring with the belt buckle, and a stretch of skin on the upper arm.
   - Before on the left, after on the right, with small light labels "before" and "after".
   - JPEG quality 93.
${KEEP_OUT} Return the paths.`, { label: 'sheet', phase: 'Sheet', effort: 'medium' })
return { trial, tally, winner: W, master, check, sheet }