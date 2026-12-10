import json, subprocess, sys, os
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail'
V='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/tools/vimg.py'
LED=D+'/spend.jsonl'; JOBCAP=3.00; FLOOR=25.0
PRICE={'seedream-v5-5-edit':0.051,'qwen-image-3-pro-edit':0.09,'grok-imagine-image-2-0-edit':0.1}
model,variant=sys.argv[1],sys.argv[2]
rows=[json.loads(l) for l in open(LED) if l.strip()]
spent=sum(r.get('cost',0) for r in rows if r.get('ok'))
bal=min(r['balance'] for r in rows if r.get('balance') is not None and r['balance']==r['balance'])
c=PRICE[model]
if spent+c>JOBCAP: sys.exit(f'REFUSED job cap: {spent}+{c}')
if bal-c<FLOOR: sys.exit(f'REFUSED floor: {bal}-{c}')
out=f'{D}/E/raw/{variant}_{model}.png'
r=subprocess.run(['python3',V,'edit','--model',model,'--prompt-file',f'{D}/E/prompts/{variant}.txt','--image',f'{D}/E/t5_head4x.png','--out',out,'--extra',json.dumps({'resolution':'2K'}),'--note',f'detail eyes {variant} {model}'],capture_output=True,text=True)
print(r.stdout[-1500:],r.stderr[-800:])
line=[l for l in r.stdout.splitlines() if l.startswith('{')]
if line:
    row=json.loads(line[-1]); row['job']='eyes'; open(LED,'a').write(json.dumps(row)+'\n')
