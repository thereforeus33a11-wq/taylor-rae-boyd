# Make lobe-weight variants of fmaps/back.json (only blob weights of the buttock areas), each in its own folder.
import json, os, sys, itertools, copy
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/back'
v=json.load(open(D+'/fmaps/back.json'))
vars_=[]
for rI,rT,lT in itertools.product((0.58,0.62),(0.065,0.072),(0.068,0.075)):
    w=copy.deepcopy(v)
    R=w['areas']['butt_herright']['blobs']; Lb=w['areas']['butt_herleft']['blobs']
    R[2]['w']=rI; R[-1]['w']=rT; Lb[-1]['w']=lT
    name=f'var_{rI}_{rT}_{lT}'
    os.makedirs(D+'/work/fr/'+name,exist_ok=True)
    json.dump(w,open(D+'/work/fr/'+name+'/back.json','w'),indent=1)
    vars_.append(name)
print(' '.join(vars_))
