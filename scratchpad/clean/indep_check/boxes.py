from load import *
from scipy import ndimage as nd
F={v:fin(v) for v in V}
def bb(m):
    lab,n=nd.label(nd.binary_dilation(m,iterations=8))
    out=[]
    for s in nd.find_objects(lab):
        out.append((s[1].start,s[0].start,s[1].stop,s[0].stop, int(m[s].sum())))
    return out
for a in V:
  for b in V:
    if a<b:
      d=np.abs(F[a]-F[b]).max(2)
      print('final',a,b,'n>0',int((d>0).sum()),'boxes',bb(d>0))
