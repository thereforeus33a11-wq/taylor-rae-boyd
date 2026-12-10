import sys
from PIL import Image
import numpy as np
from collections import deque
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/front/'
name=sys.argv[1]; thr=float(sys.argv[2]); tgts=[tuple(map(int,t.split(','))) for t in sys.argv[3:]]
a=np.asarray(Image.open(S+name+'.png').convert('RGB')).astype(int)
L=a.mean(2); H,W=L.shape
m=L>thr
dev=np.abs(a-201).max(2)
for it in range(12):
  par=np.full((H,W),-1,dtype=np.int64); seen=np.zeros((H,W),bool)
  q=deque([(0,0)]); seen[0,0]=True; hit=None
  tset=set((y,x) for x,y in tgts)
  while q:
    y,x=q.popleft()
    if (y,x) in tset: hit=(y,x); break
    for dy,dx in ((1,0),(-1,0),(0,1),(0,-1)):
      yy,xx=y+dy,x+dx
      if 0<=yy<H and 0<=xx<W and m[yy,xx] and not seen[yy,xx]:
        seen[yy,xx]=True; par[yy,xx]=y*W+x; q.append((yy,xx))
  if hit is None: print('no more leaks'); break
  path=[]; p=hit[0]*W+hit[1]
  while p>0: path.append((p//W,p%W)); p=par[p//W,p%W]
  path=path[::-1]
  # entry: first pixel with dev>12, then along path find min-L point within next 80 steps
  i0=next(i for i,(y,x) in enumerate(path) if dev[y,x]>12)
  seg=path[i0:]
  # report coarse path
  print('leak',it,'entry',(path[i0][1],path[i0][0]),'path:',[(x,y) for y,x in seg[:400:20]])
  # block: find pixel on path with smallest L among those where the 5x5 neighbourhood has dark (L<60) pixels, nearest to entry
  blocked=False
  for (y,x) in seg:
    nb=L[max(0,y-3):y+4,max(0,x-3):x+4]
    if (nb<60).sum()>=3:
      yy,xx=np.ogrid[:H,:W]; m[(yy-y)**2+(xx-x)**2<=25]=False; print('   blocked at',(x,y),'L',L[y,x]); blocked=True; break
  if not blocked:
    y,x=seg[0]; yy,xx=np.ogrid[:H,:W]; m[(yy-y)**2+(xx-x)**2<=25]=False; print('   blocked entry',(x,y))
