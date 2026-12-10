import sys, json; sys.dont_write_bytecode=True; sys.path.insert(0,'.')
import build5 as b5
from build5 import np, tolab
from PIL import Image
cfg = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
for k, v in cfg.items(): setattr(b5, k, [tuple(x) for x in v] if isinstance(v[0], list) else v)
B=np.array(Image.open('stage/nofix6/T8_E1.png').convert('RGB')).astype(np.float32)
T7=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/T7_E1.png').convert('RGB')).astype(np.float32)
O=b5.fix6_new(B)
a7=tolab(T7)[...,1]; aB=tolab(B)[...,1]; lO=tolab(O); aO=lO[...,1]
sk=(b5.skin_now(O)>0)&(lO[...,0]>55)
def m(x,y,r):
    s=np.s_[y-r:y+r+1,x-r:x+r+1]; k=sk[s]
    return dict(cov=round(float(k.mean()),2), vsT7_all=round(float((aO-a7)[s].mean()),2), vsT7_sk=round(float((aO-a7)[s][k].mean()),2) if k.any() else None,
                own_sk=round(float((aO-aB)[s][k].mean()),2) if k.any() else None)
for (x,y,*_) in b5.ELB: print('elb',(x,y),m(x,y,10))
g=(aO-a7)>3
print('gain>3 vs T7: L',int(g[860:1000,480:660].sum()),'R',int(g[860:1000,1280:1440].sum()))
for p,op in zip(b5.KNU,b5.KNU_OP): print('knu',p,op,m(*p,3))
for p,op in zip(b5.TIP,b5.TIP_OP): print('tip',p,op,m(*p,3))
np.save('stage/tune_O.npy', O.astype(np.float32))
