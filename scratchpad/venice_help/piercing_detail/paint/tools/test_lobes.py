import sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from render import Torus, rot, zflip
from pieces_hoops import *
from canon_masks import canon_mask, BOX
from common import skin, lineart
from preview import sheet
canon=np.asarray(Image.open('../../him/him_front_Apose.png').convert('RGB')).astype(float); cu8=canon.astype(np.uint8)
def tgt(key,seed,box):
    m=canon_mask(cu8,key); lab,n=ndi.label(m); bx=BOX[key]; l=lab[int(seed[1])-bx[1],int(seed[0])-bx[0]]; m=lab==l
    T=np.zeros((box[3]-box[1],box[2]-box[0]),bool); T[bx[1]-box[1]:bx[3]-box[1],bx[0]-box[0]:bx[2]-box[0]]=m; return T
def grow(b,k=3): return (b[0]-k,b[1]-k,b[2]+k,b[3]+k)
EAR=(0.805,0.732,0.722)
rows=[]
for flip in (0,1):
    out=canon.copy(); ch=np.zeros(canon.shape[:2],bool)
    for key,seed,p in (('lobeL',(965,430),[961.8,429.24,9.35,3.38,17.74,69.67,30.73]),('lobeR',(729,445),[731.87,449.45,7.56,3.18,55.84,41.38,38.36])):
        b=grow(BOX[key]); T=tgt(key,seed,b); sub=canon[b[1]:b[3],b[0]:b[2]]
        occ=(skin(sub)|lineart(sub))&~ndi.binary_dilation(T,iterations=1)
        M=rot(*p[4:]); M=zflip(M) if flip else M
        hoop(out,ch,b,[Torus((p[0],p[1],0),p[2],p[3]+0.35,M)],DARK_CHROME,T,occl1x=occ,shadow_factor=EAR,clip1x=T)
    b=grow(BOX['midhelix']); T=tgt('midhelix',(997,390),b)
    hoop(out,ch,b,[Torus((996.6,387.9,0),5.6,3.0,rot(88 if not flip else -88,0,39))],DARK_CHROME,T,shadow_factor=EAR,gain_fn=lambda phi: default_gain(phi,dash_at=40,dash_w=10))
    sheet(canon,out,[(944,404,976,448),(714,426,752,466),(980,372,1012,402)],'work/t_lobes_%d.png'%flip,Z=7)
