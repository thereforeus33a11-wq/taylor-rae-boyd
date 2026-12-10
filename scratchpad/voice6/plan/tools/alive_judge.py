"""Blind "is she alive?" judge for Taylor's teacher bake-off (voice6). Gemini audio models through Venice.

Usage (run with voice2/venv/bin/python: needs numpy, soundfile, scipy):
  alive_judge.py <key.json> <out.json> [--models all|flash] [--reps N] [--calls E,Q] [--dry-run]
  alive_judge.py --report <out.json>                       (re-score a finished run; no calls)
key.json: {"<blind id>": {"stem": "/path/<arm>", "anchor": false}, ...}
  The per-line wavs are <stem>_l0.wav ... <stem>_l<n-1>.wav (n = 10 for candidates, 7 for the old anchors, 1 for a
  design clip). The lines come from ../lines10.json (first n). "anchor": true marks a calibration clip the user already
  heard as flat (scored like the rest, never ranked as a winner).

Every audition is presented the same way: per-line wavs -> mono 16 kHz, joined with 0.8 s of silence, ONE gain for the
whole clip (active-speech level -23 dBFS, peak <= -1 dBFS), so line-to-line loudness contrast is kept.

Two blind calls per audition and judge (the intended moods are NEVER sent):
  E  emotion: for each numbered line, which feeling the VOICE carries (closed label list), a second choice and its
     strength 1-5. Scored against the intended mood: 1 if the first label is accepted and strength >= 3, 0.5 if the
     first label is accepted with strength <= 2 or only the second label is accepted, else 0. Accuracy = 10 x mean.
  Q  quality: liveliness 1-10, real person talking (not reading) 1-10, age estimate + age fit 1-10, personality fit
     1-10, accent (native rural East Texas) 1-10, consistency 1-10, famous person, flags.
  A design clip (n = 1) gets Q only, in single-line wording.
Pass bar (task): emotion >= 5/10, liveliness >= 7, real person >= 7, age fit >= 6; plus no famous person named by any
answer, and consistency >= 6 (a teacher must stay one woman). Ranking total = .30 emotion + .20 liveliness + .20 real
person + .15 personality + .05 age fit + .10 accent. Anchors must FAIL the bar; if one passes, the run says the judges do
not reproduce the user's ear and declares no pass.
out.json: '<id>|<E|Q>|<model>|<rep>' = one raw answer; '<id>|meter' = prosody meter; '<id>|summary' = scores.
Resumable: answers already in out.json are kept. Stops on HTTP 402 (out of credit). The Venice key is injected by the
network proxy; nothing here reads, prints or stores it."""
import json, base64, urllib.request, urllib.error, time, re, sys, os, glob, subprocess, tempfile, collections, statistics
import concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
L10 = json.load(open(os.environ.get('LINES10', os.path.join(HERE, '..', 'lines10.json'))))
SCR = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BLAND_PY = os.environ.get('BLAND_PY', os.path.join(SCR, 'voice2', 'venv', 'bin', 'python'))
BLAND = os.environ.get('BLAND_SCRIPT', os.path.join(SCR, 'voice2', 'blandness.py'))
MODELS_ALL = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']
LABELS = L10['labels']
OFF = set(L10['off_character'])
FLAT = 'neutral or flat reading'
FLAGS = ['monotone', 'narrator_or_reading', 'assistant_voice', 'breathy_or_sultry', 'girlish_or_childish',
         'old_or_motherly', 'raspy_smoker', 'shrill_or_shouty', 'cartoon_accent', 'robotic_or_artifacts',
         'different_speakers', 'sad_or_anxious']
W = {'emotion': .30, 'liveliness': .20, 'real_person': .20, 'personality': .15, 'age_fit': .05, 'accent': .10}
BAR = {'emotion': 5.0, 'liveliness': 7.0, 'real_person': 7.0, 'age_fit': 6.0, 'consistency': 6.0}
GAP_S, SR = 0.8, 16000

CHARACTER = ("Taylor Rae Boyd, 21, a bike courier from a small town in rural East Texas. Quick-witted, warm but firm, "
             "teasing, tough and lively: sunny and confident, laughs with her whole mouth open, goes loud and comic "
             "when something annoys her and is sunny again a moment later, and can be soft and caring with people she "
             "likes. Never anxious, sad, whiny, sultry or childish.")

