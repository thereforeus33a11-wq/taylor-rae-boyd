"""Pick each mood's runtime settings for the phone from mood_test.py's grid, and write them into the voice config.
For every mood and setting: Whisper WER (must stay intelligible) and the meter (liveliness, register, tempo) against
what the same mood sounds like in the training data (out/ds2/takes.tsv). VITS tends to come out flatter than its data,
so the setting that lands closest to the data's own liveliness, register and tempo wins, among those Whisper still
understands. Writes into <config>: "moods": {mood: {sid, noise_scale, length_scale, noise_w}}, and "inference" = sunny's
settings (so the phone, unpatched, already gets the tuned default). Run in qwen-env (faster-whisper, parselmouth).
Usage: python mood_check.py <mood_test out dir> <model.onnx.json> <out/ds2 dir> <test_lines_v2.tsv>"""
import glob, json, math, os, sys
from collections import defaultdict
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moodvoice as mv   # noqa: E402
from faster_whisper import WhisperModel   # noqa: E402

test, cfg_path, ds, lines_path = sys.argv[1:5]
grid = json.load(open(f'{test}/grid.json'))
cfg = json.load(open(cfg_path, encoding='utf-8'))
text = {l.split('\t')[0]: l.rstrip('\n').split('\t')[2] for l in open(lines_path, encoding='utf-8') if l.strip()}
cal = json.load(open(f'{ds}/moods/moods.json'))['_calib']; ref_hz = cal['ref_hz']
# what each mood sounds like in the data Piper learned from (the kept takes)
tgt = defaultdict(lambda: defaultdict(list))
for l in open(f'{ds}/takes.tsv', encoding='utf-8'):
    x = l.rstrip('\n').split('\t')
    if len(x) >= 11 and x[9] == '1':
        for k, v in (('live', x[6]), ('f0', x[7]), ('rate', x[8])):
            if v != 'nan': tgt[x[1]][k].append(float(v))
tgt = {m: {k: float(np.median(v)) for k, v in d.items()} for m, d in tgt.items()}
asr = WhisperModel('large-v3', device='cuda', compute_type='float16')
spk = cfg.get('speaker_id_map') or {}
moods_cfg, report = {}, {}
for mood in grid['moods']:
    rows = []
    for d in sorted(glob.glob(f'{test}/{mood}/n*')):
        ns, ls, nw = (float(p[1:]) for p in os.path.basename(d).split('_'))
        wers, lv, f0, rt = [], [], [], []
        for f in sorted(glob.glob(f'{d}/*.wav')):
            k = os.path.basename(f)[:-4]; a, sr = sf.read(f, dtype='float32')
            segs, _ = asr.transcribe(mv.resample(a, sr, 16000), language='en', beam_size=5)
            wers.append(mv.wer_of(text[k], ' '.join(s.text for s in segs)))
            st = mv.stats_of(mv.resample(a, sr, 22050), 22050, ref_hz)
            if st:
                lv.append(st['live']); f0.append(st['f0_mean_st']); rt.append(st['art_rate'])
        r = {'noise_scale': ns, 'length_scale': ls, 'noise_w': nw, 'wer': float(np.mean(wers)),
             'live': float(np.median(lv)) if lv else float('nan'), 'f0': float(np.median(f0)) if f0 else float('nan'),
             'rate': float(np.median(rt)) if rt else float('nan')}
        t = tgt.get(mood, {})
        r['dist'] = (abs(r['live'] - t.get('live', r['live'])) / 10 + abs(r['f0'] - t.get('f0', r['f0'])) / 1.5
                     + abs(math.log(max(0.5, r['rate']) / max(0.5, t.get('rate', r['rate'])))) / 0.1)
        rows.append(r)
    ok = [r for r in rows if r['wer'] <= 0.08] or sorted(rows, key=lambda r: r['wer'])[:3]
    best = min(ok, key=lambda r: (r['dist'] if np.isfinite(r['dist']) else 99, r['noise_scale']))
    moods_cfg[mood] = {'sid': spk.get(mood) if spk else None, 'noise_scale': best['noise_scale'],
                       'length_scale': best['length_scale'], 'noise_w': best['noise_w']}
    base = next((r for r in rows if r['noise_scale'] == 0.667 and r['noise_w'] == 0.8 and r['length_scale'] == 1.0), None)
    report[mood] = {'chosen': best, 'piper_default': base, 'data': tgt.get(mood)}
    t = tgt.get(mood, {})
    dflt = '' if base is None else f", Piper default {base['live']:.0f}"
    print(f"{mood:<7} sid {moods_cfg[mood]['sid']}  noise {best['noise_scale']} length {best['length_scale']} w {best['noise_w']}"
          f"  | WER {best['wer']:.3f}  liveliness {best['live']:.0f} (data {t.get('live', float('nan')):.0f}{dflt})"
          f"  F0 {best['f0']:+.1f} st (data {t.get('f0', float('nan')):+.1f})  rate {best['rate']:.2f} (data {t.get('rate', float('nan')):.2f})")
cfg['moods'] = moods_cfg
if 'sunny' in moods_cfg:
    s = moods_cfg['sunny']
    cfg['inference'] = {'noise_scale': s['noise_scale'], 'length_scale': s['length_scale'], 'noise_w': s['noise_w']}
json.dump(cfg, open(cfg_path, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
json.dump(report, open(f'{test}/mood_check.json', 'w'), indent=1, default=float)
live = {m: report[m]['chosen']['live'] for m in report}; f0 = [report[m]['chosen']['f0'] for m in report]
rt = [report[m]['chosen']['rate'] for m in report]
print(f'BETWEEN MOODS (phone voice): register SD {np.std(f0):.2f} st, tempo CV {np.std(rt) / np.mean(rt):.2f}, '
      f'liveliness {min(live.values()):.0f}..{max(live.values()):.0f}')
print('MOOD-CHECK-DONE')
