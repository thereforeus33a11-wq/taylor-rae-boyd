"""soften a hard-edged highlight oval (DECISIONS C: no 'sticker' highlight ovals): inside a feathered box the skin's
detail layer above a broad base is blurred, so the highlight keeps its place and strength but gets a soft edge"""
import sys; sys.path.insert(0,'/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/taylor/fix14/herleft/tools')
from lib14 import *
def soften(img, x0, y0, x1, y1, base_sig=12.0, sig=4.0, amt=0.9, feather=6.0):
    L=lum(img)
    ink=cv2.dilate((L<100).astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
    m=np.zeros((H,W),np.float32); m[y0-20:y1+20,x0-20:x1+20]=1; m*=(skinness(img)>0.5)&~ink
    def nblur(a,s):
        num=cv2.GaussianBlur(a*m[...,None],(0,0),s); den=cv2.GaussianBlur(m,(0,0),s)[...,None]
        return num/np.maximum(den,1e-4)
    base=nblur(img,base_sig); ex=img-base
    exs=nblur(ex,sig)
    out=base+amt*exs
    w=np.zeros((H,W),np.float32); w[y0:y1,x0:x1]=1; w=cv2.GaussianBlur(w,(0,0),feather)*m
    return blend(img,out,w)
