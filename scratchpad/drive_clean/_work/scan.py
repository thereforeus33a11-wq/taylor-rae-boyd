import re,sys,os,json
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
m=json.load(open(S+'voice9/data/manifest.json'))['source']
raw=' '.join(str(m.get(k,'')) for k in ('item','file','url','attribution'))
toks=set(t.lower() for t in re.split(r'[^A-Za-z]+',raw) if len(t)>=4)
safe={'everyday','superhumans','podcast','episode','houma','louisiana','archive','https','http','details','download','org','creativecommons','licenses','attribution','licence','license','show','notes','guest','from','with','name','drop','give','that','this','long','part','audio','internet','superhuman','www','by','the','mp3','ogg','flac','wav','item','file','url','sound','radio','epis','talk','life','business','owner','women','woman','mother','mom','stories','story','interview','season','tags','creative','commons','under','used','keep','please','as','you','your','our','use'}
toks-= safe
pats={
 'email':re.compile(r'[A-Za-z0-9._%+-]+@(gmail|googlemail|yahoo|outlook|hotmail)\.com',re.I),
 'claude_id':re.compile(r'claude-(opus|sonnet|haiku|fable)|\b(Opus|Sonnet|Haiku|Fable) ?5\b|model: ?\'(sonnet|opus|haiku)\'',re.I),
 'secret':re.compile(r'(Bearer\s+[A-Za-z0-9._-]{12,}|Authorization:\s*\S{8,}|\bsk-[A-Za-z0-9]{16,}|rpa_[A-Za-z0-9]{12,}|api[_-]?key\s*[:=]\s*\S{12,})',re.I),
 'excluded':re.compile(r'cb07da2d|abacf999|Kisaragi',re.I),
 'scratch':re.compile(r'/tmp/claude-0|/root/\.claude|/home/user/kyoko-agent'),
}
tokre=re.compile(r'\b('+'|'.join(map(re.escape,sorted(toks)))+r')\b',re.I) if toks else None
tot={}
for root,_,fs in os.walk(sys.argv[1]):
    if '/_work' in root: continue
    for f in fs:
        p=os.path.join(root,f)
        try: t=open(p,encoding='utf-8',errors='replace').read()
        except: continue
        res={k:len(r.findall(t)) for k,r in pats.items()}
        if tokre: res['private_name']=len(tokre.findall(t))
        res={k:v for k,v in res.items() if v}
        if res: print(p.replace(sys.argv[1],''),res)
print('tokens checked:',len(toks))
