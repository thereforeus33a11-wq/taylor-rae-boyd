"""Scan LibriVox readers' own spoken intros/outros for a stated location (and estimate pitch for gender).
venv/bin/python -I intro_scan.py <readers_all.json> <reader ids file> <out.jsonl> <work dir>
For each reader: range-download the first ~37 s and last ~27 s of one solo English section (archive.org tunnel),
transcribe with faster-whisper base.en, keep sentences with 'recording by / read by / recorded in' and flag place words.
Only the reader's published words are used; nothing else about the person is looked up."""
import sys, json, os, re, subprocess, wave
import numpy as np
import parselmouth
from faster_whisper import WhisperModel

SOUTH = re.compile(r'(?i)\b(texas|louisiana|oklahoma|arkansas|mississippi|alabama|georgia|tennessee|kentucky|north carolina|'
                   r'south carolina|carolina|virginia|florida|dallas|houston|austin|san antonio|fort worth|tyler|nacogdoches|'
                   r'beaumont|lubbock|waco|el paso|amarillo|atlanta|savannah|nashville|memphis|knoxville|chattanooga|tulsa|'
                   r'oklahoma city|little rock|fayetteville|new orleans|baton rouge|lafayette|shreveport|birmingham|mobile|'
                   r'montgomery|huntsville|jackson|charleston|charlotte|raleigh|richmond|louisville|lexington|miami|orlando|'
                   r'tampa|jacksonville|ozark|ozarks|appalachia|the south|southern)\b')
LOC = re.compile(r'(?i)(recording by|recorded by|read by|reading by|recorded in|reading from|recording from|in the city of)')


def fetch(url, rng, out):
    u = url.replace('http://www.archive.org', 'https://archive.org').replace('https://www.archive.org', 'https://archive.org')
    r = subprocess.run(['curl', '-s', '-m', '60', '-r', rng, '-o', out, '-w', '%{http_code}', u + '?tunnel=1'], capture_output=True, text=True)
    return r.stdout.strip() in ('200', '206') and os.path.exists(out) and os.path.getsize(out) > 10000


def to_arr(src, wav):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ac', '1', '-ar', '16000', wav], check=True)
    w = wave.open(wav); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768


def main():
    allr = json.load(open(sys.argv[1])); ids = open(sys.argv[2]).read().split(); outp = sys.argv[3]; wd = sys.argv[4]
    os.makedirs(wd, exist_ok=True)
    done = set()
    if os.path.exists(outp):
        for l in open(outp):
            try: done.add(json.loads(l)['id'])
            except Exception: pass
    m = WhisperModel('base.en', device='cpu', compute_type='int8', cpu_threads=4)
    fo = open(outp, 'a')
    for rid in ids:
        if rid in done or rid not in allr or not allr[rid]['best']: continue
        sec = allr[rid]['best'][0]; url = sec[1]
        rec = {'id': rid, 'name': allr[rid]['name'], 'eng_min': allr[rid]['eng_min'], 'url': url, 'project': sec[2], 'title': sec[3]}
        texts = []; f0s = []
        for part, rng in (('head', '0-300000'), ('tail', '-220000')):
            mp = os.path.join(wd, f'{rid}_{part}.mp3'); wv = mp[:-4] + '.wav'
            try:
                if not fetch(url, rng, mp): continue
                a = to_arr(mp, wv)
                segs, _ = m.transcribe(a, beam_size=1, vad_filter=False)
                texts.append(' '.join(s.text.strip() for s in segs))
                if part == 'head':
                    p = parselmouth.Sound(wv).to_pitch(time_step=0.01, pitch_floor=70, pitch_ceiling=450).selected_array['frequency']
                    p = p[p > 0]; f0s = p.tolist()
            except Exception as e:
                rec.setdefault('err', []).append(str(e)[:100])
            finally:
                for f in (mp, wv):
                    if os.path.exists(f): os.remove(f)
        txt = ' | '.join(texts)
        rec['f0'] = round(float(np.median(f0s)), 1) if f0s else None
        rec['loc_sent'] = [x.strip()[:200] for x in re.split(r'(?<=[.!?])\s+', txt) if LOC.search(x)][:4]
        rec['south'] = sorted(set(x.lower() for x in SOUTH.findall(txt)))
        rec['text'] = txt[:1500]
        fo.write(json.dumps(rec) + '\n'); fo.flush()
        print(rid, rec['name'], rec['f0'], rec['south'], rec['loc_sent'][:2], flush=True)


if __name__ == '__main__':
    main()
