"""AMI (edinburghcstr/ami, ihm config, CC BY 4.0): screen labelled young women and cut lineup samples.

For each target speaker:
  1. candidate segments = her transcribed segments of 1.2-15 s that no other speaker's segment overlaps (+-0.3 s);
  2. stream only the parquet row groups that hold most of those segments (HTTP ranges, in RAM);
  3. per-segment measures (level, noise floor, F0 range); youth meter on ~90 s of her cleanest segments;
  4. sample: her liveliest clean segments joined to 22-28 s, -18 LUFS, 16 kHz mono (source rate).
Usage: ami_extract.py SPK[,SPK...] [--samples]   (JSON lines to stdout)
"""
import io, json, os, re, sys, hashlib
import numpy as np, soundfile as sf, fsspec, pyarrow.parquet as pq
import parselmouth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memmeter

O = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_other'
BASE = 'https://huggingface.co/datasets/edinburghcstr/ami/resolve/main/'
SR = 16000
targets = sys.argv[1].split(',')
make_samples = '--samples' in sys.argv

# ---- participants metadata ----
X = open(O + '/meta/ami_participants.xml', encoding='latin-1').read()
P = {}
for mm in re.finditer(r'<participant ([^>]*)>(.*?)</participant>', X, re.S):
    a = dict(re.findall(r'([\w:]+)="([^"]*)"', mm.group(1)))
    a['region'] = re.findall(r'region="([^"]*)"', mm.group(2))
    a['xml'] = mm.group(0)
    P[a['nite:id']] = a

# ---- index ----
rows = []          # (file, idx, meeting, spk, b, e, audio_id)
rg_of = {}         # file -> cumulative row-group starts
sha_of = {}
for l in open(O + '/work/ami_index.jsonl'):
    r = json.loads(l)
    if 'rows_detail' not in r:
        continue
    rg_of[r['file']] = np.cumsum([0] + r['row_groups'])
    sha_of[r['file']] = r.get('sha256_lfs')
    for i, mid, spk, b, e, aid in r['rows_detail']:
        rows.append((r['file'], i, mid, spk, b, e, aid))
seen = set(); uniq = []
for t in rows:
    if t[6] in seen:
        continue
    seen.add(t[6]); uniq.append(t)
by_meet = {}
for t in uniq:
    by_meet.setdefault(t[2], []).append(t)

fs = fsspec.filesystem('http', client_kwargs={'trust_env': True})
_pf = {}


def pfile(f):
    if f not in _pf:
        _pf[f] = pq.ParquetFile(fs.open(BASE + f, 'rb', block_size=1 << 22))
    return _pf[f]


def rg_index(f, i):
    return int(np.searchsorted(rg_of[f], i, side='right') - 1)


def seg_measures(x):
    n = int(0.03 * SR)
    fr = x[:len(x) // n * n].reshape(-1, n)
    db = 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-12)
    snd = parselmouth.Sound(x, SR)
    p = snd.to_pitch_ac(time_step=0.01, pitch_floor=100, pitch_ceiling=600)
    f0 = p.selected_array['frequency']; f0 = f0[f0 > 0]
    rng = float(12 * np.log2(np.percentile(f0, 90) / np.percentile(f0, 10))) if len(f0) > 20 else 0.0
    return {'level_db': round(float(np.percentile(db, 95)), 1), 'floor_db': round(float(np.percentile(db, 10)), 1),
            'snr_db': round(float(np.percentile(db, 95) - np.percentile(db, 10)), 1),
            'f0_med': round(float(np.median(f0)), 1) if len(f0) else None, 'f0_range_st': round(rng, 2),
            'voiced_frac': round(len(f0) * 0.01 / (len(x) / SR), 2), 'clip': float(np.mean(np.abs(x) > 0.98))}


