"""Blind SOURCE-SCREENING judge for candidate source recordings (real speech of unknown text).
Usage: python screen_judge.py <key.json: id -> {"wav": path}> <out.json>   (env REPS default 1, MAXS default 45 s)
The judge is told nothing about where the clip came from. Per clip and model it returns accent, Southern/East-Texas
believability, gender, age, liveliness, natural-talking, expressiveness, recording quality and a famous-person check.
Stops on HTTP 402 without retrying."""
import json, sys, os, shutil, tempfile
import concurrent.futures as cf
from vjudge_common import MODELS, OutOfCredit, audio_b64, ask, num, yes, famous, avg

REPS = int(os.environ.get('REPS', '1'))
MAXS = float(os.environ.get('MAXS', '45'))
PROMPT = """You are a casting director and dialect coach. Listen to this recording of one speaker and describe the VOICE honestly and strictly. Report what you actually hear.

Answer:
- transcript_start: the first ten or so words you hear.
- speakers: how many different people speak in the clip (number).
- gender: female, male or unclear.
- age: your estimate of the main speaker's age in years.
- accent_heard: one short phrase naming the accent (a US region such as East Texas, Deep South, Appalachian; General American; another country; mixed; put-on...).
- southern_us: 1-10, how clearly Southern US the accent is (1 = not at all, 10 = unmistakably Southern).
- native_rural_texan: 1-10, how believable the speaker is, to a local's ear, as someone born and raised in rural East Texas (1 = clearly not, 10 = unmistakably).
- put_on: yes or no (the accent sounds fake, exaggerated or performed).
- liveliness: 1-10 (1 = flat, monotone, no life; 10 = vivid, varied, full of life).
- natural_talking: 1-10 (1 = stiff reading or robotic; 10 = sounds exactly like a real person talking spontaneously).
- expressiveness: 1-10, how much real emotion the voice carries.
- recording_quality: 1-10 (noise, echo, distortion, muffled mic: 1 = unusable, 10 = studio clean).
- voice_description: one sentence on the timbre (pitch, brightness, rasp, breathiness, warmth).
- girlish: yes or no (little-girl, childlike or giggly). breathy: yes or no. 
- famous_person: does the voice sound like a specific famous person? Their name, or "none".

Reply with JSON only:
{"transcript_start":"...","speakers":1,"gender":"female|male|unclear","age":0,"accent_heard":"...","southern_us":1-10,"native_rural_texan":1-10,"put_on":"yes|no","liveliness":1-10,"natural_talking":1-10,"expressiveness":1-10,"recording_quality":1-10,"voice_description":"...","girlish":"yes|no","breathy":"yes|no","famous_person":"name or none"}"""

KEYS = ['southern_us', 'native_rural_texan', 'liveliness', 'natural_talking', 'expressiveness', 'recording_quality']


def check(x):
    return all(num(x, k) for k in KEYS)


def summary(res, vid):
    xs = [x for k, x in res.items() if k.startswith(vid + '|') and not k.endswith('|summary') and 'error' not in x]
    if not xs: return {'n': 0}
    s = {'n': len(xs)}
    for k in KEYS: s[k] = avg(xs, k)
    s.update({'gender': [x.get('gender') for x in xs], 'age': [x.get('age') for x in xs],
              'speakers': [x.get('speakers') for x in xs], 'accent_heard': [x.get('accent_heard') for x in xs],
              'put_on_yes': sum(yes(x.get('put_on')) for x in xs), 'girlish_yes': sum(yes(x.get('girlish')) for x in xs),
              'breathy_yes': sum(yes(x.get('breathy')) for x in xs), 'famous': famous(xs),
              'voice': [x.get('voice_description') for x in xs][:3]})
    return s


if __name__ == '__main__':
    KEY, OUT = sys.argv[1], sys.argv[2]
    key = json.load(open(KEY))
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    tmp = tempfile.mkdtemp(prefix='sjudge_', dir=os.path.dirname(os.path.abspath(OUT)))
    stop = False
    try:
        jobs = {}
        with cf.ThreadPoolExecutor(6) as ex:
            for vid, d in key.items():
                b64 = audio_b64(d['wav'], tmp, vid, MAXS)
                for m in MODELS:
                    for rep in range(REPS):
                        k = f'{vid}|{m}|{rep}'
                        if k in res and 'error' not in res[k]: continue
                        jobs[k] = ex.submit(ask, m, PROMPT, b64, check)
            for k, f in jobs.items():
                try: res[k] = f.result()
                except OutOfCredit as e:
                    res[k] = {'error': str(e)}; stop = True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for vid in key:
        res[f'{vid}|summary'] = summary(res, vid)
        print(vid, json.dumps(res[f'{vid}|summary'], ensure_ascii=False))
    json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
    if stop: print('STOP: out of Venice credit (HTTP 402)'); sys.exit(2)
