import sys, numpy as np
from PIL import Image, ImageDraw
from sheet import get
def enh(names,box,out,scale=1.0,cols=None):
    x0,y0,x1,y1=box; w=int((x1-x0)*scale); h=int((y1-y0)*scale); cols=cols or len(names); rows=(len(names)+cols-1)//cols
    W=Image.new('RGB',(cols*(w+4),rows*(h+18)),'white'); d=ImageDraw.Draw(W)
    for i,n in enumerate(names):
        a=np.asarray(get(n).crop(box)).astype(float)
        L=0.299*a[...,0]+0.587*a[...,1]+0.114*a[...,2]
        # stretch within skin-ish range
        lo,hi=np.percentile(L[L>60],2),np.percentile(L,99)
        e=np.clip((L-lo)/(hi-lo),0,1)**1.3*255
        im=Image.fromarray(e.astype(np.uint8)).convert('RGB').resize((w,h),Image.LANCZOS)
        c=i%cols; r=i//cols; W.paste(im,(c*(w+4),r*(h+18)+16)); d.text((c*(w+4)+3,r*(h+18)+2),'%s enh luma %s'%(n,box),fill='black')
    W.save(out)
if __name__=='__main__':
    enh(['v12b','v13b','v14ab','v14b'],(560,960,1010,1330),'e_hips_bare.png',1.0,4)
    enh(['v07','v10','v12c','v13c','v14ac','v14c'],(560,1150,1010,1340),'e_hips_clothed.png',1.0,3)
    enh(['v12b','v13b','v14ab','v14b'],(780,600,1015,1010),'e_torso_bare.png',1.0,4)
    enh(['v07','v10','v12c','v13c','v14ac','v14c'],(780,640,1015,1010),'e_torso_clothed.png',1.0,6)
    enh(['v07','v12c','v13c','v14c'],(600,1250,1010,2380),'e_legs_clothed.png',0.5,4)
