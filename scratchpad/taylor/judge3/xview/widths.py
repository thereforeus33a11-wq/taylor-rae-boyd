from PIL import Image
import numpy as np, sys
fs=sys.argv[2:]; rows=[int(x) for x in sys.argv[1].split(',')]
for f in fs:
  a=np.asarray(Image.open(f).convert('RGB')).astype(int)
  bg=np.median(a[:20].reshape(-1,3),axis=0)
  fg=np.abs(a-bg).sum(2)>45
  out=[]
  for y in rows:
    r=fg[y]; 
    # segments
    segs=[];inside=False
    for x,v in enumerate(r):
      if v and not inside: s=x;inside=True
      if not v and inside:
        if x-s>8: segs.append((s,x))
        inside=False
    out.append(f'{y}:'+' '.join(f'{s}-{e}({e-s})' for s,e in segs))
  print(f.split('/')[-1][:30]); print('   '+'\n   '.join(out))
