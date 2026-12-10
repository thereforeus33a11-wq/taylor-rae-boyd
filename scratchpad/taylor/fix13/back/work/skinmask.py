from common import *
def skin_mask(a):
    R,G,B=a[...,0],a[...,1],a[...,2]
    rb=R-B+1e-3; ratio=(R-G)/rb
    return (ratio>0.58)&(rb>45)&(a.mean(2)>70)
