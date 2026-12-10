"""Shared helpers for the voice7 smoke tests (pod side). Results go to /workspace/taylor/voice7/smoke/res/<name>.json."""
import json, os, subprocess, time
SM = '/workspace/taylor/voice7/smoke'
OUT = f'{SM}/out'; RES = f'{SM}/res'
os.makedirs(OUT, exist_ok=True); os.makedirs(RES, exist_ok=True)
REF = f'{SM}/ref_ours.wav'   # OUR OWN generated audio (voice6 test master = Kokoro rwA line 0), never a real person
REF_TEXT = ("Heya. Yeah, that's yours right there. Napkins is already in the bag. Took me ten minutes into a headwind, "
            "felt like I was pedalin' through gravy. Ya have a good one, now.")
LINE = "Ha! Ya did not! In front of his mama? Oh, that's the best thing I heard all week."


def gpu_used_mb():
    try:
        return int(subprocess.check_output(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits']).split()[0])
    except Exception:
        return None


class Res:
    def __init__(self, name):
        self.name, self.d = name, {'name': name, 'tests': {}, 'notes': []}
        self.p = f'{RES}/{name}.json'

    def add(self, key, **kw):
        self.d['tests'][key] = kw; self.save()
        print('RESULT', self.name, key, json.dumps(kw, ensure_ascii=False, default=str)[:600], flush=True)

    def note(self, s):
        self.d['notes'].append(s); self.save(); print('NOTE', s, flush=True)

    def save(self):
        json.dump(self.d, open(self.p, 'w'), indent=1, ensure_ascii=False, default=str)


def peak_gb():
    import torch
    return round(torch.cuda.max_memory_allocated() / 2**30, 2)


def reset_peak():
    import torch
    torch.cuda.synchronize(); torch.cuda.empty_cache(); torch.cuda.reset_peak_memory_stats()


def save_wav(path, wav, sr):
    import numpy as np, soundfile as sf
    w = wav.detach().float().cpu().numpy() if hasattr(wav, 'detach') else np.asarray(wav, dtype=np.float32)
    w = w.reshape(-1)
    sf.write(path, w, sr)
    return round(len(w) / sr, 2)


def timed(fn):
    import torch
    if torch.cuda.is_available(): torch.cuda.synchronize()
    t = time.time(); r = fn()
    if torch.cuda.is_available(): torch.cuda.synchronize()
    return r, round(time.time() - t, 2)
