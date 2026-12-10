"""CREMA-D: cut a lineup sample (happy lines first, then neutral; distinct sentences, unclipped) for given actors.
Usage: cremad_sample.py ACTOR[,ACTOR]   (JSON lines to stdout)"""
import glob, hashlib, json, os, sys
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memmeter

O = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_other'
WAV = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice7/find_datasets/dl/cremad/data/AudioWAV'
SENT = {'IEO': "It's eleven o'clock", 'TIE': 'That is exactly what happened', 'IOM': "I'm on my way to the meeting",
        'IWW': 'I wonder what this is about', 'TAI': 'The airplane is almost full', 'MTI': 'Maybe tomorrow it will be cold',
        'IWL': 'I would like a new alarm clock', 'ITH': "I think I have a doctor's appointment", 'DFA': "Don't forget a jacket",
        'ITS': "I think I've seen this before", 'TSI': 'The surface is slick', 'WSI': "We'll stop in a couple of minutes"}
m = memmeter.Meter()
for a in sys.argv[1].split(','):
    clips = []
    for f in sorted(glob.glob(f'{WAV}/{a}_*.wav')):
        s, e, lvl = os.path.basename(f)[:-4].split('_')[1:]
        x, sr = sf.read(f, dtype='float64')
        raw = open(f, 'rb').read()
        clips.append({'file': os.path.basename(f), 'sentence': s, 'emotion': e, 'level': lvl, 'x': x, 'sr': sr,
                      'sha256': hashlib.sha256(raw).hexdigest(), 'clip': float(np.mean(np.abs(x) > 0.98))})
    order = {'HAP': 0, 'NEU': 1}
    pool = sorted([c for c in clips if c['emotion'] in order and c['clip'] < 0.001 and c['sentence'] != 'IEO'],
                  key=lambda c: (order[c['emotion']], c['sentence']))
    used, samp, acc = set(), [], 0.0
    for c in pool:
        if c['sentence'] in used:
            continue
        d = len(c['x']) / c['sr']
        if acc + d > 27:
            continue
        samp.append(c); used.add(c['sentence']); acc += d + 0.4
        if acc >= 22:
            break
    sr = samp[0]['sr']
    y = memmeter.join([c['x'] for c in samp], sr, 0.4)
    y, ln = memmeter.normalise(y, sr, -18.0)
    path = f'{O}/samples/cremad_{a}.wav'
    h = memmeter.write_wav(path, y, sr)
    rs = m.score(f'cremad_{a}_sample', y, sr, h)
    out = {'id': f'cremad_{a}', 'sample': {'path': path, 'sha256': h, 'duration_s': round(len(y) / sr, 2), 'sr': sr,
           'loudness': ln, 'clips': [{k: c[k] for k in ('file', 'sentence', 'emotion', 'level', 'sha256')} | {'text': SENT[c['sentence']]}
                                     for c in samp], 'meter_on_sample': memmeter.compact(rs)}}
    if rs.get('exclude_candidate'):
        os.remove(path); out['sample']['path'] = None; out['excluded'] = 'POSSIBLE MINOR flag on sample; deleted'
    print(json.dumps(out), flush=True)
