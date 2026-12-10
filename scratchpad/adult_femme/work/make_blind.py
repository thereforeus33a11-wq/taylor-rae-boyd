import os, hashlib, json, zlib, struct, numpy as np
from PIL import Image, ImageDraw
AF = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_femme'
SCR = os.path.dirname(AF)
def chk(p):
    rp = os.path.realpath(p)
    assert rp.startswith(os.path.realpath(AF) + '/'), rp
    return rp
SRC = {'CTRL': {'front': SCR + '/chest_swell/final/clothed_front.png', 'hisleft': SCR + '/chest_swell/final/clothed_hisleft.png'}}
for k in 'EFG':
    SRC[k] = {v: AF + '/options/%s/%s.png' % (k, v) for v in ('front', 'hisleft')}
# union of figure extents above y900 across all four items, + margin; y window ends at 900 (exclusive)
WIN = {'front': (471, 20, 1199, 900), 'hisleft': (556, 20, 1115, 900)}
GREY = (178, 175, 175); PAD = 40
CODES = {'fj1': {'B4': 'CTRL', 'K2': 'E', 'T7': 'F', 'Q1': 'G'},
         'fj2': {'W8': 'CTRL', 'D3': 'E', 'M6': 'F', 'H5': 'G'},
         'fj3': {'N9': 'CTRL', 'R1': 'E', 'X4': 'F', 'J7': 'G'},
         'lj': {'REF': 'CTRL', 'U2': 'E', 'Y8': 'F', 'C6': 'G'}}
def build(item):
    crops = []
    for v in ('front', 'hisleft'):
        a = np.asarray(Image.open(SRC[item][v]).convert('RGB'))
        assert a.shape == (2496, 1664, 3)
        x0, y0, x1, y1 = WIN[v]
        assert y1 <= 900
        crops.append(a[y0:y1, x0:x1])
    h = max(c.shape[0] for c in crops)
    Wt = PAD * 3 + sum(c.shape[1] for c in crops)
    can = np.empty((h + 2 * PAD, Wt, 3), np.uint8); can[:] = GREY
    x = PAD
    for c in crops:
        can[PAD:PAD + c.shape[0], x:x + c.shape[1]] = c; x += c.shape[1] + PAD
    return can
def save_clean(arr, p):
    Image.fromarray(np.ascontiguousarray(arr), 'RGB').save(chk(p), format='PNG', optimize=False)
def chunks(p):
    b = open(p, 'rb').read(); i = 8; out = []
    while i < len(b):
        n, t = struct.unpack('>I4s', b[i:i + 8]); out.append(t.decode()); i += 12 + n
    return out
full = {k: build(k) for k in SRC}
half = {k: np.asarray(Image.fromarray(v).resize((v.shape[1] // 2, v.shape[0] // 2), Image.LANCZOS)) for k, v in full.items()}
ph = lambda a: hashlib.sha256(a.tobytes() + str(a.shape).encode()).hexdigest()
ref = {k: (ph(full[k]), ph(half[k])) for k in full}
res = {'items': {k: {'full_px_sha256': ref[k][0][:16], 'half_px_sha256': ref[k][1][:16], 'full_size': list(full[k].shape[1::-1]), 'half_size': list(half[k].shape[1::-1])} for k in ref}, 'files': [], 'mismatch': []}
for j, m in CODES.items():
    d = AF + '/blind/' + j; os.makedirs(chk(d + '/x')[:-2], exist_ok=True)
    for code, item in m.items():
        for suf, arr in (('', full[item]), ('_half', half[item])):
            p = '%s/%s%s.png' % (d, code, suf); save_clean(arr, p)
            back = np.asarray(Image.open(p).convert('RGB')); h = ph(back)
            want = ref[item][0 if suf == '' else 1]
            if h != want: res['mismatch'].append(p)
            c = chunks(p)
            assert set(c) <= {'IHDR', 'IDAT', 'IEND'}, (p, c)
            res['files'].append(p)
# cross-judge check: group by item, compare pixel hashes of all copies
cross = {}
for j, m in CODES.items():
    for code, item in m.items():
        for suf in ('', '_half'):
            a = np.asarray(Image.open('%s/blind/%s/%s%s.png' % (AF, j, code, suf)).convert('RGB'))
            cross.setdefault(item + suf, set()).add(ph(a))
res['cross_judge_unique_hashes'] = {k: len(v) for k, v in cross.items()}
res['items_distinct'] = len({r[0] for r in ref.values()}) == 4
# QA sheet (unblinded) - half-size items in 2x2 with labels + code map
H2 = max(v.shape[0] for v in half.values()); W2 = max(v.shape[1] for v in half.values())
qa = Image.new('RGB', (W2 * 2 + 30, (H2 + 30) * 2 + 120), (255, 255, 255)); dr = ImageDraw.Draw(qa)
for i, k in enumerate(['CTRL', 'E', 'F', 'G']):
    x = (i % 2) * (W2 + 30); y = (i // 2) * (H2 + 30)
    qa.paste(Image.fromarray(half[k]), (x, y + 24))
    codes = ', '.join('%s:%s' % (j, c) for j, m in CODES.items() for c, it in m.items() if it == k)
    dr.text((x + 4, y + 6), '%s   [%s]   px %s' % (k, codes, ref[k][0][:12]), fill=(0, 0, 0))
dr.text((6, (H2 + 30) * 2 + 10), 'UNBLINDED QA - do not show to judges. Windows front %s hisleft %s (x0,y0,x1,y1)' % (WIN['front'], WIN['hisleft']), fill=(160, 0, 0))
qa.save(chk(AF + '/work/_qa.jpg'), quality=90)
print(json.dumps(res, indent=1))
