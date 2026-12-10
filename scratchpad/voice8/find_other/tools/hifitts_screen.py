"""HiFi-TTS (CC BY 4.0): youth-meter screen of its 6 female readers from the local voice7 copy (read only).
No speaker has age metadata, so none can be a candidate under the brief; this records how they measure."""
import glob, json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memmeter

A = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_datasets/dl/hifitts/audio'
meta = json.load(open(A + '/meta.json'))
m = memmeter.Meter()
for spk in ['92', '8051', '9136', '11614', '11697', '12787']:
    files = sorted(glob.glob(f'{A}/{spk}/*.flac'))
    segs, acc = [], 0.0
    for f in files:
        x, sr = sf.read(f, dtype='float64')
        if x.ndim > 1:
            x = x.mean(axis=1)
        segs.append(memmeter.resample(x, sr, 16000)); acc += len(x) / sr
        if acc >= 90:
            break
    r = m.score(f'hifitts_{spk}', memmeter.join(segs, 16000, 0.25), 16000)
    print(json.dumps({'id': f'hifitts_{spk}', 'speaker': spk, 'meter_input_s': round(acc, 1), 'n_files_local': len(files),
                      'meter': memmeter.compact(r), 'dnn_p_child_max': (r.get('dnn') or {}).get('dnn_p_child_max')}), flush=True)
