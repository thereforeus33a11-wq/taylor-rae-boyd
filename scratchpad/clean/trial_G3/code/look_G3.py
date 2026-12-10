"""8x (and 4x) inspection sheets of the face in G3 options vs the original (Lanczos 2x) and G2, nearest-neighbour.
  python3 look_G3.py G3a G3b [G3E]   -> trial_G3/look/z8_<part>.png (rows: orig, G2, options), all from c1_face_2x."""
import sys, cv2, numpy as np
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
G3 = S + '/clean/trial_G3'; LK = G3 + '/look'
OX, OY = 860, 240                     # c1 box origin (1x)
PARTS = {   # name: (x0, y0, x1, y1) in final 1x coordinates, zoom
    'eyeR_lowerlid': ((876, 336, 932, 366), 8), 'eyeL_lowerlid': ((970, 334, 1040, 362), 8),
    'lashesR': ((874, 320, 932, 352), 8), 'lashesL': ((1008, 308, 1062, 340), 8),
    'browR': ((876, 296, 934, 326), 8), 'browL': ((962, 280, 1030, 316), 8),
    'brow_stud': ((1022, 270, 1046, 294), 12), 'nose_stud': ((914, 382, 946, 412), 12),
    'freckR': ((874, 366, 932, 402), 8), 'freckL': ((974, 354, 1022, 390), 8),
    'mouth': ((906, 424, 1006, 456), 8), 'fangR': ((912, 430, 940, 458), 12), 'fangL': ((982, 428, 1008, 456), 12),
    'mouth_corner': ((985, 420, 1015, 446), 12), 'bangs': ((900, 240, 1000, 300), 6), 'hair_side': ((860, 300, 890, 400), 6),
    'ear_hoop': ((1040, 388, 1080, 448), 8),
}
srcs = [('orig', LK + '/orig_c1_lz2x.png'), ('G2', S + '/clean/trial_G/G2/c1_face_2x.png')] + \
       [(o, f'{G3}/{o}/c1_face_2x.png') for o in sys.argv[1:]]
ims = [(n, cv2.imread(p)) for n, p in srcs]
for name, ((x0, y0, x1, y1), z) in PARTS.items():
    rows = []
    for n, im in ims:
        c = im[(y0 - OY) * 2:(y1 - OY) * 2, (x0 - OX) * 2:(x1 - OX) * 2]
        c = cv2.resize(c, None, fx=z / 2, fy=z / 2, interpolation=cv2.INTER_NEAREST)
        c = cv2.copyMakeBorder(c, 20, 3, 3, 3, cv2.BORDER_CONSTANT, value=(40, 40, 40))
        cv2.putText(c, f'{n}  {name} {z}x', (5, 15), 0, 0.5, (0, 255, 255), 1); rows.append(c)
    sheet = np.hstack(rows) if rows[0].shape[1] * len(rows) <= 1900 else np.vstack(rows)
    cv2.imwrite(f'{LK}/z{z}_{name}.png', sheet)
# whole face at 2x side by side
rows = []
for n, im in ims:
    c = im.copy(); c = cv2.copyMakeBorder(c, 20, 3, 3, 3, cv2.BORDER_CONSTANT, value=(40, 40, 40))
    cv2.putText(c, n, (5, 15), 0, 0.5, (0, 255, 255), 1); rows.append(c)
cv2.imwrite(f'{LK}/z2_face.png', np.hstack(rows))
