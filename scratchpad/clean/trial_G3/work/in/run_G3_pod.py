"""Trial G3, pod side: trial G's faithful guided redraw (run_G_pod.py, unchanged apart from the options, the paths and
the one key 'head'), on the face/head region only, with the stronger face settings.
Run on the pod:  /root/art/clean_G/venv/bin/python run_G3_pod.py <option>
Reads  /root/art/clean_G/in_G3/{in2x,line4x,ref}_head.png, prompts.json, workflow_G3_api.json (template)
Writes /root/art/clean_G/out_G3/<option>/<key>_redraw2x.png (box-downscaled from the work scale), <key>_redraw4x.png,
       <option>_tiles.json (tile plan, seeds, seconds) and one filled workflow per option (<option>_workflow_example.json).
Work scale = 2x the input (4x the art): the input Lanczos 2x is Lanczos-upsampled once more, so the painting model sees
every 1x pixel as 4x4 (an SDXL latent cell is 8 px, so at 2x the lashes and freckles would be under one cell).
Tiles <= 1024 px with >= 256 px overlap, linear feather on shared sides only, weights normalised (seamless)."""
import copy, json, math, os, subprocess, sys, time, urllib.request
import numpy as np
from PIL import Image

G = '/root/art/clean_G'
PORT = 8191
OPTS = {  # denoise, control strengths (line art, tile), style adapter weight (G2's 0.6, on the original crop)
    'G3a': dict(denoise=0.50, line=1.0, tile=0.6, ipa=0.6),
    'G3b': dict(denoise=0.55, line=1.0, tile=0.6, ipa=0.6),
}
IN, OUT = f'{G}/in_G3', f'{G}/out_G3'
T, OV = 1024, 256


