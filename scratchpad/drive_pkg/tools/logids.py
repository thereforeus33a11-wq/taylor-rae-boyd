import json,sys
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/drive_pkg/'
m=json.load(open(D+'manifest.json'))
with open(D+'results.jsonl','a') as f:
    for a in sys.argv[1:]:
        r,i=a.split(':',1); r=int(r)
        f.write(json.dumps({"row":r,"title":m[r]['title'],"id":i})+"\n")
