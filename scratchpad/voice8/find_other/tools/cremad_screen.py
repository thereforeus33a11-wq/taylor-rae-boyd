"""CREMA-D: youth-meter screen of the labelled 20-25-year-old women, from the local copy made in voice7 (read only).
Writes JSON lines (one per actor) to stdout."""
import csv, glob, hashlib, json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memmeter

V7 = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_datasets'
WAV = V7 + '/dl/cremad/data/AudioWAV'
demo = list(csv.DictReader(open(V7 + '/meta/cremad_VideoDemographics.csv')))
young = [d for d in demo if d['Sex'] == 'Female' and 20 <= int(d['Age']) <= 25]
m = memmeter.Meter()
for d in young:
    a = d['ActorID']
    files = sorted(glob.glob(f'{WAV}/{a}_*.wav'))
    tot = 0.0
    clips = {}
    for f in files:
        x, sr = sf.read(f, dtype='float64')
        tot += len(x) / sr
        clips[os.path.basename(f)] = (x, sr)
    sel = [k for k in clips if k.split('_')[2] in ('NEU', 'HAP')]
    x = memmeter.join([clips[k][0] for k in sel], 16000, gap_s=0.25)
    r = m.score(f'cremad_{a}_neu_hap', x, 16000)
    c = memmeter.compact(r)
    # liveliness proxy over HAP clips: F0 range (semitones p5-p95) from the meter features
    out = {'id': f'cremad_{a}', 'actor': a, 'age': int(d['Age']), 'race': d['Race'], 'ethnicity': d['Ethnicity'],
           'n_clips': len(files), 'minutes_total': round(tot / 60, 2), 'meter_input': f'{len(sel)} NEU+HAP clips joined',
           'meter': c, 'f0_range_st': (r.get('features') or {}).get('f0_range_st'),
           'dnn_p_child_max': (r.get('dnn') or {}).get('dnn_p_child_max')}
    print(json.dumps(out), flush=True)
