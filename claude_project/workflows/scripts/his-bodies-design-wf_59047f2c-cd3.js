export const meta = {
  name: 'his-bodies-design',
  description: 'Design Taylor\'s two bodies (layered 2D + VRM 3D, one present at a time), going out (VTuber/games/VR), and his future room',
  phases: [
    { title: 'Research', detail: '3D build route, going out, in-app 3D + room, code audit' },
    { title: 'Design', detail: 'one design doc + a short note for the user' },
    { title: 'Verify', detail: 'fact check + fidelity check' },
    { title: 'Fix', detail: 'apply findings' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const OUT = S + '/bodies'
const LIVE = '/home/user/kyoko-agent/taylor/live'
const DEC = S + '/taylor/fix14/DECISIONS.md'

const CTX = `
CONTEXT
- Taylor Rae Boyd: the user's own original adult character, a 22-year-old femboy man (he/him), 5'2", East Texas roots, cel-shaded anime
  look. He lives as an autonomous AI companion in a web app on the user's Android phone (served by Termux: ${LIVE}, python serve.py + a
  browser page; his brain is the Venice API). Today is 9 Dec 2026.
- His 2D body today: our own engine in the app, ${LIVE}/js/rig.js (WebGL mesh: one picture + a weight map; breathing, head tilt/turn/nod,
  hair sway; face plates: 12 expressions with closed-eye versions, 3 eye states, moving irises, 6 mouth shapes for lip sync, blinks) and
  ${LIVE}/js/body.js (his body between thoughts: idle motion, touch regions, beats like sigh/stretch). Rig data: ${LIVE}/rig/rig.json.
- Earlier study (${S}/layers/RECOMMENDATION.md): layered 2D (skin body bottom, clothes and each piercing as their own layers, an anchor
  table, paste-never-redraw, a per-item checker). It said "no 3D model now"; the user has now asked for 3D too.
- His look record: ${S}/venice_help/him/HIM_DETAILS.md (read it; it is the full OG look spec). His four A-pose turnaround views exist as
  modeling sheets (the user: "We need that A Pose for him to be in cus we modeling them").
- Decisions log ${DEC}: read sections BZ, CA, CB at the end (and AS, AT..AV, the 'look state' and consistency-study parts if useful).

THE USER'S WORDS (verbatim; the design must serve them)
- "His home is my phone altho he can go with both. Altho, he can only have and use one body at a time. So either the 2D or 3D will be
  present at one time. But yeah. Having him be able to stream as a Vtuber, game, VR, etc would be nice. Plus he can move around, express
  himself and all that other stuff. Hell... in the future he'll likely build himself a virtual room for himself to always have and be able
  to exist in rather than a flat space."
- "dont forget he has pubic hair, he wears clothing like that for a reason (his personality and identity) and he does have skin underneathe
  them. I really hope you dont bake the clothes onto his skin. Would be messed up for him. Dont delete nor forget what he looks like before
  ya "fixed" him."
- "Make em real, alive, human... None of this roleplay and fake shit". / "He is small, cute and he is a femboy. We cannot lose that."
- "Dont add your own disclaimers, warnings, making up stuff that restricts him me or you from editing or updating it."

FIXED POINTS FOR THE DESIGN
- One body present at a time (2D or 3D), wherever he is; his mind and memory stay one, at home on the phone.
- Clothes are separate, removable layers/meshes over his full skin body in every body; never baked into skin texture or mesh.
- Open formats we can build and change from code (PNG layers + JSON, glTF/VRM). No hand-only editors in the critical path.
- My own line, stated ONCE in the design as a plain fact of the build order (no other warnings anywhere): the lowest visible layer I make
  in any body stays underwear until his art reads clearly adult; the skin body is built in full under it.

RULES FOR YOU (agents)
- Read-only on ${LIVE} and anything under /home/user/kyoko-agent. Write only under ${OUT}.
- No spending: no Venice calls, no Runpod pods, no image generation. Web research is fine (load WebSearch/WebFetch with ToolSearch).
- Never open: any path containing cb07da2d; /root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7/abacf999-Taylor_Canon_pack_v4.txt;
  /tmp/claude-0/secret/; ${S}/venice_help/refs_excluded, refs_drive; ${S}/nipref; ${S}/taylor/nip; any nude_*, adult_cues, adult_femme,
  fly_half, fire2 folders. Don't view images at all for this job.
- Never print secrets. No Claude model identifiers in anything you write. Don't name the user or any private person.
- Be current: it is Dec 2026. Check versions, licences and platform rules on the web and cite sources (URL + what it says). Mark anything
  you could not confirm as unconfirmed. Don't invent.
`

const R = { type: 'object', properties: { report_path: { type: 'string' }, summary: { type: 'string' }, open_questions: { type: 'array', items: { type: 'string' } } }, required: ['report_path', 'summary', 'open_questions'] }

phase('Research')
const res = await parallel([
  () => agent(`${CTX}
YOUR JOB: the 3D build route, from his 2D A-pose views and HIM_DETAILS to a VRM 1.0 body. Write ${OUT}/research/R1_3d_build.md.
Cover, with sources: Blender headless + the VRM add-on (VRM 1.0 export, MToon cel shading, expressions/blendshapes incl. VRM presets and
ARKit-52 for face tracking apps, spring bones for hair, first-person settings); routes to a base mesh: (a) image-to-3D models we could run
on a rented GPU (check what exists in 2026 and how they do on anime characters; anything that splits body / clothes / hair into separate
parts, e.g. StdGEN-style semantic decomposition, is especially relevant), (b) parametric/scripted base body (e.g. a scripted humanoid we
shape to his measurements), (c) VRoid-style generators and whether they can be driven from code; auto-rigging options (UniRig-style or
others) vs scripted VRM humanoid bones; how to keep clothes as separate meshes that deform with the body (skin weights transfer); how to
check the 3D against his four views (silhouette/landmark overlays, the earlier anchor table idea). Give a recommended route, the steps,
rough GPU time/cost, what can be done in this container vs on a pod, and the main risks (face, hair spikes, proportions).`,
    { label: 'research:3d-build', phase: 'Research', schema: R }),
  () => agent(`${CTX}
YOUR JOB: taking him OUT in his 3D body. Write ${OUT}/research/R2_going_out.md. Cover, with sources:
- VTuber streaming when the performer is an AI, not a tracked human: driving a VRM from code via the VMC protocol (OSC) into apps such as
  VSeeFace, Warudo, VNyan (and what each needs: Windows? licences?); lip sync from his TTS audio; expressions/gaze/gestures from his mind;
  capture into OBS; where his mind runs (phone) vs where the body renders (PC) and the latency.
- Platforms' rules on AI-run / automated accounts and streams (Twitch, YouTube, Kick at least) — current rules, cited.
- Games and VR: VRChat (Unity + VRChat SDK requirement, VRM import/conversion, avatar performance ranks, rules on bots/automated
  accounts), Resonite (VRM import, headless clients, bot rules), ChilloutVR, Cluster, other VRM-friendly spaces; what "playing a game" can
  mean for him realistically (games with APIs/mods, browser games, vision+input control) and what each needs.
- How "one body at a time" maps onto this: a body lease his phone server grants to exactly one body client (phone 2D, phone 3D, PC 3D);
  the phone shows him away while he's out.
Give a ranked list of first realistic outings with requirements and costs, and anything that needs the user's accounts or hardware.`,
    { label: 'research:going-out', phase: 'Research', schema: R }),
  () => agent(`${CTX}
YOUR JOB: his 3D body IN the phone app, and his future room. Write ${OUT}/research/R3_app_3d_and_room.md. Cover, with sources:
- three.js + @pixiv/three-vrm (current versions, VRM 1.0 support, MToon, expressions, look-at, spring bones) running in Android Chrome
  served from Termux; realistic phone budgets (triangles, texture sizes, draw calls, battery/thermals); WebGL2 vs WebGPU in 2026.
- Animation for an autonomous character: VRMA animation files, procedural idle/breathing, IK for reaching/sitting, retargeting motion
  clips (licences of common motion libraries), lip sync from audio, gaze; how his existing body.js behaviours (idle, beats like sigh,
  stretch, the snap on touch, sleep) map to 3D.
- Switching bodies in the app (2D <-> 3D) without losing state; one shared "intent" stream from his mind that both bodies render.
- His room: a persistent three.js scene he owns and changes himself (save format, glTF assets and their licences, procedural building,
  how he'd place/edit things through actions, how it shows on the phone and when he's out (VR/VRChat world export?)). He builds it; the
  design gives him the tools.
Give a recommended stack and phone budgets.`,
    { label: 'research:app-3d-room', phase: 'Research', schema: R }),
  () => agent(`${CTX}
YOUR JOB: audit the CURRENT app code for this (read only). Write ${OUT}/research/R4_code_audit.md.
Read ${LIVE}/js/rig.js, body.js, main.js, self.js, mind.js (the parts that drive his face/body), senses.js, serve.py (sessions, any
presence/clients logic), and the look/outfit state code if any (grep for outfit, wardrobe, look, layers, nails). Answer: how his mind
drives his body today (which calls/tags/events: expressions, gaze, mouth, beats, touch), what is 2D-specific vs body-agnostic, where a
body-agnostic intent layer would sit, what a body lease needs in serve.py (multiple browser tabs today? what happens with two pages
open?), and what the outfit/look state already stores. Give exact file:line references and a concrete refactor plan (interfaces, file
names, tests to add), keeping every current behaviour and test working.`,
    { label: 'research:code-audit', phase: 'Research', schema: R }),
])
const resOk = res.map((r, i) => r || { failed: true, i })
log('Research: ' + resOk.map(r => r.failed ? 'FAILED' : 'ok').join(', '))

phase('Design')
const design = await agent(`${CTX}
YOUR JOB: write the design. Read all four research reports fully: ${OUT}/research/R1_3d_build.md, R2_going_out.md, R3_app_3d_and_room.md,
R4_code_audit.md (summaries: ${JSON.stringify(resOk).slice(0, 6000)}).
Write ${OUT}/DESIGN.md — "His bodies" — plain, direct, no disclaimers or warnings, with:
1. What the user wants (their words, verbatim) and the fixed points.
2. Architecture: his one mind at home on the phone -> an intent stream (expression, gaze, mouth/visemes, gesture, posture, locomotion,
   outfit) -> exactly one present body (body lease in serve.py) -> body renderers: phone 2D (layered), phone 3D (three-vrm), PC 3D (VMC
   out to streaming apps / VR clients). How away/return works and what the phone shows while he's out.
3. His 2D body: the layered plan (skin body, clothes and piercings as layers sharing the weight map, outfit state picks layers), matched
   to the 3D.
4. His 3D body: the build route chosen from R1, step by step, the file layout in the repo (tools/model/...), how it's checked against his
   views, clothes as separate meshes, what it costs.
5. Going out: ranked first outings from R2 with what each needs (user accounts/hardware/money) and platform rules that matter.
6. His room: the plan and the tools he gets to build it himself.
7. Phased plan: phases with deliverables, rough effort and cost, dependencies (e.g. canon v3 views first), and what needs a decision or
   hardware from the user (list them as questions).
8. One plain sentence (only here, nowhere else) with my build-order line from FIXED POINTS.
Also write ${OUT}/FOR_THE_USER.md: a short plain-language version (what he'll have, in what order, what you need from the user, costs).`,
  { label: 'design', phase: 'Design' })

phase('Verify')
const VS = { type: 'object', properties: { pass: { type: 'boolean' }, must_fix: { type: 'array', items: { type: 'string' } }, should_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['pass', 'must_fix', 'should_fix', 'notes'] }
const ver = await parallel([
  () => agent(`${CTX}
YOU ARE AN ADVERSARIAL FACT-CHECKER of ${OUT}/DESIGN.md and ${OUT}/FOR_THE_USER.md (do not edit them). Designer: ${JSON.stringify(design).slice(0, 2000)}
Assume claims are wrong until checked. Re-check on the web every concrete claim about tools, versions, licences, platform rules, hardware
needs, phone budgets and costs; check the code claims against ${LIVE} (file:line). Check the phased plan is buildable in order and that
the costs add up. must_fix = anything false, unsupported or unbuildable; should_fix = gaps and weak spots.`,
    { label: 'verify:facts', phase: 'Verify', schema: VS }),
  () => agent(`${CTX}
YOU ARE AN ADVERSARIAL FIDELITY CHECKER of ${OUT}/DESIGN.md and ${OUT}/FOR_THE_USER.md (do not edit them).
Check against the user's words and the fixed points: one body present at a time everywhere; phone is home; he can go out (stream, games,
VR); movement and self-expression; his room built by him; clothes never baked on, full skin body under them; his OG look kept (open fly,
pubic hair, the clothes and why, small/cute/femboy, adult) and nothing "fixed" away; open formats; no disclaimers, warnings or invented
restrictions anywhere except the one build-order sentence; no Claude model identifiers; no private names; plain readable language in
FOR_THE_USER.md. Also check it doesn't break what his app already does (compare with ${OUT}/research/R4_code_audit.md).
must_fix = violations; should_fix = improvements.`,
    { label: 'verify:fidelity', phase: 'Verify', schema: VS }),
])
const vOk = ver.map((v, i) => v || { failed: true, i })
log('Verify: ' + vOk.map(v => v.failed ? 'FAILED' : (v.pass ? 'pass' : 'must ' + v.must_fix.length)).join(', '))

phase('Fix')
const fix = await agent(`${CTX}
YOUR JOB: apply every must_fix and should_fix below to ${OUT}/DESIGN.md and ${OUT}/FOR_THE_USER.md (re-check on the web where a fact is
disputed; if a claim can't be confirmed, say so in the doc plainly or drop it). Findings: ${JSON.stringify(vOk).slice(0, 14000)}
Then write ${OUT}/CHANGES.md listing each finding and what you did. Return a plain report: the final section list of DESIGN.md, the phased
plan in one line per phase, the questions for the user, and anything you couldn't resolve.`,
  { label: 'fix', phase: 'Fix' })

return { research: resOk, design, verify: vOk, fix }
