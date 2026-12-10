import numpy as np
from PIL import Image
from scipy import ndimage as ndi
T='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/turnaround/final/'
a=np.asarray(Image.open(T+'clothed_front.png').convert('RGB')).astype(np.int32)
H,W,_=a.shape
border=np.concatenate([a[:20].reshape(-1,3),a[:,:20].reshape(-1,3),a[:,-20:].reshape(-1,3)])
bg=np.median(border,axis=0); print('bg',bg)
d=np.sqrt(((a-bg)**2).sum(-1))
m=d>28
m=ndi.binary_opening(m,iterations=2)
lab,n=ndi.label(m); sizes=ndi.sum(m,lab,range(1,n+1)); big=np.argmax(sizes)+1
fig=lab==big
rows=np.where(fig.any(1))[0]; cols=np.where(fig.any(0))[0]
print('figure rows',rows.min(),rows.max(),'cols',cols.min(),cols.max())
np.save('/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/adult_cues/measure/work/fig_front.npy',fig)
# crown x position
ys=rows.min(); print('crown x at top row', np.where(fig[ys])[0][[0,-1]])
# soles: lowest rows per boot
for y in range(2440,2470,2):
    xs=np.where(fig[y])[0]; print('sole row',y,len(xs), xs[[0,-1]] if len(xs) else '')
# choker: very dark pixels (sum<40) in x 780-920, y 480-600
dark=(a.sum(-1)<45)
for y in range(490,580,2):
    xs=np.where(dark[y,760:940])[0]+760
    print('dark',y,len(xs),(xs.min(),xs.max()) if len(xs) else '')
