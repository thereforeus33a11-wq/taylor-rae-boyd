"""ICSI Meeting Corpus (CC BY 4.0; HF mirror aaronyee/icsi-meeting-corpus): labelled young women, cut lineup samples.
Audio is the per-meeting interaction.wav (16 kHz PCM, a mix of the meeting's microphones), read by exact HTTP byte
ranges for her non-overlapped transcribed segments only. Usage: icsi_extract.py SPK[,SPK] MEETING[,MEETING]"""
import hashlib, io, json, os, re, subprocess, sys, struct
import numpy as np
import parselmouth
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memmeter

O = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/find_other'
B = 'https://huggingface.co/datasets/aaronyee/icsi-meeting-corpus/resolve/main/'
SR = 16000
targets = sys.argv[1].split(',')
meetings = sys.argv[2].split(',')


def curl(url, rng=None):
    cmd = ['curl', '-s', '-L', '-f', '-m', '300', url]
    if rng:
        cmd[1:1] = ['-r', f'{rng[0]}-{rng[1]}']
    return subprocess.run(cmd, capture_output=True, check=True).stdout


def data_offset(url):
    h = curl(url, (0, 8191))
    i = 12
    while i < len(h) - 8:
        cid, n = h[i:i + 4], struct.unpack('<I', h[i + 4:i + 8])[0]
        if cid == b'data':
            return i + 8
        i += 8 + n + (n & 1)
    raise RuntimeError('no data chunk')