E_PROMPT = """You are a voice director with a sharp ear for emotion in speech. In this clip one speaker says {n} numbered lines in order, separated by short silences. These are the exact words:
{lines}

For EACH line, judge only HOW it is said: the feeling the VOICE carries (pitch movement, energy, tempo, laughter, voice quality). Ignore what the words say. If the words are emotional but the voice does not carry it, the answer is "{flat}". Be strict: a polite, evenly read line is "{flat}".

Use exactly these labels: {labels}.

For each line give: "heard" (the one label that best fits the voice), "second" (another label that also fits, or "none"), and "strength" 1-5 (how strongly the voice carries the "heard" feeling: 1 = barely, 3 = clear, 5 = unmistakable).

Reply with JSON only:
{{"lines":[{{"n":1,"heard":"<label>","second":"<label or none>","strength":1-5}}, ... one entry per line, {n} in all]}}"""

Q_PROMPT = """You are a casting director judging a text-to-speech audition for an original character. Be strict and honest: most auditions sound like a narrator reading, and a flat one must score low.

THE CHARACTER: {character}

The clip: {what}
{lines}
Score, 1-10 each:
- liveliness: how alive and animated the delivery is: pitch that moves within and across words, energy that changes, varied rhythm{contrast}. 1 = monotone, flat, the same melody every sentence; 10 = vividly animated, like a real person telling a story to a friend.
- real_person: does it sound like a real person talking spontaneously in a conversation (10), or like someone reading a script, an audiobook narrator, a voice assistant or a synthetic voice (1)?
- age_fit: a woman of about 21 (10) vs clearly much younger or older (1). Also give age_estimate in years.
- personality_fit: how well the voice and delivery fit the character described above.
- accent_texan: how believable she is, to a local's ear, as born and raised in rural East Texas (1 = General American or a fake/cartoon accent; 10 = unmistakably native).
- consistency: the same speaker throughout (10) or different-sounding speakers (1){cons_note}.
Also: famous_person (does the voice sound like a specific famous person? their name, or "none"), accent_heard (one short phrase), flags (any that apply, from: {flags}), worst_problem (one sentence), best_quality (one sentence).

Reply with JSON only:
{{"liveliness":1-10,"real_person":1-10,"age_estimate":0,"age_fit":1-10,"personality_fit":1-10,"accent_texan":1-10,"consistency":1-10,"famous_person":"name or none","accent_heard":"...","flags":["..."],"worst_problem":"...","best_quality":"..."}}"""


class OutOfCredit(Exception):
    pass


def per_line(stem):
    d, base = os.path.split(os.path.abspath(stem))
    got = {}
    for f in os.listdir(d):
        m = re.fullmatch(re.escape(base) + r'_l(\d+)\.wav', f)
        if m: got[int(m.group(1))] = os.path.join(d, f)
    assert got, f'no per-line wavs for {stem}'
    assert sorted(got) == list(range(len(got))), f'gap in {stem}_l*.wav'
    return [got[i] for i in range(len(got))]


