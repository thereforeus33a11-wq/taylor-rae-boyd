"""F0 statistics (Praat autocorrelation pitch, 10 ms). Usage:
  run10.sh help tools/f0stats.py her            -> data/her_f0.json (each mood ref + per mood + all 69 clips)
  run10.sh help tools/f0stats.py files OUT.json floor ceil f1.wav f2.wav ...
Per clip: mean/median/p5/p95/p10/p90 Hz, ranges in semitones, sd in semitones, voiced fraction; 'modal' repeats them without
frames below 0.6 x median (creak/vocal fry or octave-down errors), whose share is low_frames_frac."""
import glob, json, os, sys
import numpy as np, parselmouth


def f0(p, floor, ceil):
    s = parselmouth.Sound(p)
    pt = s.to_pitch_ac(time_step=0.01, pitch_floor=floor, pitch_ceiling=ceil)
    f = pt.selected_array['frequency']; return f[f > 0], len(f)


def stats(f, n=None):
    if len(f) == 0: return {'voiced_frames': 0}
    st = 12 * np.log2(f / np.median(f))
    d = {'mean_hz': round(float(f.mean()), 1), 'median_hz': round(float(np.median(f)), 1),
         'p5_hz': round(float(np.percentile(f, 5)), 1), 'p95_hz': round(float(np.percentile(f, 95)), 1),
         'range_p5_p95_st': round(float(12 * np.log2(np.percentile(f, 95) / np.percentile(f, 5))), 2),
         'sd_st': round(float(st.std()), 2), 'voiced_frames': int(len(f)),
         'p10_hz': round(float(np.percentile(f, 10)), 1), 'p90_hz': round(float(np.percentile(f, 90)), 1),
         'range_p10_p90_st': round(float(12 * np.log2(np.percentile(f, 90) / np.percentile(f, 10))), 2)}
    low = f < 0.6 * np.median(f)          # creak/fry or octave-down frames
    m = f[~low]
    d['low_frames_frac'] = round(float(low.mean()), 3)
    if len(m) > 10:
        d['modal'] = {'mean_hz': round(float(m.mean()), 1), 'median_hz': round(float(np.median(m)), 1),
                      'p5_hz': round(float(np.percentile(m, 5)), 1), 'p95_hz': round(float(np.percentile(m, 95)), 1),
                      'range_p5_p95_st': round(float(12 * np.log2(np.percentile(m, 95) / np.percentile(m, 5))), 2),
                      'sd_st': round(float((12 * np.log2(m / np.median(m))).std()), 2)}
    if n: d['voiced_frac'] = round(len(f) / n, 3)
    return d


if sys.argv[1] == 'her':
    V9 = '/workspace/taylor/voice9/data'
    man = json.load(open(f'{V9}/refs_manifest.json'))
    clips = man['clips'] if isinstance(man, dict) else man
    out = {'method': 'Praat to_pitch_ac, 10 ms, floor 75 Hz, ceiling 600 Hz; ranges are p5-p95', 'refs': {}, 'by_mood': {}}
    pool = {}
    for c in clips:
        p = c.get('file_pod') or f"{V9}/refs/{c['id']}.wav"
        f, n = f0(p, 75, 600); out['refs'][c['id']] = {'mood': c['mood'], 'dur_s': c.get('dur_s'), **stats(f, n)}
        pool.setdefault(c['mood'], []).append(f)
    for m, fs in pool.items(): out['by_mood'][m] = {'n_refs': len(fs), **stats(np.concatenate(fs))}
    allf = [f0(p, 75, 600)[0] for p in sorted(glob.glob(f'{V9}/wavs/*.wav'))]
    out['all_69_clips'] = {'n_clips': len(allf), **stats(np.concatenate(allf))}
    out['all_refs'] = {'n_refs': len(clips), **stats(np.concatenate([np.concatenate(v) for v in pool.values()]))}
    json.dump(out, open('/workspace/taylor/voice10/data/her_f0.json', 'w'), indent=1)
    print(json.dumps({k: out[k] for k in ('by_mood', 'all_69_clips', 'all_refs')}, indent=1))
else:
    OUT, fl, ce = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    out = {'method': f'Praat to_pitch_ac, 10 ms, floor {fl} Hz, ceiling {ce} Hz', 'clips': {}}
    fs = []
    for p in sys.argv[5:]:
        f, n = f0(p, fl, ce); fs.append(f); out['clips'][os.path.basename(p)] = stats(f, n)
    out['pooled'] = {'n_clips': len(fs), **stats(np.concatenate(fs))}
    json.dump(out, open(OUT, 'w'), indent=1); print(json.dumps(out['pooled']))