def seg_measures(x):
    n = int(0.03 * SR)
    fr = x[:len(x) // n * n].reshape(-1, n)
    db = 10 * np.log10(np.mean(fr ** 2, axis=1) + 1e-12)
    p = parselmouth.Sound(x, SR).to_pitch_ac(time_step=0.01, pitch_floor=100, pitch_ceiling=600)
    f0 = p.selected_array['frequency']; f0 = f0[f0 > 0]
    rng = float(12 * np.log2(np.percentile(f0, 90) / np.percentile(f0, 10))) if len(f0) > 20 else 0.0
    return {'snr_db': round(float(np.percentile(db, 95) - np.percentile(db, 10)), 1), 'f0_range_st': round(rng, 2),
            'f0_med': round(float(np.median(f0)), 1) if len(f0) else None,
            'voiced_frac': round(len(f0) * 0.01 / (len(x) / SR), 2), 'clip': float(np.mean(np.abs(x) > 0.98))}


segs_all = {}
for mt in meetings:
    t = open(f'{O}/meta/icsi_{mt}.mrt', 'rb').read().decode('latin-1')
    segs_all[mt] = [(float(a), float(b), p, re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', x)).strip())
                    for a, b, p, x in re.findall(r'<Segment StartTime="([\d.]+)" EndTime="([\d.]+)" Participant="(\w+)"[^>]*>(.*?)</Segment>', t, re.S)]

m = memmeter.Meter()
namey = re.compile(r"my name|i'm [a-z]+ and|call me", re.I)
for spk in targets:
    segs = []
    tot = 0.0
    for mt in meetings:
        S = segs_all[mt]
        url = B + f'Signals/{mt}/{mt}.interaction.wav'
        off = None
        for a, b, p, txt in S:
            if p != spk:
                continue
            tot += b - a
            if not (1.2 <= b - a <= 15):
                continue
            if any(o[2] != spk and o[0] < b + 0.15 and o[1] > a - 0.15 for o in S):
                continue
            if off is None:
                off = data_offset(url)
            s0 = off + int(a * SR) * 2
            s1 = off + int(b * SR) * 2 - 1
            raw = curl(url, (s0, s1))
            x = np.frombuffer(raw, dtype='<i2').astype(np.float64) / 32768.0
            segs.append({'meeting': mt, 'begin': a, 'end': b, 'text': txt, 'byte_range': [s0, s1],
                         'sha256_bytes': hashlib.sha256(raw).hexdigest(), 'x': x, **seg_measures(x)})
    SX = open(f'{O}/meta/icsi_speakers.xml', encoding='latin-1').read()
    mm = re.search(r'<speaker [^>]*tag="%s"[^>]*>(.*?)</speaker>' % spk, SX, re.S)
    body = mm.group(1) if mm else ''
    g = lambda t: (re.findall(r'<%s[^>]*>([^<]*)</%s>' % (t, t), body) or [None])[0]
    out = {'id': f'icsi_{spk}', 'speaker': spk, 'age_at_collection': g('age'), 'variety': g('variety'), 'region': g('region'),
           'education': g('education'), 'speakers_xml': mm.group(0) if mm else None,
           'meetings': meetings, 'minutes_total_transcribed': round(tot / 60, 1),
           'minutes_clean_nonoverlap': round(sum(len(s['x']) for s in segs) / SR / 60, 1), 'n_segments': len(segs)}
    clean = sorted([s for s in segs if s['clip'] < 0.001 and len(s['x']) / SR >= 2.0], key=lambda s: -s['snr_db'])
    pick, acc = [], 0.0
    for s in clean:
        pick.append(s); acc += len(s['x']) / SR
        if acc >= 90:
            break
    r = m.score(f'icsi_{spk}_meter', memmeter.join([s['x'] for s in pick], SR, 0.25), SR)
    out['meter'] = memmeter.compact(r)
    out['dnn_p_child_max'] = (r.get('dnn') or {}).get('dnn_p_child_max')
    out['meter_input'] = f'{len(pick)} cleanest non-overlapped segments, {acc:.0f} s'
    if out['meter'].get('exclude_candidate'):
        out['excluded'] = 'youth meter POSSIBLE MINOR flag: excluded under the brief; no sample cut'
        print(json.dumps(out), flush=True)
        continue

    def words(s):
        return len(re.findall(r"[A-Za-z']+", s['text']))
    digits = re.compile(r"\b(zero|one|two|three|four|five|six|seven|eight|nine|O_)\b", re.I)

    def is_digit_task(s):  # ICSI meetings end with read digit strings; not conversational
        w = re.findall(r"[A-Za-z_']+", s['text'])
        return 'O_' in s['text'] or (w and sum(bool(digits.fullmatch(t)) for t in w) / len(w) > 0.4)
    pool = [s for s in segs if s['clip'] < 0.001 and 2.0 <= len(s['x']) / SR <= 9.5 and words(s) >= 5
            and s['snr_db'] >= np.percentile([q['snr_db'] for q in segs], 30) and s['voiced_frac'] >= 0.3
            and not namey.search(s['text']) and not is_digit_task(s)]
    pool.sort(key=lambda s: -(s['f0_range_st'] + 0.15 * words(s)))
    samp, acc = [], 0.0
    for s in pool:
        d = len(s['x']) / SR
        if acc + d > 28:
            continue
        samp.append(s); acc += d + 0.35
        if acc >= 23:
            break
    samp.sort(key=lambda s: (s['meeting'], s['begin']))
    y = memmeter.join([s['x'] for s in samp], SR, 0.35)
    y, ln = memmeter.normalise(y, SR, -18.0)
    path = f'{O}/samples/icsi_{spk}.wav'
    h = memmeter.write_wav(path, y, SR)
    rs = m.score(f'icsi_{spk}_sample', y, SR, h)
    out['sample'] = {'path': path, 'sha256': h, 'duration_s': round(len(y) / SR, 2), 'sr': SR, 'loudness': ln,
                     'segments': [{k: s[k] for k in ('meeting', 'begin', 'end', 'text', 'byte_range', 'sha256_bytes',
                                                      'snr_db', 'f0_range_st')} for s in samp],
                     'meter_on_sample': memmeter.compact(rs)}
    if rs.get('exclude_candidate'):
        os.remove(path)
        out['sample']['path'] = None
        out['excluded'] = 'youth meter POSSIBLE MINOR flag on the cut sample: excluded; sample deleted'
    print(json.dumps(out), flush=True)
