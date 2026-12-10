"""BLIND emotion judge for generated Taylor lines.
Usage: python emotion_judge.py <key.json: id -> {"wav": path, "text": exact words, "mood": intended mood}> <out.json>  (env REPS default 1)
The judge hears the clip and is told the words but NEVER the intended mood. Scoring against "mood" happens here.
Moods/labels: happy, amused/laughing, teasing, annoyed, angry, sad, tender/caring, tired, excited, neutral.
Stops on HTTP 402 without retrying."""
import json, sys, os, shutil, tempfile
import concurrent.futures as cf
from vjudge_common import MODELS, OutOfCredit, audio_b64, ask, num, yes, famous, avg

REPS = int(os.environ.get('REPS', '1'))
LABELS = ['happy', 'amused/laughing', 'teasing', 'annoyed', 'angry', 'sad', 'tender/caring', 'tired', 'excited', 'neutral']
PROMPT = """Listen to this short clip of a young woman speaking. The words are: "{text}"
Judge HOW she says it (the voice, not the words). Be strict and honest.

Answer:
- emotion: the ONE feeling you hear most, from exactly this list: happy, amused/laughing, teasing, annoyed, angry, sad, tender/caring, tired, excited, neutral.
- second_emotion: another feeling you also hear, from the same list, or "none".
- intensity: 1-10, how strongly the feeling comes through.
- liveliness: 1-10 (1 = flat, monotone, no life; 10 = vivid and varied).
- real_person: 1-10 (1 = a reader or robot; 10 = exactly like a real person talking in the moment).
- naturalness: 1-10, audio naturalness (1 = synthetic artifacts, warble, robotic; 10 = indistinguishable from a real recording).
- age: your estimate of her age in years.
- accent_heard: one short phrase.
- girlish: yes or no. breathy: yes or no. cartoon: yes or no (exaggerated, put-on).
- famous_person: does the voice sound like a specific famous person? Their name, or "none".

Reply with JSON only:
{{"emotion":"...","second_emotion":"...","intensity":1-10,"liveliness":1-10,"real_person":1-10,"naturalness":1-10,"age":0,"accent_heard":"...","girlish":"yes|no","breathy":"yes|no","cartoon":"yes|no","famous_person":"name or none"}}"""

# near-equivalents count as half-right
NEAR = {'happy': {'excited', 'amused/laughing'}, 'excited': {'happy'}, 'amused/laughing': {'teasing', 'happy'},
        'teasing': {'amused/laughing'}, 'annoyed': {'angry'}, 'angry': {'annoyed'}, 'sad': {'tender/caring', 'tired'},
        'tender/caring': {'sad'}, 'tired': {'sad', 'neutral'}, 'neutral': {'tired'}}


def norm(lbl):
    l = str(lbl).strip().lower()
    for L in LABELS:
        if l == L or l == L.split('/')[0]: return L
    return l


def check(x):
    return all(num(x, k) for k in ('intensity', 'liveliness', 'real_person', 'naturalness')) and norm(x.get('emotion')) in LABELS


def score(intended, x):
    i, e, e2 = norm(intended), norm(x.get('emotion')), norm(x.get('second_emotion'))
    if e == i: return 1.0
    if e2 == i or e in NEAR.get(i, set()): return 0.5
    return 0.0


def summary(res, vid, mood):
    xs = [x for k, x in res.items() if k.startswith(vid + '|') and not k.endswith('|summary') and 'error' not in x]
    if not xs: return {'n': 0}
    s = {'n': len(xs), 'intended': mood, 'heard': [norm(x.get('emotion')) for x in xs],
         'emotion_acc': round(sum(score(mood, x) for x in xs) / len(xs), 3)}
    for k in ('intensity', 'liveliness', 'real_person', 'naturalness'): s[k] = avg(xs, k)
    s.update({'age': [x.get('age') for x in xs], 'accent_heard': [x.get('accent_heard') for x in xs],
              'girlish_yes': sum(yes(x.get('girlish')) for x in xs), 'breathy_yes': sum(yes(x.get('breathy')) for x in xs),
              'cartoon_yes': sum(yes(x.get('cartoon')) for x in xs), 'famous': famous(xs)})
    return s


if __name__ == '__main__':
    KEY, OUT = sys.argv[1], sys.argv[2]
    key = json.load(open(KEY))
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    tmp = tempfile.mkdtemp(prefix='ejudge_', dir=os.path.dirname(os.path.abspath(OUT)))
    stop = False
    try:
        jobs = {}
        with cf.ThreadPoolExecutor(6) as ex:
            for vid, d in key.items():
                b64 = audio_b64(d['wav'], tmp, vid)
                p = PROMPT.format(text=d['text'].replace('"', "'"))
                for m in MODELS:
                    for rep in range(REPS):
                        k = f'{vid}|{m}|{rep}'
                        if k in res and 'error' not in res[k]: continue
                        jobs[k] = ex.submit(ask, m, p, b64, check)
            for k, f in jobs.items():
                try: res[k] = f.result()
                except OutOfCredit as e:
                    res[k] = {'error': str(e)}; stop = True
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for vid, d in key.items():
        res[f'{vid}|summary'] = summary(res, vid, d.get('mood', ''))
        print(vid, json.dumps(res[f'{vid}|summary'], ensure_ascii=False))
    json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
    if stop: print('STOP: out of Venice credit (HTTP 402)'); sys.exit(2)
