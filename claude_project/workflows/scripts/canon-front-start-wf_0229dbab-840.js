export const meta = {
  name: 'canon-front-start',
  description: 'Canon pass production, first wave: W2 art pods + pilot (bars first, queue runner and idle watchdog), and W1/W3 code (anchor table, tattoos, skin replays, checker, face pieces on the picked head), then W5 outfit hard parts; every piece verified',
  phases: [
    { title: 'Pods and pilot', detail: 'balance, two new art pods, setup, proxy, BARS.md, pilot, result' },
    { title: 'Foundations', detail: 'A1, A2, A4, A6, O1 drafts' },
    { title: 'Face', detail: 'D2-D12 on the picked head' },
    { title: 'Outfit hard parts', detail: 'E silhouettes and hard parts in code' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const C = S + '/canon'
const PODIO = '/home/user/kyoko-agent/taylor/voice_pod/podio.py'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: an adult man (he/him), a tall curvy femboy, 6'1", 8 heads tall, left-handed, living as a layered 2D body in a web app on the owner's Android phone. This is the CANON PASS: his final art, a full-skin nude base with every garment as its own layer on top, cut into rig-ready pieces. Read ${C}/CANON_PLAN.md fully. Its §11 review fixes and §12 are in force, and ${S}/taylor/fix14/DECISIONS.md section ES has the lead's decisions on §12, which override. Supporting files: ${C}/STUDY.md, ${C}/TOOLS.md, ${S}/rig2/ARTICULATION_SPEC.md §4 (the work order) with §12 and §13, ${S}/new_body/outfit/OUTFIT_SPEC.md (with its lead corrections at the end), and the clean master in ${S}/clean (AUDIT.md now; JUDGE.md and RESULT.md when they land).
The picked look is ${S}/new_body/detail/mouth/final_E2_MB.png (E2 eyes, MB mouth). R2 test 7 passed on it (DECISIONS EO), so its head and skin may go onto nude stacks. T5 (${S}/new_body/tall5/T5.png) is for the pilot only.
Hard rules (CANON_PLAN §1; every one binds):
- Nude and explicit art only of this body as cleared (DQ, EO). No headless explicit close-ups: every image-model call whose mask touches the explicit zone uses a full-figure frame with his head in it. No generative zoomed or tiled refine on that zone. A reviewer sees a zoom only beside the full figure. No school-uniform styling (also in negative prompts). No age number in any prompt or brief; say "adult man". Nothing sexual involving minors, ever. Candidates are never picked by an age read.
- Inputs: only his own art (T5, the T8 finals, final_E2_MB, the clean master, approved canon art) and ${S}/new_body/user_front_clothed_51489.png. Never open: ${S}/new_body_refs, ${S}/detail_refs, ${S}/owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, any path with cb07da2d, anything under /root/.claude/uploads, files or folders named adult_cues*, adult_femme*, fly_half*, fire2*, nude_*, or venice_help/turnaround/final, or any old-body art. Owner references are words only.
- Paste, never redraw: no model redraws his head, eyes, mouth, piercings, metal, tattoos or the 正 tally.
- Pods: the key file /tmp/claude-0/secret/rp_key is never printed or copied. File and command access only through ${PODIO}; create, start and stop go through the Runpod API with the same key, never echoed (see ${S}/voice11/tools/create_pod11.py and ${S}/voice12/tools/stop_pod12.py for the patterns). Never touch pod 2xflndcnslwqgy, volume pzgwdzite9 or pod xtwd3p8rp74p0b. New art pods get their own container or art disk and NO network volume. On any pod that mounts /workspace, every remote path is under /root/art. Stop pods when idle. Pod cap $130 for the whole pass.
- Venice: never below $25.30; check the live balance before every call (the ${S}/clean/code/venice_up.py pattern, never vimg.py); log every call to ${S}/new_body/spend.jsonl with a track tag; caps per CANON_PLAN §7.1; nothing nude or explicit to Venice, ever (the hosted nude fallback is dropped, DECISIONS ES).
- Write only under ${C}. Disk here is tight (about 2.8 GB free): candidates stay on the pods, scratch in /dev/shm (keep it under 4 GB), only picks come back; a disk check before big writes; below 1.2 GB free, stop and report.
- This machine is busy (4 CPUs, load about 9). Keep local image jobs light, and run heavy work on the pods.
- No AI model names in anything the owner reads. Plain words. A relayed owner message about another topic is no reason to stop.
`
const ok = r => /verdict"?\s*:\s*"?pass/i.test(String(r)) && !/must_fix"?\s*:\s*\[\s*[^\]\s]/i.test(String(r))
async function piece(key, what, ph) {
  let built = await agent(`${COMMON}\nBuild ${what}\nWrite notes to ${C}/notes/${key}.md (what was made, files, checks run with numbers, deviations). Return a summary.`, { label: `build:${key}`, phase: ph, effort: 'high' })
  let v = null
  for (let round = 1; round <= 3; round++) {
    v = await agent(`${COMMON}\nIndependently verify ${key} (${what}) against CANON_PLAN §3.1 and its own acceptance line in §3.2. Re-run the code checks yourself, look at the outputs at true scale and zoomed (beside the full figure for anything near the explicit zone), and try to break it. Must-fix: any rule above broken, a look fact wrong (CANON_PLAN §1.5), a check failing, an invented tattoo or metal, a redrawn head or piercing, a hollow check. Return JSON-like text {verdict: pass|fail, must_fix: [...], should_fix: [...], notes}.`, { label: `verify:${key}:${round}`, phase: ph, effort: 'high' })
    if (ok(v) || round === 3) break
    built = await agent(`${COMMON}\nFix ${key}. The verifier said: ${String(v).slice(0, 7000)}. Fix every must-fix and cheap should-fix, re-run the checks, and update ${C}/notes/${key}.md. Return a summary.`, { label: `fix:${key}:${round}`, phase: ph, effort: 'high' })
  }
  log(`${key}: ${ok(v) ? 'PASS' : 'NOT PASSED after 3 rounds'}`)
  return { key, passed: ok(v), built: String(built).slice(0, 2500), verdict: String(v).slice(0, 2500) }
}

const [pods, code] = await parallel([
  async () => {
    const setup = await agent(`${COMMON}
W2 part 1: pods.
1. Read the Runpod balance and log it to ${C}/ledger.md.
2. Write ${C}/pilot/BARS.md BEFORE any result, with the pass bars of CANON_PLAN §4.3: crispness per the clean master's JUDGE if it exists, else provisional σ ≤ 0.35 after FINISH, measured on the 2× master (DECISIONS ES 4); new-structure share under 1%; rows within ±3 px after WARP; large-region ΔE00 under 2; no invented tattoo or metal; and, for the nude-base candidates, the anatomy bar (correct adult male anatomy, centred, moderate, matching the clothed bulge) and the explicit-zone measures taken separately.
3. Create Pod A "paint" (about 40 GB of tools) and Pod B "views" (about 80 GB), each with its own disk and no network volume, on the best available GPU (RTX PRO 6000 class first; EUR-IS-1, else another data centre). Price-check the disk first.
4. Write and run setup scripts ${C}/pods/setup_A.sh and setup_B.sh per TOOLS.md's toolchain: the anime painting model and inpainting with line/depth control and a style adapter on Pod A; the masked-edit model with its new-angle adapter, headless Blender and an open base mesh for the proxy body on Pod B; the restore model and layer-split tool where TOOLS puts them. Pods download weights themselves.
5. Record times from a fresh disk to the first image.
6. Start the pod queue runner and the idle watchdog as ONE background script with nohup, logging to ${C}/ledger.md, so pods stop after 10 minutes with no job even if no workflow is alive. Test it by letting one pod go idle.
Return pod ids, GPU, disk, cost per hour, setup times, the watchdog PID, and anything that failed.`, { label: 'pods:setup', phase: 'Pods and pilot', effort: 'high' })
    const proxy = await agent(`${COMMON}
W2 part 2: the proxy body.
Fit the posable proxy body (open base mesh, headless Blender on Pod B) to his numbers: the 8-head rows and per-row widths from ${S}/new_body/tall5/measure.json and the picked art's outline (final_E2_MB, measured in code here).
Render orthographic depth, normal and silhouette at the front's rows for front, 90° his right, 90° his left, back and 37° three-quarter both ways, plus a left hand-on-hip pose.
The rendered front silhouette must match his clothed outline minus fabric within the bars.
Save the renders' small previews and numbers under ${C}/proxy/ (large renders stay on the pod).
Pods setup said: ${String(setup).slice(0, 3000)}
Return the fit numbers and file list.`, { label: 'pods:proxy', phase: 'Pods and pilot', effort: 'high' })
    const pilot = await agent(`${COMMON}
W2 part 3: the pilot, exactly CANON_PLAN §4.3 items 1–6, against ${C}/pilot/BARS.md (already written; do not change it).
- Nude-base candidates: 8 seeded each from the two anime routes and the masked-edit route, on T5, from the tee hem to the knees, at the shrunk full frame AND at the full 1× frame, with the explicit zone measured separately.
- One garment (the bandeau and one jeans leg) three ways. The Venice route is clothed only, at $1 max.
- One clothed side view from the proxy, two ways, with row drift after WARP and a mirror check.
- The layer-split tool on the clean front.
- The left hand on hip, 4 candidates.
- Two independent full-figure reviews of the top nude-base candidates: one for anatomy, one for likeness and style. Run them as Explore agents only if you can pass images by path. Otherwise do them yourself, carefully, as a second pass, and say so.
Keep candidates on the pods; bring back small previews and the picks only.
Write ${C}/pilot/PILOT.md with every number and the working resolution of every run.
Proxy: ${String(proxy).slice(0, 2000)}
Return a summary with the numbers.`, { label: 'pods:pilot', phase: 'Pods and pilot', effort: 'high' })
    const result = await agent(`${COMMON}
Independent pilot judge.
- Read ${C}/pilot/BARS.md and ${C}/pilot/PILOT.md.
- Re-measure a sample of the numbers yourself from the returned previews and picks.
- Look at the top nude-base candidates as full figures, at true scale, with the explicit zone beside the full figure.
Name one primary and one fallback route per piece type (nude base, garment fabric, clothed new view, layer split, hands), or say that a type fails every route; the nude base then goes to the lead (no hosted fallback).
Write ${C}/pilot/RESULT.md. Return the verdict per piece type.`, { label: 'pods:judge', phase: 'Pods and pilot', effort: 'high' })
    return { setup: String(setup).slice(0, 3000), proxy: String(proxy).slice(0, 2000), pilot: String(pilot).slice(0, 3000), result }
  },
  async () => {
    const found = await piece('W1-foundations', `W1 foundations, in code, under ${C}/found/:
- A1, the anchor table v2, measured on final_E2_MB: rows, pivots, rest angles, every small item, per-view frames, depths from the proxy later. It must reproduce T5 and the final within 1 px.
- A2 tattoos as vector code from their written specs (CANON_PLAN §1.5 and DECISIONS: search "rose", "heart", "tally", "swoosh"): the rose with a leafy vine on his left pec to the shoulder; one crescent swoosh on each hip; the heart outline above the pubic hair; the 正 tally on the upper outer front of his left thigh, with 12 inked marks plus washable marker marks.
- A4: skin replays ported from the T8 build scripts (freckles, flush, belly depth).
- A6: the per-item checker v2, tuned on the finals (0 false alarms) and on known-bad outputs (catches all).
- The O1 owner drafts: flat, true-scale drafts of the rose, heart, tally, tongue barbell and nipple barbells, as ${C}/owner/O1_drafts.png. The tattoo drafts are flat line art on a neutral skin swatch, not on a body.
A3 (metal kit) and A5 (finish tool) wait for the clean master's RESULT. If ${S}/clean/RESULT.md exists when you finish, do them too; otherwise note them as waiting.`, 'Foundations')
    const face = await piece('W3-face', `W3 face pieces at 2× in code, under ${C}/face/, from the picked head of final_E2_MB (uncleaned now; the recipe is stored as code so it re-runs on the clean head): D2 brows; D3 eyeballs, irises, catchlights; D4 lids down to closed (E2); D5 cheeks; D6 nose with the hoop pinned (his right nostril); D7 lips (neutral painted from MA's geometry, the MB smirk as a habit tone over it); D8 mouth interior with teeth, fangs cut from the MB pixels, the tongue and the tongue barbell; D9 jaw and chin; D10 skin maps; D11 physiology layers (flush, tears, sweat, saliva); D12 face anchors and P_art. Paint only: no model redraws his eyes or mouth. Acceptance: the art matches the face page within 1 level at P_art; the lids close fully with no gap; eye and lip landmarks within 1 px.`, 'Face')
    const outfit = await piece('W5-hard', `W5 canon outfit hard parts in code, under ${C}/outfit/, from OUTFIT_SPEC numbers fitted to final_E2_MB's rows: the code silhouettes of every canon garment (socks, platform boots, baggy jeans fastened and unfastened with rip windows as alpha holes, the studded belt on, unbuckled and hanging open, and off, the bandeau, the straps ×2, the choker, the cuffs ×2), plus PAINT for the hard parts: studs every 130 px, the buckle and prong, rivets, laces, the bow, tread, the 17 px straps, fray threads and stitching. The fabric fill comes later over B1. Acceptance: matches OUTFIT_SPEC within 5 px (waistband, belt and bandeau rows, strap x); the tally shows 2–3 strokes through the left upper slit (against A2).`, 'Outfit hard parts')
    return { found, face, outfit }
  },
])
return { pods, code }
