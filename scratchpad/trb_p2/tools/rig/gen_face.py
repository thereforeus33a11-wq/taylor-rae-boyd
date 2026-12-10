"""Run seedream-v5-5-edit on face slots through tools/venice/vimg.py, in parallel.

python3 gen_face.py --try N [--model M] [--input IMG] slot[=input.png] [slot ...]

Prompt: face/prompts/<slot>.txt, or face/prompts/<slot>__tN.txt when that exists (retry wording).
Output: face/gen/<slot>__tN.png (re-saved as a real PNG; Venice returns JPEG bytes). Log: face/gen/calls.jsonl.
Hard budget: refuses to start if this job's calls.jsonl plus the new calls would pass MAXCALLS."""
import argparse, json, os, subprocess, sys, concurrent.futures as cf
from PIL import Image
ROOT = os.environ.get('TAYLOR_RIG_WORK') or sys.exit('set TAYLOR_RIG_WORK to the rig work folder (face/, body/, rig/)')
FACE = os.path.join(ROOT, 'face'); GEN = os.path.join(FACE, 'gen'); PD = os.path.join(FACE, 'prompts')
VIMG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'venice', 'vimg.py')
LOG = os.path.join(GEN, 'calls.jsonl'); MAXCALLS = 48

ap = argparse.ArgumentParser(); ap.add_argument('--try', dest='t', type=int, required=True)
ap.add_argument('--model', default='seedream-v5-5-edit'); ap.add_argument('--input', default=os.path.join(FACE, 'head1280.png'))
ap.add_argument('--extra', default='{"resolution":"2K","aspect_ratio":"1:1"}'); ap.add_argument('--par', type=int, default=6)
ap.add_argument('slots', nargs='+'); a = ap.parse_args()
os.makedirs(GEN, exist_ok=True)
used = sum(1 for _ in open(LOG)) if os.path.exists(LOG) else 0
if used + len(a.slots) > MAXCALLS:
    sys.exit(f'REFUSED: {used} calls used, {len(a.slots)} more would pass {MAXCALLS}')
jobs = []
for s in a.slots:
    slot, _, inp = s.partition('=')
    pf = os.path.join(PD, f'{slot}__t{a.t}.txt')
    if not os.path.exists(pf): pf = os.path.join(PD, f'{slot}.txt')
    jobs.append((slot, inp or a.input, pf))


def run(j):
    slot, inp, pf = j
    out = os.path.join(GEN, f'{slot}__t{a.t}.png')
    if os.path.exists(out): return {'slot': slot, 'skip': 'exists', 'out': out}
    cmd = ['python3', VIMG, 'edit', '--model', a.model, '--prompt-file', pf, '--image', inp, '--out', out,
           '--extra', a.extra, '--note', f'rig_him face {slot} try {a.t}']
    r = subprocess.run(cmd, capture_output=True, text=True)
    row = {}
    for line in r.stdout.splitlines():
        if line.startswith('{'):
            try: row = json.loads(line)
            except Exception: pass
    rec = {'slot': slot, 'try': a.t, 'model': a.model, 'input': inp, 'prompt': pf, 'out': out, 'ok': bool(row.get('ok')),
           'cost': row.get('cost'), 'balance': row.get('balance'), 'blurred': row.get('blurred'),
           'violation': row.get('violation'), 'code': row.get('code'), 'err': (row.get('err') or r.stderr[-300:] or '')[:300]}
    if rec['ok'] and os.path.exists(out):
        im = Image.open(out); rec['size'] = list(im.size); im.convert('RGB').save(out, 'PNG')
    open(LOG, 'a').write(json.dumps(rec) + '\n')
    return rec


with cf.ThreadPoolExecutor(a.par) as ex:
    for rec in ex.map(run, jobs):
        print(json.dumps(rec), flush=True)
