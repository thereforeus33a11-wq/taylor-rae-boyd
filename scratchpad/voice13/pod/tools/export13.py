"""PLAN13 7B dry run (piper venv; -I; CPU is enough). The licensed warm-start base (hifi_tts_92 medium, CC BY 4.0,
sha256 1cf85427...) is exported twice with the same TorchScript exporter at opset 15: stock (output only) and patched
(phon/export_durations.patch: infer_forward also returns durations = attn.squeeze(1).sum(1), dynamic axes
{0: batch_size, 1: phonemes}). No voice is trained; nothing outside voice13 is written.
Checks on 10 test sentences (phone ids, built as piper.js builds them):
 1. len(audio) == sum(durations) * 256        2. ONNX-runtime durations == torch durations (noise 0)
 3. noise 0: patched audio == stock audio (max abs diff < 1e-4)   4. durations -> a 'taylor-phon-1' file (source "model")
    passes the 7A file checks.  -> phon/EXPORT_DRYRUN.json (+ phon/model_timing/*.phon.json)"""
import json, os, sys, hashlib, time
import numpy as np, torch, onnxruntime as ort
sys.path.insert(0, '/workspace/taylor/voice13/tools')
from phon13 import phonemize, MAP
from piper.train.vits.lightning import VitsModel
O = '/workspace/taylor/voice13/phon'; os.makedirs(f'{O}/model_timing', exist_ok=True)
CK = '/workspace/taylor/piper-base/base.ckpt'
HOP, FSR = 256, 22050; FR = HOP / FSR
SENTS = ["Well, ain't that something.", "You keep smiling like that and I'm going to start thinking you mean it.",
         "Long day.", "My feet hurt, my back hurts, and the coffee quit working around noon.",
         "I told them twice already.", "Oh, hush!", "Fixed it myself.", "Bless your heart, you really thought that was going to work.",
         "Sit down a minute.", "Funny how a little town gets quiet right after the rain."]
torch.manual_seed(1234)


def build(patched):
    model = VitsModel.load_from_checkpoint(CK, map_location='cpu'); g = model.model_g; g.eval()
    with torch.no_grad(): g.dec.remove_weight_norm()

    def infer_forward(text, text_lengths, scales, sid=None):
        audio, attn, *_ = g.infer(text, text_lengths, noise_scale=scales[0], length_scale=scales[1], noise_scale_w=scales[2], sid=sid)
        audio = audio.unsqueeze(1)
        if not patched: return audio
        return audio, attn.squeeze(1).sum(1)
    g.forward = infer_forward
    return g


res = {'checkpoint': CK, 'checkpoint_sha256': hashlib.sha256(open(CK, 'rb').read()).hexdigest(), 'opset': 15, 'exporter': 'torch.onnx.export (TorchScript)',
       'torch': torch.__version__, 'onnxruntime': ort.__version__, 'sentences': []}
paths = {}
for patched in (False, True):
    g = build(patched); seq = torch.randint(0, g.n_vocab, (1, 50), dtype=torch.long)
    p = f"{O}/base_{'durations' if patched else 'stock'}.onnx"; paths[patched] = p
    torch.onnx.export(model=g, args=(seq, torch.LongTensor([50]), torch.FloatTensor([0.667, 1.0, 0.8]), None), f=p, verbose=False,
                      opset_version=15, input_names=['input', 'input_lengths', 'scales', 'sid'],
                      output_names=['output', 'durations'] if patched else ['output'],
                      dynamic_axes=dict({'input': {0: 'batch_size', 1: 'phonemes'}, 'input_lengths': {0: 'batch_size'}, 'output': {0: 'batch_size', 2: 'time'}},
                                        **({'durations': {0: 'batch_size', 1: 'phonemes'}} if patched else {})))
    if patched: gT = g
