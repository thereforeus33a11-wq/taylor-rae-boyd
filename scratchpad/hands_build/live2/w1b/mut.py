import subprocess, sys, shutil, os
M=sys.argv[1]+'/app'
mind=M+'/js/mind.js'; guards=M+'/js/guards.js'
orig={p:open(p).read() for p in (mind,guards)}
h3guards=subprocess.run(['git','-C','/','--version'],capture_output=True)  # unused
muts=[
 ('M1 _finish without choseQuiet', mind, "&& att && att.choseQuiet && !att.failed", "&& att && !att.failed"),
 ('M2 choseQuiet without the length check', mind, "att.choseQuiet = chose && !!att.ended && att.finish !== 'length';", "att.choseQuiet = chose && !!att.ended;"),
 ('M3 any silent turn is quiet', mind, "&& att && att.choseQuiet && !att.failed", "&& att && (att.choseQuiet || !rec.spoke) && !att.failed"),
 ('M4 hold ignores the honesty switch', mind, "lookupAsk: honest && (kind !== 'addressed'", "lookupAsk: (kind !== 'addressed'"),
 ('M5 H3 wide CHECKABLE_ASK back', guards, None, None),
]
for name,p,a,b in muts:
    for q,t in orig.items(): open(q,'w').write(t)
    t=orig[p]
    if a is None:
        i=t.index('export const CHECKABLE_ASK'); j=t.index("].join('|')",i)
        wide = """export const CHECKABLE_ASK = new RegExp(String.raw`\\b(?:` + [
  String.raw`(?:rain|snow|storm|hot)\\w*\\b(?:\\s+[\\w']+){0,3}?\\s+${WHEN_WORDS}`,
  String.raw`${WHEN_WORDS}\\b(?:\\s+[\\w']+){0,3}?\\s+(?:rain|snow|storm|hot)`,
  String.raw`scores?`, String.raw`prices?`, String.raw`priced`, String.raw`costs?`, String.raw`how\\s+much`,
  String.raw`when\\s+(?:does|do|did)`,
  String.raw`(?:is|are)\\b[^.?!]{0,30}\\b(?:open|closed)`,
  String.raw`(?:opens?|closes?|opening|closing)\\s+(?:at|on|today|tonight|tomorrow|till|until|late|early|for|hours)`,
  String.raw`open\\s+(?:today|tonight|tomorrow|now|late|till|until|on)`,
  String.raw`what\\s+time`, String.raw`who\\s+won`,
"""
        t=t[:i]+wide+t[j:]
    else:
        assert t.count(a)==1,(name,t.count(a)); t=t.replace(a,b)
    open(p,'w').write(t)
    out=''
    for f in ('tests/unit/mind/freewill.test.mjs','tests/unit/mind/guards.test.mjs'):
        r=subprocess.run(['node','--test',f],cwd=M,capture_output=True,text=True,env={**os.environ,'TZ':'UTC'})
        out+=r.stdout
    fails=[l for l in out.splitlines() if l.startswith('not ok')]
    print(name,'->',len(fails),'failing:'); [print('   ',l) for l in fails]
for q,t in orig.items(): open(q,'w').write(t)
