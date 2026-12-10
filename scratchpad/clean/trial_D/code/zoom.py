"""side-by-side zooms. Args: crop key, x0,y0,x1,y1 (final 1x), zoom (relative to 1x), out name, panels...
panels: orig | cugan | swin | C | D | stage:<name> (trial D stage) | D1x (D's 1x downscale).
Default panels: orig, C, D."""
import sys, json, numpy as np, cv2
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/clean'

def load(k, p):
    if p == 'orig': return cv2.imread(f'{S}/crops/{k}.png'), 1
    if p == 'D1x': return cv2.imread(f'{S}/trial_D/{k}_1x.png'), 1
    if p == 'cugan': return cv2.imread(f'{S}/trial_A/cugan/{k}_2x.png'), 2
    if p == 'swin': return cv2.imread(f'{S}/trial_A/w2xswin/{k}_2x.png'), 2
    if p == 'C': return cv2.imread(f'{S}/trial_C/{k}_2x.png'), 2
    if p == 'D': return cv2.imread(f'{S}/trial_D/{k}_2x.png'), 2
    if p == 'Dprev': return cv2.imread(f'{S}/trial_D/prev/{k}_2x.png'), 2
    if p.startswith('stage:'): return cv2.imread(f'{S}/trial_D/stages/{k}_{p[6:]}_2x.png'), 2
    raise ValueError(p)

def zoom(k, box, z, outn, panels=('orig', 'C', 'D')):
    x0, y0, x1, y1 = box
    bk = k.split('_E')[0] if '_E' in k else k
    B = json.load(open(S + '/crops/crops.json'))['boxes_x0y0x1y1'][bk]
    row = []
    for p in panels:
        im, s = load(k, p)
        c = im[(y0 - B[1]) * s:(y1 - B[1]) * s, (x0 - B[0]) * s:(x1 - B[0]) * s]
        c = cv2.resize(c, None, fx=z / s, fy=z / s, interpolation=cv2.INTER_NEAREST)
        cv2.putText(c, p.replace('stage:', ''), (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 0), 1, cv2.LINE_AA)
        row += [c, np.full((c.shape[0], 6, 3), (0, 200, 0), np.uint8)]
    cv2.imwrite(S + '/trial_D/look/' + outn, np.concatenate(row[:-1], 1))

if __name__ == '__main__':
    a = sys.argv
    zoom(a[1], tuple(map(int, a[2].split(','))), int(a[3]), a[4], a[5:] or ('orig', 'C', 'D'))
