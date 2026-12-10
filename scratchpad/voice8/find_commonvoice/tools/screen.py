"""Quick youth / rasp / liveliness screen of pool speakers, all in RAM (no audio written to disk).
python -I -B screen.py <pool.json> <out.jsonl> <worker> <nworkers>
Per speaker: read the richest GLOBE_V2 row group(s) until >= 40 clips, measure every clip (cvlib.feats), aggregate,
and run the DNN age estimate (agemodel, measurement only) on ~64 s of her clips joined with short gaps."""
import sys, os, json, time
import numpy as np
from scipy.signal import resample_poly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cvlib, agemodel

pool = json.load(open(sys.argv[1]))['pool']; OUT = sys.argv[2]; W, NW = int(sys.argv[3]), int(sys.argv[4])
idx = json.load(open(cvlib.IDX))
done = set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['spk'])
todo = [p for i, p in enumerate(pool) if i % NW == W and p['spk'] not in done]
t0 = time.time(); m = agemodel.AgeGender(); print('weights', round(time.time() - t0, 1), 's; todo', len(todo), flush=True)
for p in todo:
    s = p['spk']; t = time.time()
    try:
        keys = cvlib.row_groups(idx[s])
        clips = []
        for k in keys:
            clips += cvlib.fetch_rows(s, [k])
            if len(clips) >= 40: break
        rows, sig16 = [], []
        for c in clips[:60]:
            x, sr = cvlib.decode(c['bytes'])
            f = cvlib.feats(x, sr)
            c['sr'] = sr
            if f:
                rows.append(f); c['f'] = f
            if sum(len(z) for z in sig16) < 16000 * 64:
                y = resample_poly(x, 2, 3) if sr == 24000 else resample_poly(x, 16000, sr)
                sig16 += [y, np.zeros(3200)]
        agg = cvlib.aggregate(rows)
        d = agemodel.estimate(m, np.concatenate(sig16))
        rec = {'spk': s, **{k: p[k] for k in ('minutes', 'accent', 'age', 'gender', 'n_clips')}, 'sr': clips[0]['sr'],
               **agg, **d,
               'clips': [[c['shard'][-24:-8], c['row'], c['duration'], c['sha256'][:16], c['transcript']] +
                         ([round(c['f'][k], 2) for k in ('f0_med', 'f0_range_st', 'f0_vel', 'hnr', 'snr_db')] if 'f' in c else [])
                         for c in clips],
               'secs_taken': round(time.time() - t, 1)}
    except Exception as e:
        rec = {'spk': s, 'error': repr(e)[:300]}
    line = json.dumps(rec, separators=(',', ':')) + '\n'
    for a in range(60):
        try:
            with open(OUT, 'a') as fo: fo.write(line)
            break
        except OSError:
            time.sleep(20)
    print(s, rec.get('dnn_age_years'), rec.get('f0_med'), rec.get('hnr'), rec.get('error', ''), rec.get('secs_taken'), flush=True)
