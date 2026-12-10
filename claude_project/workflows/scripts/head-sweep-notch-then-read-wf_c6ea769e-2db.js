export const meta = {
  name: 'head-sweep-notch-then-read',
  description: 'Smooth the jaw/neck outline notch in the head-sweep variants, confirm, then run the pre-registered blind R2 reads per size (DECISIONS FN)',
  phases: [
    { title: 'Fix', detail: 'one continuous jaw-to-neck stroke at the right corner; rebuild; zoom check' },
    { title: 'Confirm', detail: 'fresh eyes on the corners at 1x-4x' },
    { title: 'Read', detail: 'hs_read_wf.js: two blind panels per size under R2' },
  ],
}
const S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
const HS = `${S}/new_body/head_sweep`
const KEEP_OUT = `Never open: any path containing cb07da2d; anything under /root/.claude/uploads; any *Canon_pack* file; ${S}/new_body_refs/; ${S}/detail_refs/; ${S}/owner_expr_refs/; ${S}/venice_help/turnaround/final/; folders named adult_cues, adult_femme, fly_half, fire2, refs_excluded, refs_drive, nipref, taylor/nip, nude_*. Never read, print or store any API key. No image model and no paid calls: code only. Write only under ${HS}/. Delete only by explicit absolute paths.`
const V = { type: 'object', properties: { verdict: { type: 'string', enum: ['pass', 'fail'] }, must_fix: { type: 'array', items: { type: 'string' } }, notes: { type: 'string' } }, required: ['verdict', 'must_fix', 'notes'] }
const NOTCH = `A fidelity check of the head-sweep build found this must-fix: in h32, h44 and hog the sticker outline has a stair-step notch at the RIGHT jaw corner, where the scaled jaw meets the rebuilt right neck line. It sits near canvas (1033,653) in h32, (1042,647) in h44 and (1050,643) in hog. The grey outline runs down the jaw, jogs about 4-5 px sideways, then continues down the neck, with a small dark tooth of jaw/neck ink in the jog. now.png makes one clean V there. h16 and h21 have a smaller 1-2 px version near (1028,657). Another checker also noted the neck line's top is squared off at h32+.`
phase('Fix')
let fix = await agent(`${NOTCH}

Fix it in ${HS}/build.py (read ${HS}/NOTES.md first, including "Jaw/neck join (fix round 1)"). Make the right neck line meet the jaw contour as one continuous stroke, and make the regenerated outline turn the concave corner as one smooth curve, e.g. carry the neck line a few px further under the jaw and taper it into the jaw ink, and/or close the outline mask at that corner (a small morphological close local to the corner) before the outline is regenerated. Fix h16 and h21 too. Keep the change local: nothing below the neck and nothing in the face may change (body_pixels_identical must stay 1.0; old_head_exposed_not_bg_or_ring must stay 0; head measurements unchanged). Keep a copy of build.py as work/build_before_notchfix.py before editing. Rebuild all six variants and now.png, measure.json, check crops, and both lineups (work/make_lineup.py). Then check the corner yourself: make zoom sheets at 1x, 2x and 4x of both jaw corners for now + all six into ${HS}/zz_chk/ (corner_R_all_v2.png, corner_L_all_v2.png) and look at them. Report what changed, the px changed per variant versus the pre-fix build and where, and update NOTES.md. ${KEEP_OUT}`, { label: 'fix:notch', phase: 'Fix' })
phase('Confirm')
let ok = false
let last = null
for (let round = 1; round <= 3 && !ok; round++) {
  last = await agent(`Check the head-sweep variants after a jaw/neck notch fix. Do not edit build files. The images are ${HS}/now.png, h08.png, h16.png, h21.png, h32.png, h44.png and hog.png (1936x3111; read ${HS}/NOTES.md and measure.json). The previous must-fix was: ${NOTCH}
Crop and look at both jaw corners and the whole neck/choker/lock area for every variant at 1x, 2x, 3x and 4x (save your crops under ${HS}/zz_fid3/). Must-fix only for something a person would see at 1x or 2x: a notch, step, gap, grey inside skin, a doubled line, old head showing, a broken outline, or any face or body change. With code, confirm nothing changed below source row 543 against now.png and that the face box is unchanged against the pre-fix build if one is kept under work/. Fix result to check: ${JSON.stringify(fix).slice(0, 4000)}. ${KEEP_OUT}`, { label: `confirm:${round}`, phase: 'Confirm', schema: V })
  if (last && last.verdict === 'pass') { ok = true; break }
  if (round < 3 && last) {
    fix = await agent(`The check after your notch fix found: ${JSON.stringify(last.must_fix)}. Notes: ${last.notes.slice(0, 2000)}. Fix these in ${HS}/build.py, keeping the change local as before, rebuild all six variants, both lineups and the checks, and report. ${KEEP_OUT}`, { label: `fix:r${round + 1}`, phase: 'Fix' })
  }
}
if (!ok) {
  log('Notch not confirmed after 3 rounds: reads not started')
  return { notch_ok: false, last }
}
phase('Read')
const read = await workflow({ scriptPath: `${S}/new_body/hs_read_wf.js` }, { codes: args.codes })
return { notch_ok: true, fix, confirm: last, read }
