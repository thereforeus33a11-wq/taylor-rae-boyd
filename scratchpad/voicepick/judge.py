import json,base64,urllib.request,time,re,sys,glob,os,concurrent.futures as cf
KEY,OUT=sys.argv[1],sys.argv[2]
BRIEF="""You are casting a voice for an original character, Taylor Clementine: a 22-year-old woman from rural East Texas who works as a bike courier. She's dry, blunt and stern on the surface, kind underneath, a person of few words, with low patience for nonsense; goofy only around people she trusts. She talks in short spoken fragments ("Mornin'. You eat yet? Don't lie." / "Nope. You heard me."). The ideal voice: clearly a young adult woman in her early twenties, grounded (not squeaky, not deep), a little dry or gritty, confident and unbothered, believable saying "ain't" and "y'all". Wrong for her: bubbly/cheerleader, breathy/sultry, little-girl, polished corporate narrator, motherly, or theatrical.

Listen to this audition (a text-to-speech voice reading her lines) and score it. Reply with JSON only:
{"age_fit":1-10,"attitude_fit":1-10,"naturalness":1-10,"clarity":1-10,"overall_fit":1-10,"pitch":"low|low-mid|mid|mid-high|high","describe":"one sentence","wrong_because":"main mismatch, or empty"}"""
def ask(model,path):
    b64=base64.b64encode(open(path,'rb').read()).decode()
    body={'model':model,'messages':[{'role':'user','content':[{'type':'text','text':BRIEF},{'type':'input_audio','input_audio':{'data':b64,'format':'wav'}}]}],
          'max_tokens':3000,'temperature':0.3,'venice_parameters':{'include_venice_system_prompt':False}}
    for a in range(3):
        try:
            r=urllib.request.Request('https://api.venice.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
            t=json.load(urllib.request.urlopen(r,timeout=180))['choices'][0]['message']['content'] or ''
            m=re.search(r'\{[\s\S]*\}',t); return json.loads(m.group(0))
        except Exception as e: err=str(e)[:120]; time.sleep(3)
    return {'error':err}
key=json.load(open(KEY)); wavdir=os.path.join(os.path.dirname(os.path.abspath(KEY)),'wav')
REPS=int(os.environ.get('REPS','2'))
MODELS=['gemini-3-5-flash','gemini-4-neon','gemini-3-1-pro-preview']
jobs={}
with cf.ThreadPoolExecutor(6) as ex:
    for v in key:
        for m in MODELS:
            for rep in range(REPS): jobs[(v,m,rep)]=ex.submit(ask,m,f'{wavdir}/{v}.wav')
res={f'{v}|{m}|{r}':f.result() for (v,m,r),f in jobs.items()}
json.dump(res,open(OUT,'w'),indent=1)
rows=[]
for v,mix in key.items():
    sc=[x for k,x in res.items() if k.startswith(v+'|') and 'overall_fit' in x]
    if not sc: rows.append((0,v,mix,0,'')); continue
    avg=lambda f: sum(float(s[f]) for s in sc)/len(sc)
    tot=avg('overall_fit')*0.4+avg('attitude_fit')*0.25+avg('age_fit')*0.2+avg('naturalness')*0.15
    rows.append((round(tot,2),v,mix,len(sc),f"ovr {avg('overall_fit'):.1f} att {avg('attitude_fit'):.1f} age {avg('age_fit'):.1f} nat {avg('naturalness'):.1f} | "+'; '.join(sorted(set(s.get('pitch','') for s in sc)))+' | '+sc[0].get('wrong_because','')[:90]))
for r in sorted(rows,reverse=True): print(r[0], r[1], json.dumps(r[2]), 'n=%d'%r[3], r[4])