sS, sP = ort.InferenceSession(paths[False]), ort.InferenceSession(paths[True])
res['outputs'] = {'stock': [o.name for o in sS.get_outputs()], 'patched': [o.name for o in sP.get_outputs()]}
allok = {1: True, 2: True, 3: True, 4: True}
for si, s in enumerate(SENTS):
    ph = phonemize(s); units = ph['units']
    ids = list(MAP['^']) + list(MAP['_'])
    for u in units: ids += list(MAP[u['ph']]) + list(MAP['_'])
    ids += list(MAP['$'])
    x = np.array([ids], dtype=np.int64); xl = np.array([len(ids)], dtype=np.int64); sc = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    aS = sS.run(None, {'input': x, 'input_lengths': xl, 'scales': sc})[0].reshape(-1)
    aP, dP = sP.run(None, {'input': x, 'input_lengths': xl, 'scales': sc}); aP = aP.reshape(-1); dP = dP.reshape(-1)
    with torch.no_grad():
        _, dT = gT.forward(torch.from_numpy(x), torch.from_numpy(xl), torch.from_numpy(sc))
    dT = dT.numpy().reshape(-1)
    c1 = len(aP) == int(round(dP.sum())) * HOP
    c2 = bool(np.array_equal(np.round(dP), np.round(dT)))
    n = min(len(aS), len(aP)); c3 = len(aS) == len(aP) and float(np.abs(aS[:n] - aP[:n]).max()) < 1e-4
    d = np.round(dP).astype(int)
    lead = int(d[0] + d[1]); t = lead; out = []
    for k, u in enumerate(units):
        fr = int(d[2 + 2 * k] + d[3 + 2 * k])
        out.append({'ph': u['ph'], 'stress': u['stress'], 't0': round(t * FR, 4), 't1': round((t + fr) * FR, 4), 'frames': fr, 'word': u['word']}); t += fr
    tail = int(d[-1]); dur = len(aP) / FSR
    words = []
    for wi, w in enumerate(ph['words']):
        us = [o for o in out if o['word'] == wi]
        if us: words.append({'w': w, 't0': us[0]['t0'], 't1': us[-1]['t1']})
    chk = {'coverage_ok': len(words) == len(ph['words']), 'min_phone_ms': round(min(o['frames'] for o in out) * FR * 1000, 1),
           'contiguous': all(abs(out[i + 1]['t0'] - out[i]['t1']) < 1e-9 for i in range(len(out) - 1)),
           'end_within_frame': abs((t + tail) * FR - dur) <= FR}
    c4 = chk['coverage_ok'] and chk['min_phone_ms'] >= 11.6 and chk['contiguous'] and chk['end_within_frame']
    rec = {'format': 'taylor-phon-1', 'source': 'model', 'text': s, 'phonemizer': {'engine': 'espeak-ng', 'voice': 'en-us', 'rules': 'piper-1.x'},
           'audio': {'file': None, 'sample_rate': FSR, 'duration_s': round(dur, 4)}, 'frame': {'hop_length': HOP, 'frame_sample_rate': FSR, 'frame_ms': round(FR * 1000, 2)},
           'lead_in_s': [0.0, round(lead * FR, 4)], 'phonemes': out, 'words': words, 'tail_s': [round(t * FR, 4), round(dur, 4)], 'checks': chk}
    json.dump(rec, open(f'{O}/model_timing/s{si:02d}.phon.json', 'w'), ensure_ascii=False, indent=1)
    for k, v in ((1, c1), (2, c2), (3, c3), (4, c4)): allok[k] &= bool(v)
    res['sentences'].append({'text': s, 'n_ids': len(ids), 'audio_samples': len(aP), 'sum_durations': int(round(dP.sum())), 'check1': c1, 'check2': c2,
                             'check3_max_abs_diff': float(np.abs(aS[:n] - aP[:n]).max()), 'check3': c3, 'check4': c4, 'timing_checks': chk,
                             'zero_duration_units': int(sum(1 for o in out if o['frames'] == 0))})
    print(si, c1, c2, c3, c4, chk, flush=True)
res['pass'] = {f'check{k}': v for k, v in allok.items()}
res['note'] = ('check 4 needs every unit >= 1 frame; a model can give a unit 0 frames (e.g. a stress mark or space), which the phone timeline '
               'then has to merge into a neighbour; zero_duration_units counts these per sentence.')
json.dump(res, open(f'{O}/EXPORT_DRYRUN.json', 'w'), indent=1)
print('EXPORT13-DONE', res['pass'], flush=True)
