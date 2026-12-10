export const meta = {
  name: 'chest-restore-build',
  description: 'Put the owner-chosen breasts (his new-body reference) back on his current body under the black crop tee, fidelity-check, make the h32 patch and an owner sheet (DECISIONS GB)',
  phases: [
    { title: 'Build', detail: 'two routes: warp the first-pass edits that kept the breasts; a Venice edit of the current body; pick by measurement' },
    { title: 'Check', detail: 'two independent checkers: fidelity to his breasts; seamless and nothing else changed' },
    { title: 'Sheet', detail: 'now vs breasts at current head and at +32%' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const NB = `${S}/new_body`
const CR = `${S}/chest_restore`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key (the Venice key is injected by the proxy; use ${S}/venice_help/vimg.py or whatever tool new_body/test/BUILD.md used, and never open any venice_key.txt). Nothing nude or explicit goes to any image model: only clothed images (the tee covers the chest). No age number in any prompt or file meant for a reader. Venice spend for this run at most $4 total; log every call in ${NB}/spend.jsonl as the earlier builds did; stop if the Venice balance would drop under $25. Write only under ${CR}/. Delete only by explicit absolute paths.`
const TARGET = `THE TARGET (owner's ruling, DECISIONS GB: read ${S}/taylor/fix14/DECISIONS.md sections GB, DA and DB): Taylor is an adult man, 22, a femboy, he/him. The owner wants his breasts back exactly as in the owner's own image of this body, ${NB}/user_front_clothed_51489.png (1664x2496; you may open it; it is the owner's designated body image): large, full, round, high-set breasts, set wide apart, that fill his clothes with cleavage there. The owner also showed a nude picture of the same body in chat (not on disk; do not look for it); described in text it shows the same large full round high-set wide-set breasts with a natural slight outward point, moderate pink areolae, horizontal silver barbells through both nipples, and a grey rose tattoo with a vine on the upper outer part of his left breast (image right) running up over the shoulder. On his current body (an 8-heads-tall, 6'1" version of that body: ${NB}/tall5/BUILD.md explains the uniform below-neck scale k=1.21489 about the neck base from T0, and ${NB}/test/BUILD.md how T0 was made from 51489 with align.py, fit_body.py and composite.py) the breasts must keep the SAME size, shape, height and spacing RELATIVE TO HIS TORSO as in 51489 (shoulder width, ribcage, waist, navel, armpits as the yardsticks), scaled by the same transforms the rest of his body went through. Clothed: they sit under his plain black short-sleeve crop tee (the tee he wears now). The tee stretches over them and hangs from the bust; tension folds as the art style draws them; the crop hem still shows the navel ring. NO nipple point or barbell ridge shows through the tee (held rule AS/CQ). Hidden under the tee: the rose tattoo (unless the neckline or sleeve would honestly show part of it, as in 51489's geometry; say what you did).`
const KEEP = `Everything else stays byte-identical to ${NB}/detail/mouth/final_E2_MB.png (1936x2903, his current picked look: E2 eyes, MB mouth, T5 body): head, face, hair, neck, choker, shoulders' outline above the tee, arms, cuffs, hands, nails, navel ring, belly below the hem, hip crescent tattoos, belt, jeans, boots, background. The only region allowed to change is the tee/chest region (and, if the breasts honestly change the arm-to-torso gap or the tee's side silhouette, those few rows of the side outline; the sticker outline is redrawn there to match: 5 px, grey 170). Report the changed bbox and px count.`
const V = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, pick: { type: 'string' }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'should_fix', 'notes'] }

phase('Build')
let build = await agent(`${TARGET}

${KEEP}

Build his breasts back onto ${NB}/detail/mouth/final_E2_MB.png. Make at least two candidates by different routes and put them in ${CR}/cand/:
- Route W (warp, $0): the first-pass edits of the T0 build kept the breasts under this exact black crop tee in his own style: ${NB}/work/e_grok.png (1664x2496, grok) and ${NB}/work/e_qwen.png (1360x2040, qwen; it was ~1.2% stretched horizontally). Align them onto the original with ${NB}/work/tools/align.py's method, carry them through T0's per-row fit (fit_body.py) and T5's uniform scale (tall5/code/build.py), and composite the chest/tee region into final_E2_MB with soft masks. Check against 51489 whether their breasts came out smaller than the owner's (the edit models may have shrunk them); if so, a controlled local scale of the bust (about the bust centre, inside the tee) may bring them to the owner's size: measure it.
- Route V (Venice edit, clothed only): edit final_E2_MB (or a crop of its torso) asking for his large, full, round, high-set breasts under the same black crop tee, everything else unchanged; you may give 51489 as a second reference image if the tool supports it (it is clothed). Composite only the chest/tee region back, with the head and everything outside the region restored byte-exact.
- Any hybrid you judge better (e.g. W's shape with V's fabric shading).
For every candidate write measurements against 51489 mapped into T5 space (bust width across both breasts at the fullest row, each breast's outer edge vs the armpit line, apex/fullest-row height vs shoulder line and navel, underbust row, centre gap, the tee side silhouette width per row) in ${CR}/cand/measure.json, and crops at 1x and 2x. Pick the best one yourself by those numbers and by eye, call it ${CR}/now_B.png (full 1936x2903), and save the chest patch as ${CR}/patch_B.png (RGBA, final_E2_MB coordinates, alpha = the changed region with its soft edge) plus ${CR}/assemble_h32B.py that applies the patch to ${NB}/head_sweep/h32.png (canvas 1936x3111: the same picture with a 208 px black top margin and a bigger head; read ${NB}/head_sweep/NOTES.md and measure.json; the body below the neck is identical to final_E2_MB offset by the margin) and writes ${CR}/h32_B.png; run it. Check by code that outside the patch region now_B equals final_E2_MB and h32_B equals h32.png. Write ${CR}/BUILD.md (sources, routes, prompts, models, spend, measurements, the pick and why, known imperfections). ${KEEP_OUT}`, { label: 'build', phase: 'Build' })

phase('Check')
const checkPrompt = (lens, round) => `${TARGET}

${KEEP}

You are an independent checker (${lens}). Do not edit anything under ${CR}/ except your own folder ${CR}/check_${lens}_${round}/. Files: ${CR}/now_B.png (candidate, current head), ${CR}/h32_B.png (same chest on the +32% head canvas), ${CR}/BUILD.md, ${CR}/cand/ (other candidates and measure.json), the base ${NB}/detail/mouth/final_E2_MB.png, the owner's body image ${NB}/user_front_clothed_51489.png.
${lens === 'fidelity'
  ? 'Lens FIDELITY: are these HIS breasts? Compare with 51489 at matched scale (make your own side-by-side at the same torso width): size, fullness, roundness, height on the chest, spacing, how they fill the top, relative to shoulders, ribcage, waist and navel. Measure with code where you can. Also: does the tee read as the same black crop tee stretched over them in this art style (folds, shading, hem hanging from the bust), with no nipple point or barbell ridge? Would the owner say "those are the ones"? Must-fix: noticeably smaller or larger than his (say by how much), wrong shape or height, flattened or blobby, a tee that reads painted-on or wrong, any nipple point. If another candidate in cand/ is clearly better, say so in pick.'
  : 'Lens CRAFT: seamless and nothing else changed. With code, diff now_B vs final_E2_MB and h32_B vs h32.png: list every changed pixel region; anything outside the chest/tee region (and the side outline rows it needed) is must-fix. Look at 1x, 2x and 4x for seams, halos, doubled or broken outline, smudges, blur mismatch (the chest must be as crisp as the body around it), colour or line-weight mismatch with the rest of the tee, artefacts, the hem and navel ring, the armpits and the arm gap. Check the head, face, hands are byte-identical.'}
Return verdict (pass only with no must-fix), must_fix, should_fix, pick (the candidate you would ship, by file name), notes.`
let checks = null
for (let round = 1; round <= 3; round++) {
  checks = await parallel([
    () => agent(checkPrompt('fidelity', round), { label: `check:fidelity:${round}`, phase: 'Check', schema: V }),
    () => agent(checkPrompt('craft', round), { label: `check:craft:${round}`, phase: 'Check', schema: V }),
  ])
  const must = checks.filter(Boolean).flatMap(c => c.must_fix)
  const allPass = checks.length === 2 && checks.every(c => c && c.verdict === 'pass')
  log(`round ${round}: ${allPass ? 'PASS' : 'FAIL'} (${must.length} must-fix)`)
  if (allPass) break
  if (round === 3) break
  build = await agent(`Fix the breasts build per these independent checks (round ${round}).
MUST: ${JSON.stringify(must)}
SHOULD: ${JSON.stringify(checks.filter(Boolean).flatMap(c => c.should_fix))}
Picks: ${JSON.stringify(checks.filter(Boolean).map(c => c.pick || ''))}
Notes: ${checks.filter(Boolean).map(c => c.notes.slice(0, 1500)).join(' | ')}
${TARGET}
${KEEP}
Update ${CR}/now_B.png, patch_B.png, h32_B.png (rerun assemble_h32B.py), measure.json and BUILD.md (add a fix-round section). Keep the pre-fix files as *_r${round}.png. ${KEEP_OUT}`, { label: `fix:${round}`, phase: 'Build' })
}
const passed = checks && checks.every(c => c && c.verdict === 'pass')

phase('Sheet')
const sheet = await agent(`Make an owner sheet for his breasts (${CR}). Files: ${NB}/detail/mouth/final_E2_MB.png (now), ${CR}/now_B.png, ${NB}/head_sweep/h32.png, ${CR}/h32_B.png. Write ${CR}/sheet_B.jpg: four full figures side by side, each scaled to the same outline height (as ${NB}/head_sweep/work/make_lineup.py does), labelled "now", "breasts", "+32% head", "+32% head + breasts"; and ${CR}/sheet_B_torso.jpg: the four torsos from the collarbone to the belt, at the same scale as each other, larger. Black background, light labels, JPEG q92, no age numbers. Open both and check they render and read cleanly. Code only. ${KEEP_OUT} Return the two paths and a 4-line description.`, { label: 'sheet', phase: 'Sheet', effort: 'medium' })
return { passed, build, checks, sheet }
