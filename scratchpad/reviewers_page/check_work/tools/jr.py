import json,sys
wf=sys.argv[1]; filt=sys.argv[2] if len(sys.argv)>2 else None
p=f'/root/.claude/projects/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/subagents/workflows/{wf}/journal.jsonl'
labels={}
for l in open(p):
  e=json.loads(l)
  if e.get('type')=='started': labels[e['key']]=e.get('label')
  if e.get('type')=='result':
    lab=labels.get(e['key'])
    if filt and (lab is None or filt not in lab): continue
    print('=== RESULT', lab)
    print(json.dumps(e['result'],indent=1) if not isinstance(e['result'],str) else e['result'])
  elif not filt and e.get('type')!='started':
    print('--', json.dumps(e)[:400])
