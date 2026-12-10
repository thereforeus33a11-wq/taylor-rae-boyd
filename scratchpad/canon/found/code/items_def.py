"""Item definitions for A1 (anchor table) and A6 (per-item checker).

Windows are front-frame boxes (x0, y0, x1, y1) on final_E2_MB / T5 (1936x2903), from the clean-master AUDIT
§1 boxes, tightened by looking at the art. `seed` is a point that must lie in (or within 3 px of) the item.
`side` is HIS side ('R' = image-left, 'L' = image-right, 'C' = centre).
Detector kinds:
  metal  - neutral grey/silver: chroma < cmax, lmin < L* < lmax, inside the figure (outline ring removed)
  ink    - tattoo fill: chroma < cmax, lmin < L* < lmax, on skin
  dark   - black blob (cuff band, choker strap): L* < lmax
"""

ITEMS = [
    # ---- head metal (pasted rigid from the owner's art; never redrawn) ----
    dict(id='brow_stud', bg='skin', fill=True, group='head_metal', side='L', kind='metal', win=(1022, 272, 1048, 297), seed=(1034, 284),
         lmin=34, lmax=97, cmax=14, desc='round stud above his left brow'),
    dict(id='nose_hoop', mode='union', bg='skin', group='head_metal', side='R', kind='metal', win=(918, 382, 944, 412), seed=(931, 397),
         lmin=30, lmax=95, cmax=16, desc='hoop hugging his RIGHT nostril wing (image-left); AUDIT §1 settles the side'),
    dict(id='ear_hoop_R', mode='union', group='head_metal', side='R', kind='metal', win=(838, 404, 872, 468), seed=(849, 430),
         lmin=30, lmax=95, cmax=14, desc='lobe hoop, his right ear, edge-on, mostly behind the red lock'),
    dict(id='ear_ball_L', group='head_metal', side='L', kind='metal', win=(1046, 385, 1066, 404), seed=(1056, 394),
         lmin=30, lmax=97, cmax=14, desc='ball where the left lobe hoop goes through'),
    dict(id='ear_hoop_L', mode='union', group='head_metal', side='L', kind='metal', win=(1046, 401, 1074, 450), seed=(1058, 424),
         lmin=30, lmax=100, cmax=14, desc='lobe hoop, his left ear, edge-on'),
    # ---- choker (T5 sprite) ----
    dict(id='choker_spike_out_R', group='choker', side='R', kind='metal', win=(864, 492, 902, 530), seed=(888, 506),
         lmin=30, lmax=90, cmax=14, desc='outer spike, his right'),
    dict(id='choker_spike_in_R', group='choker', side='R', kind='metal', win=(900, 498, 928, 520), seed=(914, 509),
         lmin=30, lmax=90, cmax=14, desc='inner spike, his right'),
    dict(id='choker_stud', group='choker', side='C', kind='metal', win=(942, 500, 966, 524), seed=(953, 511),
         lmin=30, lmax=100, cmax=14, desc='centre dome stud'),
    dict(id='choker_spike_in_L', group='choker', side='L', kind='metal', win=(986, 498, 1016, 520), seed=(999, 509),
         lmin=30, lmax=95, cmax=14, desc='inner spike, his left'),
    dict(id='choker_spike_out_L', group='choker', side='L', kind='metal', win=(1016, 492, 1054, 530), seed=(1030, 508),
         lmin=30, lmax=92, cmax=14, desc='outer spike, his left'),
    # ---- navel ----
    dict(id='navel_ball_top', bg='skin', fill=True, group='navel', side='C', kind='metal', win=(936, 1066, 956, 1086), seed=(945, 1075),
         lmin=30, lmax=97, cmax=16, desc='top ball of the navel bar'),
    dict(id='navel_bead', bg='skin', fill=True, group='navel', side='C', kind='metal', win=(937, 1089, 955, 1108), seed=(945, 1098),
         lmin=30, lmax=97, cmax=16, desc='bead at the top of the ring'),
    dict(id='navel_ring', bg='skin', group='navel', side='C', kind='metal', win=(916, 1104, 976, 1146), seed=(928, 1126),
         lmin=30, lmax=95, cmax=16, desc='ring (torus), about 54x41 outer'),
    # ---- cuffs: his right (image-left) 2 side spikes + 3 studs; his left (image-right) 2 side spikes + 2 domes ----
    dict(id='cuff_R_spike_out', group='cuff_R', side='R', kind='metal', win=(300, 1150, 334, 1182), seed=(318, 1165),
         lmin=34, lmax=95, cmax=14, desc='side spike, outer end'),
    dict(id='cuff_R_cone_1', group='cuff_R', side='R', kind='metal', win=(334, 1160, 366, 1196), seed=(350, 1182),
         lmin=34, lmax=97, cmax=14, desc='cone stud next to the outer spike'),
    dict(id='cuff_R_dome', group='cuff_R', side='R', kind='metal', win=(366, 1194, 396, 1224), seed=(380, 1209),
         lmin=34, lmax=97, cmax=14, desc='dome stud, middle'),
    dict(id='cuff_R_cone_2', group='cuff_R', side='R', kind='metal', win=(400, 1222, 428, 1252), seed=(414, 1237),
         lmin=34, lmax=97, cmax=14, desc='cone stud, inner'),
    dict(id='cuff_R_spike_in', group='cuff_R', side='R', kind='metal', win=(430, 1236, 470, 1270), seed=(450, 1255),
         lmin=34, lmax=95, cmax=14, desc='side spike, inner end'),
    dict(id='cuff_L_spike_a', group='cuff_L', side='L', kind='metal', win=(1544, 1160, 1574, 1196), seed=(1556, 1180),
         lmin=34, lmax=97, cmax=14, desc='side spike, upper outer'),
    dict(id='cuff_L_dome_1', group='cuff_L', side='L', kind='metal', win=(1525, 1186, 1547, 1209), seed=(1535, 1198),
         lmin=34, lmax=99, cmax=14, desc='dome, upper'),
    dict(id='cuff_L_dome_2', group='cuff_L', side='L', kind='metal', win=(1482, 1218, 1505, 1242), seed=(1493, 1230),
         lmin=34, lmax=99, cmax=14, desc='dome, lower'),
    dict(id='cuff_L_spike_b', group='cuff_L', side='L', kind='metal', win=(1446, 1232, 1474, 1268), seed=(1460, 1250),
         lmin=34, lmax=97, cmax=14, desc='side spike, lower inner'),
    # ---- tattoos visible in the clothed art ----
    dict(id='swoosh_R', bg='skin', group='tattoo', side='R', kind='ink', win=(752, 1132, 806, 1172), seed=(772, 1150),
         lmin=30, lmax=72, cmax=13, desc='crescent swoosh, his right hip (visible part above the belt)'),
    dict(id='swoosh_L', bg='skin', group='tattoo', side='L', kind='ink', win=(1088, 1130, 1142, 1172), seed=(1112, 1152),
         lmin=30, lmax=72, cmax=13, desc='crescent swoosh, his left hip (visible part above the belt)'),
]

# Items that exist only on nude or undressed states, or only in written specs (no pixels yet). Positions are
# design anchors (E), drawn by code (A2/A3) and checked once they are stamped.
SPEC_ITEMS = [
    dict(id='rose', group='tattoo', side='L', desc='rose with a leafy vine, his left pec up to the shoulder'),
    dict(id='heart', group='tattoo', side='C', desc='heart outline above the pubic hair'),
    dict(id='tally', group='tattoo', side='L', desc='正 tally, upper outer-front of his left thigh, 12 inked marks + marker marks'),
    dict(id='tongue_barbell', group='mouth_metal', side='C', desc='tongue barbell (mouth open only)'),
    dict(id='nipple_barbell_R', group='nude_metal', side='R', desc='horizontal barbell, his right nipple (nude only)'),
    dict(id='nipple_barbell_L', group='nude_metal', side='L', desc='horizontal barbell, his left nipple (nude only)'),
]
