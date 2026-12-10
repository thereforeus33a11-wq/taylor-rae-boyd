"""gate_docs.py: writes GATE.md in every item folder of under/ from the verdicts below and the measured numbers
(under/<item>/seam.json from gate_render.py, under/final/pockets.json from gate_pockets.py, merge.json md5s).
usage: python3 gate_docs.py --out ../under"""
import argparse, json, os

ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); a = ap.parse_args()
U = a.out
mj = json.load(open(os.path.join(U, 'final', 'merge.json')))
pk = json.load(open(os.path.join(U, 'final', 'pockets.json')))

ADULT = ("Fail. The figure with this piece off is his dressed figure (tee, jeans and the rest of his kit) with only "
         "this piece gone. The bar is a clear adult read (22) with no guess under 18. The latest blind full-body read of "
         "that figure (BV, PLAN.md 9.1) gave youngest guesses of 16-18 and no judge called it unmistakably adult; the "
         "pose and expression are fixed (BW). Taking this piece off leaves the face, build and proportions the judges "
         "read as they were, so the same result holds. No new blind read was run in this job. Picture: "
         "`full_off_third.png` (1/3 size).")
POSES = ("Poses: the rig composes the drawn layers into one body-size picture first and warps that picture with the "
         "16 px mesh and `weights.png`; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, "
         "CODE_REPORT 8). A still that is seam-free stays seam-free in every pose. The revealed pixels lie inside the "
         "piece's own footprint, so they carry the weights the piece had. No pose renders of this off state were made.")
FACE_POSES = ("Poses: the face canvas draws the stud-free expression plates and visemes in every state and puts the "
              "piece's sprite at its per-plate anchor only while it is worn, so the off state is the plate itself on "
              "every expression and viseme. The body picture's skin is composed with the other layers before the rig warps "
              "it; the layered motion test at 12 poses matched the one-picture rig exactly (max 0, CODE_REPORT 8).")


def cost(c, note):
    return '$%.4f (%s)' % (c, note)