def present(files, out):
    """Join per-line wavs as the judges hear them: mono 16 kHz, 0.8 s gaps, one gain for the whole clip."""
    import numpy as np, soundfile as sf
    from scipy.signal import resample_poly
    from math import gcd
    parts = []
    for f in files:
        a, sr = sf.read(f, dtype='float32', always_2d=True)
        a = a.mean(1)
        if sr != SR:
            k = gcd(sr, SR); a = resample_poly(a, SR // k, sr // k).astype('float32')
        parts.append(a)
    gap = np.zeros(int(GAP_S * SR), dtype='float32')
    x = np.concatenate([np.concatenate([p, gap]) for p in parts])[:-len(gap)]
    fr = x[: len(x) // 320 * 320].reshape(-1, 320)                      # 20 ms frames
    db = 10 * np.log10((fr ** 2).mean(1) + 1e-12)
    act = fr[db > db.max() - 40]
    rms = float(np.sqrt((act ** 2).mean())) if len(act) else float(np.sqrt((x ** 2).mean()) + 1e-9)
    gain = 10 ** (-23 / 20) / max(rms, 1e-9)
    gain = min(gain, 10 ** (-1 / 20) / max(float(np.abs(x).max()), 1e-9))
    sf.write(out, (x * gain).astype('float32'), SR, subtype='PCM_16')
    return round(len(x) / SR, 2)


def lines_block(n):
    return '\n'.join(f'{i + 1}. "{t}"' for i, t in enumerate(L10['judge_text'][:n]))


def prompt(call, n):
    if call == 'E':
        return E_PROMPT.format(n=n, lines=lines_block(n), flat=FLAT, labels='; '.join(f'"{l}"' for l in LABELS))
    if n == 1:
        what = 'ONE line, her everyday voice. Judge the voice itself: this clip is the voice every other line of hers will be made from.'
        return Q_PROMPT.format(character=CHARACTER, what=what, lines=f'The line: "{DESIGN_TEXT}"\n',
                               contrast='', cons_note=' (one line: give 10)', flags=', '.join(FLAGS))
    what = f'{n} numbered lines in order, separated by short silences. The exact words:'
    return Q_PROMPT.format(character=CHARACTER, what=what, lines=lines_block(n) + '\n',
                           contrast=', and how much the mood changes from line to line', cons_note='',
                           flags=', '.join(FLAGS))


DESIGN_TEXT = L10['design']['text']


def norm_label(s):
    s = str(s or '').strip().lower().strip('"')
    if s in ('', 'none', 'null', 'n/a'): return 'none'
    for l in LABELS:
        if s == l: return l
    keys = {l: [w for w in re.findall(r'[a-z]+', l) if w not in ('or', 'and')] for l in LABELS}
    hits = [l for l, ws in keys.items() if any(w in s for w in ws)]
    return hits[0] if len(hits) == 1 else ('?' + s)


def valid(call, x, n):
    if call == 'E':
        ls = x.get('lines')
        if not isinstance(ls, list) or len(ls) != n: return False
        for i, e in enumerate(ls):
            try: e['strength'] = float(e.get('strength'))
            except (TypeError, ValueError): return False
            if not 1 <= e['strength'] <= 5: return False
            e['heard'], e['second'] = norm_label(e.get('heard')), norm_label(e.get('second'))
        return True
    for k in ('liveliness', 'real_person', 'age_fit', 'personality_fit', 'accent_texan', 'consistency'):
        try: x[k] = float(x[k])
        except (KeyError, TypeError, ValueError): return False
        if not 1 <= x[k] <= 10: return False
    return True


def ask(model, text, b64, call, n):
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': text},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 4000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            t = json.load(urllib.request.urlopen(r, timeout=300))['choices'][0]['message']['content'] or ''
            x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
            if valid(call, x, n): return x
            err = 'bad answer: ' + t[:160]
        except urllib.error.HTTPError as e:
            if e.code == 402: raise OutOfCredit('HTTP 402 from Venice: out of credit')
            err = f'HTTP {e.code}'
        except Exception as e:
            err = str(e)[:160]
        time.sleep(3 + 3 * a)
    return {'error': err}


def meter(files, tmp):
    """Prosody meter (voice2/blandness.py) on the per-line wavs: objective liveliness and mood contrast. Report only."""
    if not (os.path.exists(BLAND_PY) and os.path.exists(BLAND)): return {'error': 'meter not found'}
    d = tempfile.mkdtemp(dir=tmp)
    for i, f in enumerate(files): os.symlink(os.path.abspath(f), os.path.join(d, f'l{i:02d}.wav'))
    code = ("import sys, json; sys.path.insert(0, sys.argv[1]); import blandness as b\n"
            "s = b.load(sys.argv[2], False, None); r = b.voice_report('v', s)\n"
            "print(json.dumps({'liveliness': 100 - r['blandness'], 'spread': r['spread'], "
            "'lines': [{'f0': l['f0_median_hz'], 'db': l['int_mean_db'], 'rate': l['art_rate']} for l in r.get('lines', [])]}, default=float))")
    p = subprocess.run([BLAND_PY, '-I', '-c', code, os.path.dirname(os.path.abspath(BLAND)), d], capture_output=True, text=True)
    if p.returncode: return {'error': (p.stderr or p.stdout)[-300:]}
    r = json.loads(p.stdout.strip().splitlines()[-1])
    import math
    f0 = [l['f0'] for l in r['lines'] if l['f0'] == l['f0'] and l['f0'] > 0]
    out = {'liveliness': round(r['liveliness'], 1), 'spread': None if r['spread'] != r['spread'] else round(r['spread'], 1),
           'line_f0_hz': [round(l['f0']) if l['f0'] == l['f0'] else None for l in r['lines']],
           'line_db': [round(l['db'], 1) for l in r['lines']],
           'f0_contrast_st': round(12 * math.log2(max(f0) / min(f0)), 1) if len(f0) > 1 else None}
    if len(r['lines']) != len(files): return out          # a line without voicing: skip the mood contrast
    dr = L10['drive'][:len(r['lines'])]
    hi = [r['lines'][i]['f0'] for i, d_ in enumerate(dr) if d_ in ('flare', 'bright')]
    lo = [r['lines'][i]['f0'] for i, d_ in enumerate(dr) if d_ in ('sleepy',)]
    if hi and lo: out['flare_bright_minus_sleepy_st'] = round(12 * math.log2(statistics.mean(hi) / statistics.mean(lo)), 1)
    return out


def line_score(e, acc):
    if e['heard'] in acc: return 1.0 if e['strength'] >= 3 else 0.5
    return 0.5 if e['second'] in acc else 0.0


def summarize(res, vid, n, anchor):
    E = [x for k, x in res.items() if k.startswith(vid + '|E|') and 'lines' in x]
    Q = [x for k, x in res.items() if k.startswith(vid + '|Q|') and 'liveliness' in x]
    s = {'n_lines': n, 'anchor': anchor, 'n_E': len(E), 'n_Q': len(Q)}
    if E:
        per = [[line_score(e, L10['accept'][i]) for i, e in enumerate(x['lines'])] for x in E]
        s['emotion'] = round(10 * statistics.mean(statistics.mean(p) for p in per), 2)
        s['emotion_per_line'] = [round(statistics.mean(p[i] for p in per), 2) for i in range(n)]
        s['heard_per_line'] = [dict(collections.Counter(x['lines'][i]['heard'] for x in E).most_common(3)) for i in range(n)]
        s['strength_mean'] = round(statistics.mean(e['strength'] for x in E for e in x['lines']), 2)
        s['flat_labels'] = sum(e['heard'] == FLAT for x in E for e in x['lines'])
        s['off_character_labels'] = sum(e['heard'] in OFF for x in E for e in x['lines'])
    if Q:
        m = lambda k: round(statistics.mean(float(x[k]) for x in Q), 2)
        s.update(liveliness=m('liveliness'), real_person=m('real_person'), age_fit=m('age_fit'),
                 personality=m('personality_fit'), accent=m('accent_texan'), consistency=m('consistency'))
        ages = [float(x.get('age_estimate') or 0) for x in Q if str(x.get('age_estimate', '')).replace('.', '').isdigit()]
        s['age_estimate_median'] = statistics.median(ages) if ages else None
        s['famous'] = sorted({str(x.get('famous_person')) for x in Q
                              if str(x.get('famous_person', 'none')).strip().lower() not in ('none', '', 'no', 'null', 'n/a')})
        s['flags'] = dict(collections.Counter(f for x in Q for f in (x.get('flags') or []) if isinstance(f, str)).most_common())
        s['accent_heard'] = sorted({str(x.get('accent_heard', ''))[:50] for x in Q})
        s['worst'] = [str(x.get('worst_problem', ''))[:140] for x in Q][:3]
    if 'emotion' in s and 'liveliness' in s:
        s['total'] = round(sum(W[k] * s[k] for k in W), 2)
        s['bar'] = {k: s[k] >= v for k, v in BAR.items()}
        s['famous_ok'] = not s['famous']
        s['passes'] = all(s['bar'].values()) and s['famous_ok']
    elif 'liveliness' in s:   # design clip: Q only
        s['design_score'] = round(.35 * s['liveliness'] + .35 * s['real_person'] + .2 * s['age_fit'] + .1 * s['personality'], 2)
        bad = {f for f, c in s['flags'].items() if f in ('breathy_or_sultry', 'girlish_or_childish', 'old_or_motherly',
                                                        'raspy_smoker') and c >= max(1, len(Q) / 2)}
        s['design_ok'] = s['age_fit'] >= 6 and s['liveliness'] >= 6 and not s['famous'] and not bad
    return s


def report(key, res):
    rows = []
    for vid, d in key.items():
        s = res.get(f'{vid}|summary', {})
        rows.append((s.get('total', s.get('design_score', 0)), vid, s))
    rows.sort(key=lambda r: r[0], reverse=True)
    for t, vid, s in rows:
        tag = 'ANCHOR ' if s.get('anchor') else ''
        if 'design_score' in s:
            print(f"{vid:>10} {tag}design {s['design_score']:.2f} ok={s['design_ok']} live {s['liveliness']} real "
                  f"{s['real_person']} age {s['age_fit']} (~{s['age_estimate_median']}) pers {s['personality']} "
                  f"famous {s['famous'] or '-'} flags {s['flags']}")
            continue
        if 'total' not in s:
            print(f'{vid:>10} {tag}incomplete {s}'); continue
        print(f"{vid:>10} {tag}total {s['total']:.2f} {'PASS' if s['passes'] else 'fail'} | emo {s['emotion']}/10 "
              f"(str {s['strength_mean']}, flat {s['flat_labels']}, off {s['off_character_labels']}) live {s['liveliness']} "
              f"real {s['real_person']} age {s['age_fit']} (~{s['age_estimate_median']}) pers {s['personality']} acc "
              f"{s['accent']} cons {s['consistency']} | famous {s['famous'] or '-'} | flags {dict(list(s['flags'].items())[:4])}")
        print(f"{'':>10} per line {s['emotion_per_line']} | meter {res.get(vid + '|meter', {}).get('liveliness')} "
              f"contrast {res.get(vid + '|meter', {}).get('f0_contrast_st')} st")
    anchors = [s for _, _, s in rows if s.get('anchor') and 'total' in s]
    cands = [(t, v, s) for t, v, s in rows if not s.get('anchor') and 'total' in s]
    if anchors and cands:
        best = {k: max(a[k] for a in anchors) for k in ('emotion', 'liveliness', 'real_person')}
        print('\nbest anchor:', best)
        for t, v, s in cands:
            print(f"  {v}: margin over anchors  emo {s['emotion'] - best['emotion']:+.2f}  live "
                  f"{s['liveliness'] - best['liveliness']:+.2f}  real {s['real_person'] - best['real_person']:+.2f}")
    if any(a.get('passes') for a in anchors):
        print('\nCALIBRATION FAILED: an anchor the user heard as flat passes the bar. The judges do not reproduce the '
              "user's ear: declare no pass, report the numbers and let the user listen to the top two.")
    elif cands:
        def margin_ok(s):     # a winner must also beat the best flat anchor by >= 2 on emotion, liveliness, real person
            return not anchors or all(s[k] - max(a[k] for a in anchors) >= 2 for k in ('emotion', 'liveliness', 'real_person'))
        short = [v for _, v, s in cands if s['passes'] and not margin_ok(s)]
        if short: print(f"bar met but less than 2 points above the flat anchors (not a pass): {', '.join(short)}")
        ok = [r for r in cands if r[2]['passes'] and margin_ok(r[2])]
        print(f"\nPASS: {', '.join(v for _, v, _ in ok)} (best {ok[0][1]}, total {ok[0][0]})" if ok else
              '\nNO PASS: no candidate reaches the bar.')


def main():
    a = sys.argv[1:]
    if a and a[0] == '--report':
        res = json.load(open(a[1])); key = res['_key']
        for vid, d in key.items():
            res[f'{vid}|summary'] = summarize(res, vid, d['n'], d.get('anchor', False))
        report(key, res); json.dump(res, open(a[1], 'w'), indent=1, ensure_ascii=False); return
    KEY, OUT = a[0], a[1]
    opt = lambda f, dv: a[a.index(f) + 1] if f in a else dv
    models = MODELS_ALL if opt('--models', 'all') == 'all' else [m for m in MODELS_ALL if opt('--models', '') in m]
    reps, calls, dry = int(opt('--reps', '1')), opt('--calls', 'E,Q').split(','), '--dry-run' in a
    key = json.load(open(KEY))
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    tmp = tempfile.mkdtemp(prefix='alive_', dir=os.path.dirname(os.path.abspath(OUT)))
    stop = False
    try:
        jobs = {}
        with cf.ThreadPoolExecutor(6) as ex:
            for vid, d in key.items():
                files = per_line(d['stem']); n = len(files); d['n'] = n
                clip = os.path.join(tmp, f'{vid}.wav'); dur = present(files, clip)
                if f'{vid}|meter' not in res: res[f'{vid}|meter'] = meter(files, tmp)
                b64 = base64.b64encode(open(clip, 'rb').read()).decode()
                for c in calls:
                    if c == 'E' and n == 1: continue
                    text = prompt(c, n)
                    if dry:
                        print(f'--- {vid} call {c}: {n} lines, clip {dur} s, {len(b64) // 1024} KiB b64\n{text}\n'); continue
                    for m in models:
                        for r in range(reps):
                            k = f'{vid}|{c}|{m}|{r}'
                            if k in res and 'error' not in res[k]: continue
                            jobs[k] = ex.submit(ask, m, text, b64, c, n)
            for k, f in jobs.items():
                try: res[k] = f.result()
                except OutOfCredit as e:
                    res[k] = {'error': str(e)}; stop = True
    finally:
        import shutil; shutil.rmtree(tmp, ignore_errors=True)
    res['_key'] = key
    for vid, d in key.items():
        res[f'{vid}|summary'] = summarize(res, vid, d['n'], d.get('anchor', False))
    errs = [k for k, x in res.items() if isinstance(x, dict) and 'error' in x and k.count('|') == 3]
    json.dump(res, open(OUT, 'w'), indent=1, ensure_ascii=False)
    if not dry: report(key, res)
    if errs: print(f'\n{len(errs)} calls failed (re-run to retry): {errs[:6]}')
    if stop: print('STOP: HTTP 402 (out of credit). Report and stop.'); sys.exit(2)


if __name__ == '__main__':
    main()
