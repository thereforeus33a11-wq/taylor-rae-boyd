#!/usr/bin/env python3
"""Venice image helper with a hard spend guard. Auth is injected by the network proxy: never add a key.
Usage:
  vimg.py edit  --model M --prompt-file P --image IMG [--image IMG2 ...] --out OUT.png [--extra '{"resolution":"2K"}']
  vimg.py gen   --model M --prompt-file P --out OUT.png [--neg-file N] [--extra '{"width":1024,"height":1536}']
  vimg.py upscale --image IMG --out OUT.png [--scale 2]
  vimg.py status
Every call appends to spend.jsonl (model, est cost, balance after, blurred flag). Refuses to run when the last known
balance is below FLOOR or this job's estimated spend would pass CAP."""
import argparse, base64, io, json, os, sys, time, urllib.request, urllib.error
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
LEDGER = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/fire/spend.jsonl'
FLOOR = 25.00  # fire/ job: balance must never drop under $25
CAP = 12.00    # fire/ job cap
ALLOWED = {'seedream-v5-5-edit', 'qwen-image-3-edit', 'flux-3-1-image-edit'}  # general edit models only
PRICE = {'seedream-v5-5-edit': {'1K': 0.0255, '1.5K': 0.034, '2K': 0.051}, 'qwen-edit-uncensored': 0.04,
         'qwen-image-3-pro-edit': {'1K': 0.05, '2K': 0.09}, 'qwen-image-3-edit': 0.04, 'wan-2-7-pro-edit': 0.094,
         'firered-image-edit': 0.04, 'chroma': 0.01, 'wai-Illustrious': 0.01, 'lustify-v8': 0.01, 'upscaler': 0.02,
         'flux-3-1-image-edit': {'1K': 0.04, '2K': 0.07}, 'grok-imagine-image-2-0-edit': {'1K': 0.07, '2K': 0.1}}
def est(model, extra):
    p = PRICE.get(model, 0.12)
    if isinstance(p, dict): p = p.get(extra.get('resolution', '1K'), max(p.values()))
    return p
def ledger():
    rows = []
    if os.path.exists(LEDGER):
        for l in open(LEDGER):
            try: rows.append(json.loads(l))
            except Exception: pass
    return rows
def guard(cost):
    rows = ledger(); spent = sum(r.get('cost', 0) for r in rows if r.get('ok'))
    bal = next((r['balance'] for r in reversed(rows) if r.get('balance') is not None), None)
    if bal is not None and bal - cost < FLOOR: sys.exit(f'REFUSED: balance {bal:.2f} minus {cost:.3f} would go below floor {FLOOR}')
    if spent + cost > CAP: sys.exit(f'REFUSED: spend {spent:.3f} + {cost:.3f} would pass cap {CAP}')
    return spent, bal
def b64img(path, maxside=2048):
    from PIL import Image
    im = Image.open(path).convert('RGB'); s = max(im.size)
    if s > maxside: im = im.resize((round(im.size[0]*maxside/s), round(im.size[1]*maxside/s)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'PNG'); return base64.b64encode(b.getvalue()).decode()
def call(path, body, out, model, cost, note):
    req = urllib.request.Request('https://api.venice.ai/api/v1' + path, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    t = time.time(); row = {'t': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'model': model, 'path': path, 'out': out, 'note': note}
    try:
        r = urllib.request.urlopen(req, timeout=600); data = r.read(); h = {k.lower(): v for k, v in r.headers.items()}
        row.update(ok=True, cost=cost, secs=round(time.time()-t, 1), balance=float(h.get('x-venice-balance-usd', 'nan')),
                   blurred=h.get('x-venice-is-blurred'), violation=h.get('x-venice-is-content-violation'), ctype=h.get('content-type'))
        if (h.get('content-type') or '').startswith('image'):
            os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); open(out, 'wb').write(data)
        else:
            j = json.loads(data); imgs = j.get('images') or []
            if imgs: open(out, 'wb').write(base64.b64decode(imgs[0]))
            else: row.update(ok=False, err=str(j)[:300])
    except urllib.error.HTTPError as e:
        row.update(ok=False, cost=0, code=e.code, err=e.read()[:500].decode('utf8', 'replace'))
    except Exception as e:
        row.update(ok=False, cost=0, err=str(e)[:300])
    open(LEDGER, 'a').write(json.dumps(row) + '\n'); print(json.dumps(row))
    if row.get('blurred') == 'true': print('WARNING: Venice returned a BLURRED image (content filter). Do not use it.')
    return row
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd'); ap.add_argument('--model'); ap.add_argument('--prompt-file')
    ap.add_argument('--neg-file'); ap.add_argument('--image', action='append'); ap.add_argument('--out'); ap.add_argument('--extra', default='{}')
    ap.add_argument('--scale', type=int, default=2); ap.add_argument('--note', default='')
    a = ap.parse_args(); extra = json.loads(a.extra)
    if a.cmd == 'status':
        rows = ledger(); print(json.dumps({'calls': len(rows), 'ok': sum(1 for r in rows if r.get('ok')), 'spent_est': round(sum(r.get('cost', 0) for r in rows if r.get('ok')), 4),
              'last_balance': next((r['balance'] for r in reversed(rows) if r.get('balance') is not None), None), 'cap': CAP, 'floor': FLOOR})); return
    prompt = open(a.prompt_file).read().strip() if a.prompt_file else ''
    if a.cmd in ('edit','gen') and a.model not in ALLOWED: sys.exit('REFUSED: model not on the fire/ allowlist')
    if a.cmd in ('gen','upscale'): sys.exit('REFUSED: only edit is used in fire/')
    if a.cmd == 'edit':
        cost = est(a.model, extra); guard(cost)
        if len(a.image) == 1:
            body = {'model': a.model, 'prompt': prompt, 'image': b64img(a.image[0]), 'safe_mode': True, **extra}
            call('/image/edit', body, a.out, a.model, cost, a.note)
        else:
            body = {'modelId': a.model, 'prompt': prompt, 'images': [b64img(p) for p in a.image], 'safe_mode': True, **extra}
            call('/image/multi-edit', body, a.out, a.model, cost, a.note)
    elif a.cmd == 'gen':
        cost = est(a.model, extra); guard(cost)
        body = {'model': a.model, 'prompt': prompt, 'safe_mode': True, 'format': 'png', 'return_binary': True, **extra}
        if a.neg_file: body['negative_prompt'] = open(a.neg_file).read().strip()
        call('/image/generate', body, a.out, a.model, cost, a.note)
    elif a.cmd == 'upscale':
        cost = 0.02 if a.scale == 2 else 0.08; guard(cost)
        body = {'image': b64img(a.image[0], 4096), 'scale': a.scale}
        call('/image/upscale', body, a.out, 'upscaler', cost, a.note)
if __name__ == '__main__': main()
