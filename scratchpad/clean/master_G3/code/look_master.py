"""Look sheets for the clean master: the original next to the master, the same 1x region, nearest neighbour.
  python3 look_master.py <master dir> <out dir> [--name E2_MB] [--src final] [--set all|face|variants]
Panels: 'original 1x' (the final itself), 'master 1x', 'original 2x' (Lanczos), 'master 2x'; zoom is the display
scale per 1x pixel (1x sheets at 1, 2x sheets at 2, then 4 and 8)."""
import sys, os, argparse, cv2, numpy as np
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
REG = {  # name: (x0, y0, x1, y1, zoom)
    # 1x and 2x overviews
    'z1_full': (0, 0, 1936, 2903, 0.5), 'z1_upper': (500, 0, 1450, 1300, 1), 'z1_lower': (560, 1250, 1300, 2903, 1),
    'z2_head': (760, 40, 1180, 560, 2), 'z2_torso': (560, 520, 1380, 1100, 1), 'z2_belt': (640, 1040, 1260, 1320, 2),
    'z2_armL': (130, 600, 640, 1470, 1), 'z2_armR': (1300, 600, 1800, 1480, 1), 'z2_boots': (700, 2380, 1250, 2880, 2),
    'z2_jeans': (620, 1300, 1260, 2000, 1),
    # 4x
    'z4_eyes': (870, 290, 1070, 375, 4), 'z4_mouth': (890, 380, 1020, 470, 4), 'z4_ear_hoops': (835, 385, 1085, 465, 4),
    'z4_choker': (860, 480, 1060, 545, 4), 'z4_cuffL': (290, 1140, 470, 1270, 4), 'z4_cuffR': (1440, 1155, 1580, 1270, 4),
    'z4_navel': (900, 1050, 995, 1160, 4), 'z4_buckle': (895, 1170, 1000, 1270, 4), 'z4_handL': (130, 1260, 360, 1460, 4),
    'z4_handR': (1560, 1250, 1800, 1460, 4), 'z4_fly': (880, 1250, 1010, 1440, 4), 'z4_toes': (760, 2740, 1210, 2860, 2),
    'z4_hair_side': (720, 120, 900, 380, 4), 'z4_shoulder_outline': (580, 520, 760, 700, 4), 'z4_tee_hem': (700, 1000, 1000, 1080, 4),
    # 8x
    'z8_eyeR': (880, 300, 975, 370, 8), 'z8_eyeL': (975, 300, 1065, 370, 8), 'z8_browstud': (1015, 268, 1052, 302, 8),
    'z8_nose': (912, 380, 945, 412, 8), 'z8_fangs': (920, 425, 990, 465, 8), 'z8_freckL': (995, 350, 1060, 395, 8),
    'z8_freckR': (870, 345, 935, 395, 8), 'z8_hoopR': (838, 405, 870, 465, 8), 'z8_hoopL': (1042, 390, 1075, 450, 8),
    'z8_cuffR_studs': (1480, 1185, 1550, 1245, 8), 'z8_cuffR_spikes': (1450, 1165, 1575, 1262, 6), 'z8_nails': (1690, 1340, 1790, 1420, 8),
    'z8_jeans_hem_outline': (1100, 2440, 1180, 2520, 8), 'z8_boot_toe': (1020, 2760, 1090, 2810, 8),
}


def panel(img, sc_in, x0, y0, x1, y1, z, lab):
    c = img[int(y0 * sc_in):int(y1 * sc_in), int(x0 * sc_in):int(x1 * sc_in)]
    f = z / sc_in
    c = cv2.resize(c, None, fx=f, fy=f, interpolation=cv2.INTER_NEAREST if f >= 1 else cv2.INTER_AREA)
    c = cv2.copyMakeBorder(c, 22, 4, 4, 4, cv2.BORDER_CONSTANT, value=(40, 40, 40))
    cv2.putText(c, lab, (6, 16), 0, 0.5, (0, 255, 255), 1)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('master_dir'); ap.add_argument('out_dir')
    ap.add_argument('--name', default='E2_MB'); ap.add_argument('--src', default=S + '/new_body/detail/mouth/final_E2_MB.png')
    ap.add_argument('--only', default='')
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    O1 = cv2.imread(a.src); H, W = O1.shape[:2]
    O2 = cv2.resize(O1, (2 * W, 2 * H), interpolation=cv2.INTER_LANCZOS4)
    M2 = cv2.imread(f'{a.master_dir}/final_{a.name}_2x.png'); M1 = cv2.imread(f'{a.master_dir}/final_{a.name}_1x.png')
    for k, (x0, y0, x1, y1, z) in REG.items():
        if a.only and not k.startswith(a.only): continue
        if z <= 1:
            ps = [panel(O1, 1, x0, y0, x1, y1, z, 'original 1x'), panel(M1, 1, x0, y0, x1, y1, z, 'master 1x')]
        else:
            ps = [panel(O2, 2, x0, y0, x1, y1, z, 'original (Lanczos 2x)'), panel(M2, 2, x0, y0, x1, y1, z, 'master 2x')]
            if z >= 4: ps = [panel(O1, 1, x0, y0, x1, y1, z, 'original 1x')] + ps
        hh = max(p.shape[0] for p in ps)
        ps = [cv2.copyMakeBorder(p, 0, hh - p.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(40, 40, 40)) for p in ps]
        sheet = np.hstack(ps)
        if sheet.shape[1] > 2600 and len(ps) == 3:
            sheet = np.vstack([np.hstack(ps[1:]), cv2.copyMakeBorder(ps[0], 0, 0, 0, ps[1].shape[1] + ps[2].shape[1] - ps[0].shape[1], cv2.BORDER_CONSTANT, value=(40, 40, 40))])
        cv2.imwrite(f'{a.out_dir}/{a.name}_{k}.png', sheet)
    print('sheets in', a.out_dir)


if __name__ == '__main__':
    main()
