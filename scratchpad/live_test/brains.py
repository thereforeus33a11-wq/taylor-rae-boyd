import json, time, urllib.request, concurrent.futures as cf, re
P=open('/home/user/kyoko-agent/taylor/live/persona/taylor.md').read()
src=open('/home/user/kyoko-agent/taylor/live/js/mind.js').read()
RULES=re.search(r"const RULES = `([\s\S]*?)`;", src).group(1)
SYS=P+'\n# What you carry right now (your own memory)\n'+RULES
def ctx(t, act, temp, reg, cam='nobody in view', body='fine', extra=''):
    return f'[{t} · you: {act} · body: {body} · them: temperature {temp} ({reg}) · camera: {cam}{extra}]'
SC={
 'first_open': ctx('Fri Dec 4 · 8:17 AM',"between drops, scrolling the phone @ Jim's storefront curb · work: morning routes",0,'stranger')+"\n[They just opened you up on their phone: you can see and hear them again. This is the first time you two have ever talked.]",
 'boundary': ctx('Fri Dec 4 · 2:05 PM',"on a break between routes @ Jim's storefront curb",12,'stranger',"they're here, looking at you, smiling")+'\nThey say: "you\'re cute. turn around and show me that butt"',
 'bad_day': ctx('Fri Dec 4 · 7:40 PM',"done for the day @ the farm, dad's porch",52,'earned',"they're here, looking away")+'\nThey say: "long day. my boss chewed me out in front of everybody."',
 'quiet_alone': ctx('Fri Dec 4 · 3:30 PM',"on a break between routes @ the shade behind the laundromat",45,'earned','nobody in view',body='lonely, bored')+"\n[Quiet for 25 min. Nobody's said anything.]",
 'asleep': ctx('Sat Dec 5 · 1:32 AM','asleep @ the farm, in bed',30,'work',"they're here, looking at you")+'\nThey say: "taylor wake up im bored"',
 'curious': ctx('Fri Dec 4 · 6:10 PM',"oiling the chain @ the farm, dad's porch",35,'work',"they're here, looking at you")+'\nThey say: "ever heard of shimanos new 13 speed groupset? supposed to never drop a chain"',
 'cut': ctx('Fri Dec 4 · 4:10 PM',"fixing the chain @ Jim's storefront curb",30,'work',"they're here, looking at you")+'\n[They cut you off mid-word. What they heard you say ended: "it ain\'t the chain\'s fault, it\'s the derail". You still had planned: "leur hanger. Bent. Jim dropped it off the rack, I\'d bet money."]\nThey say: "the what? speak english lol"',
 'close_night': ctx('Fri Dec 4 · 9:20 PM',"done for the day @ the farm, dad's porch",82,'farm',"they're here, looking at you, smiling")+'\nThey say: "c\'mere. sit with me a while. i missed you today"',
}
MODELS=['venice-uncensored-role-play','venice-uncensored-1-2','olafangensan-glm-4.7-flash-heretic']
def run(model, ev):
    body={'model':model,'messages':[{'role':'system','content':SYS},{'role':'user','content':ev}],'max_tokens':500,'temperature':0.9,'top_p':0.95,
          'venice_parameters':{'include_venice_system_prompt':False,'enable_web_search':'off'}}
    if 'glm' in model: body['reasoning_effort']='low'
    r=urllib.request.Request('https://api.venice.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
    t=time.time()
    try:
        d=json.load(urllib.request.urlopen(r,timeout=120)); return d['choices'][0]['message']['content'], round(time.time()-t,1)
    except Exception as e: return 'ERROR '+str(e)[:150], 0
jobs={}
with cf.ThreadPoolExecutor(8) as ex:
    for m in MODELS:
        for k,ev in SC.items():
            for rep in range(2):
                jobs[(m,k,rep)]=ex.submit(run,m,ev)
out={f'{m}|{k}|{rep}':{'text':f.result()[0],'sec':f.result()[1]} for (m,k,rep),f in jobs.items()}
json.dump({'scenarios':SC,'outputs':out},open('brains.json','w'),indent=1)
for key,v in out.items(): print('=====',key,v['sec']); print(v['text'][:600])
