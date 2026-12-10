import sys,numpy as np, cv2
from PIL import Image
S='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad'
def fin(v='E2_MB'): return np.asarray(Image.open(f'{S}/new_body/detail/mouth/final_{v}.png').convert('RGB'))
def m2(v='E2_MB',d=f'{S}/clean/master_2x'): return np.asarray(Image.open(f'{d}/final_{v}_2x.png').convert('RGB'))
def up2(a): return cv2.resize(a,(a.shape[1]*2,a.shape[0]*2),interpolation=cv2.INTER_CUBIC)
def zoom(a,k): return cv2.resize(a,(a.shape[1]*k,a.shape[0]*k),interpolation=cv2.INTER_NEAREST)
def panel(imgs,k,out):
    ims=[zoom(i,k) for i in imgs]; sep=np.zeros((ims[0].shape[0],6,3),np.uint8); sep[:]=(255,0,255)
    row=[]; 
    for i in ims: row+= [i,sep]
    Image.fromarray(np.concatenate(row[:-1],1)).save(out)
