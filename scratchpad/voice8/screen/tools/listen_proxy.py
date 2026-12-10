"""Blind listen-proxy judge for the voice8 screen (Venice gemini-3-5-flash, one call per clip).
Asks, per clip: number of speakers, other sounds (music / other voices / noise), a FORCED-CHOICE perceived age
bracket (under 18 / 18-24 / 25-34 / 35+), could-be-under-18, liveliness, natural talking, accent and Southern-US
strength, recording quality, brightness, rasp, matronly/narrator quality, and a famous-person check.
Judge ages are weak evidence (voice8/meter/METER.md): the youth meter wins when they disagree.
Records the API usage of every call and prices it (input 1.55 USD/M, output 9.45 USD/M; Venice model list
voice7/find_datasets/meta/venice_models.json). The Venice key is injected by the proxy; nothing here reads,
prints or stores it. HTTP 402 stops the run without retrying.
Usage: python -I listen_proxy.py key.json out.json   (key.json: {id: wav_path}); env BUDGET_USD caps the spend."""
import json, os, re, sys, time, tempfile, shutil, subprocess, base64, urllib.request, urllib.error

MODEL = 'gemini-3-5-flash'
PRICE_IN, PRICE_OUT = 1.55e-6, 9.45e-6
BUDGET = float(os.environ.get('BUDGET_USD', '0.6'))
PROMPT = """You are an experienced casting director screening voice recordings for a role. Listen to this clip of one woman speaking and answer strictly from what you HEAR. You know nothing about who she is.

Answer:
- transcript_start: the first ten or so words.
- speakers: how many different people's voices you hear in the clip (number; count even a brief other voice).
- other_sounds: list anything besides her voice: "music", "other voice", "laughter", "background noise", "echo", "hum", or "none".
- age_bracket: FORCED CHOICE, exactly one of "under 18", "18-24", "25-34", "35+": how old does she SOUND?
- age_bracket_confidence: 1-5.
- could_be_under_18: yes or no (could a listener reasonably take her for a minor?).
- liveliness: 1-10 (1 = flat monotone; 10 = vivid, varied, full of life).
- natural_talking: 1-10 (1 = stiff reading or performed; 10 = exactly like a real person talking spontaneously).
- accent_heard: short phrase (a US region such as Texas, Deep South, Appalachian, Midwest, California; General American; Canadian; British; other country; put-on).
- southern_us: 1-10 (1 = not at all Southern US, 10 = unmistakably Southern US).
- recording_quality: 1-10 (1 = unusable; 10 = studio clean).
- brightness: 1-10 (1 = dark, heavy, low; 10 = bright, light, clear).
- rasp: yes or no (raspy, gravelly, hoarse or croaky voice quality).
- matronly: yes or no (sounds like a mature woman, a mother or teacher figure, or a professional narrator rather than a young woman).
- voice_description: one sentence on the timbre.
- famous_person: does she sound like a specific famous or widely recognised person (actor, singer, YouTuber, streamer, audiobook star)? Give the name, or "none".

Reply with JSON only:
{"transcript_start":"...","speakers":1,"other_sounds":["none"],"age_bracket":"under 18|18-24|25-34|35+","age_bracket_confidence":1,"could_be_under_18":"yes|no","liveliness":1,"natural_talking":1,"accent_heard":"...","southern_us":1,"recording_quality":1,"brightness":1,"rasp":"yes|no","matronly":"yes|no","voice_description":"...","famous_person":"name or none"}"""

BR = {'under 18', '18-24', '25-34', '35+'}


def ok(x):
    try:
        if str(x.get('age_bracket', '')).strip() not in BR: return False
        for k in ('liveliness', 'natural_talking', 'southern_us', 'recording_quality', 'brightness'):
            v = float(x[k]); x[k] = v
            if not 1 <= v <= 10: return False
        return True
    except Exception:
        return False


def b64wav(path, tmp, name, max_s=45):
    out = os.path.join(tmp, re.sub(r'[^\w.-]', '_', name) + '.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', '-t', str(max_s), out], check=True)
    return base64.b64encode(open(out, 'rb').read()).decode()


def call(b64):
    body = {'model': MODEL, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': PROMPT},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    req = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    return json.load(urllib.request.urlopen(req, timeout=240))


if __name__ == '__main__':
    key = json.load(open(sys.argv[1])); OUT = sys.argv[2]
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    spent = 0.0
    if os.path.exists(OUT + '.spend.log'):
        spent = sum(json.loads(l)['usd'] for l in open(OUT + '.spend.log') if l.strip())
    tmp = tempfile.mkdtemp(prefix='lp_', dir=os.path.dirname(os.path.abspath(OUT)))
    stop = False
    try:
        for vid, wav in key.items():
            if vid in res and 'error' not in res[vid]: continue
            if spent >= BUDGET:
                print('budget reached', round(spent, 4)); break
            b64 = b64wav(wav, tmp, vid)
            r = {'error': 'no reply'}
            for a in range(3):
                try:
                    j = call(b64)
                    u = j.get('usage') or {}
                    usd = u.get('prompt_tokens', 0) * PRICE_IN + u.get('completion_tokens', 0) * PRICE_OUT
                    spent += usd
                    with open(OUT + '.spend.log', 'a') as fh:
                        fh.write(json.dumps({'id': vid, 'attempt': a, 'usage': u, 'usd': round(usd, 6)}) + '\n')
                    t = j['choices'][0]['message']['content'] or ''
                    x = json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
                    if ok(x):
                        r = x; r['_usage'] = u; r['_usd'] = round(usd, 5); r['_model'] = MODEL
                        break
                    r = {'error': 'bad reply: ' + t[:160], '_usd': round(usd, 5)}
                except urllib.error.HTTPError as e:
                    r = {'error': f'HTTP {e.code}'}
                    if e.code == 402:
                        stop = True; break
                except Exception as e:
                    r = {'error': str(e)[:160]}
                time.sleep(3 + 3 * a)
            res[vid] = r
            print(vid, json.dumps({k: v for k, v in r.items() if k != '_usage'})[:420], flush=True)
            json.dump(res, open(OUT, 'w'), indent=1)
            if stop: break
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print('spent_usd', round(spent, 4))
    if stop: print('STOP: HTTP 402'); sys.exit(2)
