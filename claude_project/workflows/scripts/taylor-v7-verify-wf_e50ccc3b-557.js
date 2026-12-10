export const meta = {
  name: 'taylor-v7-verify',
  description: 'Three independent reviewers check the v7 Taylor turnaround: tan lines vs originals, edit artifacts, cross-view consistency',
  phases: [{ title: 'Review', detail: 'tan lines, artifacts, consistency' }],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor'
const U = '/root/.claude/uploads/92ef3f2d-a1a1-5b02-b499-03009080fbe7'
const D = '/home/user/kyoko-agent/taylor'
const BASE = `You are reviewing a finished 4-view character turnaround of "Taylor", an adult woman in her early twenties from the user's own comic (a lean, fit bike courier). Judge only her design and the image quality.
Files (1664-1696 px wide, ~2500 px tall each): FRONT ${D}/front_v7.png, HER-LEFT SIDE (faces image-left) ${D}/herleft_v7.png, HER-RIGHT SIDE (faces image-right) ${D}/herright_v7.png, BACK ${D}/back_v7.png, assembled sheet ${D}/turnaround_v7.png.
Previous versions for reference (to see what was edited): ${D}/front_v6.png, ${S}/v6gen/HRd.png (her-right before a buttock slimming warp at x 560-815, y 950-1300), ${S}/v6gen/back__seedream-v5-5-edit__0.png (back before edits: a long shirt hem was removed at y 700-875 between the hair tips, gloves relit, gloss removed on the buttock crescents at x 650-735,y 1130-1200 and x 955-1025,y 1100-1180, pale heel caps added at y 2360-2400).
User's ORIGINAL comic art (ground truth): ${U}/34f934ad-image.png (crotch close-up on bike), ${U}/05b4bed0-image.png (page with standing front + buttocks from behind), ${U}/24536e9f-image.png (abs), ${U}/47a9aab9-image.png (from below), ${U}/54c7567f-image.png (buttocks from behind close), ${U}/de98bf99-image.png (from below behind), ${U}/e7c77282-image.png (side-back hip), ${U}/58a6821a-image.png (sitting, legs spread: the clearest view of the tan lines), ${U}/fb855a25-image.png (pedal foot: pale sole band on the side of the foot).
Spec: ${D}/taylor_spec.md (read section "7-USER" and section 10).
How to look: use the Read tool on images. To zoom, write short Python (PIL) scripts that crop/upscale (2-4x, NEAREST or LANCZOS) into ${S}/verify7/<your-label>/ and Read them. Do not modify any other file. Report every problem with the file, exact pixel box (x0,y0,x1,y1) in that file's coordinates, what is wrong, and a concrete fix. Severity: high = a viewer would notice at sheet scale or it contradicts the user's originals; medium = visible when zoomed to 100%; low = nitpick. Do not report things that match the originals. Be concrete and skeptical; verify each claim by zooming.`
const LENSES = [
  { key: 'tanlines', text: `YOUR FOCUS: TAN LINES vs the user's originals (the user just complained about these). Rule from the originals: one crisp pale band of the SAME width hugs every edge of the shorts - along the waistband hip to hip and across the lower back, and along both leg openings (inner thighs from the crotch, under the cuffs, round to the outer hip), widening into broad freckled crescents on the buttocks at the back. No wedge rising up the hip sides. Check all four views at the waist, hips, leg openings, crotch, buttocks; also the sleeve tan bands, underbust strip, and the pale soles (side views: band along the bottom contour of the foot; back: pale cap at the bottom of each heel). Compare band widths across views (scale-normalised) and with the originals.` },
  { key: 'artifacts', text: `YOUR FOCUS: EDIT ARTIFACTS. The user just said about an earlier back view: "You can still see the lines and some smudges of where ya tried to remove the shirt". Hunt for any leftover lines, smudges, seams, blotches, colour blocks, streaks, halos, jaggies, broken or doubled outlines, warped/squashed details, or patches that do not match the cel-shaded comic style. Scan systematically at 100-200% zoom: back view lower back between hair tips (x 640-1040, y 700-960), back gloves (x 440-600 and 1060-1220, y 1030-1280), back crescents, back heels; front hips and leg openings (x 540-1060, y 920-1260); her-right buttock/shorts (x 540-900, y 900-1350); every edited area listed above, plus a general sweep of each whole figure.` },
  { key: 'consistency', text: `YOUR FOCUS: CROSS-VIEW CONSISTENCY and spec. Do the four views read as one character turned around: same height/scale, same body build (lean and fit, NOT thick or extra curvy - compare the two side profiles' buttock and hip depth, waist), same hair colour and length, same visor, same shirt crop length (cropped tee ending just under the bust in front; in the back view no shirt hem should show below the hair), same shorts and cuffs, same glove reds (bright red lit, maroon only in shade), same skin tone and tan-line palette, same flip-flops? Check orientation facts (band-aid on HER LEFT knee: image-right in front, near knee in her-left view, hidden/far in her-right; fang at HER LEFT mouth corner; ahoge tip toward HER LEFT; logo on HER LEFT chest). Report every mismatch.` },
]
const SCHEMA = {
  type: 'object',
  properties: {
    issues: { type: 'array', items: { type: 'object', properties: {
      file: { type: 'string' }, box: { type: 'array', items: { type: 'integer' } }, severity: { type: 'string', enum: ['high', 'medium', 'low'] },
      problem: { type: 'string' }, fix: { type: 'string' } }, required: ['file', 'box', 'severity', 'problem', 'fix'] } },
    verdict: { type: 'string', description: 'one paragraph overall verdict' },
  },
  required: ['issues', 'verdict'],
}
phase('Review')
const res = await parallel(LENSES.map(l => () => agent(BASE + '\n\n' + l.text, { label: 'review:' + l.key, phase: 'Review', schema: SCHEMA }).then(r => r ? { lens: l.key, ...r } : null)))
return res.filter(Boolean)
