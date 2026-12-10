"""B. MOSS-VoiceGenerator seed mining (L0 only): 2 instructions x {std, say} x N draws, card's decoding settings.
Writes mine/moss/<did>.wav + meta.json. Lines 1-6 are made later by Qwen Base ICL (qwen_clone.py)."""
import json, os, sys, time, torch, numpy as np, soundfile as sf
sys.path.insert(0, '/workspace/taylor/accent')
from common import ACC, texts
from transformers import AutoModel, AutoProcessor
torch.backends.cuda.enable_cudnn_sdp(False)
NAME = 'OpenMOSS-Team/MOSS-VoiceGenerator'
INS = {
 'm_drawl': ("Woman in her mid-twenties from rural East Texas, speaking with a thick, natural Southern drawl. Low-mid "
             "pitch, warm alto voice with full chest resonance, relaxed unhurried pace, confident and dryly amused, in "
             "Southern American English."),
 'm_texas': ("Female voice in her mid-twenties with a strong Texas country accent, low-mid pitch, warm and relaxed, "
             "easygoing and confident, in Southern American English."),
}
N = int(os.environ.get('N', 6)); BS = int(os.environ.get('BS', 6))
O = f'{ACC}/mine/moss'; os.makedirs(O, exist_ok=True)
t0 = time.time()
proc = AutoProcessor.from_pretrained(NAME, trust_remote_code=True, normalize_inputs=True)
proc.audio_tokenizer = proc.audio_tokenizer.to('cuda')
m = AutoModel.from_pretrained(NAME, trust_remote_code=True, attn_implementation='sdpa', torch_dtype=torch.bfloat16).to('cuda').eval()
SR = proc.model_config.sampling_rate
print('loaded', round(time.time() - t0), 's, sr', SR, flush=True)
meta = {}
for vi, (v, ins) in enumerate(INS.items()):
    for kind in ('std', 'say'):
        t = texts(kind)[0]; t1 = time.time(); k = 0
        seed = 6000 + 10 * vi + (kind == 'say'); torch.manual_seed(seed)
        while k < N:
            bs = min(BS, N - k)
            b = proc([[proc.build_user_message(text=t, instruction=ins)] for _ in range(bs)], mode='generation')
            with torch.no_grad():
                out = m.generate(input_ids=b['input_ids'].cuda(), attention_mask=b['attention_mask'].cuda(),
                                 max_new_tokens=4096, audio_temperature=1.5, audio_top_p=0.6, audio_top_k=50,
                                 audio_repetition_penalty=1.1)
            for msg in proc.decode(out):
                a = msg.audio_codes_list[0].float().cpu().numpy().reshape(-1)
                did = f'ms_{v}_{kind}_k{k:02d}'
                sf.write(f'{O}/{did}.wav', a, SR)
                meta[did] = {'model': 'moss-voicegenerator', 'variant': v, 'instruct': ins, 'text_kind': kind,
                             'text': t, 'std': texts('std')[0], 'batch_seed': seed, 'k': k, 'sr': SR}
                k += 1
        json.dump(meta, open(f'{O}/meta.json', 'w'), indent=1)
        print(v, kind, N, 'draws', round(time.time() - t1), 's', flush=True)
print('MINE-DONE', round(time.time() - t0), 's', flush=True)
