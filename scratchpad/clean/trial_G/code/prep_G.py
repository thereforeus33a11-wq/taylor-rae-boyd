"""Trial G, local prep: the inputs sent to the pod.
Per crop, the same window as trial E (crop box + 24 px at 1x, clipped to the image):
  in2x_<key>.png   Lanczos 2x of the window (the model input; the pod upsamples it 2x more to its work scale)
  line4x_<key>.png the original's own line art at the work scale (4x of 1x), white lines on black, from the input
  ref_<key>.png    the original window at 1x (style adapter reference)
Line art = soft XDoG of the work-scale luminance (dark ridges and colour edges), plus a local-contrast black top-hat
so dark-on-dark seams (belt, boots, jeans) register. Nothing is drawn: it is a filter of the original's pixels."""
import json, sys, numpy as np, cv2
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
G = S + '/clean/trial_G'
BOX = json.load(open(S + '/clean/crops/crops.json'))['boxes_x0y0x1y1']
KEYS = ['c1_face', 'c2_ears_choker', 'c3_hand_cuff', 'c4_belt_navel_hem', 'c5_boot_jeanshem']
PAD = 24


def lum(a):
    return a.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)


def window(key, H1, W1):
    x0, y0, x1, y1 = BOX[key]
    return max(x0 - PAD, 0), max(y0 - PAD, 0), min(x1 + PAD, W1), min(y1 + PAD, H1)


def lineart(W4):
    L = 255 * np.sqrt(lum(W4) / 255)                   # gamma lift, so dark-on-dark lines (boots, belt) register
    s, k, tau, eps, phi = 1.4, 1.6, 0.985, 0.0, 0.14
    g1 = cv2.GaussianBlur(L, (0, 0), s); g2 = cv2.GaussianBlur(L, (0, 0), s * k)
    D = g1 - tau * g2                                   # XDoG: negative on the dark side of every edge / on dark lines
    x = np.clip(-(D - eps) * phi, 0, 1)
    x = np.tanh(x * 2.2)
    # dark-on-dark seams: black top-hat normalised by local range
    kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13))
    L = lum(W4)
    bth = cv2.morphologyEx(L, cv2.MORPH_CLOSE, kk) - L
    rng = cv2.dilate(L, kk) - cv2.erode(L, kk) + 12
    t = np.clip((bth / rng - 0.25) / 0.35, 0, 1) * np.clip((bth - 4) / 8, 0, 1)
    y = np.maximum(x, t * 0.9)
    y = cv2.GaussianBlur(y, (0, 0), 0.6)
    return np.round(np.clip(y, 0, 1) * 255).astype(np.uint8)


if __name__ == '__main__':
    fin = cv2.imread(S + '/new_body/detail/mouth/final_E2_MB.png')[:, :, ::-1]
    H1, W1 = fin.shape[:2]
    info = {}
    import os; os.makedirs(G + '/work/in', exist_ok=True)
    for k in KEYS:
        wx0, wy0, wx1, wy1 = window(k, H1, W1)
        win = fin[wy0:wy1, wx0:wx1]; h, w = win.shape[:2]
        O2 = cv2.resize(win, (2 * w, 2 * h), interpolation=cv2.INTER_LANCZOS4)
        W4 = cv2.resize(O2, (4 * w, 4 * h), interpolation=cv2.INTER_LANCZOS4)
        la = lineart(W4)
        cv2.imwrite(f'{G}/work/in/in2x_{k}.png', O2[:, :, ::-1])
        cv2.imwrite(f'{G}/work/in/line4x_{k}.png', la)
        cv2.imwrite(f'{G}/work/in/ref_{k}.png', win[:, :, ::-1])
        info[k] = dict(window_1x=[wx0, wy0, wx1, wy1], in2x=[2 * w, 2 * h], work4x=[4 * w, 4 * h])
        print(k, info[k])
    json.dump(info, open(G + '/work/in/windows.json', 'w'), indent=1)
