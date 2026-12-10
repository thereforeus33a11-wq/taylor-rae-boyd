export const meta = {
  name: 'canon-pass-plan',
  description: 'Plan the canon pass: his clean nude base plus outfit layers in front, side and back views, cut into rig-ready pieces with hidden parts painted, extra views, at the clean-master crispness bar; fast parallel production with Venice and GPU pods; review',
  phases: [
    { title: 'Study', detail: 'what exists, what worked before, what tools and budget we have' },
    { title: 'Plan', detail: 'production plan with parallel tracks and gates' },
    { title: 'Review', detail: 'adversarial review' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/canon'
const COMMON = `
Context: Taylor Rae Boyd is the owner's original adult character: an adult man (he/him), a tall curvy femboy, 6'1", 8 heads tall, left-handed. He lives as a layered 2D body in a web app on the owner's Android phone. The CANON PASS makes his final art: a full-skin nude base with clothes as separate layers on top (outfit per ${S}/new_body/outfit/OUTFIT_SPEC.md), in front, side and back views, cut into rig-ready pieces with the hidden parts painted, per the work order in ${S}/rig2/ARTICULATION_SPEC.md section 4 (plus sections 12 and 13: three-quarter face rigs, sleep seated/lying views, side walk art, hand variants in order). His current front art: ${S}/new_body/detail/mouth/final_E{1,2}_M{A,B}.png (the owner picks eyes E1/E2 and mouth MA/MB; E2 and MB are recommended); a clean 2x master of those is being made in ${S}/clean (see ${S}/clean/AUDIT.md and later JUDGE.md, RESULT.md as they appear): the canon pass starts from the clean master and must meet its crispness bar. History and rules: ${S}/taylor/fix14/DECISIONS.md (read sections DB onward, and search it for: consistency study, layers vs 3D anchors, R2, DQ, canon, outfit, tally, heart tattoo, nude, quarantine).
Rules that bind the plan:
- Explicit and nude art of THIS body (the T5/T8 body: 8 heads, his face, his curvy adult figure) is unlocked under R2 (DECISIONS DQ). Any changed face or skin needs its own R2 two-panel read first. No headless explicit close-ups as a workaround. No minimum-change search aimed at gaming any gate. No sexual art in school-uniform styling. Never put an age number in any image or reviewer prompt ("adult man" only). Nothing sexual involving minors, ever.
- User references are reference only and never image-model inputs: never open ${S}/new_body_refs, ${S}/detail_refs, ${S}/owner_expr_refs, refs_excluded, refs_drive, nipref, taylor/nip, paths with cb07da2d, anything under /root/.claude/uploads, files named adult_cues*, adult_femme*, fly_half*, fire2*, nude_*, or venice_help/turnaround/final. The owner's clothed front ${S}/new_body/user_front_clothed_51489.png and his own T5/T8/clean art may be edit inputs.
- Budget: Venice balance about $112 (the owner just added $85); never let it go below $25 in any workflow. GPU pods: the owner approved using and adding pods (about $2.69/hour each; start/stop the existing 30uguitjn0lb2h, mcqzj38h4ilxc9, 8qzmd1xtpmuebs, or create new ones; never touch 2xflndcnslwqgy, volume pzgwdzite9 or xtwd3p8rp74p0b; stop pods when idle; the key in /tmp/claude-0/secret/rp_key is never printed). Open-weight image models on pods are allowed for this art.
- The owner wants it fast without losing quality: plan parallel tracks (several workflows at once, each capped at 2 agents; cloud sessions can take code-only work), and say what can start BEFORE the owner's eye/mouth pick (most of the body, clothes and hidden parts don't depend on it).
- Write only under ${OUT}. Plain words, no AI model names in the plan.
`
phase('Study')
const study = await parallel([
  () => agent(`${COMMON}
Study what exists and what worked: the art history in DECISIONS (how T0, T5, T8, the side and back views of earlier bodies, the layered 2D body, the consistency study and the R2 tests were made, what failed and why), the current 2D layer pipeline (${S}/body2d, /home/user/kyoko-agent/taylor/live/rig and js/bodies/body2d.js), OUTFIT_SPEC.md, and ARTICULATION_SPEC section 4's full part list. List every piece the canon pass must deliver (nude base pieces, hidden paint, each outfit layer, each view, each variant), with its size, which method could make it, and its dependencies. Write ${OUT}/STUDY.md. Return a summary.`, { label: 'study:art', phase: 'Study', effort: 'high' }),
  () => agent(`${COMMON}
Study the tools: (1) Venice's image models and endpoints available now (generate, edit/inpaint with masks, upscale; their docs, prices, size limits, how well they keep identity and line style; check ${S}/new_body/spend.jsonl and earlier workflow notes for what was used and how it behaved); (2) open-weight options on a GPU pod for anime-style art: base models and fine-tunes good at this style, inpainting, ControlNet-style pose/line/depth control, reference or identity adapters, consistent multi-view (side/back from front), and upscalers; estimated GPU time per image; (3) code-side tools for cutting layers, painting hidden parts by extension, mesh/pivot setup. Recommend a toolchain per piece type that gives the crispest, most consistent result fastest, with fallbacks. Write ${OUT}/TOOLS.md. Return a summary.`, { label: 'study:tools', phase: 'Study', effort: 'high' }),
])
phase('Plan')
const plan = await agent(`${COMMON}
Write ${OUT}/CANON_PLAN.md from ${OUT}/STUDY.md and ${OUT}/TOOLS.md (summaries: ${JSON.stringify(study).slice(0, 8000)}):
1. The deliverables list (every piece, view, variant), with acceptance checks: identity (same face, body, proportions as T8/clean master), crispness (the clean-master bar), consistency across views and layers (measurements that must match), rig-readiness (ARTICULATION_SPEC 4.10), and the R2 reads that apply.
2. The method per deliverable (tool, inputs, masks/controls, how many candidates, how picked), and how consistency across views is enforced.
3. Parallel tracks and their order: what starts now (before the owner's E/M pick and before the clean master is done), what waits, and the critical path. Aim for the front canon set in about 4-6 hours of wall time and the rest within a day, without cutting checks.
4. Gates: independent checks per piece, blind reads where identity or vibe matters, the R2 two-panel reads, the owner's look-over points.
5. Budget: Venice spend per track and total (stay above $25), pod hours, and stop rules.
6. Hand-offs: exactly what R5 (the renderer) and live sight need from the canon pass, and file layout.
7. Risks and fallbacks.
Return a summary.`, { label: 'plan', phase: 'Plan', effort: 'high' })
phase('Review')
const review = await agent(`${COMMON}
Adversarially review ${OUT}/CANON_PLAN.md: will each method really give crisp, consistent, on-model art (check claims against TOOLS.md sources and the history in DECISIONS)? Is any rule above broken or at risk (R2 reads, no gate-gaming, no age numbers, references never used as inputs, budget floors, pods)? Is the parallel schedule real (dependencies, the 2-agents-per-workflow cap, disk space on this machine: about 2 GB free, so big outputs should live on a pod or be cleaned)? Does it deliver everything ARTICULATION_SPEC section 4 asks? Fix plain errors in place (keep ${OUT}/CANON_PLAN.pre_review.md) and list them under "Review fixes"; list bigger items for the lead. Return the verdict.`, { label: 'review', phase: 'Review', effort: 'high' })
return { study, plan, review }
