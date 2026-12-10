"""Youth-meter screen of LibriVox readers, streamed: fetch a byte range of one solo section MP3, decode in memory,
write a tiny temp 16 kHz WAV, score with voice8/meter/youth_meter.measure (age model loaded once), delete the temp.
usage: python -I screen.py <readers.json.gz> <jobs.json: [[rid, url, date, start_s], ...]> <out.jsonl> <tmpdir>"""
import sys, os, json, gzip, subprocess, hashlib, time
import concurrent.futures as cf
M = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/voice8/meter'
sys.path.insert(0, M)
import numpy as np
import youth_meter, agemodel

JOBS, OUT, TMP = sys.argv[2], sys.argv[3], sys.argv[4]
DUR = float(os.environ.get('DUR', '45'))
KBPS = 64


def fetch(url, start_s, dur):
    u = url.replace('http://www.archive.org', 'https://archive.org').replace('https://www.archive.org', 'https://archive.org')
    kb = 128 if '128kb' in u else KBPS
    b0 = int(start_s * kb * 125); b1 = int((start_s + dur + 4) * kb * 125)
    r = subprocess.run(['curl', '-s', '-m', '120', '-r', f'{b0}-{b1}', u + '?tunnel=1'], capture_output=True)
    if len(r.stdout) < 20000:
        return None, 'fetch failed'
    d = subprocess.run(['ffmpeg', '-v', 'quiet', '-i', 'pipe:0', '-ac', '1', '-ar', '16000', '-t', str(dur), '-f', 's16le', '-'],
                       input=r.stdout, capture_output=True).stdout
    return d, hashlib.sha256(r.stdout).hexdigest()


def main():
    jobs = json.load(open(JOBS))
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT):
            try: x = json.loads(l); done.add((x['rid'], x['url']))
            except Exception: pass
    jobs = [j for j in jobs if (j[0], j[1]) not in done]
    print('jobs', len(jobs), flush=True)
    model = agemodel.AgeGender(None)
    print('model loaded', flush=True)
    import wave
    with cf.ThreadPoolExecutor(4) as ex:
        futs = [(j, ex.submit(fetch, j[1], j[3], DUR)) for j in jobs]
        for j, f in futs:
            rid, url, date, st = j[:4]
            try:
                pcm, h = f.result()
            except Exception as e:
                pcm, h = None, str(e)[:80]
            rec = {'rid': rid, 'url': url, 'date': date, 'start': st, 'mp3_range_sha256': h}
            if not pcm or len(pcm) < 16000 * 2 * 15:
                rec['error'] = 'no audio'
            else:
                tmp = os.path.join(TMP, f'scr_{rid}_{os.getpid()}_{int(time.time()*1000)}.wav')
                w = wave.open(tmp, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(16000); w.writeframes(pcm); w.close()
                try:
                    r = youth_meter.measure(tmp, model, DUR)
                    km = r.get('key_measures', {})
                    rec.update({'score': r.get('youth_score'), 'verdict': r.get('verdict'), 'age': km.get('dnn_age_years'),
                                'p_child_max': (r.get('dnn') or {}).get('dnn_p_child_max'), 'p_female': (r.get('dnn') or {}).get('dnn_p_female'),
                                'f0': km.get('f0_median'), 'hnr': km.get('hnr_db_central'), 'h1h2': km.get('h1h2_db_central'),
                                'snr': (r.get('quality') or {}).get('snr_db'), 'minor': r.get('exclude_candidate'),
                                'flags': [x[:40] for x in r.get('flags', [])]})
                except Exception as e:
                    rec['error'] = str(e)[:120]
                finally:
                    if os.path.exists(tmp): os.remove(tmp)
            with open(OUT, 'a') as o:
                o.write(json.dumps(rec) + '\n')


main()
