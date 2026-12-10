import numpy as np, hashlib
from PIL import Image
R='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/'
def L(p):
    im=Image.open(p); print(p.split('scratchpad/')[1], im.mode, im.size); return np.asarray(im.convert('RGB')).astype(int)
def box(m):
    ys,xs=np.nonzero(m)
    return (int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max())) if len(ys) else None
for v in ['front','back','hisleft','hisright']:
    a=L(R+'fly_closed/final/clothed_%s.png'%v); b=L(R+'bulge_match/final/clothed_%s.png'%v)
    ch=(a!=b).any(2)
    print(v,'changed px',int(ch.sum()),'box',box(ch),'max abs',int(np.abs(a-b).max()))
    np.save('ch_%s.npy'%v,ch)
mb=np.asarray(Image.open(R+'bulge_match/check/bulge_mask_hisleft.png'))
print('bulge mask', mb.shape, mb.dtype, np.unique(mb))
mb=mb>127
ch=np.load('ch_hisleft.npy')
print('bulge mask px',int(mb.sum()),'box',box(mb),'changed outside',int((ch&~mb).sum()))
d=np.load(R+'bulge_match/work_arm/proof_arm_masks.npz')
MBm=d['M_B_mirrored']; MB=MBm[:,::-1]
chr_=np.load('ch_hisright.npy')
print('arm mask px',int(MB.sum()),'box',box(MB),'changed outside',int((chr_&~MB).sum()))
print('arm changed mirrored equals npz', bool((chr_[:,::-1]==d['changed_mirrored']).all()))
