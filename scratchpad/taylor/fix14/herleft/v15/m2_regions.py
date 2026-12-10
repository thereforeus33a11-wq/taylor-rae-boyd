"""master step 2: regions where herright v14a has the cleaner solution, mirrored in with soft seams:
arm back contour (both), bare shoulder cap line."""
from common import *
def soft_rect(x0,y0,x1,y1,f):
    """weight 1 inside the rect shrunk by f, ramps to 0 at the rect edge"""
    wx=np.clip(np.minimum(xx-x0,x1-xx)/f,0,1); wy=np.clip(np.minimum(yy-y0,y1-yy)/f,0,1)
    return (wx*wy).astype(np.float32)
def paste(dst,src,w):
    return dst*(1-w[...,None])+src*w[...,None]
if __name__=='__main__':
    b=load('w/shl2_b.png'); c=load('w/m1_c.png')
    HRb=loadm(HRD+'bare_clean_v14a.png'); HRc=loadm(HRD+'clothed_clean_v14a.png')
    # arm back strip
    wb=soft_rect(924,458,970,738,5)
    wc=soft_rect(924,556,970,738,5)
    b=paste(b,HRb,wb); c=paste(c,HRc,wc)
    # bare shoulder cap line (no white stripe, no X crossing)
    save(b,'w/m2_b.png'); save(c,'w/m2_c.png'); print('ok')
