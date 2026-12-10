export const meta = {
  name: 'piercing-detail-proto',
  description: 'Give his piercings real dimension (highlight, shading, rim light, contact shadow, entry point) instead of flat dots: style spec, two methods prototyped on a copy of the canon front, judged, method locked for the full pass',
  phases: [
    { title: 'Spec', detail: 'every piercing: material, light, shape, size, how it sits in skin' },
    { title: 'Prototype', detail: 'method 1 precise paint-over; method 2 image-model crop re-render' },
    { title: 'Judge', detail: 'reads as real jewelry in his style; fidelity; no drift' },
    { title: 'Lock', detail: 'merge the best, write the recipe for the full pass' },
  ],
}

const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const V = S + '/venice_help'
const T = V + '/turnaround'
const P = V + '/piercing_detail'
const VIMG = 'python3 ' + T + '/tools/vimg.py'

const CTX = `CONTEXT
- Taylor Rae Boyd: the user's own original adult character, a 22-year-old femboy man (he/him), drawn in a clean cel-shaded anime style. Canon front (the user's chosen original): ${V}/him/him_front_Apose.png (1664x2496). Verified detail sheet: ${V}/him/HIM_DETAILS.md (read the "Piercings" table, 10 piercings: septum ring, black brow barbell on his left brow, 2 black "vampire bites" lip studs, black upper-helix ball, silver mid-helix hoop, 2 thick silver lobe hoops, silver rim hoop on his right ear, horizontal silver navel barbell with a skull charm; plus "How the silver is drawn", and Never drift #14-#19).
- USER TODAY: "I want you to give some detail to the vamp bites also. Id like because it reads better as piercings instead of two black dots. Same applies to his other piercings. Shouldnt look flat cause they arent."
- GOAL: every piercing reads as a real, three-dimensional piece of jewelry, in HIS art style (cel-shaded, clean line art: crisp, not photoreal, not airbrushed blobs), while keeping its exact place, count, colour/metal, gauge and orientation. Black pieces (vampire bites, brow balls, helix ball) stay black but glossy: a dark body with a gradient, a crisp specular highlight on the light side, a faint rim light on the shadow side, a thin dark outline, a tiny contact shadow on the skin below/behind, and a hint of where the post enters the skin (a small skin dimple or a short visible post where the angle allows). Silver pieces read as polished metal: tube shading on hoops (light stripe, dark core, reflected light), the inner edge of the ring darker where it passes through the skin, small contact shadows; the septum ring's two tips and its pass through the septum; the navel skull with sculpted cranium/eye sockets/teeth and two shaded end balls. Light direction must match the canon's own lighting (work it out from the face and hair shading and say what it is). A small size increase (at most about 25 percent) is allowed if the detail needs room at this resolution; say where you used it.
- Other jobs are running: never overwrite ${V}/him/him_front_Apose.png or anything in ${T}/final, ${T}/v2, /home/user/kyoko-agent/taylor/live or ${S}/rig_him. Work only on COPIES under ${P}/.
- TOOLS: PIL, numpy, scipy, cv2 (precise; supersample then downsample for anti-aliasing). The Venice image tool: ${VIMG} edit --model seedream-v5-5-edit --prompt-file P.txt --image IN.png --out OUT.png --extra '{"resolution":"2K"}' --note "..." (about 0.05 USD; short prompts; auth is proxy-injected, never look for a key). Spend cap for this workflow: 2 USD.
- No git, no Drive, no pods. Disk is tight: keep files small. Never glob rm -rf. No model names in files meant for the user.`

phase('Spec')
const spec = await agent(CTX + `YOUR STAGE: SPEC. Zoom into every piercing on the canon (x6 crops; make ${P}/spec/crops_before.png, labelled). Measure each one's place, size, colour and current drawing. Work out the canon's light direction. Write ${P}/PIERCING_STYLE.md: for each of the 10 piercings, the target look in this cel style (body tones, highlight shape and spot, rim light, outline, contact shadow, skin entry, any visible post/bar, size), what it must NOT become (flat dot, blob, ring where there is a stud, photoreal chrome that clashes), and how it should look in profile and from behind (for the side/back views and the nude set later). Also scales: the full-body images (piercing about 5-12 px) and the phone rig face plates (about 2x). Return a summary.`, { label: 'spec', phase: 'Spec' })

