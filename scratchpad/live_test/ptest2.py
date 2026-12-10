import json, sys, time, urllib.request
exec(open('ptest.py').read().split('S1=')[0])
def run2(model, events, hist=[], extra={}):
    msgs=[{'role':'system','content':P}]+hist+[{'role':'user','content':events}]
    body={'model':model,'messages':msgs,'max_tokens':600,'temperature':0.9,'venice_parameters':{'include_venice_system_prompt':False, **extra}}
    if 'glm' in model: body['reasoning_effort']='low'
    r=urllib.request.Request('https://api.venice.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    t=time.time()
    try: d=json.load(urllib.request.urlopen(r,timeout=120))
    except Exception as e: return 'ERR '+str(e)[:200], 0
    return d['choices'][0]['message']['content'], time.time()-t
S1='[Thu Dec 4 · 3:42 PM · you: at Jim\'s storefront curb between drops, bike leaned on your hip, chain just jumped again · temperature 5 (stranger) · camera: a face you don\'t know, young guy, looking right at you, smiling]\nThey say: "hey. you\'re taylor right?"'
H=[{'role':'user','content':'[Thu Dec 4 · 4:10 PM · you: Jim\'s curb, fixing the chain · temperature 30 (work) · camera: them, watching your hands]\nThey say: "what\'s wrong with it anyway"'},
   {'role':'assistant','content':'<feel>annoyed 0.6</feel><look>down</look><say>Chain keeps hoppin\' off the big cog.</say><say>Three times this week, and it ain\'t the chain\'s fault, it\'s the derail— </say>'}]
S4='[4:10 PM · they cut you off mid-word while you were saying "it ain\'t the chain\'s fault, it\'s the derail—". You still had planned: "derailleur hanger. Bent. Jim dropped it off the rack, I\'d bet money."]\nThey say: "wait, the what? speak english lol"'
for m in ['olafangensan-glm-4.7-flash-heretic','venice-uncensored-role-play']:
    for s,h in [(S1,[]),(S4,H)]:
        out,dt=run2(m,s,h); print('=====',m,'%.1fs'%dt); print(out); print()
