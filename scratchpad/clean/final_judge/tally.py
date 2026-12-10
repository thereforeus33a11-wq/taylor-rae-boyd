import json
R=json.load(open('raters.json')); K=json.load(open('../judge_key.json'))['crops']
methods=['A_cugan','A_w2xswin','B','C','D']
tab={}
for ri,r in enumerate(R):
  for c in r:
    opts=K[c['folder']]['options']
    m={int(k.split('_')[1]):v['method'] for k,v in opts.items()}
    for s in c['scores']:
      tab[(c['folder'],m[s['option']],ri)]=s
    tab[(c['folder'],'ship',ri)]=m[c['ship']]
out={}
for meth in methods:
  rows=[];ok=True;fails=[]
  for cr in sorted(K):
    o=[tab[(cr,'original_lanczos2x',ri)]['crisp'] for ri in range(3)]
    s=[tab[(cr,meth,ri)] for ri in range(3)]
    d=[s[i]['crisp']-o[i] for i in range(3)]
    a=sum(x>=2 for x in d)>=2; b=all(x['faithful']>=8 for x in s); cc=all(x['artefacts']>=7 for x in s)
    rows.append(dict(crop=cr,crisp=[x['crisp'] for x in s],orig_crisp=o,delta=d,faithful=[x['faithful'] for x in s],artefacts=[x['artefacts'] for x in s],a=a,b=b,c=cc))
    for n,v in (('a',a),('b',b),('c',cc)):
      if not v: fails.append(f'{cr}:{n}')
  mc=sum(sum(r['crisp']) for r in rows)/15; mf=sum(sum(r['faithful']) for r in rows)/15; ma=sum(sum(r['artefacts']) for r in rows)/15
  out[meth]=dict(rows=rows,fails=fails,pass_abc=not fails,mean_crisp=round(mc,2),mean_faithful=round(mf,2),mean_art=round(ma,2))
  print(meth,'PASS' if not fails else 'FAIL',len(fails),'mean crisp/faith/art',round(mc,2),round(mf,2),round(ma,2))
  for r in rows: print('  ',r['crop'],'crisp',r['crisp'],'d',r['delta'],'faith',r['faithful'],'art',r['artefacts'],'abc',r['a'],r['b'],r['c'])
o=[tab[(cr,'original_lanczos2x',ri)]['crisp'] for cr in sorted(K) for ri in range(3)]
print('orig mean crisp',sum(o)/15, 'faith',sum(tab[(cr,'original_lanczos2x',ri)]['faithful'] for cr in sorted(K) for ri in range(3))/15,'art',sum(tab[(cr,'original_lanczos2x',ri)]['artefacts'] for cr in sorted(K) for ri in range(3))/15)
for cr in sorted(K): print(cr,'ships',[tab[(cr,'ship',ri)] for ri in range(3)])
json.dump({k:v for k,v in out.items()},open('tally.json','w'),indent=1)
