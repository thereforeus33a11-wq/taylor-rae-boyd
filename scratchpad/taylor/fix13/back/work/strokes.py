from common import *
def tapered_stroke(pts, w0, w1, wmid=None, shape=(H,W), ss=4):
    """polyline pts (list of xy), width profile linear w0->wmid->w1; returns alpha coverage map (float) over full canvas (bbox-limited)."""
    P=np.array(pts,float)
    # densify with Catmull-Rom-ish smoothing via chaikin
    for _ in range(3):
        Q=[P[0]]
        for i in range(len(P)-1):
            a,b=P[i],P[i+1]; Q+= [0.75*a+0.25*b, 0.25*a+0.75*b]
        Q.append(P[-1]); P=np.array(Q)
    seg=np.sqrt((np.diff(P,axis=0)**2).sum(1)); s=np.r_[0,np.cumsum(seg)]; t=s/s[-1]
    if wmid is None: w=w0+(w1-w0)*t
    else: w=np.where(t<0.5, w0+(wmid-w0)*t*2, wmid+(w1-wmid)*(t-0.5)*2)
    x0=int(P[:,0].min()-6); y0=int(P[:,1].min()-6); x1=int(P[:,0].max()+7); y1=int(P[:,1].max()+7)
    im=Image.new('L',((x1-x0)*ss,(y1-y0)*ss),0); dr=ImageDraw.Draw(im)
    # build outline polygon from normals
    d=np.gradient(P,axis=0); n=np.c_[-d[:,1],d[:,0]]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    L=P+n*(w[:,None]/2); R=P-n*(w[:,None]/2)
    poly_=np.r_[L,R[::-1]]
    dr.polygon([((x-x0)*ss,(y-y0)*ss) for x,y in poly_],fill=255)
    a=np.array(im.resize((x1-x0,y1-y0),Image.BOX)).astype(np.float32)/255.
    out=np.zeros(shape,np.float32); out[y0:y1,x0:x1]=a
    return out
def draw(img,alpha,color,strength=1.0):
    c=np.array(color,np.float32)
    return img*(1-alpha[...,None]*strength)+c*alpha[...,None]*strength
