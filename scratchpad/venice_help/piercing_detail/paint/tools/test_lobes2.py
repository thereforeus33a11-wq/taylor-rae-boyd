import sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from pieces_hoops import *
from strokes import strokes_layer
from lobes import LOBE_L, LOBE_R, lobe_gain
from canon_masks import canon_mask, BOX
from common import skin, lineart
from preview import sheet
canon=np.asarray(Image.open('../../him/him_front_Apose.png').convert('RGB')).astype(float); cu8=canon.astype(np.uint8)
def tgt(key,seed,box):
    m=canon_mask(cu8,key); lab,n=ndi.label(m); bx=BOX[key]; l=lab[int(seed[1])-bx[1],int(seed[0])-bx[0]]; m=lab==l
    T=np.zeros((box[3]-box[1],box[2]-box[0]),bool); T[bx[1]-box[1]:bx[3]-box[1],bx[0]-box[0]:bx[2]-box[0]]=m; return T
def grow(b,k=3): return (b[0]-k,b[1]-k,b[2]+k,b[3]+k)
EAR=(0.805,0.732,0.722)
out=canon.copy(); ch=np.zeros(canon.shape[:2],bool)
pal=dict(DARK_CHROME); pal['miss']=np.array([0x1E,0x18,0x1A],float)
for key,seed,D in (('lobeL',(965,430),LOBE_L),('lobeR',(729,445),LOBE_R)):
    b=grow(BOX[key]); T=tgt(key,seed,b); sub=canon[b[1]:b[3],b[0]:b[2]]
    occ=(skin(sub)|lineart(sub))&~ndi.binary_dilation(T,iterations=1)
    col,vis,depth,N,Tt,sid=strokes_layer(b,D['strokes'],pal,gain_fn=lobe_gain(D['centre']))
    hoop(out,ch,b,dict(col=col,vis=vis,depth=depth,N=N),pal,T,occl1x=occ,shadow_factor=EAR,centre=D['centre'],
         clip1x=None)
sheet(canon,out,[(944,404,976,448),(714,426,752,466)],'work/t_lobes2.png',Z=8)
