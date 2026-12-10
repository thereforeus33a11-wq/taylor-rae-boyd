"""First-reply samples per run and situation, as kept in his history (thought after the pass's cuts, what was said as
heard, his face), plus what the gates cut and the models that answered."""
import json, re, os, sys
RUNS = sys.argv[1].split(',')
base = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/alive3/voice/samples/runs'
def parse(slot):
    slot = slot or ''
    th = [m.strip() for m in re.findall(r'<(?:think|mind)>([\s\S]*?)</(?:think|mind)>', slot)]
    return {'thought': ' '.join(th), 'said': ' '.join(s.strip() for s in re.findall(r'<say>([\s\S]*?)</say>', slot)),
            'feel': re.findall(r'<feel>([^<]*)</feel>', slot), 'do': re.findall(r'<do>([^<]*)</do>', slot)}
out = {}
for run in RUNS:
    j = json.load(open(os.path.join(base, run, 'run.json')))
    for x in j['results']:
        msgs = x.get('lastRequestMessages') or []
        # the situation's own user message: the first one carrying their words (or the idle bracket)
        key = x['input'] or ''
        idx = next((i for i, m in enumerate(msgs) if m['role'] == 'user' and key and key[:30] in m['content']), None)
        if idx is not None and idx + 1 < len(msgs) and msgs[idx + 1]['role'] == 'assistant':
            slot = msgs[idx + 1]['content']; src = 'history (a later turn followed)'
        else:
            slot = x['historySlot']; src = 'history'
        rec = parse(slot)
        cuts = [{'why': t['aborted'], 'attempt': t.get('attempt', 0), 'text': t.get('raw')} for t in x['thoughts'] if t.get('aborted')]
        firstTurnCalls = []
        for c in x['calls']:
            if c.get('side'): break
            firstTurnCalls.append(c)
        rec.update({'cuts': cuts, 'models': sorted(set(c['model'] for c in firstTurnCalls if c.get('model'))), 'src': src,
                    'turns': 1 + sum(1 for l in x['log'] if l['kind'] == 'result'),
                    'thought_words': len(rec['thought'].split())})
        out.setdefault(run, {})[x['id']] = rec
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for run, d in out.items():
    print('=' * 20, run)
    for sid, s in d.items():
        print(f'-- {sid} [{",".join(s["models"])}] feel={s["feel"]} cuts={[c["why"] for c in s["cuts"]]} words={s["thought_words"]}')
        print('   THOUGHT:', s['thought'].replace('\n', ' '))
        print('   SAID:', s['said'])
