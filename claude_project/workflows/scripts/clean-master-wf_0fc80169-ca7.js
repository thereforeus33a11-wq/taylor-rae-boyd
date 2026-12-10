export const meta = {
  name: 'clean-master',
  description: 'Clean up his art: crisp line work, piercings and metal, hair, eyes, fangs, skin, hands and clothes at 2x, with nothing about his design changed; trial methods, blind judge, apply to all four picks, check, sheet',
  phases: [
    { title: 'Audit', detail: 'every degraded element, its cause, and the tools we can use' },
    { title: 'Trials', detail: 'methods on five crops' },
    { title: 'Judge', detail: 'blind crispness and sameness reads plus numeric identity checks' },
    { title: 'Apply', detail: 'winning pipeline on all four finals, independent check and fixes' },
    { title: 'Sheet', detail: 'before and after for the owner' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = S + '/new_body'
const OUT = S + '/clean'
const FINALS = ['final_E1_MA.png', 'final_E1_MB.png', 'final_E2_MA.png', 'final_E2_MB.png'].map(f => NB + '/detail/mouth/' + f)
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character (an adult man, a tall curvy femboy). His current front art is four finals that differ only in eyes (E1/E2) and mouth (MA/MB): ${FINALS.join(', ')} (1936x2903). The owner says: "Did you clean up his piercings too? Seems like all of his facial details and his body, clothes, etc looks smudged and degraded." They are right. Measured: about 94% of the image's detail energy sits in the lowest eighth of its frequency range, and almost nothing above half; the owner's own source picture ${NB}/user_front_clothed_51489.png (1664x2496) is just as soft, so the blur is inherited from the source. Our edits added a little: the body below the neck was enlarged 1.215x with bicubic resampling for the 8-heads change (${NB}/tall5/BUILD.md), and the skin, eye and mouth passes painted on top (${NB}/detail/v4/RESULT4.md, ${NB}/detail/mouth/RESULT_MOUTH.md). Things that read smudged: the brow piercing, the grey smear on his nose, the ear hoops and stud, the choker spikes and stud, the wrist cuff spikes, the navel ring, the belt and buckle, the fangs, hair strands, lash and lid lines, the iris, hands and nails, the tee and jeans seams, the boots, and the grey sticker outline around the figure.
Goal: a CLEAN MASTER of the same art at 2x (3872x5806) plus a 1x downscale: crisp, clean line work and edges, hard-surface metal (piercings, spikes, studs, rings, buckle) clean with proper small highlights, no smears, no ringing halos, no JPEG-like mush. NOTHING about his design changes: same face, expression, eyes, mouth, fangs, freckles and flush, same body shape and proportions, same pose, same hair shapes, same clothes and colours, same piercing count and positions. No invented detail (no new texture, jewellery, folds or features). The current clothes will later be replaced by his canon outfit, but this master is what his phone shows until then and what the canon pass and rig re-cut start from, so clean everything that is visible.
Rules: write only under ${OUT}. Never open ${S}/new_body_refs, ${S}/detail_refs, ${S}/owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, any path with cb07da2d, anything under /root/.claude/uploads, or any file named adult_cues*, adult_femme*, fly_half*, fire2*, nude_*, or under venice_help/turnaround/final. Never open or print any venice_key.txt or /tmp/claude-0/secret/*. Venice image calls are allowed only on these finals or crops of them: check the balance first and make no call that could take it below $25.30; this workflow may spend at most $0.40 in total; log every paid call to ${NB}/spend.jsonl as the existing lines do. Never put an age number in any prompt; say "adult man". Local tools (Python, numpy, scipy, OpenCV, PIL, pip packages, open model weights) are fine. GPU pods: only if a CPU run is impossible, and only pods 30uguitjn0lb2h, mcqzj38h4ilxc9 or 8qzmd1xtpmuebs, start/stop only (never terminate), stopped when done; never print the key in /tmp/claude-0/secret/rp_key. Look at your own results at 1x, 2x, 4x and 8x before reporting. Plain words.
`
phase('Audit')
const audit = await agent(`${COMMON}
Audit. (1) Inventory every degraded element on the finals with a pixel box, what it is (use ${S}/taylor/fix14/DECISIONS.md sections DB, DC, DD and later for what the new head's piercings are; Taylor_ID.txt's look section is out of date), what it should look like when clean (derived only from the art itself and those notes), and whether it is hard-surface (rebuild as clean geometry), line work (re-ink), or soft paint (restore). Settle what the grey smear on his nose is. (2) Measure softness per region (face, hair, metal, hands, tee, jeans, boots, outline) and compare the owner's source, T0 (${NB}/test/T0.png), T5 (${NB}/tall5/T5.png) and the finals, so we know which softness is inherited and which we added. (3) Tools: check what we can actually run here: anime-art super-resolution or restoration models with open weights (can pip install them and download weights through the proxy? time a CPU run on a 400x400 crop), Venice's upscale/enhance endpoint (docs, price, whether it can keep the design at low creativity; do not call it yet), and code methods (centre-line tracing and re-rendering line work at 2x; geometry rebuilds of metal). (4) Pick five trial crops (face with brow, nose and fangs; ear hoops plus choker; one hand with cuff and nails; belt, buckle, navel ring and tee hem; one boot with jeans hem) and save them under ${OUT}/crops at 1x. Write ${OUT}/AUDIT.md. Return a summary with the crop paths and which methods are runnable.`, { label: 'audit', phase: 'Audit', effort: 'high' })

phase('Trials')
const METHODS = [
  { key: 'A', name: 'restore', how: 'an open-weight anime-art super-resolution or restoration model (the best runnable one from the audit; try two if both run), output at 2x, nothing else' },
  { key: 'B', name: 'venice', how: "Venice's upscale/enhance at its lowest creativity, if the audit found it runnable and the budget allows; otherwise report it skipped and why" },
  { key: 'C', name: 'code', how: 'code only: re-ink the line work at 2x from traced centre lines with the art\'s own line colours and weights, rebuild every hard-surface item (piercings, spikes, studs, rings, buckle) as clean anti-aliased geometry with metal shading sampled from the art, and restore soft paint with an edge-aware method' },
]
const trials = await pipeline(METHODS, m => agent(`${COMMON}
Audit summary: ${String(audit).slice(0, 5000)}
Read ${OUT}/AUDIT.md. Trial method ${m.key} (${m.name}): ${m.how}. Run it on the five crops in ${OUT}/crops and save results to ${OUT}/trial_${m.key}/ at 2x, plus a 1x downscale of each. For each crop, measure: detail gained (frequency bands vs the crop), sameness (silhouette and edge positions after scaling, mean colour change per region in ΔE2000, any new structure that is not in the original), and list anything invented, lost, warped or haloed. Write ${OUT}/trial_${m.key}/TRIAL.md. Return a summary.`, { label: `trial:${m.key}`, phase: 'Trials', effort: 'high' }))
const hybrid = await agent(`${COMMON}
Trials so far: ${JSON.stringify(trials).slice(0, 9000)}
Build method D, the hybrid: the best restore result (A or B) as the base, then C's rebuilt hard-surface items and re-inked key lines (lids, lashes, brows, fangs, mouth line, hair outline, figure outline, clothing seams) on top, blended so nothing doubles. Same crops, same outputs and measures, under ${OUT}/trial_D/ with TRIAL.md. Return a summary.`, { label: 'trial:D', phase: 'Trials', effort: 'high' })

phase('Judge')
const pack = await agent(`${COMMON}
Make a blind judging pack. For each of the five crops, put the original crop (upscaled 2x with Lanczos so it is the same size) and each method's 2x result that exists (A, B, C, D) into ${OUT}/judge/crop_<n>/ as option_1.png, option_2.png, ... in an order set by sorting the sha256 of each file's bytes, with no labels and no metadata. Save the key outside the judge folder at ${OUT}/judge_key.json. Also make ${OUT}/judge/crop_<n>/strip.png showing the options side by side, numbered only. Return the folder list.`, { label: 'judge:pack', phase: 'Judge', effort: 'medium' })
const RATER = `You are judging art cleanup. In each folder under ${OUT}/judge/ there are numbered options of the same crop of a drawn character (one of them is the uncleaned original). Do not open anything outside ${OUT}/judge/. For each folder and option, score 1-10: crisp (clean lines and edges, clean metal, no smudge), faithful (looks like exactly the same drawing, nothing added, removed or changed in design), and artefacts (10 = none: no halos, ringing, plastic skin, doubled lines, noise, warped shapes). Name the single option you would ship for each folder, and say in a few words why. Return JSON: [{"folder":..., "scores":[{"option":n,"crisp":x,"faithful":y,"artefacts":z}], "ship":n, "why":"..."}].`
const raters = await parallel([1, 2, 3].map(i => () => agent(RATER + ` (Rater ${i}.)`, { label: `judge:rater${i}`, phase: 'Judge', agentType: 'Explore', effort: 'high' })))
const numeric = await agent(`${COMMON}
Pre-registered pass bar (do not change it after seeing results): a method passes only if, on all five crops, (a) at least 2 of 3 raters score it crisper than the original by 2+ points, (b) every rater scores it faithful 8+, (c) no rater scores artefacts below 7, and (d) numerically: silhouette IoU against the original (after scaling) 0.99+, edge-position shift under 1 px at 1x, mean ΔE2000 per region 3 or less, and no structure invented. Decode the key (${OUT}/judge_key.json), tally the raters (${JSON.stringify(raters).slice(0, 12000)}), run (d) yourself on every method's outputs, and pick the winner: the passing method with the best crisp score, ties to the most faithful. If none passes, say which fails what and what change would fix it. Write ${OUT}/JUDGE.md. Return JSON-like text with winner and reasons.`, { label: 'judge:tally', phase: 'Judge', effort: 'high' })

phase('Apply')
let applied = await agent(`${COMMON}
Judge result: ${String(numeric).slice(0, 6000)}
If there is a winner, apply that exact pipeline to all four finals (${FINALS.join(', ')}) to make ${OUT}/master_2x/<same name> (3872x5806) and ${OUT}/master_1x/<same name> (1936x2903). Process the shared art once and keep E1/E2 and MA/MB differences confined to the eye and mouth boxes so the four stay consistent. Strip metadata. If there is no winner, build the fix the judge named on the crops first, re-measure against the same bar, and only apply if it passes; otherwise stop and report. Check the whole figure at 1x, 2x, 4x and 8x, region by region. Write ${OUT}/APPLY.md. Return a summary.`, { label: 'apply', phase: 'Apply', effort: 'high' })
let check = null
for (let round = 1; round <= 3; round++) {
  check = await agent(`${COMMON}
Independently check the clean masters in ${OUT}/master_2x and ${OUT}/master_1x against the four finals (${FINALS.join(', ')}). Region by region at 1x, 2x, 4x and 8x: is it crisp and clean, and is it exactly the same design (face, expression, eyes, mouth, fangs, freckles, flush, hair shapes, body shape, pose, clothes, colours, piercing count and positions)? Anything invented, lost, warped, haloed, doubled, plastic or noisy is a must-fix with its box. Also check the four differ only inside the eye and mouth boxes. Return JSON-like text: {verdict: pass|fail, must_fix: [...], notes}.`, { label: `check:${round}`, phase: 'Apply', effort: 'high' })
  if (/verdict"?\s*:\s*"?pass/i.test(String(check)) && !/must_fix"?\s*:\s*\[\s*[^\]\s]/i.test(String(check))) break
  if (round === 3) break
  applied = await agent(`${COMMON}
Fix round ${round}. The checker said: ${String(check).slice(0, 6000)}. Fix every must-fix in the masters (keep the same pipeline; local fixes only), update ${OUT}/APPLY.md, and return a summary.`, { label: `fix:${round}`, phase: 'Apply', effort: 'high' })
}

phase('Sheet')
const sheet = await agent(`${COMMON}
Checker's last word: ${String(check).slice(0, 3000)}
Make ${OUT}/clean_before_after.jpg (width 2400) for the owner from final_E2_MB and its clean master: rows of before/after pairs at the same size for the face (2x), brow and nose piercings (4x), ear hoop and choker (4x), hand with cuff and nails (3x), belt, buckle and navel ring (3x), boot and jeans hem (2x), and the full figure side by side. Label rows plainly ("Before" / "After"). No reference images. Look at it yourself. Write ${OUT}/RESULT.md (what was done, the method and why, judge numbers, checker verdict, anything still imperfect). Return a summary.`, { label: 'sheet', phase: 'Sheet', effort: 'medium' })

return { audit, trials, hybrid, raters, numeric, applied, check, sheet }
