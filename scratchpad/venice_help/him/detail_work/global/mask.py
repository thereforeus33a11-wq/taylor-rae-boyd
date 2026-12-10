from PIL import Image, ImageFilter
import numpy as np
P='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/venice_help/him/'
im=Image.open(P+'him_front_Apose.png').convert('RGB')
a=np.array(im).astype(int)
H,W,_=a.shape
# background model: per-row median of the outer 60px columns on each side, linearly interpolated across x
left=np.median(a[:, :60],axis=1); right=np.median(a[:, -60:],axis=1)
xs=np.linspace(0,1,W)[None,:,None]
bg=left[:,None,:]*(1-xs)+right[:,None,:]*xs
d=np.abs(a-bg).max(axis=2)
mask=d>22
# clean
mi=Image.fromarray((mask*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(7))
mask=np.array(mi)>128
np.save(P+'detail_work/global/mask.npy',mask)
Image.fromarray((mask*255).astype(np.uint8)).save(P+'detail_work/global/mask.png')
rows=np.where(mask.any(1))[0]; cols=np.where(mask.any(0))[0]
print('rows',rows.min(),rows.max(),'cols',cols.min(),cols.max())
