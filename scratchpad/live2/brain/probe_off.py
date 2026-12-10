import json, sys, time, concurrent.futures as cf
sys.path.insert(0, '.')
import run
p = next(x for x in run.PROMPTS if x['id'] == 'C3_hello')
cfgs = [
 ('deepseek-v4-1-flash-1017-uncensored', {'reasoning_effort': 'none'}),
 ('deepseek-v4-1-flash-1017-uncensored', {'venice_parameters': {'disable_thinking': True}}),
 ('glm-5-3-flash-uncensored', {'reasoning_effort': 'low'}),
 ('glm-5-3-flash-uncensored', {'venice_parameters': {'disable_thinking': True}}),
 ('qwen-3-6-plus', {'venice_parameters': {'disable_thinking': True}}),
 ('olafangensan-glm-4.7-flash-heretic', {'reasoning_effort': 'none'}),
 ('aion-labs-aion-3-5', {'venice_parameters': {'disable_thinking': True}}),
]
def go(c):
    m, extra = c
    b = run.body_for(m, p)
    for k, v in extra.items():
        if k == 'venice_parameters': b['venice_parameters'].update(v)
        else: b[k] = v
    import urllib.request
    body = json.dumps(b).encode(); t0=time.time()
    out = {'content':'', 'reasoning':'', 'err':None}
    try:
        with urllib.request.urlopen(urllib.request.Request(run.URL, data=body, headers={'Content-Type':'application/json'}), timeout=180) as r:
            for raw in r:
                l = raw.decode().strip()
                if not l.startswith('data:') or l[5:].strip()=='[DONE]': continue
                try: j=json.loads(l[5:])
                except: continue
                d=(j.get('choices') or [{}])[0].get('delta') or {}
                out['content'] += d.get('content') or ''
                out['reasoning'] += (d.get('reasoning_content') or d.get('reasoning') or '')
    except Exception as e:
        out['err']=str(e)[:200]
        try: out['err'] += e.read()[:300].decode()
        except: pass
    out['sec']=round(time.time()-t0,1)
    return c, out
with cf.ThreadPoolExecutor(8) as ex:
    for (m, extra), o in ex.map(go, cfgs):
        print('=====', m, extra, o['sec'], o['err'])
        if o['reasoning']: print('--- R:', o['reasoning'][:400])
        print('--- C:', o['content'][:600])
