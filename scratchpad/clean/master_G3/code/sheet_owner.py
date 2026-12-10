"""Owner sheets for the clean master: before (the current final) next to after (the clean master).
  python3 sheet_owner.py <master dir> <sheet dir> [--name E2_MB] [--src final]
  full_1x.jpg      the whole figure at 1x, before | after
  face_2x.png      the face at 2x: before (smooth 2x enlargement of the final) | after (the 2x master)
  details_4x.png   piercings and metal at 4x, each before | after"""
import os, sys, argparse, cv2, numpy as np
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
DET = [('eyes and brows', (870, 290, 1070, 372)), ('nose stud and freckles', (880, 360, 1010, 415)),
       ('mouth and fangs', (890, 405, 1015, 470)), ('ear hoops', (835, 385, 1085, 465)), ('choker', (860, 480, 1060, 545)),
       ('wrist cuff (his right)', (290, 1140, 470, 1270)), ('wrist cuff (his left)', (1440, 1155, 1580, 1270)),
       ('navel ring', (900, 1050, 995, 1160)), ('belt buckle', (895, 1170, 1000, 1270))]


def lab(img, t, h=26):
    img = cv2.copyMakeBorder(img, h, 4, 4, 4, cv2.BORDER_CONSTANT, value=(30, 30, 30))
    cv2.putText(img, t, (6, h - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (235, 235, 235), 1, cv2.LINE_AA); return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master_dir'); ap.add_argument('sheet_dir')
    ap.add_argument('--name', default='E2_MB'); ap.add_argument('--src', default=S + '/new_body/detail/mouth/final_E2_MB.png')
    a = ap.parse_args(); os.makedirs(a.sheet_dir, exist_ok=True)
    O1 = cv2.imread(a.src); H, W = O1.shape[:2]
    O2 = cv2.resize(O1, (2 * W, 2 * H), interpolation=cv2.INTER_LANCZOS4)
    M2 = cv2.imread(f'{a.master_dir}/final_{a.name}_2x.png'); M1 = cv2.imread(f'{a.master_dir}/final_{a.name}_1x.png')
    cv2.imwrite(f'{a.sheet_dir}/{a.name}_full_1x.jpg', np.hstack([lab(O1.copy(), 'before (1x)'), lab(M1.copy(), 'after (1x)')]), [cv2.IMWRITE_JPEG_QUALITY, 93])
    x0, y0, x1, y1 = 830, 220, 1110, 560
    cv2.imwrite(f'{a.sheet_dir}/{a.name}_face_2x.png', np.hstack([lab(O2[2 * y0:2 * y1, 2 * x0:2 * x1].copy(), 'before (2x)'),
                                                                   lab(M2[2 * y0:2 * y1, 2 * x0:2 * x1].copy(), 'after (2x)')]))
    rows = []
    for t, (x0, y0, x1, y1) in DET:
        b = cv2.resize(O1[y0:y1, x0:x1], None, fx=4, fy=4, interpolation=cv2.INTER_NEAREST)
        f = cv2.resize(M2[2 * y0:2 * y1, 2 * x0:2 * x1], None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        rows.append(np.hstack([lab(b, f'{t}: before'), lab(f, f'{t}: after')]))
    wmax = max(r.shape[1] for r in rows)
    rows = [cv2.copyMakeBorder(r, 0, 6, 0, wmax - r.shape[1], cv2.BORDER_CONSTANT, value=(30, 30, 30)) for r in rows]
    # two columns
    half = (len(rows) + 1) // 2
    c1 = np.vstack(rows[:half]); c2 = np.vstack(rows[half:])
    c2 = cv2.copyMakeBorder(c2, 0, c1.shape[0] - c2.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(30, 30, 30))
    cv2.imwrite(f'{a.sheet_dir}/{a.name}_details_4x.png', np.hstack([c1, np.full((c1.shape[0], 12, 3), 30, np.uint8), c2]))
    print('owner sheets in', a.sheet_dir)


if __name__ == '__main__':
    main()
