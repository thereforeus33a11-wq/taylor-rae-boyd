import json,re,sys
out=[]
for run in ['E1','E2','E3']:
    j=json.load(open(f'runs/{run}/run.json'))
    for r in j['results']:
        out.append(f"#### {r['id']}: {r['what']}")
        st=r['state']
        out.append(f"- State set: clock {st['clock'][16:21]} (Texas = phone), energy {st['energy']} ({st['energyBand']}), fatigue {st['fatigue']}, needs {json.dumps({k:v for k,v in st['needs'].items() if k!='competence'})}, mood {st['mood']['word'] if st['mood'] else 'none'}{', asleep in quiet hours' if st['asleep'] else ''}, host {st['host']}")
        if r.get('weights'): out.append(f"- Dice weights: `{json.dumps({k:v for k,v in r['weights'].items() if v})}`")
        for m in r['marks']:
            if m.startswith('dice'): out.append(f"- {m}")
        out.append(f"- Input(s): " + ' || '.join('`'+i.replace('\n',' / ')+'`' for i in r['inputs']))
        k=0
        for c in r['calls']:
            if c.get('side'):
                out.append(f"- side call ({'web search' if c.get('web') else 'side'}), status {c['status']}")
                continue
            k+=1
            out.append(f"- Brain call {k} (status {c['status']}), raw:")
            out.append("```\n"+c['content'].strip()+"\n```")
        dropped=[x for x in r['speech'] if not x.get('spoken') and not x.get('shownAsText') and not x.get('quiet')]
        if dropped: out.append(f"- Dropped by the app: {json.dumps(dropped)[:400]}")
        ab=[t for t in r['thoughts'] if t.get('aborted')]
        if ab: out.append(f"- Aborted thoughts: {len(ab)}")
        bl=[a for a in r['actions'] if a.get('blocked')]
        if bl: out.append(f"- Blocked acts: " + '; '.join(f"{a['verb']} ({a['blocked']})" for a in bl))
        out.append(f"- Needs after: {json.dumps({k:v for k,v in r['needsAfter'].items() if k!='competence'})}; mood after: {r['moodAfter']}")
        out.append('')
open('samples.md','w').write('\n'.join(out))
print(len(out))