m = memmeter.Meter()
for spk in targets:
    meets = sorted({t[2] for t in uniq if t[3] == spk})
    cands = []
    total = 0.0
    for mid in meets:
        segs = by_meet[mid]
        others = [(t[4], t[5]) for t in segs if t[3] != spk]
        for t in segs:
            if t[3] != spk:
                continue
            total += t[5] - t[4]
            d = t[5] - t[4]
            if not (1.2 <= d <= 15):
                continue
            if any(ob < t[5] + 0.3 and oe > t[4] - 0.3 for ob, oe in others):
                continue
            cands.append(t)
    # choose row groups with the most candidate seconds
    from collections import defaultdict
    rgsec = defaultdict(float)
    for t in cands:
        rgsec[(t[0], rg_index(t[0], t[1]))] += t[5] - t[4]
    chosen, acc = [], 0.0
    for k, s in sorted(rgsec.items(), key=lambda kv: -kv[1]):
        chosen.append(k); acc += s
        if acc >= 240 or len(chosen) >= 8:
            break
    want = {t[6]: t for t in cands if (t[0], rg_index(t[0], t[1])) in set(chosen)}
    segs = []
    for f, g in chosen:
        tb = pfile(f).read_row_group(g, columns=['audio_id', 'audio', 'text'])
        d = tb.to_pydict()
        for aid, au, txt in zip(d['audio_id'], d['audio'], d['text']):
            if aid not in want:
                continue
            b = au['bytes']
            x, sr = sf.read(io.BytesIO(b), dtype='float64')
            if x.ndim > 1:
                x = x.mean(axis=1)
            if sr != SR:
                x = memmeter.resample(x, sr, SR)
            t = want[aid]
            meas = seg_measures(x)
            segs.append({'audio_id': aid, 'file': f, 'row_group': g, 'meeting': t[2], 'begin': t[4], 'end': t[5],
                         'text': txt, 'sha256_segment_bytes': hashlib.sha256(b).hexdigest(), 'x': x, **meas})
    a = P.get(spk, {})
    out = {'id': f'ami_{spk}', 'speaker': spk, 'age_at_collection': a.get('age_at_collection'), 'sex': a.get('sex'),
           'native_language': a.get('native_language'), 'region': a.get('region'), 'meetings': meets,
           'minutes_total_transcribed': round(total / 60, 1),
           'minutes_clean_nonoverlap': round(sum(t[5] - t[4] for t in cands) / 60, 1),
           'n_segments_loaded': len(segs), 'participants_xml': a.get('xml')}
    if not segs:
        out['error'] = 'no segments loaded'
        print(json.dumps(out), flush=True)
        continue
    # meter on ~90 s of her cleanest segments (by SNR), excluding very short ones
    clean = sorted([s for s in segs if s['clip'] < 0.001 and (s['end'] - s['begin']) >= 2.0], key=lambda s: -s['snr_db'])
    pick, acc = [], 0.0
    for s in clean:
        pick.append(s); acc += len(s['x']) / SR
        if acc >= 90:
            break
    r = m.score(f'ami_{spk}_meter', memmeter.join([s['x'] for s in pick], SR, 0.25), SR)
    out['meter'] = memmeter.compact(r)
    out['dnn_p_child_max'] = (r.get('dnn') or {}).get('dnn_p_child_max')
    out['meter_input'] = f'{len(pick)} cleanest non-overlapped segments, {acc:.0f} s'
    out['seg_snr_median'] = float(np.median([s['snr_db'] for s in segs]))
    if make_samples and out['meter'].get('exclude_candidate'):
        out['sample'] = None
        out['excluded'] = 'youth meter POSSIBLE MINOR flag on her clean speech: excluded under the brief; no sample cut'
    elif make_samples:
        # liveliest clean segments: wide F0 range, >= 4 words, good SNR, 2-9 s
        def words(s):
            return len(re.findall(r"[A-Za-z']+", s['text'] or ''))
        # privacy: skip the round of introductions (first 5 min of meeting "a") and any line that gives a name
        namey = re.compile(r"MY NAME|I'M [A-Z]+ AND|I AM [A-Z]+ AND|CALL ME|THIS IS [A-Z]+ (SPEAKING|HERE)")
        pool = [s for s in segs if s['clip'] < 0.001 and 2.0 <= len(s['x']) / SR <= 9.5 and words(s) >= 5
                and s['snr_db'] >= np.percentile([q['snr_db'] for q in segs], 40) and s['voiced_frac'] >= 0.3
                and not (s['meeting'].endswith('a') and s['begin'] < 300) and not namey.search(s['text'] or '')]
        pool.sort(key=lambda s: -(s['f0_range_st'] + 0.15 * words(s)))
        samp, acc = [], 0.0
        for s in pool:
            dur = len(s['x']) / SR
            if acc + dur > 28:
                continue
            samp.append(s); acc += dur + 0.3
            if acc >= 23:
                break
        samp.sort(key=lambda s: (s['meeting'], s['begin']))
        y = memmeter.join([s['x'] for s in samp], SR, 0.35)
        y, ln = memmeter.normalise(y, SR, -18.0)
        path = f'{O}/samples/ami_{spk}.wav'
        h = memmeter.write_wav(path, y, SR)
        rs = m.score(f'ami_{spk}_sample', y, SR, h)
        out['sample'] = {'path': path, 'sha256': h, 'duration_s': round(len(y) / SR, 2), 'sr': SR, 'loudness': ln,
                         'segments': [{k: s[k] for k in ('audio_id', 'file', 'row_group', 'meeting', 'begin', 'end', 'text',
                                                          'sha256_segment_bytes', 'snr_db', 'f0_range_st')} for s in samp],
                         'meter_on_sample': memmeter.compact(rs)}
        if rs.get('exclude_candidate'):
            os.remove(path)
            out['sample']['path'] = None
            out['excluded'] = 'youth meter POSSIBLE MINOR flag on the cut sample: excluded under the brief; sample deleted'
    print(json.dumps(out), flush=True)
