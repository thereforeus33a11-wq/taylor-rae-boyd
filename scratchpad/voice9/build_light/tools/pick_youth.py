"""pick_youth.py VID: per line, among takes with WER <= 0.15 (prosody-ok first), pick the take the youth meter scores
youngest (no possible-minor flag allowed; if no take is prosody-ok, the take nearest the 165-280 Hz window first); write res/pick_youth_<VID>.json and rebuild VID/ (l01..l10 + montage)."""
import json, os, re, sys, numpy as np, soundfile as sf
S = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice9/build_light'
vid = sys.argv[1]
sc = json.load(open(f'{S}/res/screen_{vid}.json'))
met = {}
for l in open(f'{S}/takes24/{vid}.meter.jsonl'):
    d = json.loads(l); met[os.path.basename(d['file'])] = d
rows, pick = {}, {}
for i, ms in sc['takes'].items():
    cands = []
    for m in ms:
        b = os.path.basename(m['file']); y = met[b]
        cands.append({'take': b, 'wer': m['wer'], 'prosody_ok': m['prosody_ok'], 'f0_median': m['f0_median'], 'f0_range_st': m['f0_range_st'],
                      'youth': y['youth_score'], 'verdict': y['verdict'], 'age': y['key_measures']['dnn_age_years'],
                      'p_child_max': y['dnn'].get('dnn_p_child_max'), 'minor_flag': y['exclude_candidate'], 'asr': m['asr']})
    ok = [c for c in cands if c['wer'] <= 0.15 and not c['minor_flag']] or cands
    ok.sort(key=lambda c: (not c['prosody_ok'], round((max(0, c['f0_median'] - 280) + max(0, 165 - c['f0_median'])) / 25), -c['youth'], c['wer']))
    rows[i] = cands; pick[i] = ok[0]
    print(i, [(c['take'], c['wer'], c['youth'], c['age'], c['prosody_ok']) for c in cands], '->', ok[0]['take'])
out = f'{S}/{vid}'; mont = []
for i in sorted(pick, key=int):
    w, sr = sf.read(f"{S}/takes24/{vid}/{pick[i]['take']}", dtype='float32')
    sf.write(f'{out}/l{int(i) + 1:02d}.wav', w, sr, subtype='PCM_16'); mont += [w, np.zeros(int(0.6 * sr), np.float32)]
sf.write(f'{out}/montage_all10.wav', np.concatenate(mont[:-1]), sr, subtype='PCM_16')
json.dump({'rule': __doc__, 'candidates': rows, 'pick': pick}, open(f'{S}/res/pick_youth_{vid}.json', 'w'), indent=1)
print('picked', {i: p['take'] for i, p in pick.items()})
