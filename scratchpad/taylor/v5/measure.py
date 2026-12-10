import sys, glob, numpy as np
from PIL import Image
def meas(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(int); H,W,_=im.shape
    R,G,B=im[...,0],im[...,1],im[...,2]
    denim=(B>R+25)&(B>110)&(B<215)&(G>R)&((R+G+B)/3<175)&(B-G<45)
    # restrict to middle band of the image
    denim[:int(H*0.25)]=False; denim[int(H*0.6):]=False
    ys,xs=np.nonzero(denim)
    if len(ys)<500: return None
    cx=int(np.median(xs))
    top=ys.min(); bot=ys.max()
    # crotch: lowest denim pixel within +-4% W of centre
    m=np.abs(xs-cx)<W*0.04
    crotch=ys[m].max()
    # figure extents: pixels that differ from background (sampled at corners) -- use dark outline pixels
    dark=(R+G+B)/3<70
    dy,dx=np.nonzero(dark)
    ftop=dy.min(); fbot=dy.max()
    # shorts width at crotch-30
    row=denim[crotch-int(H*0.02)]
    wx=np.nonzero(row)[0]
    return dict(H=H,top=ftop,bot=fbot,wb=top,crotch=crotch,legfrac=round((fbot-crotch)/(fbot-ftop),3),
                torso_wb=round((top-ftop)/(fbot-ftop),3), shorts_w=round((wx.max()-wx.min())/(fbot-ftop),3) if len(wx) else None)
for f in sys.argv[1:]:
    print(f.split('/')[-1][:46].ljust(46), meas(f))
