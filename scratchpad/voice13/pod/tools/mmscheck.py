"""Third check for the timing files: word boundaries from a separate forced aligner (torchaudio MMS_FA, CC BY-NC 4.0 weights, used
only to measure) on the same 20 check lines; median |difference| vs ours. Also an onset probe: for each word starting with s/z/sh,
the first 10 ms frame after (ours - 0.25 s) whose 3 kHz high-pass level rises 20 dB above the floor, minus our start."""
import torch, torchaudio, soundfile as sf, librosa, re, json, glob, numpy as np
from scipy.signal import butter, sosfilt
b = torchaudio.pipelines.MMS_FA; m = b.get_model(with_star=False).cuda().eval(); tok = b.get_tokenizer(); al = b.get_aligner()
C = json.load(open('res/align_check.json')); out = []; onset = []
files = [f for f in glob.glob('timing/*/l*.phon.json') if 'check_second_aligner' in json.load(open(f))]
for f in sorted(files):
    T = json.load(open(f)); x, sr = sf.read(T['audio']['path'], dtype='float32'); x16 = librosa.resample(x, orig_sr=sr, target_sr=16000)
    ws = [w for w in T['words'] if re.sub(r'[^a-z]', '', w['w'].lower())]
    with torch.inference_mode(): em, _ = m(torch.from_numpy(x16)[None].cuda())
    sp = al(em[0], tok([re.sub(r'[^a-z]', '', w['w'].lower()) for w in ws])); r = x16.shape[0] / em.shape[1] / 16000
    d = []
    for w, s in zip(ws, sp): d += [abs(s[0].start * r - w['t0']), abs(s[-1].end * r - w['t1'])]
    hp = sosfilt(butter(4, 3000, 'hp', fs=sr, output='sos'), x.astype('float64')); fr = int(0.01 * sr)
    lv = 20 * np.log10(np.sqrt(np.convolve(hp ** 2, np.ones(fr) / fr, 'same')[::fr]) + 1e-9); floor = np.percentile(lv, 10)
    for w in ws:
        if w['w'].lower()[0] in 'sz' or w['w'].lower().startswith('sh'):
            a = max(0, int((w['t0'] - 0.25) * 100)); idx = np.where(lv[a:int(w['t0'] * 100) + 10] > floor + 20)[0]
            if len(idx): onset.append(round((a + idx[0]) / 100 - w['t0'], 3))
    out.append({'file': f, 'mms_median_diff_ms': round(float(np.median(d)) * 1000, 1)})
    print(out[-1], flush=True)
med = float(np.median([o['mms_median_diff_ms'] for o in out]))
res = {'lines': out, 'mms_median_of_line_medians_ms': round(med, 1), 'sibilant_onset_minus_ours_s': {'n': len(onset), 'median': float(np.median(onset)) if onset else None, 'all': onset}}
json.dump(res, open('res/align_check_mms.json', 'w'), indent=1); print('MMSCHECK', res['mms_median_of_line_medians_ms'], res['sibilant_onset_minus_ours_s']['median'], len(onset))
