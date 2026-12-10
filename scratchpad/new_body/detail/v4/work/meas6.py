import sys, numpy as np; from PIL import Image
from skimage.color import rgb2lab
D='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/new_body/'
pts={'elbows':[(566,928),(1366,930)],'crooks':[(600,950),(1324,958)],
 'knuckles':[(210,1306),(252,1304),(292,1322),(323,1339),(1612,1306),(1652,1310),(1692,1320),(1722,1333)],
 'tips':[(163,1396),(218,1425),(272,1420),(318,1394),(1772,1354),(1740,1386),(1682,1399),(1612,1390)]}
A=rgb2lab(np.asarray(Image.open(D+'tall5/T5.png').convert('RGB'))/255.)
for f in sys.argv[1:]:
    X=rgb2lab(np.asarray(Image.open(f).convert('RGB'))/255.)
    out=[]
    for k,v in pts.items():
        d=[np.linalg.norm(X[y-1:y+2,x-1:x+2].reshape(-1,3).mean(0)-A[y-1:y+2,x-1:x+2].reshape(-1,3).mean(0)) for x,y in v]
        da=[(X[y-1:y+2,x-1:x+2,1]-A[y-1:y+2,x-1:x+2,1]).mean() for x,y in v]
        out.append(f'{k}: dE vs T5 {np.mean(d):.1f}, da* {np.mean(da):+.1f}')
    print(f.split('/')[-1],' | '.join(out))