ITEMS = {
    'ears/p_helix_L': dict(
        title='Helix stud, his left ear', item='p_helix_L (ears)', under=['skin_ear_under_helix_L'],
        how='One image-model edit of his left ear with all three pieces out (`under/ears_edit/try1_L.png`), registered, '
            'colour-matched on his ear skin, kept inside this piece\'s mask grown 2 px, carried onto his pixels by a '
            'gradient-domain pass; the model\'s dark lines take his nearest line colour (`tools/ears_build.py`).',
        cost=cost(0.0357 / 3, 'one third of the $0.0357 left-ear edit'),
        fid=('Pass', 'The rim outline runs through in his maroon line; the pierce point stays as a small dark dot like '
                     'his other ear holes; the inner-ridge dashes are his own pixels. Checked at 4x-8x '
                     '(`zone_2x.png`, `compare_4x.png`, `look_6x.png`).'),
        seam_ok=True),
    'ears/p_midhoop_L': dict(
        title='Mid hoop, his left ear', item='p_midhoop_L (ears)', under=['skin_ear_under_midhoop_L'],
        how='Same left-ear edit as the helix stud, kept inside this piece\'s mask (`tools/ears_build.py`).',
        cost=cost(0.0357 / 3, 'one third of the $0.0357 left-ear edit'),
        fid=('Pass', 'The rim highlight and the inner-ridge dashes continue through the gap; the refilled skin reads '
                     '165-200, the skin either side 170-185. No new marks at 8x.'),
        seam_ok=True),
    'ears/p_lobe_L': dict(
        title='Lobe hoop, his left ear', item='p_lobe_L (ears)', under=['skin_ear_under_lobe_L'],
        how='Same left-ear edit, kept inside this piece\'s mask. 6 hoop pixels the split had put on the hair strand '
            'moved to the hoop layer (dressed picture unchanged).',
        cost=cost(0.0357 / 3, 'one third of the $0.0357 left-ear edit'),
        fid=('Pass', 'The lobe outline closes under where the hoop hung; the faint marks beside the hair strand below '
                     'it are his own pixels from `body.jpg` (the same values in the dressed picture).'),
        seam_ok=True),
    'ears/p_rim_R': dict(
        title='Rim hoop, his right ear', item='p_rim_R (ears)', under=['skin_ear_under_rim_R'],
        how='One image-model edit of his right ear with both pieces out (`under/ears_edit/try1_R.png`), kept inside '
            'this piece\'s mask grown 2 px (`tools/ears_build.py`).',
        cost=cost(0.0357 / 2, 'half of the $0.0357 right-ear edit'),
        fid=('Pass', 'Rim outline and its light inner band run through; a small dot marks the pierce point.'),
        seam_ok=True),
    'ears/p_lobe_R': dict(
        title='Lobe hoop, his right ear', item='p_lobe_R (ears)', under=['skin_ear_under_lobe_R'],
        how='Same right-ear edit, kept inside this piece\'s mask.',
        cost=cost(0.0357 / 2, 'half of the $0.0357 right-ear edit'),
        fid=('Pass', 'The lobe outline closes with a small dot at the pierce point; freckles on the lobe kept.'),
        seam_ok=True),
    'face/p_septum': dict(
        title='Septum ring', item='p_septum (face sprite and body sprite)', under=[],
        files=['under/face/plates/*.png (13 plates)', 'under/face/mouths/ (6 visemes)', 'under/face/sprites/',
               'under/face/body/02_skin_head.png (md5 d6287ddf50487147217987d7fb1c46b6)',
               'under/face/body/face/p_septum.png (md5 07d9239b7413de572512fe1d5bb9221d)'],
        how='Procedural refill of the nose base on every plate and viseme (`tools/face_septum.py`): skin fit with the '
            'lip band taken from his own pixels and kept out, his nose-underside pixels inside the ring opening kept, '
            'ring-rim flecks set to the local median; the sprite\'s soft pixels re-solved so the worn picture matches '
            'the original. The body skin (`skin_head`) takes the same refill in its box (`tools/body_septum.py`, 487 px).',
        cost=cost(0, 'no image edits'),
        fid=('Pass', 'The nose base continues the pink strip above the ring and ends in a soft point; lip, freckles and '
                     'the nose highlight untouched. Neutral plate with the sprite drawn equals the original: max 0. '
                     'Every plate and viseme checked side by side at 4x (`under/face/plates_septum_4x.png`).'),
        seam_ok=True, face=True,
        extra='Dressed body picture after the change: max 1 level, 20 px off by 1, 0 px off by 2 or more.'),
    'face/p_brow': dict(
        title='Brow barbell', item='p_brow (face sprite)', under=[],
        files=['under/face/plates/*.png', 'under/face/mouths/'],
        how='The stud-free refill from `plates_fix` (earlier job), carried into the new plate set unchanged.',
        cost=cost(0, 'no image edits'),
        fid=('Pass', 'The brow line runs through unbroken; no bar marks; checked on every plate and viseme '
                     '(`under/face/plates_brow_4x.png`).'),
        seam_ok=True, face=True),
    'face/p_vamp_R': dict(
        title='Vampire bite, his right', item='p_vamp_R (face sprite)', under=[],
        files=['under/face/plates/*.png', 'under/face/mouths/'],
        how='The stud-free refill from `plates_fix` (earlier job), carried into the new plate set unchanged.',
        cost=cost(0, 'no image edits'),
        fid=('Pass', 'Skin under the lower lip is clean on every plate and viseme (`under/face/plates_vamps_4x.png`).'),
        seam_ok=True, face=True),
    'face/p_vamp_L': dict(
        title='Vampire bite, his left', item='p_vamp_L (face sprite)', under=[],
        files=['under/face/plates/*.png', 'under/face/mouths/'],
        how='The stud-free refill from `plates_fix` (earlier job), carried into the new plate set unchanged.',
        cost=cost(0, 'no image edits'),
        fid=('Pass', 'Skin under the lower lip is clean on every plate and viseme (`under/face/plates_vamps_4x.png`).'),
        seam_ok=True, face=True),
    'navel': dict(
        title='Skull navel barbell', item='p_navel_skull', under=['skin_navel_under'],
        how='Procedural (`tools/navel_build.py`): a membrane fill of his belly skin over the hole, minus a navel '
            'profile taken from his own crease (a soft vertical crease into a teardrop hollow), grain matched to his '
            'skin (sd 1.91), gradient-domain seam. 7 stray jeans pixels in the barbell\'s area moved to the barbell '
            'layer (dressed picture unchanged), so they go with it.',
        cost=cost(0, 'no image edits'),
        fid=('Pass', 'A soft pink vertical crease and a small hollow in his skin tones; the freckle to the upper right '
                     'kept; no outline added (his belly has none). Checked at 5x and 10x (`look_5x.png`, `off_10x.png`).'),
        seam_ok=True,
        extra='The 5 changed pixels outside the footprint are the moved jeans specks.'),
    'nails/R': dict(
        title='Black polish, his right hand', item='nails_R', under=['skin_tips_R'],
        how='Procedural (`tools/nails_build.py`): the polish shapes redrawn as bare nails, 1 px edge in his maroon '
            'line colour, pale pink plate (thumb 45 % white, free edges 65 %), a small highlight on the thumb nail; '
            'the polish layer\'s soft edge and shadow pixels kept as they are.',
        cost=cost(0, 'no image edits'),
        fid=('Fail', 'The nail outline is a 1 px hard-edged (aliased) maroon line that steps along the curve, and the '
                     'thumb nail\'s top edge has a notch from the polish mask; his line art is anti-aliased and 2-3 px. '
                     'The fingertip free edges read as his. Fix: draw the outline from a smoothed nail shape with '
                     'anti-aliased coverage (no image spend).'),
        seam_ok=True,
        extra='The fringe pixels are the polish layer\'s own light soft edge, kept as drawn; his fingers carry the same '
              'light rim.'),
    'nails/L': dict(
        title='Black polish, his left hand', item='nails_L', under=['skin_tips_L'],
        how='Procedural, as the right hand (`tools/nails_build.py --side L`).',
        cost=cost(0, 'no image edits'),
        fid=('Fail', 'As the right hand: 1 px aliased outline, and a notch on the thumb nail\'s free edge. Same fix.'),
        seam_ok=True,
        extra='The fringe pixels are the polish layer\'s own light soft edge, kept as drawn.'),
    'neck_under': dict(
        title='Choker', item='choker (choker_plain)', under=['skin_neck_under'],
        how='One image-model edit (`under/neck_under/try1.png`), kept inside the choker mask plus the band of the '
            'choker\'s cast shadow on his neck; the old shadow edge line replaced by the local median; 79 choker '
            'pixels the split had put on `hair_front` moved to the choker layer (`tools/neck_build.py`).',
        cost=cost(0.0357, 'one image edit'),
        fid=('Pass', 'The chin shadow continues down the neck as one cel shadow, the lit base below it; the neck '
                     'outlines run through; the mole at the lower left kept. Checked at 3x-10x (`compare_3x.png`, '
                     '`vnotch_8x.png`).'),
        seam_ok=True,
        extra='The 606 changed pixels below the band are the choker\'s cast shadow on his neck, which goes with it '
              '(PLAN 3 row 5).'),
    'hands_R': dict(
        title='Fingerless glove, his right hand', item='gloves_R', under=['skin_hands_under_R'],
        files=['under/hands_R/t2/skin_hands_under_R.png'],
        how='One image-model edit per try (2 tries, second kept: `under/hands_R/try2.png`), registered, kept inside '
            'the glove mask grown 4 px, colour-matched on his own finger skin, edges re-unmixed (`tools/hands_build.py`).',
        cost=cost(0.0714, 'two image edits'),
        fid=('Pass', 'A bare palm-forward hand: pinker palm with cel shading, thenar pad and palm crease, wrist tendon '
                     'lines, five digits joining the fingers he already shows, maroon outline at his weight.'),
        seam_ok=True,
        extra='The enclosed background pocket is the space between two fingers, now closed by the web of the hand.'),
    'hands_L': dict(
        title='Fingerless glove, his left hand', item='gloves_L', under=['skin_hands_under_L'],
        files=['under/hands_L/t2/skin_hands_under_L.png'],
        how='As the right hand (2 tries, second kept: `under/hands_L/try2.png`).',
        cost=cost(0.0714, 'two image edits'),
        fid=('Pass', 'As the right hand, mirrored; digits and outline match his left fingers.'),
        seam_ok=True,
        extra='The enclosed background pocket is the space between two fingers, now closed by the web of the hand.'),
}
FEET = {
    'feet_R': dict(side='R', title='Combat boot and black sock, his right foot', calls_socks=6, calls_feet=1),
    'feet_L': dict(side='L', title='Combat boot and black sock, his left foot', calls_socks=5, calls_feet=1),
}


