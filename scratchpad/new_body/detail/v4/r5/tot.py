import sys, json; sys.dont_write_bytecode=True; sys.path.insert(0,'.')
import build5 as b5
from build5 import np, tolab
from PIL import Image
cfg = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
for k, v in cfg.items(): setattr(b5, k, [tuple(x) for x in v] if isinstance(v[0], list) else v)
B=np.array(Image.open('stage/nofix6/T8_E1.png').convert('RGB')).astype(np.float32)
T5=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/tall5/T5.png').convert('RGB')).astype(np.float32)
T7=np.array(Image.open('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/detail/v3/T7_E1.png').convert('RGB')).astype(np.float32)
l5=tolab(T5); lB=tolab(B); O=b5.fix6_new(B); lo=tolab(O); l7=tolab(T7)
sk=(b5.skin_now(O)>0)&(lo[...,0]>55)
def m(x,y,r):
    s=np.s_[y-r:y+r+1,x-r:x+r+1]; k=sk[s]
    f=lambda A,Bb: round(float((A[...,1]-Bb[...,1])[s][k].mean()),1)
    return f'base-T5 {f(lB,l5):+5.1f}  new-T5 {f(lo,l5):+5.1f}  new-T7 {f(lo,l7):+5.1f}  a* {float(lo[...,1][s][k].mean()):4.1f}'
for (x,y,*_) in b5.ELB: print('elb',(x,y),m(x,y,10))
for p,op in zip(b5.KNU,b5.KNU_OP): print('knu',p,op,m(*p,3))
for p,op in zip(b5.TIP,b5.TIP_OP): print('tip',p,op,m(*p,3))
