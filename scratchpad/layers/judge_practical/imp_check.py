import numpy as np
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.int16)
og=L(S+'/venice_help/turnaround/final/clothed_front.png'); v2=L(S+'/venice_help/turnaround/v2/final/clothed_front_v2.png')
d=np.abs(og-v2).max(2); rows=np.where(d.max(1)>0)[0]
print('OG vs v2 differing rows', rows.min(), rows.max(), 'px', (d>0).sum())
ys,xs=np.where(d>0); print('diff bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
tee=np.asarray(Image.open(S+'/layers/A_layers2d/layers/15_tee.png'))[...,3]>0
A=S+'/layers/A_layers2d/impression/'
for n in ['barely_there','subtle','visible_tight_top']:
    o=L(A+f'front_v2_impression_{n}_NOT_CANON.png'); dd=np.abs(o-v2).max(2)
    ys,xs=np.where(dd>0)
    print(n,'changed',(dd>0).sum(),'gt3',(dd>3).sum(),'max',dd.max(),'outside tee',((dd>0)&~tee).sum(),'bbox',xs.min(),xs.max(),ys.min(),ys.max())
o1=L(A+'front_v2_impression_subtle_NOT_CANON.png'); o2=L(A+'front_ORIGINALFACE_impression_subtle_NOT_CANON.png')
print('ORIGFACE impression vs OG front changed', (np.abs(o2-og).max(2)>0).sum())
print('rows>=605 v2imp vs ogimp identical', (np.abs(o1-o2)[605:].max()==0))
# is current canon front identical to him_front_Apose?
try:
    ap=L(S+'/venice_help/him/him_front_Apose.png'); print('Apose shape',ap.shape, 'vs final front diff px', (np.abs(ap-og).max(2)>0).sum() if ap.shape==og.shape else 'shape differs')
except Exception as e: print(e)
