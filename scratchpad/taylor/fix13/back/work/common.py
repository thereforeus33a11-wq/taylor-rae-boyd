import numpy as np, cv2
from PIL import Image, ImageDraw
W,H=1664,2496
WORK='/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix13/back/work'
def load(p): return np.array(Image.open(p).convert('RGB')).astype(np.float32)
def save(a,p): Image.fromarray(np.clip(a+0.5,0,255).astype(np.uint8)).save(p)
def lum(a): return a.mean(2)
def bgmask(a):
    l=a.mean(2); s=a.max(2)-a.min(2)
    cand=((l>150)&(s<28)).astype(np.uint8)
    n,lab=cv2.connectedComponents(cand,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    return np.isin(lab,list(border))
def poly(pts,shape=(H,W)):
    im=Image.new('L',(shape[1],shape[0]),0); ImageDraw.Draw(im).polygon([tuple(map(float,p)) for p in pts],fill=255)
    return np.array(im)>127
def feather(m,s):
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
def clothes_alpha():
    return np.array(Image.open('/home/user/kyoko-agent/taylor/bare_v12/back_clothes_layer.png')).astype(np.float32)[...,3]/255.
BG=None
def bgimg():
    return np.load(WORK+'/A1.png.bg.npy').astype(np.float32)
INK=np.array([20,11,14],np.float32)
def bgmask2(a,tol=14):
    bgi=bgimg()
    cand=(np.abs(a-bgi).max(2)<tol).astype(np.uint8)
    n,lab=cv2.connectedComponents(cand,connectivity=4)
    border=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])))-{0}
    return np.isin(lab,list(border))
