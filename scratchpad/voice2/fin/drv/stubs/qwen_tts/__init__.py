"""Fake Qwen3-TTS for dry runs: speech-like harmonic syllables, pitch from the description (VoiceDesign) or from the
reference clip (Base clone). Only the call shapes match the real package."""
import re, zlib, numpy as np, torch, parselmouth
from .inference.qwen3_tts_model import VoiceClonePromptItem
SR = 24000
CALLS = {'design': 0, 'clone': 0}

def _syl(w): return max(1, len(re.findall(r'[aeiouy]+', w.lower())))

def synth(text, f0, rng, loud=1.0):
    out = []
    for w in text.split():
        exc = '!' in w
        for _ in range(_syl(w)):
            d = rng.uniform(0.10, 0.30); n = int(SR * d); t = np.arange(n) / SR
            st = rng.normal(0, 2.2) + (2.5 if exc else 0) + np.linspace(rng.normal(0, 1.5), rng.normal(0, 1.5), n)
            f = f0 * 2 ** (st / 12); ph = 2 * np.pi * np.cumsum(f) / SR
            x = sum(np.sin(k * ph) / k for k in range(1, 9)) * np.hanning(n) * (1.4 if exc else 1.0) * loud * rng.uniform(0.5, 1.0)
            out += [x, np.zeros(int(SR * rng.uniform(0.02, 0.05)))]
        out.append(np.zeros(int(SR * (0.35 if re.search(r'[.!?,]$', w) else 0.05))))
    a = np.concatenate(out).astype(np.float32) * 0.08
    return a + rng.normal(0, 0.0005, len(a)).astype(np.float32)

def f0_of(a, sr):
    s = parselmouth.Sound(np.asarray(a, dtype=np.float64), sampling_frequency=sr)
    f = s.to_pitch_ac(pitch_floor=70, pitch_ceiling=650).selected_array['frequency']; f = f[f > 0]
    return float(np.median(f)) if len(f) else 200.0

class Qwen3TTSModel:
    @classmethod
    def from_pretrained(cls, name, **kw):
        m = cls(); m.name = name; return m
    def generate_voice_design(self, text, language, instruct, **kw):
        CALLS['design'] += 1
        texts = [text] if isinstance(text, str) else text; ins = [instruct] * len(texts) if isinstance(instruct, str) else instruct
        seed = torch.initial_seed(); outs = []
        for i, (t, d) in enumerate(zip(texts, ins)):
            h = zlib.crc32(f'{d}|{seed}|{i}'.encode()); rng = np.random.default_rng(h)
            f0 = 165 + (h % 170) - (25 if 'low-pitched' in d else 0)
            outs.append(synth(t, f0, rng))
        return outs, SR
    def create_voice_clone_prompt(self, ref_audio, ref_text=None, x_vector_only_mode=False):
        a, sr = ref_audio; f = f0_of(a, sr)
        return [VoiceClonePromptItem(ref_code={'f0': f}, ref_spk_embedding={'f0': f}, x_vector_only_mode=False,
                                     icl_mode=True, ref_text=ref_text)]
    def generate_voice_clone(self, text, language=None, voice_clone_prompt=None, **kw):
        CALLS['clone'] += 1
        texts = [text] if isinstance(text, str) else text; outs = []
        for i, (t, it) in enumerate(zip(texts, voice_clone_prompt)):
            rng = np.random.default_rng(zlib.crc32(f'{t}|{i}|{CALLS["clone"]}'.encode()))
            f = np.exp(0.7 * np.log(it.ref_spk_embedding['f0']) + 0.3 * np.log(it.ref_code['f0'])) * 2 ** (rng.normal(0, 1.0) / 12)
            outs.append(synth(t, f, rng))
        return outs, SR