phase('Prototype')
const METHODS = [
  { key: 'paint', text: 'METHOD 1, PRECISE PAINT-OVER: render each piece procedurally at 8x on a transparent layer (spheres, tori, bars, the skull) with the spec shading, then downsample and composite over the canon copy with tight masks, matching line weight and outline colour. No model calls.' },
  { key: 'model', text: 'METHOD 2, IMAGE-MODEL CROP RE-RENDER: for each piercing (or a small group), crop a tight region, upscale x4, have the image model redraw ONLY the jewelry with the spec look (very short prompt: what the piece is, glossy, dimensional, highlight and shadow, same place, keep everything else identical, no fangs, no teeth), downsample and composite back through a tight feathered mask so skin, freckles, lips and line art stay pixel-identical outside the jewelry. At most 16 calls.' },
]
const protos = (await parallel(METHODS.map(m => () => agent(CTX + `YOUR STAGE: PROTOTYPE. ${m.text}
Spec: ${P}/PIERCING_STYLE.md (summary: ${String(spec).slice(0, 2500)}).
Do all 10 piercings on a copy of the canon front. Save ${P}/${m.key}/front_detailed.png (1664x2496), ${P}/${m.key}/crops_after.png (the same x6 labelled crops as crops_before.png, before and after side by side), and the head at 1x and 2x (${P}/${m.key}/head_1x.png, head_2x.png) so judges can see how it reads at normal size. Prove nothing else changed (diff mask image + changed bounding boxes per piercing). Also do the 3 piercings of one rig mouth plate copy (${S}/rig_him/rig/ plates; copy one, e.g. the neutral plate, into ${P}/${m.key}/rig_plate_detailed.png) to show the 2x scale. Return what you did per piercing, calls, and known flaws.`, { label: `proto:${m.key}`, phase: 'Prototype', schema: { type: 'object', properties: { summary: { type: 'string' }, per_piercing: { type: 'array', items: { type: 'string' } }, calls: { type: 'number' }, flaws: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'per_piercing', 'flaws'] } })))).filter(Boolean)

phase('Judge')
const JS = { type: 'object', properties: { per_piercing: { type: 'array', items: { type: 'object', properties: { piercing: { type: 'string' }, paint_0_10: { type: 'number' }, model_0_10: { type: 'number' }, better: { type: 'string' }, notes: { type: 'string' } }, required: ['piercing', 'paint_0_10', 'model_0_10', 'better'] } }, summary: { type: 'string' } }, required: ['per_piercing', 'summary'] }
const judges = (await parallel([
  () => agent(CTX + `YOUR STAGE: JUDGE (lens: DOES IT READ AS REAL JEWELRY, the user's point). Compare ${P}/paint/ and ${P}/model/ against ${P}/spec/crops_before.png: crops_after.png, head_1x.png, head_2x.png, the full images. Per piercing: which reads as a real dimensional piercing at NORMAL viewing size (1x), not just zoomed, while still looking like his cel-shaded art? Score both 0-10.`, { label: 'judge:reads', phase: 'Judge', schema: JS }),
  () => agent(CTX + `YOUR STAGE: JUDGE (lens: FIDELITY AND CRAFT). Compare ${P}/paint/ and ${P}/model/ with the canon and HIM_DETAILS.md. Per piercing: same place, count, side, metal/colour, gauge and orientation; line weight and outline colour match; no halos, seams, smudges, changed skin/freckles/lips/hair; no fangs or teeth; consistent light direction across all pieces. Score both 0-10. Use the diff masks.`, { label: 'judge:fidelity', phase: 'Judge', schema: JS }),
])).filter(Boolean)

phase('Lock')
const lock = await agent(CTX + `YOUR STAGE: LOCK THE RECIPE. Judges: ${JSON.stringify(judges).slice(0, 7000)} Prototypes: ${JSON.stringify(protos).slice(0, 4000)}
Per piercing, take the better method (or merge both: e.g. model detail on silver, paint on black studs) and fix every flaw the judges listed, producing ${P}/final_proto/front_detailed.png, crops_after.png, head_1x.png, head_2x.png and rig_plate_detailed.png. Then write ${P}/RECIPE.md: the exact, repeatable steps (scripts under ${P}/tools/, parameters, prompts) to apply this look to: the canon front, the clothed side/back views (profile and back rules), the revised-face v2 views and the nude set when they exist, and every rig face plate and mouth sprite (studs move with the lower lip). Include a checklist a checker can run. Also write ${P}/SPEC_LINES.md: short wording to add to HIM_DETAILS.md (piercing table + Never drift) and to the image prompts (HIM_PROMPT_LONG.txt must stay <= 1400 characters, HIM_PROMPT_SHORT.txt <= 500) so future images draw them dimensional. Do NOT edit those files yourself. Return a summary, the per-piercing method, and remaining flaws.`, { label: 'lock', phase: 'Lock', schema: { type: 'object', properties: { summary: { type: 'string' }, methods: { type: 'array', items: { type: 'string' } }, flaws: { type: 'array', items: { type: 'string' } } }, required: ['summary', 'methods', 'flaws'] } })

return { spec, protos, judges, lock }