def seam_text(folder, s, p, extra=None, face=False):
    lines = ['Static, piece off, whole picture (`seam.json`, `under/final/pockets.json`):',
             '- pixels more than 3 px outside the piece that changed by more than 1 level: %d' % s.get('outside_changed', 0)]
    if p is not None:
        lines.append('- enclosed background pockets that were not background dressed: %d (%d px, largest %d px)'
                     % (p['pockets'], p['pocket_px'], p['largest_pocket_px']))
        lines.append('- halo pixels 1.5-6 px outside every drawn layer: %d' % p['fringe_px'])
    else:
        lines.append('- background holes: %d' % s.get('gaps', 0))
    if 'colour_step' in s:
        lines.append('- colour step across the underlayer edge (in minus out, RGB): %s' % s['colour_step']
                     + ('' if folder in ('navel', 'neck_under') else '; this edge runs along his outlines in most '
                        'places, so the step there is his line against skin or background'))
    if extra:
        lines.append('- ' + extra)
    lines.append('')
    lines.append(FACE_POSES if face else POSES)
    return '\n'.join(lines)


def write(folder, title, item, unders, files, how, cst, fid, seam_ok, seam_body, verdict_next):
    md = ['# %s: off' % title, '',
          'Item: %s. Underlayer: %s.' % (item, ', '.join('`%s`' % u for u in unders) if unders else 'the stud-free face plates'),
          '', 'How: ' + how, '', 'Cost: ' + cst, '',
          'Files: ' + '; '.join(files), '',
          '## (a) Fidelity: ' + fid[0], '', fid[1], '',
          '## (b) Adult read: Fail', '', ADULT, '',
          '## (c) Seams: ' + ('Pass' if seam_ok else 'Fail'), '', seam_body, '',
          '## Result: not passed', '',
          'Fails (b)' + (' and (a)' if fid[0] == 'Fail' else '') + (' and (c)' if not seam_ok else '') +
          '. The piece stays on him (not removable yet); the underlayer status in `layers.json` stays as it was. '
          + verdict_next, '']
    open(os.path.join(U, folder, 'GATE.md'), 'w').write('\n'.join(md))


