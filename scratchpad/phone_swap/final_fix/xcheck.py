import json, sys, importlib.util
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('srv', '/home/user/kyoko-agent/taylor/live/serve.py')
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
C = json.load(open(sys.argv[1]))
mem = {'them': {'name': None, 'facts': []}, 'people': {}, 'history': [{'role': 'user', 'content': '[head]\nThey type: "%s"' % w} for w in C['words']], 'stats': {}}
now = 1800000000000
out = {}
for q in C['queries']:
    r = mod.private_check(q, mem, '', 0, now); out[q] = sorted(h['show'] for h in r['hits'])
out['__model'] = mod.heard_model(C['words'])
print(json.dumps(out))
