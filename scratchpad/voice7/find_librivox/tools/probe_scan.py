"""Batch pre-filter: pitch (gender) then PRICE-glide probe on ~5 min of one solo section per reader.
venv/bin/python -I probe_scan.py <readers_all.json> <ids file> <out.jsonl> <work dir>
Only used to choose which readers go to the paid blind judge. Calibration (10 judged readers): judged Southern readers had
median dF2 -25..150 Hz, judged General American readers 197..287 Hz."""
import sys, json, os, re, subprocess, wave
import numpy as np
import parselmouth
from faster_whisper import WhisperModel
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from price_probe import PRICE_VOICED


def fetch(url, rng, out):
    u = url.replace('http://www.archive.org', 'https://archive.org').replace('https://www.archive.org', 'https://archive.org')
    r = subprocess.run(['curl', '-s', '-m', '120', '-r', rng, '-o', out, '-w', '%{http_code}', u + '?tunnel=1'], capture_output=True, text=True)
    return r.stdout.strip() in ('200', '206') and os.path.exists(out) and os.path.getsize(out) > 10000


def wav_of(src, wav):
    subprocess.run(['ffmpeg', '-v', 'quiet', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)


def f0_median(wav):
    p = parselmouth.Sound(wav).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array['frequency']
    p = p[p > 0]
    return float(np.median(p)) if len(p) > 200 else None


def probe(m, wav):
    w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, beam_size=1, word_timestamps=True, vad_filter=False)
    words = [(re.sub(r"[^a-z']", '', x.word.lower()), x.start, x.end) for s in segs for x in s.words]
    snd = parselmouth.Sound(wav)
    fm = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=5500)
    pitch = snd.to_pitch(time_step=0.005, pitch_floor=120, pitch_ceiling=450)
    d = []
    for wd, s, e in words:
        if wd not in PRICE_VOICED or e - s < 0.08 or e - s > 0.8: continue
        ts = np.arange(s, e, 0.005)
        f1 = np.array([fm.get_value_at_time(1, t) for t in ts]); f2 = np.array([fm.get_value_at_time(2, t) for t in ts])
        f0 = np.array([pitch.get_value_at_time(t) for t in ts])
        idx = np.where(~np.isnan(f0) & ~np.isnan(f2) & ~np.isnan(f1))[0]
        if len(idx) < 8: continue
        v1, v2 = f1[idx], f2[idx]
        k = int(np.argmax(v1[: max(2, int(0.7 * len(idx)))]))
        nuc2 = float(np.median(v2[max(0, k - 2): k + 3])); nuc1 = float(np.median(v1[max(0, k - 2): k + 3]))
        if len(v2[k + 1:]) < 4 or nuc1 < 550: continue
        d.append(float(np.percentile(v2[k + 1:], 85) - nuc2))
    text = ' '.join(x[0] for x in words)
    return d, len(words), text


def main():
    allr = json.load(open(sys.argv[1])); ids = open(sys.argv[2]).read().split(); outp = sys.argv[3]; wd = sys.argv[4]
    os.makedirs(wd, exist_ok=True)
    done = set()
    if os.path.exists(outp):
        for l in open(outp):
            try: done.add(json.loads(l)['id'])
            except Exception: pass
    m = None
    fo = open(outp, 'a')
    for rid in ids:
        if rid in done or rid not in allr or not allr[rid]['best']: continue
        sec = allr[rid]['best'][0]; url = sec[1]
        rec = {'id': rid, 'name': allr[rid]['name'], 'eng_min': allr[rid]['eng_min'], 'url': url, 'project': sec[2], 'title': sec[3]}
        mp = os.path.join(wd, f'{rid}.mp3'); wv = mp[:-4] + '.wav'
        try:
            if fetch(url, '960000-3360000', mp):  # about minute 2 to minute 7 of a 64 kbps file
                wav_of(mp, wv)
                rec['f0'] = f0_median(wv)
                if rec['f0'] and rec['f0'] >= 165:
                    if m is None: m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4)
                    d, nw, text = probe(m, wv)
                    rec.update({'n': len(d), 'median_dF2': round(float(np.median(d)), 1) if d else None, 'n_words': nw, 'text': text[:300]})
            else:
                rec['err'] = 'download'
        except Exception as e:
            rec['err'] = str(e)[:120]
        finally:
            for f in (mp, wv):
                if os.path.exists(f): os.remove(f)
        fo.write(json.dumps(rec) + '\n'); fo.flush()
        print(rid, rec['name'], rec.get('f0'), rec.get('median_dF2'), rec.get('n'), flush=True)


if __name__ == '__main__':
    main()
