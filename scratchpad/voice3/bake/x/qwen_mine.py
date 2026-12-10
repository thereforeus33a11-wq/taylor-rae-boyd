"""A. Qwen3-TTS VoiceDesign seed mining: one line (L0, the reference line) per draw, 16 draws per condition.
Conditions: 4 instructs (each with an explicit low-mid pitch) x {std, say} text. Writes mine/qwen/<did>.wav + meta.json."""
import json, os, sys, time, torch, numpy as np, soundfile as sf
sys.path.insert(0, '/workspace/taylor/accent')
from common import ACC, texts
from qwen_tts import Qwen3TTSModel
VARIANTS = {
 'docs': "Female, Southern US accent, low-mid pitch, warm and hospitable tone.",
 'short': "Female, mid-twenties, strong Texas accent, low-mid pitch, relaxed and confident.",
 'zh': "女性，二十多岁，浓重的美国南方口音（德克萨斯州乡村口音），音调偏低，中低音，声音温暖饱满，语速偏慢，从容自信。",
 'med': ("A woman in her mid-twenties with a thick Southern American drawl from rural East Texas. Low-mid pitch alto "
         "voice, warm and full, with chest resonance. Relaxed pace with long, stretched vowels. Confident, easygoing "
         "and dryly amused."),
}
N = int(os.environ.get('N', 16))
O = f'{ACC}/mine/qwen'; os.makedirs(O, exist_ok=True)
t0 = time.time()
m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cuda:0", dtype=torch.bfloat16)
print('loaded', round(time.time() - t0), 's', flush=True)
meta = {}
for vi, (v, ins) in enumerate(VARIANTS.items()):
    for kind in ('std', 'say'):
        t = texts(kind)[0]
        seed = 1000 + vi
        torch.manual_seed(seed)
        t1 = time.time()
        wavs, sr = m.generate_voice_design(text=[t] * N, language=['English'] * N, instruct=[ins] * N)
        for k, w in enumerate(wavs):
            did = f'qa_{v}_{kind}_k{k:02d}'
            sf.write(f'{O}/{did}.wav', np.asarray(w, dtype=np.float32), sr)
            meta[did] = {'model': 'qwen3-tts-vd-1.7b', 'variant': v, 'instruct': ins, 'text_kind': kind, 'text': t,
                         'std': texts('std')[0], 'batch_seed': seed, 'k': k, 'sr': sr}
        json.dump(meta, open(f'{O}/meta.json', 'w'), indent=1, ensure_ascii=False)
        print(v, kind, N, 'draws', round(time.time() - t1), 's', flush=True)
print('MINE-DONE', round(time.time() - t0), 's', flush=True)