def api(path, body=None):
    req = urllib.request.Request(f'http://127.0.0.1:{PORT}{path}', data=json.dumps(body).encode() if body else None,
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def up():
    try:
        api('/system_stats'); return None
    except Exception:
        pass
    log = open(f'{G}/logs/comfy_G.log', 'a')
    p = subprocess.Popen([f'{G}/venv/bin/python', 'main.py', '--listen', '127.0.0.1', '--port', str(PORT),
                          '--disable-auto-launch'], cwd=f'{G}/ComfyUI', stdout=log, stderr=log)
    for _ in range(120):
        time.sleep(2)
        try:
            api('/system_stats'); return p
        except Exception:
            if p.poll() is not None:
                raise SystemExit('ComfyUI exited; see logs/comfy_G.log')
    raise SystemExit('ComfyUI did not come up')


def starts(D):
    if D <= T:
        return [0], D
    n = math.ceil((D - OV) / (T - OV))
    step = (D - T) / (n - 1)
    return [round(i * step) for i in range(n)], T


def ramp(n, lo_side, hi_side, ov):
    w = np.ones(n, np.float32)
    r = np.linspace(0, 1, ov + 2, dtype=np.float32)[1:-1]
    if lo_side: w[:ov] = r
    if hi_side: w[-ov:] = r[::-1]
    return w


def run(opt, keys):
    o = OPTS[opt]
    tmpl = json.load(open(f'{IN}/workflow_G3_api.json'))
    prompts = json.load(open(f'{IN}/prompts.json'))
    os.makedirs(f'{OUT}/{opt}', exist_ok=True); os.makedirs(f'{G}/logs', exist_ok=True)
    inp = f'{G}/ComfyUI/input'; os.makedirs(inp, exist_ok=True)
    plan = {}
    for key in keys:
        t0 = time.time()
        I2 = Image.open(f'{IN}/in2x_{key}.png').convert('RGB')
        W4 = I2.resize((I2.width * 2, I2.height * 2), Image.LANCZOS)
        LA = Image.open(f'{IN}/line4x_{key}.png').convert('RGB')
        assert LA.size == W4.size, (LA.size, W4.size)
        Image.open(f'{IN}/ref_{key}.png').convert('RGB').save(f'{inp}/G3_ref_{key}.png')
        W0, H0 = W4.size
        W, H = -(-W0 // 8) * 8, -(-H0 // 8) * 8          # reflect-pad to a multiple of 8 (latent grid); cropped after
        pad = lambda im: Image.fromarray(np.pad(np.asarray(im), ((0, H - H0), (0, W - W0), (0, 0)), mode='reflect'))
        W4, LA = pad(W4), pad(LA)
        xs, tw = starts(W); ys, th = starts(H)
        tw8, th8 = (tw // 8) * 8, (th // 8) * 8
        acc = np.zeros((H, W, 3), np.float64); wsum = np.zeros((H, W), np.float64)
        tiles = []
        for iy, y in enumerate(ys):
            for ix, x in enumerate(xs):
                box = (x, y, x + tw8, y + th8)
                if box[2] > W: box = (W - tw8, box[1], W, box[3])
                if box[3] > H: box = (box[0], H - th8, box[2], H)
                tag = f'G3_{opt}_{key}_{iy}_{ix}'
                W4.crop(box).save(f'{inp}/{tag}_in.png'); LA.crop(box).save(f'{inp}/{tag}_line.png')
                wf = copy.deepcopy(tmpl)
                seed = 1210 + 100 * iy + ix
                wf['img_in']['inputs']['image'] = f'{tag}_in.png'
                wf['img_line']['inputs']['image'] = f'{tag}_line.png'
                wf['img_tile']['inputs']['image'] = f'{tag}_in.png'
                wf['img_ref']['inputs']['image'] = f'G3_ref_{key}.png'
                wf['pos']['inputs']['text'] = prompts['common_pos'] + ', ' + prompts['c1_face']
                wf['neg']['inputs']['text'] = prompts['neg']
                wf['cn_line_apply']['inputs']['strength'] = o['line']
                wf['cn_tile_apply']['inputs']['strength'] = o['tile']
                wf['ipa']['inputs']['weight'] = o['ipa']
                wf['ks']['inputs']['seed'] = seed
                wf['ks']['inputs']['denoise'] = o['denoise']
                wf['save']['inputs']['filename_prefix'] = tag
                if not tiles and key == keys[0]:
                    json.dump(wf, open(f'{OUT}/{opt}_workflow_example.json', 'w'), indent=1)
                ts = time.time()
                pid = api('/prompt', {'prompt': wf})['prompt_id']
                for _ in range(900):
                    time.sleep(0.5)
                    h = api(f'/history/{pid}')
                    if pid in h and (h[pid].get('outputs') or h[pid].get('status', {}).get('completed') is False
                                     and h[pid].get('status', {}).get('status_str') == 'error'):
                        break
                outs = h[pid].get('outputs', {}).get('save', {}).get('images', [])
                if not outs:
                    raise SystemExit(f'tile {tag} failed: {json.dumps(h.get(pid, {}).get("status"))[:1500]}')
                R = Image.open(f'{G}/ComfyUI/output/{outs[0].get("subfolder", "")}/{outs[0]["filename"]}'.replace('//', '/')).convert('RGB')
                R = np.asarray(R, np.float64)
                bx0, by0, bx1, by1 = box
                wy = ramp(by1 - by0, by0 > 0, by1 < H, OV // 2 if len(ys) > 1 else 0)
                wx = ramp(bx1 - bx0, bx0 > 0, bx1 < W, OV // 2 if len(xs) > 1 else 0)
                wt = np.outer(wy, wx)
                acc[by0:by1, bx0:bx1] += R * wt[..., None]; wsum[by0:by1, bx0:bx1] += wt
                tiles.append(dict(tag=tag, box=box, seed=seed, seconds=round(time.time() - ts, 1)))
                print(opt, key, tag, box, f'{time.time() - ts:.1f}s', flush=True)
        assert wsum.min() > 0.05, ('tile cover gap', key, float(wsum.min()))
        out4 = np.clip(acc / wsum[..., None], 0, 255)[:H0, :W0]
        H, W = H0, W0
        Image.fromarray(np.round(out4).astype(np.uint8)).save(f'{OUT}/{opt}/{key}_redraw4x.png')
        out2 = out4.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))      # box (area) downscale to 2x
        Image.fromarray(np.round(out2).astype(np.uint8)).save(f'{OUT}/{opt}/{key}_redraw2x.png')
        plan[key] = dict(work=[W, H], tiles=tiles, seconds=round(time.time() - t0, 1))
    json.dump(dict(option=opt, settings=o, tile=T, overlap=OV, plan=plan), open(f'{OUT}/{opt}_tiles.json', 'w'), indent=1)


if __name__ == '__main__':
    opt = sys.argv[1]
    keys = ['head']
    p = up()
    try:
        t = time.time(); run(opt, keys); print('DONE', opt, f'{time.time() - t:.0f}s', flush=True)
    finally:
        if p is not None:
            p.terminate()