NEXT = ('Next: a full-body adult read of his figure that passes; then a fresh blind read of this item-off figure, '
        'and the status flip.')
for folder, it in ITEMS.items():
    s = json.load(open(os.path.join(U, folder, 'seam.json')))
    files = list(it.get('files', []))
    for u in it['under']:
        v = mj['under'][u]
        if not it.get('files'):
            files.append('under/%s (md5 %s, z %d)' % (v['file'], v['md5'], v['z']))
        else:
            files = [f if not f.endswith(os.path.basename(v['file'])) else 'under/%s (md5 %s, z %d)' % (v['file'], v['md5'], v['z']) for f in files]
    files += ['GATE renders: `full_off_third.png`, `zone_2x.png` (dressed | off), `seam.json`']
    nxt = NEXT
    if it['fid'][0] == 'Fail':
        nxt = 'Next: the fix named in (a); ' + NEXT[len('Next: '):]
    write(folder, it['title'], it['item'], it['under'], files, it['how'], it['cost'], it['fid'], it['seam_ok'],
          seam_text(folder, s, pk.get(folder), it.get('extra'), it.get('face', False)), nxt)

for folder, f in FEET.items():
    sd = f['side']
    sb = json.load(open(os.path.join(U, folder, 'boot_off', 'seam.json')))
    ss = json.load(open(os.path.join(U, folder, 'sock_off', 'seam.json')))
    dh = json.load(open(os.path.join(U, folder, 'dehalo.json')))
    files = ['under/%s (md5 %s, z %d)' % (mj['under'][u]['file'], mj['under'][u]['md5'], mj['under'][u]['z'])
             for u in ('jeans_ankles_' + sd, 'socks_' + sd, 'skin_feet_' + sd)]
    files += ['under/%s/reunmixed/boots_%s.png (the boot layer with its edge re-unmixed)' % (folder, sd),
              'under/%s/skin_feet_%s_v1.png (bare foot before the fringe clean-up)' % (folder, sd),
              'GATE renders: `boot_off/` and `sock_off/` (`full_off_third.png`, `zone_2x.png`, `seam.json`)']
    c_s, c_f = f['calls_socks'] * 0.0357, f['calls_feet'] * 0.0357
    how = ('Two image-model edits in the boot mask, in order (`tools/feet_stage1.py`, `tools/feet_stage2.py`): '
           'boots off to skin-tight jeans down to the ankle and black crew socks (%d tries, last kept), then socks off '
           'to bare feet on that picture (1 try); registered, cut to the mask, colour-matched (jeans on his jeans above '
           'the collar, skin on his skin seen through the rips), edges unmixed. This job then cleared a grey band 1-3 '
           'px wide the bare-feet edit left outside the foot outline (%d px, `tools/feet_dehalo.py`). Without the '
           'platforms his feet end about 80-100 px higher; no floor is drawn, so nothing else moves.'
           % (f['calls_socks'], dh['cleared_px']))
    seam_b = seam_text(folder + '/boot_off', sb, pk.get(folder + '/boot_off'),
                       'pockets are 1 px wide strips inside the light rim along the jeans and sock edges')
    seam_s = seam_text(folder + '/sock_off', ss, pk.get(folder + '/sock_off'),
                       'pockets are 1 px wide strips inside the light rim along the ankle edges; app note: with the boot '
                       'and the sock both off, `drawState` still draws `socks_%s`, because the boot\'s reveal `socks_%s` '
                       'lists it as a part' % (sd, sd))
    md = ['# %s: off' % f['title'], '',
          'Items: boots_combat (`boots_%s`) reveals `socks_%s` + `jeans_ankles_%s`; socks_black (`socks_%s`) reveals '
          '`skin_feet_%s`.' % (sd, sd, sd, sd, sd), '',
          'How: ' + how, '',
          'Cost: boot off $%.4f (%d image edits); sock off $%.4f (1 image edit); together $%.4f.'
          % (c_s, f['calls_socks'], c_f, c_s + c_f), '',
          'Files: ' + '; '.join(files), '',
          '## (a) Fidelity: Pass (boot off), Pass (sock off)', '',
          'Boot off: skin-tight black jeans to a soft hem at the ankle with a fold, black crew sock, both with his '
          'light outer rim. Sock off: a bare foot in his cel style, five toes with pale nails, maroon outline at his '
          'weight, the ankle shadow continuing his leg shading, slight outward splay as drawn. '
          'Checked at 2x-6x (`zone_2x.png` in each folder).', '',
          '## (b) Adult read: Fail', '', ADULT.replace('`full_off_third.png`', '`boot_off/full_off_third.png` and `sock_off/full_off_third.png`'), '',
          '## (c) Seams: Pass (boot off), Pass (sock off)', '',
          '### Boot off', '', seam_b, '', '### Sock off', '', seam_s, '',
          '## Result: not passed', '',
          'Fails (b). Both pieces stay on him (not removable yet); the underlayer statuses in `layers.json` stay as '
          'they were. Next: a full-body adult read of his figure that passes; then a fresh blind read of each off '
          'state, the `drawState` fix above, and the status flips.', '']
    open(os.path.join(U, folder, 'GATE.md'), 'w').write('\n'.join(md))
print('written')
