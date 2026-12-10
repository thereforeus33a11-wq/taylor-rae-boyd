import sys, json, numpy as np; from PIL import Image
from skimage.color import rgb2lab
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
dots=json.load(open(D+'detail/v3/work/build_skin3_log.json'))['face_dots']
def m(f):
    X=rgb2lab(np.asarray(Image.open(f).convert('RGB'))[330:430,840:1080]/255.)
    res=[]
    for (x,y,d,al,sh) in dots:
        xi,yi=int(round(x))-840,int(round(y))-330
        c=X[yi-1:yi+2,xi-1:xi+2].reshape(-1,3).mean(0)
        r=int(d)+4
        ring=np.concatenate([X[yi-r,xi-r:xi+r+1],X[yi+r,xi-r:xi+r+1],X[yi-r:yi+r+1,xi-r],X[yi-r:yi+r+1,xi+r]]).mean(0)
        res.append((np.linalg.norm(c-ring), c[0]-ring[0], np.hypot(c[1],c[2]), np.degrees(np.arctan2(c[2],c[1]))))
    return np.array(res)
for f in sys.argv[1:]:
    r=m(f); print(f.split('/')[-1],'mean dE %.1f  dL %.1f  chroma %.1f  hue %.0f   lit-side dE %.1f shadow dE %.1f'%(r[:,0].mean(),r[:,1].mean(),r[:,2].mean(),r[:,3].mean(),
      r[[i for i,d in enumerate(dots) if not d[4]],0].mean(), r[[i for i,d in enumerate(dots) if d[4]],0].mean()))
