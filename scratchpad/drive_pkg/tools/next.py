import json,sys
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/drive_pkg/'
m=json.load(open(D+'manifest.json'))
done={json.loads(l)['row'] for l in open(D+'results.jsonl')}
n=int(sys.argv[1]); c=0
for r in m:
    if r['row'] in done or r['bytes']>7_300_000: continue
    print(r['row'],'|',r['title'],'|',r['pid'],'|',r['mime'],'|',r['convert'],'|',r['ref'].split(':',2)[1],'|',r['ref'].split('/drive_pkg/upload/')[1])
    c+=1
    if c>=n: break
left=[r for r in m if r['row'] not in done and r['bytes']<=7_300_000]
print('remaining fit:',len(left))
