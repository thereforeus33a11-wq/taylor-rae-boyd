"""B. Maya1 seed mining (L0 only): 2 descriptions x {std, say} x N draws. Card prompt format and SNAC decode.
Writes mine/maya/<did>.wav (24 kHz) + meta.json. Lines 1-6 are made later by Qwen Base ICL (qwen_clone.py)."""
import json, os, sys, time, torch, numpy as np, soundfile as sf
sys.path.insert(0, '/workspace/taylor/accent')
from common import ACC, texts
from transformers import AutoModelForCausalLM, AutoTokenizer
from snac import SNAC
SOS, EOS, OFF, LO_ID, HI_ID = 128257, 128258, 128266, 128266, 156937
SOH, EOH, SOA, EOT = 128259, 128260, 128261, 128009
DESC = {
 'y_south': "Realistic female voice in the 20s age with a southern american accent. Low pitch, warm timbre, conversational pacing.",
 'y_texan': ("Country woman character from rural Texas, Female voice in her 20s with a thick southern drawl. low pitch, "
             "warm timbre, conversational pacing, dry tone at medium intensity."),
}
N = int(os.environ.get('N', 6)); TEMP = float(os.environ.get('TEMP', 0.6))
O = f'{ACC}/mine/maya'; os.makedirs(O, exist_ok=True)
t0 = time.time()
tok = AutoTokenizer.from_pretrained("maya-research/maya1")
model = AutoModelForCausalLM.from_pretrained("maya-research/maya1", torch_dtype=torch.bfloat16, device_map="cuda:0").eval()
snac = SNAC.from_pretrained("hubertsiuzdak/snac_24khz").eval().to("cuda")
print('loaded', round(time.time() - t0), 's', flush=True)


def prompt(desc, text):
    d = tok.decode
    return d([SOH]) + tok.bos_token + f'<description="{desc}"> {text}' + d([EOT]) + d([EOH]) + d([SOA]) + d([SOS])


def decode(ids):
    if EOS in ids: ids = ids[:ids.index(EOS)]
    c = [t for t in ids if LO_ID <= t <= HI_ID]
    f = len(c) // 7; c = c[:f * 7]
    if f < 4: return None
    l1, l2, l3 = [], [], []
    for i in range(f):
        s = c[i * 7:(i + 1) * 7]
        l1.append((s[0] - OFF) % 4096); l2 += [(s[1] - OFF) % 4096, (s[4] - OFF) % 4096]
        l3 += [(s[2] - OFF) % 4096, (s[3] - OFF) % 4096, (s[5] - OFF) % 4096, (s[6] - OFF) % 4096]
    codes = [torch.tensor(l, dtype=torch.long, device='cuda').unsqueeze(0) for l in (l1, l2, l3)]
    with torch.inference_mode():
        a = snac.decode(codes)[0, 0].float().cpu().numpy()
    return a[2048:] if len(a) > 4096 else a       # the card trims the first 2048 samples (decoder warm-up)


meta = {}
pad = tok.pad_token_id if tok.pad_token_id is not None else 128263
for di, (v, desc) in enumerate(DESC.items()):
    for kind in ('std', 'say'):
        t = texts(kind)[0]
        enc = [tok(prompt(desc, t), add_special_tokens=False)['input_ids']] * N
        L = max(map(len, enc))
        ids = torch.tensor([[pad] * (L - len(e)) + e for e in enc], device='cuda')
        att = torch.tensor([[0] * (L - len(e)) + [1] * len(e) for e in enc], device='cuda')
        seed = 2000 + di; torch.manual_seed(seed); t1 = time.time()
        with torch.inference_mode():
            out = model.generate(input_ids=ids, attention_mask=att, max_new_tokens=2600, min_new_tokens=28,
                                 temperature=TEMP, top_p=0.9, repetition_penalty=1.1, do_sample=True,
                                 eos_token_id=EOS, pad_token_id=pad)
        for k in range(N):
            a = decode(out[k, L:].tolist())
            did = f'my_{v}_{kind}_k{k:02d}'
            if a is None: print(did, 'no audio', flush=True); continue
            sf.write(f'{O}/{did}.wav', a, 24000)
            meta[did] = {'model': 'maya1', 'variant': v, 'instruct': desc, 'text_kind': kind, 'text': t,
                         'std': texts('std')[0], 'batch_seed': seed, 'k': k, 'sr': 24000, 'temperature': TEMP}
        json.dump(meta, open(f'{O}/meta.json', 'w'), indent=1)
        print(v, kind, N, 'draws', round(time.time() - t1), 's', flush=True)
print('MINE-DONE', round(time.time() - t0), 's', flush=True)
