"""Dry run of the v2 pod scripts with fake models. Usage: python run.py <design2|clone|dataset> [args...]
Paths: /workspace/taylor -> this folder's ws/. Whisper is faked (WER 0.03, 8% of takes 0.6) and so is WavLM
(an embedding from the clip's pitch), so the gates, calibrations, resume and file formats all get exercised."""
import os, sys, zlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); WS = f'{HERE}/ws'; VP = '/home/user/kyoko-agent/taylor/voice_pod'
sys.path[:0] = [f'{HERE}/stubs', VP]
import torch, moodvoice as mv, qwen_tts

class FakeJudge:
    def __init__(self, asr): pass
    def hear(self, a16): return ''
    def embed(self, wavs16, bs=16):
        out = []
        for w in wavs16:
            f = qwen_tts.f0_of(w, 16000); st = 12 * np.log2(f / 100)
            bump = np.exp(-0.5 * ((np.arange(48) - st) / 3.0) ** 2)
            rng = np.random.default_rng(zlib.crc32(np.asarray(w[:4000]).tobytes()))
            v = np.concatenate([np.ones(16) * 0.9, bump * 1.6]) + rng.normal(0, 0.06, 64)
            out.append(torch.tensor(v / np.linalg.norm(v), dtype=torch.float32))
        return torch.stack(out)

def fake_wer(ref, hyp, _c=[0]):
    _c[0] += 1
    return 0.6 if zlib.crc32(f'{ref}{_c[0]}'.encode()) % 100 < 8 else 0.03

def load(name):
    src = open(f'{VP}/{name}').read().replace("T = '/workspace/taylor'", f"T = {WS!r}")
    assert WS in src
    return compile(src, f'{VP}/{name}', 'exec')

if __name__ == '__main__':
    mv.Judge = FakeJudge; mv.wer_of = fake_wer
    os.makedirs(f'{WS}/scripts', exist_ok=True)
    what, sys.argv = sys.argv[1], [sys.argv[1]] + sys.argv[2:]
    g = {'__name__': '__main__'}
    exec(load({'design2': 'design2.py', 'clone': 'clone_audition.py', 'dataset': 'dataset.py'}[what]), g)
    print('fake model calls', qwen_tts.CALLS)
