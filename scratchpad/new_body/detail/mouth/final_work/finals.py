import numpy as np, os, json, hashlib
from PIL import Image
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/'
M=D+'mouth/'
op=lambda p: np.array(Image.open(p).convert('RGB'))
BOX=np.array(Image.open(M+'measure/box.png'))>0
T7={e:op(D+'v3/T7_%s.png'%e) for e in ('E1','E2')}
T8={e:op(D+'v4/T8_%s.png'%e) for e in ('E1','E2')}
rep={}
for e in ('E1','E2'):
    rep['T7_%s_vs_T8_%s_box_diff_px'%(e,e)]=int(np.any(T7[e][BOX]!=T8[e][BOX],1).sum())
rep['T8_E1_vs_T8_E2_box_diff_px']=int(np.any(T8['E1'][BOX]!=T8['E2'][BOX],1).sum())
rep['T7_E2_vs_T8_E1_box_diff_px']=int(np.any(T7['E2'][BOX]!=T8['E1'][BOX],1).sum())
assert all(v==0 for v in rep.values()), rep
for v in ('MA','MB'):
    a=op(M+'mouth_%s.png'%v)
    mask=np.array(Image.open(M+'mouth_%s_mask.png'%v))>0
    d=np.any(a!=T7['E2'],2)
    assert (d==mask).all() and not (mask&~BOX).any()
    rep[v+'_mask_px']=int(mask.sum())
    for e in ('E1','E2'):
        b=T8[e].copy(); b[mask]=a[mask]
        out=M+'final_%s_%s.png'%(e,v)
        Image.fromarray(b).save(out)  # no info -> IHDR/IDAT/IEND only
        chk=op(out); dd=np.any(chk!=T8[e],2)
        rep['final_%s_%s'%(e,v)]={'diff_vs_T8_%s_px'%e:int(dd.sum()),'outside_mask':int((dd&~mask).sum()),'outside_box':int((dd&~BOX).sum()),
            'equals_prior_T8_file':bool((chk==op(M+'T8_%s_%s.png'%(e,v))).all()),'size':list(chk.shape[1::-1])}
# chunk check
def chunks(p):
    b=open(p,'rb').read(); i=8; out=[]
    while i<len(b):
        n=int.from_bytes(b[i:i+4],'big'); out.append(b[i+4:i+8].decode()); i+=12+n
    return sorted(set(out))
for e in ('E1','E2'):
    for v in ('MA','MB'):
        rep['final_%s_%s'%(e,v)]['chunks']=chunks(M+'final_%s_%s.png'%(e,v))
print(json.dumps(rep,indent=1)); json.dump(rep,open('finals.json','w'),indent=1)
