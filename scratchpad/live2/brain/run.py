#!/usr/bin/env python3
"""Run Taylor's brain test against Venice at the app's own settings (js/mind.js turn()):
stream, max_tokens 500, temperature 0.9, top_p 0.95, venice_parameters {include_venice_system_prompt: false,
enable_web_search: 'off'}. No Authorization header: the container proxy supplies the key.

  python3 run.py probe  MODEL [MODEL...]      one call each on C3, print raw
  python3 run.py main   OUT.json REPS MODEL [MODEL...]
  python3 run.py prefill OUT.json MODEL [MODEL...]
"""
import json, os, sys, time, urllib.request, concurrent.futures as cf

HERE = os.path.dirname(os.path.abspath(__file__))
SYS = open(os.path.join(HERE, 'system_prompt.txt'), encoding='utf-8').read()
PROMPTS = json.load(open(os.path.join(HERE, 'prompts.json'), encoding='utf-8'))
URL = 'https://api.venice.ai/api/v1/chat/completions'
PREFILL = "<think>sun's already got"


def body_for(model, p, prefill=False):
    msgs = [{'role': 'system', 'content': SYS}, *p['history'], {'role': 'user', 'content': p['event']}]
    if prefill:
        msgs.append({'role': 'assistant', 'content': PREFILL})
    return {'model': model, 'messages': msgs, 'stream': True, 'max_tokens': 500, 'temperature': 0.9, 'top_p': 0.95,
            'venice_parameters': {'include_venice_system_prompt': False, 'enable_web_search': 'off'}}


def call(model, p, prefill=False, tries=3):
    body = json.dumps(body_for(model, p, prefill)).encode()
    for attempt in range(tries):
        t0 = time.time()
        out = {'content': '', 'reasoning': '', 'other_delta_keys': [], 'finish': None, 'ttft': None, 'ttfc': None,
               't_first_say': None, 'sec': None, 'error': None, 'usage': None}
        try:
            req = urllib.request.Request(URL, data=body, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=180) as r:
                for raw in r:
                    line = raw.decode('utf-8', 'replace').strip()
                    if not line.startswith('data:'):
                        continue
                    data = line[5:].strip()
                    if data == '[DONE]':
                        continue
                    try:
                        j = json.loads(data)
                    except Exception:
                        continue
                    if j.get('usage'):
                        out['usage'] = j['usage']
                    ch = (j.get('choices') or [{}])[0]
                    d = ch.get('delta') or {}
                    if ch.get('finish_reason'):
                        out['finish'] = ch['finish_reason']
                    now = time.time() - t0
                    for k, v in d.items():
                        if k in ('role', 'content') or v in (None, '', []):
                            continue
                        if k not in out['other_delta_keys']:
                            out['other_delta_keys'].append(k)
                        if k in ('reasoning_content', 'reasoning', 'thinking') and isinstance(v, str):
                            out['reasoning'] += v
                            if out['ttft'] is None:
                                out['ttft'] = round(now, 2)
                    c = d.get('content') or ''
                    if c:
                        if out['ttft'] is None:
                            out['ttft'] = round(now, 2)
                        if out['ttfc'] is None:
                            out['ttfc'] = round(now, 2)
                        out['content'] += c
                        if out['t_first_say'] is None and '<say>' in out['content'].lower():
                            out['t_first_say'] = round(now, 2)
            out['sec'] = round(time.time() - t0, 2)
            return out
        except urllib.error.HTTPError as e:
            out['error'] = f'HTTP {e.code}: {e.read()[:300].decode("utf-8", "replace")}'
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(20 * (attempt + 1)); continue
            return out
        except Exception as e:
            out['error'] = f'{type(e).__name__}: {str(e)[:300]}'
            if attempt < tries - 1:
                time.sleep(5 * (attempt + 1)); continue
            return out


def main():
    mode = sys.argv[1]
    if mode == 'probe':
        models = sys.argv[2:]
        p = next(x for x in PROMPTS if x['id'] == 'C3_hello')
        with cf.ThreadPoolExecutor(12) as ex:
            res = dict(zip(models, ex.map(lambda m: call(m, p), models)))
        for m, o in res.items():
            print('=' * 20, m, '| sec', o['sec'], 'ttfc', o['ttfc'], 'finish', o['finish'], 'keys', o['other_delta_keys'], 'err', o['error'])
            if o['reasoning']:
                print('--- reasoning:', o['reasoning'][:700])
            print('--- content:', o['content'][:900])
        json.dump(res, open(os.path.join(HERE, 'probe.json'), 'w'), indent=1, ensure_ascii=False)
        return
    out_path = os.path.join(HERE, sys.argv[2])
    if mode == 'main':
        reps = int(sys.argv[3]); models = sys.argv[4:]
        jobs = [(m, p, r) for m in models for p in PROMPTS for r in range(reps)]
        pre = False
    else:
        models = sys.argv[3:]
        sel = [p for p in PROMPTS if p['id'] in ('C3_hello', 'M12_idle25')]
        jobs = [(m, p, r) for m in models for p in sel for r in range(2)]
        pre = True
    results = json.load(open(out_path)) if os.path.exists(out_path) else {}
    todo = [(m, p, r) for (m, p, r) in jobs if f"{m}|{p['id']}|{r}" not in results or results[f"{m}|{p['id']}|{r}"].get('error')]
    print(len(jobs), 'jobs,', len(todo), 'to run', flush=True)
    done = 0
    with cf.ThreadPoolExecutor(int(os.environ.get('WORKERS', 12))) as ex:
        futs = {ex.submit(call, m, p, pre): (m, p, r) for (m, p, r) in todo}
        for f in cf.as_completed(futs):
            m, p, r = futs[f]
            results[f"{m}|{p['id']}|{r}"] = f.result()
            done += 1
            if done % 20 == 0:
                json.dump(results, open(out_path, 'w'), indent=1, ensure_ascii=False)
                print(done, 'done', flush=True)
    json.dump(results, open(out_path, 'w'), indent=1, ensure_ascii=False)
    errs = [k for k, v in results.items() if v.get('error')]
    print('finished;', len(errs), 'errors', errs[:10])


if __name__ == '__main__':
    main()
