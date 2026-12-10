import json, sys, time, urllib.request
P=open('/home/user/kyoko-agent/taylor/live/persona/taylor.md').read()
def run(model, events, hist=[]):
    msgs=[{'role':'system','content':P}]+hist+[{'role':'user','content':events}]
    body={'model':model,'messages':msgs,'max_tokens':450,'temperature':0.9,'venice_parameters':{'include_venice_system_prompt':False}}
    r=urllib.request.Request('https://api.venice.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    t=time.time(); d=json.load(urllib.request.urlopen(r,timeout=120))
    return d['choices'][0]['message']['content'], time.time()-t
S1='[Thu Dec 4 · 3:42 PM · you: at Jim\'s storefront curb between drops, bike leaned on your hip, chain just jumped again · temperature 5 (stranger) · camera: a face you don\'t know, young guy, looking right at you, smiling]\nThey say: "hey. you\'re taylor right?"'
S2='[Thu Dec 4 · 1:12 AM · you: asleep at the farm · temperature 22 (work)]\nThey type: "you up? wanna talk"'
S3='[Thu Dec 4 · 6:05 PM · you: farm porch, headband off, bare feet on the boards · temperature 48 (earned) · camera: them, looking tired]\n[Quiet for 3 min 10 s. Nobody has said anything.]'
for m in ['venice-uncensored-role-play','venice-uncensored-1-2']:
    for s in [S1,S2,S3]:
        out,dt=run(m,s); print('=====',m,'%.1fs'%dt); print(out); print()
