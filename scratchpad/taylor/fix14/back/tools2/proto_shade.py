import sys; sys.path.insert(0,sys.path[0])
from geo import *
from shade import *
P=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
tag=sys.argv[2] if len(sys.argv)>2 else 'proto'
F=fields(P)
I=F['I']
Ia=P.get('Ia',0.30); Ib=P.get('Ib',0.85)
v=smoothstep(Ia,Ib,I)**P.get('gam',1.0)
B=L('work/bare_clean.png')
r=gr(B); tan=(r<0.75).astype(np.float32)
TL=np.array([228,163,138.]); TS=np.array([183,115,92.])
PL=np.array([246,209,182.]); PS=np.array([216,168,139.])
lit=TL*tan[...,None]+PL*(1-tan[...,None]); sh=TS*tan[...,None]+PS*(1-tan[...,None])
NEW=sh+(lit-sh)*v[...,None]
sk=isskin(B)&~((B[...,2]<B[...,1]-25)&(B[...,0]>200)&(B[...,1]>170))
out=B.copy(); m=sk&(F['yy']>880)&(F['yy']<1250); out[m]=NEW[m]
S(out[820:1300,540:1120],f'r2/{tag}.png')
