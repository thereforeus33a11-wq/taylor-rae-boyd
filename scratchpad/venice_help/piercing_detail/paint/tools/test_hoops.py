import sys; sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from render import Torus, rot
from pieces_hoops import *
from canon_masks import canon_mask, BOX
from common import skin, lineart
from preview import sheet
canon=np.asarray(Image.open('../../him/him_front_Apose.png').convert('RGB')).astype(float)
cu8=canon.astype(np.uint8)
def tgt(key,seed,box):
    m=canon_mask(cu8,key); lab,n=ndi.label(m); bx=BOX[key]; l=lab[int(seed[1])-bx[1],int(seed[0])-bx[0]]; m=lab==l
    T=np.zeros((box[3]-box[1],box[2]-box[0]),bool); T[bx[1]-box[1]:bx[3]-box[1],bx[0]-box[0]:bx[2]-box[0]]=m; return T
def grow(b,k=3): return (b[0]-k,b[1]-k,b[2]+k,b[3]+k)
EAR=(0.805,0.732,0.722)
sign=float(sys.argv[1]) if len(sys.argv)>1 else 1
outs=[]
out=canon.copy(); ch=np.zeros(canon.shape[:2],bool)
# lobe L
b=grow(BOX['lobeL']); T=tgt('lobeL',(965,430),b); sub=canon[b[1]:b[3],b[0]:b[2]]
occ=(skin(sub)|lineart(sub))&~ndi.binary_dilation(T,iterations=1)
hoop(out,ch,b,[Torus((961.8,429.1,0),9.4,3.0,rot(17.5,sign*70,30.5))],DARK_CHROME,T,occl1x=occ,shadow_factor=EAR)
b=grow(BOX['lobeR']); T=tgt('lobeR',(729,445),b); sub=canon[b[1]:b[3],b[0]:b[2]]
occ=(skin(sub)|lineart(sub))&~ndi.binary_dilation(T,iterations=1)
hoop(out,ch,b,[Torus((731.9,449.4,0),7.6,3.0,rot(sign*55,sign*41,38))],DARK_CHROME,T,occl1x=occ,shadow_factor=EAR)
b=grow(BOX['midhelix']); T=tgt('midhelix',(997,390),b)
hoop(out,ch,b,[Torus((996.6,387.9,0),7.4,2.6,rot(sign*80,0,39))],DARK_CHROME,T,shadow_factor=EAR)
b=grow(BOX['rim']); T=tgt('rim',(692,412),b)
hoop(out,ch,b,[Torus((691.6,413.0,0),4.6,2.2,rot(sign*72,0,-40))],DARK_CHROME,T,shadow_factor=EAR)
sheet(canon,out,[(944,404,976,448),(714,426,752,466),(980,372,1012,402),(676,396,708,428)],'work/t_hoops_%s.png'%('p' if sign>0 else 'm'))
