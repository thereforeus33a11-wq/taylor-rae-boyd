"""Speech engine 2 renders from a job list (vox venv, GPU; -I). cfg 2.0, 10 steps, deterministic seeds (job 'seed').
mode 'controllable': text = '(NOTE)' + line, reference_wav_path = ref (the note is never spoken).
mode 'ultimate'    : prompt continuation: prompt_wav_path + prompt_text, reference_wav_path = prompt (no note).
Usage: run13.sh vox -I tools/render13.py JOBS.json [...]   env SHARD=k/n splits the job list across parallel workers.
Queue mode: JOBS = "queue:DIR": keeps the model loaded, runs every DIR/*.json in name order (sharded), re-scans every 20 s,
and exits when DIR/STOP exists and nothing is left.
Each job: {out, say, text, mode, ref, [prompt_text], seed, info{}}; meta.json beside each out (key = file stem)."""
import json, os, sys, time
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from c13 import *
print('gpu free', wait_gpu(8), flush=True)
from voxcpm import VoxCPM
t0 = time.time()
m = VoxCPM.from_pretrained('openbmb/VoxCPM2', load_denoiser=False, optimize=False)
SR = m.tts_model.sample_rate
k, n = map(int, os.environ.get('SHARD', '0/1').split('/'))
print('loaded', round(time.time() - t0), 's', SR, 'shard', k, n, flush=True)
import glob


def job_files():
    for a in sys.argv[1:]:
        if a.startswith('queue:'):
            q = a[6:]
            while True:
                left = 0
                for jf in sorted(glob.glob(f'{q}/*.json')):
                    todo = [j for j in json.load(open(jf))[k::n] if not os.path.exists(j['out'])]
                    if todo: left += 1; yield jf, todo
                if left == 0:
                    if os.path.exists(f'{q}/STOP'): break
                    time.sleep(20)
        else:
            yield a, json.load(open(a))[k::n]


for jf, jobs in job_files():
    for j in jobs:
        if os.path.exists(j['out']): continue
        os.makedirs(os.path.dirname(j['out']), exist_ok=True)
        seed_all(j['seed']); t1 = time.time()
        kw = dict(text=j['text'], reference_wav_path=j['ref'], cfg_value=2.0, inference_timesteps=10)
        if j['mode'] == 'ultimate': kw.update(prompt_wav_path=j['ref'], prompt_text=j['prompt_text'])
        w = m.generate(**kw)
        dur, peak = save_wav(j['out'], w, SR)
        rec = {k2: v for k2, v in j.items() if k2 != 'out'}
        rec.update(engine='speech engine 2', cfg_value=2.0, inference_timesteps=10, sr=SR, dur=dur, peak_raw=peak)
        log_meta(os.path.dirname(j['out']), os.path.basename(j['out'])[:-4], rec)
        print(os.path.relpath(j['out'], V13), dur, 's in', round(time.time() - t1, 1), flush=True)
    print('JOBS-DONE', jf, flush=True)
print('RENDER13-DONE', round(time.time() - t0), flush=True)
