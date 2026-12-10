"""Blind listening judges for the designed (Qwen3-TTS VoiceDesign) auditions: same panel as judge.py plus an accent score.
Usage: python judge2.py <key.json: blind id -> source file> <out.json>   (REPS env, default 2)
The Venice key is injected by the network proxy; nothing here reads or stores it."""
import json, base64, urllib.request, time, re, sys, os, concurrent.futures as cf
KEY, OUT = sys.argv[1], sys.argv[2]
BRIEF = """You are casting a voice for an original character, Taylor Rae Boyd: a 21-year-old woman from small-town Texas, a bike courier. She is sunny, confident and entirely at peace, settled like a lizard on a hot rock: warm, amused, ambiently flirtatious, never anxious, never apologetic, talks down to people lovingly like a favorite nephew. Rural Southern with a deep drawl, every terminal G dropped (ridin', somethin'), short spoken phrases ("Heya. Yeah, that's yours there." / "Ye keep lookin'. Go on, I'm in no hurry."). The ideal voice: clearly a young adult woman in her early twenties, grounded (not squeaky, not deep), warm and confident with a smile in it, relaxed and unhurried, with a NATURAL deep Southern drawl (not a hammy cartoon accent and not neutral General American). Wrong for her: anxious or timid, stern or cold, bubbly cheerleader, breathy/sultry, little-girl, polished corporate narrator, motherly, theatrical, or an exaggerated fake accent.

Listen to this audition (a text-to-speech voice reading several of her lines) and score it. Reply with JSON only:
{"age_fit":1-10,"attitude_fit":1-10,"accent_fit":1-10,"naturalness":1-10,"clarity":1-10,"consistency":1-10,"overall_fit":1-10,"pitch":"low|low-mid|mid|mid-high|high","accent":"one phrase: what accent you hear","describe":"one sentence","wrong_because":"main mismatch, or empty"}
consistency = does it sound like the same person in every line (10) or like different speakers (1)."""
MODELS = ['gemini-3-5-flash', 'gemini-4-neon', 'gemini-3-1-pro-preview']


def ask(model, path):
    b64 = base64.b64encode(open(path, 'rb').read()).decode()
    body = {'model': model, 'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': BRIEF},
            {'type': 'input_audio', 'input_audio': {'data': b64, 'format': 'wav'}}]}],
            'max_tokens': 3000, 'temperature': 0.3, 'venice_parameters': {'include_venice_system_prompt': False}}
    err = ''
    for a in range(3):
        try:
            r = urllib.request.Request('https://api.venice.ai/api/v1/chat/completions', data=json.dumps(body).encode(),
                                       headers={'Content-Type': 'application/json'})
            t = json.load(urllib.request.urlopen(r, timeout=180))['choices'][0]['message']['content'] or ''
            return json.loads(re.search(r'\{[\s\S]*\}', t).group(0))
        except Exception as e:
            err = str(e)[:160]; time.sleep(3 + 3 * a)
    return {'error': err}


key = json.load(open(KEY)); REPS = int(os.environ.get('REPS', '2'))
jobs = {}
with cf.ThreadPoolExecutor(6) as ex:
    for v, path in key.items():
        for m in MODELS:
            for rep in range(REPS):
                jobs[(v, m, rep)] = ex.submit(ask, m, path)
res = {f'{v}|{m}|{r}': f.result() for (v, m, r), f in jobs.items()}
json.dump(res, open(OUT, 'w'), indent=1)
rows = []
for v, path in key.items():
    sc = [x for k, x in res.items() if k.startswith(v + '|') and 'overall_fit' in x]
    if not sc: rows.append((0, v, path, 0, 'no scores')); continue
    avg = lambda f: sum(float(s.get(f, 0)) for s in sc) / len(sc)
    tot = avg('overall_fit') * .3 + avg('accent_fit') * .25 + avg('attitude_fit') * .2 + avg('naturalness') * .15 + avg('age_fit') * .1
    if avg('consistency') < 6: tot -= 1
    rows.append((round(tot, 2), v, os.path.basename(path), len(sc),
                 f"ovr {avg('overall_fit'):.1f} acc {avg('accent_fit'):.1f} att {avg('attitude_fit'):.1f} nat {avg('naturalness'):.1f} age {avg('age_fit'):.1f} cons {avg('consistency'):.1f} | "
                 + '; '.join(sorted(set(str(s.get('accent', ''))[:40] for s in sc))[:3]) + ' | ' + str(sc[0].get('wrong_because', ''))[:90]))
for r in sorted(rows, reverse=True): print(*r)
